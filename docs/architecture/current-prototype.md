# CASCAD-IA — actualización 4 diciembre 2026
Prototipo 1:16. Cámara Logitech C920 → Jetson Orin Nano (percepción ROS 2) → VM Ubuntu (control) → UDP → un UNO R4 WiFi (BTS7960 y servo). El segundo R4, encoder y VL53L1X quedan fuera de la arquitectura actual por averías.
## Red y actuadores
VM 10.43.0.10, R4 10.43.0.20, gateway 10.43.0.1, UDP 5005, paquete ASCII PWM,ANGULO a 20 Hz. Watchdog 500 ms. Pines RPWM 5, LPWM 6, L_EN 7, R_EN 8, servo 9. Alimentación externa del servo y tierra común. No publicar contraseñas.
## ROS 2
Humble, ROS_DOMAIN_ID=87, ROS_LOCALHOST_ONLY=0, RMW_IMPLEMENTATION=rmw_fastrtps_cpp.
Jetson: ~/ros2_ws/src/tracto_autonomo; VM: ~/cascadia_ws/src/cascadia_control.
Topics: /line_error, /line_curvature, /line_lost, /objects/valid, /objects/detections. Debug: /line_debug/compressed, /line_bird/compressed, /line_mask/compressed.
Servicio jetson-vision.service; visor jetson_visor. Los archivos originales de percepción y servicios aún deben exportarse de la Jetson.
## Calibración pendiente
Pista con dos líneas negras separadas 24 cm. Propuestas no validadas: ROI y inicial 0.35, área mínima 200, altura 15, ancho 3, umbral BRIGHT 115, close 2, open 1. Revisar transformación de perspectiva. Para obstáculos, y2/h >= 0.65 es una propuesta de filtro visual, no distancia métrica. ACC/AEB progresivo requiere calibración monocular y validación de distancia de frenado.
## Estado
Firmware y teleop de este commit son adaptaciones del código compartido en conversación, no copias verificadas de los equipos. No ejecutar teleop y autónomo simultáneamente. Probar con ruedas levantadas, límites mecánicos del servo y obstáculos inanimados. PWM cero deshabilita el puente, no garantiza frenado activo. Sin encoder no hay regulación de velocidad propia.
