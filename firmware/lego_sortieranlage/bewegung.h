// Reine Rechnung der Sortieranlage: Gelenkwinkel -> Servopulse, Warteschlange der Wegpunkte. Läuft auch am PC (firmware/test_anlage.cpp).
#pragma once
#include <cmath>
#include <cstdint>

const int GELENKE = 5;                 // Schulter, Ellbogen, Hub, Handgelenk, Greifer
struct Haltung { float v[GELENKE]; };  // Grad, Grad, mm, Grad, Grad (Schwinge)
struct Gelenk {
  int pin;
  float mitte;                         // Gelenkwert bei Servo-Mittelstellung
  float faktor;                        // Servograd je Einheit
  float min, max;                      // erlaubter Bereich, außerhalb stößt der Arm an
  float tempo;                         // höchstens so viele Einheiten je Sekunde
};
// Hub: Zahnrad mit 16 Zähnen, Wälzradius 8 mm. Greifer: Zahnräder 8:24.
const Gelenk GELENK[GELENKE] = {
  {18, -45.0f, 1.0f, -166.0f, 89.0f, 330.0f}, {19, -90.0f, 1.0f, -136.0f, 0.0f, 420.0f}, {25, 7.6f, 57.2958f / 8.0f, -11.3f, 27.0f, 63.0f},
  {26, 0.0f, 1.0f, -100.0f, 100.0f, 450.0f}, {27, 22.0f, 3.0f, -8.0f, 56.0f, 150.0f}};

inline int pulsUs(float grad, int mitteUs, int richtung, int hubUs) {  // hubUs = Pulsweg für 270°: DS3225 2000 (500…2500 µs), Geekservo 1800 (600…2400 µs)
  float us = mitteUs + richtung * grad * hubUs / 270.0f;
  return (int)lroundf(us < 500 ? 500 : us > 2500 ? 2500 : us);
}
inline bool erlaubt(const Haltung &z) {
  for (int i = 0; i < GELENKE; i++) if (!(z.v[i] >= GELENK[i].min && z.v[i] <= GELENK[i].max)) return false;  // auch NaN fällt durch
  return true;
}
inline uint32_t mindestMs(const Haltung &a, const Haltung &b) {  // so lange braucht der Weg mindestens
  float t = 0;
  for (int i = 0; i < GELENKE; i++) t = fmaxf(t, fabsf(b.v[i] - a.v[i]) / GELENK[i].tempo);
  return (uint32_t)ceilf(t * 1000);
}
struct Punkt { Haltung ziel; uint32_t ms; };
struct Schlange {
  static const int N = 32;
  Punkt p[N]; int kopf = 0, zahl = 0;
  bool rein(const Punkt &x) { if (zahl == N) return false; p[(kopf + zahl++) % N] = x; return true; }
  bool raus(Punkt &x) { if (!zahl) return false; x = p[kopf]; kopf = (kopf + 1) % N; zahl--; return true; }
};
