// ================================================================
// SKETCH DE DIAGNOSTICO BLUETOOTH — uPLC v6 Junior
// Prueba el HC-05 en ambos sentidos SIN bloques ni programa propio:
//   1. Imprime en el Monitor Serie TODO lo que llega del celular
//   2. LED onboard D13 responde a "D13:1" / "D13:0"
//   3. Cada 1s envia barrido A0:0..1023  -> para probar el Gauge
//   4. Cada 2s alterna D7:0 / D7:1       -> para probar el LED widget
//
// Cableado HC-05 (igual que el generador):
//   HC-05 TX  -> Arduino D10
//   HC-05 RX  -> Arduino D11 (por divisor: 1k a D11, 2k a GND)
//   HC-05 VCC -> 5V    GND -> GND
// Monitor Serie: 9600 baudios, "Nueva linea"
// ================================================================

#include <SoftwareSerial.h>

SoftwareSerial BT(10, 11); // RX=D10, TX=D11

unsigned long tA0 = 0, tD7 = 0;
int sweep = 0;
bool d7state = false;

void setup() {
  Serial.begin(9600);
  BT.begin(9600);          // baud por defecto del HC-05
  BT.setTimeout(10);
  pinMode(13, OUTPUT);
  Serial.println(F("=== DIAG BT LISTO ==="));
  Serial.println(F("Esperando datos del celular..."));
}

void loop() {
  // ── Sentido Celular -> Arduino: mostrar todo ──
  if (BT.available() > 0) {
    String linea = BT.readStringUntil('\n');
    linea.trim();
    if (linea.length() > 0) {
      Serial.print(F("[CELULAR->] "));
      Serial.println(linea);

      // Demo: LED onboard responde al pulsador/toggle de la app
      if (linea.startsWith("D13:")) {
        int v = linea.substring(4).toInt();
        digitalWrite(13, v ? HIGH : LOW);
        Serial.print(F("   LED D13 = ")); Serial.println(v);
      }
    }
  }

  // ── Demo Gauge: barrido A0 cada 1s ──
  if (millis() - tA0 >= 1000) {
    tA0 = millis();
    sweep += 64; if (sweep > 1023) sweep = 0;
    BT.print("A0:"); BT.println(sweep);
    Serial.print(F("[DEMO->] A0:")); Serial.println(sweep);
  }

  // ── Demo LED widget: alterna D7 cada 2s ──
  if (millis() - tD7 >= 2000) {
    tD7 = millis();
    d7state = !d7state;
    BT.print("D7:"); BT.println(d7state ? 1 : 0);
    Serial.print(F("[DEMO->] D7:")); Serial.println(d7state ? 1 : 0);
  }
}
