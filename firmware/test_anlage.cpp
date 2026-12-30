// Test ohne Hardware: baut den ganzen Sketch gegen Attrappen und schickt ihm Befehle wie der Raspberry Pi.
// Bauen in firmware/: g++ -std=c++20 -Iattrappe -Ilego_sortieranlage test_anlage.cpp -o test_anlage
// Aufruf: test_anlage <Datei mit W-Zeilen>  (schreibt pi/test_pi.py), sonst nur die Grundtests
#undef NDEBUG
#include <cassert>
#include <fstream>
#include "lego_sortieranlage/lego_sortieranlage.ino"

std::string sag(const std::string &z) { ausgabe.clear(); eingabe = z + "\n"; loop(); return ausgabe; }
bool nah(int pin, int us) { return abs(puls_[pin] - us) <= 1; }  // Rundung der 14-Bit-Stufen
int main(int n, char **v) {
  Serial.laut = false; setup();
  for (auto &g : GELENK) assert(puls_[g.pin] == 0);                                     // nichts zuckt beim Einschalten
  assert(pulsUs(0, 1500, 1, 2000) == 1500 && pulsUs(135, 1500, 1, 2000) == 2500 && pulsUs(135, 1500, -1, 2000) == 500 && pulsUs(999, 1500, 1, 2000) == 2500);
  assert(pulsUs(135, 1500, 1, 1800) == 2400 && pulsUs(135, 1500, -1, 1800) == 600);      // Geekservo
  for (int i = 0; i < GELENKE; i++) assert(fabsf((GELENK[i].min - GELENK[i].mitte) * GELENK[i].faktor) <= 141 && fabsf((GELENK[i].max - GELENK[i].mitte) * GELENK[i].faktor) <= 141);
  assert(sag("M").starts_with("ok") && nah(18, 1500) && nah(27, 1500));
  assert(sag("W -45 -90 7.6 90 22 1").starts_with("ok")); while (sag("?") != "ok 0\n") {} assert(nah(18, 1500) && nah(26, 2100));  // Handgelenk 90° = 600 µs
  for (const char *b : {"W 0 0", "W 200 -90 0 0 0 40", "W nan -90 0 0 0 40", "W 0 -90 99 0 0 40", "B 1", "Hallo", "W"}) assert(sag(b).starts_with("fehler"));
  assert(sag(std::string(300, 'W')).starts_with("fehler zu lang") && sag("?").starts_with("ok 0"));
  assert(sag("B 100 -50").starts_with("ok") && nah(32, 2000) && nah(33, 1250));
  assert(sag("W 0 -90 10 0 0 40").starts_with("fehler Band"));                            // Arm und Band nie zugleich
  for (int i = 0; i < 1100; i++) loop();
  assert(puls_[32] == 0 && puls_[33] == 0);                                              // Bänder stoppen ohne neuen Befehl
  assert(sag("W 45 -90 10 0 20 1").starts_with("ok")); uint32_t t0 = uhr; while (sag("?") != "ok 0\n") {}
  assert(uhr - t0 >= 270);                                                               // 90° in 1 ms verlangt: Tempo wird begrenzt
  for (int i = 0; i < 40; i++) sag("W 45 -90 10 0 20 500"); assert(sag("W 45 -90 10 0 20 500").starts_with("fehler voll"));
  assert(sag("S").starts_with("ok") && sag("?").starts_with("ok 0"));
  assert(sag("T") == "ok 0 0\n"); stift_[22] = 0; assert(sag("T") == "ok 1 0\n"); stift_[22] = 1;   // Schalter
  for (int i = 0; i < 100; i++) loop();
  for (int w : {0, 1, 0, 1, 0}) { stift_[23] = w; loop(); loop(); }                      // Taster prellt: zählt einmal
  for (int i = 0; i < 100; i++) loop();
  stift_[23] = 1; for (int i = 0; i < 100; i++) loop();
  assert(sag("T") == "ok 0 1\n"); stift_[23] = 0; for (int i = 0; i < 50; i++) loop(); assert(sag("T") == "ok 0 2\n"); stift_[23] = 1;
  if (n > 1) {                                                                           // echte Fahrten: jeder Wegpunkt erlaubt, keine Sprünge
    std::ifstream f(v[1]); std::string z; int zahl = 0, sprung = 0; std::map<int, int> alt; bool erst = true; uint32_t start = uhr, soll = 0;
    auto pruefe = [&]() { for (auto &g : GELENK) { if (!erst && abs(puls_[g.pin] - alt[g.pin]) > sprung) sprung = abs(puls_[g.pin] - alt[g.pin]); alt[g.pin] = puls_[g.pin]; } };
    while (std::getline(f, z)) {
      while (schlange.zahl > 28) { loop(); pruefe(); }
      std::string a = sag(z); if (!a.starts_with("ok")) { printf("%s -> %s\n", z.c_str(), a.c_str()); return 1; }
      if (erst) { while (sag("?") != "ok 0\n") {} pruefe(); erst = false; start = uhr; } else { pruefe(); soll += 40; }
      zahl++;
    }
    while (sag("?") != "ok 0\n") pruefe();
    printf("%d Wegpunkte in %.1f s (Soll %.1f s), groesster Sprung %d us je Schritt\n", zahl, (uhr - start) / 1000.0, soll / 1000.0, sprung); fflush(stdout);
    assert(sprung < 60 && uhr - start < soll * 1.05 + 200);
  }
  puts("Firmware der Anlage: alle Tests bestanden.");
}
