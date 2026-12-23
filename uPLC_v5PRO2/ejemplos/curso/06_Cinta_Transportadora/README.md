# 06 - Cinta Transportadora Clasificadora

**Aplicación industrial:** Cinta transportadora que cuenta piezas. Cada 12
piezas buenas se completa un lote y se activa una baliza intermitente.
Si una pieza pesa más de lo normal (A0 > 200), se rechaza (Q2).
Sistema usado en líneas de producción, embotellado, envasado.

## Lógica del programa (6 rungs que interactúan)
1. **Enable:** I1 -> M0
2. **CTU:** I2 (sensor pieza) -> C0 cuenta hasta 12
3. **CMP_GT:** A0 (peso/tamaño) > 200 -> Q2 rechazo
4. **AND_JCT:** C0 completo AND NC(Q2) sin rechazo -> M1 lote bueno
5. **SIGNAL_LAMP:** M1 -> Q3 parpadea 500ms/500ms
6. **CTR:** I3 resetea contador manualmente

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Enable | ON/OFF línea |
| I2 (D4)  | Sensor pieza | Fotoeléctrico NA |
| I3 (D5)  | Reset lote | Pulsador NA |
| A0 (A6)  | Peso/tamaño | Sensor analógico |
| Q2 (D14) | Rechazo | Actuador expulsión |
| Q3 (D15) | Baliza lote | Señal intermitente |
| C0       | Contador | 12 piezas por lote |

## Diagrama
```
I2──[CTU C0 12]──C0──┬──[AND_A]──M1──[SIGNAL_LAMP]──(Q3 Baliza)
                      │
               NC Q2──┴──[AND_B]
A0──[CMP_GT 200]──(Q2 Rechazo)
```

## Para probar
1. Activar I1 -> línea habilitada
2. Pulsar I2 doce veces -> C0_done = 1 -> M1 = 1 -> Q3 parpadea
3. Pulsar I3 (reset) -> C0 vuelve a 0, Q3 se apaga
4. Si A0 > 200 con I2 -> Q2 se activa (rechazo), y ese pulso no cuenta
   como pieza buena para el lote (porque en AND_JCT, NC(Q2) = 0)

## Práctica
Agregar un segundo contador CTD C1 que cuente piezas rechazadas.
AND_JCT entre C0 (lote bueno) y C1 (umbral rechazos) para alarma.
Agregar LCD_CUSTOM que muestre el conteo actual de C0 y C1.
