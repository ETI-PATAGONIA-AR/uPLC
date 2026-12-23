#include <Arduino.h>
#line 1 "C:\\Users\\torre\\Desktop\\CDFunes V1\\uPLC_v5PRO2\\build_temp\\sketch_compile\\sketch_compile.ino"
// ================================================================
// uPLCv5PRO — Sketch generado automáticamente
// ETI Patagonia - prof.martintorres@educ.ar
// Proyecto: 00_DashBOARD_1
// Hardware profile: NANO_PRO
// ================================================================

// HARDWARE: Arduino NANO 328P
// Entradas/Salidas mapeadas por perfil activo
// Analógicas→ A0=A6  A1=A7  (resolución 10 bits, mapeada a 0-255)
// RS485     → RX=D10(RO) TX=D11(DI) DE/RE=D12 (Modbus RTU)

#include <Wire.h>
// Serial USB nativo - comunicación con PC (DASHBOARD)
#define serialComm Serial


// ======= CONFIGURACIÓN AUTOMÁTICA =======
#define USE_ANALOG
// #define USE_PWM_Q3  // No usado
// #define USE_PWM_Q4  // No usado
#define USE_PWM_Q7
// #define USE_PWM_Q1  // No usado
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
// === Variables Serial ===
unsigned long _serial_last_tx = 0;
unsigned long _serial_check = 0;
char _serial_buf[64];
uint8_t _serial_buf_pos = 0;

#line 57 "C:\\Users\\torre\\Desktop\\CDFunes V1\\uPLC_v5PRO2\\build_temp\\sketch_compile\\sketch_compile.ino"
void setup();
#line 85 "C:\\Users\\torre\\Desktop\\CDFunes V1\\uPLC_v5PRO2\\build_temp\\sketch_compile\\sketch_compile.ino"
void loop();
#line 57 "C:\\Users\\torre\\Desktop\\CDFunes V1\\uPLC_v5PRO2\\build_temp\\sketch_compile\\sketch_compile.ino"
void setup() {
  Serial.begin(9600);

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

  // === Normalizar timers para misma frecuencia (~244 Hz) ===
  TCCR0A = 0x83; TCCR0B = 0x04;  // Timer 0: prescaler 256 -> ~244 Hz (Q3, Q4)
  TCCR1A = 0x83; TCCR1B = 0x04;  // Timer 1: prescaler 256 -> ~244 Hz (Q7)
  TCCR2A = 0x83; TCCR2B = 0x04;  // Timer 2: prescaler 256 -> ~244 Hz (Q1)
}

void loop() {

  // === Resetear salidas PWM ===
  #ifdef USE_PWM_Q7
    Q7 = 0;  // Reset PWM
  #endif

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

  // [1] Rung 1
  bool _r0 = ((I1) || (VI1));
  M0 = _r0;
  // [2] Rung 2
  bool _r1 = ((I2 && M0) && (VI2));
  Q1 = _r1;
  // [3] Rung 3
  bool _r2 = (M0);
  if (_r2) Q7 = (uint8_t)(A0);
  // [4] Rung 4
  bool _r3 = (M0);
  // === DASHBOARD SCADA: Enviar estado completo cada 100ms ===
  if (millis() - _dashboard_last_tx >= 100) {
    _dashboard_last_tx = millis();
    // Entradas digitales
    serialComm.print("IN:D0="); serialComm.print(I1 ? 1 : 0);
    serialComm.print(",D1="); serialComm.print(I2 ? 1 : 0);
    serialComm.print(",D2="); serialComm.print(I3 ? 1 : 0);
    serialComm.print(",D3="); serialComm.print(I4 ? 1 : 0);
    serialComm.print(",D4="); serialComm.print(I5 ? 1 : 0);
    serialComm.print(",D5="); serialComm.print(I6 ? 1 : 0);
    serialComm.print("|OUT:Q1="); serialComm.print(Q1 > 0 ? 1 : 0);
    serialComm.print(",Q2="); serialComm.print(Q2 > 0 ? 1 : 0);
    serialComm.print(",Q3="); serialComm.print(Q3 > 0 ? 1 : 0);
    serialComm.print(",Q4="); serialComm.print(Q4 > 0 ? 1 : 0);
    serialComm.print(",Q5="); serialComm.print(Q5 > 0 ? 1 : 0);
    serialComm.print(",Q6="); serialComm.print(Q6 > 0 ? 1 : 0);
    serialComm.print(",Q7="); serialComm.print(Q7 > 0 ? 1 : 0);
    serialComm.print("|ANA:A0="); serialComm.print(analogRead(A6));
    serialComm.print(",A1="); serialComm.print(analogRead(A7));
    serialComm.print("|PWM:P0="); serialComm.print(Q1);
    serialComm.print(",P1="); serialComm.print(Q3);
    serialComm.print(",P2="); serialComm.print(Q4);
    serialComm.print(",P3="); serialComm.print(Q7);
    serialComm.println("");
  }

  // === DASHBOARD: Recibir comandos del SCADA ===
  if (serialComm.available()) {
    char c = serialComm.read();
    if (c == '\n') {
      if (_serial_buf_pos > 0) {
        _serial_buf[_serial_buf_pos] = 0;
        if (strncmp(_serial_buf, "SET:", 4) == 0) {
          char* p = &_serial_buf[4];
          char* eq = strchr(p, '=');
          if (eq) { *eq = 0; eq++;
            int val = atoi(eq);
            if (!strcmp(p, "Q1")) O1 = val;
            else if (!strcmp(p, "Q2")) O2 = val;
            else if (!strcmp(p, "Q3")) O3 = val;
            else if (!strcmp(p, "Q4")) O4 = val;
            else if (!strcmp(p, "Q5")) O5 = val;
            else if (!strcmp(p, "Q6")) O6 = val;
            else if (!strcmp(p, "Q7")) O7 = val;
          }
        } else if (strncmp(_serial_buf, "PWM:", 4) == 0) {
          char* p = &_serial_buf[4];
          char* eq = strchr(p, '=');
          if (eq) { *eq = 0; eq++;
            int ch = atoi(p);
            int val = atoi(eq);
            if (ch == 0) OP1 = val;
            else if (ch == 1) OP3 = val;
            else if (ch == 2) OP4 = val;
            else if (ch == 3) OP7 = val;
          }
        } else if (strncmp(_serial_buf, "FORCE:", 6) == 0) {
          char* p = &_serial_buf[6];
          char* eq = strchr(p, '=');
          if (eq) { *eq = 0; eq++;
            int val = atoi(eq);
            if (!strcmp(p, "I1")) VI1 = val;
            else if (!strcmp(p, "I2")) VI2 = val;
            else if (!strcmp(p, "I3")) VI3 = val;
            else if (!strcmp(p, "I4")) VI4 = val;
            else if (!strcmp(p, "I5")) VI5 = val;
            else if (!strcmp(p, "I6")) VI6 = val;
          }
        }
        _serial_buf_pos = 0;
      }
    } else if (_serial_buf_pos < 63) {
      _serial_buf[_serial_buf_pos++] = c;
    }
  }

  // === Escribir Salidas ===
  digitalWrite(3, (Q1 > 0 || O1)); // Q1 OR override
  digitalWrite(4, (Q2 > 0 || O2)); // Q2 OR override
  digitalWrite(5, (Q3 > 0 || O3)); // Q3 OR override
  digitalWrite(6, (Q4 > 0 || O4)); // Q4 OR override
  digitalWrite(7, (Q5 > 0 || O5)); // Q5 OR override
  digitalWrite(8, (Q6 > 0 || O6)); // Q6 OR override
  #ifdef USE_PWM_Q7
    uint8_t _out_Q7 = Q7 | O7;
    analogWrite(9, _out_Q7); // Q7 PWM + override
  #else
    digitalWrite(9, (Q7 > 0 || O7)); // Q7
  #endif

}

