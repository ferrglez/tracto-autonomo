\# Tractocamión Autónomo a Escala



Proyecto multidisciplinario de Ingeniería Automotriz orientado al diseño, construcción e integración de un \*\*tractocamión autónomo a escala\*\*, inspirado en el \*\*Freightliner Cascadia de Daimler Truck\*\*.



El proyecto integra diseño mecánico, propulsión, electrónica de potencia, sistemas embebidos, comunicación CAN, percepción mediante cámara, control autónomo y Edge AI.



> \*\*Estado actual:\*\* desarrollo e integración  

> \*\*Escala aproximada:\*\* 1:12  

> \*\*Masa objetivo estimada:\*\* \~6 kg — pendiente de validación  

> \*\*Velocidad máxima objetivo estimada:\*\* \~3 m/s — pendiente de validación



\---



\## Objetivo del proyecto



Desarrollar un vehículo a escala capaz de realizar conducción autónoma mediante la integración de:



\- sistema mecánico;

\- sistema de tracción y transmisión;

\- dirección;

\- electrónica de potencia;

\- control longitudinal;

\- control lateral;

\- comunicación CAN;

\- percepción mediante cámara;

\- computadora de alto nivel;

\- sensores;

\- y una aplicación adicional de Edge AI.



El vehículo deberá ser validado experimentalmente antes de la demostración final.



\---



\## Arquitectura general



La arquitectura propuesta separa las decisiones de alto nivel del control de bajo nivel.



```text

&#x20;                        ┌─────────────────────┐

&#x20;                        │       Cámara        │

&#x20;                        └──────────┬──────────┘

&#x20;                                   │

&#x20;                                   ▼

&#x20;                        ┌─────────────────────┐

&#x20;                        │       Jetson        │

&#x20;                        │                     │

&#x20;                        │  Perception         │

&#x20;                        │  Decision Making    │

&#x20;                        │  Autonomous Control │

&#x20;                        │  Edge AI            │

&#x20;                        └──────────┬──────────┘

&#x20;                                   │

&#x20;                                  CAN

&#x20;                      ┌────────────┴────────────┐

&#x20;                      │                         │

&#x20;                      ▼                         ▼

&#x20;            ┌──────────────────┐      ┌──────────────────┐

&#x20;            │ Arduino R4 WiFi  │      │ Arduino R4 WiFi  │

&#x20;            │   Longitudinal   │      │     Lateral      │

&#x20;            └────────┬─────────┘      └────────┬─────────┘

&#x20;                     │                         │

&#x20;                     ▼                         ▼

&#x20;            Control de velocidad       Control de dirección

&#x20;                     │                         │

&#x20;                     ▼                         ▼

&#x20;                  Driver                    Actuador

&#x20;                     │                         │

&#x20;                     ▼                         ▼

&#x20;                   Motor                  Dirección

```



\### Jetson



La Jetson funciona como computadora de alto nivel y será responsable de tareas como:



\- adquisición de cámara;

\- percepción;

\- procesamiento con OpenCV;

\- estimación de trayectoria;

\- generación de referencias de velocidad y dirección;

\- comunicación CAN;

\- logging;

\- y ejecución de Edge AI cuando corresponda.



\### Arduino longitudinal



Responsable del control de bajo nivel relacionado con:



\- motor de tracción;

\- PWM;

\- medición de velocidad;

\- control longitudinal;

\- monitoreo de variables asociadas;

\- recepción de referencias desde la Jetson;

\- comunicación CAN;

\- y funciones de seguridad asociadas al sistema de propulsión.



\### Arduino lateral



Responsable del sistema de dirección:



\- actuador de dirección;

\- medición de posición;

\- control lateral de bajo nivel;

\- límites de dirección;

\- recepción de referencias desde la Jetson;

\- comunicación CAN;

\- y funciones de seguridad asociadas a la dirección.



\---



\## Principio de arquitectura



La conducción autónoma básica \*\*no debe depender de la aplicación de inteligencia artificial adicional\*\*.



La arquitectura se divide conceptualmente en:



```text

AUTONOMOUS DRIVING



Camera

&#x20;  ↓

Perception

&#x20;  ↓

Control

&#x20;  ↓

CAN

&#x20;  ↓

Low-Level Controllers

&#x20;  ↓

Actuators

```



y, de manera independiente:



```text

EDGE AI / VEHICLE INTELLIGENCE



Sensors / Telemetry

&#x20;       ↓

&#x20;     Data

&#x20;       ↓

&#x20;    Model

&#x20;       ↓

Diagnosis / Detection / Additional Function

```



Esto permite desarrollar, probar y validar la conducción básica antes de integrar funciones adicionales de IA.



\---



\## Subsistemas



El proyecto está dividido en los siguientes subsistemas principales:



| Subsistema | Función |

|---|---|

| Mechanical | Chasis, cabina, remolque y estructura |

| Propulsion | Motor, transmisión y tracción |

| Steering | Mecanismo y actuador de dirección |

| Electronics | Drivers, alimentación y sensores |

| Embedded | Control de bajo nivel |

| CAN | Comunicación entre controladores |

| Jetson | Computación de alto nivel |

| Perception | Cámara y procesamiento visual |

| Control | Control longitudinal y lateral |

| Edge AI | Función adicional basada en IA |

| Testing | Verificación y validación experimental |



\---



\## Estructura del repositorio



```text

tracto-autonomo/

│

├── .github/

│   └── ISSUE\_TEMPLATE/

│

├── docs/

│   ├── architecture/

│   ├── can/

│   ├── requirements/

│   └── testing/

│

├── firmware/

│   ├── common/

│   ├── longitudinal/

│   └── lateral/

│

├── jetson/

│   ├── ai/

│   ├── can/

│   ├── config/

│   ├── control/

│   └── perception/

│

├── mechanical/

│   ├── chassis/

│   ├── steering/

│   └── transmission/

│

├── simulation/

│   └── dynamic\_model/

│

├── tests/

│   ├── can/

│   ├── integration/

│   ├── propulsion/

│   └── steering/

│

├── tools/

│

├── .gitignore

└── README.md

```



\---



\## Flujo general del sistema



\### Control longitudinal



```text

Jetson

&#x20;  ↓

Target Speed

&#x20;  ↓

CAN

&#x20;  ↓

Arduino Longitudinal

&#x20;  ↓

Speed Controller

&#x20;  ↓

PWM

&#x20;  ↓

Motor Driver

&#x20;  ↓

Motor

&#x20;  ↓

Transmission

&#x20;  ↓

Wheels

```



La velocidad real deberá utilizarse como retroalimentación para implementar control en lazo cerrado.



\### Control lateral



```text

Camera

&#x20;  ↓

Perception

&#x20;  ↓

Trajectory Error

&#x20;  ↓

High-Level Control

&#x20;  ↓

Target Steering

&#x20;  ↓

CAN

&#x20;  ↓

Arduino Lateral

&#x20;  ↓

Low-Level Steering Control

&#x20;  ↓

Steering Actuator

&#x20;  ↓

Wheels

```



\---



\## Comunicación CAN



La comunicación principal entre la Jetson y los controladores de bajo nivel utilizará CAN.



La CAN Message Matrix deberá definir formalmente para cada mensaje:



\- CAN ID;

\- nombre;

\- transmisor;

\- receptor;

\- frecuencia;

\- payload;

\- señal;

\- unidad;

\- escala;

\- rango;

\- endianess cuando corresponda;

\- timeout;

\- valores inválidos;

\- heartbeat;

\- comportamiento ante pérdida de comunicación.



Los IDs definitivos todavía están pendientes de definición.



\---



\## Propulsión



El sistema de propulsión se encuentra en fase de caracterización.



La selección definitiva deberá considerar simultáneamente:



\- torque;

\- velocidad;

\- corriente;

\- potencia;

\- masa;

\- relación de transmisión;

\- eficiencia;

\- aceleración;

\- resistencia a la rodadura;

\- pérdidas;

\- adherencia;

\- temperatura;

\- y capacidad del driver.



La selección del motor, transmisión, driver y alimentación deberá realizarse a partir del modelo dinámico y de evidencia experimental.



\---



\## Validación



Una implementación no se considera validada únicamente porque funcione una vez.



Cuando corresponda, las pruebas deberán registrar:



\- configuración experimental;

\- fecha;

\- responsable;

\- entradas;

\- resultado esperado;

\- resultado obtenido;

\- RPM;

\- velocidad;

\- corriente;

\- voltaje;

\- temperatura;

\- errores;

\- fotografías o video;

\- archivos de datos;

\- y criterio Pass/Fail.



\---



\## Gestión del proyecto



GitHub será utilizado para administrar:



\- tareas;

\- responsables;

\- prioridades;

\- milestones;

\- dependencias;

\- bloqueadores;

\- bugs;

\- decisiones técnicas asociadas a implementación;

\- y progreso del proyecto.



La evidencia experimental y archivos de ingeniería que no sean adecuados para Git deberán almacenarse en el repositorio documental definido por el equipo.



\---



\## Definition of Done



Una tarea no puede marcarse como `Done` únicamente porque su implementación terminó.



Cuando aplique, deberá cumplirse:



\- \[ ] implementación terminada;

\- \[ ] prueba ejecutada;

\- \[ ] criterio de aceptación cumplido;

\- \[ ] evidencia almacenada;

\- \[ ] datos registrados;

\- \[ ] documentación actualizada;

\- \[ ] requisito o decisión relacionada actualizada;

\- \[ ] resultado reproducible por otro integrante.



\---



\## Regla de trazabilidad



> \*\*Si algo tiene que hacerse, debe existir como tarea.\*\*



> \*\*Si algo debe cumplirse, debe existir como requisito.\*\*



> \*\*Si algo debe demostrarse, debe existir como prueba.\*\*



> \*\*Si algo fue decidido, debe quedar registrado.\*\*



> \*\*Si algo puede bloquear el proyecto, debe registrarse como riesgo.\*\*



> \*\*Si algo se considera terminado, debe cumplir su Definition of Done.\*\*



\---



\## Estado del proyecto



El proyecto se encuentra actualmente en fase de desarrollo.



Las prioridades técnicas inmediatas son:



1\. validar masa y parámetros físicos;

2\. recuperar y validar el modelo dinámico;

3\. fabricar y probar la primera transmisión;

4\. caracterizar el motor;

5\. validar propulsión con carga;

6\. seleccionar driver y arquitectura de alimentación;

7\. completar el sistema de dirección;

8\. configurar la Jetson;

9\. definir el protocolo CAN;

10\. obtener y documentar las características oficiales de la pista.



Los valores, componentes o arquitecturas todavía no validados deberán permanecer identificados como \*\*TBD\*\*, estimación o hipótesis hasta obtener evidencia suficiente.

```



