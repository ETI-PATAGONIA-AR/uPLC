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
// #define USE_PWM_Q4  // No usado
#define USE_PWM_Q1
// #define USE_PWM_Q7  // No usado
#define USE_PWM_Q3
// #define USE_INTERRUPT  // No usado
#define USE_SERVO

#include <Servo.h>
// === Timing de actualización UI ===
unsigned long _lcd_last_update = 0;

// === Bits de Memoria (M0..M9) ===
bool M0 = false, M1 = false, M2 = false, M3 = false, M4 = false, M5 = false, M6 = false, M7 = false, M8 = false, M9 = false;

// === Variables (V0..V9) ===
uint16_t V0 = 0, V1 = 0, V2 = 0, V3 = 0, V4 = 0, V5 = 0, V6 = 0, V7 = 0, V8 = 0, V9 = 0;

// === Registros Modbus (MB0..MB9) ===
uint16_t MB0 = 0, MB1 = 0, MB2 = 0, MB3 = 0, MB4 = 0, MB5 = 0, MB6 = 0, MB7 = 0, MB8 = 0, MB9 = 0;

// === Salidas Digitales ===
uint8_t Q1=0, Q2=0, Q3=0, Q4=0, Q5=0, Q6=0, Q7=0;

// === Variables Servo (multiples) ===
Servo servo_Q1;
Servo servo_Q3;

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

  // === Setup Servos (multiples) ===
  servo_Q1.attach(3);  // Q1 en D3
  servo_Q3.attach(5);  // Q3 en D5
}

void loop() {

  // === Resetear salidas PWM ===
  #ifdef USE_PWM_Q1
    Q1 = 0;  // Reset PWM
  #endif
  #ifdef USE_PWM_Q3
    Q3 = 0;  // Reset PWM
  #endif

  // === Leer Entradas Digitales ===
  bool I1 = digitalRead(2); // D2
  bool I2 = digitalRead(13); // D13
  bool I3 = digitalRead(14); // D14
  bool I4 = digitalRead(15); // D15
  bool I5 = digitalRead(16); // D16
  bool I6 = digitalRead(17); // D17

#ifdef USE_ANALOG
  // === Leer Entradas Analógicas (mapeadas 0-255) ===
  uint8_t A0 = (uint8_t)map(analogRead(A6), 0, 1023, 0, 255);
  uint8_t A1 = (uint8_t)map(analogRead(A7), 0, 1023, 0, 255);
#endif


  // === Lógica Ladder ===

  // [1] Rung 1
  bool _r0 = (I1);
  M0 = _r0;
  // [2] Rung 2
  bool _r1 = (M0);
  // Control Servo en Q1 (map 0-255 → 0-180°)
  if (_r1) {
    int _servo_deg = map(A0, 0, 255, 0, 180);
    servo_Q1.write(_servo_deg);
    Q1 = (uint8_t)map(_servo_deg, 0, 180, 0, 255);
  }
  // [3] Rung 3
  bool _r2 = (M0);
  // Control Servo en Q3 (map 0-255 → 0-180°)
  if (_r2) {
    int _servo_deg = map(A1, 0, 255, 0, 180);
    servo_Q3.write(_servo_deg);
    Q3 = (uint8_t)map(_servo_deg, 0, 180, 0, 255);
  }

  // === Escribir Salidas ===
  #ifdef USE_PWM_Q1
    analogWrite(3, Q1); // Q1 PWM
  #else
    digitalWrite(3, (Q1 > 0)); // Q1
  #endif
  #ifdef USE_PWM_Q3
    analogWrite(5, Q3); // Q3 PWM
  #else
    digitalWrite(5, (Q3 > 0)); // Q3
  #endif

}
