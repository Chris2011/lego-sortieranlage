// Test ohne Hardware: baut den ganzen Sketch des Sortierturms gegen Attrappen und schickt ihm Befehle wie der Rechner.
// Bauen in firmware/: g++ -std=c++20 -Iattrappe -Ilego_sortierturm test_turm.cpp -o test_turm
// Aufruf: test_turm <Datei mit G-Zeilen>  (schreibt pi/test_turm.py), sonst nur die Grundtests
#undef NDEBUG
#include <cassert>
#include <fstream>
#include "lego_sortierturm/lego_sortierturm.ino"

std::string sag(const std::string &z) { ausgabe.clear(); eingabe = z + "\n"; loop(); return ausgabe; }
bool nah(int pin, int us) { return abs(puls_[pin] - us) <= 2; }
void warte(int ms) { for (int i = 0; i < ms; i++) loop(); }
int fahrzeit() { int n = 0; while (!rutsche.da() && n < 3000) { loop(); n++; } return n; }
int main(int n, char **v) {
  Serial.laut = false; setup(); warte(50);
  for (int p : {18, 32, 33}) assert(puls_[p] == 0 && duty_[p] == 0);                                      // nichts zuckt beim Einschalten
  assert(pulsUs(0, 1500, 1) == 1500 && pulsUs(135, 1500, 1) == 2400 && pulsUs(135, 1500, -1) == 600 && pulsUs(999, 1500, 1) == 2400);
  assert(sag("M") == "ok 0"); warte(20); assert(nah(18, 1500));
  assert(sag("G 50 60 1") == "ok 0" && nah(32, 1750) && duty_[33] == 613); fahrzeit(); assert(nah(18, 1320));   // 27° = 180 µs
  sag("G 0 0 2"); int kurz = fahrzeit(); sag("G 0 0 3"); fahrzeit(); assert(nah(18, 627)); sag("G 0 0 4"); int lang = fahrzeit(); assert(nah(18, 2373));
  printf("54 Grad in %d ms, 262 Grad in %d ms\n", kurz, lang); assert(kurz > 400 && kurz < 560 && lang > 1000 && lang < 1250);   // schwenkzeit() in pi/bahn.py: 465 und 1088 ms
  for (const char *b : {"G 1 2", "G 1 2 0", "G 1 2 7", "G 1 2 3 4", "G a 2 3", "Hallo", "W 1 2"}) assert(sag(b).starts_with("fehler"));
  assert(sag(std::string(300, 'G')).starts_with("fehler zu lang") && nah(18, 2373));
  sag("G 50 50 4"); warte(1100); assert(puls_[32] == 0 && duty_[33] == 0 && nah(18, 2373));       // Band und Rinne stoppen ohne neuen Befehl, die Rutsche bleibt
  assert(sag("G -999 999 4") == "ok 0" && nah(32, 1000) && duty_[33] == 1023); assert(sag("S") == "ok 0" && puls_[32] == 0 && duty_[33] == 0); assert(sag("G 0 -5 4") == "ok 0" && duty_[33] == 0);
  assert(sag("T") == "ok 0 0\n"); stift_[22] = 0; assert(sag("T") == "ok 1 0\n"); stift_[22] = 1;
  for (int w : {0, 1, 0, 1, 0}) { stift_[23] = w; loop(); loop(); }                      // Taster prellt: zählt einmal
  warte(100); stift_[23] = 1; warte(100); assert(sag("T") == "ok 0 1\n");
  if (n > 1) {
    std::ifstream f(v[1]); std::string z; int zahl = 0, sprung = 0;
    while (std::getline(f, z)) {
      std::string a = sag(z); if (!a.starts_with("ok")) { printf("%s -> %s\n", z.c_str(), a.c_str()); return 1; }
      for (int i = 0; i < 60; i++) { int alt = puls_[18]; loop(); sprung = std::max(sprung, abs(puls_[18] - alt)); }
      zahl++;
    }
    printf("%d Befehle, groesster Sprung %d us je Schritt\n", zahl, sprung); assert(zahl > 100 && sprung <= 28);      // 360 Grad/s = 24 us je 10 ms
  }
  puts("Firmware des Sortierturms: alle Tests bestanden.");
}
