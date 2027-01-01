// LEGO-Sortierturm / LEGO sorting tower – ESP32 (Arduino-Core 3.x), keine Zusatzbibliothek nötig.
// Der Rechner (PC oder Raspberry Pi) schickt über USB (115200 Baud) je Zeile einen Befehl, Antwort immer "ok <n>" oder "fehler <Grund>":
//   G <Band> <Rinne> <Schachtel>      Tempo des Bands -100…100, Stärke des Rüttelmotors 0…100, Drehrutsche auf Schachtel 1…6
//                                     Ohne neuen Befehl stoppen nach 1 s Band und Rinne
//   M   Rutsche in Mittelstellung (Zusammenbau)     S   Band und Rinne sofort anhalten
//   T   Schalter und Taster: "ok <Schalter 0/1> <wie oft der Taster gedrueckt wurde>"
#include <Arduino.h>
#include "rutsche.h"

const int PIN_RUTSCHE = 18, PIN_BAND = 32, PIN_RINNE = 33;     // PIN_RINNE schaltet das MOSFET-Modul des Rüttelmotors, nie den Motor direkt
const int PIN_FARBE = 22, PIN_START = 23;                    // Schalter und Taster: andere Seite an GND
// --- Abgleich an der echten Anlage ---
int MITTE_US = 1500;                                         // hier zeigt die Rutsche genau zwischen Schachtel 1 und 6
int RICHTUNG = -1;                                           // 1, falls die Rutsche andersherum dreht
int BAND_MITTE = 1500, BAND_RICHTUNG = 1;

Rutsche rutsche;
bool wach = false, laeuft = false; uint32_t befehlZeit = 0, naechster = 0;
bool gedrueckt = false; uint32_t gewechselt = 0; unsigned druecke = 0;
char zeile[64]; size_t laenge = 0; bool zuLang = false;

void servo(int pin, int us) { ledcWrite(pin, (uint32_t)us * 16384 / 20000); }  // 50 Hz, 14 Bit
void band(int tempo) {
  tempo = constrain(tempo, -100, 100);
  servo(PIN_BAND, tempo ? BAND_MITTE + BAND_RICHTUNG * tempo * 5 : 0);         // 0 = kein Signal, Servo steht sicher
}
void rinne(int prozent) { ledcWrite(PIN_RINNE, constrain(prozent, 0, 100) * 1023 / 100); }       // 1 kHz, 10 Bit
void halt() { band(0); rinne(0); laeuft = false; }

void befehl(const char *b) {
  int v[3]; char zuviel;
  if (b[0] == 'G') {
    if (sscanf(b + 1, "%d %d %d %c", &v[0], &v[1], &v[2], &zuviel) != 3) return (void)Serial.println("fehler Zahlen");
    if (v[2] < 1 || v[2] > SCHACHTELN) return (void)Serial.println("fehler Schachtel");
    band(v[0]); rinne(v[1]); rutsche.soll = WINKEL[v[2] - 1];
    wach = laeuft = true; befehlZeit = millis(); Serial.println("ok 0");
  } else if (b[0] == 'M') { halt(); wach = true; rutsche.soll = 0; Serial.println("ok 0");
  } else if (b[0] == 'S') { halt(); Serial.println("ok 0");
  } else if (b[0] == 'T') Serial.printf("ok %d %u\n", digitalRead(PIN_FARBE) == 0, druecke);
  else Serial.println("fehler Befehl");
}
void setup() {
  Serial.begin(115200);
  pinMode(PIN_FARBE, INPUT_PULLUP); pinMode(PIN_START, INPUT_PULLUP);
  ledcAttach(PIN_RINNE, 1000, 10); rinne(0);
  for (int p : {PIN_RUTSCHE, PIN_BAND}) { ledcAttach(p, 50, 14); ledcWrite(p, 0); }   // erst bewegen, wenn der Rechner es sagt
}
void loop() {
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c == '\n') { zeile[laenge] = 0; if (zuLang) Serial.println("fehler zu lang"); else if (laenge) befehl(zeile); laenge = 0; zuLang = false; }
    else if (c != '\r') { if (laenge < sizeof zeile - 1) zeile[laenge++] = c; else zuLang = true; }
  }
  uint32_t t = millis();
  bool unten = digitalRead(PIN_START) == 0;                       // Taster zählen, 30 ms Prellen überspringen
  if (unten != gedrueckt && t - gewechselt > 30) { gedrueckt = unten; gewechselt = t; druecke += unten; }
  if (laeuft && t - befehlZeit > 1000) halt();                    // Rechner abgestürzt oder Kabel ab
  if (wach && t - naechster >= 10) {
    float dt = (t - naechster > 20 ? 20 : t - naechster) / 1000.0f; naechster = t;
    rutsche.weiter(dt); servo(PIN_RUTSCHE, pulsUs(rutsche.ist, MITTE_US, RICHTUNG));
  }
  delay(1);
}
