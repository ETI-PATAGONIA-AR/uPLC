// ================================================================
// uPLCv5PRO — Sketch generado automáticamente
// ETI Patagonia - prof.martintorres@educ.ar
// Proyecto: RS485 Maestro/Esclavo Control Distribuido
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
#define RS485_MY_ADDR 1

#include <SoftwareSerial.h>
SoftwareSerial rs485Serial(10, 11);
#define RS485_DE_PIN 12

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
// === Variables RS485 ===
unsigned long _rs485_last_tx = 0;
unsigned long _rs485_check = 0;
char _rs485_buf[64];
uint8_t _rs485_buf_pos = 0;
bool _rs485_reply_pending = false;
char _rs485_pending_tag = 'A';
unsigned long _rs485_pending_start = 0;
uint16_t _rs485_rx_val = 0;
bool _rs485_is_processing = false;

void setup() {
  Serial.begin(9600);

  pinMode(RS485_DE_PIN, OUTPUT);
  digitalWrite(RS485_DE_PIN, LOW);
  rs485Serial.begin(9600);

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

  // [1] [MASTER] RS485 addr 0 (master) - enable con M0
  bool _r0 = (M0);
  // [2] [MASTER] Leer A0 -> V0 (pot local)
  bool _r1 = (M0);
  if (_r1) V0 = (A0);
  // [3] [MASTER] Enviar tag A con V0 al esclavo 1
  bool _r2 = (I1);
  // === RS485 TX: solicitar @1A → V0 ===
  if (_r2 && RS485_MY_ADDR == 0 && !_rs485_reply_pending) {
    rs485Serial.print('@');
    rs485Serial.print("1");
    rs485Serial.println('A');
    _rs485_reply_pending = true;
    _rs485_pending_tag = 'A';
    _rs485_pending_start = millis();
    _rs485_buf_pos = 0;
  }
  if (_rs485_reply_pending && _rs485_pending_tag == 'A' && _rs485_is_processing) {
    V0 = _rs485_rx_val;
    _rs485_reply_pending = false;
    _rs485_is_processing = false;
  }
  // [4] [MASTER] Recibir tag B del esclavo 1 en V1
  bool _r3 = (M0);
  // [5] [MASTER] Actuar: Q1 = V1 > 128 (dato remoto)
  bool _r4 = ((V1 > 128));
  Q1 = _r4;
  // [6] [SLAVE] RS485 addr 1 (slave) - enable con M0
  bool _r5 = (M0);
  // [7] [SLAVE] Recibir tag A del master en V2
  bool _r6 = (M0);
  // [8] [SLAVE] PWM Q5 = V2 (controlado remotamente por master)
  bool _r7 = (M0);
  if (_r7) Q5 = (uint8_t)(V2);

  // === Escribir Salidas ===
  digitalWrite(3, (Q1 > 0 || O1)); // Q1 OR override
  digitalWrite(4, (Q2 > 0 || O2)); // Q2 OR override
  digitalWrite(5, (Q3 > 0 || O3)); // Q3 OR override
  digitalWrite(6, (Q4 > 0 || O4)); // Q4 OR override
  digitalWrite(7, (Q5 > 0 || O5)); // Q5 OR override
  digitalWrite(8, (Q6 > 0 || O6)); // Q6 OR override
  digitalWrite(9, (Q7 > 0 || O7)); // Q7 OR override


  // === RS485 Background: Recibir respuesta de esclavo ===
  if (RS485_MY_ADDR == 0 && _rs485_reply_pending) {
    if (millis() - _rs485_pending_start > 500) {
      _rs485_reply_pending = false;
      _rs485_is_processing = false;
    }
    _rs485_check = millis();
    while (rs485Serial.available()) {
      char c = rs485Serial.read();
      if (c == '\n') {
        _rs485_buf[_rs485_buf_pos] = '\0';
        char* colon = strchr(_rs485_buf, ':');
        if (colon) {
          *colon = '\0';
          _rs485_rx_val = (uint16_t)atoi(colon + 1);
          _rs485_is_processing = true;
        }
        _rs485_buf_pos = 0;
        break;
      } else if (_rs485_buf_pos < 63) {
        _rs485_buf[_rs485_buf_pos++] = c;
      }
    }
  }

  // === RS485 Background: Atender solicitud de maestro ===
  if (millis() - _rs485_check >= 10) {
    _rs485_check = millis();
    while (rs485Serial.available()) {
      char c = rs485Serial.read();
      if (c == '\n') {
        _rs485_buf[_rs485_buf_pos] = '\0';
        if (_rs485_buf[0] == '@' && _rs485_buf_pos >= 3) {
          char buf[4]; buf[0] = _rs485_buf[1]; buf[1] = _rs485_buf[2]; buf[2] = '\0';
          uint8_t req_addr = (uint8_t)atoi(buf);
          if (req_addr == 1) {
            char req_tag = _rs485_buf[3];
            if (req_tag == 'B') { rs485Serial.print("B:"); rs485Serial.println(V1); }
            if (req_tag == 'A') { rs485Serial.print("A:"); rs485Serial.println(V2); }
          }
        }
        _rs485_buf_pos = 0;
      } else if (_rs485_buf_pos < 63) {
        _rs485_buf[_rs485_buf_pos++] = c;
      }
    }
  }
}
