"""Test ohne Hardware: künstliche Kamerabilder eines Bandes voller Teile, das echte Hauptprogramm und ein nachgebauter ESP32.
Aufruf: python test_pi.py [Datei]   (schreibt die Fahrbefehle für firmware/test_anlage.cpp in die Datei)"""
import json, math, random, sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
import arm, sehen, sortieren
from regeln import Regeln

GURT = (150, 40, 200)                    # BGR, magenta
FARBEN = {"rot": (35, 30, 190), "gelb": (40, 190, 235), "gruen": (60, 140, 40), "blau": (170, 90, 20), "weiss": (225, 228, 230), "grau": (150, 150, 148), "schwarz": (32, 30, 30), "orange": (30, 120, 235)}
# Noppen lang, breit, Höhe mm, Form, erwartete Regel aus regeln.json (Größe)
ARTEN = [(2, 1, 9.6, "r", 2), (1, 1, 3.2, "r", 2), (2, 2, 9.6, "r", 2), (2, 2, 3.2, "o", 1), (1, 1, 9.6, "o", 1), (4, 1, 9.6, "r", 3), (6, 1, 3.2, "r", 3), (8, 1, 3.2, "r", 3),
         (4, 2, 9.6, "r", 4), (3, 2, 9.6, "r", 4), (8, 2, 3.2, "r", 4), (4, 4, 3.2, "r", 5), (6, 4, 3.2, "r", 5), (8, 6, 3.2, "r", 5), (3, 3, 3.2, "l", 6)]
LICHT = (np.linspace(.85, 1.1, 2304)[None, :, None] * np.linspace(1.05, .9, 1296)[:, None, None]).astype('f4')   # ungleiche Beleuchtung
AUGE = 286.                              # mm Kamera über dem Band
SICHT = np.array([[-.2, -6.2, 1160], [6.1, -.2, 645], [2e-5, 3e-5, 1]])   # Band mm -> Bildpunkte: lange Bildseite quer zum Band, Kamera leicht schief

class Uhr:
    t = 0.
    def monotonic(self): return self.t
    def sleep(self, s): self.t += max(s, 1e-3)
class Ding:
    def __init__(self, x, z, w, art, farbe):
        self.x, self.z, self.w, self.art, self.farbe = x, z, w, art, farbe; l, b, self.h, f, self.soll = art; l, b = l * 8 - .2, b * 8 - .2; self.b = b
        self.form = ([(math.cos(i * math.pi / 24) * l / 2, math.sin(i * math.pi / 24) * l / 2) for i in range(48)] if f == "o" else
                     [(-l / 2, -b / 2), (l / 2, -b / 2), (l / 2, -b / 2 + 8), (-l / 2 + 8, -b / 2 + 8), (-l / 2 + 8, b / 2), (-l / 2, b / 2)] if f == "l" else [(-l / 2, -b / 2), (l / 2, -b / 2), (l / 2, b / 2), (-l / 2, b / 2)])
        self.halb = max(math.hypot(*p) for p in self.form)
    def umriss(self):
        c, s = math.cos(math.radians(self.w)), math.sin(math.radians(self.w)); return np.array([(self.x + c * a - s * b, self.z + s * a + c * b) for a, b in self.form])
class Welt:
    def __init__(self, saat): self.z = random.Random(saat); self.r = np.random.default_rng(saat); self.rausch = self.r.normal(0, 5, (1296, 2304, 3)).astype('f4'); self.teile = []; self.ende = []
    def foto(self):
        bild = np.full((1296, 2304, 3), (70, 70, 70), "uint8"); px = lambda q: np.round(cv2.perspectiveTransform(np.float64(q).reshape(1, -1, 2), SICHT)[0] * 16).astype(int)
        poly = lambda q, f: cv2.fillPoly(bild, [px(q)], f, cv2.LINE_AA, 4)
        poly([(-400, -118), (400, -118), (400, 118), (-400, 118)], GURT)
        for t in self.teile:             # Schatten, Seitenflächen, Oberseite mit Höhenversatz
            u = t.umriss(); oben = u * AUGE / (AUGE - t.h); poly(u + [1.5, 2.5], tuple(int(c * .6) for c in GURT))
            poly(cv2.convexHull(np.float32(np.vstack([u, oben]))).reshape(-1, 2) if t.art[3] != "l" else u, tuple(int(c * .7) for c in t.farbe)); poly(oben, t.farbe)
        return cv2.convertScaleAbs(np.maximum(cv2.GaussianBlur(bild, (5, 5), 0) * LICHT + np.roll(self.rausch, self.z.randrange(1296), 0), 0))
class Attrappe(sortieren.Leitung):
    """Spielt ESP32 und Mechanik nach: Greifen gelingt nur, wenn die Backen neben dem Teil auf das Band kommen und es wirklich umfassen."""
    def __init__(self, welt, uhr): self.welt, self.uhr = welt, uhr; self.zeilen = []; self.hand = None; self.alt = None; self.kisten = []; self.daneben = self.angestossen = 0; self.b = (0, uhr.t)
    def sende(self, text):
        if text[0] == "T": return "ok 1 0"
        if text[0] == "B":
            tempo = int(text.split()[2]); mm = self.b[0] / 100 * 50 * (self.uhr.t - self.b[1])
            for t in self.welt.teile: t.x += mm
            weg = [t for t in self.welt.teile if t.x > 150]; self.welt.ende += weg; self.welt.teile = [t for t in self.welt.teile if t.x <= 150]; self.b = (tempo, self.uhr.t); return "ok 0"
        if text[0] == "W":
            self.zeilen.append(text); p, k, h, w, a, _ = map(float, text.split()[1:]); alt, self.alt = self.alt, a
            if alt is None: return "ok 20"
            x = arm.XA + math.sin(math.radians(p)) * arm.L1 + math.sin(math.radians(p + k)) * arm.L2; z = arm.ZA + math.cos(math.radians(p)) * arm.L1 + math.cos(math.radians(p + k)) * arm.L2
            x, z = (x - arm.XA) * .4 + 1.5, z * .4 - 1.5                      # Spiel und Verzug des Arms
            weite = (math.sin(math.radians(a)) * arm.LG + 5) * .8; r = math.radians(-(p + k + w)); e, n = np.array([math.cos(r), math.sin(r)]), np.array([-math.sin(r), math.cos(r)])
            if h < 2 and not self.hand and a < alt - .01:                    # Backen schließen
                for t in self.welt.teile:
                    u = t.umriss() - [x, z]; laengs, quer = u @ e, u @ n
                    if quer.min() > 8 or quer.max() < -8 or not (laengs.min() < 0 < laengs.max()): continue
                    if np.ptp(laengs) > weite and laengs.min() > -weite / 2 - 5 and laengs.max() < weite / 2 + 5: self.hand = t; self.welt.teile.remove(t); break
            if self.hand and h > 20 and a > alt + .01: self.kisten.append((self.hand, p, k)); self.hand = None
        return "ok 20" if text[0] == "W" else "ok 0"

def teil_auf(x, z, w, i, farbe): return Ding(x, z, w, ARTEN[i], FARBEN[farbe])
def einrichten():
    w = Welt(1); ton = sehen.gurtton(w.foto()[500:800]); platte, stein = Ding(2, -1, 0, (16, 6, 3.2, "r", 0), FARBEN["grau"]), Ding(90, 0, 0, (2, 2, 9.6, "r", 0), FARBEN["blau"])
    w.teile = [platte, stein]; return ton, sehen.kalibrieren(w.foto(), ton)
def pruefe_erkennung(ton, H):
    fehler = 0; n = 0; abw = []
    for i, art in enumerate(ARTEN):
        for w, (x, z), f in ((0, (20, 10), "rot"), (37, (-15, -8), "gelb"), (90, (0, 0), "blau"), (118, (30, -20), "weiss"), (64, (-40, 20), "schwarz")):
            welt = Welt(i); welt.teile = [teil_auf(x, z, w, i, f)]; teile, m = sehen.finden(sehen.entzerren(welt.foto(), H), ton); n += 1
            soll = "rund" if art[3] == "o" else "rechteck" if art[3] == "r" else "sonst"; t = teile[0] if len(teile) == 1 else None
            if not t or t.form != soll or t.noppen != art[:2] or t.farbe != f or (g := sehen.griff(t, m)) is None: fehler += 1; print("  falsch:", art, w, f, t); continue
            abw.append(math.hypot(t.x - x + 2, t.z - z - 1) if art[3] != "l" else 0)
    print(f"Erkennung: {n - fehler} von {n} richtig, Lagefehler höchstens {max(abw):.1f} mm"); return fehler, n
def lauf(ton, H, modus, farbe, saat, zahl=30):
    """Ein Haufen kommt über das Band. Rückgabe: Teile gesamt, richtig, falsch, Rücklauf."""
    uhr = Uhr(); sortieren.time = uhr; welt = Welt(saat); esp = Attrappe(welt, uhr); daten = json.load(open(sortieren.ORT / "regeln.json", encoding="utf8")); daten["modus"] = modus
    s = sortieren.Sortierer(esp, welt, Regeln(daten), ton, H, daten, lambda: farbe, lambda _: None); offen = zahl; griffe = 0; r = welt.z
    def nachlegen():
        nonlocal offen
        for _ in range(60):
            if not offen: return
            t = teil_auf(r.uniform(-250, -150), r.uniform(-92, 92), r.uniform(0, 180), r.randrange(len(ARTEN)), r.choice(list(FARBEN)))
            if abs(t.umriss()[:, 1]).max() < 114 and all(math.hypot(t.x - u.x, t.z - u.z) > (t.halb + u.halb) * r.uniform(.55, 1.1) for u in welt.teile): welt.teile.append(t); offen -= 1; return
    runden = 0
    while (offen or welt.teile) and runden < 60:
        if sum(t.x < -100 for t in welt.teile) < 3: nachlegen(); nachlegen()
        griffe += s.runde(); runden += 1
    richtig = falsch = 0; name = {v: k for k, v in FARBEN.items()}
    for t, p, k in esp.kisten:
        i = min(range(1, 7), key=lambda i: abs(arm.kiste(i)[0] - p)); assert abs(arm.kiste(i)[0] - p) < .1
        soll = t.soll if not farbe else {"rot": 1, "gelb": 2, "orange": 2, "gruen": 3, "blau": 4, "weiss": 5, "grau": 5}.get(name[t.farbe], 6)
        if modus == "auto": soll = i
        richtig += i == soll; falsch += i != soll
        if i != soll: print("  falsch:", t.art, name[t.farbe], "in", i, "statt", soll)
    print(f"Lauf {modus}{' Farbe' if farbe else ''}: {zahl} Teile, {richtig} richtig, {falsch} falsch, {len(welt.ende)} Rücklauf, {griffe - len(esp.kisten)} Fehlgriffe, {uhr.t:.0f} s Wartezeit, {len(esp.zeilen) * arm.TAKT / max(1, griffe):.1f} s je Griff")
    return zahl, richtig, falsch, len(welt.ende), esp.zeilen, griffe - len(esp.kisten)

def pruefe_usb():
    """USB-Kamera: alte Bilder aus dem Puffer dürfen nie ausgewertet werden, Automatik muss aus sein."""
    class Falsch:
        def __init__(self, *_): self.n = 0; self.w = {}
        def isOpened(self): return True
        def set(self, was, wert): self.w[was] = wert; return True
        def get(self, was): return 7
        def grab(self): self.n += 1; return True
        def read(self): self.n += 1; return True, np.full((1080, 1920, 3), min(self.n, 255), "uint8")
    echt, sortieren.cv2.VideoCapture = cv2.VideoCapture, Falsch; uhr, sortieren.time = sortieren.time, Uhr(); lese = Falsch.read
    def read(self): sortieren.time.sleep(.03); return lese(self)
    Falsch.read = read
    try:
        k = sortieren.UsbKamera(); vor = k.c.n; b = k.foto(); assert b[0, 0, 0] == vor + 4 and k.c.w[cv2.CAP_PROP_AUTOFOCUS] == 0 and k.c.w[cv2.CAP_PROP_FOCUS] == 7
    finally: sortieren.cv2.VideoCapture = echt; sortieren.time = uhr
def pruefe_taster():
    l = Attrappe(Welt(1), Uhr()); assert l.taster() == (True, 0)

if __name__ == "__main__":
    pruefe_taster()
    ton, H = einrichten()
    pruefe_usb()
    # Übereinander liegende Teile dürfen nicht als ein Teil gegriffen werden
    w = Welt(3); w.teile = [teil_auf(0, 0, 10, 10, "rot"), teil_auf(6, 5, 70, 8, "gelb")]; t, m = sehen.finden(sehen.entzerren(w.foto(), H), ton); assert all(sehen.griff(x, m) is None for x in t), "Überlappung gegriffen"
    # Alle Greifstellen, Breiten und Schachteln bleiben in den Grenzen, die das ESP32-Programm annimmt
    ecken = []
    for x in (-74, 0, 74):
        for z in (-106, 0, 106):
            for breite in (3, 8, 24, 50):
                for k in range(1, 7):
                    weg, _ = arm.greifen((arm.XA + x * 2.5, z * 2.5, 30, breite), k, 7 - k)
                    assert all(-166 <= p <= 89 and -136 <= q <= 0 and -11.3 <= h * .4 <= 27 and abs(w) <= 100 and -8 <= a <= 56 for p, q, h, w, a in weg), (x, z, breite, k)
                    if breite == 50 and x and z: ecken += [f"W {p:.2f} {q:.2f} {h * .4:.2f} {w:.2f} {a:.2f} 40" for p, q, h, w, a in weg] if k == 1 else []
    zeilen = []
    with ProcessPoolExecutor(4) as pool:
        erk = pool.submit(pruefe_erkennung, ton, H); laeufe = [pool.submit(lauf, ton, H, *a) for a in (("regeln", False, 1), ("regeln", False, 2), ("regeln", True, 3), ("auto", False, 4))]
        fehler, n = erk.result(); laeufe = [l.result() for l in laeufe]
    for z, r, f, rest, ze, fehl in laeufe:
        zeilen += ze; assert f <= 2 and r >= z * .6 and fehl <= 3, (z, r, f, rest, fehl)
    assert fehler <= n * .05
    try: Regeln({"modus": "auto", "band_mm_s": 50, "vorschub_mm": 110, "groesse": [{"name": "x", "kiste": 9}], "farbe": []}); raise SystemExit("falsche Schachtel nicht gemeldet")
    except ValueError: pass
    if sys.argv[1:]: open(sys.argv[1], "w").write("\n".join(ecken + zeilen) + "\n")
    print("Pi-Programm: alle Tests bestanden.")
