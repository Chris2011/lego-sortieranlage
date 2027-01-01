"""Bilderkennung: Teile auf dem magentafarbenen Gurt finden, vermessen und einen Griff suchen.
Bandkoordinaten in mm: x = Laufrichtung, z = quer (+z = weg vom Arm), Nullpunkt unter der Kamera."""
import math
from dataclasses import dataclass, field
import cv2
import numpy as np

PX = 4                        # Bildpunkte je mm im entzerrten Bild
FELD = (200, 236)             # Ausschnitt in mm: längs, quer (= Gurtbreite)
GREIFBAR = (74, 106)          # so weit reicht der Arm vom Nullpunkt
BACKE = 16                    # Breite der Backen in mm
BREITE_MAX = 50               # breiteste greifbare Seite: 6 Noppen

@dataclass
class Teil:
    x: float; z: float; laenge: float; breite: float; winkel: float      # mm und Grad der langen Seite
    form: str; farbe: str; gemischt: bool; am_rand: bool
    kontur: np.ndarray = field(repr=False)
    @property
    def noppen(self): return max(1, round(self.laenge / 8)), max(1, round(self.breite / 8))

def gurtton(leer, anteil=.3):
    """Farbton des leeren Gurts (HSV) lernen. anteil: so viel vom Bild muss er mindestens füllen."""
    hsv = cv2.cvtColor(leer, cv2.COLOR_BGR2HSV).reshape(-1, 3); kraeftig = hsv[(hsv[:, 1] > 90) & (hsv[:, 2] > 40)]
    if len(kraeftig) < len(hsv) * anteil: raise ValueError("Gurt nicht erkannt: Bild zu dunkel oder Gurtfarbe zu blass")
    return int(np.argmax(np.bincount(kraeftig[:, 0], minlength=180)))
def maske(bild, ton):
    """255 = Teil, 0 = Gurt. Entscheidend ist der Farbton, deshalb stören Schatten kaum."""
    hsv = cv2.cvtColor(cv2.GaussianBlur(bild, (3, 3), 0), cv2.COLOR_BGR2HSV); gurt = np.zeros(bild.shape[:2], "uint8")
    for v in (-180, 0, 180):                    # Farbton ist ein Kreis: 0 liegt neben 179
        a, b = max(0, ton - 8 + v), min(179, ton + 8 + v)
        if a <= b: gurt |= cv2.inRange(hsv, (a, 86, 29), (b, 255, 255))
    m = cv2.bitwise_not(gurt); kern = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    return cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, kern), cv2.MORPH_CLOSE, kern)

def kalibrieren(bild, ton):
    """Bild -> Bandkoordinaten. Unter der Kamera liegt eine Platte 6×16 (128 × 48 mm) längs, dahinter Richtung Bandende ein Stein 2×2."""
    kont = sorted(cv2.findContours(maske(bild, ton), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[::-1]
    h, b = bild.shape[:2]; innen = [c for c in kont if cv2.contourArea(c) > h * b * .002 and not (c.reshape(-1, 2) <= 1).any() and not (c.reshape(-1, 2) >= [b - 2, h - 2]).any()]
    if len(innen) < 2: raise ValueError("Platte 6×16 und Stein 2×2 nicht gefunden")
    ecken = cv2.boxPoints(cv2.minAreaRect(innen[0])); stein = innen[1].reshape(-1, 2).mean(0); mitte = ecken.mean(0)
    kante = [ecken[1] - ecken[0], ecken[2] - ecken[1]]; laengs = max(kante, key=np.linalg.norm); laengs = laengs / np.linalg.norm(laengs)
    if abs(np.dot(stein - mitte, laengs)) < np.linalg.norm(stein - mitte) * .8: raise ValueError("Stein 2×2 liegt nicht in Laufrichtung hinter der Platte")
    laengs = laengs * np.sign(np.dot(stein - mitte, laengs)); quer = np.array([-laengs[1], laengs[0]])      # Blick von oben: +z liegt rechts von der Laufrichtung
    soll = [(math.copysign(64, np.dot(e - mitte, laengs)), math.copysign(24, np.dot(e - mitte, quer))) for e in ecken]
    ziel = np.array([((x + FELD[0] / 2) * PX, (z + FELD[1] / 2) * PX) for x, z in soll], "f4")
    return cv2.getPerspectiveTransform(ecken.astype("f4"), ziel)
def entzerren(bild, H, feld=FELD): return cv2.warpPerspective(bild, H, (feld[0] * PX, feld[1] * PX), flags=cv2.INTER_AREA)

def farbname(bgr):
    h, s, v = map(int, cv2.cvtColor(np.uint8([[bgr]]), cv2.COLOR_BGR2HSV)[0, 0])
    if v < 55: return "schwarz"
    if s < 60: return "weiss" if v > 185 else "grau"
    for grenze, name in ((6, "rot"), (18, "orange"), (36, "gelb"), (88, "gruen"), (128, "blau"), (150, "violett"), (180, "rot")):
        if h <= grenze: return name
def finden(eben, ton, feld=FELD, gurt=None):
    """Alle Teile im entzerrten Bild und die Maske. gurt: 255, wo der leere Gurt zu sehen ist (beim Sortierturm die leere Rinne)."""
    m = maske(eben, ton); aus = []
    if gurt is not None: m &= gurt
    for c in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
        fl = cv2.contourArea(c) / PX ** 2
        if fl < 15: continue
        (cx, cy), (b, h), w = cv2.minAreaRect(c)
        if b < h: b, h, w = h, b, w + 90
        fuell = fl * PX ** 2 / max(1, b * h); umfang = cv2.arcLength(c, True); rund = 4 * math.pi * fl * PX ** 2 / umfang ** 2
        form = "rund" if b / h < 1.45 and fuell < .86 and rund > .84 else "rechteck" if fuell > .88 else "sonst"
        q = c.reshape(-1, 2); rand = (q <= 1).any() or (q[:, 0] >= m.shape[1] - 2).any() or (q[:, 1] >= m.shape[0] - 2).any()
        if rand and h < 4 * PX: continue            # Streifen neben dem Gurt
        x0, y0 = np.maximum(q.min(0) - 3, 0); x1, y1 = q.max(0) + 4; hier = np.s_[y0:y1, x0:x1]       # nur der Ausschnitt um das Teil, das spart die meiste Zeit
        innen = np.zeros_like(m[hier]); cv2.drawContours(innen, [c], -1, 255, -1, offset=(-int(x0), -int(y0))); innen = cv2.erode(innen, np.ones((5, 5), "uint8")) & m[hier]
        bgr = eben[hier][innen > 0]
        if len(bgr) < 20: continue
        bgr = bgr[:: max(1, len(bgr) // 2000)]
        # Zwei deutlich verschiedene Farbtöne in einer Fläche: Teile liegen übereinander oder berühren sich
        stich = cv2.cvtColor(bgr[None], cv2.COLOR_BGR2LAB)[0].astype("f4"); stich[:, 0] *= .35
        _, zu, mitten = cv2.kmeans(stich, 2, None, (3, 12, .5), 2, cv2.KMEANS_PP_CENTERS)
        gemischt = np.linalg.norm(mitten[0] - mitten[1]) > 30 and .12 < zu.mean() < .88
        med = np.median(bgr, axis=0)
        aus.append(Teil(cx / PX - feld[0] / 2, cy / PX - feld[1] / 2, b / PX, h / PX, w % 180, form, farbname(med), bool(gemischt), bool(rand), c))
    return aus, m

def griff(t, m):
    """Griff (x, z, Richtung, Breite) in mm oder None. Beide Backen brauchen freien Platz neben dem Teil."""
    if t.am_rand or t.gemischt: return None
    hy, hx = m.shape; q = t.kontur.reshape(-1, 2); rand = 20 * PX; ox, oy = (int(v) for v in np.maximum(q.min(0) - rand, 0)); ex, ey = (int(v) for v in q.max(0) + rand)
    andere = m[oy:ey, ox:ex].copy(); selbst = np.zeros_like(andere)                          # Ausschnitt: Teil und 20 mm rundherum, die Backen brauchen höchstens 12
    cv2.drawContours(andere, [t.kontur], -1, 0, -1, offset=(-ox, -oy)); cv2.drawContours(selbst, [t.kontur], -1, 255, -1, offset=(-ox, -oy))
    def frei(bild, x, z, r, quer0, quer1):
        """Rechteck ab quer0 bis quer1 in Richtung r, BACKE breit, liegt auf dem Gurt und ist leer."""
        r = math.radians(r); e, n = np.array([math.cos(r), math.sin(r)]), np.array([-math.sin(r), math.cos(r)]); mitte = np.array([x + FELD[0] / 2, z + FELD[1] / 2])
        p = np.array([mitte + e * a + n * b for a, b in ((quer0, -BACKE / 2), (quer1, -BACKE / 2), (quer1, BACKE / 2), (quer0, BACKE / 2))]) * PX
        if (p < 0).any() or (p > [hx, hy]).any(): return False
        p = p.round().astype(int) - (ox, oy); ax, ay = np.maximum(p.min(0), 0); bx, by = p.max(0) + 1; teil = bild[ay:by, ax:bx]
        f = np.zeros_like(teil); cv2.fillConvexPoly(f, p - (ax, ay), 255); return cv2.countNonZero(cv2.bitwise_and(f, teil)) < .02 * cv2.countNonZero(f)
    for richtung, breite, lang in ((t.winkel + 90, t.breite, t.laenge), (t.winkel, t.laenge, t.breite)):
        if breite > BREITE_MAX: continue
        r = math.radians(richtung + 90)
        for d in sorted(np.arange(-lang / 2 + 4, lang / 2 - 3.9, 4), key=abs) if lang > 12 else [0]:
            x, z = t.x + math.cos(r) * d, t.z + math.sin(r) * d
            if abs(x) > GREIFBAR[0] or abs(z) > GREIFBAR[1]: continue
            px, pz = int((x + FELD[0] / 2) * PX), int((z + FELD[1] / 2) * PX)
            if not selbst[min(hy - 1, pz) - oy, min(hx - 1, px) - ox]: continue
            if all(frei(andere, x, z, richtung, *q) for q in ((-breite / 2 - 8, -breite / 2 - .5), (breite / 2 + .5, breite / 2 + 8))): return x, z, richtung, breite
    return None
