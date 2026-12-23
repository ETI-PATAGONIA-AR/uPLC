# 17 - Sistema de Alarma Completo con Reporte Serial

**Aplicación domótica/industrial:** Sistema de alama integral con 2 zonas,
4 sensores, armado remoto, confirmación de 5s, conteo de eventos,
reporte serial a PC y display LCD. Integra todos los conceptos del curso.
Usado en sistemas de seguridad profesional (DSC, Paradox, Bosch).

## Lógica del programa (8 rungs que interactúan)
1. **Zona 1:** I1 (puerta) OR I2 (ventana) -> M0
2. **Zona 2:** I3 (movimiento) OR I4 (humo) -> M1
3. **Disparo:** (M0 OR M1) AND I5 (armado) -> M2
4. **CTU:** M2 cuenta eventos de alarma en C0
5. **TON 5s:** M2 -> 5s de confirmación -> M3
6. **Sirena:** T0 done -> Q1 (alarma confirmada)
7. **SERIAL_TX:** Reporta estado cada 10s a PC
8. **LCD:** Muestra zona, armado, eventos

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Z1 Puerta | Sensor magnético NA |
| I2 (D4)  | Z1 Ventana | Sensor magnético NA |
| I3 (D5)  | Z2 Movimiento | Sensor PIR NA |
| I4 (D6)  | Z2 Humo | Detector humo NA |
| I5 (D7)  | Armado | Llave interruptor |
| Q1 (D13) | Sirena | Relé sirena 12V |
| Q3 (D15) | Señalización | (de SIGNAL_LAMP) |

## Diagrama de flujo
```
I1──┬──[OR_A]──Z1 M0──┬──[OR_A]──┬──[I5 Armado]──M2──[TON 5s]──T0──(Q1 Sirena)
I2──┴──[OR_B]─┘       │          │
I3──┬──[OR_A]──Z2 M1──┴──[OR_B]──┘              │
I4──┴──[OR_B]─┘                                  └──[CTU C0]──(Cuenta eventos)
                                                  └──[SERIAL_TX]──(Reporte PC)
```

## Para probar
1. Activar I5 (armar sistema)
2. Activar I1 (abrir puerta) -> M2 alarma
3. 5s después -> Q1 sirena suena
4. CTU cuenta 1 evento
5. PC recibe reporte serial cada 10s
6. LCD muestra estado en tiempo real

## Práctica
Agregar TOFF 30s para entrada (como ejemplo 02). Agregar I6 como
código de desarme (usando CMP_EQ con V0 para código numérico).
Agregar Q2 como señalización de sistema armado.
