#==================================================================
# uPLC_v5/generator/motor_servo_blocks.py
# Generador de código para Motor PAP, Servo y Display LCD
#==================================================================

def generate_motor_pap_tb6600(cell_ref, cell_value):
    """
    Generar código para Motor PAP con driver TB6600
    Q6 = STEP/PUL (impulsos con TOF 1ms)
    Q7 = DIR (relé dirección)
    Q8 = ENABLE (relé enable)
    """
    if not cell_ref or not cell_value:
        return []
    
    # cell_ref = "M0" (variable de control)
    # cell_value = "100,1000" (pasos,velocidad_ms)
    
    código = [
        f"// ━━━ MOTOR PAP TB6600 ━━━",
        f"// Variable control: {cell_ref}",
        f"// Pin STEP: Q6 (D3 con TOF)",
        f"// Pin DIR: Q7 (relé)",
        f"// Pin ENA: Q8 (relé)",
        f"int motor_steps = 0;",
        f"int motor_target = {cell_value.split(',')[0] if ',' in str(cell_value) else '100'};",
        f"int motor_delay_ms = {cell_value.split(',')[1] if ',' in str(cell_value) else '1000'};",
        f"",
        f"void setup_motor_pap_tb6600() {{",
        f"  pinMode(3, OUTPUT);  // Q6 STEP",
        f"  pinMode(Q7, OUTPUT); // DIR relé",
        f"  pinMode(Q8, OUTPUT); // ENA relé",
        f"}}",
        f"",
        f"void motor_pap_tb6600_step(boolean fwd) {{",
        f"  if (fwd) digitalWrite(Q7, HIGH);  // Adelante",
        f"  else digitalWrite(Q7, LOW);       // Atrás",
        f"  ",
        f"  digitalWrite(Q8, HIGH);  // Enable",
        f"  ",
        f"  // Generar pulso STEP con TOF (1ms)",
        f"  digitalWrite(3, HIGH);",
        f"  delayMicroseconds(1000);",
        f"  digitalWrite(3, LOW);",
        f"  delayMicroseconds(1000);",
        f"  ",
        f"  delay(motor_delay_ms);",
        f"}}",
    ]
    return código


def generate_motor_pap_pololu(cell_ref, cell_value):
    """
    Generar código para Motor PAP con driver Pololu (A4988/DRV8825)
    Q6 = STEP (impulsos con TOF 1ms)
    Q7 = DIR (relé dirección)
    Q8 = ENABLE (relé enable)
    """
    if not cell_ref or not cell_value:
        return []
    
    código = [
        f"// ━━━ MOTOR PAP POLOLU (A4988/DRV8825) ━━━",
        f"// Variable control: {cell_ref}",
        f"// Pin STEP: Q6 (D3 con TOF)",
        f"// Pin DIR: Q7 (relé)",
        f"// Pin ENA: Q8 (relé)",
        f"int motor_steps = 0;",
        f"int motor_target = {cell_value.split(',')[0] if ',' in str(cell_value) else '100'};",
        f"int motor_delay_ms = {cell_value.split(',')[1] if ',' in str(cell_value) else '1000'};",
        f"",
        f"void setup_motor_pap_pololu() {{",
        f"  pinMode(3, OUTPUT);  // Q6 STEP",
        f"  pinMode(Q7, OUTPUT); // DIR relé",
        f"  pinMode(Q8, OUTPUT); // ENA relé",
        f"}}",
        f"",
        f"void motor_pap_pololu_step(boolean fwd) {{",
        f"  if (fwd) digitalWrite(Q7, HIGH);  // CW",
        f"  else digitalWrite(Q7, LOW);       // CCW",
        f"  ",
        f"  digitalWrite(Q8, LOW);   // Enable (activo bajo)",
        f"  ",
        f"  // Generar pulso STEP con TOF (1ms)",
        f"  digitalWrite(3, HIGH);",
        f"  delayMicroseconds(1000);",
        f"  digitalWrite(3, LOW);",
        f"  delayMicroseconds(1000);",
        f"  ",
        f"  delay(motor_delay_ms);",
        f"}}",
    ]
    return código


def generate_servo_pwm(cell_ref, cell_value):
    """
    Generar código para control SERVO PWM en Q6 (pin D3)
    Rango: 0-180 grados
    """
    if not cell_ref or not cell_value:
        return []
    
    código = [
        f"// ━━━ SERVO CONTROL PWM ━━━",
        f"// Pin PWM: Q6 (D3)",
        f"// Variable: {cell_ref} (ángulo 0-180)",
        f"#include <Servo.h>",
        f"",
        f"Servo servo_q6;",
        f"int servo_angle = {cell_value if str(cell_value).isdigit() else '90'};",
        f"",
        f"void setup_servo_pwm() {{",
        f"  servo_q6.attach(3);  // D3 = Q6",
        f"  servo_q6.write(90);  // Posición inicial",
        f"}}",
        f"",
        f"void set_servo_angle(int angle) {{",
        f"  angle = constrain(angle, 0, 180);",
        f"  servo_q6.write(angle);",
        f"  servo_angle = angle;",
        f"}}",
    ]
    return código


def generate_display_lcd_std():
    """
    Generar código para Display LCD I2C ESTÁNDAR
    Muestra: I/O Status, PWM, ADC A0, A1
    """
    código = [
        f"// ━━━ DISPLAY LCD I2C - ESTÁNDAR ━━━",
        f"// Muestra: Estado I/O, PWM, A0, A1",
        f"#include <Wire.h>",
        f"#include <LiquidCrystal_I2C.h>",
        f"",
        f"LiquidCrystal_I2C lcd(0x27, 16, 2);",
        f"",
        f"void setup_display_lcd_std() {{",
        f"  lcd.init();",
        f"  lcd.backlight();",
        f"  lcd.print(\"uPLC v5.1 READY\");",
        f"  delay(2000);",
        f"  lcd.clear();",
        f"}}",
        f"",
        f"void update_display_lcd_std() {{",
        f"  static unsigned long last_update = 0;",
        f"  if (millis() - last_update < 500) return;",
        f"  last_update = millis();",
        f"  ",
        f"  lcd.clear();",
        f"  ",
        f"  // Línea 1: I/O Status",
        f"  String line1 = \"I:\";",
        f"  for (int i = 1; i <= 7; i++) {{",
        f"    line1 += digitalRead(i) ? \"1\" : \"0\";",
        f"  }}",
        f"  line1 += \" Q:\";",
        f"  for (int i = 1; i <= 6; i++) {{",
        f"    // Aquí iría lectura de Q",
        f"  }}",
        f"  lcd.print(line1);",
        f"  ",
        f"  // Línea 2: PWM y ADC",
        f"  lcd.setCursor(0, 1);",
        f"  String line2 = \"PWM:\" + String(pwm_value) + \" A0:\" + String(analogRead(A0));",
        f"  lcd.print(line2);",
        f"}}",
    ]
    return código


def generate_display_lcd_custom(cell_ref, cell_value):
    """
    Generar código para Display LCD I2C PERSONALIZADO
    cell_value = "Pos: V0 mm,Estado: Q1"
    Muestra strings + variables del usuario
    """
    if not cell_ref or not cell_value:
        return []
    
    líneas = str(cell_value).split("|")  # Separadas por |
    
    código = [
        f"// ━━━ DISPLAY LCD I2C - PERSONALIZADO ━━━",
        f"// Muestra strings y variables del usuario",
        f"#include <Wire.h>",
        f"#include <LiquidCrystal_I2C.h>",
        f"",
        f"LiquidCrystal_I2C lcd(0x27, 16, 2);",
        f"",
        f"void setup_display_lcd_custom() {{",
        f"  lcd.init();",
        f"  lcd.backlight();",
        f"  lcd.print(\"uPLC v5.1\");",
        f"  delay(2000);",
        f"  lcd.clear();",
        f"}}",
        f"",
        f"void update_display_lcd_custom() {{",
        f"  static unsigned long last_update = 0;",
        f"  if (millis() - last_update < 500) return;",
        f"  last_update = millis();",
        f"  ",
        f"  lcd.clear();",
    ]
    
    # Línea 1 (si existe)
    if len(líneas) > 0:
        código.append(f"  // Línea 1")
        código.append(f"  String line1 = \"{líneas[0]}\";")
        código.append(f"  lcd.print(line1);")
    
    # Línea 2 (si existe)
    if len(líneas) > 1:
        código.append(f"  // Línea 2")
        código.append(f"  lcd.setCursor(0, 1);")
        código.append(f"  String line2 = \"{líneas[1]}\";")
        código.append(f"  lcd.print(line2);")
    
    código.append(f"}}")
    
    return código
