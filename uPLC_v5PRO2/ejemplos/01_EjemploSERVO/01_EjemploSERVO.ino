// ================================================================
// uPLCv5 — Sketch generado automáticamente
// ETI Patagonia - prof.martintorres@educ.ar
// Proyecto: 01_EjemploSERVO
// ================================================================

// HARDWARE: Arduino NANO
// Entradas  → I1=D2  I2=D4  I3=D5  I4=D6  I5=D7  I6=D8  I7=D9
// Salidas   → Q1=D13 Q2=D14 Q3=D15 Q4=D16 Q5=D17 Q6=D3(PWM)
// Analógicas→ A0=A6  A1=A7  (resolución 10 bits, mapeada a 0-255)
// RS485     → RX=D10(RO) TX=D11(DI) DE/RE=D12 (Modbus RTU)
// Display LCD→ I2C en A4(SDA) y A5(SCL) - Dirección 0x27

#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <Servo.h>

LiquidCrystal_I2C lcd(0x27, 20, 4);

// === Bits de Memoria (M0..M9) ===
bool M0 = false, M1 = false, M2 = false, M3 = false, M4 = false, M5 = false, M6 = false, M7 = false, M8 = false, M9 = false;

// === Variables (V0..V9) ===
uint16_t V0 = 0, V1 = 0, V2 = 0, V3 = 0, V4 = 0, V5 = 0, V6 = 0, V7 = 0, V8 = 0, V9 = 0;

// === Registros Modbus (MB0..MB9) ===
uint16_t MB0 = 0, MB1 = 0, MB2 = 0, MB3 = 0, MB4 = 0, MB5 = 0, MB6 = 0, MB7 = 0, MB8 = 0, MB9 = 0;

// === Salidas Digitales ===
bool Q1=false, Q2=false, Q3=false, Q4=false, Q5=false;
uint8_t Q6 = 0;

// === Variables Servo ===
Servo servo_q6;
uint16_t servo_angle = 90;

void setup() {
  Serial.begin(9600);

  lcd.init();
  lcd.backlight();
  lcd.clear();

  // Entradas digitales
  pinMode(2, INPUT);  // I1
  pinMode(4, INPUT);  // I2
  pinMode(5, INPUT);  // I3
  pinMode(6, INPUT);  // I4
  pinMode(7, INPUT);  // I5
  pinMode(8, INPUT);  // I6
  pinMode(9, INPUT);  // I7

  // Salidas digitales
  pinMode(13, OUTPUT); // Q1
  pinMode(14, OUTPUT); // Q2
  pinMode(15, OUTPUT); // Q3
  pinMode(16, OUTPUT); // Q4
  pinMode(17, OUTPUT); // Q5
  pinMode(3, OUTPUT); // Q6

  // === Setup Servo ===
  servo_q6.attach(3, 500, 2500);  // Q6 = D3 (PWM), rango 500-2500us
  servo_q6.write(90);
}

void loop() {

  // === Leer Entradas Digitales ===
  bool I1 = digitalRead(2); // D2
  bool I2 = digitalRead(4); // D4
  bool I3 = digitalRead(5); // D5
  bool I4 = digitalRead(6); // D6
  bool I5 = digitalRead(7); // D7
  bool I6 = digitalRead(8); // D8
  bool I7 = digitalRead(9); // D9

  // === Leer Entradas Analógicas (mapeadas 0-255) ===
  uint8_t A0 = (uint8_t)map(analogRead(A6), 0, 1023, 0, 255);
  uint8_t A1 = (uint8_t)map(analogRead(A7), 0, 1023, 0, 255);

  // === Lógica Ladder ===

  // [1] On-Off
  bool _r0 = ((!I1));
  // Display LCD Personalizado
  if (_r0) {
    lcd.clear();
    lcd.setCursor(0, 0);
    lcd.print("-- Demo CtrlSERVO --");
    lcd.setCursor(0, 1);
    lcd.print("--------------------");
    lcd.setCursor(0, 2);
    lcd.print("--------------------");
    lcd.setCursor(0, 3);
    lcd.print("--------------------");
  }

  // [2] Rung 2
  bool _r1 = false;

  // [3] Rung 3
  bool _r2 = ((!I1) && (V0 == 90));
  // Control Servo PWM (valor directo en grados)
  if (_r2) {
    int _servo_deg = constrain(V0, 0, 180);
    servo_q6.write(_servo_deg);
    servo_angle = _servo_deg;
  }

  // [4] Rung 4
  bool _r3 = (I1);
  M0 = _r3;

  // [5] Rung 5
  bool _r4 = ((A0 > 0));
  if (_r4) {
    V0 = map(A0, 0, 255, 0, 180);
  }

  // [6] Rung 6
  bool _r5 = (M0);
  // Display LCD Personalizado
  if (_r5) {
    lcd.clear();
    lcd.setCursor(0, 0);
    lcd.print("-- Demo CtrlSERVO --");
    lcd.setCursor(0, 1);
    lcd.print("A0= "+String(A0)+"");
    lcd.setCursor(0, 2);
    lcd.print("Angulo= "+String(V0)+"");
    lcd.setCursor(0, 3);
    lcd.print("--------------------");
  }

  // [7] Rung 7
  bool _r6 = (M0);
  // Control Servo PWM (valor directo en grados)
  if (_r6) {
    int _servo_deg = constrain(V0, 0, 180);
    servo_q6.write(_servo_deg);
    servo_angle = _servo_deg;
  }

  // === Escribir Salidas ===
  digitalWrite(13, Q1); // Q1
  digitalWrite(14, Q2); // Q2
  digitalWrite(15, Q3); // Q3
  digitalWrite(16, Q4); // Q4
  digitalWrite(17, Q5); // Q5
  // Q6 se controla por Servo (no usar analogWrite)

  // Display LCD Custom (usar bloque DISPLAY_LCD_STD para ver I/O)
  delay(900);
}
