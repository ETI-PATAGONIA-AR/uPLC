// ================================================================
// uPLCv5PRO — Sketch generado automáticamente
// ETI Patagonia - prof.martintorres@educ.ar
// Proyecto: Semaforo Vehicular y Peatonal
// Hardware profile: NANO_PRO
// ================================================================

// HARDWARE: Arduino NANO 328P
// Entradas/Salidas mapeadas por perfil activo
// Analógicas→ A0=A6  A1=A7  (resolución 10 bits, mapeada a 0-255)
// RS485     → RX=D10(RO) TX=D11(DI) DE/RE=D12 (Modbus RTU)

#include <Wire.h>

// ======= CONFIGURACIÓN AUTOMÁTICA =======
// #define USE_ANALOG  // No usado
// #define USE_PWM_Q1  // No usado
// #define USE_PWM_Q4  // No usado
// #define USE_PWM_Q3  // No usado
// #define USE_PWM_Q7  // No usado
// #define USE_INTERRUPT  // No usado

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
unsigned long _T1_start = 0;
bool _T1_done = false;
unsigned long _T2_start = 0;
bool _T2_done = false;
unsigned long _T3_start = 0;
bool _T3_done = false;

// === Contadores ===
uint16_t _C0_count = 0;
uint16_t _C0_preset = 100;
bool _C0_done = false;
bool _C0_prev = false;
bool _C0_loaded = false;
unsigned long _C0_debounce = 0;

// === Variables Señalización (parpadeo) ===
bool _sig_Q5_active = false;
unsigned long _sig_Q5_last_toggle = 0;
bool _sig_Q5_state = false;
uint16_t _sig_Q5_on_ms = 500;
uint16_t _sig_Q5_off_ms = 500;

void setup() {
  Serial.begin(9600);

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

  // [1] Enable: I1 -> M0 arranca ciclo semáforo
  bool _r0 = (I1);
  M0 = _r0;
  // [2] T0: tiempo ROJO 8s + AMARILLO 2s = 10s total vehicular
  bool _r1_cond = (M0);
  // TON:T0  8000ms
  if (_r1_cond) {
    if (_T0_start == 0) _T0_start = millis();
    _T0_done = (millis() - _T0_start >= 8000UL);
  } else {
    _T0_start = 0;
    _T0_done = false;
  }
  bool _r1 = (_T0_done);
  M1 = _r1;
  // [3] T1: AMARILLO encendido 2s tras ROJO
  bool _r2_cond = (M1);
  // TON:T1  2000ms
  if (_r2_cond) {
    if (_T1_start == 0) _T1_start = millis();
    _T1_done = (millis() - _T1_start >= 2000UL);
  } else {
    _T1_start = 0;
    _T1_done = false;
  }
  bool _r2 = (_T1_done);
  M2 = _r2;
  // [4] T2: VERDE vehicular 8s (peatonal ROJO)
  bool _r3_cond = (M2);
  // TON:T2  8000ms
  if (_r3_cond) {
    if (_T2_start == 0) _T2_start = millis();
    _T2_done = (millis() - _T2_start >= 8000UL);
  } else {
    _T2_start = 0;
    _T2_done = false;
  }
  bool _r3 = (_T2_done);
  M3 = _r3;
  // [5] T3: VERDE parpadea 2s antes de cambiar
  bool _r4_cond = (M3);
  // TON:T3  2000ms
  if (_r4_cond) {
    if (_T3_start == 0) _T3_start = millis();
    _T3_done = (millis() - _T3_start >= 2000UL);
  } else {
    _T3_start = 0;
    _T3_done = false;
  }
  bool _r4 = (_T3_done);
  M4 = _r4;
  // [6] Q1 ROJO vehicular: desde inicio hasta T1 done
  bool _r5 = (M0 && (!M2));
  Q1 = _r5;
  // [7] Q2 AMARILLO vehicular: M1 AND NC(T1)
  bool _r6 = (M1 && (!_T1_done));
  Q2 = _r6;
  // [8] Q3 VERDE vehicular: T2 done AND NC(T4)
  bool _r7 = (_T2_done && (!M4));
  Q3 = _r7;
  // [9] CTU: cuenta ciclos completos de semáforo en C0
  bool _r8_cond = (M4);
  // CTU:C0  Preset=100
  if (_r8_cond && !_C0_prev && !_C0_done) {
    if ((millis() - _C0_debounce) >= 20UL) {
      _C0_count++;
      uint16_t _limit = 100;
      if (_C0_count >= _limit) _C0_done = true;
      _C0_debounce = millis();
    }
  }
  _C0_prev = _r8_cond;
  bool _r8 = (_C0_done);
  Q1 = _r8;
  // [10] SIGNAL_LAMP: Q5 baliza parpadea cuando M4 (fin ciclo)
  bool _r9 = (M4);
  // === Señalización Q5 (parpadeo) ===
  if (_r9) {
    if (!_sig_Q5_active) {
      _sig_Q5_active = true;
      _sig_Q5_on_ms = 1000;
      _sig_Q5_off_ms = 1000;
      _sig_Q5_last_toggle = millis();
      _sig_Q5_state = true;
    }
  } else {
    if (_sig_Q5_active) {
      Q5 = 0;
      _sig_Q5_active = false;
    }
  }

  // === Escribir Salidas ===
  digitalWrite(3, (Q1 > 0 || O1)); // Q1 OR override
  digitalWrite(4, (Q2 > 0 || O2)); // Q2 OR override
  digitalWrite(5, (Q3 > 0 || O3)); // Q3 OR override
  digitalWrite(6, (Q4 > 0 || O4)); // Q4 OR override
  digitalWrite(7, (Q5 > 0 || O5)); // Q5 OR override
  digitalWrite(8, (Q6 > 0 || O6)); // Q6 OR override
  digitalWrite(9, (Q7 > 0 || O7)); // Q7 OR override


  // === Señalización: Parpadeo de salidas ===
  if (_sig_Q5_active) {
    unsigned long _sig_Q5_now = millis();
    unsigned long _sig_Q5_elapsed = _sig_Q5_now - _sig_Q5_last_toggle;
    unsigned long _sig_Q5_period = _sig_Q5_state ? _sig_Q5_on_ms : _sig_Q5_off_ms;
    if (_sig_Q5_elapsed >= _sig_Q5_period) {
      _sig_Q5_state = !_sig_Q5_state;
      _sig_Q5_last_toggle = _sig_Q5_now;
    }
    Q5 = _sig_Q5_state ? 1 : 0;
  }
}
