#include <WiFiS3.h>
#include <WiFiUdp.h>
#include <Servo.h>
#define RPWM 5
#define LPWM 6
#define R_EN 8
#define L_EN 7
#define PIN_SERVO 9
const char ssid[]="CASCAD-IA";
const char pass[]="REPLACE_LOCALLY";
IPAddress localIP(10,43,0,20), gateway(10,43,0,1), subnet(255,255,255,0), controllerIP(10,43,0,10);
WiFiUDP udp;
Servo direccion;
int pwmActual=0, anguloActual=90;
unsigned long ultimoComando=0;
bool activo=false;
void stopMotor(){
 digitalWrite(R_EN,LOW); digitalWrite(L_EN,LOW);
 analogWrite(RPWM,0); analogWrite(LPWM,0); pwmActual=0;
}
void setMotor(int pwm){
 if(!pwm){stopMotor();return;}
 if(pwm==pwmActual)return;
 analogWrite(LPWM,0); analogWrite(RPWM,pwm);
 digitalWrite(R_EN,HIGH); digitalWrite(L_EN,HIGH); pwmActual=pwm;
}
void moverServo(int a){if(a!=anguloActual){direccion.write(a);anguloActual=a;}}
void detenerTodo(){stopMotor();moverServo(90);activo=false;}
void setup(){
 Serial.begin(115200);
 pinMode(RPWM,OUTPUT);pinMode(LPWM,OUTPUT);pinMode(R_EN,OUTPUT);pinMode(L_EN,OUTPUT);
 analogWriteResolution(8);stopMotor();
 direccion.attach(PIN_SERVO,1000,2000);direccion.write(90);
 WiFi.config(localIP,gateway,gateway,subnet);
 while(WiFi.status()!=WL_CONNECTED){WiFi.begin(ssid,pass);delay(2000);}
 while(!udp.begin(5005)){stopMotor();delay(1000);}
 Serial.println(WiFi.localIP());
}
void loop(){
 if(WiFi.status()!=WL_CONNECTED){detenerTodo();return;}
 if(activo && millis()-ultimoComando>500)detenerTodo();
 int n=udp.parsePacket();
 if(n>0){
  char b[32]; IPAddress origen=udp.remoteIP();int len=udp.read(b,sizeof(b)-1);
  if(len==n && len>0 && len<=7 && origen==controllerIP){
   b[len]=0;int p,a;char extra;bool ok=true;
   for(int i=0;i<len;i++)if((b[i]<'0'||b[i]>'9')&&b[i]!=',')ok=false;
   if(ok && sscanf(b,"%d,%d%c",&p,&a,&extra)==2 && p>=0 && p<=255 && a>=0 && a<=180){
    moverServo(a);setMotor(p);ultimoComando=millis();activo=true;
   }
  }
 }
 static unsigned long t=0;
 if(millis()-t>=200){t=millis();Serial.print("PWM: ");Serial.print(pwmActual);Serial.print(" | Servo: ");Serial.print(anguloActual);Serial.print(" | UDP: ");Serial.println(activo?"OK":"STOP");}
}
