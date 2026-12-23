// ================================================================
// uPLC v6 Junior — Sketch generado automáticamente
// ETI Patagonia - prof.martintorres@educ.ar
// ================================================================
// HARDWARE: Arduino UNO
// Entradas digitales : D2-D13 (libre asignación)
// Salidas digitales  : D2-D13 (libre asignación)
// PWM                : D3, D5, D6, D9, D10, D11
// ADC                : A0, A1, A2, A3  (A4=SDA A5=SCL reservados I2C)
// LCD I2C            : A4(SDA) A5(SCL) addr 0x27
// Buzzer             : D8 (fijo)
// SoftSerial Radio   : RX=D10  TX=D11
// Motor L298         : IN1=D4  IN2=D7  ENA=D5(PWM)

#include <Wire.h>


// === Variables ===
int V0=0;

void setup() {
  // Salidas digitales
  pinMode(13, OUTPUT);
  // — Al iniciar —
  V0 = 0;
  digitalWrite(13, LOW);
}

void loop() {
  // — Para siempre —
  for (int _i=0; _i<1000; _i++) {
    if (((V0 >= 1000))) {
      V0 = 0;
      digitalWrite(13, LOW);
      delay(1500);
    }
    if (((V0 < 1000))) {
      V0 = ((V0 + 100));
    }
    digitalWrite(13, HIGH);
    delay(V0);
    digitalWrite(13, LOW);
    delay(V0);
  }
  delay(10);
}
