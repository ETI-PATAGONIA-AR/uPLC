# 09 - Control PID de Temperatura con Setpoint Ajustable

**Aplicación industrial:** Control de temperatura en lazo cerrado con PID.
Setpoint ajustable mediante pulsadores INC/DEC. El PID calcula la salida
V0 que controla el PWM del calefactor Q5. Display LCD muestra SP, PV, OUT.
Sistema usado en hornos, estufas, fermentadores, pasterización.

## Lógica del programa (7 rungs que interactúan)
1. **Enable:** I1 -> M0 (habilita control PID)
2. **PID:** SP=128 (default), PV=A0 (sensor), Kp=2.0, Ki=0.5, Kd=0.1
3. **PWM:** Q5 = V0 (calefactor proporcional)
4. **INC:** I2 incrementa V1 (setpoint) en +5
5. **DEC:** I3 decrementa V1 (setpoint) en -5
6. **CMP_GT:** V0 > 230 -> Q2 alarma (PID al límite)
7. **LCD_CUSTOM:** Muestra SP, PV, OUT%, alarma

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Enable | ON/OFF control PID |
| I2 (D4)  | SP+ | Subir setpoint |
| I3 (D5)  | SP- | Bajar setpoint |
| A0 (A6)  | PV | Sensor temperatura (LM35) |
| Q5 (D17) | Calefactor | PWM salida control |
| Q2 (D14) | Alarma | LED sobre-temp |

## Diagrama de control
```
SP (128) ──┬──[PID]──V0──[PWM]──Q5 Calefactor
           │
PV (A0) ───┘
           │
           └── retroalimentación física (temp real)
```

## Sintonía
| Parámetro | Valor | Efecto |
|-----------|-------|--------|
| Kp = 2.0  | Proporcional | Reacciona al error actual |
| Ki = 0.5  | Integral | Elimina error estacionario |
| Kd = 0.1  | Derivativo | Anticipa cambios de temp |

## Para probar
1. Activar I1 -> PID comienza control
2. LCD muestra SP=128, PV≈temp actual, OUT=0-255
3. Cambiar PV (calentar sensor con dedo) -> OUT aumenta
4. Pulsar I2 -> SP sube, PID demanda más calor
5. Si OUT > 230 -> Q2 alarma sobre-temp
6. Pulsar I3 -> SP baja, PID reduce calor

## Práctica
Sintonizar el PID: comenzar con Kp=1.0, Ki=0, Kd=0 y aumentar gradualmente.
Agregar histéresis: cuando |SP-PV| < 5, deshabilitar PID temporalmente.
