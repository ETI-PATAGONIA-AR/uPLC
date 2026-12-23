# 08 - Semáforo Vehicular y Peatonal

**Aplicación industrial:** Control de semáforo completo con secuencia:
ROJO 8s → AMARILLO 2s → VERDE 8s → VERDE parpadea 2s → ROJO.
Incluye contador de ciclos y baliza de fin de ciclo.
Sistema usado en cruces vehiculares controlados por PLC.

## Lógica del programa (10 rungs que interactúan)
1. **Enable:** I1 -> M0 (inicia ciclo)
2-5. **Timers en cascada:** T0(8s)→T1(2s)→T2(8s)→T3(2s)→T4
6. **Q1 ROJO:** M0 AND NC(M2) = desde inicio hasta T1 done
7. **Q2 AMARILLO:** M1 AND NC(T1) = ventana de 2s entre T0 y T1
8. **Q3 VERDE:** T2 AND NC(M4) = 8s después de T1
9. **CTU:** M4 (fin ciclo) cuenta ciclos en C0
10. **SIGNAL:** M4 activa Q5 baliza 1s/1s

## Diagrama temporal
```
   0s    8s    10s   18s   20s
M0 |████████████████████████████████████
Q1 |███████████_________________________  ROJO 8s
Q2 |_______█████________________________  AMARILLO 2s
Q3 |_______________████████████_________  VERDE 8s
Q5 |_______________████████████_________  VERDE fijo
   |_____________________██__██__██___  VERDE parpadea
```

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Enable | Pulsador inicio ciclo |
| Q1 (D13) | ROJO vehicular | LED rojo 12V |
| Q2 (D14) | AMARILLO vehicular | LED amarillo 12V |
| Q3 (D15) | VERDE vehicular | LED verde 12V |
| Q5 (D17) | Baliza ciclo | Señal intermitente |

## Para probar
1. Pulsar I1 -> semáforo inicia ciclo completo
2. Observar secuencia ROJO->AMARILLO->VERDE->VERDE parp.
3. C0 cuenta cada ciclo completo
4. Q5 parpadea indicando fin de ciclo

## Práctica
Agregar I2 como pulsador peatonal que acorta el tiempo de VERDE a 3s
(detección de peatón esperando). Agregar I3 como sensor de tráfico
que extiende el VERDE si hay vehículos (NC I3 extiende T2).
