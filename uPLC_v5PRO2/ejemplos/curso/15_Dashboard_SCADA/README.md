# 15 - Dashboard SCADA (Supervisión y Control)

**Aplicación industrial:** Interfaz SCADA bidireccional entre el uPLC y
una PC. El PLC envía estado completo y recibe comandos del Dashboard.
Incluye: monitoreo de variables, control PWM, alarmas locales y remotas.
Usado en sistemas SCADA industriales con Node-RED, LabVIEW, etc.

## Lógica del programa (8 rungs que interactúan)
1. **Enable:** I1 -> M0
2. **DASHBOARD:** Comunicación bidireccional con PC
3. **SET_VAR:** A0 -> V0 (nivel), A1 -> V1 (temp)
4. **PWM:** Q5 = V0 (controlable desde dashboard)
5. **CMP_GT:** V0 > 200 -> Q2 alarma nivel
6. **CMP_GT:** V1 > 230 -> Q3 alarma temperatura
7. **LCD_CUSTOM:** Display local del sistema

## Conexiones
| Terminal | Señal | Descripción |
|----------|-------|-------------|
| I1 (D2)  | Enable | ON/OFF sistema |
| A0 (A6)  | Nivel | Sensor nivel tanque |
| A1 (A7)  | Temperatura | Sensor motor |
| Q5 (D17) | PWM motor | Velocidad motor |
| Q2 (D14) | Alarma nivel | LED rojo |
| Q3 (D15) | Alarma temp | LED rojo |
| USB      | Dashboard | Serial nativo |

## Protocolo Dashboard
El dashboard envía (cada 100ms):
```
IN:D0=1,D1=0,D2=1,D3=0,D4=0,D5=0|OUT:Q1=128,Q2=1,Q3=0|ANA:A0=128,A1=0
```

Comandos desde Dashboard:
```
SET:Q5=255  → PWM al máximo
FORCE:I1=1  → Fuerza entrada virtual
```

## Para probar
1. Activar I1 -> Dashboard conectado
2. Abrir software uPLCv5 -> panel Dashboard
3. Ver A0, A1, Q2, Q3 en tiempo real
4. Desde Dashboard, cambiar Q5 -> motor cambia velocidad
5. Superar V0>200 o V1>230 -> alarmas Q2/Q3

## Práctica
Agregar widgets en Dashboard: barra de progreso para V0,
indicador LED para Q2/Q3, control deslizante para Q5.
Agregar INC/DEC para cambiar setpoint desde dashboard.
