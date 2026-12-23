# 01 - Prensa Hidráulica con Seguridad Dos Manos

**Aplicación industrial:** Prensa hidráulica que requiere AMBAS manos del operador
para activarse. Incluye anti-rebote mecánico (TON 500ms) y parada de emergencia.
Sistema utilizado en normas de seguridad ISO 13851.

## Lógica del programa (4 rungs que interactúan)
1. **TON anti-rebote:** I1 (mano izquierda) -> TON 500ms -> M0
   - Filtra rebotes mecánicos del pulsador
2. **AND_JCT:** M0 AND I2 (mano derecha) -> M1
   - Solo si ambas manos están presionadas simultáneamente
3. **Enclavamiento + Paro Emergencia:** M1 AND NC(I3) AND NO(Q1) -> Q1
   - I3 = parada de emergencia (NC: si se corta, desactiva)
   - NO(Q1) = auto-retención: la prensa se mantiene
4. **OR señalización:** I1 OR I2 -> Q2 (LED "Sistema OK")

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Mano izquierda | Pulsador NA |
| I2 (D4)  | Mano derecha | Pulsador NA |
| I3 (D5)  | Paro emergencia | Pulsador NC (rojo hongo) |
| Q1 (D13) | Electroimán prensa | Contactor prensa hidráulica |
| Q2 (D14) | LED sistema OK | Indicador verde |

## Diagrama de flujo
```
I1──[TON 500ms]──M0──┬──[AND_A]──M1──[NC I3]──[NO Q1]──(Q1 Prensa)
                      │
I2────────────────────┴──[AND_B]

I1──┬──[OR_A]──(Q2 LED OK)
I2──┴──[OR_B]
```

## Para probar
1. Pulsar solo I1 → Q2 se enciende, Q1 NO
2. Pulsar solo I2 → Q1 NO (falta I1+M0)
3. Pulsar I1 e I2 simultáneamente → Q1 se activa después de 500ms
4. Soltar I1 o I2 → Q1 se desactiva (sin enclavamiento de manos)
5. Pulsar I3 (paro) → Q1 se desactiva inmediatamente

## Práctica
Modificar el TON a 1000ms y observar el retardo. Agregar un contador CTU
que lleve la cuenta de ciclos de prensado (Q1 activaciones).
