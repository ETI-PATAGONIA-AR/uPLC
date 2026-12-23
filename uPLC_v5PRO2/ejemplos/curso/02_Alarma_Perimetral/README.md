# 02 - Alarma Perimetral con Temporizadores de Entrada/Salida

**Aplicación domótica:** Sistema de alarma para hogar con tres zonas de detección,
armado/desarmado, retardo de salida (3s) y entrada (10s). Sistemas usados en
alarmas DSC, Paradox, etc.

## Lógica del programa (6 rungs que interactúan)
1. **OR_JCT:** I1 (puerta) OR I2 (ventana) OR I3 (movimiento) -> M0
2. **AND serie:** M0 AND I4 (armado) -> M1 (detección en curso)
3. **TON 3s:** Al armar (flanco I4), da 3s para salir de casa -> M2
4. **TOFF 10s:** Cuando detecta intrusión, da 10s para desarmar -> T1
5. **Sirena:** T1 activa AND NO en retardo salida -> Q1
6. **LED armado:** I4 armado AND NO en retardo -> Q2

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Puerta | Sensor magnético NA |
| I2 (D4)  | Ventana | Sensor magnético NA |
| I3 (D5)  | Movimiento | Sensor PIR NA |
| I4 (D6)  | Armado | Llave/Llave interruptor |
| Q1 (D13) | Sirena | Sirena 12V con relé |
| Q2 (D14) | LED Armado | Indicador rojo |

## Diagrama de flujo
```
I1──┬──[OR_A]──M0──[I4 Armado]──M1──[TOFF 10s]──T1──[NC M2]──(Q1 Sirena)
I2──┤
I3──┴──[OR_B]

I4 Armado──[TON 3s]──M2──[NC M2]──(Q2 LED Armado)─┐
                                                     └── bloquea sirena
```

## Para probar
1. Activar I4 (armar) -> Q2 titila 3s (retardo salida), luego Q2 fijo
2. Abrir I1 (puerta) -> suena Q1 después de 10s (retardo entrada)
3. Desactivar I4 antes de 10s -> Q1 NO suena (desarmó a tiempo)
4. Repetir sin desarmar -> Q1 suena a los 10s

## Práctica
Agregar una cuarta zona I5 (sensor de humo). Cambiar retardo salida a 10s y
retardo entrada a 30s. Agregar CTU que cuenta la cantidad de intrusiones.
