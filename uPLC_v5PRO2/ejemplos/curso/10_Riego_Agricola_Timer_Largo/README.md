# 10 - Temporizador Largo para Riego Agrícola

**Aplicación industrial:** Sistema de riego automático con timer de 60s
construido con bucle TON(5s) + CTU(12). Incluye sensor de lluvia (NC) y
sensor de humedad de suelo. Si llueve o el suelo está húmedo, no riega.
Técnica usada en plantas de tratamiento, riego agrícola, piscinas.

## Lógica del programa (7 rungs que interactúan)
1. **Enable:** I1 -> M0
2. **Permiso riego:** M0 AND NC(I2 lluvia) AND NC(I3 humedad) -> M1
3. **Bucle TON:** M1 AND NC(C0) -> TON 5s -> M2 (pulso cada 5s)
4. **CTU:** M2 cuenta C0 hasta 12 (12 pulsos x 5s = 60s)
5. **Válvula:** M1 -> Q1 (electroválvula abierta mientras M1=1)
6. **CTR:** C0_done -> resetea C0, ciclo recomienza
7. **LCD:** Muestra estado riego, conteo, sensores

## Diagrama temporal
```
M1:       |‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾|
T0:  _|‾|_|‾|_|‾|_|‾|_|‾|_... (12 veces, 5s c/u)
C0: [0]→[1]→[2]→...→[12]→[0]→[1]...
Q1: |‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾|  (60s total)
```

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Enable | Interruptor riego ON/OFF |
| I2 (D4)  | Sensor lluvia | NC: se abre cuando llueve |
| I3 (D5)  | Humedad suelo | NC: se abre cuando húmedo |
| Q1 (D13) | Electroválvula | Válvula solenoide 12V |
| LCD I2C  | Display | Estado del sistema |

## Para probar
1. Activar I1 -> M0=1. Si I2=0 (no lluvia) e I3=0 (suelo seco) -> M1=1
2. Q1 (válvula) se abre, riega por 60s
3. LCD muestra conteo C0/12
4. A los 60s, C0=12 -> CTR resetea -> ciclo recomienza
5. Activar I2 (simula lluvia) -> M1=0 -> Q1 cierra -> riego pausa

## Práctica
Cambiar TON a 10s y CTU a 36 para riego de 6 minutos.
Agregar un segundo temporizador para NOCHERiego: si I4=1 (modo noche),
el tiempo de riego se duplica (cambiar preset CTU).
