// Minimale Attrappe der Arduino-/ESP32-Funktionen für den Test am PC.
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <functional>
#include <map>
#include <string>
inline std::string eingabe, ausgabe;  // serielle Leitung im Test
inline uint32_t uhr = 1; inline std::map<int, int> puls_, duty_; inline std::function<void(uint32_t)> sim;
#define INPUT_PULLUP 5
#define constrain(x, a, b) ((x) < (a) ? (a) : (x) > (b) ? (b) : (x))
inline uint32_t millis() { return uhr; }
inline void delay(uint32_t ms) { uhr += ms; if (sim) sim(ms); }
inline void pinMode(int, int) {}
inline std::map<int, int> stift_; inline int digitalRead(int p) { return stift_.count(p) ? stift_[p] : 1; }
inline bool ledcAttach(int, int, int) { return true; }
inline void ledcWrite(int pin, uint32_t d) { duty_[pin] = (int)d; puls_[pin] = (int)(d * 20000 / 16384); }
struct SerialT { void begin(int) {} int available() { return (int)eingabe.size(); } int read() { if (eingabe.empty()) return -1; char c = eingabe[0]; eingabe.erase(0, 1); return c; } void println(const char *s) { ausgabe = s; if (laut) puts(s); } bool laut = true; template <class... A> void printf(const char *f, A... a) { char z[200]; snprintf(z, sizeof z, f, a...); ausgabe = z; if (laut) fputs(z, stdout); } };
inline SerialT Serial;
