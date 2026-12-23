# 04 - Arranque Estrella-Delta con Protecciones

**Aplicación industrial:** Arranque de motor trifásico en estrella-delta.
El motor arranca en estrella (Q1) por 3 segundos, pausa 500ms, y luego
pasa a delta (Q2) para régimen permanente. Incluye enclavamiento entre
estrella y delta (nunca ambas activas) y monitor de sincronía XNOR.

## Lógica del programa (6 rungs que interactúan)
1. **Marcha/Paro:** I1 marcha (auto-retención M0), I2 paro (corte M0)
2. **TON 3s:** M0 -> TON 3s -> M1 (estrella por 3 segundos)
3. **TOFF 500ms:** T0 expira -> espera 500ms -> T1 (pausa seguridad)
4. **Estrella:** M1 AND NC(Q2) -> Q1 (enclavamiento: no Q2 si Q1=1)
5. **Delta:** T1_done AND NC(Q1) -> Q2 (enclavamiento: no Q1 si Q2=1)
6. **Monitor XNOR:** M0 vs Q2. Si coinciden -> Q3 (OK). Si no -> falla

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Marcha | Pulsador NA |
| I2 (D4)  | Paro | Pulsador NC |
| Q1 (D13) | Contactor Estrella | KM1 |
| Q2 (D14) | Contactor Delta | KM2 |
| Q3 (D15) | LED Monitor OK | Indica sincronía correcta |

## Diagrama temporal
```
I1:       |‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾|
M0:       |‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾|
Q1 Est:   |‾‾‾‾‾|___                    (3s)
T1:             |___|‾‾‾               (500ms gap)
Q2 Delta:            |‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾
Q3 OK:    |‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾|
```

## Para probar
1. Pulsar I1 (marcha) -> Q1 (estrella) se activa por 3s
2. A los 3.5s Q2 (delta) se activa (con pausa de 500ms)
3. Q3 (OK) = 1 porque M0 y Q2 coinciden (ambos = 1)
4. Pulsar I2 (paro) -> Q2 se desactiva, OK se desactiva
5. Si Q1 y Q2 se activaran juntos -> cortocircuito! El enclavamiento lo evita.

## Práctica
Agregar I3 como guardamotor (NC, protege sobrecarga). Agregar CTU C0
que cuente cuantos arranques se realizan. Agregar SIGNAL_LAMP Q4 que
parpadee si hay falla en la sincronía (Q3=0 y M0=1).
