// ================================================================
// uPLCv5 — Sketch generado automáticamente
// ETI Patagonia - prof.martintorres@educ.ar
// Proyecto: 02_Control_Temperatura_ADC
// ================================================================

// HARDWARE: Arduino NANO
// Entradas  → I1=D2  I2=D4  I3=D5  I4=D6  I5=D7  I6=D8  I7=D9
// Salidas   → Q1=D13 Q2=D14 Q3=D15 Q4=D16 Q5=D17 Q6=D3(PWM)
// Analógicas→ A0=A6  A1=A7  (resolución 10 bits, mapeada a 0-255)
// RS485     → RX=D10(RO) TX=D11(DI) DE/RE=D12 (Modbus RTU)
// Display LCD→ I2C en A4(SDA) y A5(SCL) - Dirección 0x27

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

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
  bool _r0 = (I1);
  // Display LCD Personalizado
  if (_r0) {
    lcd.clear();
    lcd.setCursor(0, 0);
    lcd.print("-- Demo CtrlTEMP --");
    lcd.setCursor(0, 1);
    lcd.print("T ALTA= "+String(Q1)+"  T BAJA= "+String(Q2)+"");
    lcd.setCursor(0, 2);
    lcd.print("PWM= "+String(V1)+"");
    lcd.setCursor(0, 3);
    lcd.print("Q3= "+String(Q3)+"");
  }

  // [2] Leer sensor temperatura A0 y guardar en V0
  bool _r1 = ((A0 > 0));
  if (_r1) V0 = (A0);

  // [3] Leer potenciometro A1 (setpoint) y guardar en V1
  bool _r2 = ((A1 > 0));
  if (_r2) V1 = (A1);

  // [4] Si temperatura en rango valido (8-200), PWM con duty de V1
  bool _r3 = ((V0 > 20) && (V0 < 180) && I1 && M0);
  if (_r3) Q6 = (uint8_t)(V1);

  // [5] Alarma temperatura alta (>180)
  bool _r4 = ((V0 > 180) && I1);
  Q1 = _r4;

  // [6] Alarma temperatura baja (<20)
  bool _r5 = ((V0 < 40) && I1);
  Q2 = _r5;

  // [7] Control manual: boton I1 activa salida Q3
  bool _r6 = (I1);
  Q3 = _r6;

  // [8] Histeresis
  bool _r7 = (I1 && (V0 < A1-10) && (!M1));
  M0 = _r7;

  // [9] Histeresis
  bool _r8 = (I1 && (V0 > A1+5));
  M1 = _r8;

  // [10] Llamado encendido CALDERA
  bool _r9 = (I1 && M0);
  Q4 = _r9;

  // === Escribir Salidas ===
  digitalWrite(13, Q1); // Q1
  digitalWrite(14, Q2); // Q2
  digitalWrite(15, Q3); // Q3
  digitalWrite(16, Q4); // Q4
  digitalWrite(17, Q5); // Q5
  analogWrite(3, Q6); // Q6 PWM

  // Display LCD Custom (usar bloque DISPLAY_LCD_STD para ver I/O)
  delay(900);
}
