// ================================================================
// uPLCv5PRO — Sketch generado automáticamente
// ETI Patagonia - prof.martintorres@educ.ar
// Proyecto: Sistema de Alarma Completo con Reporte Serial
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

// Serial USB nativo - comunicación con PC (DASHBOARD)
#define serialComm Serial


// ======= CONFIGURACIÓN AUTOMÁTICA =======
#define USE_ANALOG
// #define USE_PWM_Q7  // No usado
// #define USE_PWM_Q1  // No usado
// #define USE_PWM_Q3  // No usado
// #define USE_PWM_Q4  // No usado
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
// === Temporizadores ===
unsigned long _T0_start = 0;
bool _T0_done = false;

// === Contadores ===
uint16_t _C0_count = 0;
uint16_t _C0_preset = 99;
bool _C0_done = false;
bool _C0_prev = false;
bool _C0_loaded = false;
unsigned long _C0_debounce = 0;

// === Variables Serial ===
unsigned long _serial_last_tx = 0;
unsigned long _serial_check = 0;
char _serial_buf[64];
uint8_t _serial_buf_pos = 0;

String _lcd_line[4];   // Buffer de lineas LCD para Dashboard
void setup() {
  Serial.begin(9600);

  lcd.init();
  lcd.backlight();
  lcd.clear();

  serialComm.begin(9600);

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

  // [1] OR: zona 1 (I1 puerta OR I2 ventana) -> M0
  bool _r0 = ((I1) || (I2));
  M0 = _r0;
  // [2] OR: zona 2 (I3 movimiento OR I4 humo) -> M1
  bool _r1 = ((I3) || (I4));
  M1 = _r1;
  // [3] (M0 OR M1) AND I5 armado -> M2 alarma
  bool _r2 = ((M0 && I5) || (M1 && I5));
  M2 = _r2;
  // [4] CTU: cuenta eventos de alarma en C0
  bool _r3_cond = (M2);
  // CTU:C0  Preset=99
  if (_r3_cond && !_C0_prev && !_C0_done) {
    if ((millis() - _C0_debounce) >= 20UL) {
      _C0_count++;
      uint16_t _limit = 99;
      if (_C0_count >= _limit) _C0_done = true;
      _C0_debounce = millis();
    }
  }
  _C0_prev = _r3_cond;
  bool _r3 = (_C0_done);
   = _r3;
  // [5] TON 5s retardo sirena (confirmacion antes de alarma total)
  bool _r4_cond = (M2);
  // TON:T0  5000ms
  if (_r4_cond) {
    if (_T0_start == 0) _T0_start = millis();
    _T0_done = (millis() - _T0_start >= 5000UL);
  } else {
    _T0_start = 0;
    _T0_done = false;
  }
  bool _r4 = (_T0_done);
  M3 = _r4;
  // [6] Sirena + baliza: Q1 + SIGNAL_LAMP Q3
  bool _r5 = (_T0_done);
  Q1 = _r5;
  // [7] Serial TX: reportar evento alarma a consola PC
  bool _r6 = (M2);
  // === Serial TX (enviar datos) ===
  if (_r6 && (millis() - _serial_last_tx >= 10000)) {
    serialComm.print("I1="); serialComm.print(I1 ? 1 : 0);
    serialComm.print(",I2="); serialComm.print(I2 ? 1 : 0);
    serialComm.print(",I3="); serialComm.print(I3 ? 1 : 0);
    serialComm.print(",I4="); serialComm.print(I4 ? 1 : 0);
    serialComm.print(",I5="); serialComm.print(I5 ? 1 : 0);
    serialComm.print(",M2="); serialComm.print(M2 ? 1 : 0);
    serialComm.print(",C0="); serialComm.print(_C0_count);
    serialComm.print(",Q1="); serialComm.print(Q1 ? 1 : 0);
    serialComm.println();
    _serial_last_tx = millis();
  }
  // [8] LCD: estado del sistema
  bool _r7 = ((A0 > 0));
  // Display LCD Personalizado
  if (_r7 && (millis() - _lcd_last_update >= (unsigned long)(500))) {
    _lcd_last_update = millis();
    lcd.clear();
    _lcd_line[0] = "Z1:"+String(I1)+""+String(I2)+"";
    lcd.setCursor(0, 0);
    lcd.print("Z1:"+String(I1)+""+String(I2)+"");
    _lcd_line[1] = "Z2:"+String(I3)+""+String(I4)+"";
    lcd.setCursor(0, 1);
    lcd.print("Z2:"+String(I3)+""+String(I4)+"");
    _lcd_line[2] = "Arm:"+String(I5)+"";
    lcd.setCursor(0, 2);
    lcd.print("Arm:"+String(I5)+"");
    _lcd_line[3] = "Eventos:"+String(_C0_count)+"";
    lcd.setCursor(0, 3);
    lcd.print("Eventos:"+String(_C0_count)+"");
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
