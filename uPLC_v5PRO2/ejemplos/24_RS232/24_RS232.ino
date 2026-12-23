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
#include <LiquidCrystal_I2C.h>
// Display LCD→ I2C en A4(SDA) y A5(SCL) - Dirección 0x27
LiquidCrystal_I2C lcd(0x27, 20, 4);

// Serial USB nativo - comunicación con PC (DASHBOARD)
#define serialComm Serial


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
// === Variables Serial ===
unsigned long _serial_last_tx = 0;
unsigned long _serial_check = 0;
char _serial_buf[64];
uint8_t _serial_buf_pos = 0;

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

  // [1] Rung 1
  bool _r0 = (I1);
  M0 = _r0;
  // [2] Rung 2
  bool _r1 = (M0);
  if (_r1) {
    V1 = map(A0, 0, 1023, 0, 100);
  }
  // [3] Rung 3
  bool _r2 = (M0);
  if (_r2) {
    V0 = map(A1, 0, 1023, 0, 100);
  }
  // [4] Rung 4
  bool _r3 = (M0);
  // === Serial TX (enviar datos) ===
  if (_r3 && (millis() - _serial_last_tx >= 500)) {
    serialComm.print("V0="); serialComm.print(V0);
    serialComm.print(",V1="); serialComm.print(V1);
    serialComm.println();
    _serial_last_tx = millis();
  }
  // [5] Rung 5
  bool _r4 = (M0);
  // === Serial RX (recibir datos) - Timer 10ms ===
  if (millis() - _serial_check >= 10) {
    while (serialComm.available()) {
      char c = serialComm.read();
      if (c == '\n') {
        _serial_buf[_serial_buf_pos] = '\0';
        char* tok = strtok(_serial_buf, ",");
        while (tok) {
          char* eq = strchr(tok, '=');
          if (eq) {
            *eq = '\0';
            char* name = tok;
            int val = atoi(eq + 1);
            if (name[0] == 'V' && strlen(name) == 2) {
              int vn = name[1] - '0';
              if (vn >= 0 && vn <= 9) {
                switch(vn) {
                  case 0: V0 = val; break;
                  case 1: V1 = val; break;
                  case 2: V2 = val; break;
                  case 3: V3 = val; break;
                  case 4: V4 = val; break;
                  case 5: V5 = val; break;
                  case 6: V6 = val; break;
                  case 7: V7 = val; break;
                  case 8: V8 = val; break;
                  case 9: V9 = val; break;
                }
              }
            }
            else if (name[0] == 'M' && strlen(name) == 2) {
              int mn = name[1] - '0';
              if (mn >= 0 && mn <= 9) {
                switch(mn) {
                  case 0: M0 = val ? true : false; break;
                  case 1: M1 = val ? true : false; break;
                  case 2: M2 = val ? true : false; break;
                  case 3: M3 = val ? true : false; break;
                  case 4: M4 = val ? true : false; break;
                  case 5: M5 = val ? true : false; break;
                  case 6: M6 = val ? true : false; break;
                  case 7: M7 = val ? true : false; break;
                  case 8: M8 = val ? true : false; break;
                  case 9: M9 = val ? true : false; break;
                }
              }
            }
            else if (name[0] == 'Q' && strlen(name) == 2) {
              int qn = name[1] - '0';
              if (qn >= 1 && qn <= 7) {
                switch(qn) {
                  case 1: Q1 = val ? 1 : 0; break;
                  case 2: Q2 = val ? 1 : 0; break;
                  case 3: Q3 = val ? 1 : 0; break;
                  case 4: Q4 = val ? 1 : 0; break;
                  case 5: Q5 = val ? 1 : 0; break;
                  case 6: Q6 = val ? 1 : 0; break;
                  case 7: Q7 = val ? 1 : 0; break;
                }
              }
            }
          }
          tok = strtok(NULL, ",");
        }
        _serial_buf_pos = 0;
      } else if (_serial_buf_pos < 63) {
        _serial_buf[_serial_buf_pos++] = c;
      }
    }
    _serial_check = millis();
  }
  // [6] Rung 6
  bool _r5 = (M0);
  // Display LCD Personalizado
  if (_r5 && (millis() - _lcd_last_update >= (unsigned long)(250))) {
    _lcd_last_update = millis();
    lcd.clear();
    lcd.setCursor(0, 0);
    lcd.print("V0= "+String(V0)+"");
    lcd.setCursor(0, 1);
    lcd.print("V1= "+String(V1)+"");
    lcd.setCursor(0, 2);
    lcd.print("V2= "+String(V2)+"");
    lcd.setCursor(0, 3);
    lcd.print("V3= "+String(V3)+"");
  }

  // === Escribir Salidas ===

  // Display LCD Custom activo
}
