"""Bewegungsplan für den Film der Sortieranlage: Teile auf dem Band und die Fahrten aus pi/arm.py und pi/regeln.json.
Aufruf: python film_anlage.py  ->  video/public/ablauf-anlage.json"""
import json, math, os, random, sys
from types import SimpleNamespace
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HIER, "..", "pi"))
import arm, ldraw as L
from regeln import Regeln
arm.PRESS = 0                                        # im Bild sollen die Lippen nur anliegen
regeln = Regeln({**json.load(open(os.path.join(HIER, "..", "pi", "regeln.json"), encoding="utf8")), "modus": "regeln"})
rnd = random.Random(4); GURT1, GURT2 = 319., 200.
# Halt, Teil, Farbe, x, z auf dem Band (LDU, Mitte unter der Kamera), Winkel
HALTE = [[("2431", 14, 60, -70, 25), ("3062b", 4, -70, 40, 0), ("3032", 71, 90, 170, 80)],
         [("3001", 1, -90, -150, 140), ("3003", 2, 80, 90, 35), ("3795", 25, 20, -20, 100), ("6141", 14, -110, 190, 0)],
         [("3710", 15, 95, 80, 60), ("3941", 322, -40, 200, 0), ("3069b", 4, -60, -170, 20)]]
VOR = 110 / .4; TV = 110 / 50                          # Vorschub je Halt in LDU, Dauer
def masse(nr): a, b = L.bbox(nr + ".dat"); return a, b
teile, weg, steht, t = [], [], (1, 20.), 0.
p, k = arm.kiste(1); weg.append((p, k, arm.OBEN, 0, 20)); takt = arm.TAKT; baender = []
def warte(s): weg.extend([weg[-1]] * round(s / takt))
for n, halt in enumerate(HALTE):
    baender.append([len(weg) * takt, len(weg) * takt + TV]); warte(TV + .6); foto = len(weg) * takt - .4
    for nr, farbe, x, z, w in halt:
        a, b = masse(nr); l, br = (b - a)[0] * .4, (b - a)[2] * .4; rund = nr in ("3062b", "6141", "3941")
        if l < br: l, br = br, l
        laengs = (b - a)[0] >= (b - a)[2]
        T = SimpleNamespace(form="rund" if rund else "rechteck", farbe="grau", noppen=(max(1, round(l / 8)), max(1, round(br / 8)))); ziel, name = regeln.kiste(T, False)
        stueck, marken = arm.greifen((arm.XA + x, z, w + 90, br), ziel, *steht); i0 = len(weg); weg += stueck; steht = (ziel, stueck[-1][4])
        teile.append(dict(nr=nr, farbe=farbe, x=arm.XA + x, z=z, w=w if laengs else w - 90, halt=n, unten=float(b[1]), l=l / .4, b=br / .4, ww=w, rund=rund,
                          noppen=f"{T.noppen[1]}×{T.noppen[0]}", kiste=ziel, foto=foto, start=i0 * takt, fest=(i0 + marken["fest"] - 1) * takt, los=(i0 + marken["los"]) * takt))
    warte(.2)
# Haufen: lose Teile im Trichter und auf dem Zuführband, nur Kulisse
form = ["3001", "3003", "3004", "3010", "3020", "3023", "3795", "3034", "3062b", "3069b", "2431", "87079", "3068b", "3941", "3040b", "3022", "3710", "3005"]; farben = [4, 14, 1, 2, 15, 25, 71, 322, 0]; haufen = []
for i in range(210):
    lage = 0 if i < 70 else 1 + (i - 70) // 47; eng = 1 - .1 * lage
    haufen.append(dict(nr=rnd.choice(form), farbe=rnd.choice(farben), x=rnd.uniform(-790, -215) if lage else rnd.uniform(-790, -205), z=rnd.uniform(-245, 245) * eng, lage=lage, w=rnd.uniform(0, 360), kipp=rnd.uniform(-28, 28) if lage else rnd.uniform(-3, 3), roll=rnd.uniform(-28, 28) if lage else 0, unten=0.))
for h in haufen: h["unten"] = float(masse(h["nr"])[1][1])
json.dump(dict(takt=takt, weg=[[round(v, 2) for v in q] for q in weg], teile=teile, haufen=haufen, baender=baender, vor=VOR, gurt=[GURT1, GURT2]), open(os.path.join(HIER, "..", "video", "public", "ablauf-anlage.json"), "w"))
print(f"{len(weg) * takt:.1f} s", [(q["nr"], q["noppen"], q["kiste"], round(q["start"], 1), round(q["fest"], 1), round(q["los"], 1)) for q in teile])
