// ================================================================
// uPLCv5PRO — Sketch generado automáticamente
// ETI Patagonia - prof.martintorres@educ.ar
// Proyecto: Sin Nombre
// Hardware profile: NANO_PRO
// ================================================================

// HARDWARE: Arduino NANO 328P
// Entradas/Salidas mapeadas por perfil activo
// Analógicas→ A0=A6  A1=A7  (resolución 10 bits, mapeada a 0-255)
// RS485     → RX=D10(RO) TX=D11(DI) DE/RE=D12 (Modbus RTU)

#include <Wire.h>

// ======= CONFIGURACIÓN AUTOMÁTICA =======
#define USE_ANALOG
#define USE_PWM_Q1
// #define USE_PWM_Q7  // No usado
#define USE_PWM_Q3
// #define USE_PWM_Q4  // No usado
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

  // === Resetear salidas PWM ===
  #ifdef USE_PWM_Q1
    Q1 = 0;  // Reset PWM
  #endif
  #ifdef USE_PWM_Q3
    Q3 = 0;  // Reset PWM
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

  // [1] ADELANTE
  bool _r0 = (I1 && I6);
  M1 = _r0;
  // [2] REVERSA
  bool _r1 = (I2 && I6);
  M2 = _r1;
  // [3] PARAR
  bool _r2 = (I3 && I6);
  M3 = _r2;
  // [4] Giro DERECHA
  bool _r3 = (I4 && I6);
  M4 = _r3;
  // [5] Giro IZQUIERDA
  bool _r4 = (I5 && I6);
  M5 = _r4;
  // [6] Funcion AVANCE Pin IN1
  bool _r5 = (M1 && (!M2) && (!M3));
  Q2 = _r5;
  // [7] Funcion AVANCE Pin IN3
  bool _r6 = (M1 && (!M2) && (!M3));
  Q4 = _r6;
  // [8] Funcion AVANCE Pin IN2
  bool _r7 = ((!M1));
  Q5 = _r7;
  // [9] Funcion AVANCE Pin IN4
  bool _r8 = ((!M1));
  Q6 = _r8;
  // [10] Funcion AVANCE - PWM Pin ENA
  bool _r9 = (M1 && I6 && (!M3));
  if (_r9) Q1 = (uint8_t)(A0);
  // [11] Funcion AVANCE - PWM Pin ENB
  bool _r10 = (M1 && I6 && (!M3));
  if (_r10) Q3 = (uint8_t)(A0);
  // [12] Funcion REVERSA Pin IN2
  bool _r11 = (M2 && (!M1) && (!M3));
  Q5 = _r11;
  // [13] Funcion REVERSA Pin IN4
  bool _r12 = (M2 && (!M1) && (!M3));
  Q6 = _r12;
  // [14] Funcion REVERSA Pin IN1
  bool _r13 = ((!M2));
  Q2 = _r13;
  // [15] Funcion REVERSA Pin IN3
  bool _r14 = ((!M2));
  Q4 = _r14;
  // [16] Funcion REVERSA - PWM Pin ENA
  bool _r15 = (M2 && I6 && (!M3));
  if (_r15) Q1 = (uint8_t)(A0);
  // [17] Funcion REVERSA - PWM Pin ENB
  bool _r16 = (M2 && I6 && (!M3));
  if (_r16) Q3 = (uint8_t)(A0);
  // [18] Funcion Giro DERECHA - Pin I1
  bool _r17 = (M4 && I6);
  Q2 = _r17;
  // [19] Funcion Giro DERECHA - Pin I2
  bool _r18 = ((!M4));
  Q4 = _r18;
  // [20] Funcion Giro DERECHA - Pin I4
  bool _r19 = (M4 && I6);
  Q6 = _r19;
  // [21] Funcion Giro DERECHA - Pin I3
  bool _r20 = ((!M4));
  Q5 = _r20;
  // [22] Funcion Giro DERECHA - Pin ENA
  bool _r21 = (M4 && I6);
  if (_r21) Q1 = (uint8_t)(A0);
  // [23] Funcion Giro DERECHA - Pin ENB
  bool _r22 = (M4 && I6);
  if (_r22) Q3 = (uint8_t)(50);
  // [24] Funcion Giro IZQUIERDA - Pin I1
  bool _r23 = ((!M5));
  Q2 = _r23;
  // [25] Funcion Giro IZQUIERDA - Pin I2
  bool _r24 = (M5 && I6);
  Q4 = _r24;
  // [26] Funcion Giro IZQUIERDA - Pin I3
  bool _r25 = (M5 && I6);
  Q5 = _r25;
  // [27] Funcion Giro IZQUIERDA - Pin I4
  bool _r26 = ((!M5));
  Q6 = _r26;
  // [28] Funcion Giro IZQUIERDO - Pin ENA
  bool _r27 = (M5 && I6);
  if (_r27) Q1 = (uint8_t)(50);
  // [29] Funcion Giro IZQUIERDO - Pin ENB
  bool _r28 = (M5 && I6);
  if (_r28) Q3 = (uint8_t)(A0);

  // === Escribir Salidas ===
  #ifdef USE_PWM_Q1
    uint8_t _out_Q1 = Q1 | O1;
    analogWrite(3, _out_Q1); // Q1 PWM + override
  #else
    digitalWrite(3, (Q1 > 0 || O1)); // Q1
  #endif
  digitalWrite(4, (Q2 > 0 || O2)); // Q2 OR override
  #ifdef USE_PWM_Q3
    uint8_t _out_Q3 = Q3 | O3;
    analogWrite(5, _out_Q3); // Q3 PWM + override
  #else
    digitalWrite(5, (Q3 > 0 || O3)); // Q3
  #endif
  digitalWrite(6, (Q4 > 0 || O4)); // Q4 OR override
  digitalWrite(7, (Q5 > 0 || O5)); // Q5 OR override
  digitalWrite(8, (Q6 > 0 || O6)); // Q6 OR override
  digitalWrite(9, (Q7 > 0 || O7)); // Q7 OR override

}
