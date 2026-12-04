#!/usr/bin/env python3
# ACC experimental: validar calibracion, signo de velocidad relativa y frenado.
import json, math, socket, time
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from std_msgs.msg import Float32, Bool, String

class States:
    WAITING="WAITING"
    GO="GO"
    SLOW="SLOW"
    ACC="ACC"
    STOP="STOP"
    LINE_LOST="LINE_LOST"
    SENSOR_FAULT="SENSOR_FAULT"

class ControllerClass(Node):
    def __init__(self):
        super().__init__("cascadia_controller")
        self.sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        self.sock.bind(("10.43.0.10",0))
        self.arduino=("10.43.0.20",5005)
        self.pwm_base,self.pwm_max,self.pwm_step=150,255,10
        self.pwm_actual=0
        self.servo_center,self.servo_min,self.servo_max=90,0,180
        self.kp,self.kd,self.kc=80.,3.,45.
        self.control_sign,self.max_derivative,self.adaptive_speed_gain=1.,4.,0.7
        self.stop_distance,self.slow_distance,self.follow_distance,self.stop_ttc=.4,1.5,.9,1.
        self.acc_kp,self.acc_kv,self.acc_ki=35.,60.,12.
        self.reset_acc()
        self.state=States.WAITING
        self.line_error=self.line_curvature=self.derivative_error=0.
        self.prev_control_error=0.
        self.prev_error_time=None
        self.line_lost=True
        self.objects_valid=self.vision_calibrated=False
        self.objects=[]
        self.last_rx={}
        for typ,topic,cb in [(Float32,"/line_error",self.cb_line_error),(Float32,"/line_curvature",self.cb_line_curvature),(Bool,"/line_lost",self.cb_line_lost),(Bool,"/objects/valid",self.cb_objects_valid),(String,"/objects/detections",self.cb_objects)]:
            self.create_subscription(typ,topic,cb,qos_profile_sensor_data)
        self.publish_stop()
        self.timer=self.create_timer(.05,self.state_machine)

    def cb_line_error(self,msg):
        now=time.monotonic()
        e=msg.data
        self.derivative_error=0.
        if self.prev_error_time is not None and math.isfinite(e) and math.isfinite(self.prev_control_error):
            dt=now-self.prev_error_time
            if 0<dt<=.35:
                self.derivative_error=self.clamp((e-self.prev_control_error)/dt,-4,4)
        self.line_error=self.prev_control_error=e
        self.prev_error_time=now
        self.last_rx["line_error"]=now

    def cb_line_curvature(self,msg):
        self.line_curvature=msg.data
        self.last_rx["line_curvature"]=time.monotonic()

    def cb_line_lost(self,msg):
        self.line_lost=msg.data
        self.last_rx["line_lost"]=time.monotonic()

    def cb_objects_valid(self,msg):
        self.objects_valid=msg.data
        self.last_rx["objects_valid"]=time.monotonic()

    def cb_objects(self,msg):
        try:
            data=json.loads(msg.data)
            objects=data["objects"]
            if data.get("valid") is not True or not isinstance(objects,list) or not all(isinstance(o,dict) for o in objects):
                raise ValueError("invalid")
            self.objects=objects
            self.vision_calibrated=data.get("calibrated") is True
            self.last_rx["objects"]=time.monotonic()
        except (ValueError,TypeError,KeyError,AttributeError):
            self.objects=[]
            self.vision_calibrated=False
            self.last_rx.pop("objects",None)

    @staticmethod
    def valid_number(v):
        return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)

    def get_vision_factor(self):
        if not self.objects: return 1.,None
        if not self.vision_calibrated: return 0.,None
        factor,lead=1.,None
        labels={"car","truck","bus","motorcycle","vehicle","auto","coche","automovil","automóvil","camion","camión","vehiculo","vehículo","autobus","autobús","motocicleta"}
        for obj in self.objects:
            d,v,ttc=obj.get("distance_m"),obj.get("relative_speed_mps"),obj.get("ttc_s")
            if not self.valid_number(d) or d<=self.stop_distance: return 0.,None
            if self.valid_number(v) and v<-.05 and d/(-v)<=self.stop_ttc: return 0.,None
            if self.valid_number(ttc) and 0<=ttc<=self.stop_ttc: return 0.,None
            if d<self.slow_distance:
                factor=min(factor,(d-self.stop_distance)/(self.slow_distance-self.stop_distance))
            if str(obj.get("label","")).strip().lower() in labels and d<=self.slow_distance and (lead is None or d<lead["distance_m"]):
                lead=obj
        return self.clamp(factor,0,1),lead

    def reset_acc(self):
        self.acc_id=self.acc_time=self.acc_last_frame=None
        self.acc_bias=float(self.pwm_base)

    def get_acc_pwm(self,lead):
        d,v,tid=lead["distance_m"],lead.get("relative_speed_mps"),lead.get("id")
        frame=self.last_rx["objects"]
        if not self.valid_number(v) or tid is None:
            self.reset_acc()
            return self.pwm_base
        if tid!=self.acc_id:
            self.reset_acc()
            self.acc_id=tid
            self.acc_bias=float(self.pwm_actual)
        error=d-self.follow_distance
        if frame!=self.acc_last_frame:
            dt=0 if self.acc_time is None else self.clamp(frame-self.acc_time,0,1)
            cap=self.pwm_base*self.clamp((d-self.stop_distance)/(self.slow_distance-self.stop_distance),0,1)*self.get_curve_factor()
            candidate=self.acc_bias+self.acc_kp*error+self.acc_kv*v
            if (error>0 and candidate<cap) or (error<0 and candidate>0):
                self.acc_bias=self.clamp(self.acc_bias+self.acc_ki*error*dt,0,self.pwm_base)
            self.acc_time=self.acc_last_frame=frame
        return self.clamp(self.acc_bias+self.acc_kp*error+self.acc_kv*v,0,self.pwm_base)

    def get_curve_factor(self):
        return self.clamp(1-self.adaptive_speed_gain*abs(self.line_error)-.4*abs(self.line_curvature),.25,1)

    def state_machine(self):
        if not self.sensors_ready() or not self.objects_valid or not all(math.isfinite(v) for v in (self.line_error,self.line_curvature)):
            if self.state!=States.WAITING: self.change_state(States.SENSOR_FAULT)
            self.publish_stop()
            return
        factor,lead=self.get_vision_factor()
        if factor<=0:
            self.change_state(States.STOP)
            self.publish_stop()
            return
        if self.line_lost:
            self.change_state(States.LINE_LOST)
            self.publish_stop()
            return
        target=self.pwm_base*factor
        if lead is not None:
            target=min(target,self.get_acc_pwm(lead))
            self.change_state(States.ACC if factor>=.99 else States.SLOW)
        else:
            self.reset_acc()
            self.change_state(States.SLOW if factor<.99 or self.get_curve_factor()<.9 else States.GO)
        self.follow_line_at_speed(target)

    def follow_line_at_speed(self,pwm):
        target=self.clamp(pwm*self.get_curve_factor(),0,self.pwm_max)
        self.pwm_actual=min(target,self.pwm_actual+self.pwm_step)
        correction=self.kp*self.line_error+self.kd*self.derivative_error+self.kc*self.line_curvature
        angle=self.clamp(self.servo_center+self.control_sign*correction,self.servo_min,self.servo_max)
        self.send_commands(round(self.pwm_actual),round(angle))
        self.get_logger().info(f"{self.state} | PWM: {self.pwm_actual:.0f} | Servo: {angle:.0f}",throttle_duration_sec=.5)

    def send_commands(self,pwm,angle):
        self.sock.sendto(f"{int(pwm)},{int(angle)}".encode(),self.arduino)

    def publish_stop(self):
        self.pwm_actual=0
        self.prev_control_error=self.derivative_error=0.
        self.prev_error_time=None
        self.reset_acc()
        self.send_commands(0,self.servo_center)

    def sensors_ready(self):
        now=time.monotonic()
        required={"line_error":.35,"line_curvature":.35,"line_lost":.35,"objects":1.,"objects_valid":1.}
        return all(k in self.last_rx and now-self.last_rx[k]<=t for k,t in required.items())

    def change_state(self,state):
        if self.state!=state:
            self.state=state
            self.get_logger().info(f"Estado: {state}")

    @staticmethod
    def clamp(v,lo,hi): return max(lo,min(hi,v))

def main(args=None):
    rclpy.init(args=args)
    node=None
    try:
        node=ControllerClass()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node is not None:
            for _ in range(5):
                try: node.publish_stop()
                except OSError: pass
                time.sleep(.05)
            node.sock.close()
            node.destroy_node()
        if rclpy.ok(): rclpy.shutdown()

if __name__=="__main__": main()
