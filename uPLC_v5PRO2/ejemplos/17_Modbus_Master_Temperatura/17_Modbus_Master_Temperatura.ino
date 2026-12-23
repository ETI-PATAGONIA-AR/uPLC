// ================================================================
// uPLCv5 — Sketch generado automáticamente
// ETI Patagonia - prof.martintorres@educ.ar
// Proyecto: Modbus_Master_Temperatura
// ================================================================

// HARDWARE: Arduino NANO
// Entradas  → I1=D2  I2=D4  I3=D5  I4=D6  I5=D7  I6=D8  I7=D9
// Salidas   → Q1=D13 Q2=D14 Q3=D15 Q4=D16 Q5=D17 Q6=D3(PWM)
// Analógicas→ A0=A6  A1=A7  (resolución 10 bits, mapeada a 0-255)
// RS485     → RX=D10(RO) TX=D11(DI) DE/RE=D12 (Modbus RTU)
// Display LCD→ I2C en A4(SDA) y A5(SCL) - Dirección 0x27

#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <SoftwareSerial.h>
#include <ModbusMaster.h>

LiquidCrystal_I2C lcd(0x27, 20, 4);

SoftwareSerial rs485Serial(10, 11);
#define RS485_DE_PIN 12

ModbusMaster modbus_slave2;
ModbusMaster modbus_slave3;

// === Bits de Memoria (M0..M9) ===
bool M0 = false, M1 = false, M2 = false, M3 = false, M4 = false, M5 = false, M6 = false, M7 = false, M8 = false, M9 = false;

// === Variables (V0..V9) ===
uint16_t V0 = 0, V1 = 0, V2 = 0, V3 = 0, V4 = 0, V5 = 0, V6 = 0, V7 = 0, V8 = 0, V9 = 0;

// === Registros Modbus (MB0..MB9) ===
uint16_t MB0 = 0, MB1 = 0, MB2 = 0, MB3 = 0, MB4 = 0, MB5 = 0, MB6 = 0, MB7 = 0, MB8 = 0, MB9 = 0;

// === Salidas Digitales ===
bool Q1=false, Q2=false, Q3=false, Q4=false, Q5=false;
uint8_t Q6 = 0;

// === Temporizadores ===
unsigned long _T0_start = 0;
bool _T0_done = false;

void preTransmission()  { digitalWrite(RS485_DE_PIN, HIGH); }
void postTransmission() { digitalWrite(RS485_DE_PIN, LOW);  }

void setup() {
  Serial.begin(9600);

  lcd.init();
  lcd.backlight();
  lcd.clear();

  pinMode(RS485_DE_PIN, OUTPUT);
  digitalWrite(RS485_DE_PIN, LOW);
  rs485Serial.begin(9600);

  modbus_slave2.begin(2, rs485Serial);
  modbus_slave2.preTransmission(preTransmission);
  modbus_slave2.postTransmission(postTransmission);
  modbus_slave3.begin(3, rs485Serial);
  modbus_slave3.preTransmission(preTransmission);
  modbus_slave3.postTransmission(postTransmission);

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

  // [1] Timer cada 500ms para polling Modbus
  bool _r0_cond = true;
  // TON:T0  100ms
  if (_r0_cond) {
    if (_T0_start == 0) _T0_start = millis();
    _T0_done = (millis() - _T0_start >= 100UL);
  } else {
    _T0_start = 0;
    _T0_done = false;
  }
  bool _r0 = (_T0_done);

  // [2] Leer temperatura del esclavo ID=2, guardar en MB0
  bool _r1 = (_T0_done);
  if (_r1) {
    uint8_t _mbr = modbus_slave2.readHoldingRegisters(0, 1);
    if (_mbr == modbus_slave2.ku8MBSuccess) MB0 = modbus_slave2.getResponseBuffer(0);
  }

  // [3] Si temperatura > 80C, activar alarma Q1
  bool _r2 = ((MB0 > 80));
  Q1 = _r2;

  // [4] Si temp > 30C, preparar comando V0=1
  bool _r3 = ((MB0 > 30));
  if (_r3) V0 = (1);

  // [5] Enviar comando V0 al esclavo ID=3 (ventilador)
  bool _r4 = ((MB0 > 30));
  if (_r4) modbus_slave3.writeSingleRegister(0, V0);

  // [6] Si temp < 28C (histeresis), preparar V0=0
  bool _r5 = ((MB0 < 28));
  if (_r5) V0 = (0);

  // [7] Enviar comando apagado al ventilador
  bool _r6 = ((MB0 < 28));
  if (_r6) modbus_slave3.writeSingleRegister(0, V0);

  // [8] Control manual: I1 activa salida local Q2
  bool _r7 = (I1);
  Q2 = _r7;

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
