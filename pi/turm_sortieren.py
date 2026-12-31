"""Hauptprogramm des Sortierturms, läuft auf dem PC (USB-Kamera) und auf dem Raspberry Pi (Pi-Kamera oder USB-Kamera).
  python3 turm_sortieren.py               sortiert (Taster = Start/Pause, Schalter = nach Farbe)
  python3 turm_sortieren.py einrichten    leeren Gurt lernen und Kamera ausrichten
  python3 turm_sortieren.py mitte         Drehrutsche in Mittelstellung (zum Zusammenbau)
  python3 turm_sortieren.py schachtel 1..6  Rutsche über eine Schachtel stellen (Drehrichtung prüfen)
  python3 turm_sortieren.py band 1..2     ein Band 5 Sekunden laufen lassen
  python3 turm_sortieren.py tempo         Tempo von Band 2 messen und turm.json anpassen
  python3 turm_sortieren.py zeigen        ein Foto auswerten, nichts bewegen; Ergebnis in erkannt.jpg
Tempo der Bänder in Prozent: turm.json. Sorten: regeln.json, wie bei der Arm-Anlage.
"""
import json, math, sys, threading, time
import cv2
import numpy as np
import sehen, sortieren
from bahn import Bahn, RUECKLAUF
from regeln import Regeln

ABGLEICH = sortieren.ORT / "turm_abgleich.json"; LEER = sortieren.ORT / "turm_leer.png"; BAND = sortieren.ORT / "turm.json"
SOLL = 150.                                           # mm/s von Band 2
X0 = -8.                                              # linke Kante des Bildausschnitts sehen.FELD in Anlagenmaßen, die Kamera steht bei 92
KANTE = 190.                                          # hier sieht die Kamera das Ende von Band 2
FREI = 37.                                            # ab hier ragt nichts mehr unter Band 1
LEERLAUF = 25.                                        # Sekunden ohne neues Teil, dann Pause

def kalibrieren(bild, leer, ton):
    """Bild -> Ausschnitt sehen.FELD. Auf Band 2 liegt eine Platte 6×16 längs, dahinter Richtung Bandende ein Stein 2×2. Rundum ist die Anlage zu sehen, deshalb zählt die Form.
    Die Lage in Laufrichtung kommt aus dem Foto des leeren Bands: Dort ist das Bandende zu sehen."""
    platten, steine = [], []
    for c in cv2.findContours(sehen.maske(bild, ton), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0]:
        fl = cv2.contourArea(c)
        if fl < bild.shape[0] * bild.shape[1] * 5e-4: continue
        r = cv2.minAreaRect(c); a, b = max(r[1]), max(1, min(r[1]))
        if fl / (a * b) < .9: continue
        if abs(a / b / (128 / 48) - 1) < .14: platten.append((fl, r))
        elif a / b < 1.3: steine.append((fl, r))
    for fl, r in sorted(platten, key=lambda p: -p[0]):
        ecken = cv2.boxPoints(r); mitte = ecken.mean(0); kante = [ecken[1] - ecken[0], ecken[2] - ecken[1]]; lang = max(np.linalg.norm(k) for k in kante); laengs = max(kante, key=np.linalg.norm) / lang
        nah = [(abs(w), w) for f, s in steine if .02 < f / fl < .08 for d in [np.array(s[0]) - mitte] for w in [np.dot(d, laengs)] if .5 * lang < abs(w) < .85 * lang and np.linalg.norm(d - w * laengs) < .25 * lang]
        if nah: laengs = laengs * np.sign(min(nah)[1]); break
    else: raise ValueError("Platte 6×16 und Stein 2×2 auf Band 2 nicht gefunden")
    quer = np.array([-laengs[1], laengs[0]]); soll = [(math.copysign(64, np.dot(e - mitte, laengs)), math.copysign(24, np.dot(e - mitte, quer))) for e in ecken]
    M = lambda dx, dz: cv2.getPerspectiveTransform(ecken.astype("f4"), np.array([((x + dx) * sehen.PX, (z + dz) * sehen.PX) for x, z in soll], "f4"))
    b, h = 400, 400; gurt = cv2.bitwise_not(cv2.warpPerspective(sehen.maske(leer, ton), M(b / 2, h / 2), (b * sehen.PX, h * sehen.PX), borderValue=255)); _, marken, werte, _ = cv2.connectedComponentsWithStats(gurt)      # Band 2 ist die Fläche, auf der die Platte liegt
    n = marken[h * sehen.PX // 2, b * sehen.PX // 2]
    if not n: raise ValueError("Leerer Gurt und Platte passen nicht zusammen, Kamera verrutscht?")
    x, y = np.nonzero(marken == n)[::-1]; ende = np.median([x[y == q].max() for q in range(y.min() + 40, y.max() - 40, 8) if (y == q).any()]) / sehen.PX - b / 2; z = (np.percentile(y, 1) + np.percentile(y, 99)) / 2 / sehen.PX - h / 2
    return M(KANTE - ende - X0, sehen.FELD[1] / 2 - z)

class Strom:
    """Liest die Kamera dauernd in einem eigenen Faden und hält nur das neueste Bild mit seiner Uhrzeit bereit."""
    def __init__(self, kamera):
        self.k = kamera; self.neu = threading.Condition(); self.letztes = None; self.nr = 0; self.fehler = None; threading.Thread(target=self.lies, daemon=True).start()
    def lies(self):
        try:
            while True:
                if hasattr(self.k.c, "read"):
                    ok, b = self.k.c.read()
                    if not ok: raise RuntimeError("USB-Kamera liefert kein Bild")
                else: b = self.k.foto()
                with self.neu: self.letztes = (time.monotonic() - .04, b); self.nr += 1; self.neu.notify_all()      # Belichtung und Übertragung dauern rund 40 ms
        except Exception as f:
            with self.neu: self.fehler = f; self.neu.notify_all()
    def bild(self):
        """Wartet auf ein Bild, das noch nicht abgeholt wurde. Rückgabe: (Zeit, Bild)."""
        with self.neu:
            nr = self.nr
            if not self.neu.wait_for(lambda: self.nr != nr or self.fehler, 3): raise RuntimeError("Kamera antwortet nicht")
            if self.fehler: raise self.fehler
            return self.letztes

class Turm(sortieren.Sortierer):
    def __init__(self, leitung, strom, regeln, ton, H, leer, band, daten, farbe=lambda: False, melde=print):
        super().__init__(leitung, strom, regeln, ton, H, daten, farbe, melde); self.band = list(band); self.bahn = Bahn(); self.nach_farbe = False
        gurt = cv2.bitwise_not(cv2.warpPerspective(leer, H, (sehen.FELD[0] * sehen.PX, sehen.FELD[1] * sehen.PX), borderValue=255)); gurt[:, :int((33 - X0) * sehen.PX)] = 0      # links davon liegt Band 1
        self.gurt = cv2.erode(gurt, np.ones((5, 5), "uint8"))
    def auswerten(self, foto):
        """Foto -> (Teile auf Band 2 als (hinten, vorn, Schachtel), Teile mit allen Angaben)."""
        teile, _ = sehen.finden(sehen.entzerren(foto, self.H), self.ton, gurt=self.gurt); aus = []
        for t in teile:
            x = t.kontur[:, 0, 0]; x0, x1 = x.min() / sehen.PX + X0, (x.max() + 1) / sehen.PX + X0
            aus.append((x0, x1, 0 if x0 < FREI or x1 > KANTE - 4 else RUECKLAUF if t.gemischt else self.regeln.kiste(t, self.nach_farbe)[0]))      # nur wer ganz zu sehen ist, wird beurteilt
        return aus, teile
    def takt(self):
        """Ein Bild auswerten, Bänder und Rutsche stellen."""
        zeit, foto = self.k.bild(); self.bahn.sicht(zeit, self.auswerten(foto)[0]); an1, an2, k = self.bahn.stelle(time.monotonic()); self.l.sende(f"G {self.band[0] * an1:.0f} {self.band[1] * an2:.0f} {k}")
    def lauf(self, weiter):
        """Sortiert, bis weiter() falsch wird oder lange nichts mehr kommt."""
        ort = self.bahn.ort; self.bahn = Bahn(); self.bahn.ort = ort; self.bahn.zuletzt = start = time.monotonic(); letzte = 0.
        try:
            while weiter() and time.monotonic() - self.bahn.zuletzt < LEERLAUF:
                if time.monotonic() - letzte > 1: self.nachladen(); self.nach_farbe = self.farbe(); letzte = time.monotonic()
                self.takt()
        finally: self.l.sende("S")
        for k, n in self.bahn.zahl.items(): self.zahl[k] = self.zahl.get(k, 0) + n
        return time.monotonic() - start

def messen(s, melde=print):
    """Ein Teil liegt hinten auf Band 2: laufen lassen, Tempo messen, Prozent anpassen."""
    orte = []; ende = time.monotonic() + 8
    try:
        while time.monotonic() < ende and (not orte or orte[-1][1] < 150):
            zeit, foto = s.k.bild(); f, _ = s.auswerten(foto); orte += [(zeit, f[0][0])] if len(f) == 1 else []; s.l.sende(f"G 0 {s.band[1]} {RUECKLAUF}")
    finally: s.l.sende("S")
    orte = [o for o in orte if o[1] > orte[0][1] + 8]                                     # Anlaufen nicht mitzählen
    if len(orte) < 4: raise RuntimeError("Kein Teil gesehen, das sich bewegt")
    v = np.polyfit(*zip(*orte), 1)[0]; s.band[1] = round(min(100, max(20, s.band[1] * SOLL / v))); melde(f"Band 2: {v:.0f} mm/s, Soll {SOLL:.0f}. Neuer Wert: {s.band[1]} %"); return v

def main(was):
    Leitung = sortieren.Leitung
    if was[:1] == ["mitte"]: Leitung().sende("M"); return
    if was[:1] == ["schachtel"]: Leitung().sende(f"G 0 0 {int(was[1])}"); return
    band = json.load(open(BAND, encoding="utf8"))["band"]
    if was[:1] == ["band"]:
        l, n = Leitung(), int(was[1]) - 1
        for _ in range(10): l.sende("G " + " ".join(str(band[i] * (i == n)) for i in range(2)) + f" {RUECKLAUF}"); time.sleep(.5)
        l.sende("S"); return
    daten = json.load(open(sortieren.REGELN, encoding="utf8")); regeln = Regeln(daten); strom = Strom(sortieren.Kamera())
    if was[:1] == ["einrichten"]:
        input("Beide Bänder leer räumen, dann Enter. "); leer = strom.bild()[1]; ton = sehen.gurtton(leer)
        input("Platte 6×16 längs mitten auf Band 2 legen, 1 cm davor Richtung Bandende einen Stein 2×2. Dann Enter. ")
        H = kalibrieren(strom.bild()[1], leer, ton); cv2.imwrite(str(LEER), sehen.maske(leer, ton)); json.dump({"ton": ton, "H": H.tolist()}, open(ABGLEICH, "w")); print("Gespeichert. Gurtton", ton); return
    if not ABGLEICH.exists(): sys.exit("Zuerst: python3 turm_sortieren.py einrichten")
    ab = json.load(open(ABGLEICH)); H = np.array(ab["H"]); s = Turm(None, strom, regeln, ab["ton"], H, cv2.imread(str(LEER), cv2.IMREAD_GRAYSCALE), band, daten)
    if was[:1] == ["zeigen"]:
        foto = strom.bild()[1]; f, teile = s.auswerten(foto); eben = sehen.entzerren(foto, H)
        for t, q in zip(teile, f): cv2.drawContours(eben, [t.kontur], -1, (0, 200, 0), 2); print(t, "-> Schachtel", q[2] or "noch nicht ganz zu sehen")
        cv2.imwrite(str(sortieren.ORT / "erkannt.jpg"), eben); return
    s.l = l = Leitung(); s.farbe = lambda: l.taster()[0]
    if was[:1] == ["tempo"]: messen(s); json.dump({"band": s.band}, open(BAND, "w")); return
    l.sende(f"G 0 0 {RUECKLAUF}"); time.sleep(1.5); l.sende("S"); print("Bereit. Taster drücken."); stand = l.taster()[1]
    while True:
        while l.taster()[1] == stand: time.sleep(.05)
        stand = l.taster()[1]; s.lauf(lambda: l.taster()[1] == stand); stand = l.taster()[1]
        print("Pause. Taster drücken.", s.zahl)
if __name__ == "__main__": main(sys.argv[1:])
