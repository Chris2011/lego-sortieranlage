"""Erzeugt die große Sortieranlage: Trichter, zwei Bänder, Kamera, großer Schwenkarm (SCARA) mit Parallelgreifer.
Koordinaten: x = Laufrichtung der Bänder, y nach oben, z quer (Arm steht bei -z). Einheit LDU (20 = 1 Noppe, 8 = 1 Platte, 1 LDU = 0,4 mm).
Aufruf: python anlage.py  ->  schreibt modell-anlage.json, netze-anlage.bin und lego-sortieranlage.mpd
"""
import collections, math
import numpy as np
import modell as M
from modell import T, Ry, Rx, Rz, setz, teil, reihe, STEIN, PLATTE, LOCH, WEISS, SCHWARZ, ROT, BLAU, GELB, GRUEN, HELL, DUNKEL, ORANGE, AZUR
teile, schritte = M.teile, M.schritte
MAGENTA, KARTON, METALL = 26, 19, 80
X, Y, Z = np.eye(3)

BAU = {"Rahmen": "Frame", "Band": "Belt", "Turm": "Tower", "Oberarm": "Upper arm", "Unterarm": "Forearm", "Greifer": "Gripper", "Kamera": "Camera", "Aufbau": "Set-up"}
def schritt(de, text, en, text_en, bau, **bild):
    """bild: az/el = Blickrichtung, nur = gezeigte Baugruppen, allein = nur Teile dieses Schritts."""
    bild = dict(dict(az=35, el=32, nur=None if bau == "Aufbau" else ["Rahmen", "Band"] if bau in ("Rahmen", "Band") else [bau]), **bild)
    schritte.append(dict(titel=de, text=text, bau=bau, mal=1, bild=bild, en=dict(titel=en, text=text_en, bau=BAU[bau])))
def achsen(x, y, ort):
    """Matrix aus den Weltrichtungen der lokalen x- und y-Achse."""
    m = np.eye(4); m[:3, 0] = x; m[:3, 1] = y; m[:3, 2] = np.cross(m[:3, 0], m[:3, 1]); m[:3, 3] = ort; return m
def balken(nr, farbe, ort, loch, laengs, gruppe):
    """Liftarm: loch = Lochachse, laengs = Längsrichtung (LDraw +z)."""
    m = np.eye(4); m[:3, 1] = loch; m[:3, 2] = -np.asarray(laengs, float); m[:3, 0] = np.cross(m[:3, 1], m[:3, 2]); m[:3, 3] = ort; teil(nr, farbe, m, gruppe)
def entlang(nr, farbe, ort, richtung, gruppe):
    """Pin oder Achse (lokal x) in Richtung x, y oder z."""
    teil(nr, farbe, T(*ort) @ {"x": np.eye(4), "y": Rz(90), "z": Ry(90)}[richtung], gruppe)
def rad(nr, farbe, ort, richtung, gruppe, dreh=0):
    """Zahnrad, Buchse, Verbinder (lokale Achse z)."""
    teil(nr, farbe, T(*ort) @ {"x": Ry(90), "y": Rx(90), "z": np.eye(4)}[richtung] @ Rz(dreh), gruppe)

# ===================================================================== HAUPTMASSE
YR1, YR2 = 294, 174                                   # Walzenachsen Zuführband / Sortierband
ZUF, SOR = (-840, 60), (20, 940)                      # x der Walzen
WR = 22                                               # Walze + Gurt
BANDHOEHE = YR2 + WR + 2                              # Gurt liegt auf den Noppen des Betts
XA, ZA = 560, -660                                    # Schulterachse
YO, YE = 530, 602                                     # Mitte Drehkranz Schulter / Ellbogen
L1, L2 = 500, 490                                     # Oberarm, Unterarm bis Greiferachse
YH = 458                                              # Greifservo-Ebene, Greifer geschlossen auf dem Band
LG, YPIV = 80, 85                                     # Schwingenlänge, Drehpunkte unter YH
R_KISTE = 747; KISTEN = [-80 - 25 * i for i in range(6)]
KNICK = -133.                                         # so weit zieht der Ellbogen beim Schwenken ein
KAMERA = (XA, 914, 0)
NEUTRAL = -90                                         # Bauhaltung: Arm zeigt nach -x

# ===================================================================== EIGENE NETZE (kein LEGO)
K, C = M.kasten, M.zyl
def ring(b, t, h, w):                                 # offene Schachtel
    return [K((-b, 0, -t), (b, w, t)), K((-b, w, -t), (-b + w, h, t)), K((b - w, w, -t), (b, h, t)), K((-b, w, -t), (b, h, -t + w)), K((-b, w, t - w), (b, h, t))]
def gurt(x0, x1, y, r, b=295, d=2, n=16):
    """Gurtschleife um zwei Walzen."""
    w = np.linspace(-math.pi / 2, math.pi / 2, n + 1); pfad = [(x1 - 0 + math.cos(a), math.sin(a), x1) for a in w] + [(-math.cos(a), -math.sin(a), x0) for a in w]
    aussen = [((x1 if i <= n else x0) + (math.cos(w[i]) if i <= n else -math.cos(w[i - n - 1])) * r, y + (math.sin(w[i]) if i <= n else -math.sin(w[i - n - 1])) * r) for i in range(2 * n + 2)]
    t, k = [], []
    for i in range(len(aussen)):
        (a, c), (e, f) = aussen[i], aussen[(i + 1) % len(aussen)]; p, q, u, v = (a, c, -b), (e, f, -b), (e, f, b), (a, c, b)
        t += [[p, q, u], [p, u, v]]; k += [[p, q], [v, u]]
    return np.array(t), np.array(k)
M.eigen.update({
    # Standardservo mit runder 25T-Metallscheibe. Ursprung = Oberseite der Scheibe auf der Achse, lange Seite nach +z.
    "ds3225": M.bau(K((-25, -117, -25), (25, -16, 75)), K((-25, -53, -43), (25, -47, -25)), K((-25, -53, 75), (25, -47, 93)), C(15, -16, -6), C(31, -6, 0, n=32)),
    "m3x35": M.bau(C(3.75, -6, 70, n=12), C(7, 70, 76, n=12)),
    "gurt1": M.bau(gurt(*ZUF, YR1, WR + 1)), "gurt2": M.bau(gurt(*SOR, YR2, WR + 1)),
    "kiste": M.bau(*ring(125, 187, 187.5, 5)), "kiste7": M.bau(*ring(125, 187, 187.5, 5)),
    "block": M.bau(*[K((-40, y, -40), (40, y + 23.4, 40)) for y in (-72, -48, -24)], *[C(6, 0, 4, n=12, mitte=(x, z)) for x in (-30, -10, 10, 30) for z in (-30, -10, 10, 30)]),       # dicker Block, nur im Film
    "lippe": M.bau(K((0, -93, -20), (5, -50, 20))),
    "kamera": M.bau(K((-31, 18, -30), (31, 22, 30)), K((-11, 0, -11), (11, 18, 11)), C(8, -3, 0, n=20)),
    "led": M.bau(K((-15, -6, -100), (15, 0, 100)), *[K((-5, -8, z - 5), (5, -6, z + 5)) for z in range(-85, 100, 34)]),
    "raspi": M.bau(K((-106, 0, -70), (106, 4, 70)), K((60, 4, -62), (112, 44, -22)), K((60, 4, -14), (112, 44, 24)), K((55, 4, 30), (112, 38, 68)), K((-98, 4, 50), (30, 25, 63)), K((-30, 4, -22), (10, 10, 18))),
    "netzteil": M.bau(K((-90, 0, -140), (90, 80, 140))),
    "schalter": M.bau(K((-60, 0, -40), (60, 60, 40)), C(14, 60, 72, mitte=(-28, 0)), K((18, 60, -10), (38, 64, 10)), C(5, 62, 90, mitte=(28, 0))),
})

# ===================================================================== RAHMEN
XX = lambda *paare: [(round(a / 20), round(b / 20)) for a, b in paare]
fug = {-1: set(), 1: set()}
def wand(s, y, h, bereiche, loecher=()):
    neu = set()
    for a, b in XX(*bereiche):
        for nr, p, q in reihe(a, b, {"stein": STEIN if h == 24 else PLATTE, "loch": LOCH if h == 24 and loecher else {}}, [round(l / 20) for l in loecher], fug[s]):
            setz(nr, HELL, (p + q) * 10, y + h, s * 310); neu |= {p, q}
    fug[s] = neu
def ohne(a, b, luecken):
    out = []
    for p, q in sorted(luecken): out.append((a, p)); a = q
    return [(p, q) for p, q in out + [(a, b)] if q > p]
A0, A1 = -880, 960
T2 = [80] + [60 + 120 * i for i in range(1, 7)] + [880]; T1 = [-780] + [-800 + 120 * i for i in range(1, 7)] + [20]
def anker(y, xs):
    for x in xs:
        for z in (-160, 160): setz("4282", HELL, x, y + 8, z, 90)
def bett(y, x0, n):
    for i in range(n):                                # die mittlere Platte überbrückt den Stoß der Queranker
        for z in (-200, 0, 200): setz("3033", DUNKEL, x0 + 60 + 120 * i, y + 8, z, 90)
VS, VZ = 880, 0                                       # Mitte der Servokonsolen Sortier- / Zuführband
fuss = [-840, -560, -280, 40, 360, 680, 940]
schritt("Rahmen: Füße", "Sieben Querriegel legen: je zwei Platten 2×16 hintereinander. Dazwischen die Wandstreifen aus Platten 1 breit. Auf einem ebenen Tisch bauen, 90 × 90 cm frei. Auf der Armseite vier weitere Platten 2×16 unter der Wand durchstecken, 7 Noppen ragen nach außen: Dort wird der Turmfuß eingehängt.",
        "Frame: feet", "Lay seven cross bars, each two 2×16 plates end to end. Fill the wall strips between them with 1-wide plates. Build on a level table with 90 × 90 cm of free space. On the arm side, run four more 2×16 plates under the wall, with 7 studs sticking out: the tower foot hooks in there.", "Rahmen", el=50)
anker(0, fuss)
for s in (-1, 1): wand(s, 0, 8, ohne(A0, A1, [(x - 20, x + 20) for x in fuss] + [(XA - 80, XA + 80)] * (s < 0)))
for x in (-60, -20, 20, 60): setz("4282", DUNKEL, XA + x, 8, -300, 90)      # Laschen unter der Wand für den Turmfuß
def wandschritt(n, text="Fugen versetzt zur Lage darunter setzen.", en="Offset the joints from the layer below."):
    schritt(f"Rahmen: Wände, Lage {n}", text, f"Frame: walls, layer {n}", en, "Rahmen")
for i in range(0, 6, 2):
    wandschritt(f"{i + 1} und {i + 2}" , *(("Zwei gleiche Seitenwände, 92 Noppen lang, innen 30 Noppen Abstand. Zwei Lagen Steine. Fugen immer versetzen.", "Two identical side walls, 92 studs long, 30 studs apart on the inside. Two layers of bricks. Always offset the joints.") if i == 0 else ()))
    for j in (i, i + 1):
        for s in (-1, 1): wand(s, 8 + 24 * j, 24, [(A0, A1)])
schritte[-3]["en"]["titel"], schritte[-2]["en"]["titel"], schritte[-1]["en"]["titel"] = ("Frame: walls, layers %s" % n for n in ("1 and 2", "3 and 4", "5 and 6"))

def konsole(xp, steine):
    for x in (-60, 60):
        for i in range(steine): setz("3003", DUNKEL, xp + x, 24 * i + 24, 380)
        for i in (1, 2): setz("3022", DUNKEL, xp + x, 24 * steine + 8 * i, 380)
    for i in (3, 4): setz("3738", DUNKEL, xp, 24 * steine + 8 * i, 380)
def verbinder(xp, y):
    for x in (-70, 70): setz("3666", DUNKEL, xp + x, y + 8, 360, 90)
VL = lambda xp: [(xp - 80, xp - 60), (xp + 60, xp + 80)]
def gemischt(s, *zonen):
    """Mehrere Reihenarten auf gleicher Höhe: alle gegen die Lage darunter versetzen."""
    alt, neu = fug[s], set()
    for y, h, b, l in zonen: fug[s] = alt; wand(s, y, h, b, l); neu |= fug[s]
    fug[s] = neu
SW = "Rahmen"
schritt("Konsole für den Sortierband-Servo", "Außen an der Wand gegenüber vom Arm zwei Säulen aus je fünf Steinen 2×2 und zwei Platten 2×2. Darauf zwei Lochplatten 2×8.",
        "Bracket for the sorting belt servo", "Outside the wall opposite the arm, two columns, each five 2×2 bricks and two 2×2 plates. Put two 2×8 plates with holes on top.", SW, az=28, el=26)
konsole(VS, 5)
schritt("Rahmen: Plattenlage", "Eine Plattenlage auf beide Wände. Zwei Platten 1×6 verbinden die Servokonsole mit der Wand. Zwei Platten 2×10 ragen nach außen: Dort steht später der Kameramast.",
        "Frame: plate layer", "One layer of plates on both walls. Two 1×6 plates tie the servo bracket to the wall. Two 2×10 plates stick out: the camera mast will stand there.", SW, az=28, el=34)
wand(-1, 152, 8, [(A0, A1)]); wand(1, 152, 8, ohne(A0, A1, VL(VS) + [(520, 600)])); verbinder(VS, 152)
for x in (540, 580): setz("3832", DUNKEL, x, 160, 400, 90)
schritt("Lager des Sortierbands", "Lochsteine für die beiden Walzen: Die Löcher liegen 1 Noppe vom Bandanfang und vom Bandende. Dazwischen drei Plattenlagen. In die oberste kommen acht Queranker.",
        "Sorting belt bearings", "Technic bricks for the two rollers: the holes sit 1 stud from the start and the end of the belt. Between them, three layers of plates. The top one holds eight cross ties.", SW, el=40)
for s in (-1, 1): gemischt(s, (160, 24, [(-880, 40)], [20]), (160, 24, [(920, 960)], [940]), (160, 8, [(40, 920)], ()))
for s in (-1, 1): wand(s, 168, 8, [(40, 920)])
for s in (-1, 1): wand(s, 176, 8, ohne(40, 920, [(x - 20, x + 20) for x in T2])); fug[s] |= {-32, 2, 46, 48}
anker(176, T2)
def walze(x, y, name):
    """Achsstöße liegen mitten in einem Rundstein (8 LDU versetzt), sonst knickt die Walze dort."""
    for i in range(24): teil("3941", HELL, T(x, y, -264 + 24 * i) @ Rx(90), name)
    for z in (-232, 8, 248): entlang("3708", SCHWARZ, (x, y, z), "z", name)
    for z in (-325, 325): rad("32123a", HELL, (x, y, z), "z", name)
schritt("Walzen für das Sortierband", "Je 24 Rundsteine 2×2 zur Walze stecken und straff mit Gewebeband umwickeln. Eine Achse 12L in die Mitte schieben, 3 mm zur Servoseite versetzt: So stützt jeder Achsstoß. Walze zwischen die Lochsteine halten, von beiden Seiten je eine Achse 12L nachschieben. Außen halbe Buchsen.",
        "Sorting belt rollers", "Join 24 round 2×2 bricks into each roller and wrap it tightly in cloth tape. Push a 12L axle into the middle, 3 mm off centre towards the servo, so both axle joints sit inside a brick. Hold the roller between the Technic bricks and add a 12L axle from each side. Half bushes go outside.", "Band", nur=["Rahmen", "Band"], el=40)
walze(SOR[0], YR2, "w3"); walze(SOR[1], YR2, "w4")
schritt("Gurtbett des Sortierbands", "Je drei Platten 6×10 nebeneinander auf die Queranker drücken. Die mittlere hält den Stoß der Queranker zusammen. Der Gurt gleitet später auf den Noppen.",
        "Sorting belt bed", "Press rows of three 6×10 plates onto the cross ties. The middle one holds the joint of the cross ties together. The belt will glide on the studs.", SW, el=48)
bett(184, 60, 7)
schritt("Gurt des Sortierbands", "Stoffgurt 236 mm breit, rund 79 cm lang. Offen um beide Walzen und unter dem Bett durchziehen, dann stumpf verkleben. Er soll straff sein, die Walzen müssen sich noch leicht drehen. Kräftiges Magenta wählen: Diese Farbe gibt es bei LEGO selten, so erkennt die Kamera jedes Teil.",
        "Sorting belt fabric", "Fabric belt, 236 mm wide and about 79 cm long. Thread it open around both rollers and under the bed, then butt-join it with tape. It should be taut while the rollers still turn easily. Choose strong magenta: LEGO rarely uses it, so the camera can spot every part.", "Band", nur=["Rahmen", "Band"], el=40)
teil("gurt2", MAGENTA, np.eye(4))
schritt("Servo für das Sortierband", "Orangen Dauerlauf-Servo von oben auf die Konsole setzen, Achse zur Wand. Zwei Pins senkrecht durch Servo-Ohren und Lochplatten. Zahnräder mit 16 Zähnen auf Servo und Walze.",
        "Sorting belt servo", "Set the orange continuous servo on the bracket, axle towards the wall. Push two pins vertically through the servo ears and the plates with holes. 16-tooth gears go on the servo and the roller.", "Band", nur=["Rahmen", "Band"], az=28, el=24)
def bandservo(xs, y, xw, yw, n1, n2, gs, gw):
    teil("geekservo", ORANGE, achsen(-X, -Z, (xs, y, 380)))
    for x in (20, -60): entlang("2780", SCHWARZ, (xs + x, y - 20, 380), "y", "fest")
    rad(n1, HELL, (xs, y, 340), "z", gs); rad(n2, DUNKEL, (xw, yw, 340), "z", gw, 11.25 if n2 == "94925" else 7.5)
bandservo(900, 176, SOR[1], YR2, "94925", "94925", "z4", "w4")

wandschritt("8", "Eine Lage Steine über die ganze Länge. Sie verriegelt die Queranker.", "One layer of bricks along the full length. It locks the cross ties.")
schritte[-1]["en"]["titel"] = "Frame: walls, layer 8"
for s in (-1, 1): wand(s, 184, 24, [(A0, A1)])
wandschritt("9 und 10", "Neunte Lage über die ganze Länge: Das ist der Rand des Sortierbands. Zehnte Lage nur noch im vorderen Drittel. Dort liegt später das höhere Zuführband. Auf den Rand kommen später zwei weitere Platten 2×10 für den Mast.", "Ninth layer along the full length: this is the edge of the sorting belt. The tenth layer covers only the front third, where the higher feeder belt will sit. Two more 2×10 plates for the mast will go on the edge later.")
schritte[-1]["en"]["titel"] = "Frame: walls, layers 9 and 10"
for s in (-1, 1): wand(s, 208, 24, [(A0, A1)])
for s in (-1, 1): wand(s, 232, 24, [(A0, 160)])
schritt("Konsole für den Zuführband-Servo", "Wie die erste Konsole, aber mit zehn Steinen 2×2 je Säule.", "Bracket for the feeder belt servo", "Like the first bracket, but with ten 2×2 bricks per column.", SW, az=28, el=26)
konsole(VZ, 10)
schritt("Lager des Zuführbands", "Eine Lage bis zur Konsolenhöhe, zwei Platten 1×6 halten die Konsole. Dann Lochsteine für die Walzen und acht Queranker wie beim Sortierband.",
        "Feeder belt bearings", "One layer up to bracket height; two 1×6 plates hold the bracket. Then Technic bricks for the rollers and eight cross ties, as on the sorting belt.", SW, el=40)
wand(-1, 256, 24, [(A0, 160)])
gemischt(1, (256, 24, [(A0, -100), (100, 160)], ()), (256, 8, [(-100, 100)], ())); wand(1, 264, 8, [(-100, 100)]); wand(1, 272, 8, ohne(-100, 100, VL(VZ)))
verbinder(VZ, 272)
for s in (-1, 1): gemischt(s, (280, 24, [(-880, -820)], [-840]), (280, 24, [(40, 160)], [60]), (280, 8, [(-820, 40)], ()))
for s in (-1, 1): wand(s, 288, 8, [(-820, 40)])
for s in (-1, 1): wand(s, 296, 8, ohne(-820, 40, [(x - 20, x + 20) for x in T1]))
anker(296, T1)
schritt("Zuführband", "Walzen, Gurtbett und Gurt wie beim Sortierband. Dieser Gurt ist rund 78 cm lang.", "Feeder belt", "Rollers, bed and belt as before. This belt is about 78 cm long.", "Band", nur=["Rahmen", "Band"], el=42)
walze(ZUF[0], YR1, "w1"); walze(ZUF[1], YR1, "w2"); bett(304, -800, 7); teil("gurt1", MAGENTA, np.eye(4))
schritt("Servo für das Zuführband", "Zweiten orangen Servo aufsetzen. Hier 8 Zähne am Servo und 24 Zähne an der Walze: Das Band läuft dreimal langsamer. So zieht das schnellere Sortierband die Teile auseinander.",
        "Feeder belt servo", "Mount the second orange servo. Here use 8 teeth on the servo and 24 on the roller: this belt runs three times slower, so the faster sorting belt pulls the parts apart.", "Band", nur=["Rahmen", "Band"], az=28, el=24)
bandservo(20, 296, ZUF[1], YR1, "3647", "3648b", "z2", "w2")

fq = {}
def quer(x, y, voll, name, h=24):
    a, b = (0, 32) if voll else (1, 31); f = fq.get(name, set()); fq[name] = set()
    for nr, p, q in reihe(a, b, {"stein": STEIN if h == 24 else PLATTE}, fugen_unten=f): setz(nr, HELL, x, y + h, (p + q) * 10 - 320, 90); fq[name] |= {p, q}
schritt("Trichter: Rückwand", "Zwei Lagen Steine als Rand des Zuführbands. Über der hinteren Walze beginnt die Rückwand, knapp über dem Gurt.", "Hopper: rear wall", "Two layers of bricks as the edge of the feeder belt. The rear wall starts above the rear roller, just clear of the belt.", SW, az=140, el=40)
for s in (-1, 1): wand(s, 304, 24, [(A0, 100)])
for s in (-1, 1): wand(s, 328, 24, [(A0, -840), (-820, 100)])
fug_rand = {s: set(fug[s]) for s in (-1, 1)}
quer(-830, 328, True, "h")
schritt("Trichter: hochziehen", "Zwei Lagen für Seitenwände und Rückwand, Ecken im Wechsel verzahnen.", "Hopper: build up", "Two layers for the side and rear walls. Interlock the corners alternately.", SW, az=140, el=40)
for i in (1, 2):
    for s in (-1, 1): wand(s, 328 + 24 * i, 24, [(-820 if i % 2 == 0 else -840, -180)])
    quer(-830, 328 + 24 * i, i % 2 == 0, "h")
schritt("Trichter: Schieber", "Drei Lagen. Vorn kommt der Schieber dazu. Er lässt 42 mm Höhe frei: Das ist der erste und größte von drei Schlitzen.", "Hopper: gate", "Three layers. The gate is added at the front. It leaves 42 mm of clearance: the first and tallest of three slots.", SW, az=50, el=40)
def trichterlage(i):
    h, v = i % 2 == 0, i % 2 == 1 and i > 3
    for s in (-1, 1): wand(s, 328 + 24 * i, 24, [(-820 if h else -840, -200 if v else -180)])
    quer(-830, 328 + 24 * i, h, "h"); i > 3 and quer(-190, 328 + 24 * i, v, "v")
for i in (3, 4, 5): trichterlage(i)
schritt("Trichter: oberer Rand", "Vier weitere Lagen ringsum, Ecken weiter verzahnen. Der Trichter ist jetzt innen 25 × 24 cm groß und 10 cm tief: Platz für zwei Hände voll.", "Hopper: upper rim", "Four more layers all round, corners still interlocked. The hopper now measures 25 × 24 cm inside and is 10 cm deep: room for two handfuls.", SW, az=50, el=40)
for i in (6, 7, 8, 9): trichterlage(i)
KLAPPEN = [(-140, 438), (-60, 422)]                   # Achsen der zwei Klappenreihen: x, y. Die Finger (Liftarme 3L) reichen 49 LDU tiefer
SPERREN = [(-190, 424)] + [(x, y - 49) for x, y in KLAPPEN]          # x und Unterkante der drei Schlitze, von groß nach klein
schritt("Klappen: Auflager", "Vor dem Trichter auf beide Seitenwände zwei Lagen Steine setzen, darauf zwei Stufen mit je einem Lochstein 1×4: hinten eine Steinlage höher, vorn nur eine Plattenlage. Eine Plattenlage mehr oder weniger ändert den Schlitz um 3,2 mm.",
        "Flaps: supports", "In front of the hopper, put two layers of bricks on both side walls, then two steps, each with a 1×4 Technic brick: one brick higher at the rear, only one plate higher at the front. One layer of plates more or less changes the slot by 3.2 mm.", SW, az=50, el=40)
for s in (-1, 1): fug[s] = fug_rand[s]
for y in (352, 376):
    for s in (-1, 1): wand(s, y, 24, [(-180, -20)])
for s in (-1, 1): gemischt(s, (400, 24, [(-180, -100)], ()), (400, 8, [(-100, -20)], ()))
for s in (-1, 1): gemischt(s, (424, 24, [(-180, -100)], [-140]), (408, 24, [(-100, -20)], [-60]))
schritt("Klappen: Achsen und Finger", "Je Reihe zwei Achsen 12L und eine Achse 10L mit zwei Achsverbindern zu einer langen Achse verbinden. Dabei 26 Liftarme 3L mit dem Endloch auffädeln. Außen halbe Buchsen. Jeder Finger muss frei pendeln. Darunter bleiben 28 und 22 mm frei. Dicke Blöcke drücken die Finger hoch, dann fallen sie zurück.",
        "Flaps: axles and fingers", "For each row, join two 12L axles and one 10L axle into one long axle with two axle connectors. Thread on 26 3L liftarms by their end hole as you go. Half bushes go outside. Every finger must swing freely. They leave 28 and 22 mm of clearance. Thick blocks push the fingers up, then they drop back by themselves.", SW, az=50, el=30)
for x, y in KLAPPEN:
    for nr, z in (("3708", -220), ("3708", 20), ("3737", 240)): entlang(nr, SCHWARZ, (x, y, z), "z", "fest")
    for z in (-100, 140): rad("59443", HELL, (x, y, z), "z", "fest")
    for z in (-325, 325): rad("32123a", HELL, (x, y, z), "z", "fest")
    for z in range(-290, 300, 20):
        if z not in (-110, -90, 130, 150): balken("32523", GELB, (x, y - 20, z), Z, Y, "fest")

# ===================================================================== TURM (Schulter fest am Boden), örtlich: Achse = 0,0
M.basis = T(XA, 0, ZA)
def servo(o, zs, gruppe):
    """Servo in der Tasche; o = Mitte Drehkranz, zs = Richtung der langen Servoseite (+1/-1). Er hängt an der Metallscheibe, die Ohren ragen in die Fenster der Stirnwände."""
    teil("ds3225", SCHWARZ, T(0, o - 32, 0) @ (np.eye(4) if zs > 0 else Ry(180)), gruppe)
def keile(o, zs, gruppe, farbe):
    """Vier LEGO-Keile je Tasche: Stein 2×6 hochkant (24) + dünne Liftarme auf den Noppen (10) = 34 LDU. Zwischen den Wänden bleiben 52 LDU für 50 LDU Servo."""
    d = T(0, o - 32, 0) @ (np.eye(4) if zs > 0 else Ry(180))
    for v in (-1, 1):
        for y in (-102, -62):
            teil("2456", farbe, d @ achsen(Z, -v * X, (36 * v, y, 20)), gruppe)
            for q in (-10, 10): balken("32063", farbe, (d @ T(31 * v, y + q, 20))[:3, 3], X, Z, gruppe)
B1 = dict(nur=["Turm"], az=215)
schritt("Turm: Fuß unten", "Vier Platten als Kreuz auslegen, Arme 8 Noppen breit. Die Seite ohne Arm zeigt zum Bandrahmen, dort liegen schon die vier Laschen.",
        "Tower: foot, bottom", "Lay out four plates as a cross, arms 8 studs wide. The side without an arm faces the belt frame, where the four tabs already lie.", "Turm", az=215, el=48)
setz("92438", DUNKEL, 0, 8, 0, 90); setz("92438", DUNKEL, 0, 8, -320, 90); setz("41539", DUNKEL, 160, 8, 20); setz("92438", DUNKEL, -240, 8, 20)
schritt("Turm: Fuß oben", "Zweite Plattenlage, Fugen versetzt. Die zwei Platten 4×12 zum Rahmen hin auf die vier Laschen drücken. So stützen sich Turm und Bandrahmen gegenseitig, ohne Grundbrett und ohne Schrauben.",
        "Tower: foot, top", "Second layer of plates, joints offset. Press the two 4×12 plates on the frame side onto the four tabs. Tower and belt frame then support each other, with no base board and no screws.", "Turm", az=215, el=48)
setz("92438", DUNKEL, -160, 16, 20); setz("3035", DUNKEL, -360, 16, 20, 90); setz("41539", DUNKEL, 0, 16, -380)
for v in (-40, 40): setz("3029", DUNKEL, 120, 16, 20 + v); setz("3029", DUNKEL, v, 16, 220, 90); setz("3029", DUNKEL, v, 16, -180, 90)
def schacht(y, i, h):
    lang, kurz = ("3008", "3009") if h == 24 else ("3460", "3666")
    for v in (-1, 1):
        if i % 2: setz(lang, DUNKEL, 0, y + h, 20 + 70 * v); setz(kurz, DUNKEL, 70 * v, y + h, 20, 90)
        else: setz(lang, DUNKEL, 70 * v, y + h, 20, 90); setz(kurz, DUNKEL, 0, y + h, 20 + 70 * v)
schritt("Turm: Rippen", "Zwei Lagen Steine hochkant auf das Kreuz, Fugen versetzt. Die Reihen laufen durch die Turmwand hindurch, in jeder Lage die andere Richtung. Sie machen den Fuß steif.",
        "Tower: ribs", "Two layers of bricks on the cross, joints offset. The rows run straight through the tower wall, the other direction in each layer. They make the foot stiff.", "Turm", az=215, el=48)
fr = collections.defaultdict(set)
for i in (0, 1):
    for v in (-1, 1):
        for q, (a, b), (k0, k1, k2, k3) in (("z", (-23, 17), (-3, -2, 4, 5)), ("x", (-20, 12), (-4, -3, 3, 4))):
            neu = set()
            for e, f in ([(a, b)] if (q == "z") == (i == 0) else [(a, k0), (k1, k2), (k3, b)]):
                for nr, m, n in reihe(e, f, {"stein": STEIN}, (), fr[q, v]):
                    neu |= {m, n}; c = (m + n) * 10
                    if q == "z": setz(nr, DUNKEL, 70 * v, 40 + 24 * i, c, 90)
                    else: setz(nr, DUNKEL, c, 40 + 24 * i, 20 + 70 * v)
            fr[q, v] = neu
for a, b in ((2, 8), (8, 14)):
    schritt("Turm: Schacht" + (" unten" if a == 2 else " oben"), "Sechs Lagen: außen 8×8 Noppen, innen hohl, Ecken im Wechsel verzahnt." + (" Zum Schluss eine Plattenlage und zwei Platten 8×8 als Boden der Servotasche." if a > 2 else " Danach 700 g Metall in den Hohlraum: Schrauben, Muttern oder Kleingeld in einem festen Beutel. Sand ist zu leicht. Das ist das Gegengewicht zum Arm. Nicht weglassen, sonst kann der Turm kippen."),
            "Tower: shaft, " + ("lower half" if a == 2 else "upper half"), "Six layers: 8×8 studs outside, hollow inside, corners interlocked alternately." + (" Finish with one plate layer and two 8×8 plates as the floor of the servo pocket." if a > 2 else " Then put 700 g of metal into the cavity: screws, nuts or coins in a sturdy bag. Sand is too light. This is the counterweight to the arm. Do not leave it out, or the tower may tip."), "Turm", **B1)
    for i in range(a, b): schacht(16 + 24 * i, i, 24)
schacht(352, 0, 8)
for y in (368, 376): setz("41539", DUNKEL, 0, y, 20)
schritt("Turm: Servotasche", "Vier Lagen um einen Hohlraum von 6×6 Noppen. In Lage 3 und 4 bleibt vorn und hinten ein Fenster, 4 Noppen breit: Dort ragen die Befestigungsohren und das Kabel des Servos hinein.", "Tower: servo pocket", "Four layers around a 6×6 stud cavity. In layers 3 and 4, leave a window 4 studs wide at the front and rear: the servo's mounting ears and cable go there.", "Turm", **B1)
for i in (0, 1): schacht(376 + 24 * i, i, 24)
for v in (-1, 1):
    setz("3008", DUNKEL, 70 * v, 448, 20, 90); setz("3009", DUNKEL, 70 * v, 472, 20, 90)
    for w in (-1, 1): setz("3005", DUNKEL, 50 * v, 448, 20 + 70 * w); setz("3004", DUNKEL, 60 * v, 472, 20 + 70 * w)
schritt("Turm: Schulterservo", "Starken 270°-Servo per Software in die Mitte stellen, runde Metallscheibe aufschrauben. Eine Lage Gewebeband auf beide Breitseiten kleben. Vier Keile bauen: Stein 2×6, auf die Noppen zwei dünne Liftarme 1×6. Servo einsetzen, Achse genau in die Mitte. Links und rechts je zwei Keile hochkant übereinander einschieben, Liftarme zum Servo. Wackelt er noch, eine zweite Lage Gewebeband.",
        "Tower: shoulder servo", "Centre the strong 270° servo in software and screw on the round metal disc. Stick one layer of cloth tape on both wide sides. Build four wedges: a 2×6 brick with two thin 1×6 liftarms on its studs. Insert the servo with the axle exactly in the middle. Push in two wedges on edge, one above the other, on the left and on the right, liftarms facing the servo. If it still wobbles, add a second layer of tape.", "Turm", az=215, el=50)
servo(YO, 1, "fest"); keile(YO, 1, "fest", GELB)
def kranz(o, gruppe_u, gruppe_o, basis_o):
    teil("18939", DUNKEL, T(0, o, 0), gruppe_u)
    for x in (-60, 60):
        for z in (-20, 20): entlang("2780", SCHWARZ, (x, o - 20, z), "x", gruppe_u)
schritt("Turm: Drehkranz", "Letzte Lage der Tasche aufsetzen, sie schließt die Fenster. Unterteil des Drehkranzes mit 60 Zähnen zwischen zwei Lochsteine 1×8 nehmen, je Seite zwei Pins. Alles auf die Tasche drücken. Die Metallscheibe liegt mittig unter der Öffnung.",
        "Tower: turntable", "Add the last layer of the pocket, it closes the windows. Hold the lower half of the 60-tooth turntable between two 1×8 Technic bricks with two pins per side. Press the unit onto the pocket. The metal disc sits centred below the opening.", "Turm", **B1)
schacht(472, 0, 24)
for x in (-70, 70): setz("3702", DUNKEL, x, YO - 10, 20, 90)
kranz(YO, "fest", None, None)

# ===================================================================== OBERARM, örtlich: z = Abstand von der Schulter
ORTO = T(XA, 0, ZA) @ Ry(NEUTRAL); M.basis = ORTO
def dreh_oben(o, balk, mitte, farbe, gruppe):
    teil("18938", DUNKEL, T(0, o, 0), gruppe)
    for x in (-70, 70): balken(balk, farbe, (x, o + 20, mitte), X, Z, gruppe)
    for x in (-60, 60):
        for z in (-20, 20): entlang("2780", SCHWARZ, (x, o + 20, z), "x", gruppe)
        for z in (120, 140): entlang("2780", SCHWARZ, (x, o + 20, z), "x", gruppe)
O = "ober"; B2 = dict(nur=["Oberarm"], az=235, el=34)
schritt("Oberarm: Unterseite", "Eine Platte 6×8 und eine Platte 8×8 hintereinander. Darauf die Innenholme: Lochstein 1×16 und Stein 1×8. Außen ab der Mitte Lochsteine 1×16.",
        "Upper arm: underside", "One 6×8 and one 8×8 plate in line. On top, the inner rails: a 1×16 Technic brick and a 1×8 brick. Outside, from the middle on, 1×16 Technic bricks.", "Oberarm", **B2)
def ro(nr, farbe, x, oben, z, dreh=0): setz(nr, farbe, x, YO + oben, z, dreh, O)
ro("3036", ORANGE, 0, 6, 160, 0); ro("41539", ORANGE, 0, 6, 300)
for x in (-50, 50): ro("3703", ORANGE, x, 30, 260, 90); ro("3008", ORANGE, x, 30, 500, 90)
for x in (-70, 70): ro("3703", ORANGE, x, 30, 420, 90)
schritt("Oberarm: Drehkranz", "Oberteil des Drehkranzes zwischen zwei Liftarme 13L pinnen. Die Liftarme auf der anderen Seite mit je zwei Pins an die Innenholme stecken.",
        "Upper arm: turntable", "Pin the upper half of the turntable between two 13L liftarms. Attach the other end of the liftarms to the inner rails with two pins each.", "Oberarm", **B2)
dreh_oben(YO, "41239", 100, ORANGE, O)
B4 = dict(nur=["Oberarm"], az=235, el=-22)
schritt("Oberarm: Ellbogentasche", "Am freien Ende den oberen Rand der zweiten Servotasche bauen: zwei Quersteine auf Holmhöhe, darunter vier Ecksteine 2×2 und zwei Seitensteine 1×6. Vorn und hinten bleibt ein Fenster für die Servo-Ohren.",
        "Upper arm: elbow pocket", "At the free end, build the upper rim of the second servo pocket: two cross bricks at rail height, below them four 2×2 corner bricks and two 1×6 side bricks. Leave a window at the front and rear for the servo ears.", "Oberarm", **B4)
def tasche(oben, h, voll):
    """Lage der hängenden Tasche: außen 8×10 Noppen, innen 6×6."""
    kurz, lang, s6, s10 = ("2456", "93888", "3009", "6111") if h == 24 else ("3795", "3034", "3666", "4477")
    for z in (400, 560): ro(lang if voll else kurz, ORANGE, 0, oben, z)
    for x in (-70, 70): ro(s6 if voll else s10, ORANGE, x, oben, 480, 90)
for z in (400, 560):
    ro("3001", ORANGE, 0, 30, z)
    for x in (-60, 60): ro("3003", ORANGE, x, 6, z)
for x in (-70, 70): ro("3009", ORANGE, x, 6, 480, 90)
schritt("Oberarm: Ellbogenservo", "Zweiten starken Servo mittig stellen, Scheibe und Gewebeband wie an der Schulter. Arm umdrehen und den Servo von unten einsetzen, lange Seite zur Schulter, Ohren in die Fenster. Dann zwei Lagen Steine und zwei Plattenlagen um ihn herum bauen. Kabel durch den Arm zur Schulter führen.",
        "Upper arm: elbow servo", "Centre the second strong servo, fit disc and cloth tape as at the shoulder. Turn the arm over and insert the servo from below, long side towards the shoulder, ears in the windows. Then build two layers of bricks and two layers of plates around it. Route the cable through the arm to the shoulder.", "Oberarm", **B4)
M.basis = ORTO @ T(0, 0, L1); servo(YE, -1, O); M.basis = ORTO
tasche(-18, 24, False); tasche(-42, 24, True); tasche(-66, 8, False); tasche(-74, 8, True)
schritt("Oberarm: Keile und Boden", "Vier Keile wie an der Schulter bauen und von unten neben den Servo schieben. Zwei versetzte Plattenlagen verschließen die Tasche.", "Upper arm: wedges and floor", "Build four wedges as at the shoulder and push them in beside the servo from below. Two staggered layers of plates close the pocket.", "Oberarm", **B4)
M.basis = ORTO @ T(0, 0, L1); keile(YE, -1, O, GELB); M.basis = ORTO
ro("41539", ORANGE, 0, -82, 460); ro("3034", ORANGE, 0, -82, 560); ro("3034", ORANGE, 0, -90, 400); ro("41539", ORANGE, 0, -90, 500)
schritt("Oberarm: Zwischenlage", "Lochplatte 2×8 genau über die Mitte des Drehkranzes legen. Durch das Loch links und rechts der Mitte wird später der Servo verschraubt. Rest mit Platten schließen, die Tasche bleibt offen.",
        "Upper arm: middle layer", "Lay a 2×8 plate with holes exactly over the centre of the turntable. The holes left and right of the centre will take the servo screws. Fill the rest with plates and leave the pocket open.", "Oberarm", **B2)
ro("3034", ORANGE, 0, 38, -40); ro("3738", DUNKEL, 0, 38, 0); ro("92438", ORANGE, 0, 38, 180, 90); ro("3034", ORANGE, 0, 38, 360); [ro("3034", ORANGE, 0, 38, z) for z in (400, 560)]; [ro("3795", ORANGE, x, 38, 480, 90) for x in (-60, 60)]
schritt("Oberarm auf den Turm schrauben", "Oberteil des Drehkranzes auf das Unterteil rasten. Zwei Schrauben M3×35 von oben durch die Lochplatte in die Metallscheibe drehen. Sie sitzen links und rechts der Mitte, Abstand 16 mm. Bei Servo-Mittelstellung zeigt der Arm schräg zum Trichter, 45° zum Band. Das Bild zeigt ihn parallel zum Band.",
        "Screw the upper arm to the tower", "Snap the upper half of the turntable onto the lower half. Drive two M3×35 screws from above through the plate with holes into the metal disc. They sit left and right of the centre, 16 mm apart. With the servo centred, the arm points diagonally at the hopper, 45° to the belt. The picture shows it parallel to the belt.", "Oberarm", nur=["Turm", "Oberarm"], az=235, el=40)
def schrauben(o, gruppe):
    for x in (-20, 20): teil("m3x35", METALL, T(x, o - 32, 0), gruppe)
schrauben(YO, O)
schritt("Oberarm: obere Holme", "Lochsteine 1×16 und Steine 1×8 als obere Holme, dazu drei Quersteine. Am Ellbogen das Unterteil des zweiten Drehkranzes mit vier Pins einsetzen.",
        "Upper arm: upper rails", "1×16 Technic bricks and 1×8 bricks as upper rails, plus three cross bricks. At the elbow, fit the lower half of the second turntable with four pins.", "Oberarm", **B2)
for x in (-70, 70): ro("3008", ORANGE, x, 62, 20, 90); ro("3703", ORANGE, x, 62, 260, 90); ro("3702", ORANGE, x, 62, 500, 90)
for z in (-50, 170, 350): ro("3009", ORANGE, 0, 62, z)
M.basis = ORTO @ T(0, 0, L1); teil("18939", DUNKEL, T(0, YE, 0), O)
for x in (-60, 60):
    for z in (-20, 20): entlang("2780", SCHWARZ, (x, YE - 20, z), "x", O)
M.basis = ORTO
schritt("Oberarm: Deckel", "Platten 8×16, 4×8 und 2×8 schließen den Kasten. Erst jetzt ist der Arm steif.", "Upper arm: cover", "8×16, 4×8 and 2×8 plates close the box. Only now is the arm stiff.", "Oberarm", **B2)
ro("92438", ORANGE, 0, 70, 100, 90); ro("3035", ORANGE, 0, 70, 300); ro("3034", ORANGE, 0, 70, 360)

# ===================================================================== UNTERARM, örtlich: z = Abstand vom Ellbogen
ORTU = ORTO @ T(0, 0, L1); M.basis = ORTU; U = "unter"; B3 = dict(nur=["Unterarm"], az=235, el=34)
def ru(nr, farbe, x, oben, z, dreh=0, y=None): setz(nr, farbe, x, YE + oben, z, dreh, U)
schritt("Unterarm: Holme", "Innenholme aus Lochsteinen 1×16, außen versetzt noch zwei. Darunter eine Platte 8×8. Oberteil des Drehkranzes mit zwei Liftarmen 9L anpinnen.",
        "Forearm: rails", "Inner rails of 1×16 Technic bricks, with two more offset outside. An 8×8 plate goes underneath. Pin on the upper half of the turntable with two 9L liftarms.", "Unterarm", **B3)
for x in (-50, 50): ru("3703", AZUR, x, 30, 260, 90)
for x in (-70, 70): ru("3703", AZUR, x, 30, 340, 90)
ru("41539", AZUR, 0, 6, 320); dreh_oben(YE, "40490", 60, AZUR, U)
schritt("Unterarm: Werkzeugkopf unten", "Am freien Ende den Führungsschacht für den Greifer beginnen. Innen bleibt ein Spalt von 4×1 Noppen. In ihm gleitet später die senkrechte Säule.",
        "Forearm: tool head, lower part", "At the free end, start the guide shaft for the gripper. Leave a slot of 4×1 studs inside. The vertical column will slide in it.", "Unterarm", nur=["Unterarm"], az=300, el=40)
def kopf(oben, i):
    """Eine Steinlage des Führungsschachts."""
    ru("3009", AZUR, 0, oben, 470)
    for x in (-50, 50): ru("3005", AZUR, x, oben, 490)
    ru("3003", AZUR, -40, oben, 520)
    if i == 0: ru("3004", AZUR, -70, oben, 520, 90); ru("3702", AZUR, 0, oben, 550)
    else:
        ru("3622", AZUR, 70, oben, 470, 90)
        if i == 2: ru("3010", AZUR, -70, oben, 480, 90); ru("3005", AZUR, -70, oben, 530); ru("3008", AZUR, 0, oben, 550)
        else: ru("3009", AZUR, -70, oben, 500, 90); ru("3894" if i == 3 else "3009", AZUR, 0, oben, 550)
def kopfplatte(oben, servo):
    ru("3034", AZUR, 0, oben, 460)
    for x in (-60, 60): ru("3023", AZUR, x, oben, 490)
    ru("3021", AZUR, -50, oben, 520, 0); ru("3460", AZUR, 0, oben, 550)
    if servo: ru("3021", AZUR, 50, oben, 520)
kopf(30, 0); kopfplatte(6, False)
schritt("Unterarm: Deckplatten", "Lochplatte 2×8 mittig über den Drehkranz, der Rest mit Platten. Zwei Platten 2×8 längs verriegeln den Anfang. Die Löcher neben der Mitte und der Spalt am Kopf bleiben frei.", "Forearm: top plates", "2×8 plate with holes centred over the turntable; plates cover the rest. Two lengthwise 2×8 plates lock the start. Keep the holes beside the centre and the slot in the head open.", "Unterarm", **B3)
ru("3460", AZUR, 0, 38, -30); ru("3738", DUNKEL, 0, 38, 0); ru("92438", AZUR, 0, 38, 180, 90); ru("3035", AZUR, 0, 38, 380); ru("3034", AZUR, 0, 38, 440); ru("3460", AZUR, 0, 38, 470)
for x in (-60, 60): ru("3023", AZUR, x, 38, 490)
ru("3021", AZUR, -50, 38, 520); ru("3460", AZUR, 0, 38, 550)
for x in (-60, 60): ru("3034", AZUR, x, 46, 40, 90)
schritt("Unterarm: Hubservo", "Grauen Servo in Mittelstellung mit einem Pin von vorn an die untere Lochreihe stecken, Achse zur Mitte. Zahnrad mit 16 Zähnen auf die Achse.",
        "Forearm: lift servo", "Pin the grey servo, centred, to the lower row of holes from the front, axle towards the middle. Put a 16-tooth gear on the axle.", "Unterarm", nur=["Unterarm"], az=300, el=30)
teil("geekservo", HELL, achsen(Y, -X, (40, YE + 40, 520)), U)
entlang("2780", SCHWARZ, (40, YE + 20, 540), "z", U); rad("94925", HELL, (0, YE + 40, 520), "x", "ritzel", 11.25)
schritt("Unterarm: Werkzeugkopf oben", "Drei weitere Lagen um den Spalt. In der obersten Lage sitzt vorn ein Lochstein 1×6: zweiter Pin für den Servo. Oben mit Platten schließen.",
        "Forearm: tool head, upper part", "Three more layers around the slot. The top one has a 1×6 Technic brick at the front for the second servo pin. Close the top with plates.", "Unterarm", nur=["Unterarm"], az=300, el=34)
for i in (1, 2, 3): kopf(38 + 24 * i, i)
entlang("2780", SCHWARZ, (40, YE + 100, 540), "z", U); kopfplatte(118, True)
for x in (-60, 60): ru("3795", AZUR, x, 126, 500, 90)
schritt("Unterarm aufsetzen", "Drehkranz am Ellbogen einrasten und wie an der Schulter mit zwei Schrauben M3×35 an der Metallscheibe befestigen. Bei Servo-Mittelstellung zeigt der Unterarm im rechten Winkel nach rechts, vom Turm aus gesehen. Das Bild zeigt den Arm gestreckt.",
        "Mount the forearm", "Snap the elbow turntable together and fix it to the metal disc with two M3×35 screws, as at the shoulder. With the servo centred, the forearm points to the right at a right angle, seen from the tower. The picture shows the arm stretched out.", "Unterarm", nur=["Turm", "Oberarm", "Unterarm"], az=235, el=36)
schrauben(YE, U)

# ===================================================================== GREIFER, örtlich: x=0, z=0 = Greiferachse
ORTG = ORTU @ T(0, 0, L2); M.basis = ORTG; H, G = "hub", "hand"; B4 = dict(nur=["Greifer"], az=300, el=20)
schritt("Greifer: Säule", "Zwei Liftarme 15L, dazwischen die Zahnstange 13L mit den Zähnen nach vorn. Zwei Achsen 3L und vier halbe Buchsen halten sie zusammen. Die Säule muss ohne Druck durch den Spalt am Unterarm gleiten.",
        "Gripper: column", "Two 15L liftarms with the 13L rack between them, teeth facing forward. Two 3L axles and four half bushes hold it together. The column must slide freely through the slot in the forearm.", "Greifer", **B4)
for x in (-30, 30): balken("32278", SCHWARZ, (x, YH + 160, 0), X, Y, H)
teil("64781", HELL, achsen(Y, -Z, (0, YH + 180, 0)), H)
for y in (80, 280):
    entlang("4519", HELL, (0, YH + y, 0), "x", H)
    for x in (-15, 15): rad("32123a", DUNKEL, (x, YH + y, 0), "x", H)
schritt("Greifer: Drehservo", "Zwei Liftarme 5L mit je zwei Pins an die Ohren des zweiten grauen Servos stecken. Außen zwei Winkel 3×5: Sie verbinden die Säule mit dem Servo. Achse nach unten.",
        "Gripper: wrist servo", "Pin two 5L liftarms to the ears of the second grey servo, two pins each. Two 3×5 L-shapes outside connect the column to the servo. Axle down.", "Greifer", **B4)
teil("geekservo", HELL, achsen(Z, -Y, (0, YH, 0)), H)
for s in (-1, 1):
    balken("32316", SCHWARZ, (30 * s, YH, 20), X, Z, H)
    for z in (-20, 60): entlang("2780", SCHWARZ, (20 * s, YH, z), "x", H)
    # 32526 örtlich: Ecke bei z=80, langer Schenkel z=80..0, kurzer x=0..40
    m = np.eye(4); m[:3, 0] = Y; m[:3, 2] = Z; m[:3, 1] = np.cross(m[:3, 2], m[:3, 0]); m[:3, 3] = 50 * s, YH, 80; teil("32526", DUNKEL, m, H)
    for y, z in ((0, 0), (0, 40), (20, 0), (40, 0)): entlang("2780", SCHWARZ, (40 * s, YH + y, z), "x", H)
Y0 = YH - YPIV
schritt("Greifer: Kopf", "Platte 4×8, darunter zwei Lochsteine 1×8 mit je einer Platte 1×8 dazwischen. Oben mittig der Rundstein mit Kreuzloch. Die Lochplatten 2×8 und 2×6 hängen über zwei Platten 1×8 am Kopf und tragen den Greifservo.",
        "Gripper: head", "4×8 plate with two 1×8 Technic bricks below, each with a 1×8 plate in between. The round brick with axle hole sits on top in the centre. The 2×8 and 2×6 plates with holes hang from the head on two 1×8 plates and carry the grip servo.", "Greifer", allein=True, az=325, el=24)
def rh(nr, farbe, x, oben, z, dreh=0): setz(nr, farbe, x, Y0 + oben, z, dreh, G)
rh("3035", DUNKEL, 0, 26, 0); rh("3941", DUNKEL, 0, 50, 0)
for z in (-30, 30): rh("3460", DUNKEL, 0, 18, z); rh("3702", DUNKEL, 0, 10, z)
rh("3738", DUNKEL, 0, 26, 100); rh("32001", DUNKEL, 0, 34, 100)
for x in (-70, 70): rh("3460", DUNKEL, x, 34, 40, 90)
schritt("Greifer: Schwingen und Backen", "Vier Achsen durch die Lochsteine schieben, dazwischen je zwei dünne Liftarme 5L mit Kreuzlöchern. Auf die beiden inneren Achsen je ein Zahnrad mit 16 Zähnen: Sie greifen ineinander und bewegen beide Backen gleich weit. Unten je ein Winkel 3×5 als Backe auf zwei Achsen 2L.",
        "Gripper: links and jaws", "Slide four axles through the Technic bricks, each with two thin 5L liftarms with axle holes. Put a 16-tooth gear on each of the two inner axles: they mesh and move both jaws by the same amount. At the bottom, one 3×5 L-shape per side forms the jaw, on two 2L axles.", "Greifer", allein=True, az=325, el=14)
for s, n in ((1, "r"), (-1, "l")):
    for k, x in ((1, 20), (2, 60)):
        g = n + str(k)
        entlang("3706" if (s, k) == (1, 1) else "3705", SCHWARZ, (s * x, Y0, 15 if (s, k) == (1, 1) else 0), "z", g)
        for z in (-15, 15): balken("11478", HELL, (s * x, Y0 - 40, z), Z, Y, g)
        entlang("32062", SCHWARZ, (s * x, Y0 - LG, 0), "z", "b" + n)
    rad("94925", HELL, (20 * s, Y0, 0), "z", n + "1", 11.25 * (s > 0))
    # Backe: Ecke am inneren unteren Gelenk, langer Schenkel nach unten, kurzer nach außen
    m = np.eye(4); m[:3, 0] = s * X; m[:3, 2] = -Y; m[:3, 1] = np.cross(m[:3, 2], m[:3, 0]); m[:3, 3] = 20 * s, Y0 - LG - 80, 0
    teil("32526", ORANGE, m, "b" + n)
schritt("Greifer: Gummilippen", "Auf die Innenseite jeder Backe einen Streifen Silikon oder Gummi kleben: 16 × 17 mm, 2 mm dick. Er steht unten 1 mm über. Mit dieser weichen Kante greift der Greifer auch flache Fliesen, runde 1×1-Steine und Achsen.",
        "Gripper: rubber lips", "Glue a strip of silicone or rubber to the inside of each jaw: 16 × 17 mm, 2 mm thick. It projects 1 mm at the bottom. This soft edge lets the gripper pick up flat tiles, round 1×1 bricks and axles.", "Greifer", nur=["Greifer"], az=325, el=10)
for s, n in ((1, "r"), (-1, "l")): teil("lippe", SCHWARZ, T(20 * s - (15 if s > 0 else -10), Y0 - LG, 0), "b" + n)
schritt("Greifer: Greifservo", "Dritten grauen Servo mit zwei Pins von unten an die Lochplatten hängen. 8 Zähne am Servo, 24 Zähne auf der langen Achse: dreifache Greifkraft. In Servo-Mittelstellung stehen die Schwingen halb offen.",
        "Gripper: grip servo", "Hang the third grey servo from the plates with holes with two pins. 8 teeth on the servo, 24 on the long axle: triple grip force. With the servo centred the links are half open.", "Greifer", nur=["Greifer"], az=20, el=16)
teil("geekservo", HELL, achsen(X, -Z, (-20, Y0 - 2, 100)), G)
for x in (-40, 40): entlang("2780", SCHWARZ, (x, Y0 + 18, 100), "y", G)
rad("3647", HELL, (-20, Y0 - 2, 60), "z", "z8"); rad("3648b", DUNKEL, (20, Y0, 60), "z", "r1", 7.5)
schritt("Greifer einsetzen", "Hubservo in Mittelstellung lassen. Säule von unten durch den Spalt schieben, bis die Zahnstange greift: In der Mitte des Hubs schweben die geschlossenen Backen rund 8 mm über dem Band. Greiferkopf auf die Achse des Drehservos stecken und mit etwas Klebeband sichern.",
        "Fit the gripper", "Leave the lift servo centred. Push the column up through the slot until the rack engages: at mid-stroke the closed jaws hover about 8 mm above the belt. Push the gripper head onto the wrist servo axle and secure it with a little tape.", "Greifer", nur=["Oberarm", "Unterarm", "Greifer", "Turm"], az=235, el=24, neu=["Greifer"])
aufsetz = len(schritte) - 1
M.basis = np.eye(4)

# ===================================================================== KAMERAMAST
B5 = dict(nur=["Kamera"], az=60, el=20)
def mast(y, i):
    if i % 2:
        for x in (-20, 20): setz("3001", HELL, XA + x, y + 24, 460, 90)
    else:
        for z in (440, 480): setz("3001", HELL, XA, y + 24, z)
schritt("Mast: unterer Teil", "Säule 4×4 Noppen neben dem Sortierband. Zwei Plattenpaare 2×10, eines aus dem Rahmen und eines auf dem Bandrand, gehen durch die Säule hindurch und halten sie.", "Mast: lower part", "4×4 stud column next to the sorting belt. Two pairs of 2×10 plates, one from the frame and one on the belt edge, run through the column and hold it.", "Kamera", nur=["Kamera", "Rahmen"], az=40, el=24)
setz("3031", HELL, XA, 8, 460)
for i in range(6): mast(8 + 24 * i, i)
for i in range(3): mast(160 + 24 * i, i)
for x in (540, 580): setz("3832", DUNKEL, x, 240, 400, 90)
for i in range(1, 9): mast(240 + 24 * (i - 1), i)
schritt("Mast: oberer Teil", "Weitere 21 Lagen im gleichen Wechsel.", "Mast: upper part", "Another 21 layers in the same alternating pattern.", "Kamera", **B5)
for i in range(9, 30): mast(240 + 24 * (i - 1), i)
schritt("Mast: Ausleger", "Unten eine Platte 4×8, zwei Platten 2×3 und zwei Platten 2×16, darauf zwei Reihen Steine, oben Platten 4×4, 2×16, 2×3 und 2×4. Fugen versetzen. Der Ausleger reicht bis über die Bandmitte.", "Mast: boom", "One 4×8, two 2×3 and two 2×16 plates at the bottom, two rows of bricks on top, then 4×4, 2×16, 2×3 and 2×4 plates. Offset the joints. The boom reaches the middle of the belt.", "Kamera", **B5)
YM = 936
for x in (-20, 20): setz("4282", HELL, XA + x, YM + 8, 340, 90); setz("3021", HELL, XA + x, YM + 8, 150, 90); setz("3021", HELL, XA + x, YM + 40, 390, 90); setz("4282", HELL, XA + x, YM + 40, 200, 90)
setz("3035", HELL, XA, YM + 8, 40, 90); setz("3031", HELL, XA, YM + 40, 0); [setz("3020", HELL, XA + x, YM + 40, 460, 90) for x in (-20, 20)]
for x in (-30, 30): setz("2465", HELL, XA + x, YM + 32, 120, 90); setz("3008", HELL, XA + x, YM + 32, 360, 90); setz("3622", HELL, XA + x, YM + 32, 470, 90)
schritt("Kamera und Licht", "Raspberry-Pi-Kamera 3 mit doppelseitigem Klebeband unter das Ende des Auslegers kleben, Objektiv genau senkrecht nach unten, lange Bildseite quer zum Band. Dahinter eine weiße LED-Leiste. Gleichmäßiges Licht ist wichtiger als helles.",
        "Camera and light", "Tape the Raspberry Pi Camera 3 under the end of the boom, lens pointing exactly down, long image side across the belt. Fit a white LED bar behind it. Even light matters more than bright light.", "Kamera", nur=["Kamera"], az=60, el=-16)
teil("kamera", GRUEN, T(*KAMERA)); teil("led", WEISS, T(XA, YM, 150))

# ===================================================================== AUFBAU
schritt("Elektronik", "Raspberry Pi, ESP32, Netzteil und Schalterbox hinter dem Bandende mit doppelseitigem Klebeband auf den Tisch kleben. Nach Schaltplan verkabeln.", "Electronics", "Fix the Raspberry Pi, ESP32, power supply and switch box to the table with double-sided tape beyond the end of the belt. Wire everything according to the diagram.", "Aufbau", az=60, el=36)
for nr, f, x, z, d in (("raspi", GRUEN, 900, -430, 0), ("esp32", SCHWARZ, 900, -550, 90), ("netzteil", SCHWARZ, 940, -740, 90), ("schalter", DUNKEL, 1080, -430, 90)): teil(nr, f, T(x, 2, z) @ Ry(d))
schritt("Schachteln aufstellen", "Sechs offene Schachteln, etwa 180 × 100 mm und 75 mm hoch, im Bogen um den Turm. Eine siebte, 25 cm breit, quer hinter das Bandende. Ihr Rand liegt 5 mm unter dem Band, so fällt alles hinein, was der Arm nicht greifen kann. Diese Teile wieder in den Trichter geben.",
        "Place the bins", "Arrange six open boxes, about 180 × 100 mm and 75 mm high, in an arc around the tower. A seventh, 25 cm wide, goes across the end of the belt. Its rim sits 5 mm below the belt, so everything the arm cannot grip drops in. Put those parts back into the hopper.", "Aufbau", az=60, el=46)
for w in KISTEN: teil("kiste", KARTON, T(XA, 0, ZA) @ Ry(w) @ T(0, 0, R_KISTE))
teil("kiste7", DUNKEL, T(1096, 0, 0))

LOSE = ["3001", "3003", "3004", "3005", "3010", "3008", "3020", "3023", "3024", "3795", "3027", "3034", "3032", "3062b", "6141", "3069b", "3070b", "2431", "87079", "3068b", "32523", "3705", "3941", "3040b", "3022", "3710", "3002", "3031", "3666", "30145", "block"]   # Beispielteile im Film
_wo = lambda nr, gruppe="fest", x=None: next(dict(schritt=t["schritt"], teil=i, ort=[round(float(v), 1) for v in t["m"][:3, 3]]) for i, t in enumerate(teile) if t["nr"] == nr and t["gruppe"] == gruppe and (x is None or t["m"][0, 3] == x))
# Einbauorte der Elektronik, gleiche Reihenfolge wie video/src/einbau.json
EINBAU = [_wo(*q) for q in (("raspi",), ("esp32",), ("kamera",), ("led",), ("ds3225",), ("ds3225", "ober"), ("geekservo", "unter"), ("geekservo", "hub"), ("geekservo", "hand"), ("geekservo", "fest", 20), ("geekservo", "fest", 900), ("netzteil",), ("schalter",))]
MASSE = dict(anlage=dict(einbau=EINBAU, sperren=SPERREN, klappen=KLAPPEN, xa=XA, za=ZA, yo=YO, ye=YE, l1=L1, l2=L2, yh=YH, lg=LG, y0=Y0, r_kiste=R_KISTE, kisten=KISTEN, neutral=NEUTRAL, knick=KNICK, kamera=KAMERA, band=BANDHOEHE, zuf=ZUF, sor=SOR, yr1=YR1, yr2=YR2, aufsetz=aufsetz,
    drehpunkte={**{f"w{i + 1}": (x, y, 0) for i, (x, y) in enumerate(((ZUF[0], YR1), (ZUF[1], YR1), (SOR[0], YR2), (SOR[1], YR2)))}, "z2": (20, 296, 0), "z4": (900, 176, 0)}))

# ===================================================================== KINEMATIK (gleiche Formeln in video/src/anlage-szene.js und pi/arm.py)
def kette(p1=NEUTRAL, p2=0., hub=0., w=0., a=0.):
    """Weltmatrizen der Gruppen relativ zur Bauhaltung. p1 = Richtung Oberarm ab +z nach +x, p2 = Knick, w = Handgelenk, a = Schwingenwinkel (0 = senkrecht), alles in Grad."""
    o = T(XA, 0, ZA) @ Ry(p1); u = o @ T(0, 0, L1) @ Ry(p2); h = u @ T(0, hub, L2); g = h @ Ry(w)
    z = {"ober": o @ np.linalg.inv(ORTO), "unter": u @ np.linalg.inv(ORTU), "hub": h @ np.linalg.inv(ORTG), "hand": g @ np.linalg.inv(ORTG)}
    z["ritzel"] = u @ T(0, YE + 40, 520) @ Rx(-math.degrees(hub / 20)) @ np.linalg.inv(ORTU @ T(0, YE + 40, 520))
    z["z8"] = g @ T(-20, Y0 - 2, 60) @ Rz(-3 * a) @ np.linalg.inv(ORTG @ T(-20, Y0 - 2, 60))
    for s, n in ((1, "r"), (-1, "l")):
        for k, x in ((1, 20), (2, 60)): z[n + str(k)] = g @ T(s * x, Y0, 0) @ Rz(s * a) @ np.linalg.inv(ORTG @ T(s * x, Y0, 0))
        b = math.radians(a); z["b" + n] = g @ T(s * LG * math.sin(b), LG * (1 - math.cos(b)), 0) @ np.linalg.inv(ORTG)
    return z

if __name__ == "__main__":
    M.export("lego-sortieranlage", "LEGO-Sortieranlage", "-anlage", MASSE, LOSE)
    alle = np.concatenate([(M.netz(t["nr"]).reshape(-1, 3) @ t["m"][:3, :3].T + t["m"][:3, 3]) for t in teile])
    eigen = [t for t in teile if t["nr"] in M.eigen]
    print(len(teile) - len(eigen), "LEGO-Teile,", len(eigen), "Kaufteile,", len(schritte), "Schritte, Größe mm (x,y,z):", ((alle.max(0) - alle.min(0)) * .4).round())
