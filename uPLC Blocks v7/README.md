# uPLC Blocks v7 🎮🤖

**Programá con bloques el mundo real (Arduino) y el mundo de la pantalla (juegos, voz, cámara), todo en una sola aplicación.**



**\[!\[Ver video: uPLC Blocks v7](https://img.youtube.com/vi/Baprgv4Q7E4/maxresdefault.jpg)](http://www.youtube.com/watch?v=Baprgv4Q7E4\&t)**

**Link directo al video en youtube: https://www.youtube.com/watch?v=Baprgv4Q7E4\&t**



> 📌 Aplicación de escritorio para \*\*Windows 10 / 11 (64 bits)\*\*. Portable: no necesita instalar Python ni tener internet para funcionar.

\---

## ⬇️ Descarga

👉 **(PEGAR AQUÍ el enlace de descarga de Google Drive)**

El archivo es un ZIP con todo adentro (la aplicación, Python portable, librerías y unos 50 ejemplos).

\---

## 🚀 Cómo empezar (3 pasos)

1. **Desbloquear el ZIP** (solo si lo bajaste de internet): clic derecho sobre el ZIP → *Propiedades* → tildar **Desbloquear** → *Aceptar*.
2. **Descomprimir** en una carpeta simple, por ejemplo `C:\\ETI\_Patagonia` (sin acentos y **no** dentro de Dropbox ni OneDrive, porque pueden bloquear la cámara y el micrófono).
3. **Preparar la computadora (una sola vez):** doble clic en `INSTALAR\_REQUISITOS.bat`. Si Windows pide permiso de administrador, tocá **Sí**.

Cuando termine, abrí uPLC con **`uPLCv7.bat`**.

💡 **Recomendación:** hacé clic derecho sobre `uPLCv7.bat` → *Enviar a* → *Escritorio (crear acceso directo)* y usá siempre ese acceso directo. Así no necesitás volver a entrar a la carpeta.

### Si Windows muestra "Windows protegió su PC"

Tocá **Más información** → **Ejecutar de todas formas**. Aparece porque uPLC todavía no tiene firma digital; no es un virus.

### Si algo no anda

Abrí **`uPLCv7\_debug.bat`**: muestra una ventana negra con los mensajes de error. Sacale una foto o copiá el texto y mandalo a soporte.

\---

## 🧩 Qué es uPLC Blocks v7

uPLC v7 sigue la idea de las versiones anteriores (bloques que se encastran, sin escribir código), pero suma un segundo mundo de trabajo. El editor tiene **dos solapas**:

|Solapa|Para qué sirve|Dónde corre el programa|
|-|-|-|
|**🖥️ miniAPP**|Crear juegos y aplicaciones en pantalla, con controles, voz, cámara y comunicación con el Arduino|En la computadora, dentro del **lienzo**|
|**🔌 ARDUINO**|Armar el programa de la placa con bloques y generar el código `.ino`|En la placa Arduino|

Cada solapa tiene sus propios bloques y **no se mezclan**: lo que armás en ARDUINO no se ejecuta en el lienzo, y al revés. Los dos mundos se comunican por **cable USB** o por **Bluetooth (HC-05)**.

### El lienzo

Es la pantalla donde "pasa" la miniAPP: sprites, fondos, juegos, paneles de control, pantallas de texto. Se abre desde el editor con **Ver lienzo** y el botón **Ejecutar en lienzo** corre el programa.

\---

## 🔌 Extensiones

Las extensiones agregan bloques nuevos. Se activan o se apagan desde la pestaña **Extensiones** del editor y solo aparecen sus bloques cuando están activadas.

|Extensión|Qué agrega|
|-|-|
|🎛️ **Controles en pantalla**|Pulsadores, llaves, deslizadores, perillas, LEDs, pantalla de texto y **flechas ▲▼◀▶** para manejar un robot. También recuerda los "toques" cortos de los pulsadores|
|📡 **Serie / Bluetooth**|Conexión con el Arduino por cable USB o Bluetooth, envío y recepción de datos con nombre|
|🗣️ **Escuchar (STT)**|Convierte la voz en texto. Con internet usa Google; sin internet usa un modelo local (Vosk) si está disponible. Incluye "hay una frase nueva"|
|🔊 **Hablar (TTS)**|La computadora lee textos en voz alta|
|📷 **Cámara (visión)**|Detección de manos, rostros, gestos, colores y objetos con la webcam|
|🕹️ **Joystick Arduino**|Usa un joystick conectado al Arduino dentro de los juegos|
|📹 **ESP32-CAM**|Imagen de una cámara ESP32-CAM como fuente de video *(en pruebas)*|

\---

## 📚 Ejemplos incluidos

Desde el editor, botón **Abrir…** y elegís una carpeta de `ejemplos`. Los nombres te dicen de qué se trata:

* **`ARDU\_…`** programas para la placa Arduino: LED, botón, semáforo, LCD, motores, servos, piano, melodías, juegos, sensores, riego, tanque y cisterna, sistema integrado...
* **`APP\_…`** miniAPPs en el lienzo: joystick en pantalla, panel con LED, pulsador y llave, deslizador y perilla, juegos para esquivar.
* **`CAM\_…`** ejemplos con la cámara: contar dedos, mover con la mano, detectar objetos, contar rostros.
* **`STT\_…`**, **`TTS\_…`**, **`TTSySTT\_…`** voz: escuchar, hablar y eco de voz.
* **`ARDU\_APP\_…`** proyectos que combinan la miniAPP y el Arduino (por ejemplo, luces controladas con voz y pulsadores).
* **`ARDU\_RC\_1\_flechas\_bluetooth`** primer proyecto de **auto RC**: se maneja con las flechas del lienzo por Bluetooth *(en pruebas)*.

\---

## 🧰 Qué necesitás

* Windows 10 u 11, 64 bits.
* Unos 2 GB libres en el disco (el ZIP pesa cerca de 600 MB y descomprimido ocupa alrededor de 1,3 GB).
* Un Arduino UNO / Nano y cable USB (solo para la solapa ARDUINO y los proyectos con placa).
* Opcional: webcam, micrófono, módulo Bluetooth HC-05.
* El **Arduino IDE** para cargar en la placa los sketch que genera uPLC (botón **Generar .ino**).

\---

## 🗂️ Qué hay dentro de la carpeta

```
uPLCv7\_Blocks/
  uPLCv7.bat                  abre uPLC
  uPLCv7\_debug.bat            abre uPLC con ventana de mensajes (para soporte)
  INSTALAR\_REQUISITOS.bat     prepara la PC (una sola vez)
  regenerar\_editor.bat        solo para quien modifica uPLC
  ejemplos/                   proyectos de ejemplo
  extensiones/                una carpeta por extensión
  runtime/python/             Python portable (no hay que instalar nada)
  main.py, core/, gui/, lienzo/, uplc/, vision/   código de la aplicación
```

\---

## 🛠️ Para quienes quieren modificar uPLC

El código está abierto (licencia MIT). Cada extensión es una carpeta dentro de `extensiones/` con un `extension.json` (qué sensores, comandos y bloques ofrece) y un `api.py` (lo que hace). Después de cambiar algo dentro de `gui/`, ejecutá `regenerar\_editor.bat` para rearmar el editor.

\---

## 🤝 Un proyecto para compartir

uPLC nació en **ETI Patagonia** como herramienta pedagógica, pensada para escuelas, cursos de capacitación y talleres. La meta no es que todos sean programadores: **es que nadie se quede afuera.**

Más información para docentes en [Docentes](../Docentes/Readme.md).

## Soporte técnico

ETI Patagonia — prof.martintorres@educ.ar

## Licencia

MIT. Ver [LICENSE](../LICENSE).

