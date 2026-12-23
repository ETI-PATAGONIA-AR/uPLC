# 14 - Comunicación Serial con Control Remoto

**Aplicación industrial:** Adquisición de datos y control remoto vía
puerto serial. El PLC envía variables periódicamente (TX) y recibe
comandos (RX) para controlar salidas en tiempo real.
Usado en SCADA, adquisición de datos, monitoreo remoto.

## Lógica del programa (6 rungs que interactúan)
1. **Enable:** I1 -> M0
2. **SET_VAR:** A0 -> V0, A1 -> V1 (lectura sensores)
3. **SERIAL_TX:** Envía I1,V0,V1,Q1,Q2 cada 2000ms a 9600 baud
4. **SERIAL_RX:** Recibe comandos V2,V3 desde PC
5. **PWM:** Q4 = V2 (control remoto de velocidad)
6. **CMP_GT:** V3 > 200 -> Q1 alarma remota

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Enable | ON/OFF comunicaciones |
| A0 (A6)  | Sensor 1 | Variable proceso |
| A1 (A7)  | Sensor 2 | Variable proceso |
| Q4 (D16) | PWM remoto | Control desde PC |
| Q1 (D13) | Alarma remota | LED alarma |
| USB      | Serial | 9600 baud, 8N1 |

## Formato Serial TX
```
I1=1,V0=128,V1=200,Q1=0,Q2=0
```

## Comandos Serial RX
```
V2=150  → Asigna 150 a V2
V3=255  → Asigna 255 a V3
```

## Para probar
1. Activar I1 -> TX empieza a enviar datos cada 2s
2. Abrir monitor serial: se ven los datos entrantes
3. Enviar "V2=128" -> PWM Q4 se activa al 50%
4. Enviar "V3=220" -> Q1 alarma remota = 1
5. Variar A0 -> los valores en TX cambian

## Práctica
Desde Python:
```python
import serial
ser = serial.Serial('COM3', 9600)
# Leer datos
while True:
    line = ser.readline().decode().strip()
    print(line)
# Escribir comando
ser.write(b'V2=200,V3=0\n')
```
Agregar LCD_CUSTOM que muestre los valores recibidos V2 y V3.
