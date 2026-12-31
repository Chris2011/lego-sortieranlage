// Reine Rechnung des Sortierturms: Drehrutsche mit Rampe -> Servopuls. Läuft auch am PC (firmware/test_turm.cpp).
#pragma once
#include <cmath>
#include <cstdint>

const int SCHACHTELN = 6;
const float WINKEL[SCHACHTELN] = {27, 81, 131, -131, -81, -27};   // Stellung je Schachtel in Grad, gleich wie WINKEL in pi/bahn.py
const float BESCHL = 1000, TEMPO = 360;                           // Grad/s² und Grad/s, gleich wie in pi/bahn.py

inline int pulsUs(float grad, int mitteUs, int richtung) {        // grauer Geekservo: 600…2400 µs für 270°
  float us = mitteUs + richtung * grad * 1800.0f / 270.0f;
  return (int)lroundf(us < 600 ? 600 : us > 2400 ? 2400 : us);
}
struct Rutsche {
  float ist = 0, v = 0, soll = 0;
  void weiter(float dt) {                                         // ruckarm: beschleunigen, fahren, rechtzeitig bremsen
    float rest = soll - ist, wunsch = copysignf(fminf(TEMPO, sqrtf(2 * BESCHL * fabsf(rest))), rest);
    v += fmaxf(-BESCHL * dt, fminf(BESCHL * dt, wunsch - v));
    if (fabsf(rest) < 1 && fabsf(v) < 2 * BESCHL * dt + 1) { ist = soll; v = 0; } else ist += v * dt;
  }
  bool da() const { return ist == soll; }
};
