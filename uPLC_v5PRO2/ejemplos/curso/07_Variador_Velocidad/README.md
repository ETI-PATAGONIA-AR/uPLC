# 07 - Variador de Velocidad con Rampa y Acondicionamiento

**Aplicación industrial:** Variador de velocidad para motor DC con
acondicionamiento de señal. El potenciómetro da 0-127, se escala x2
para 0-254, con offset +1 para eliminar zona muerta del motor.
Display LCD muestra RPM y estado. Usado en cintas transportadoras,
extractores, mezcladores.

## Lógica del programa (6 rungs que interactúan)
1. **Marcha/Paro:** I1 con NO(M0) auto-ret -> M0; I2 (NC) -> para
2. **SET_VAR:** A0 (pot velocidad) -> V0
3. **MUL:** V1 = V0 * 2 (escala 0-127 a 0-254)
4. **ADD:** V2 = V1 + 1 (offset zona muerta)
5. **PWM:** Q4 = V2 (duty cycle motor)
6. **LCD_CUSTOM:** Muestra V2 (RPM), V0 (setpoint %), Q1, A1

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Marcha | Pulsador NA |
| I2 (D4)  | Paro | Pulsador NC |
| A0 (A6)  | Velocidad | Potenciómetro 10K |
| A1 (A7)  | Temperatura | Sensor motor LM35 |
| Q4 (D16) | PWM Motor | Driver puente H |
| Q1 (D13) | LED Marcha | Indicador verde |

## Diagrama de flujo de datos
```
A0 (0-127) ──> V0
                 │
                 └──[MUL *2]──> V1 (0-254)
                                    │
                                    └──[ADD +1]──> V2 (1-255)
                                                       │
                                                       └──[PWM]──> Q4 (Motor)
```

## Para probar
1. Pulsar I1 (marcha) -> M0 = 1, Q1 LED encendido
2. Girar potenciómetro A0 -> motor Q4 cambia velocidad
3. A0 = 0 -> V2 = 1 (offset) -> motor gira mínimo
4. A0 = 127 -> V2 = 255 -> velocidad máxima
5. Pulsar I2 (paro) -> M0 = 0, motor para
6. LCD muestra RPM en tiempo real

## Práctica
Agregar TON 5s como rampa de aceleración: cuando M0=1, usa un timer
para incrementar gradualmente V2. Agregar CMP_GT en A1 para alarma
por sobrecalentamiento del motor (Q2 alarma).
