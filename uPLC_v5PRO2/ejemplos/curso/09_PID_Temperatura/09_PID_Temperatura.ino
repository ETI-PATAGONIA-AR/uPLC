// ================================================================
// uPLCv5PRO — Sketch generado automáticamente
// ETI Patagonia - prof.martintorres@educ.ar
// Proyecto: PID Temperatura con Setpoint Ajustable
// Hardware profile: NANO_PRO
// ================================================================

// HARDWARE: Arduino NANO 328P
// Entradas/Salidas mapeadas por perfil activo
// Analógicas→ A0=A6  A1=A7  (resolución 10 bits, mapeada a 0-255)
// RS485     → RX=D10(RO) TX=D11(DI) DE/RE=D12 (Modbus RTU)

#include <Wire.h>
#include <LiquidCrystal_I2C.h>
// Display LCD→ I2C en A4(SDA) y A5(SCL) - Dirección 0x27
LiquidCrystal_I2C lcd(0x27, 20, 4);


// ======= CONFIGURACIÓN AUTOMÁTICA =======
#define USE_ANALOG
// #define USE_PWM_Q1  // No usado
// #define USE_PWM_Q4  // No usado
// #define USE_PWM_Q3  // No usado
// #define USE_PWM_Q7  // No usado
// #define USE_INTERRUPT  // No usado
#define USE_LCD

// === Timing de actualización UI ===
unsigned long _lcd_last_update = 0;
unsigned long _dashboard_last_tx = 0;

// === Bits de Memoria (M0..M9) ===
bool M0 = false, M1 = false, M2 = false, M3 = false, M4 = false, M5 = false, M6 = false, M7 = false, M8 = false, M9 = false;

// === Variables (V0..V9) ===
uint16_t V0 = 0, V1 = 0, V2 = 0, V3 = 0, V4 = 0, V5 = 0, V6 = 0, V7 = 0, V8 = 0, V9 = 0;

// === Registros Modbus (MB0..MB9) ===
uint16_t MB0 = 0, MB1 = 0, MB2 = 0, MB3 = 0, MB4 = 0, MB5 = 0, MB6 = 0, MB7 = 0, MB8 = 0, MB9 = 0;

// === Entradas Digitales (reales) ===
uint8_t I1=0, I2=0, I3=0, I4=0, I5=0, I6=0;

// === Salidas Digitales ===
uint8_t Q1=0, Q2=0, Q3=0, Q4=0, Q5=0, Q6=0, Q7=0;

// === Override desde Dashboard (SCADA) ===
uint8_t O1=0, O2=0, O3=0, O4=0, O5=0, O6=0, O7=0;
uint8_t OP1=0, OP3=0, OP4=0, OP7=0;

// === Entradas Virtuales (desde Dashboard) ===
uint8_t VI1=0, VI2=0, VI3=0, VI4=0, VI5=0, VI6=0;
// === Variables PID ===
float _pid_integral = 0.0;
float _pid_prev_error = 0.0;
unsigned long _pid_prev_time = 0;

String _lcd_line[4];   // Buffer de lineas LCD para Dashboard
void setup() {
  Serial.begin(9600);

  lcd.init();
  lcd.backlight();
  lcd.clear();

  // Entradas digitales
  pinMode(2, INPUT);  // I1
  pinMode(13, INPUT);  // I2
  pinMode(14, INPUT);  // I3
  pinMode(15, INPUT);  // I4
  pinMode(16, INPUT);  // I5
  pinMode(17, INPUT);  // I6

  // Salidas digitales
  pinMode(3, OUTPUT); // Q1
  pinMode(4, OUTPUT); // Q2
  pinMode(5, OUTPUT); // Q3
  pinMode(6, OUTPUT); // Q4
  pinMode(7, OUTPUT); // Q5
  pinMode(8, OUTPUT); // Q6
  pinMode(9, OUTPUT); // Q7

  _pid_prev_time = millis();
}

void loop() {

  // === Leer Entradas Digitales + Aplicar VI Override ===
  I1 = digitalRead(2) || VI1; // D2 OR override
  I2 = digitalRead(13) || VI2; // D13 OR override
  I3 = digitalRead(14) || VI3; // D14 OR override
  I4 = digitalRead(15) || VI4; // D15 OR override
  I5 = digitalRead(16) || VI5; // D16 OR override
  I6 = digitalRead(17) || VI6; // D17 OR override

#ifdef USE_ANALOG
  // === Leer Entradas Analógicas (mapeadas 0-255) ===
  uint8_t A0 = (uint8_t)map(analogRead(A6), 0, 1023, 0, 255);
  uint8_t A1 = (uint8_t)map(analogRead(A7), 0, 1023, 0, 255);
#endif


  // === Lógica Ladder ===

  // [1] Enable PID: I1 -> M0
  bool _r0 = (I1);
  M0 = _r0;
  // [2] PID: V0 = salida control. SP=128, PV=A0, Kp=2.0, Ki=0.5, Kd=0.1
  bool _r1 = (M0);
  if (_r1) {
    unsigned long _now = millis();
    float _dt = (_now - _pid_prev_time) / 1000.0f;
    if (_dt > 0.1f) _dt = 0.1f;
    if (_dt > 0) {
      float _err = (float)(128) - (float)(A0);
      _pid_integral += _err * _dt;
      if (_pid_integral > 255.0f) _pid_integral = 255.0f;
      if (_pid_integral < -255.0f) _pid_integral = -255.0f;
      float _der = (_err - _pid_prev_error) / _dt;
      float _out = 2.0*_err + 0.5*_pid_integral + 0.1*_der;
      if (_out < 0) _out = 0; if (_out > 255) _out = 255;
      V0 = (uint16_t)_out;
      _pid_prev_error = _err; _pid_prev_time = _now;
    }
  } else { _pid_integral=0; _pid_prev_error=0; _pid_prev_time=millis(); }
  // [3] PWM: calefactor Q5 = V0 (salida PID 0-255)
  bool _r2 = (M0);
  if (_r2) Q5 = (uint8_t)(V0);
  // [4] INC: I2 sube setpoint V1 +5
  bool _r3 = (I2);
  static bool _inc_V1_prev = false;
  if (_r3 && !_inc_V1_prev) V1 += (5);
  _inc_V1_prev = _r3;
  // [5] DEC: I3 baja setpoint V1 -5
  bool _r4 = (I3);
  static bool _dec_V1_prev = false;
  if (_r4 && !_dec_V1_prev && (uint16_t)V1 >= (5)) V1 -= (5);
  _dec_V1_prev = _r4;
  // [6] CMP_GT: si V0 > 230 -> Q2 alarma sobre-temp (PID saturado)
  bool _r5 = ((V0 > 230));
  Q2 = _r5;
  // [7] LCD custom: SP, PV, salida, estado
  bool _r6 = ((A0 > 0));
  // Display LCD Personalizado
  if (_r6 && (millis() - _lcd_last_update >= (unsigned long)(500))) {
    _lcd_last_update = millis();
    lcd.clear();
    _lcd_line[0] = "SP:"+String(V1)+"";
    lcd.setCursor(0, 0);
    lcd.print("SP:"+String(V1)+"");
    _lcd_line[1] = "PV:"+String(A0)+"";
    lcd.setCursor(0, 1);
    lcd.print("PV:"+String(A0)+"");
    _lcd_line[2] = "OUT:"+String(V0)+"%";
    lcd.setCursor(0, 2);
    lcd.print("OUT:"+String(V0)+"%");
    _lcd_line[3] = "Alarma:"+String(Q2)+"";
    lcd.setCursor(0, 3);
    lcd.print("Alarma:"+String(Q2)+"");
  }

  // === Escribir Salidas ===
  digitalWrite(3, (Q1 > 0 || O1)); // Q1 OR override
  digitalWrite(4, (Q2 > 0 || O2)); // Q2 OR override
  digitalWrite(5, (Q3 > 0 || O3)); // Q3 OR override
  digitalWrite(6, (Q4 > 0 || O4)); // Q4 OR override
  digitalWrite(7, (Q5 > 0 || O5)); // Q5 OR override
  digitalWrite(8, (Q6 > 0 || O6)); // Q6 OR override
  digitalWrite(9, (Q7 > 0 || O7)); // Q7 OR override

  // Display LCD Custom activo
}
