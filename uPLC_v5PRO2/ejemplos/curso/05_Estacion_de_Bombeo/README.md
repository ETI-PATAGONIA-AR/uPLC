# 05 - Estación de Bombeo con Histéresis y Display LCD

**Aplicación industrial:** Control de nivel de tanque de agua con bomba.
Usa histéresis para evitar oscilaciones: bomba ON cuando nivel < 50,
bomba OFF cuando nivel > 200. Display LCD muestra datos en tiempo real.
Sistema usado en torres de enfriamiento, cisternas, pozos.

## Lógica del programa (7 rungs que interactúan)
1. **Enable:** I1 -> M0 (habilita todo el sistema)
2. **SET_VAR:** A0 (sensor nivel) -> V0; A1 (temp) -> V1
3. **LCD_CUSTOM:** Muestra {A0}, {A1}, {Q1}, {Q2} c/500ms
4. **SET histéresis:** V0 < 50 -> M1 = 1 (bomba ON)
5. **RESET histéresis:** V0 > 200 -> M1 = 0 (bomba OFF)
   - COIL_NC: cuando cond=true, RESET (apaga M1)
6. **Bomba:** M1 -> Q1
7. **Alarma:** V0 < 10 -> Q2 (nivel crítico, fuga o bloqueo)

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Enable | Interruptor ON/OFF sistema |
| A0 (A6)  | Nivel | Sensor ultrasónico/pot 0-255 |
| A1 (A7)  | Temperatura | LM35 o NTC (0-255) |
| Q1 (D13) | Bomba | Relé bomba agua |
| Q2 (D14) | Alarma nivel crítico | LED rojo + buzzer |
| LCD I2C  | Display | 20x4, SDA=A4, SCL=A5 |

## Diagrama de flujo
```
A0──> V0
     ├──[CMP_LT V0<50]──(SET)──M1──(Q1 Bomba)
     └──[CMP_GT V0>200]──(RST)──M1
A0──[ADC]──[DISPLAY_LCD_CUSTOM]
```

## Histéresis
```
Q1 ON  |‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾|___________________|‾‾‾‾‾‾‾‾‾‾‾
Nivel  0──50──100──150──200──255
        ON↑                  ↓OFF
```

## Para probar
1. Activar I1 -> LCD muestra datos, V0 = A0
2. Girar potenciómetro A0 < 50 -> Q1 ON (bomba llena)
3. Girar A0 > 200 -> Q1 OFF (tanque lleno)
4. Girar A0 < 10 -> Q2 ON (alarma nivel crítico)
5. Observar que Q1 no oscila entre 50 y 200 (histéresis estable)

## Práctica
Agregar INC/DEC para ajustar setpoints desde pulsadores:
INC(V0) con I2 sube setpoint ON, DEC(V0) con I3 baja.
Agregar CTU C0 que cuente cuantos ciclos de bombeo se realizan.
