# 12 - Control de Aforo con Contador de Personas

**Aplicación industrial/domótica:** Control de acceso con conteo bidireccional
de personas. Sensores de entrada y salida mantienen C0 actualizado.
Cuando el aforo llega al 90% (45 pers) -> pre-alarma.
Cuando llega al 100% (50 pers) -> alarma máxima, cierre acceso.
Usado en gimnasios, discotecas, auditorios, transporte público.

## Lógica del programa (6 rungs que interactúan)
1. **CTU:** I1 (sensor entrada) incrementa C0 hasta 50
2. **CTD:** I2 (sensor salida) decrementa C0
3. **CMP_GT:** C0 > 45 -> Q1 pre-alarma (aforo casi lleno)
4. **CMP_GT:** C0 >= 50 -> Q2 alarma máxima
5. **SIGNAL_LAMP:** Q2 -> Q3 baliza parpadea 300ms/300ms
6. **CMP_EQ:** C0 = 0 -> Q4 local vacío

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Sensor entrada | Fotoeléctrico/barrera NA |
| I2 (D4)  | Sensor salida | Fotoeléctrico/barrera NA |
| Q1 (D13) | Pre-alarma 90% | LED amarillo |
| Q2 (D14) | Alarma máxima | LED rojo + relé cierre |
| Q3 (D15) | Baliza emergencia | Señal intermitente |
| Q4 (D16) | Local vacío | LED verde |

## Diagrama
```
I1 Entrada ──[CTU C0 50]──> C0++
I2 Salida  ──[CTD C0 50]──> C0--
                              │
                    ┌─────────┼─────────┐
                    ▼         ▼         ▼
              [CMP>45]   [CMP>=50]  [CMP=0]
                  │          │          │
               (Q1 Pre)   (Q2 Max)   (Q4 Vacio)
                              │
                         [SIGNAL Q3]
```

## Para probar
1. Pulsar I1 (entra persona) -> C0++
2. Pulsar I2 (sale persona) -> C0--
3. Cuando C0 > 45 -> Q1 pre-alarma
4. Cuando C0 >= 50 -> Q2 alarma, Q3 parpadea
5. Cuando C0 = 0 -> Q4 vacío

## Práctica
Agregar I3 como reset manual (CTR C0). Agregar LCD que muestre:
"Personas: {C0}/50 | Estado: {texto}". Usar CMP_EQ para rangos
intermedios: 0-10 "Poco", 11-30 "Normal", 31-45 "Ocupado".
