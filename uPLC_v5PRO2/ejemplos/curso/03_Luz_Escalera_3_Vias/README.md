# 03 - Luz Escalera 3 Vías con Apagado Automático

**Aplicación domótica:** Control de luz de escalera desde 3 puntos distintos
(3 vías). Cada vez que se pulsa CUALQUIER pulsador, la luz cambia de estado.
Si no se pulsa nada por 30 segundos, la luz se apaga automáticamente.
Ahorro energético típico en edificios y hoteles.

## Lógica del programa (5 rungs que interactúan)
1. **XOR I1 vs I2:** Piso 1 vs Piso 2. Si difieren -> M0
2. **XOR M0 vs I3:** Resultado anterior vs Piso 3. Si difieren -> M1
3. **Auto-retención:** M1 OR Q1 -> M2 (se mantiene aunque suelten pulsador)
4. **TOFF 30s:** M2 activa timer de apagado gradual -> T0
5. **Salida luz:** T0 activo -> Q1 (cuando T0 expira, Q1=0)

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Piso 1 | Pulsador NA |
| I2 (D4)  | Piso 2 | Pulsador NA |
| I3 (D5)  | Piso 3 | Pulsador NA |
| Q1 (D13) | Lámpara | Relé luz escalera |

## Diagrama de flujo
```
I1──[NC I2]──┬──[OR_A]──XOR──M0──[NC I3]──┬──[OR_A]──XOR──M1──┬──[OR_A]──M2──[TOFF 30s]──T0──(Q1 Luz)
I2──[NC I1]──┴──[OR_B]─┘   I3──[NC M0]──┴──[OR_B]─┘         Q1──┴──[OR_B]──┘
```

## Para probar
1. Pulsar I1 -> Q1 se enciende (cambia estado de 0 a 1)
2. Pulsar I2 -> Q1 se apaga (cambia de 1 a 0)
3. Pulsar I3 -> Q1 vuelve a encenderse
4. Esperar 30s sin pulsar nada -> Q1 se apaga sola
5. Pulsar I1 nuevamente -> Q1 enciende, ciclo recomienza

## Práctica
Cambiar TOFF a 60000 (1 min). Agregar un cuarto pulsador I4 y expandir la
lógica XOR. Agregar SIGNAL_LAMP Q2 como luz piloto que parpadea cuando
faltan 5s para el apagado.
