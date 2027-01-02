"""Hauptprogramm des Sortierturms, läuft auf dem PC (USB-Kamera) und auf dem Raspberry Pi (Pi-Kamera oder USB-Kamera).
  python3 turm_sortieren.py               sortiert nach regeln.json (Taster = Start/Pause, Schalter = nach Farbe)
  python3 turm_sortieren.py trennen       1. Durchgang: 1 = Technic, 2 = normale Teile, 3 = Sonderformen
  python3 turm_sortieren.py normal        2. Durchgang: 1 = Steine, 2 = Platten, 3 = Fliesen, 4 = Schrägen, 5 = runde Teile
  python3 turm_sortieren.py technic       3. Durchgang: 1 = Lochbalken, 2 = Pins und Verbinder, 3 = Achsen, 4 = Zahnräder, 5 = Verkleidungen
  python3 turm_sortieren.py einrichten    leere Rinne lernen und Kamera ausrichten
  python3 turm_sortieren.py mitte         Drehrutsche in Mittelstellung (zum Zusammenbau)
  python3 turm_sortieren.py schachtel 1..6  Rutsche über eine Schachtel stellen (Drehrichtung prüfen)
  python3 turm_sortieren.py band 1..2     5 Sekunden laufen lassen: 1 = Band, 2 = Rinne
  python3 turm_sortieren.py tempo         Tempo der Rinne messen, turm.json anpassen und das Gefälle prüfen
  python3 turm_sortieren.py zeigen        ein Foto auswerten, nichts bewegen; Ergebnis in erkannt.jpg. Auch mit Durchgang: zeigen technic
Tempo des Bands und Stärke des Rüttelmotors in Prozent: turm.json. Sorten: regeln.json, wie bei der Arm-Anlage.
"""
import json, math, sys, threading, time
import cv2
import numpy as np
import sehen, sorten, sortieren
from bahn import Bahn, RUECKLAUF, KIPP, raster
from regeln import Regeln

ABGLEICH = sortieren.ORT / "turm_abgleich.json"; LEER = sortieren.ORT / "turm_leer.png"; BAND = sortieren.ORT / "turm.json"
SOLL = 80.                                            # mm/s der Teile in der Rinne
FELD = (344, 68)                                      # Bildausschnitt in mm: längs, quer. Die Rinne ist 336 × 64
AUGE = (168., 32., 300.)                              # Kamera über der Rinne: längs, quer, Abstand vom Boden (KAMERA in werkzeug/turm.py)
X0 = -4.                                              # linke Kante des Ausschnitts, 0 = Stirnwand der Rinne
ERKENNEN_AB = 150.                                    # mm ab Stirnwand, ab hier erkennt das Netz die Sorte (wie in werkzeug/sorten_lernen.py)
LEERLAUF = 25.                                        # Sekunden ohne neues Teil, dann Pause

def noppen(t):
    """Länge und Breite in Noppen oder None. Abseits der Bildmitte sieht die Kamera Seitenflächen mit, hohe Teile wirken dort länger: für Platte und Stein herausrechnen, was besser ins Raster passt, gilt."""
    p = t.kontur[:, 0] / sehen.PX + [X0 - AUGE[0], -FELD[1] / 2]; w = math.radians(t.winkel); bester = None      # Mitte der Rinne = quer unter der Kamera
    for h in (3.2, 9.6):
        f = 1 - h / AUGE[2]; mm = []
        for e in ((math.cos(w), math.sin(w)), (-math.sin(w), math.cos(w))): q = p @ e; a, b = q.min(), q.max(); mm.append(b * (f if b > 0 else 1) - a * (f if a < 0 else 1))
        lang, breit = max(mm), min(mm); n = raster(lang, breit)
        if n and (bester is None or abs(lang - 8 * n[0]) + abs(breit - 8 * n[1]) < bester[0]): bester = (abs(lang - 8 * n[0]) + abs(breit - 8 * n[1]), n)
    return bester and bester[1]

def kalibrieren(bild, leer, ton):
    """Bild -> Ausschnitt FELD. In der Rinne liegt eine Platte 6×16 längs, davor Richtung Auslauf ein Stein 2×2. Rundum ist die Anlage zu sehen, deshalb zählt die Form.
    Die Lage in Laufrichtung kommt aus dem Foto der leeren Rinne: Dort ist der Auslauf zu sehen."""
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
    else: raise ValueError("Platte 6×16 und Stein 2×2 in der Rinne nicht gefunden")
    quer = np.array([-laengs[1], laengs[0]]); soll = [(math.copysign(64, np.dot(e - mitte, laengs)), math.copysign(24, np.dot(e - mitte, quer))) for e in ecken]
    M = lambda dx, dz: cv2.getPerspectiveTransform(ecken.astype("f4"), np.array([((x + dx) * sehen.PX, (z + dz) * sehen.PX) for x, z in soll], "f4"))
    b, h = 720, 200; gurt = cv2.bitwise_not(cv2.warpPerspective(sehen.maske(leer, ton), M(b / 2, h / 2), (b * sehen.PX, h * sehen.PX), borderValue=255)); _, marken, werte, _ = cv2.connectedComponentsWithStats(gurt)      # die Rinne ist die Fläche, auf der die Platte liegt
    n = marken[h * sehen.PX // 2, b * sehen.PX // 2]
    if not n: raise ValueError("Leere Rinne und Platte passen nicht zusammen, Kamera verrutscht?")
    x, y = np.nonzero(marken == n)[::-1]; ende = np.median([x[y == q].max() for q in range(y.min() + 20, y.max() - 20, 8) if (y == q).any()]) / sehen.PX - b / 2; z = (np.percentile(y, 1) + np.percentile(y, 99)) / 2 / sehen.PX - h / 2
    return M(KIPP - ende - X0, FELD[1] / 2 - z)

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
    def __init__(self, leitung, strom, regeln, ton, H, leer, band, daten, farbe=lambda: False, melde=print, durchgang=None):
        super().__init__(leitung, strom, regeln, ton, H, daten, farbe, melde); self.band = list(band); self.bahn = Bahn(); self.nach_farbe = False; self.durchgang = durchgang; self.netz = sorten.Netz() if durchgang else None
        gurt = cv2.bitwise_not(cv2.warpPerspective(leer, H, (FELD[0] * sehen.PX, FELD[1] * sehen.PX), borderValue=255))
        self.gurt = cv2.erode(gurt, np.ones((5, 5), "uint8"))
    def auswerten(self, foto):
        """Foto -> (Teile in der Rinne als (hinten, vorn, Schachtel), Teile mit allen Angaben)."""
        eben = sehen.entzerren(foto, self.H, FELD); teile, m = sehen.finden(eben, self.ton, FELD, self.gurt); aus = []
        for t in teile:
            x = t.kontur[:, 0, 0]; x0, x1 = x.min() / sehen.PX + X0, (x.max() + 1) / sehen.PX + X0
            if self.netz:                             # gelernt ist nur die vordere Hälfte der Rinne, dort fällt die Entscheidung
                aus.append((x0, x1, 0 if x1 > KIPP - 4 or x0 < ERKENNEN_AB else RUECKLAUF if t.gemischt else sorten.schachtel(self.netz.sicher(sorten.merkmale(eben, m, t)), self.durchgang))); continue
            nop = noppen(t) if t.form == "rechteck" else t.noppen
            if nop: t.laenge, t.breite = 8. * nop[0], 8. * nop[1]
            aus.append((x0, x1, 0 if x1 > KIPP - 4 else RUECKLAUF if t.gemischt or not nop else self.regeln.kiste(t, self.nach_farbe)[0]))      # nur wer ganz zu sehen ist, wird beurteilt
        return aus, teile
    def takt(self):
        """Ein Bild auswerten, Band, Rinne und Rutsche stellen."""
        zeit, foto = self.k.bild(); self.bahn.sicht(zeit, self.auswerten(foto)[0]); an1, an2, k = self.bahn.stelle(time.monotonic()); self.l.sende(f"G {self.band[0] * an1:.0f} {self.band[1] * an2:.0f} {k}")
    def lauf(self, weiter):
        """Sortiert, bis weiter() falsch wird oder lange nichts mehr kommt."""
        ort, v2 = self.bahn.ort, self.bahn.v2; self.bahn = Bahn(v2=v2); self.bahn.ort = ort; self.bahn.zuletzt = start = time.monotonic(); letzte = 0.
        try:
            while weiter() and time.monotonic() - self.bahn.zuletzt < LEERLAUF:
                if time.monotonic() - letzte > 1: self.nachladen(); self.nach_farbe = self.farbe(); letzte = time.monotonic()
                self.takt()
        finally: self.l.sende("S")
        for k, n in self.bahn.zahl.items(): self.zahl[k] = self.zahl.get(k, 0) + n
        return time.monotonic() - start

def messen(s, melde=print):
    """Ein Teil liegt hinten in der Rinne: rütteln, Tempo messen, Stärke anpassen. Danach muss es ohne Rütteln liegen bleiben, sonst ist die Rinne zu steil."""
    orte = []; ende = time.monotonic() + 15
    try:
        while time.monotonic() < ende and (not orte or orte[-1][1] < 220):
            zeit, foto = s.k.bild(); f, _ = s.auswerten(foto); orte += [(zeit, f[0][0])] if len(f) == 1 else []; s.l.sende(f"G 0 {s.band[1]} {RUECKLAUF}")
    finally: s.l.sende("S")
    time.sleep(.6); steht = []
    for _ in range(12): f, _ = s.auswerten(s.k.bild()[1]); steht += [f[0][0]] if len(f) == 1 else []
    laufend = [o for o in orte if o[1] > orte[0][1] + 8]                                  # Anlaufen nicht mitzählen
    if len(laufend) < 4: raise RuntimeError("Teil bewegt sich nicht: Stärke in turm.json erhöhen oder hintere Säulen eine Platte höher")
    v = np.polyfit(*zip(*laufend), 1)[0]; s.band[1] = round(min(100, max(25, s.band[1] * math.sqrt(SOLL / v)))); melde(f"Rinne: {v:.0f} mm/s, Soll {SOLL:.0f}. Neuer Wert: {s.band[1]} %")      # die Kraft der Unwucht wächst mit dem Quadrat der Drehzahl
    s.rutscht = not steht or steht[-1] - steht[0] > 3
    if s.rutscht: melde("Teil rutscht ohne Rütteln weiter: Rinne zu steil. Hintere Säulen je eine Platte niedriger, dann noch einmal messen.")
    return v

def main(was):
    Leitung = sortieren.Leitung
    if was[:1] == ["mitte"]: Leitung().sende("M"); return
    if was[:1] == ["schachtel"]: Leitung().sende(f"G 0 0 {int(was[1])}"); return
    band = json.load(open(BAND, encoding="utf8"))["band"]
    if was[:1] == ["band"]:
        l, n = Leitung(), int(was[1]) - 1
        for _ in range(10): l.sende("G " + " ".join(str(band[i] * (i == n)) for i in range(2)) + f" {RUECKLAUF}"); time.sleep(.5)
        l.sende("S"); return
    durchgang = next((w for w in was if w in sorten.DURCHGAENGE), None)
    if was and not durchgang and was[0] not in ("einrichten", "tempo", "zeigen"): sys.exit(f"Unbekannt: {was[0]}. Möglich: {', '.join(sorten.DURCHGAENGE)}, einrichten, tempo, zeigen, mitte, schachtel, band")
    daten = json.load(open(sortieren.REGELN, encoding="utf8")); regeln = Regeln(daten); strom = Strom(sortieren.Kamera())
    if was[:1] == ["einrichten"]:
        input("Rinne leer räumen, dann Enter. "); leer = strom.bild()[1]; ton = sehen.gurtton(leer, .08)
        input("Platte 6×16 längs mitten in die Rinne legen, 1 cm davor Richtung Auslauf einen Stein 2×2. Dann Enter. ")
        H = kalibrieren(strom.bild()[1], leer, ton); cv2.imwrite(str(LEER), sehen.maske(leer, ton)); json.dump({"ton": ton, "H": H.tolist()}, open(ABGLEICH, "w")); print("Gespeichert. Farbton", ton); return
    if not ABGLEICH.exists(): sys.exit("Zuerst: python3 turm_sortieren.py einrichten")
    ab = json.load(open(ABGLEICH)); H = np.array(ab["H"]); s = Turm(None, strom, regeln, ab["ton"], H, cv2.imread(str(LEER), cv2.IMREAD_GRAYSCALE), band, daten, durchgang=durchgang)
    if was[:1] == ["zeigen"]:
        foto = strom.bild()[1]; f, teile = s.auswerten(foto); eben = sehen.entzerren(foto, H, FELD)
        for t, q in zip(teile, f): cv2.drawContours(eben, [t.kontur], -1, (0, 200, 0), 2); print(t, "-> Schachtel", q[2] or "noch nicht ganz zu sehen")
        cv2.imwrite(str(sortieren.ORT / "erkannt.jpg"), eben); return
    s.l = l = Leitung(); s.farbe = lambda: l.taster()[0]
    if was[:1] == ["tempo"]: messen(s); json.dump({"band": s.band}, open(BAND, "w")); return
    l.sende(f"G 0 0 {RUECKLAUF}"); time.sleep(1.5); l.sende("S"); print(*(f"Schachtel {k}: {n}" for k, n in enumerate(sorten.beschriftung(durchgang), 1)), "Bereit. Taster drücken.", sep="\n"); stand = l.taster()[1]
    while True:
        while l.taster()[1] == stand: time.sleep(.05)
        stand = l.taster()[1]; s.lauf(lambda: l.taster()[1] == stand); stand = l.taster()[1]
        print("Pause. Taster drücken.", s.zahl)
if __name__ == "__main__": main(sys.argv[1:])
