// LEGO-Sortieranlage / LEGO sorting plant – ESP32 (Arduino-Core 3.x), keine Zusatzbibliothek nötig.
// Der Rechner (PC oder Raspberry Pi) schickt über USB (115200 Baud) je Zeile einen Befehl, Antwort immer "ok <n>" oder "fehler <Grund>":
//   W <Schulter> <Ellbogen> <Hub mm> <Handgelenk> <Greifer> <ms>   Wegpunkt anhängen, n = freie Plätze
//   B <Zuführband> <Sortierband>   Tempo -100…100, stoppt nach 1 s ohne neuen Befehl von selbst
//   M   alle Gelenke in Mittelstellung (Zusammenbau)     S   sofort anhalten     ?   n = offene Wegpunkte
//   T   Schalter und Taster: "ok <Schalter 0/1> <wie oft der Taster gedrueckt wurde>"
#include <Arduino.h>
#include "bewegung.h"

const int PIN_ZUF = 32, PIN_SORT = 33, PIN_FARBE = 22, PIN_START = 23;  // Schalter und Taster: andere Seite an GND
// --- Abgleich an der echten Anlage ---
int MITTE_US[GELENKE] = {1500, 1500, 1500, 1500, 1500};
int HUB_US[GELENKE] = {2000, 2000, 1800, 1800, 1800};  // Pulsweg für 270° laut Datenblatt: DS3225 500…2500 µs, Geekservo grau 600…2400 µs
int RICHTUNG[GELENKE] = {1, 1, 1, 1, 1};     // -1, falls ein Gelenk verkehrt herum läuft
int BAND_MITTE[2] = {1500, 1500}, BAND_RICHTUNG[2] = {1, 1};

Schlange schlange;
Haltung jetzt, von; Punkt nach;
bool bekannt = false, faehrt = false;
uint32_t seit = 0, bandZeit = 0, naechster = 0;
bool bandAn = false;
bool gedrueckt = false; uint32_t gewechselt = 0; unsigned druecke = 0;
char zeile[96]; size_t laenge = 0; bool zuLang = false;

void servo(int pin, int us) { ledcWrite(pin, (uint32_t)us * 16384 / 20000); }  // 50 Hz, 14 Bit
void stelle(const Haltung &z) {
  for (int i = 0; i < GELENKE; i++) servo(GELENK[i].pin, pulsUs((z.v[i] - GELENK[i].mitte) * GELENK[i].faktor, MITTE_US[i], RICHTUNG[i], HUB_US[i]));
  jetzt = z; bekannt = true;
}
void band(int i, int tempo) {
  tempo = constrain(tempo, -100, 100);
  servo(i ? PIN_SORT : PIN_ZUF, tempo ? BAND_MITTE[i] + BAND_RICHTUNG[i] * tempo * 5 : 0);  // 0 = kein Signal, Servo steht sicher
}
void baenderAus() { band(0, 0); band(1, 0); bandAn = false; }
void halt() { schlange = Schlange(); faehrt = false; baenderAus(); }

void befehl(const char *b) {
  Haltung z; unsigned long ms; int a, c;
  if (b[0] == 'W') {
    if (sscanf(b + 1, "%f %f %f %f %f %lu", &z.v[0], &z.v[1], &z.v[2], &z.v[3], &z.v[4], &ms) != 6) return (void)Serial.println("fehler Zahlen");
    if (!erlaubt(z)) return (void)Serial.println("fehler Bereich");
    if (bandAn) return (void)Serial.println("fehler Band laeuft");
    if (!schlange.rein({z, (uint32_t)ms})) return (void)Serial.println("fehler voll");
    Serial.printf("ok %d\n", Schlange::N - schlange.zahl);
  } else if (b[0] == 'B') {
    if (sscanf(b + 1, "%d %d", &a, &c) != 2) return (void)Serial.println("fehler Zahlen");
    band(0, a); band(1, c); bandAn = a || c; bandZeit = millis(); Serial.println("ok 0");
  } else if (b[0] == 'M') {
    halt(); for (int i = 0; i < GELENKE; i++) z.v[i] = GELENK[i].mitte;
    stelle(z); Serial.println("ok 0");
  } else if (b[0] == 'S') { halt(); Serial.println("ok 0");
  } else if (b[0] == '?') Serial.printf("ok %d\n", schlange.zahl + faehrt);
  else if (b[0] == 'T') Serial.printf("ok %d %u\n", digitalRead(PIN_FARBE) == 0, druecke);
  else Serial.println("fehler Befehl");
}
void setup() {
  Serial.begin(115200);
  pinMode(PIN_FARBE, INPUT_PULLUP); pinMode(PIN_START, INPUT_PULLUP);
  for (auto &g : GELENK) { ledcAttach(g.pin, 50, 14); ledcWrite(g.pin, 0); }  // erst bewegen, wenn der Rechner es sagt
  for (int p : {PIN_ZUF, PIN_SORT}) { ledcAttach(p, 50, 14); ledcWrite(p, 0); }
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
  if (bandAn && t - bandZeit > 1000) baenderAus();               // Rechner abgestürzt oder Kabel ab
  if (!faehrt && schlange.raus(nach)) {
    faehrt = true; seit = t; von = bekannt ? jetzt : nach.ziel;
    uint32_t min = mindestMs(von, nach.ziel); if (nach.ms < min) nach.ms = min;
    if (!nach.ms) nach.ms = 1;
  }
  if (faehrt && t - naechster >= 10) {
    naechster = t; float u = (float)(t - seit) / nach.ms; Haltung z;
    if (u >= 1) u = 1;
    for (int i = 0; i < GELENKE; i++) z.v[i] = von.v[i] + (nach.ziel.v[i] - von.v[i]) * u;
    stelle(z);
    if (u >= 1) { faehrt = false; uint32_t drueber = t - seit - nach.ms; if (schlange.raus(nach)) { faehrt = true; seit = t - (drueber < 10 ? drueber : 0); von = jetzt; uint32_t min = mindestMs(von, nach.ziel); if (nach.ms < min) nach.ms = min; if (!nach.ms) nach.ms = 1; } }
  }
  delay(1);
}
