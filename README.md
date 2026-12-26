# uPLC - Conversor Ladder a Arduino / Bloques a Arduino
[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://python.org)

<img width="2851" height="976" alt="uPLC" src="https://github.com/user-attachments/assets/f7178b6f-e769-4e0a-9811-61ec0d319e87" />

> Entorno de programación visual y control orientado a automatización, docencia técnica y prototipado con microcontroladores. El repositorio agrupa las distintas líneas de evolución del proyecto para que técnicos, docentes ,estudiantes y autodidactas elijan la versión según el enfoque de trabajo o el hardware disponible.

## Estructura del repositorio

| Carpeta | Enfoque principal | Alcance conocido en este hilo |
|---|---|---|
| `uPLC Blocks v7` | Programación por bloques + ecosistema ampliado | Línea más reciente de la familia uPLC (completar enlaces, releases y notas de esta carpeta). |
| `uPLC_v6` | Continuidad de la línea visual/Ladder | Rama intermedia entre v5 y v7 (completar cambios específicos y capturas de esta carpeta). |
| `uPLC_v5PRO2` | Ladder avanzado + Dashboard/SCADA | Incluye supervisión visual *drag-and-drop*, compilación/carga directa, entradas de interrupción (`NA_I1` / `NC_I1`), `SERVO`, `Motor PAP`, `PID`, `RS232` + `RS485 Modbus` y LCD `20x4 I2C` (`I/O` y `Custom`). |
| `uPLC_v5` | Modo Ladder clásico | Lógica de contactos/bobinas con conversión a Arduino, mapa de E/S documentado (`I1–I7`, `Q1–Q6`, `A0/A1`, LCD `20x4 I2C` en `0x27`) y Modbus RTU. |

---
> ## Licenciamiento, DEMO gratuita y adquisición exclusiva para entidades educativas y afines

Todas las versiones base de **uPLC** publicadas en este repositorio son de **descarga 100 % gratuita** para uso educativo, estudio y experimentación en el taller. A su vez, funcionan como **DEMO** para evaluar el potencial, la arquitectura y la experiencia de uso de la plataforma en entornos reales.

Para escuelas técnicas, universidades, centros de capacitación, empresas u organizaciones que necesiten mayor escala o quieran apropiarse de la tecnología, existen dos modalidades comerciales: **uPLC PRO institucional** y **adquisición con exclusividad (cesión total de derechos)**.

### ¿Qué incluyen las opciones PRO y exclusiva?
- **Despliegue multiplataforma (PC y Web):** herramientas y entornos preparados para ejecutarse tanto de forma local en equipos de escritorio como integrados en plataformas web institucionales.
- **Desarrollo a medida y funcionalidades a pedido:** diseño personalizado de placas, interfaces, identidad visual, bloques, protocolos, integraciones y flujos específicos según el plan de estudios, banco de pruebas o requerimiento técnico.
- **Cesión integral del producto *(opción exclusiva)*:** transferencia total de derechos de uso, modificación, distribución y explotación bajo marca propia.

Para cotizaciones, demos institucionales, propuestas de adquisición o requerimientos a medida: **ETI Patagonia** — `prof.martintorres@educ.ar`.

---

# Introducción

El campo de la automatización y control por instrumental, es un campo muy amplio y si bien, hasta hoy en día siguen
evolucionando con las nuevas innovaciones tecnológicas, los principios del control, son siempre los mismos. Los avances en
la tecnología software, nos han demostrado más de una vez, que los intérpretes de lenguaje son una estrategia para poder
tener las herramientas a la mano a un bajo coste y un resultado bastante satisfactorio.
Con la siguiente aplicacion y curso en pdf que sume a modo de manual y curso de programacion en LADDER, pretendo introducirlos en los principios básicos del control, mediante las lógicas de contactos y bloques de funciones que tiene nuestra aplicación uPLC.
uPLC es una herramienta de ingeniería desarrollada por ETI Patagonia diseñada para cerrar la brecha entre la programación 
industrial y la electrónica embebida. Esta aplicación permite a usuarios y estudiantes diseñar sistemas de control mediante 
Lógica de Contactos (Ladder) y convertirlos automáticamente en código ejecutable (.ino) para plataformas Arduino Nano (Proximamente daremos el link del hardware).
Esta versión optimiza el flujo de trabajo al automatizar la gestión de archivos y mejorar la precisión de las instrucciones analógicas,
permitiendo que un diseño visual se transforme en un proyecto de firmware completo en segundos.

Como ya mencioné en reiteradas ocasiones, el campo de la automatización y control, es un campo muy amplio al igual que el campo de la instrumentación. Este sistema de control de procesos, no tuvo su origen cuando aparecieron en el mercado los PLC. En si, no voy a
emplazarme hasta aquellas épocas para contarles con detalles cual fue su evolución, pero tratare de esforzarme y ser breve para crearles una noción básica. 
Esta es una ciencia que hace su aparición mucho antes de que el hombre descubriera la electricidad; si bien era bastante precaria, el ingenio del hombre, lo llevo a conocer y estudiar otras ciencias para aprender a emplearlas en sus automatismos (leyes de la física tales
como palancas, poleas, niveles y hasta presión y caudal).
La automatización, hasta hoy en día fue evolucionando con las nuevas innovaciones tecnológicas hasta tener lo que llamamos controladores lógicos programables de la era análoga-digital; pero hasta hace tan solo unas décadas atrás, el hombre implementa su ingenio nuevamente, y descubre que controlando el paso de la energía, se puede hacer automatismos con lógicas cableadas y contactos.
Los 1eros PLC, eran sencillamente eso, inmensos tableros llenos de relay y cables que estaban armados de tal manera que daban una secuencia de permisos y condiciones para funcionar. Si bien eran muy lentos en el diseño y armado, también tenía la contra de que si se
quería reformar su lógica de funcionamiento, había que arrancar prácticamente desde cero. A este tipo de sistemas, se los denomina: “Automatización con lógicas de contactos”.
Con la aparición de nuevos instrumentos y procesadores electrónicos, esas inmensas estructuras de relay, se fueron achicando y simplificando, hasta llegar a lo que hoy en día conocemos como: “Controladores Lógicos Programables”

---

# Videos de uPLC

## Video de la primera versión de uPLCv5 LADDER

[![Ver video: uPLC](https://img.youtube.com/vi/C1CCBDz9oY0/hqdefault.jpg)](https://www.youtube.com/watch?v=C1CCBDz9oY0)
[![Ver en YouTube](https://img.shields.io/badge/▶_Ver_demo-YouTube-red)](https://www.youtube.com/watch?v=C1CCBDz9oY0)

## Video de la primera versión de uPLCv5 PRO2 (LADDER):

[![Ver video: uPLC LADDER v5PRO2](https://img.youtube.com/vi/LDoTzRIjKo0/hqdefault.jpg)](https://www.youtube.com/watch?v=LDoTzRIjKo0)

[![Ver en YouTube](https://img.shields.io/badge/▶_Ver_demo-YouTube-red)](https://www.youtube.com/watch?v=LDoTzRIjKo0)

## uPLCv5 PRO2 VideoConferencia WhatsappVideo:

[![Ver video: uPLC LADDER v5PRO2](https://img.youtube.com/vi/Q_LXs3Se8us/hqdefault.jpg)](https://www.youtube.com/watch?v=Q_LXs3Se8us)

[![Ver en YouTube](https://img.shields.io/badge/▶_Ver_demo-YouTube-red)](https://www.youtube.com/watch?v=Q_LXs3Se8us)

## Video de la primera versión de uPLCv6 Blocks

[![Ver video: uPLC](https://img.youtube.com/vi/49mqdL1b_lU/hqdefault.jpg)](https://www.youtube.com/watch?v=49mqdL1b_lU)
[![Ver en YouTube](https://img.shields.io/badge/▶_Ver_demo-YouTube-red)](https://www.youtube.com/watch?v=49mqdL1b_lU)

## Video de "Como funciona mi programa? (uPLCv6 Blocks)

[![Ver video: uPLC](https://img.youtube.com/vi/yl1cWZaNmpY/hqdefault.jpg)](https://www.youtube.com/watch?v=yl1cWZaNmpY)
[![Ver en YouTube](https://img.shields.io/badge/▶_Ver_demo-YouTube-red)](https://www.youtube.com/watch?v=yl1cWZaNmpY)

## Video de uPLCv6 Blocks creando "Juegos"

[![Ver video: uPLC](https://img.youtube.com/vi/15fIcUH5IJs/hqdefault.jpg)](https://www.youtube.com/watch?v=15fIcUH5IJs)
[![Ver en YouTube](https://img.shields.io/badge/▶_Ver_demo-YouTube-red)](https://www.youtube.com/watch?v=15fIcUH5IJs)

## Video de la segunda version de uPLCv6 Blocks
[![Ver video: uPLC](https://img.youtube.com/vi/N7N2FZKEy5g/hqdefault.jpg)](https://www.youtube.com/watch?v=N7N2FZKEy5g)
[![Ver en YouTube](https://img.shields.io/badge/▶_Ver_demo-YouTube-red)](https://www.youtube.com/watch?v=N7N2FZKEy5g)

## Video de la ultima version de uPLCv7 Blocks

[![Ver video: uPLC Blocks v7](https://img.youtube.com/vi/Baprgv4Q7E4/hqdefault.jpg)](http://www.youtube.com/watch?v=Baprgv4Q7E4&t)
[![ver en YouTube](https://img.shields.io/badge/▶_Ver_demo-YouTube-red)](https://www.youtube.com/watch?v=Baprgv4Q7E4&t)

---

## Instalacion:

- Descarga el ultimo instalador actualizado 👉 [Instalador](https://github.com/ETI-PATAGONIA-AR/uPLC/tree/main/INSTALADOR)
- Descarga 👉 [uPLCv5 LADDER](https://github.com/ETI-PATAGONIA-AR/uPLC/tree/main/uPLC_v5)
- Descarga 👉 [uPLCv5 PRO2 LADDER](https://github.com/ETI-PATAGONIA-AR/uPLC/tree/main/uPLC_v5PRO2)
- Descarga 👉 [uPLCv6 BLOCKS](https://github.com/ETI-PATAGONIA-AR/uPLC/tree/main/uPLC_v6)
- Descarga 👉 [uPLCv7 BLOCKS](https://github.com/ETI-PATAGONIA-AR/uPLC/tree/main/uPLC%20Blocks%20v7)

> ***NOTA:*** *Solo las versiones uPLCv5/v5PRO2 y v6 requieren de ejecutar primero el instalador universal antes de ejecutar las aplicaciones; La version v7 ya viene con todo instalado internamente y portable*

## Videos instalacion paso a paso: 

[![Ver video: uPLC Blocks v7](https://img.youtube.com/vi/SgLuKywte3E/maxresdefault.jpg)](https://www.youtube.com/watch?v=SgLuKywte3E)
[![ver en YouTube](https://img.shields.io/badge/▶_Ver_demo-YouTube-red)](https://www.youtube.com/watch?v=SgLuKywte3E)

[![Ver video: uPLC Blocks v7](https://img.youtube.com/vi/SyF9M_ifWmI/maxresdefault.jpg)](https://www.youtube.com/watch?v=SyF9M_ifWmI)
[![ver en YouTube](https://img.shields.io/badge/▶_Ver_demo-YouTube-red)](https://www.youtube.com/watch?v=SyF9M_ifWmI)

---

## Por qué Arduino:
La selección de Arduino como núcleo de uPLC responde a una visión estratégica: convertir la complejidad industrial en accesibilidad universal. A diferencia de entornos cerrados o más complejos como CCS, PBP o ASM, Arduino ha derribado las barreras de entrada al
mundo de los microcontroladores.

---

## Elegimos esta plataforma por tres pilares clave:
- Escalabilidad y Costos: Hardware accesible que permite prototipar a bajo costo y escalar a soluciones industriales competitivas.
 Soporte Global: Una comunidad masiva y documentación inagotable que garantizan la sostenibilidad del proyecto a largo plazo.
- Reducción de la Brecha Digital: Es la herramienta que mejor comunica el mundo académico con el profesional.

Mi más sincero agradecimiento a Massimo Banzi, David Cuartielles, Tom Igoe, Gianluca Martino y David Mellis. Su visión no solo creó una placa, sino un lenguaje universal que hoy nos permite llevarte este interprete para la programación de un control lógico programable (PLC) a tu aula y cada escritorio mediante uPLC.

---

## 🆕 Curso Manual de uPLC v5 (LADDER):

1. ✅ el nuevo manual que adjunto, inicia con un breve curso de programación ladder, y con ejemplos prácticos les enseño a usar cada modulo de función de uPLC.

<img width="303" height="429" alt="eBook_1" src="https://github.com/user-attachments/assets/08143343-571c-4278-baed-fc7b7bb8dfd4" />
<img width="305" height="431" alt="eBook_2" src="https://github.com/user-attachments/assets/0c611627-e288-4638-82e9-f22707b53d3d" />
<img width="305" height="431" alt="eBook_3" src="https://github.com/user-attachments/assets/ffd868cd-2083-4990-9dc0-f51d29bb30c0" />
<img width="305" height="431" alt="eBook_4" src="https://github.com/user-attachments/assets/a32f61e6-0acd-4aad-b13f-32941dbccb77" />

---

## 🆕 Curso Manual de uPLC Blocks v6:

1. ✅ el nuevo manual que adjunto, inicia con un breve curso de programación blocks, y con ejemplos prácticos les enseño a usar cada modulo de función de uPLC.

<img width="305" height="431" alt="Block_1" src="https://github.com/user-attachments/assets/163d8f28-3eb7-4c0b-9e9c-27402a795d52" />
<img width="305" height="431" alt="Block_2" src="https://github.com/user-attachments/assets/038183b6-183c-4522-9e81-6c046aeded4c" />
<img width="305" height="431" alt="Block_3" src="https://github.com/user-attachments/assets/d90c5f19-7941-4396-b46e-11e682d7a935" />
<img width="305" height="431" alt="Block_4" src="https://github.com/user-attachments/assets/c7bd9ca5-df9d-4d34-8d19-816f4a06de51" />

---

## 🆕 Curso Manual de uPLC Blocks v7:

1. ⏳ Proximamente, adjuntaremos los manuales de uPLCv7 Blocks para saber como incorporar las mini APPs con tu Arduino, y el manual para los que quieran crear sus propias extensiones y darle mas vida a uPLC.

---

## Un proyecto para compartir

Nacido en **ETI Patagonia** junto con otras iniciativas educativas, el repositorio busca bajar la barrera de entrada entre el taller, el aula y los microcontroladores, manteniendo un lenguaje reconocible para quien ya opera equipos.

**La meta no es que todos sean programadores. La meta es que nadie se quede afuera.**

---

## Contacto

**ETI Patagonia** — `prof.martintorres@educ.ar`

<img width="1344" height="756" alt="000" src="https://github.com/user-attachments/assets/eba1cf69-8b57-464d-b4dd-c516d7ebbf31" />

***entra en las carpetas de cada version y descargalos gratuitamente***

<img width="935" height="391" alt="e_book_uPLC" src="https://github.com/user-attachments/assets/b2f5c9c5-4906-4d7f-973d-3da76ca0347b" />
