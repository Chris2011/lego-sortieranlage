"""Test des Sortierturms ohne Hardware: künstliche Kamerabilder der Rüttelrinne, das echte Hauptprogramm und ein nachgebauter ESP32.
Aufruf: python test_turm.py [Datei]   (schreibt die Befehle für firmware/test_turm.cpp in die Datei)
Rütteln und Fallen sind hier nur ein festes Tempo und eine feste Zeit, die Physik prüft werkzeug/turm_simulation.py."""
import json, math, random, sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
import bahn, sehen, sortieren, turm_sortieren as W
from regeln import Regeln
from test_pi import ARTEN, FARBEN, GURT, LICHT, Ding, Uhr

cv2.setNumThreads(1)                                 # sechs Prozesse nebeneinander
W.LEERLAUF = 6.                                      # kürzer als echt, sonst rechnet der Test vor allem leere Bilder
F, HOEHE, CX, CZ = 1850., 300., 172., 30.             # Brennweite in Bildpunkten, Kamera über dem Boden der Rinne, Kamera längs und quer
DREH = math.radians(1.5)                              # Kamera sitzt leicht verdreht
class Welt:
    """Teile in der Rinne, x längs (mm ab Stirnwand), z quer (mm ab Wand)."""
    def __init__(self, saat, teiler=1): self.t = teiler; self.z = random.Random(saat); self.rausch = np.random.default_rng(saat).normal(0, 5, (864 // teiler, 2304 // teiler, 3)).astype("f4"); self.teile = []      # teiler 2: halbe Auflösung für die langen Läufe
    def px(self, q, h):
        q = np.asarray(q, float); u, v = (q[:, 0] - CX) * F / (HOEHE - h), (q[:, 1] - CZ) * F / (HOEHE - h); c, s = math.cos(DREH), math.sin(DREH)
        return np.round(np.stack([1152 + c * u - s * v, 432 + s * u + c * v], 1) * 16 / self.t).astype(int)      # lange Bildseite längs zur Rinne
    def foto(self):
        bild = np.full((864 // self.t, 2304 // self.t, 3), (120, 118, 115), "uint8"); poly = lambda q, h, f: cv2.fillPoly(bild, [self.px(q, h)], f, cv2.LINE_AA, 4); kasten = lambda x0, x1, z0, z1, h, f: poly([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], h, f)
        kasten(345, 420, -20, 70, -40, (40, 190, 235)); kasten(0, 336, 0, 64, 0, GURT)                                                                 # Drehrutsche gelb, Rinne
        for t in self.teile:
            u = t.umriss(); poly(u + [1.5, 2.5], 0, tuple(int(c * .6) for c in GURT))
            if t.art[3] != "l": cv2.fillPoly(bild, [cv2.convexHull(np.concatenate([self.px(u, 0), self.px(u, t.h)]).astype(np.int32))], tuple(int(c * .7) for c in t.farbe), cv2.LINE_AA, 4)
            poly(u, t.h, t.farbe)
        kasten(-6, 336, -8, 0, 48, (150, 150, 148)); kasten(-16, 0, -8, 64, 19, (150, 150, 148))         # Wand, Stirnwand
        return cv2.convertScaleAbs(np.maximum(cv2.GaussianBlur(bild, (5, 5), 0) * LICHT[216:1080:self.t, ::self.t] + np.roll(self.rausch, self.z.randrange(864 // self.t), 0), 0))
class Strom:
    """Kamera: 12 Bilder je Sekunde, 40 ms alt."""
    def __init__(self, welt, uhr, mechanik): self.w, self.uhr, self.m = welt, uhr, mechanik
    def bild(self): self.m.weiter(1 / 12 - .04); zeit, b = self.uhr.t, self.w.foto(); self.m.weiter(.04); return zeit, b
class Mechanik(sortieren.Leitung):
    """Band, Rinne, Rutsche und ESP32. Ein Teil landet dort, wohin die Rutsche nach dem Fallen zeigt; dreht sie dabei noch, zählt es als gestört."""
    def __init__(self, welt, uhr, nachschub=()): self.w, self.uhr = welt, uhr; self.b = [0, 0]; self.ziel = 6; self.ist = bahn.WINKEL[5]; self.v = 0.; self.fallen = []; self.kisten = []; self.gestoert = 0; self.zeilen = []; self.offen = list(nachschub); self.seit = 0.; self.r = random.Random(len(self.offen)); self.v2 = 65.; self.rutsch = 0.      # die Rinne ist langsamer als gedacht
    def sende(self, text):
        self.zeilen.append(text)
        if text[0] == "T": return "ok 0 0"
        if text[0] == "S": self.b = [0, 0]
        if text[0] == "G": *self.b, self.ziel = map(int, text.split()[1:])
        return "ok 0"
    def weiter(self, dt):
        for _ in range(round(dt / .005)): self.schritt(.005)
        self.uhr.t += dt - round(dt / .005) * .005
    def schritt(self, dt):
        self.uhr.t += dt; rest = bahn.WINKEL[self.ziel - 1] - self.ist; soll = math.copysign(min(bahn.TEMPO, math.sqrt(2 * bahn.BESCHL * abs(rest))), rest); g = bahn.BESCHL * dt; self.v += max(-g, min(g, soll - self.v))
        if abs(rest) < 1 and abs(self.v) < 2 * g: self.ist += rest; self.v = 0.
        else: self.ist += self.v * dt
        if self.b[0]:                                 # Nachschub vom Band fällt irgendwo in die Rinne, wo Platz ist
            self.seit += dt
            if self.offen and self.seit > self.offen[0][0]:
                neu = self.offen[0][1]; neu.x = self.r.uniform(neu.halb + 2, 240)
                if all(abs(neu.x - t.x) > neu.halb + t.halb + 3 for t in self.w.teile): self.w.teile.append(neu); self.offen.pop(0); self.seit = 0.
        for t in list(self.w.teile):
            t.x += (self.v2 * (self.b[1] > 0) or self.rutsch) * dt
            if t.x > bahn.KIPP: self.w.teile.remove(t); self.fallen.append([self.uhr.t + .55, t, False])
        for f in list(self.fallen):
            if self.uhr.t > f[0] - .35 and self.v: f[2] = True      # auf der Rutsche, während sie dreht
            if self.uhr.t > f[0]: self.fallen.remove(f); self.gestoert += f[2]; self.kisten.append((f[1], min(range(6), key=lambda i: abs(bahn.WINKEL[i] - self.ist)) + 1))

def lege(x, z, w, i, farbe):
    """z = Luft zur Wand: Teile liegen in der Rinne an."""
    d = Ding(x, 0, w, ARTEN[i], FARBEN[farbe]); d.z = z - d.umriss()[:, 1].min(); return d
def einrichten(teiler=1):
    """Leere Rinne lernen, Platte 6×16 und Stein darin finden."""
    w = Welt(1, teiler); leer = w.foto(); ton = sehen.gurtton(leer, .08); w.teile = [Ding(150, 31, 0, (16, 6, 3.2, "r", 0), FARBEN["grau"]), Ding(234, 29, 0, (2, 2, 9.6, "r", 0), FARBEN["blau"])]
    return ton, W.kalibrieren(w.foto(), leer, ton), sehen.maske(leer, ton)
def sortierer(ab, strom, mech, farbe=False, modus="regeln"):
    daten = json.load(open(sortieren.REGELN, encoding="utf8")); daten["modus"] = modus; ton, H, leer = ab
    s = W.Turm(mech, strom, Regeln(daten), ton, H, leer, [38, 60], daten, lambda: farbe, lambda _: None); s.nach_farbe = farbe; return s
def pruefe_erkennung(ab):
    fehler = n = 0; ab_x = []
    for i, art in enumerate(ARTEN):
        for w, x, z, f in ((0, 60, 1, "rot"), (4, 170, 1, "gelb"), (90, 95, 1, "weiss"), (176, 280, 2, "schwarz"), (30, 200, 2, "blau")):
            d = lege(x, z, w, i, f); u = d.umriss()
            if u[:, 0].min() < 2 or u[:, 0].max() > 328 or u[:, 1].max() > 62: continue
            welt = Welt(i); welt.teile = [d]; t, teile = sortierer(ab, None, None).auswerten(welt.foto()); n += 1
            if len(t) != 1 or t[0][2] != art[4]: fehler += 1; print("  falsch:", art, w, f, t, teile); continue
            ab_x += [t[0][0] - u[:, 0].min(), t[0][1] - u[:, 0].max()]
    print(f"Erkennung in der Rinne: {n - fehler} von {n} richtig, Kanten {min(ab_x):+.1f} bis {max(ab_x):+.1f} mm"); return fehler, n
def lauf(ab, saat, farbe=False, modus="regeln", zahl=24):
    uhr = Uhr(); W.time = sortieren.time = uhr; r = random.Random(saat); welt = Welt(saat, 2); namen = list(FARBEN)
    nach = [(r.uniform(.1, 1.2), lege(0, r.uniform(.5, 3), r.choice((0, 0, 0, 90)) + r.uniform(-4, 4), r.randrange(len(ARTEN) - 2), r.choice(namen))) for _ in range(zahl)]
    m = Mechanik(welt, uhr, nach); s = sortierer(ab, Strom(welt, uhr, m), m, farbe, modus); zeit = s.lauf(lambda: True); name = {v: k for k, v in FARBEN.items()}; richtig = falsch = 0
    for t, k in m.kisten:
        soll = t.soll if not farbe else {"rot": 1, "gelb": 2, "orange": 2, "gruen": 3, "blau": 4, "weiss": 5, "grau": 5}.get(name[t.farbe], 6)
        if modus == "auto": soll = k
        if k == soll: richtig += 1
        elif k != 6: falsch += 1; print("  falsch:", t.art, name[t.farbe], "in", k, "statt", soll)
    rest = len(welt.teile) + len(m.offen) + len(m.fallen)
    print(f"Lauf {modus}{' Farbe' if farbe else ''} {saat}: {zahl} Teile, {richtig} richtig, {falsch} falsch, {len(m.kisten) - richtig - falsch} Rücklauf, {m.gestoert} auf drehender Rutsche, {rest} übrig, gezählt {sum(s.zahl.values())}, {zeit - W.LEERLAUF:.0f} s")
    return zahl, richtig, falsch, m.gestoert, rest, m.zeilen
def pruefe_tempo(ab):
    for rutsch in (0., 12.):                          # flach genug / zu steil
        uhr = Uhr(); W.time = sortieren.time = uhr; w = Welt(5, 2); w.teile = [lege(30, 1, 0, 2, "rot")]; m = Mechanik(w, uhr); m.rutsch = rutsch; s = sortierer(ab, Strom(w, uhr, m), m); v = W.messen(s, lambda _: None)
        assert abs(v - 65) < 4 and s.band[1] == round(60 * math.sqrt(80 / v)) and s.rutscht == (rutsch > 0), (v, s.band, s.rutscht)
def pruefe_logik():
    """Zwei Teile mit verschiedenem Ziel: nebeneinander gehen beide in den Rücklauf, hintereinander wartet das zweite, bis das erste gefallen ist und die Rutsche steht."""
    for abstand, soll in ((3, {6}), (60, {1, 3})):
        b = bahn.Bahn(); t = 0.; orte = [200., 200. - abstand]; ziele = set(); gefallen = {}
        while t < 12 and len(gefallen) < 2:
            b.sicht(t, [(x - 8, x + 8, k) for i, (x, k) in enumerate(zip(orte, (1, 3))) if i not in gefallen]); _, an2, ort = b.stelle(t + .05); t += .06
            for i in (0, 1):
                orte[i] += 80 * .06 * an2
                if i not in gefallen and orte[i] > bahn.KIPP: gefallen[i] = t; ziele.add(ort); assert t >= b.steht - .06, "Rutsche dreht noch"
        assert ziele == soll and len(gefallen) == 2, (abstand, ziele)
        if abstand > 50: assert gefallen[1] - gefallen[0] > .55 + bahn.schwenkzeit(104) - .1, gefallen
    b = bahn.Bahn(v2=140.); x = 20.                   # lernt das Tempo der Rinne
    for i in range(40): b.sicht(i * .1, [(x, x + 16, 1)]); b.stelle(i * .1); x += 6.
    assert abs(b.v2 - 60) < 4, b.v2
    assert bahn.raster(31.8, 15.9) == (4, 2) and bahn.raster(11.2, 8) == (1, 1) and not bahn.raster(32, 11.2) and not bahn.raster(48, 5) and bahn.raster(8.1, 7.8) == (1, 1)
    assert abs(bahn.schwenkzeit(54) - .465) < .01 and abs(bahn.schwenkzeit(262) - 1.088) < .01

if __name__ == "__main__":
    pruefe_logik(); ab, halb = einrichten(), einrichten(2); zeilen = []
    with ProcessPoolExecutor(6) as pool:
        erk, tempo = pool.submit(pruefe_erkennung, ab), pool.submit(pruefe_tempo, halb); laeufe = [pool.submit(lauf, halb, *a) for a in ((1,), (2,), (3, True), (4, False, "auto"))]
        fehler, n = erk.result(); tempo.result(); laeufe = [l.result() for l in laeufe]
    for z, r, f, gestoert, rest, ze in laeufe: zeilen += [q for q in ze if q[0] == "G"]; assert f <= 1 and r >= z * .5 and gestoert <= 1 and rest == 0, (z, r, f, gestoert, rest)
    assert fehler <= n * .06
    if sys.argv[1:]: open(sys.argv[1], "w").write("\n".join(zeilen) + "\n")
    print("Programm des Sortierturms: alle Tests bestanden.")
