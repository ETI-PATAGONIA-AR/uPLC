# uPLC v5 PRO2

## ⚡ Modo Ladder + Dashboard/SCADA: del tablero al monitoreo en tiempo real

Versión avanzada y expandida de **uPLC**, pensada para quienes ya trabajan con lógica de relés, PLCs o tableros industriales y ahora suman supervisión visual y carga directa desde la misma aplicación. Mantiene el enfoque Ladder para pasar a microcontroladores sin empezar de cero, e incorpora un **Dashboard/SCADA** armable por arrastrar y soltar (monitoreo de sensores, estados digitales/analógicos, forzado de actuadores y botones/consignas virtuales) junto con **compilación y subida directa a la placa**.

<img width="1365" height="719" alt="uPLCv5PRO2_LADDER" src="https://github.com/user-attachments/assets/f5b2fbae-697d-40a1-92db-9191ceea8f81" />

<img width="1365" height="718" alt="uPLCv5PRO2_DASHBOARD" src="https://github.com/user-attachments/assets/2b2366c1-b7a9-431e-b998-9f3afa223a25" />

## Videos de esta version:

[![Ver video: uPLC LADDER v5PRO2](https://img.youtube.com/vi/LDoTzRIjKo0/hqdefault.jpg)](https://www.youtube.com/watch?v=LDoTzRIjKo0)

[![Ver en YouTube](https://img.shields.io/badge/▶_Ver_demo-YouTube-red)](https://www.youtube.com/watch?v=LDoTzRIjKo0)


[![Ver video: uPLC LADDER v5PRO2](https://img.youtube.com/vi/Q_LXs3Se8us/hqdefault.jpg)](https://www.youtube.com/watch?v=Q_LXs3Se8us)

[![Ver en YouTube](https://img.shields.io/badge/▶_Ver_demo-YouTube-red)](https://www.youtube.com/watch?v=Q_LXs3Se8us)

---

⬇️ **Descargar** 👉 [⬇️ uPLC LADDER v5PRO2](https://drive.google.com/file/d/1vaHHAvSLVClM6QJzUR3TL7sgyPg4oxuL/view?usp=sharing)

---

## Elementos y funciones disponibles en uPLC v5 PRO2

| Categoría / Elemento | Descripción / Alcance |
|----------|-------------|
| **Entradas** | `C_NO`, `C_NC`, `ADC` |
| **Entradas avanzadas** | Interrupción (`NA_I1` / `NC_I1`) |
| **Salidas** | `COIL_NA`, `COIL_NC`, `COIL_RM`, `PWM` |
| **Actuadores** | `SERVO`, `Motor PAP`, `PID` |
| **Temporizadores** | `TON`, `TOF`, `DELAY` |
| **Contadores** | `CTU`, `CTD`, `CTR` |
| **Comparadores** | `CMP_GT`, `CMP_LT`, `CMP_EQ` |
| **Lógica** | `AND`, `OR`, `NOT` |
| **Matemáticas** | `ADD`, `SUB`, `MUL`, `DIV`, `MAP`, `PID` |
| **Variables** | `V0/9`, `M0/9`, `C0/9`, `MB0/9` |
| **Comunicación** | `RS232` + `RS485 Modbus` |
| **Display** | LCD `20x4 I2C` (modos `I/O` y `Custom`) |

---

## Hardware Compatible (v5 PRO2)

- 4 salidas multifunción: `PWM`, `SERVO`, `Motor PAP`, `DIG`
- 7 salidas digitales
- 2 entradas `ADC`
- 6 entradas digitales
- 1 entrada con interrupción (`NA_I1` / `NC_I1`)
- Comunicación `RS232` + `RS485 Modbus`
- Variables / registros declarados: `V0/9`, `M0/9`, `C0/9`, `MB0/9`
- Display LCD `20x4 I2C` con modos `I/O` y `Custom`

<img width="656" height="619" alt="570546956-cdef1875-237e-40d4-a2ae-8b6ee202cb1a" src="https://github.com/user-attachments/assets/20230713-1206-4928-9e39-c3b8f88e3f56" />

<img width="809" height="689" alt="570547061-c38c6cb8-3e8a-41b8-955d-9b668b87bc50" src="https://github.com/user-attachments/assets/e841c94b-3249-42a2-8475-3b8af1603f18" />

<img width="684" height="654" alt="570547123-1df96635-5805-4548-b157-f8a4c84b3d90" src="https://github.com/user-attachments/assets/a81bd126-846e-4f80-b8ae-d40068cd59f1" />

---

### Novedades clave en uPLC v5 PRO2
1. ✅ **Dashboard / SCADA drag-and-drop**: pantalla de supervisión para monitorear sensores, ver estados digitales/analógicos, forzar actuadores y operar botones o consignas virtuales.
2. ✅ **Compilación y carga directa**: compilar y subir programas a la placa uPLC desde la misma aplicación.
3. ✅ **Entradas de interrupción**: soporte para `NA_I1` / `NC_I1`.
4. ✅ **Control de actuadores expandido**: integración de `SERVO`, `Motor PAP` y `PID` (además de `MAP` en el bloque matemático).
5. ✅ **Doble canal serie / bus industrial**: `RS232` + `RS485 Modbus`.
6. ✅ **LCD 20x4 I2C multimodo**: operación en modo `I/O` y modo `Custom`.

---

## Un proyecto para compartir

Al igual que las ediciones anteriores de uPLC y otras herramientas de **ETI Patagonia**, el objetivo es sostener un entorno accesible para escuelas técnicas, capacitación, laboratorios y bancos de prueba reales, sin perder el lenguaje que ya maneja el técnico en campo.

**La meta no es que todos sean programadores. La meta es que nadie se quede afuera.**

---

## Contacto

**ETI Patagonia** - prof.martintorres@educ.ar
