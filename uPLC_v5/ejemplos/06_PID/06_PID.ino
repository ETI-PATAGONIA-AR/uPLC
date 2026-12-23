// ================================================================
// uPLCv5 — Sketch generado automáticamente
// ETI Patagonia - prof.martintorres@educ.ar
// Proyecto: Sin Nombre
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

// === Variables PID ===
float _pid_integral = 0.0;
float _pid_prev_error = 0.0;
unsigned long _pid_prev_time = 0;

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

  _pid_prev_time = millis();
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

  // [1] Control PWM con ADC
  bool _r0 = (I1 && (A0 > 0));
  if (_r0) Q6 = (uint8_t)(A0);

  // [2] Control PWM con ADC y PID
  bool _r1 = (I2 && (A1 > 0));
  if (_r1) {
    unsigned long _now = millis();
    float _dt = (_now - _pid_prev_time) / 1000.0f;
    if (_dt > 0.1f) _dt = 0.1f;
    if (_dt > 0) {
      float _err = (float)(128) - (float)(A1);
      _pid_integral += _err * _dt;
      if (_pid_integral > 255.0f) _pid_integral = 255.0f;
      if (_pid_integral < -255.0f) _pid_integral = -255.0f;
      float _der = (_err - _pid_prev_error) / _dt;
      float _out = 2.0*_err + 0.5*_pid_integral + 0.1*_der;
      if (_out < 0) _out = 0; if (_out > 255) _out = 255;
      V1 = (uint16_t)_out;
      _pid_prev_error = _err; _pid_prev_time = _now;
    }
  } else { _pid_integral=0; _pid_prev_error=0; _pid_prev_time=millis(); }

  // [3] Respuesta de salida PWM con PID
  bool _r2 = (I2);
  if (_r2) Q6 = (uint8_t)(V1);

  // === Escribir Salidas ===
  digitalWrite(13, Q1); // Q1
  digitalWrite(14, Q2); // Q2
  digitalWrite(15, Q3); // Q3
  digitalWrite(16, Q4); // Q4
  digitalWrite(17, Q5); // Q5
  analogWrite(3, Q6); // Q6 PWM

  // === Actualizar Display LCD (Estandar) ===
  lcd.clear();
  lcd.setCursor(0, 0); lcd.print("I1 2 3 4 5 6 7 A0");
  lcd.setCursor(17, 0); lcd.print(A0, DEC);
  lcd.setCursor(0, 1); lcd.print(" ");
  lcd.print(I1?"1":"0"); lcd.print(" ");
  lcd.print(I2?"1":"0"); lcd.print(" ");
  lcd.print(I3?"1":"0"); lcd.print(" ");
  lcd.print(I4?"1":"0"); lcd.print(" ");
  lcd.print(I5?"1":"0"); lcd.print(" ");
  lcd.print(I6?"1":"0"); lcd.print(" ");
  lcd.print(I7?"1":"0");
  lcd.setCursor(15, 1); lcd.print("A1");
  lcd.setCursor(17, 1); lcd.print(A1, DEC);
  lcd.setCursor(0, 2); lcd.print("Q1 2 3 4 5 6   PWM");
  lcd.setCursor(18, 2);
  uint8_t duty = map(Q6, 0, 255, 0, 99);
  if (duty < 10) lcd.print("0");
  lcd.print(duty, DEC);
  lcd.setCursor(0, 3); lcd.print(" ");
  lcd.print(Q1?"1":"0"); lcd.print(" ");
  lcd.print(Q2?"1":"0"); lcd.print(" ");
  lcd.print(Q3?"1":"0"); lcd.print(" ");
  lcd.print(Q4?"1":"0"); lcd.print(" ");
  lcd.print(Q5?"1":"0"); lcd.print(" ");
  lcd.print((Q6>0)?"1":"0");

  delay(100);
}
