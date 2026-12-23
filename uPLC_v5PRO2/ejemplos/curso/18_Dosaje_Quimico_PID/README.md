# 18 - Dosaje Químico Proporcional con PID

**Aplicación industrial:** Sistema de dosificación química proporcional
controlado por PID. El caudal de proceso (A0) es la variable controlada,
el PID calcula la dosis necesaria, y las operaciones matemáticas
ajustan la señal para la bomba dosificadora. Display LCD muestra todo.
Usado en: tratamiento de aguas, industria química, farmacéutica.

## Lógica del programa (10 rungs que interactúan)
1. **Enable:** I1 -> M0
2. **SET_VAR:** A0 (caudal) -> V0, A1 (concentración) -> V1
3. **PID:** V2 = salida PID, SP=150, PV=A0, Kp=1.5, Ki=0.3, Kd=0.05
4. **MUL:** V3 = V2 * 2 (ganancia)
5. **SUB:** V4 = V3 - 10 (offset calibración)
6. **PWM:** Q5 = V4 (bomba dosificadora)
7. **CMP_GT:** V2 > 220 -> Q1 alarma sobre-dosis
8. **CMP_LT:** V2 < 20 -> Q2 alarma bajo-dosis
9. **DIV:** V5 = V4 / 2 (atenuación visual LCD)
10. **LCD_CUSTOM:** SP, PV, PID, DOSIS, ALARMAS

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Enable | ON/OFF dosificación |
| A0 (A6)  | Caudal proceso | Sensor caudal 4-20mA |
| A1 (A7)  | Concentración | Sensor químico |
| Q5 (D17) | Bomba dosificadora | PWM bomba peristáltica |
| Q1 (D13) | Alarma sobre-dosis | LED + buzzer |
| Q2 (D14) | Alarma bajo-dosis | LED + buzzer |

## Diagrama de proceso
```
      ┌─────────┐  V2    ┌──────┐  V3    ┌──────┐  V4    ┌──────┐
A0 ──>│   PID   │──┬──>│ MUL │──┬──>│ SUB │──┬──>│ PWM │──> Q5
      │SP=150   │  │   │ *2  │  │   │ -10 │  │   │     │
      │Kp=1.5   │  │   └──────┘  │   └──────┘  │   └──────┘
      │Ki=0.3   │  │   V2        │   V4        │
      │Kd=0.05  │  │   │         │   │         │
      └─────────┘  │   ▼         │   ▼         │
                   │  [CMP>220]  │  [DIV /2]   │
                   │   │         │   │         │
                   │  (Q1 ALARMA)│  V5 ──> LCD │
                   │            │            │
                   └────────────┴────────────┘
```

## Para probar
1. Activar I1 -> PID comienza control
2. Variar A0 (caudal) -> PID ajusta V2
3. Matemáticas transforman V2 -> V3 -> V4 -> Q5 PWM
4. V2 > 220 -> Q1 alarma sobre-dosis
5. V2 < 20 -> Q2 alarma bajo-dosis
6. LCD muestra toda la cadena de señales

## Práctica
Agregar MAP para escalar el sensor 0-255 a caudal real L/min.
Agregar INC/DEC para modificar SP desde pulsadores (I2, I3).
Agregar CTU C0 que cuente litros dosificados (integrando V4).
