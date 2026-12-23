# 13 - Control de Temperatura con Ventilador PWM Proporcional

**Aplicación industrial:** Ventilador de refrigeración con velocidad
proporcional a la temperatura. Usa MAP para convertir el sensor 0-255
a porcentaje 0-100%. A 50% de temperatura el ventilador arranca, y
aumenta linealmente hasta 100% a máxima temperatura.
Usado en servidores, tableros eléctricos, equipos de climatización.

## Lógica del programa (7 rungs que interactúan)
1. **Enable:** I1 -> M0
2. **SET_VAR:** A0 -> V0 (lectura cruda temperatura)
3. **MAP:** V1 = map(V0, 0,255, 0,100) -> porcentaje
4. **CMP_GT:** V1 > 50 -> Q1 LED indicador ventilador activo
5. **PWM:** Q5 = V1 (velocidad proporcional a temp)
6. **CMP_GT:** V0 > 230 -> Q2 alarma sobrecalentamiento
7. **LCD_CUSTOM:** Muestra temp, fan%, alarma, enable

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Enable | ON/OFF ventilación |
| A0 (A6)  | Temp sensor | LM35/pot 0-255 |
| Q1 (D13) | LED Fan ON | Indicador activo |
| Q5 (D17) | PWM Ventilador | Ventilador DC PWM |
| Q2 (D14) | Alarma sobre-temp | LED rojo + buzzer |

## Curva de control
```
Vent 100% ┤████████████████
          ██
          ██
      50% ┤███ (Q1 ON)
          █████
       0% ┤██████████████████
          0  50  100  150  200  255 Temp
```

## Para probar
1. Activar I1 -> sistema habilitado
2. Variar A0 -> V1 cambia, ventilador acelera/desacelera
3. A0 < 128 (50%) -> Q1 OFF, ventilador mínimo
4. A0 > 128 -> Q1 ON, ventilador proporcional
5. A0 > 230 -> Q2 alarma

## Práctica
Agregar histéresis: CMP_LT(V1,"30") apaga ventilador y
CMP_GT(V1,"50") lo enciende. Agregar SUB que reste un offset
a la temperatura para calibrar el sensor.
