# Cascad-IA — Configuración Arduino UNO Q + ROS 2 Humble

Registro de integración del 29/11/2026. Alternativa de percepción a la Jetson; no sustituye la arquitectura CAN definitiva del proyecto. La cámara y el arranque de visión se comprobaron en el equipo real según las capturas y la confirmación del usuario tras reiniciar el UNO Q y abrir terminales nuevas. Los archivos de este directorio son reconstrucciones de la configuración observada, no una copia completa del disco del UNO Q.

## 1. Arquitectura y parámetros

Cámara USB → UNO Q (/camera_node) → Wi-Fi / DDS → VM Ubuntu (/visual_waypoint_node, /camera_viewer). El UNO Q es el punto de acceso; Windows se conecta a él y VMware debe permitir que la VM alcance directamente esa red.

| Parámetro | Valor |
|---|---|
| UNO Q | Debian 13 aarch64; ROS 2 Humble mediante entorno Linux aislado |
| VM | Ubuntu 22.04, ROS 2 Humble, VMware |
| SSID/perfil AP | TRACTO_ROS2 (confirmar nombre actual) |
| UNO Q | 10.42.0.1/24 |
| VM ens33 | 10.42.0.10/24 estática |
| Perfil VM | TRACTO_VM |
| ROS_DOMAIN_ID | 0 |
| ROS_LOCALHOST_ONLY | 0 |
| RMW_IMPLEMENTATION | rmw_fastrtps_cpp |
| FASTRTPS_DEFAULT_PROFILES_FILE (VM) | $HOME/ros2_config/fastdds_hotspot.xml |
| Workspace VM | ~/cascadia_ws |
| Paquete | cascadia_control |
| Launch | vision.launch.xml |
| R4 WiFi (prueba posterior) | 10.42.0.20 propuesta; UDP 5005, no parte de la validación de visión |

La Jetson se manejó por separado con dominio 87; no mezclar sus variables con las del UNO Q. No se almacenan contraseñas.

## 2. Preparar el UNO Q desde cero

Esta sección distingue los pasos de reconstrucción propuestos de los ajustes observados. No se dispone de la imagen exacta del rootfs, los scripts finales de arranque de cámara ni el XML final del UNO Q; respaldarlos antes de reinstalar.

1. Arrancar Debian y acceder por terminal local o SSH en la red inicial. Comprobar `cat /etc/os-release`, `uname -m`, `ip -br addr`, `nmcli device status`.
2. Conectar la cámara USB y verificar `ls -l /dev/video*` y, si está instalado v4l-utils, `v4l2-ctl --list-devices`. No asumir que video0 corresponde a la cámara.
3. Preparar un entorno Ubuntu 22.04 arm64 con ROS 2 Humble y las dependencias del nodo de cámara. Históricamente se trabajó con Docker y posteriormente bubblewrap (bwrap), con rutas bajo ~/ros2_docker/rootfs y ~/ros2_docker/ros2_addons/opt/ros/humble. No instalar paquetes Jammy directamente sobre Debian 13. La receta exacta del entorno final y los archivos de cámara deben recuperarse del equipo; no se puede garantizar una instalación limpia solo con este repositorio.
4. Dentro del entorno ROS, cargar el setup correspondiente y establecer ROS_DOMAIN_ID=0, ROS_LOCALHOST_ONLY=0 y RMW_IMPLEMENTATION=rmw_fastrtps_cpp. Verificar el XML DDS activo (históricamente ~/fastdds.xml); el peer de la VM debe ser 10.42.0.10. Asegurar que el entorno aislado comparte o tiene acceso a la red del hotspot y al dispositivo de cámara.
5. Configurar el AP mediante NetworkManager. Si ya existe, no recrearlo. Desde consola local (activar AP puede cortar SSH), identificar interfaz Wi-Fi y usar estos comandos de reconstrucción, sustituyendo WLAN por la interfaz real:

```bash
nmcli device status
sudo nmcli con add type wifi ifname WLAN con-name TRACTO_ROS2 ssid TRACTO_ROS2
sudo nmcli con modify TRACTO_ROS2 802-11-wireless.mode ap \
  wifi-sec.key-mgmt wpa-psk ipv4.method shared \
  ipv4.addresses 10.42.0.1/24 connection.autoconnect yes
sudo nmcli --ask con up TRACTO_ROS2
ip -br -4 addr
```

Introducir la contraseña localmente. Verificar que los clientes pueden comunicarse entre sí, que el aislamiento AP está desactivado y que .10 y .20 no pertenecen al rango DHCP ni están ocupadas. El rango 10.42.0.100–200 fue contemplado anteriormente, pero debe comprobarse en el AP real; el comando anterior no fija dicho rango. No ejecutar cambios de red por SSH sin un método de recuperación local.

6. Restaurar el nodo de cámara y su mecanismo de arranque automático. Debe publicar /camera/image_raw/compressed (sensor_msgs/msg/CompressedImage). Para localizar el mecanismo existente, revisar `systemctl list-unit-files`, `systemctl --user list-unit-files`, `crontab -l` y los scripts locales. No se conoce el nombre exacto del servicio ni el comando final: no inventar uno. El arranque automático de cámara sí fue observado tras reiniciar.
7. Antes de continuar, comprobar que el hotspot está activo y que el nodo publica imágenes.

## 3. Preparar la VM desde cero

Instalar Ubuntu 22.04 y ROS 2 Humble siguiendo https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html (incluyendo la configuración del repositorio apt). Instalar herramientas si faltan:

```bash
sudo apt install ros-humble-desktop ros-humble-rmw-fastrtps-cpp python3-colcon-common-extensions
```

Conectar Windows al hotspot. En VMware usar una red que permita acceso directo a 10.42.0.0/24 (normalmente bridged hacia Wi-Fi; verificar, no asumir que NAT funciona). La interfaz observada fue ens33.

Crear el perfil solo si no existe:
```bash
sudo nmcli con add type ethernet ifname ens33 con-name TRACTO_VM
```

Confirmar que 10.42.0.10 está libre y fuera del DHCP. Desde la consola local de la VM:
```bash
sudo nmcli con modify TRACTO_VM ipv4.method manual ipv4.addresses 10.42.0.10/24 ipv4.never-default yes
sudo nmcli con up TRACTO_VM
ip -br -4 addr
ip route get 10.42.0.1
ping -c 3 10.42.0.1
```

No modificar el perfil normal de Internet. El perfil TRACTO_VM no requiere gateway para esta red local.

## 4. Restaurar workspace y configuración

Desde la raíz del repositorio clonado:
```bash
mkdir -p ~/ros2_config ~/bin ~/cascadia_ws/src
cp uno-q/config/fastdds_hotspot.xml ~/ros2_config/
cp uno-q/scripts/tracto_start ~/bin/
cp uno-q/scripts/unoq_env.bash ~/bin/
chmod +x ~/bin/tracto_start
```

Restaurar el paquete original cascadia_control en ~/cascadia_ws/src/cascadia_control. Contiene line_detector.py, line_viewer.py, setup.py, package.xml y launch/vision.launch.xml. Este repositorio conserva el launch observado, no los algoritmos originales. Copiar el launch si falta y confirmar que setup.py lo instala y registra los ejecutables line_detector y line_viewer.

```bash
cp uno-q/config/vision.launch.xml ~/cascadia_ws/src/cascadia_control/launch/
source /opt/ros/humble/setup.bash
cd ~/cascadia_ws
colcon build --symlink-install --packages-select cascadia_control
source install/setup.bash
ros2 pkg executables cascadia_control
```

Instalar dependencias del paquete original según package.xml; no se ha inspeccionado ese archivo.

## 5. Variables persistentes

Respaldar ~/.bashrc y revisar configuraciones duplicadas:
```bash
cp ~/.bashrc ~/.bashrc.backup
grep -nE 'ROS_|RMW_|DDS|FASTRTPS|setup.bash' ~/.bashrc
nano ~/.bashrc
```

Eliminar o comentar las asignaciones contradictorias de dominio 87 y los unset posteriores que anulen el perfil UNO Q. Para una VM dedicada a UNO Q, añadir al final:
```bash
source "$HOME/bin/unoq_env.bash"
```

Para una VM compartida con Jetson, es preferible cargar ese script manualmente en las terminales UNO Q y mantener otro entorno independiente para Jetson. La inclusión del script de entorno es una mejora propuesta para reproducibilidad; no se inspeccionó el bashrc final completo.

```bash
source ~/.bashrc
env | grep -E 'ROS_|RMW_|DDS|FASTRTPS'
ros2 daemon stop
ros2 daemon start
```

El bashrc se carga normalmente al abrir Bash interactivo. Las variables exportadas dentro de tracto_start no se propagan a otras terminales.

## 6. Arranque habitual

1. Encender UNO Q y esperar hotspot/cámara.
2. Conectar Windows al hotspot.
3. Encender VM y abrir terminal.
4. Ejecutar `~/bin/tracto_start`. El script activa TRACTO_VM, verifica ping, carga ROS y workspace, configura DDS, reinicia daemon y ejecuta launch.
5. En otra terminal con el mismo entorno, ejecutar:
```bash
source ~/bin/unoq_env.bash
ros2 node list
ros2 node list --no-daemon --spin-time 10
ros2 topic list -t
ros2 run rqt_graph rqt_graph
```

Nodos esperados: /camera_node, /visual_waypoint_node, /camera_viewer. El ejecutable line_detector se registra como visual_waypoint_node; line_viewer como camera_viewer.

## 7. Interfaces de visión observadas

| Tópico | Tipo |
|---|---|
| /camera/image_raw/compressed | sensor_msgs/msg/CompressedImage |
| /line_bird/compressed | sensor_msgs/msg/CompressedImage |
| /line_debug/compressed | sensor_msgs/msg/CompressedImage |
| /line_mask/compressed | sensor_msgs/msg/CompressedImage |
| /line_error | std_msgs/msg/Float32 |
| /line_curvature | std_msgs/msg/Float32 |
| /line_lost | std_msgs/msg/Bool |
| /line_lighting_profile | std_msgs/msg/String |

```bash
ros2 node info /visual_waypoint_node
ros2 topic info /line_debug/compressed -v
ros2 topic echo /line_error
ros2 topic hz /camera/image_raw/compressed
```

El controlador UDP y los actuadores son una etapa posterior; no se declaran validados aquí.

## 8. Diagnóstico histórico

- Dominio 0 frente a 87: terminales diferentes veían conjuntos distintos de nodos. El bashrc tenía asignaciones duplicadas; la última prevalecía.
- DDS: el launch cargaba fastdds_hotspot.xml, mientras otras terminales podían no cargarlo. Igualar entorno y reiniciar daemon; comparar con --no-daemon.
- IP incorrecta: TRACTO_VM estaba en DHCP y obtuvo 10.42.0.155; el XML tenía 10.42.0.10. Se cambió a IP estática .10 y el usuario confirmó recuperación del visualizador y los nodos.
- Los procesos line_detector y line_viewer estaban vivos aunque el grafo no los mostrara. No era evidencia de fallo de compilación.
- Para comprobar procesos: `pgrep -af 'line_detector|line_viewer'`. Para un PID real: `tr '\0' '\n' < /proc/PID/environ | grep -E 'ROS_|RMW_|DDS|FASTRTPS'`. Sustituir PID.
- Si no hay ping, revisar IP, perfil activo, VMware y AP antes de tocar ROS.
- Si hay ping pero no nodos, comprobar dominio, middleware, XML y daemon.
- Si se necesita revertir la VM a DHCP: `sudo nmcli con modify TRACTO_VM ipv4.method auto ipv4.addresses ""` y `sudo nmcli con up TRACTO_VM`.

## 9. Validación y respaldo pendiente

- [x] Cámara y visión operativas según capturas.
- [x] IP fija y recuperación de comunicación confirmadas por el usuario.
- [x] Reinicio del UNO Q y terminales nuevas confirmado.
- [ ] Arranque en frío simultáneo de VM y UNO Q registrado con evidencia.
- [ ] Restauración desde una instalación completamente limpia.
- [ ] Respaldar rootfs/receta de instalación, XML del UNO Q, servicio de cámara y paquete cascadia_control original.
- [ ] Validación de control R4 y parada segura con actuadores.

Mantener motores deshabilitados durante pruebas de red. No subir credenciales, claves SSH ni archivos con secretos.
