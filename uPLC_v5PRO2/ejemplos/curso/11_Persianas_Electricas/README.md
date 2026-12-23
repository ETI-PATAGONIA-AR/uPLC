# 11 - Control de Persianas Eléctricas con Enclavamiento

**Aplicación domótica:** Control de persiana motorizada con subir/bajar,
fines de carrera, enclavamiento (nunca subir y bajar simultáneamente),
protección por tiempo (30s máx) y parada de emergencia.
Sistema usado en persianas motorizadas, toldos, puertas seccionales.

## Lógica del programa (6 rungs que interactúan)
1. **Subir:** I1 AND NC(I4 limit sup) AND NC(M1 enclave) AND auto-ret M0
2. **Bajar:** I2 AND NC(I5 limit inf) AND NC(M0 enclave) AND auto-ret M1
3. **Q1 motor subir:** M0 AND NC(M1) - enclavamiento total
4. **Q2 motor bajar:** M1 AND NC(M0) - enclavamiento total
5. **TON 30s:** M0 -> TON 30s protección sobre-esfuerzo
6. **Paro emergencia:** T0 OR I3 -> COIL_NC M0 + M1 (apaga todo)

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Subir | Pulsador NA |
| I2 (D4)  | Bajar | Pulsador NA |
| I3 (D5)  | Paro emergencia | Pulsador NC |
| I4 (D6)  | Limit superior | Final de carrera NC |
| I5 (D7)  | Limit inferior | Final de carrera NC |
| Q1 (D13) | Motor subir | Relé sentido subida |
| Q2 (D14) | Motor bajar | Relé sentido bajada |

## Diagrama
```
I1──[NC I4]──[NC M1]──[NO M0]──M0──[NC M1]──(Q1 Subir)
I2──[NC I5]──[NC M0]──[NO M1]──M1──[NC M0]──(Q2 Bajar)
                                    M0──[TON 30s]──T0──┬──[OR_A]──RST M0
                                                      │
                                                 I3──┴──[OR_B]
```

## Para probar
1. Pulsar I1 -> Q1 activo (persiana sube)
2. I4 (limit superior) se activa -> Q1 se desactiva
3. Pulsar I2 -> Q2 activo (persiana baja)
4. I5 (limit inferior) se activa -> Q2 se desactiva
5. Pulsar I1 e I2 juntos -> ninguno se activa (enclavamiento)
6. Dejar subiendo >30s -> T0 corta (protección)

## Práctica
Agregar paro intermedio: I3 como pulsador NC que para en cualquier posición.
Agregar posición vía INC/DEC: INC(V0) cuando Q1, DEC(V0) cuando Q2.
CMP_EQ(V0,n) para posiciones predefinidas.
