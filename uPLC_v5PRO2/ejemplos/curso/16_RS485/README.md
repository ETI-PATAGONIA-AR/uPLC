# 16 - RS485 Comunicación entre Placas (Maestro/Esclavo)

**Aplicación industrial:** Comunicación RS485 entre dos uPLC.
El MAESTRO (addr 00) lee un potenciómetro en A0, envía el valor
como tag "A" al ESCLAVO 01. El esclavo recibe y controla un PWM.
A su vez, el esclavo responde con tag "B" que el maestro usa
para activar una alarma. Sistema usado en: plantas distribuidas,
control de conveyors, estaciones remotas.

## Archivos separados
Este ejemplo genera:
- `16_RS485.uplc` = programa combinado (solo referencia)
- `16_RS485_Master.uplc` = programa del maestro
- `16_RS485_Slave.uplc` = programa del esclavo

## Lógica Maestro (dirección 00)
1. RS485_ADDR: Configura dirección 00 (Master)
2. SET_VAR: A0 -> V0 (potenciómetro local)
3. RS485_TX: Envía tag "A" = V0 al esclavo 01
4. RS485_RX: Recibe tag "B" del esclavo en V1
5. CMP_GT: V1 > 128 -> Q1 alarma

## Lógica Esclavo (dirección 01)
1. RS485_ADDR: Configura dirección 01
2. RS485_RX: Recibe tag "A" del master en V2
3. PWM: Q5 = V2 (PWM controlado remotamente)
4. RS485_TX: (opcional) Envía tag "B" de vuelta

## Conexiones RS485
| Placa | RO (RX) | DI (TX) | DE/RE | Alimentación |
|-------|---------|---------|-------|-------------|
| Master | D10 | D11 | D12 | 5V |
| Slave | D10 | D11 | D12 | 5V |
| - | A-A | B-B | GND-GND | entre placas |

## Protocolo
- Master envía: `@01A\n` (solicita tag A al esclavo 01)
- Esclavo responde: `A:valor\n`
- Master envía: `@01B\n` (solicita tag B)
- Esclavo responde: `B:valor\n`

## Para probar
1. Cargar Master en uPLC #1, Slave en uPLC #2
2. Conectar RS485 A-A, B-B, GND-GND
3. Master: variar A0 -> envía a esclavo
4. Esclavo: Q5 cambia según valor recibido
5. Esclavo también responde con tag B
6. Master: si V1>128 -> Q1 activa

## Práctica
Agregar un tercer esclavo como dirección 02.
El maestro envía diferentes tags a cada esclavo.
Cada esclavo controla un PWM diferente (Q4, Q5, Q6).
Agregar LCD_CUSTOM en el maestro para ver datos.
