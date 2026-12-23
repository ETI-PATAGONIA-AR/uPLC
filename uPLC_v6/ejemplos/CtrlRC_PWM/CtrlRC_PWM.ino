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
// BT HC-05            : RX=D10  TX=D11  (SoftwareSerial @9600)
// Puente H L298N     : pines segun bloque "Config L298" (robot tipico: Izq D4/D5+ENA D3 · Der D6/D7+ENB D9)

#include <Wire.h>
#include <SoftwareSerial.h>

// Protocolo BT: ID:VALOR por linea (ej: D5:1 / A0:523 / P6:128)

SoftwareSerial _btSoft(10, 11); // BT HC-05 — RX=D10  TX=D11
// Variables internas BT — se actualizan automáticamente con los datos del celular
int _bt_D2=0,_bt_D3=0,_bt_D4=0,_bt_D5=0,_bt_D6=0,_bt_D7=0;
int _bt_D8=0,_bt_D9=0,_bt_D10=0,_bt_D11=0,_bt_D12=0,_bt_D13=0;
int _bt_A0=0,_bt_A1=0,_bt_A2=0,_bt_A3=0;
int _bt_P3=0,_bt_P5=0,_bt_P6=0,_bt_P9=0,_bt_P10=0,_bt_P11=0;
int _bt_rxVal=0; bool _bt_newData=false; String _bt_rxId="";


void avanzar();
void retroceder();
void girarIzq();
void girarDer();
void frenar();

void setup() {
  Serial.begin(9600);
  _btSoft.begin(9600); // HC-05 baud rate por defecto
  _btSoft.setTimeout(10); // evita trabar el loop si llega una linea incompleta
  // Salidas digitales
  pinMode(4, OUTPUT);
  pinMode(5, OUTPUT);
  pinMode(6, OUTPUT);
  pinMode(7, OUTPUT);
  // Pines PWM
  pinMode(3, OUTPUT);
  pinMode(9, OUTPUT);
  // — Al iniciar —
  frenar();
}

void loop() {
  // ═══ Recibir Bluetooth HC-05 — protocolo ID:VALOR ═══
  _bt_newData = false;
  if (_btSoft.available() > 0) {
    String _btLine = _btSoft.readStringUntil('\n');
    _btLine.trim();
    int _c = _btLine.indexOf(':');
    if (_c > 0) {
      _bt_rxId  = _btLine.substring(0, _c);
      _bt_rxVal = _btLine.substring(_c + 1).toInt();
      _bt_newData = true;
      // Actualizar variable interna del puerto correspondiente
      if      (_bt_rxId=="D2")  _bt_D2  = _bt_rxVal;
      else if (_bt_rxId=="D3")  _bt_D3  = _bt_rxVal;
      else if (_bt_rxId=="D4")  _bt_D4  = _bt_rxVal;
      else if (_bt_rxId=="D5")  _bt_D5  = _bt_rxVal;
      else if (_bt_rxId=="D6")  _bt_D6  = _bt_rxVal;
      else if (_bt_rxId=="D7")  _bt_D7  = _bt_rxVal;
      else if (_bt_rxId=="D8")  _bt_D8  = _bt_rxVal;
      else if (_bt_rxId=="D9")  _bt_D9  = _bt_rxVal;
      else if (_bt_rxId=="D10") _bt_D10 = _bt_rxVal;
      else if (_bt_rxId=="D11") _bt_D11 = _bt_rxVal;
      else if (_bt_rxId=="D12") _bt_D12 = _bt_rxVal;
      else if (_bt_rxId=="D13") _bt_D13 = _bt_rxVal;
      else if (_bt_rxId=="A0")  _bt_A0  = _bt_rxVal;
      else if (_bt_rxId=="A1")  _bt_A1  = _bt_rxVal;
      else if (_bt_rxId=="A2")  _bt_A2  = _bt_rxVal;
      else if (_bt_rxId=="A3")  _bt_A3  = _bt_rxVal;
      else if (_bt_rxId=="P3")  _bt_P3  = _bt_rxVal;
      else if (_bt_rxId=="P5")  _bt_P5  = _bt_rxVal;
      else if (_bt_rxId=="P6")  _bt_P6  = _bt_rxVal;
      else if (_bt_rxId=="P9")  _bt_P9  = _bt_rxVal;
      else if (_bt_rxId=="P10") _bt_P10 = _bt_rxVal;
      else if (_bt_rxId=="P11") _bt_P11 = _bt_rxVal;
    }
  }
  // — Para siempre —
  if (_bt_newData && _bt_rxId == String("F")) {
  avanzar();
  }
  if (_bt_newData && _bt_rxId == String("B")) {
  retroceder();
  }
  if (_bt_newData && _bt_rxId == String("L")) {
  girarIzq();
  }
  if (_bt_newData && _bt_rxId == String("R")) {
  girarDer();
  }
  if (_bt_newData && _bt_rxId == String("S")) {
  frenar();
  }
  delay(10);
}

void avanzar() {
  // Robot avanza
  digitalWrite(4, HIGH); digitalWrite(5, LOW); analogWrite(3, constrain(_bt_P10,0,255));
  digitalWrite(6, HIGH); digitalWrite(7, LOW); analogWrite(9, constrain(_bt_P10,0,255));
}

void retroceder() {
  // Robot retrocede
  digitalWrite(5, HIGH); digitalWrite(4, LOW); analogWrite(3, constrain(_bt_P10,0,255));
  digitalWrite(7, HIGH); digitalWrite(6, LOW); analogWrite(9, constrain(_bt_P10,0,255));
}

void girarIzq() {
  // Robot gira a la izquierda (pivote)
  digitalWrite(5, HIGH); digitalWrite(4, LOW); analogWrite(3, constrain(_bt_P10,0,255));
  digitalWrite(6, HIGH); digitalWrite(7, LOW); analogWrite(9, constrain(_bt_P10,0,255));
}

void girarDer() {
  // Robot gira a la derecha (pivote)
  digitalWrite(4, HIGH); digitalWrite(5, LOW); analogWrite(3, constrain(_bt_P10,0,255));
  digitalWrite(7, HIGH); digitalWrite(6, LOW); analogWrite(9, constrain(_bt_P10,0,255));
}

void frenar() {
  // Robot parado
  digitalWrite(4, LOW); digitalWrite(5, LOW); analogWrite(3, 0);
  digitalWrite(6, LOW); digitalWrite(7, LOW); analogWrite(9, 0);
}
