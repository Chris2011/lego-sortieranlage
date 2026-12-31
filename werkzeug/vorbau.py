"""Gemeinsamer Vorbau beider Anlagen: Trichter, Schlitztreppe, Zuführband und zweites Band. Benutzt von anlage.py (Arm) und turm.py (Sortierturm).
Koordinaten: x = Laufrichtung der Bänder, y nach oben, z quer. Einheit LDU (20 = 1 Noppe, 8 = 1 Platte, 1 LDU = 0,4 mm).
M.VARIANTE = "arm" oder "turm" vor dem Import setzen. Beim Turm steht der Vorbau erhöht (M.basis) und Band 2 ist halb so lang.
"""
import collections, math
import numpy as np
import modell as M
from modell import T, Ry, Rx, Rz, setz, teil, reihe, STEIN, PLATTE, LOCH, WEISS, SCHWARZ, ROT, BLAU, GELB, GRUEN, HELL, DUNKEL, ORANGE, AZUR
teile, schritte = M.teile, M.schritte
TURM = M.VARIANTE == "turm"
je = lambda arm, turm: turm if TURM else arm           # was sich zwischen beiden Anlagen unterscheidet
MAGENTA, KARTON, METALL = 26, 19, 80
X, Y, Z = np.eye(3)

BAU = {"Rahmen": "Frame", "Band": "Belt", "Turm": "Tower", "Oberarm": "Upper arm", "Unterarm": "Forearm", "Greifer": "Gripper", "Kamera": "Camera", "Aufbau": "Set-up", "Gestell": "Frame legs", "Rutsche": "Chute", "Sammeltrichter": "Funnel"}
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
ZUF, SOR = (-840, 60), (20, je(940, 460))                      # x der Walzen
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
E2 = SOR[1]                                           # Ende von Band 2; beim Turm laufen die Wände bis hinter den Sammeltrichter weiter
A0, A1 = -880, je(960, 720)
N2 = je(7, 3)
T2 = [80] + [60 + 120 * i for i in range(1, N2)] + [E2 - 60]; T1 = [-780] + [-800 + 120 * i for i in range(1, 7)] + [20]
def anker(y, xs):
    for x in xs:
        for z in (-160, 160): setz("4282", HELL, x, y + 8, z, 90)
def bett(y, x0, n):
    for i in range(n):                                # die mittlere Platte überbrückt den Stoß der Queranker
        for z in (-200, 0, 200): setz("3033", DUNKEL, x0 + 60 + 120 * i, y + 8, z, 90)
VS, VZ = je(880, 380), 0                                       # Mitte der Servokonsolen Sortier- / Zuführband
U0 = je(0, 4)                                         # erste Steinlage; der Turm lässt die unteren vier weg
def wandschritt(n, text="Fugen versetzt zur Lage darunter setzen.", en="Offset the joints from the layer below."):
    schritt(f"Rahmen: Wände, Lage {n}", text, f"Frame: walls, layer {n}", en, "Rahmen")
if TURM:
    LEISTEN, KRAGEN = [-580, -540, 180, 220], [VZ - 60, VZ + 60, VS - 60, VS + 60]
    schritt("Aufsatz: Querleisten", "Ab hier entsteht oben auf den Beinen der Aufsatz mit Trichter und Bändern. Vier Querleisten, je zwei Platten 2×16 und in der Mitte eine Platte 2×12, auf die Beine drücken. Über jeden Stoß eine Platte 4×8. Dann zwei gleiche Seitenwände, 80 Noppen lang, innen 30 Noppen Abstand: eine Lage Platten 1 breit, darauf zwei Lagen Steine, Fugen immer versetzt. Am leichtesten geht es, wenn die Wände auf dem Tisch entstehen und als Ganzes auf Leisten und Trichter gedrückt werden. Vier Platten 2×6 ragen nach außen: Sie tragen später die beiden Servokonsolen.",
            "Upper part: cross bars", "From here on, the upper part with hopper and belts is built on top of the legs. Press four cross bars onto the legs, each two 2×16 plates with a 2×12 plate in the middle. Cover each joint with a 4×8 plate. Then two identical side walls, 80 studs long, 30 studs apart on the inside: one layer of 1-wide plates, then two layers of bricks, joints always offset. It is easiest to build the walls on the table and press them onto the bars and the funnel in one piece. Four 2×6 plates stick out: they will carry the two servo brackets.", "Rahmen", el=50)
    for x in LEISTEN:
        for z in (-280, 280): setz("4282", HELL, x, 104, z, 90)
        setz("2445", HELL, x, 104, 0, 90)
    for x in (-560, 200):
        for z in (-120, 120): setz("3035", HELL, x, 112, z, 90)
    for x in KRAGEN: setz("3795", DUNKEL, x, 104, 360, 90)
    for s in (-1, 1): wand(s, 96, 8, ohne(A0, A1, [(x - 20, x + 20) for x in LEISTEN + KRAGEN * (s > 0)]))
else:
    fuss = [-840, -560, -280, 40, 360, 680, 940]
    schritt("Rahmen: Füße", "Sieben Querriegel legen: je zwei Platten 2×16 hintereinander. Dazwischen die Wandstreifen aus Platten 1 breit. Auf einem ebenen Tisch bauen, 90 × 90 cm frei. Auf der Armseite vier weitere Platten 2×16 unter der Wand durchstecken, 7 Noppen ragen nach außen: Dort wird der Turmfuß eingehängt.",
            "Frame: feet", "Lay seven cross bars, each two 2×16 plates end to end. Fill the wall strips between them with 1-wide plates. Build on a level table with 90 × 90 cm of free space. On the arm side, run four more 2×16 plates under the wall, with 7 studs sticking out: the tower foot hooks in there.", "Rahmen", el=50)
    anker(0, fuss)
    for s in (-1, 1): wand(s, 0, 8, ohne(A0, A1, [(x - 20, x + 20) for x in fuss] + [(XA - 80, XA + 80)] * (s < 0)))
    for x in (-60, -20, 20, 60): setz("4282", DUNKEL, XA + x, 8, -300, 90)      # Laschen unter der Wand für den Turmfuß
for i in range(U0, 6, 2):
    if not TURM:
        wandschritt(f"{i + 1} und {i + 2}", *(("Zwei gleiche Seitenwände, 92 Noppen lang, innen 30 Noppen Abstand. Zwei Lagen Steine. Fugen immer versetzen.", "Two identical side walls, 92 studs long, 30 studs apart on the inside. Two layers of bricks. Always offset the joints.") if i == 0 else ()))
        schritte[-1]["en"]["titel"] = f"Frame: walls, layers {i + 1} and {i + 2}"
    for j in (i, i + 1):
        for s in (-1, 1): wand(s, 8 + 24 * j, 24, [(A0, A1)])

def konsole(xp, steine):
    for x in (-60, 60):
        for i in range(U0, steine): setz("3003", DUNKEL, xp + x, 24 * i + je(24, 32), 380)
        for i in je((1, 2), (2,)): setz("3022", DUNKEL, xp + x, 24 * steine + 8 * i, 380)
    for i in (3, 4): setz("3738", DUNKEL, xp, 24 * steine + 8 * i, 380)
def verbinder(xp, y): setz("3795", DUNKEL, xp - 60, y + 8, 360, 90)      # nur auf der Seite ohne Walze, sonst streift das Zahnrad der Walze daran
VL = lambda xp: [(xp - 80, xp - 40)]
def gemischt(s, *zonen):
    """Mehrere Reihenarten auf gleicher Höhe: alle gegen die Lage darunter versetzen."""
    alt, neu = fug[s], set()
    for y, h, b, l in zonen: fug[s] = alt; wand(s, y, h, b, l); neu |= fug[s]
    fug[s] = neu
SW = "Rahmen"
schritt("Konsole für den Sortierband-Servo", je("Außen an der Wand gegenüber vom Arm zwei Säulen aus je fünf Steinen 2×2", "Auf zwei der vorstehenden Platten, am Ende von Band 2, zwei Säulen aus je einem Stein 2×2") + je(" und zwei Platten 2×2.", " und einer Platte 2×2.") + " Darauf zwei Lochplatten 2×8.",
        "Bracket for the sorting belt servo", je("Outside the wall opposite the arm, two columns, each five 2×2 bricks", "On two of the protruding plates, at the end of belt 2, two columns, each one 2×2 brick") + je(" and two 2×2 plates.", " and one 2×2 plate.") + " Put two 2×8 plates with holes on top.", SW, az=28, el=26)
konsole(VS, 5)
schritt("Rahmen: Plattenlage", "Eine Plattenlage auf beide Wände. Eine Platte 2×6 verbindet die Servokonsole mit der Wand, auf der Seite zum Trichter hin." + je(" Zwei Platten 2×10 ragen nach außen: Dort steht später der Kameramast.", ""),
        "Frame: plate layer", "One layer of plates on both walls. One 2×6 plate ties the servo bracket to the wall, on the side facing the hopper." + je(" Two 2×10 plates stick out: the camera mast will stand there.", ""), SW, az=28, el=34)
wand(-1, 152, 8, [(A0, A1)]); wand(1, 152, 8, ohne(A0, A1, VL(VS) + je([(520, 600)], []))); verbinder(VS, 152)
for x in je((540, 580), ()): setz("3832", DUNKEL, x, 160, 400, 90)
schritt("Lager des Sortierbands", "Lochsteine für die beiden Walzen: Die Löcher liegen 1 Noppe vom Bandanfang und vom Bandende. Dazwischen drei Plattenlagen. In die oberste kommen " + je("acht", "vier") + " Queranker." + je("", " Dahinter laufen die Wände mit normalen Steinen weiter."),
        "Sorting belt bearings", "Technic bricks for the two rollers: the holes sit 1 stud from the start and the end of the belt. Between them, three layers of plates. The top one holds " + je("eight", "four") + " cross ties." + je("", " Beyond the belt, the walls continue with normal bricks."), SW, el=40)
for s in (-1, 1): gemischt(s, (160, 24, [(-880, 40)], [20]), (160, 24, [(E2 - 20, E2 + 20)], [E2]), (160, 24, [(E2 + 20, A1)], ()), (160, 8, [(40, E2 - 20)], ()))
for s in (-1, 1): wand(s, 168, 8, [(40, E2 - 20)])
for s in (-1, 1): wand(s, 176, 8, ohne(40, E2 - 20, [(x - 20, x + 20) for x in T2])); fug[s] |= {-32, 2, E2 // 20 - 1, E2 // 20 + 1}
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
bett(184, 60, N2)
schritt("Gurt des Sortierbands", "Stoffgurt 236 mm breit, rund " + je("79", "41") + " cm lang. Offen um beide Walzen und unter dem Bett durchziehen, dann stumpf verkleben. Er soll straff sein, die Walzen müssen sich noch leicht drehen. Kräftiges Magenta wählen: Diese Farbe gibt es bei LEGO selten, so erkennt die Kamera jedes Teil.",
        "Sorting belt fabric", "Fabric belt, 236 mm wide and about " + je("79", "41") + " cm long. Thread it open around both rollers and under the bed, then butt-join it with tape. It should be taut while the rollers still turn easily. Choose strong magenta: LEGO rarely uses it, so the camera can spot every part.", "Band", nur=["Rahmen", "Band"], el=40)
teil("gurt2", MAGENTA, np.eye(4))
schritt("Servo für das Sortierband", "Orangen Dauerlauf-Servo von oben auf die Konsole setzen, Achse zur Wand. Zwei Pins senkrecht durch Servo-Ohren und Lochplatten. " + je("Zahnräder mit 16 Zähnen auf Servo und Walze.", "40 Zähne am Servo, 8 Zähne an der Walze: So läuft dieses Band schnell."),
        "Sorting belt servo", "Set the orange continuous servo on the bracket, axle towards the wall. Push two pins vertically through the servo ears and the plates with holes. " + je("16-tooth gears go on the servo and the roller.", "40 teeth on the servo, 8 teeth on the roller: this makes the belt fast."), "Band", nur=["Rahmen", "Band"], az=28, el=24)
def bandservo(xs, y, xw, yw, n1, n2, gs, gw):
    teil("geekservo", ORANGE, achsen(-X, -Z, (xs, y, 380)))
    for x in (20, -60): entlang("2780", SCHWARZ, (xs + x, y - 20, 380), "y", "fest")
    rad(n1, HELL, (xs, y, 340), "z", gs); rad(n2, DUNKEL, (xw, yw, 340), "z", gw, 11.25 if n2 == "94925" else 7.5)
bandservo(VS + 20, 176, SOR[1], YR2, *je(("94925", "94925"), ("3649", "3647")), "z4", "w4")

wandschritt(str(8 - U0), "Eine Lage Steine über die ganze Länge. Sie verriegelt die Queranker.", "One layer of bricks along the full length. It locks the cross ties.")
for s in (-1, 1): wand(s, 184, 24, [(A0, A1)])
wandschritt(je("9 und 10", "5 und 6"), *je(("Neunte Lage über die ganze Länge: Das ist der Rand des Sortierbands. Zehnte Lage nur noch im vorderen Drittel. Dort liegt später das höhere Zuführband. Auf den Rand kommen später zwei weitere Platten 2×10 für den Mast.", "Ninth layer along the full length: this is the edge of the sorting belt. The tenth layer covers only the front third, where the higher feeder belt will sit. Two more 2×10 plates for the mast will go on the edge later."),
    ("Zwei Lagen über die ganze Länge, über Band 2 und dem Sammeltrichter noch zwei Lagen mehr. Am Ende kommt eine Stirnwand dazu: erst zwei Plattenlagen auf die oberste Reihe der Trichterschrägen, dann Steine, Ecken im Wechsel verzahnt. Sie hält Teile auf, die über den Trichter hinaus wollen.", "Two layers along the full length, plus two more above belt 2 and the funnel. Add an end wall at the far end: first two layers of plates on the top row of funnel slopes, then bricks, corners interlocked alternately. It stops parts that would fly past the funnel.")))
schritte[-1]["en"]["titel"] = "Frame: walls, layers " + je("9 and 10", "5 and 6")
fq = {}
def quer(x, y, voll, name, h=24):
    a, b = (0, 32) if voll else (1, 31); f = fq.get(name, set()); fq[name] = set()
    for nr, p, q in reihe(a, b, {"stein": STEIN if h == 24 else PLATTE}, fugen_unten=f): setz(nr, HELL, x, y + h, (p + q) * 10 - 320, 90); fq[name] |= {p, q}
for s in (-1, 1): wand(s, 208, 24, [(A0, je(A1, A1 - 20))])
for s in (-1, 1): wand(s, 232, 24, [(A0, je(160, A1))])
if TURM:
    alt = dict(fug)
    for y in (256, 280):
        for s in (-1, 1): wand(s, y, 24, [(160, A1 - 20 * (y == 256))])
    fug.update(alt)                                   # vorn geht es auf anderer Höhe weiter
    for y, h, voll in ((168, 8, False), (176, 8, False), (184, 24, False), (208, 24, True), (232, 24, False), (256, 24, True), (280, 24, False)): quer(710, y, voll, "stirn", h)
schritt("Konsole für den Zuführband-Servo", je("Wie die erste Konsole, aber mit zehn Steinen 2×2 je Säule.", "Wie die erste Konsole, aber mit sechs Steinen 2×2 je Säule."), "Bracket for the feeder belt servo", je("Like the first bracket, but with ten 2×2 bricks per column.", "Like the first bracket, but with six 2×2 bricks per column."), SW, az=28, el=26)
konsole(VZ, 10)
schritt("Lager des Zuführbands", "Eine Lage bis zur Konsolenhöhe, eine Platte 2×6 hält die Konsole, wieder auf der Seite zum Trichter hin. Dann Lochsteine für die Walzen und acht Queranker wie beim Sortierband.",
        "Feeder belt bearings", "One layer up to bracket height; one 2×6 plate holds the bracket, again on the side facing the hopper. Then Technic bricks for the rollers and eight cross ties, as on the sorting belt.", SW, el=40)
wand(-1, 256, 24, [(A0, 160)])
gemischt(1, (256, 24, [(A0, -100), (100, 160)], ()), (256, 8, [(-100, 100)], ())); wand(1, 264, 8, [(-100, 100)]); wand(1, 272, 8, ohne(-100, 100, VL(VZ)))
verbinder(VZ, 272)
for s in (-1, 1): gemischt(s, (280, 24, [(-880, -820)], [-840]), (280, 24, [(40, 160)], [60]), (280, 8, [(-820, 40)], ()))
for s in (-1, 1): wand(s, 288, 8, [(-820, 40)])
for s in (-1, 1): wand(s, 296, 8, ohne(-820, 40, [(x - 20, x + 20) for x in T1]))
anker(296, T1)
schritt("Zuführband", "Walzen, Gurtbett und Gurt wie beim Sortierband. Dieser Gurt ist rund 78 cm lang.", "Feeder belt", "Rollers, bed and belt as before. This belt is about 78 cm long.", "Band", nur=["Rahmen", "Band"], el=42)
walze(ZUF[0], YR1, "w1"); walze(ZUF[1], YR1, "w2"); bett(304, -800, 7); teil("gurt1", MAGENTA, np.eye(4))
schritt("Servo für das Zuführband", "Zweiten orangen Servo aufsetzen. " + je("Hier 8 Zähne am Servo und 24 Zähne an der Walze: Das Band läuft dreimal langsamer. So zieht das schnellere Sortierband die Teile auseinander.", "Hier 16 Zähne an Servo und Walze: Das Band läuft deutlich langsamer. So zieht das schnellere zweite Band die Teile auseinander."),
        "Feeder belt servo", "Mount the second orange servo. " + je("Here use 8 teeth on the servo and 24 on the roller: this belt runs three times slower, so the faster sorting belt pulls the parts apart.", "Here use 16 teeth on both the servo and the roller: this belt runs much slower, so the faster second belt pulls the parts apart."), "Band", nur=["Rahmen", "Band"], az=28, el=24)
bandservo(20, 296, ZUF[1], YR1, *je(("3647", "3648b"), ("94925", "94925")), "z2", "w2")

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
