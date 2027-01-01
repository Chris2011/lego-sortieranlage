"""Erzeugt die zweite Anlage: einen Sortierturm ohne Arm. Oben Trichter und ein langsames Band, quer darunter eine V-förmige Rüttelrinne mit Kamera, darunter Drehrutsche und ein Ring aus sechs Schachteln.
Koordinaten wie in vorbau.py, y = 0 ist der Tisch. Aufruf: python turm.py  ->  schreibt modell-turm.json, netze-turm.bin und lego-sortierturm.mpd
"""
import modell as M
M.VARIANTE = "turm"
HA = 720                                              # so hoch steht der Aufsatz mit dem Band
M.basis = M.T(0, HA, 0)
from vorbau import *
M.basis = np.eye(4)
AUFSATZ = len(schritte)                               # diese Schritte kommen beim Bauen erst nach dem Unterteil

# ===================================================================== MASSE
XT = 320                                              # Drehachse der Rutsche in ihren eigenen Maßen, RT stellt sie an ihren Platz
AX, AZ = 180, 560                                     # Drehachse in der Anlage
RT = T(AX, 0, AZ) @ Ry(-90) @ T(-XT, 0, 0)            # die Lücke im Schachtelring zeigt nach hinten zum Gestell
O = 274                                               # Mitte des Drehkranzes
FERN, FREI2, RING = [(-560, -400), (-560, 400)], [(-40, -400), (-40, 0)], [(180, -400), (180, 160)]      # Beine: hinten, vorn, unter der Rinne
WINKEL = [27, 81, 135, -135, -81, -27]                # Richtung der Schachteln 1 bis 6, 0 = vom Gestell weg
INNEN, FACH = 250, (160, 125, 125)                    # Abstand der Schachteln von der Achse; halbe Länge, Höhe, halbe Breite
NEIGUNG, KIPPUNG = 12., 20.                           # Rinne: Gefälle längs; so weit ist das V zur Wand hin gekippt
XR, YR, ZR = 205, 648, 520                            # Rinne: tiefste Kante am Auslauf
RL, RB, RW = 840, 160, 120                            # Rinne innen: Länge, Bodenbreite, Höhe der Wand
def richtungen():
    """Bodenbreite (zum Band hin ansteigend), Senkrechte auf dem Boden, gegen die Laufrichtung."""
    n, k = math.radians(NEIGUNG), math.radians(KIPPUNG); auf = np.array([0, math.cos(n), math.sin(n)]); quer = -math.cos(k) * X + math.sin(k) * auf; hoch = math.sin(k) * X + math.cos(k) * auf; return quer, hoch, np.cross(quer, hoch)
RINNE = achsen(*richtungen()[:2], (XR, YR, ZR))       # örtlich: x = Bodenbreite, y = 0 Bodenfläche, z = vom Auslauf zurück
_l, _h, _b = FACH
M.eigen.update({
    "fach": M.bau(K((-_l, 0, -_b), (_l, 5, _b)), K((-_l, 5, -_b), (5 - _l, _h, _b)), K((_l - 5, 5, -_b), (_l, _h, _b)), K((5 - _l, 5, -_b), (_l - 5, _h, 5 - _b)), K((5 - _l, 5, _b - 5), (_l - 5, _h, _b))),
    "puffer": M.bau(K((-20, -25, -20), (20, 0, 20))),                                                        # Moosgummi 16 × 16 × 10 mm
    "ruettler": M.bau(C(30, -35, 35, achse=0), C(4, 35, 42, achse=0, n=12), *[M.zyl(r, 42, 60, 0, (y, 0), 20) for r, y in ((22, -8), (6, 0))]),      # Motor mit Unwucht, Achse = x
    "folie": M.bau(K((0, 0, 0), (RB, .6, RL)), K((0, .6, 0), (.6, RW, RL)))})
STEIN2 = {2: "3003", 3: "3002", 4: "3001", 6: "2456", 8: "93888"}
PLATTE2 = {2: "3022", 3: "3021", 4: "3020", 6: "3795", 8: "3034", 10: "3832", 12: "2445", 16: "4282"}
SCHRAEG = {1: "3040b", 2: "3039", 3: "3038", 4: "3037"}
naht = {}
def zeile(name, a, b, arten, setzen):
    """Reihe von a bis b (LDU) füllen, Fugen gegen die letzte Reihe gleichen Namens versetzt. setzen(nr, Mitte)."""
    neu = set()
    for nr, p, q in reihe(round(a / 20), round(b / 20), {"stein": arten}, (), naht.get(name, set())): setzen(nr, (p + q) * 10); neu |= {p, q}
    naht[name] = neu
def laengs(name, a, b, z, oben, arten, farbe=DUNKEL, gruppe="fest"): zeile(name, a, b, arten, lambda nr, m: setz(nr, farbe, m, oben, z, 0, gruppe))
def ueber(name, a, b, x, oben, arten, farbe=DUNKEL, dreh=90, gruppe="fest"): zeile(name, a, b, arten, lambda nr, m: setz(nr, farbe, x, oben, m, dreh, gruppe))

# ===================================================================== GESTELL
G = dict(nur=["Gestell"], az=140, el=30)
schritt("Gestell: Fuß", "Hinten zwei Querleisten, 44 Noppen lang. Von dort ein Steg aus drei Leisten nebeneinander nach vorn, er stößt auf einen zweiten Steg quer dazu. Zwei Plattenlagen, Fugen versetzt, an der Kreuzung greifen die Lagen übereinander. Am Ende des zweiten Stegs eine Platte 8×8 als Fuß der Säule. Eine Platte 4×4 daneben ist der Fuß eines freien Beins. Auf einem ebenen Tisch bauen, 75 × 70 cm frei.",
        "Legs: foot", "At the back, two cross bars, 44 studs long. From there a web of three strips side by side runs forward and meets a second web at a right angle. Two layers of plates, joints offset; at the crossing the layers overlap. At the end of the second web, an 8×8 plate is the foot of the column. The separate 4×4 plate is the foot of a free-standing leg. Build on a level table with 75 × 70 cm of free space.", "Gestell", az=140, el=48)
for x in (-580, -540): ueber("fuss", -440, 440, x, 8, PLATTE2)
for v in (-40, 0, 40):
    laengs(f"steg{v}", -520, 120, v, 8, PLATTE2); laengs(f"steg{v}", -600, 240, v, 16, PLATTE2)
    ueber(f"lang{v}", -440, 640, AX + v, 8, PLATTE2); vor = naht[f"lang{v}"]; ueber(f"lang{v}", -440, -60, AX + v, 16, PLATTE2); naht[f"lang{v}"] = vor; ueber(f"lang{v}", 60, 640, AX + v, 16, PLATTE2)
setz("41539", DUNKEL, AX, 24, AZ); setz("3031", HELL, *FREI2[0][:1], 8, FREI2[0][1])

def bein(x, z, i):
    """Eine Lage eines Beins, 4×4 Noppen. Lage i beginnt bei y = 8 + 24·i. Auf einem Steg ersetzen zwei Platten 4×4 die erste Lage."""
    oben = 32 + 24 * i
    if i == 0 and (x, z) in (FREI2[1], *RING):
        for h in (24, 32): setz("3031", HELL, x, h, z)
    else:
        for v in (-20, 20): setz("3001", HELL, *((x, oben, z + v) if i % 2 else (x + v, oben, z, 90)))
def beine(wo, von, bis):
    for x, z in wo:
        for i in range(von, bis): bein(x, z, i)
def quertraeger(name, xs, i, lagen, a=-440, b=440):
    for j in range(lagen):
        for x in xs: ueber(f"{name}{x}", a, b, x, 32 + 24 * (i + j), STEIN2, HELL)
schritt("Gestell: Beine unten", "Sechs Beine, 4×4 Noppen dick. Jede Lage besteht aus zwei Steinen 2×4, von Lage zu Lage um 90° gedreht. 13 Lagen. Bei den drei Beinen auf den Stegen sind zwei Platten 4×4 die erste Lage.",
        "Legs: lower part", "Six legs, 4×4 studs thick. Each layer is two 2×4 bricks, turned by 90° from layer to layer. 13 layers. For the three legs standing on the webs, two 4×4 plates replace the first layer.", "Gestell", **G)
beine(FERN + FREI2 + RING, 0, 13)
schritt("Gestell: Längsträger", "In Lage 14 und 15 verbindet ein Träger die drei Beine einer Seite: Steine 2 breit, 41 Noppen lang, auf der Innenseite, Fugen versetzt. Außen die Lücken an den Beinen mit Steinen 2×4 füllen. Die anderen drei Beine wachsen mit. Darüber acht weitere Lagen auf jedes Bein.",
        "Legs: side beam", "In layers 14 and 15, one beam joins the three legs of one side: 2-wide bricks, 41 studs long, on the inner side, joints offset. Fill the gaps on the outside of the legs with 2×4 bricks. The other three legs grow along. Then add eight more layers to each leg.", "Gestell", **G)
hinten = [FERN[0], FREI2[0], RING[0]]
for i in (13, 14):
    laengs("traeger", -600, 220, -380, 32 + 24 * i, STEIN2, HELL)
    for x, z in hinten: setz("3001", HELL, x, 32 + 24 * i, -420)
beine([FERN[1], FREI2[1], RING[1]], 13, 15); beine(FERN + FREI2 + RING, 15, 23)
schritt("Gestell: Querträger", "Lage 24 und 25. Hinten verbindet ein Träger, 4 Noppen breit, die beiden hinteren Beine. Vorn liegt ein gleicher Träger auf den zwei Beinen am zweiten Steg und ragt 4 Noppen über: Er trägt später die Rüttelrinne. Ein kurzer Träger verbindet ihn mit dem Bein daneben. In der einen Lage läuft der lange Träger durch, in der anderen der kurze.",
        "Legs: cross beams", "Layers 24 and 25. At the back, a beam 4 studs wide joins the two rear legs. At the front, an identical beam lies on the two legs of the second web and sticks out by 4 studs: it will carry the vibrating trough. A short beam joins it to the leg next to it. In one layer the long beam runs through, in the other the short one.", "Gestell", **G)
quertraeger("h", (-580, -540), 23, 2); beine(FREI2[:1], 23, 25)
quertraeger("v", (160, 200), 23, 1, -440, 280)
for z in (-20, 20): laengs(f"kurz{z}", -80, 140, z, 584, STEIN2, HELL); laengs(f"kurz{z}", -80, 220, z, 608, STEIN2, HELL)
alt = dict(naht); quertraeger("v", (160, 200), 24, 1, -440, -40); naht.update(alt); quertraeger("v", (160, 200), 24, 1, 40, 280)
schritt("Gestell: oben", "Die vier Beine unter dem Aufsatz wachsen elf Lagen weiter. Den Abschluss bilden zwei Querträger, 44 Noppen lang, 4 Noppen breit, drei Lagen hoch, Fugen versetzt. Der vordere ragt auf der Seite der Schachteln weit über: Dort darf kein Bein stehen, sonst passen die Schachteln nicht.",
        "Legs: top", "The four legs under the upper part grow by eleven more layers. Two cross beams finish them, 44 studs long, 4 studs wide, three layers high, joints offset. The front one sticks out far on the side of the boxes: no leg may stand there, or the boxes would not fit.", "Gestell", **G)
beine(FERN + FREI2, 25, 36); quertraeger("h", (-580, -540), 36, 3); quertraeger("f", (-60, -20), 36, 3)

M.basis = RT
# ===================================================================== SÄULE MIT SERVO UND DREHKRANZ
def saeule(y, i, h):
    lang, kurz = ("3008", "3009") if h == 24 else ("3460", "3666")
    for v in (-1, 1):
        if i % 2: setz(lang, DUNKEL, XT, y + h, 70 * v); y == 32 and v < 0 or setz(kurz, DUNKEL, XT + 70 * v, y + h, 0, 90)
        else: setz(lang, DUNKEL, XT + 70 * v, y + h, 0, 90); setz(kurz, DUNKEL, XT, y + h, 70 * v)
SA = dict(nur=["Gestell", "Rutsche"], az=25, el=38)
schritt("Säule", "In der Mitte des Schachtelrings steht eine hohle Säule, außen 8×8 Noppen: eine Lage Platten, dann sieben Lagen Steine, Ecken im Wechsel verzahnt. In der ersten Steinlage bleibt die Seite zum Steg offen: Dort kommt das Servokabel heraus.",
        "Column", "A hollow column stands in the middle of the ring of boxes, 8×8 studs outside: one layer of plates, then seven layers of bricks, corners interlocked alternately. In the first brick layer, the side facing the web stays open: the servo cable comes out there.", "Rutsche", **SA)
saeule(24, 0, 8)
for i in range(7): saeule(32 + 24 * i, i + 1, 24)
schritt("Säule: Servo der Rutsche", "Grauen 270°-Servo per Software in die Mitte stellen (turm_sortieren.py mitte). Mit vier Pins zwischen zwei Lochsteine 1×8 stecken, Achse nach oben. Auf die Säule setzen: Die Achse steht genau in der Mitte. Kabel durch die Säule nach unten führen. Ringsum die Lage schließen, darauf zwei Plattenlagen.",
        "Column: chute servo", "Centre the grey 270° servo in software (turm_sortieren.py mitte). Pin it between two 1×8 Technic bricks with four pins, axle up. Set it on the column: the axle must be exactly in the middle. Route the cable down through the column. Complete the layer around it, then add two layers of plates.", "Rutsche", **SA)
teil("geekservo", HELL, achsen(X, Y, (XT, 214, 0)))
for v in (-1, 1):
    setz("3702", DUNKEL, XT, 224, 30 * v); setz("3008", DUNKEL, XT, 224, 70 * v); setz("3004", DUNKEL, XT + 70 * v, 224, 0, 90)
    for w in (-1, 1): setz("3005", DUNKEL, XT + 70 * v, 224, 50 * w)
    for x in (-20, 60): entlang("2780", SCHWARZ, (XT + x, 214, 20 * v), "z", "fest")
for i in (0, 1): saeule(224 + 8 * i, i, 8)
schritt("Säule: Drehkranz", "Unterteil des Drehkranzes mit 60 Zähnen zwischen zwei Lochsteine 1×8 pinnen, je Seite zwei Pins, und auf die Säule drücken. Oberteil ebenso zwischen zwei Lochsteine 1×8 nehmen und aufrasten. Auf die Servoachse zwei Rundsteine 2×2 und eine runde Platte 2×2 stecken: Sie drehen die Rutsche. Zum Schluss Platten 4×8 darüber drücken, sie greifen Lochsteine und Rundplatte zugleich.",
        "Column: turntable", "Pin the lower half of the 60-tooth turntable between two 1×8 Technic bricks, two pins per side, and press it onto the column. Hold the upper half between two 1×8 Technic bricks in the same way and snap it on. Push two round 2×2 bricks and one round 2×2 plate onto the servo axle: they turn the chute. Finally press 4×8 plates on top; they grip the Technic bricks and the round plate together.", "Rutsche", **SA)
R = "t1"
for x in (-70, 70): setz("3702", DUNKEL, XT + x, O - 10, 0, 90); setz("3702", GELB, XT + x, O + 30, 0, 90, R)
teil("18939", DUNKEL, T(XT, O, 0)); teil("18938", DUNKEL, T(XT, O, 0), R)
for x in (-60, 60):
    for z in (-20, 20): entlang("2780", SCHWARZ, (XT + x, O - 20, z), "x", "fest"); entlang("2780", SCHWARZ, (XT + x, O + 20, z), "x", R)
for oben in (272, 296): setz("3941", GELB, XT, oben, 0, 0, R)
setz("4032a", GELB, XT, O + 30, 0, 0, R)
for z in (-40, 40): setz("3035", GELB, XT, O + 38, z, 0, R)

# ===================================================================== DREHRUTSCHE, zeigt in Bauhaltung nach +x
RU = dict(nur=["Rutsche"], az=40, el=30)
def rutsche(j):
    """Lage j: Schrägen als Boden, dahinter ein Stein 1×12, links und rechts die Wand."""
    oben = 168 + 24 * j; r = 220 - 20 * j
    if j < 17:
        ueber("boden", -100, 100, XT + r + 10, oben, SCHRAEG, ROT, 90, R); setz("6112", GELB, XT + r - 10, oben, 0, 90, R)
    else: setz("6112" if j == 17 else "6111", GELB, XT - 110, oben, 0, 90, R)
    a = r if j < 17 else -100 if j == 17 else -120; b = max(r + 80, 100)
    for v in (-1, 1): zeile(f"wand{v}", a, b, {k: STEIN[k] for k in (2, 3, 4, 6, 8)}, lambda nr, m: setz(nr, GELB, XT + m, oben, 110 * v, 0, R))
    if 7 <= j < 14:                                   # zwei Rippen tragen den Boden auf den Drehkranz
        for v in (-60, 60):
            n = 14 - j
            if n > 1: zeile(f"rippe{v}", -80, -80 + 20 * n, STEIN2, lambda nr, m: setz(nr, GELB, XT + m, oben, v, 0, R))
            else: setz("3004", GELB, XT - 70, oben, v, 90, R)
schritt("Rutsche: unterer Teil", "Auf dem Tisch bauen, sieben Lagen. Jede Lage: eine Reihe Schrägen 45°, 10 Noppen breit, dahinter ein Stein 1×12, dessen Enden links und rechts 1 Noppe überstehen, daran je ein Stein 1×4 als Seitenwand. Jede Lage sitzt 1 Noppe weiter hinten als die darunter. So entsteht eine glatte, steile Fläche ohne Noppen.",
        "Chute: lower part", "Build on the table, seven layers. Each layer: a row of 45° slopes, 10 studs wide, behind it a 1×12 brick whose ends stick out 1 stud on both sides, and next to that a 1×4 brick on each side as the side wall. Every layer sits 1 stud further back than the one below. This gives a smooth, steep surface without studs.", "Rutsche", allein=True, az=40, el=24)
for j in range(7): rutsche(j)
schritt("Rutsche: Rippen", "Unterteil an die Platten auf dem Drehkranz halten und Lage 8 bis 14 darüber bauen. Unter dem Boden wachsen zwei Rippen aus Steinen 2 breit mit, jede Lage 1 Noppe kürzer. Sie tragen die Rutsche auf dem Drehkranz.",
        "Chute: ribs", "Hold the lower part against the plates on the turntable and build layers 8 to 14 across both. Two ribs of 2-wide bricks grow with it under the floor, each layer 1 stud shorter. They carry the chute on the turntable.", "Rutsche", nur=["Rutsche"], az=215, el=20)
for j in range(7, 14): rutsche(j)
schritt("Rutsche: oberer Teil", "Drei weitere Lagen mit Boden, dann zwei Lagen nur mit Rückwand und Seitenwänden. Die Rutsche von Hand drehen: Sie muss leicht und ohne Streifen von Anschlag zu Anschlag laufen.",
        "Chute: upper part", "Three more layers with a floor, then two layers with only the back and side walls. Turn the chute by hand: it must move easily from end stop to end stop without rubbing.", "Rutsche", **RU)
for j in range(14, 19): rutsche(j)

M.basis = np.eye(4)

# ===================================================================== RÜTTELRINNE
RI = dict(nur=["Rinne", "Gestell"], az=60, el=30)
def unten(x, z):
    """Höhe der Unterseite der Rinne über dem Punkt x, z."""
    q, h, _ = richtungen(); p = np.array([XR, YR, ZR]) - 24 * h; return p[1] - (h[0] * (x - p[0]) + h[2] * (z - p[2])) / h[1]
schritt("Rüttelrinne: Auflager", "Auf den vorderen Träger zwei Querarme aus je zwei Platten 4×8 drücken, sie ragen zum Band hin über. Auf jedes Ende eine Säule aus Steinen und Platten 2×2, siehe Bild. Obenauf je ein Stück Moosgummi, 16 × 16 × 10 mm, mit doppelseitigem Klebeband. Der Moosgummi ist wichtig: Er lässt die Rinne schwingen und hält das Rütteln vom Turm fern. Mehr oder weniger Platten unter den hinteren zwei Säulen ändern das Gefälle, je Platte 0,4°.",
        "Vibrating trough: supports", "Press two cross arms, each two 4×8 plates, onto the front beam; they stick out towards the belt. On each end build a column of 2×2 bricks and plates, see picture. On top of each, one piece of foam rubber, 16 × 16 × 10 mm, with double-sided tape. The foam rubber matters: it lets the trough swing and keeps the vibration away from the tower. More or fewer plates under the rear two columns change the slope, 0.4° per plate.", "Gestell", **RI)
SAEULEN = {}
for z in (-240, 240):
    for oben in (616, 624): setz("3035", DUNKEL, 140, oben, z)
    for x in (80, 200):
        h = int((unten(x, z) - 25 - 624) // 8); SAEULEN[x, z] = (h // 3, h % 3); y = 624
        for n, hoch_, nr in ((h // 3, 24, "3003"), (h % 3, 8, "3022")):
            for _ in range(n): y += hoch_; setz(nr, HELL, x, y, z)
        q, h, r = richtungen(); p = np.array([x, unten(x, z), z]) - [XR, YR, ZR]; teil("puffer", SCHWARZ, RINNE @ T(p @ q, -24, p @ r))
def rschritt(*a, **b): M.basis = np.eye(4); schritt(*a, "Rinne", **b); M.basis = RINNE
RA = dict(allein=True, az=-60, el=34)
rschritt("Rüttelrinne: Boden", "Auf dem Tisch bauen. Zwei Plattenlagen, 9 × 44 Noppen, Fugen versetzt: große Platten 8 breit, daneben eine Reihe 1 breit, in der zweiten Lage auf der anderen Seite.",
        "Vibrating trough: floor", "Build on the table. Two layers of plates, 9 × 44 studs, joints offset: large plates 8 wide, next to them one row 1 wide, on the other side in the second layer.", **RA)
GR = "r1"
ueber("rb", 0, 880, -10, -16, PLATTE, DUNKEL, gruppe=GR); ueber("ra", 0, 880, 150, -8, PLATTE, DUNKEL, gruppe=GR)
for x, oben, liste in ((80, -16, ("3035", "41539", "92438", "92438")), (60, -8, ("92438", "92438", "41539", "3035"))):
    z = 0
    for nr in liste: n = {"3035": 80, "41539": 160, "92438": 320}[nr]; setz(nr, DUNKEL, x, oben, z + n / 2, 90 if n == 320 else 0, GR); z += n
rschritt("Rüttelrinne: Wand und Fliesen", "Den Boden mit 42 Fliesen 2×4 schließen. Am Rand eine Plattenreihe und fünf Lagen Steine als Wand, innen ganz glatt. Am hinteren Ende eine Stirnwand, 2 Noppen dick, zwei Lagen hoch, Ecke im Wechsel verzahnt. Vorn bleibt die Rinne offen.",
        "Vibrating trough: wall and tiles", "Close the floor with 42 tiles 2×4. Along the edge, one row of plates and five layers of bricks form the wall, completely smooth inside. At the rear end, an end wall 2 studs thick and two layers high, corner interlocked alternately. The front stays open.", **RA)
for z in range(20, RL, 40):
    for x in (40, 120): setz("87079", HELL, x, 0, z, 0, GR)
ueber("wa", 0, 880, -10, 0, PLATTE, HELL, gruppe=GR); setz("3034", HELL, 80, 0, 860, 0, GR)
for i in range(5):
    kurz = i in (1,); ueber("wa", 0, RL if kurz else 880, -10, 24 * (i + 1), STEIN, HELL, gruppe=GR)
    if i < 2: laengs("wende", -20 if kurz else 0, 160, 860, 24 * (i + 1), STEIN2, HELL, gruppe=GR)
rschritt("Rüttelrinne: Folie und Motor", "Glatte Klebefolie in kräftigem Magenta über Boden und Wand kleben, in einem Stück, ohne Falten, 34 × 11 cm. Sie deckt die Fugen ab und ist der Hintergrund für die Kamera. Unter den Boden, etwa in der Mitte, zwei Steine 2×4 stecken, 3 Noppen Abstand. Dazwischen den Rüttelmotor mit doppelseitigem Klebeband kleben und mit zwei Kabelbindern sichern. Achse quer zur Rinne, das Gewicht dreht sich frei neben den Steinen. Das Kabel locker in einem Bogen zum Gestell führen.",
        "Vibrating trough: film and motor", "Cover floor and wall with smooth adhesive film in strong magenta, in one piece without creases, 34 × 11 cm. It covers the joints and is the background for the camera. Push two 2×4 bricks under the floor, near the middle, 3 studs apart. Tape the vibration motor between them with double-sided tape and secure it with two cable ties. Axle across the trough, the weight spins freely beside the bricks. Lead the cable to the frame in a loose loop.", nur=["Rinne"], az=-60, el=-30)
teil("folie", MAGENTA, np.eye(4), GR)
for z in (400, 500): setz("3001", HELL, 100, -24 - 0, z, 0, GR)
teil("ruettler", METALL, T(100, -55, 450), GR)
M.basis = np.eye(4)
schritt("Rüttelrinne aufsetzen", "Die fertige Rinne auf die vier Moosgummis kleben, offenes Ende über die Säule mit der Drehrutsche. Sie muss frei schwingen: nirgends anstoßen, auch nicht an der Rutsche. Unter dem Auslauf bleiben gut 4 mm Luft bis zum Rand der Rutsche. Es gibt keinen Trichter, an dem etwas klemmen kann: Die Teile fallen direkt in die Rutsche.",
        "Fit the vibrating trough", "Tape the finished trough onto the four pieces of foam rubber, open end above the column with the rotating chute. It must swing freely and touch nothing, not even the chute. A good 4 mm of air remains between the outlet and the rim of the chute. There is no funnel where parts could jam: they drop straight into the chute.", "Rinne", nur=["Rinne", "Gestell", "Rutsche"], neu=["Rinne"], az=60, el=26)

# Unterteil vor den Aufsatz ziehen
n = len(schritte) - AUFSATZ; schritte[:] = schritte[AUFSATZ:] + schritte[:AUFSATZ]
for t in teile: t["schritt"] = t["schritt"] - AUFSATZ if t["schritt"] >= AUFSATZ else t["schritt"] + n

# ===================================================================== KAMERAMAST auf dem Bein bei x = 180, z = -400
B5 = dict(nur=["Kamera"], az=60, el=20); MZ, OBEN = RING[0][1], 61          # OBEN = so viele Lagen hat das Bein mit Mast
KPUNKT = np.array([XR, YR, ZR]) + RB / 2 * richtungen()[0] + 420 * richtungen()[2]; _k = math.radians(KIPPUNG); BLICK = np.array([math.sin(_k), math.cos(_k), 0]); WEIT = 750
KAMERA = tuple(float(v) for v in KPUNKT + WEIT * BLICK); YM = 32 + 24 * (OBEN - 1)
schritt("Mast: unterer Teil", "Das hintere der zwei Beine unter der Rinne wächst als Mast weiter, im gleichen Wechsel. 18 Lagen.", "Mast: lower part", "The rear one of the two legs under the trough continues upward as a mast, in the same alternating pattern. 18 layers.", "Kamera", nur=["Kamera", "Gestell"], az=140, el=24)
beine(RING[:1], 25, 43)
schritt("Mast: oberer Teil", "Weitere 18 Lagen im gleichen Wechsel.", "Mast: upper part", "Another 18 layers in the same alternating pattern.", "Kamera", **B5)
beine(RING[:1], 43, OBEN)
schritt("Mast: Ausleger", "Unten zwei Plattenreihen 2 breit, 31 Noppen lang, darauf zwei Lagen Steine, oben wieder zwei Plattenreihen. Fugen versetzen. Vorn quer darunter zwei Platten 2×16 übereinander: Sie tragen die Kamera.", "Mast: boom", "Two rows of 2-wide plates, 31 studs long, at the bottom, two layers of bricks on top, then two rows of plates again. Offset the joints. At the front, two stacked 2×16 plates run across underneath: they carry the camera.", "Kamera", **B5)
for x in (160, 200):
    ueber(f"aus{x}", MZ - 40, 180, x, YM + 8, PLATTE2, HELL)
    for i in (1, 2): ueber(f"aus{x}", MZ - 40, 180, x, YM + 8 + 24 * i, STEIN2, HELL)
    ueber(f"aus{x}", MZ - 40, 180, x, YM + 64, PLATTE2, HELL)
for i in (0, 1): setz("4282", HELL, 300, YM - 8 * i, 110)
schritt("Kamera und Licht", "Die Kamera schaut senkrecht auf den gekippten Boden der Rinne, also 20° schräg. Dafür zwei Platten 1×2 übereinander unter die Querplatte stecken, nahe am freien Ende. Die Kamera mit doppelseitigem Klebeband daran und an die Querplatte kleben: So bekommt sie die Schräge. Lange Bildseite längs zur Rinne. Unter den Ausleger eine weiße LED-Leiste. Gleichmäßiges Licht ist wichtiger als helles.",
        "Camera and light", "The camera looks at a right angle onto the tilted floor of the trough, so it sits at 20°. To do this, push two stacked 1×2 plates under the cross plate, near its free end. Stick the camera to them and to the cross plate with double-sided tape: that gives the tilt. Long image side along the trough. Fit a white LED bar under the boom. Even light matters more than bright light.", "Kamera", nur=["Kamera"], az=20, el=-28)
for i in (1, 2): setz("3023", HELL, round((KAMERA[0] + 25) / 20) * 20 + 10, YM - 8 - 8 * i, 110, 90)
teil("kamera", GRUEN, achsen((0, 0, 1), BLICK, KAMERA)); teil("led", WEISS, T(180, YM, -40))

# ===================================================================== AUFBAU
schritt("Elektronik", "Rechner, ESP32 und Netzteil unter den Trichter stellen, auf die Seite mit dem Längsträger. Die Schalterbox kommt daneben, gut erreichbar. Alles mit doppelseitigem Klebeband auf den Tisch kleben. Nach Schaltplan verkabeln. Kabel an den Beinen festbinden, weg von der Rutsche. Zwischen ESP32 und Rüttelmotor sitzt das MOSFET-Modul.", "Electronics", "Put the computer, ESP32 and power supply under the hopper, on the side with the long beam. The switch box goes next to them within easy reach. Fix everything to the table with double-sided tape. Wire according to the diagram. Tie the cables to the legs, away from the chute. The MOSFET module sits between the ESP32 and the vibration motor.", "Aufbau", az=150, el=16)
for nr, f, x, z, d in (("raspi", GRUEN, -380, -150, 0), ("esp32", SCHWARZ, -380, -290, 90), ("netzteil", SCHWARZ, -140, -210, 0), ("schalter", DUNKEL, 340, -300, 0)): teil(nr, f, T(x, 2, z) @ Ry(d))
def schachtel(i, w=None): return RT @ T(XT, 0, 0) @ Ry(WINKEL[i]) @ T(INNEN + _l, 0, 0)
schritt("Schachteln aufstellen", "Sechs gleiche offene Schachteln, 128 × 100 mm und 50 mm hoch. Höher darf der Rand nicht sein, sonst streift die Rutsche. Schmale Seite zur Säule, 100 mm von ihrer Mitte entfernt, dicht an dicht im Ring. In die Lücke passt der Steg. Schachtel 6 ist der Rücklauf: Dort landet, was die Kamera nicht sicher erkennt oder was zu eng liegt. Diese Teile wieder in den Trichter geben.",
        "Place the boxes", "Six identical open boxes, 128 × 100 mm and 50 mm high. The rim must not be higher, or the chute will rub. Narrow side towards the column, 100 mm from its centre, side by side in a ring. The web fits into the gap. Box 6 is the return box: everything the camera cannot recognise reliably, or that lies too close together, ends up there. Put those parts back into the hopper.", "Aufbau", az=40, el=30)
for i in range(6): teil("fach", KARTON if i < 5 else DUNKEL, schachtel(i))

LOSE = ["3001", "3003", "3004", "3005", "3010", "3008", "3020", "3023", "3024", "3795", "3034", "3032", "3031", "30145", "3022", "3710", "3002", "3666", "4282"]      # Beispielteile im Film
def _wo(nr, k=0):
    i, t = [(i, t) for i, t in enumerate(teile) if t["nr"] == nr][k]; return dict(schritt=t["schritt"], teil=i, ort=[round(float(v), 1) for v in t["m"][:3, 3]])
_g = sorted((_wo("geekservo", k) for k in range(2)), key=lambda e: e["ort"][1])                                    # von unten: Rutsche, Band
EINBAU = [_wo("raspi"), _wo("esp32"), _wo("kamera"), _wo("led"), _g[1], _wo("ruettler"), _g[0], _wo("netzteil"), _wo("schalter")]      # gleiche Reihenfolge wie video/src/einbau-turm.json
MASSE = dict(anlage=dict(turm=True, einbau=EINBAU, hoch=HA, sperren=[(x, y + HA) for x, y in SPERREN], klappen=[(x, y + HA) for x, y in KLAPPEN], kamera=KAMERA, zuf=ZUF, yr=HA + YR1, achse=(AX, AZ), winkel=WINKEL, rinne=[round(float(v), 5) for v in RINNE.T.reshape(-1)],
    kisten=[[round(float(v), 1) for v in schachtel(i)[[0, 2], 3]] for i in range(6)],
    drehpunkte={"w1": (ZUF[0], HA + YR1, 0), "w2": (ZUF[1], HA + YR1, 0), "z2": (20, HA + 296, 0), "t1": (AX, 0, AZ), "r1": (0, 0, 0)}))
def kette(w):
    """Weltmatrix der Rutsche relativ zur Bauhaltung, w in Grad."""
    return T(AX, 0, AZ) @ Ry(w) @ T(-AX, 0, -AZ)

if __name__ == "__main__":
    M.export("lego-sortierturm", "LEGO-Sortierturm", "-turm", MASSE, LOSE)
    alle = np.concatenate([(M.netz(t["nr"]).reshape(-1, 3) @ t["m"][:3, :3].T + t["m"][:3, 3]) for t in teile])
    eigen = [t for t in teile if t["nr"] in M.eigen]
    print("Säulen (Steine, Platten):", SAEULEN)
    print(len(teile) - len(eigen), "LEGO-Teile,", len(eigen), "Kaufteile,", len(schritte), "Schritte, Größe mm (x,y,z):", ((alle.max(0) - alle.min(0)) * .4).round())
