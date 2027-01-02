"""Was für ein Teil ist das? Sorten nach den Kategorien von BrickLink, erkannt an Umriss, Löchern, Kanten und Größe.
Das Netz steht in sorten.npz und entsteht mit werkzeug/sorten_lernen.py aus den 3D-Formen der Teile."""
import math, pathlib
import cv2
import numpy as np
import sehen

# Sorte: (Gruppe, BrickLink-Kategorien als (Nummer, Unternummern) in StudioCategoryDefinition.txt)
SORTEN = {"Steine": ("normal", {13: (0, 1, 2, 3)}), "Platten": ("normal", {70: (0, 1, 2), 106: (2,)}), "Fliesen": ("normal", {97: (0, 1, 2)}), "Schrägen": ("normal", {81: (0, 1, 2, 4), 106: (0, 1)}),
          "Runde Teile": ("normal", {13: (5,), 70: (3,), 97: (3,), 20: (0, 1), 25: (0, 1), 26: (-1,)}),
          "Lochbalken": ("technic", {94: (3, 9, 10, 13)}), "Pins und Verbinder": ("technic", {94: (4, 12)}), "Achsen": ("technic", {94: (2,)}), "Zahnräder": ("technic", {94: (8,)}), "Verkleidungen": ("technic", {94: (11,)}),
          "Technic, übrige": ("technic", {94: (0, 1, 5, 6, 7, 14, 15)}), "Sonderformen": ("sonder", {})}      # {} = alle anderen Kategorien
NAMEN = list(SORTEN); GRUPPE = [SORTEN[n][0] for n in NAMEN]
# Durchgang: Schachtel 1 bis 5. Was fehlt oder unsicher ist, kommt in Schachtel 6
DURCHGAENGE = {"trennen": ["technic", "normal", "sonder"], "normal": NAMEN[:5], "technic": NAMEN[5:10]}
RASTER = (16, 8)                                      # Felder längs und quer, in denen Kanten gezählt werden

def merkmale(eben, m, t):
    """Zahlenreihe fürs Netz. Das Teil wird längs gedreht und auf 16×8 Felder gestreckt; die echte Größe und der Ort stehen extra dabei, denn am Rand des Bilds sieht die Kamera hohe Teile von der Seite."""
    (cx, cy), (b, h), w = cv2.minAreaRect(t.kontur)
    if b < h: b, h, w = h, b, w + 90
    bb, hh = int(b) + 8, int(h) + 8; M = cv2.getRotationMatrix2D((cx, cy), w, 1); M[:, 2] += (bb / 2 - cx, hh / 2 - cy)
    flaeche = np.zeros(m.shape, "uint8"); cv2.drawContours(flaeche, [t.kontur], -1, 255, -1)
    innen = cv2.warpAffine(flaeche & m, M, (bb, hh)); ganz = cv2.warpAffine(flaeche, M, (bb, hh)); grau = cv2.warpAffine(cv2.cvtColor(eben, cv2.COLOR_BGR2GRAY), M, (bb, hh)).astype("f4")
    da = innen > 127; mitte = float(np.median(grau[da])) if da.any() else 1.
    g = cv2.GaussianBlur(np.where(da, grau / max(mitte, 20), 1.).astype("f4"), (0, 0), 1.2); dx, dy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
    staerke = np.minimum(np.hypot(dx, dy), 1.); richtung = (np.arctan2(dy, dx) % math.pi) * 6 / math.pi; schicht = [da.astype("f4"), (ganz > 127).astype("f4") - da, g - 1]
    for k in range(6): d = np.abs(richtung - k); schicht.append(staerke * np.maximum(0, 1 - np.minimum(d, 6 - d)))
    felder = np.stack([cv2.resize(s, RASTER, interpolation=cv2.INTER_AREA) for s in schicht]); felder[3:] = np.sqrt(felder[3:])
    fl = cv2.contourArea(t.kontur); umfang = max(1., cv2.arcLength(t.kontur, True)); l, q = b / sehen.PX, h / sehen.PX; huelle = max(1., cv2.contourArea(cv2.convexHull(t.kontur)))
    zahlen = [l / 40, q / 20, math.log(l / 8), math.log(q / 8), fl / (b * h), 4 * math.pi * fl / umfang ** 2, fl / huelle, da.sum() / max(1, (ganz > 127).sum()), cx / sehen.PX / 172 - 1, cy / sehen.PX / 34 - 1, math.cos(math.radians(2 * w)), math.sin(math.radians(2 * w))]
    for mass in (l, q): r = 2 * math.pi * mass / 8; zahlen += [math.cos(r), math.sin(r)]                   # Lage im Noppenraster
    return np.concatenate([felder.ravel(), zahlen]).astype("f4")

class Netz:
    def __init__(self, datei=pathlib.Path(__file__).parent / "sorten.npz"):
        d = np.load(datei); self.mitte, self.breite = d["mitte"], d["breite"]; self.lagen = [(d[f"w{i}"].astype("f4"), d[f"b{i}"]) for i in range(len([k for k in d.files if k[0] == "w"]))]
    def sicher(self, x):
        """Wahrscheinlichkeit je Sorte."""
        x = (x - self.mitte) / self.breite
        for i, (w, b) in enumerate(self.lagen): x = x @ w + b; x = np.maximum(x, 0) if i < len(self.lagen) - 1 else x
        x = np.exp(x - x.max(-1, keepdims=True)); return x / x.sum(-1, keepdims=True)

def beschriftung(durchgang):
    """Was in den Schachteln landet, von 1 an."""
    return [{"technic": "Technic", "normal": "Normale Teile", "sonder": "Sonderformen"}.get(z, z) for z in DURCHGAENGE[durchgang]] if durchgang else []
def schachtel(p, durchgang, grenze=.7):
    """Schachtel 1 bis 5 oder 6, wenn das Teil nicht in diesen Durchgang gehört oder die Erkennung unsicher ist. p: Wahrscheinlichkeit je Sorte."""
    for k, ziel in enumerate(DURCHGAENGE[durchgang], 1):
        if sum(float(q) for q, n, g in zip(p, NAMEN, GRUPPE) if ziel in (n, g)) >= grenze: return k
    return 6
