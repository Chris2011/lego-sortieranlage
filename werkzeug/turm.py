"""Erzeugt die zweite Anlage: einen Sortierturm ohne Arm. Oben Trichter und zwei kurze Bänder mit Kamera, darunter Sammeltrichter, Drehrutsche und ein Ring aus sechs Schachteln.
Koordinaten wie in vorbau.py, y = 0 ist der Tisch. Aufruf: python turm.py  ->  schreibt modell-turm.json, netze-turm.bin und lego-sortierturm.mpd
"""
import modell as M
M.VARIANTE = "turm"
HA = 800                                              # so hoch steht der Aufsatz mit den Bändern
M.basis = M.T(0, HA, 0)
from vorbau import *
M.basis = np.eye(4)
AUFSATZ = len(schritte)                               # diese Schritte kommen beim Bauen erst nach dem Unterteil

# ===================================================================== MASSE
XT = 320                                              # Drehachse der Rutsche
YF = 608                                              # Unterkante des Sammeltrichters
O = 274                                               # Mitte des Drehkranzes
BEINE = [(-560, -400), (-560, 400), (200, -400), (200, 400)]
WINKEL = [27, 81, 135, -135, -81, -27]                # Richtung der Schachteln 1 bis 6
INNEN, FACH = 250, (160, 125, 125)                    # Abstand der Schachteln von der Achse; halbe Länge, Höhe, halbe Breite
KX = 230                                              # x der Kamera
KAMERA = (KX, HA + 914, 0)
_l, _h, _b = FACH
M.eigen["fach"] = M.bau(K((-_l, 0, -_b), (_l, 5, _b)), K((-_l, 5, -_b), (5 - _l, _h, _b)), K((_l - 5, 5, -_b), (_l, _h, _b)), K((5 - _l, 5, -_b), (_l - 5, _h, 5 - _b)), K((5 - _l, 5, _b - 5), (_l - 5, _h, _b)))
STEIN2 = {2: "3003", 3: "3002", 4: "3001", 6: "2456", 8: "93888"}
PLATTE2 = {2: "3022", 3: "3021", 4: "3020", 6: "3795", 8: "3034", 10: "3832", 12: "2445", 16: "4282"}
SCHRAEG = {1: "3040b", 2: "3039", 3: "3038", 4: "3037"}
naht = {}
def zeile(name, a, b, arten, setzen):
    """Reihe von a bis b (LDU) füllen, Fugen gegen die letzte Reihe gleichen Namens versetzt. setzen(nr, Mitte)."""
    neu = set()
    for nr, p, q in reihe(round(a / 20), round(b / 20), {"stein": arten}, (), naht.get(name, set())): setzen(nr, (p + q) * 10); neu |= {p, q}
    naht[name] = neu
def laengs(name, a, b, z, oben, arten, farbe=DUNKEL): zeile(name, a, b, arten, lambda nr, m: setz(nr, farbe, m, oben, z))
def ueber(name, a, b, x, oben, arten, farbe=DUNKEL, dreh=90, gruppe="fest"): zeile(name, a, b, arten, lambda nr, m: setz(nr, farbe, x, oben, m, dreh, gruppe))

# ===================================================================== GESTELL
G = dict(nur=["Gestell"], az=215, el=30)
schritt("Gestell: Fuß", "Hinten zwei Querleisten, 44 Noppen lang. Daran nach vorn ein Steg aus drei Leisten nebeneinander, zwei Plattenlagen, Fugen versetzt. Am vorderen Ende eine Platte 8×8 als Fuß der Säule. Zwei Platten 4×4 sind die Füße der vorderen Beine, ihre Mitte liegt 30,4 cm vor der Mitte der hinteren Querleisten. Auf einem ebenen Tisch bauen, 75 × 50 cm frei.",
        "Legs: foot", "At the back, two cross bars, 44 studs long. From there a web of three strips side by side runs forward, two layers of plates, joints offset. At its front end, an 8×8 plate is the foot of the column. Two 4×4 plates are the feet of the front legs; their centre is 30.4 cm in front of the centre of the rear cross bars. Build on a level table with 75 × 50 cm of free space.", "Gestell", az=215, el=48)
for i, x in enumerate((-580, -540)): ueber("fuss", -440, 440, x, 8, PLATTE2)
for z in (-40, 0, 40): laengs(f"steg{z}", -520, 400, z, 8, PLATTE2); laengs(f"steg{z}", -600, 360, z, 16, PLATTE2)
setz("41539", DUNKEL, XT, 24, 0)
for x, z in BEINE[2:]: setz("3031", HELL, x, 8, z)

def bein(x, z, i):
    """Eine Lage eines Beins, 4×4 Noppen. Lage i beginnt bei y = 8 + 24·i."""
    oben = 32 + 24 * i
    if i % 2:
        for v in (-20, 20): setz("3001", HELL, x, oben, z + v)
    else:
        for v in (-20, 20): setz("3001", HELL, x + v, oben, z, 90)
schritt("Gestell: Beine unten", "Vier Beine, 4×4 Noppen dick. Jede Lage besteht aus zwei Steinen 2×4, von Lage zu Lage um 90° gedreht. 13 Lagen.",
        "Legs: lower part", "Four legs, 4×4 studs thick. Each layer is two 2×4 bricks, turned by 90° from layer to layer. 13 layers.", "Gestell", **G)
for x, z in BEINE:
    for i in range(13): bein(x, z, i)
schritt("Gestell: Längsträger", "In Lage 14 und 15 verbinden zwei Träger die hinteren mit den vorderen Beinen: Steine 2 breit, 42 Noppen lang, auf der Innenseite, Fugen versetzt. Außen die Lücken an den Beinen mit Steinen 2×4 füllen. Darüber elf weitere Lagen auf jedes Bein.",
        "Legs: side beams", "In layers 14 and 15, two beams join the rear legs to the front legs: 2-wide bricks, 42 studs long, on the inner side, joints offset. Fill the gaps on the outside of the legs with 2×4 bricks. Then add eleven more layers to each leg.", "Gestell", **G)
for v in (-1, 1):
    naht["traeger"] = set()
    for oben in (344, 368):
        laengs("traeger", -600, 240, 380 * v, oben, STEIN2, HELL)
        for x in (-560, 200): setz("3001", HELL, x, oben, 420 * v)
for x, z in BEINE:
    for i in range(15, 26): bein(x, z, i)

# ===================================================================== SÄULE MIT SERVO UND DREHKRANZ
def saeule(y, i, h):
    lang, kurz = ("3008", "3009") if h == 24 else ("3460", "3666")
    for v in (-1, 1):
        if i % 2: setz(lang, DUNKEL, XT, y + h, 70 * v); y == 32 and v < 0 or setz(kurz, DUNKEL, XT + 70 * v, y + h, 0, 90)
        else: setz(lang, DUNKEL, XT + 70 * v, y + h, 0, 90); setz(kurz, DUNKEL, XT, y + h, 70 * v)
SA = dict(nur=["Gestell", "Rutsche"], az=215, el=34)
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

# ===================================================================== SAMMELTRICHTER
F1 = dict(nur=["Sammeltrichter", "Gestell"], az=215, el=44)
def trichter(k):
    """Lage k: rechts und an beiden Seiten Schrägen, links eine gerade Wand, 2 Noppen dick."""
    oben = YF + 24 * (k + 1); z = 60 + 20 * k; x = 400 + 20 * k
    if k < 12:
        portal = k in (1, 7); w = 440 if portal else z + 40 if k % 2 else z
        ueber("links", -w, w, 220, oben, STEIN2, HELL)
        for v in (-1, 1):
            zeile(f"schraeg{v}", 200 if k % 2 == 0 else 240, x, SCHRAEG, lambda nr, m: setz(nr, ROT, m, oben, v * (z + 30), 180 if v > 0 else 0))
            setz("3046", ROT, x + 30, oben, v * (z + 30), 180 if v > 0 else -90)
    ueber("rechts", -min(z, 300), min(z, 300), x + 30, oben, SCHRAEG, ROT, -90)
    if k < 12:
        for bx, bz in BEINE:
            if k in (1, 2, 7, 8): setz("3001", HELL, 180 if bx > 0 else -580, oben, bz, 90)      # die andere Hälfte ist der Querbalken
            elif k: bein(bx, bz, 25 + k)
    if k in (1, 2, 7, 8): ueber("hinten", -440, 440, -540, oben, STEIN2, HELL)
    if k in (2, 8):                                   # zweite Lage des Querbalkens, nur außerhalb des Trichters
        for v in (-1, 1): naht[f"aussen{v}"] = naht["links"] | {-11, 11}; ueber(f"aussen{v}", *sorted((v * (z + 40), v * 440)), 220, oben, STEIN2, HELL)
schritt("Sammeltrichter: Anfang", "Rutsche quer drehen und auf ihre beiden Seitenwände je eine lose Platte als Abstandhalter legen: Sie trägt den Trichter, bis er am Aufsatz hängt. Erste Lage: Öffnung 8×6 Noppen, an drei Seiten Schrägen 45°, in den zwei Ecken Innenecken, an der Seite zum Steg eine gerade Wand, 2 Noppen dick. In der zweiten Lage läuft diese Wand 44 Noppen weit durch beide vorderen Beine. Hinten verbindet ein gleicher Balken die hinteren Beine. In der dritten Lage beide Balken außerhalb des Trichters verdoppeln, Fugen versetzt.",
        "Funnel: start", "Turn the chute sideways and lay one loose plate on each of its side walls as a spacer: it carries the funnel until the funnel hangs from the upper part. First layer: an opening of 8×6 studs, 45° slopes on three sides, inner corner slopes in the two corners, and a straight wall, 2 studs thick, on the side facing the web. In the second layer this wall runs 44 studs through both front legs. At the back, an identical beam joins the rear legs. In the third layer, double both beams outside the funnel, joints offset.", "Sammeltrichter", **F1)
for k in range(3): trichter(k)
schritt("Sammeltrichter: Mitte", "Vier weitere Lagen. Jede Lage sitzt rundum 1 Noppe weiter außen als die darunter. Die gerade Wand und die seitlichen Schrägen laufen im Wechsel über die Ecke. Die Beine wachsen mit.",
        "Funnel: middle", "Four more layers. Each layer sits 1 stud further out than the one below. The straight wall and the side slopes take turns running across the corner. The legs grow along.", "Sammeltrichter", **F1)
for k in range(3, 7): trichter(k)
schritt("Sammeltrichter: oben", "Fünf Lagen, in den ersten zwei wieder die langen Balken durch alle vier Beine. Danach drei Reihen Schrägen nur noch auf der Stirnseite, 30 Noppen breit. Beine und Trichter enden auf gleicher Höhe.",
        "Funnel: top", "Five layers, the first two again with the long beams through all four legs. Then three rows of slopes on the end side only, 30 studs wide. Legs and funnel end at the same height.", "Sammeltrichter", **F1)
for k in range(7, 15): trichter(k)

# Unterteil vor den Aufsatz ziehen
n = len(schritte) - AUFSATZ; schritte[:] = schritte[AUFSATZ:] + schritte[:AUFSATZ]
for t in teile: t["schritt"] = t["schritt"] - AUFSATZ if t["schritt"] >= AUFSATZ else t["schritt"] + n

# ===================================================================== KAMERAMAST auf dem Bein bei x = 200, z = 400
M.basis = T(0, HA, 0); YM = 936; B5 = dict(nur=["Kamera"], az=60, el=20)
def mast(y, i):
    for v in (-20, 20): setz("3001", HELL, *((200, y + 24, 400 + v, 0) if i % 2 else (200 + v, y + 24, 400, 90)))
schritt("Mast: unterer Teil", "Das vordere Bein auf der Seite der Servokonsolen wächst als Mast weiter, im gleichen Wechsel. Nach acht Lagen folgt eine Platte 4×4, dann verbinden zwei Platten 2×8 den Mast mit dem Rand der Wand. Darüber sechs weitere Lagen.",
        "Mast: lower part", "The front leg on the side of the servo brackets continues upward as a mast, in the same alternating pattern. After eight layers comes a 4×4 plate, then two 2×8 plates tie the mast to the rim of the wall. Six more layers go on top.", "Kamera", nur=["Kamera", "Rahmen"], az=40, el=24)
for i in range(8): mast(104 + 24 * i, i)
setz("3031", HELL, 200, 304, 400)
for x in (180, 220): setz("3034", DUNKEL, x, 312, 380, 90)
for i in range(6): mast(312 + 24 * i, i)
schritt("Mast: oberer Teil", "Weitere 20 Lagen im gleichen Wechsel.", "Mast: upper part", "Another 20 layers in the same alternating pattern.", "Kamera", **B5)
for i in range(6, 26): mast(312 + 24 * i, i)
schritt("Mast: Ausleger", "Unten zwei Platten 2×16 und eine Platte 4×8, darauf zwei Reihen Steine, oben zwei Platten 2×16 und zwei Platten 4×4. Fugen versetzen.", "Mast: boom", "Two 2×16 plates and one 4×8 plate at the bottom, two rows of bricks on top, then two 2×16 plates and two 4×4 plates. Offset the joints.", "Kamera", **B5)
for x in (180, 220): setz("4282", HELL, x, YM + 8, 280, 90); setz("4282", HELL, x, YM + 40, 200, 90)
setz("3035", HELL, 200, YM + 8, 40, 90); setz("3031", HELL, 200, YM + 40, 0); setz("3031", HELL, 200, YM + 40, 400)
for x in (170, 230): setz("2465", HELL, x, YM + 32, 120, 90); setz("3008", HELL, x, YM + 32, 360, 90)
schritt("Kamera und Licht", "Kamera mit doppelseitigem Klebeband unter das Ende des Auslegers kleben, an die Kante zum Sammeltrichter hin. Objektiv genau senkrecht nach unten, lange Bildseite quer zum Band. Sie sieht das ganze zweite Band. Dahinter eine weiße LED-Leiste. Gleichmäßiges Licht ist wichtiger als helles.",
        "Camera and light", "Tape the camera under the end of the boom, at the edge facing the funnel. The lens must point exactly down, long image side across the belt. It sees the whole second belt. Fit a white LED bar behind it. Even light matters more than bright light.", "Kamera", nur=["Kamera"], az=60, el=-16)
teil("kamera", GRUEN, T(KX, 914, 0)); teil("led", WEISS, T(200, YM, 200)); M.basis = np.eye(4)

# ===================================================================== AUFBAU
schritt("Elektronik", "Rechner, ESP32 und Netzteil unter den Trichter zwischen die hinteren Beine stellen, die Schalterbox davor. Alles mit doppelseitigem Klebeband auf den Tisch kleben. Nach Schaltplan verkabeln. Kabel an den Beinen festbinden, weg von der Rutsche.", "Electronics", "Put the computer, ESP32 and power supply under the hopper between the rear legs, with the switch box in front. Fix everything to the table with double-sided tape. Wire according to the diagram. Tie the cables to the legs, away from the chute.", "Aufbau", az=200, el=16)
for nr, f, x, z, d in (("raspi", GRUEN, -380, -150, 0), ("esp32", SCHWARZ, -380, -290, 90), ("netzteil", SCHWARZ, -400, 220, 0), ("schalter", DUNKEL, -400, 510, 0)): teil(nr, f, T(x, 2, z) @ Ry(d))
def schachtel(i, w=None): return T(XT, 0, 0) @ Ry(WINKEL[i]) @ T(INNEN + _l, 0, 0)
schritt("Schachteln aufstellen", "Sechs gleiche offene Schachteln, 128 × 100 mm und 50 mm hoch. Höher darf der Rand nicht sein, sonst streift die Rutsche. Schmale Seite zur Säule, 100 mm von ihrer Mitte entfernt, dicht an dicht im Ring. Die Lücke zum Steg bleibt frei. Schachtel 6 ist der Rücklauf: Dort landet, was die Kamera nicht sicher erkennt oder was zu eng liegt. Diese Teile wieder in den Trichter geben.",
        "Place the boxes", "Six identical open boxes, 128 × 100 mm and 50 mm high. The rim must not be higher, or the chute will rub. Narrow side towards the column, 100 mm from its centre, side by side in a ring. Keep the gap at the web free. Box 6 is the return box: everything the camera cannot recognise reliably, or that lies too close together, ends up there. Put those parts back into the hopper.", "Aufbau", az=40, el=30)
for i in range(6): teil("fach", KARTON if i < 5 else DUNKEL, schachtel(i))

LOSE = ["3001", "3003", "3004", "3005", "3010", "3008", "3020", "3023", "3024", "3795", "3034", "3032", "3031", "30145", "3022", "3710", "3002", "3666", "4282"]      # Beispielteile im Film
def _wo(nr, k=0):
    i, t = [(i, t) for i, t in enumerate(teile) if t["nr"] == nr][k]; return dict(schritt=t["schritt"], teil=i, ort=[round(float(v), 1) for v in t["m"][:3, 3]])
_g = sorted((_wo("geekservo", k) for k in range(3)), key=lambda e: e["ort"][1])                                    # von unten: Rutsche, Band 2, Band 1
EINBAU = [_wo("raspi"), _wo("esp32"), _wo("kamera"), _wo("led"), _g[1], _g[2], _g[0], _wo("netzteil"), _wo("schalter")]      # gleiche Reihenfolge wie video/src/einbau-turm.json
MASSE = dict(anlage=dict(turm=True, einbau=EINBAU, hoch=HA, sperren=[(x, y + HA) for x, y in SPERREN], klappen=[(x, y + HA) for x, y in KLAPPEN], kamera=KAMERA, zuf=ZUF, sor=SOR, yr=[HA + YR1, HA + YR2], achse=XT, winkel=WINKEL,
    kisten=[[round(float(v), 1) for v in schachtel(i)[[0, 2], 3]] for i in range(6)],
    drehpunkte={**{f"w{i + 1}": (x, HA + y, 0) for i, (x, y) in enumerate(((ZUF[0], YR1), (ZUF[1], YR1), (SOR[0], YR2), (SOR[1], YR2)))}, "z2": (20, HA + 296, 0), "z4": (VS + 20, HA + 176, 0), "t1": (XT, 0, 0)}))
def kette(w):
    """Weltmatrix der Rutsche relativ zur Bauhaltung, w in Grad."""
    return T(XT, 0, 0) @ Ry(w) @ T(-XT, 0, 0)

if __name__ == "__main__":
    M.export("lego-sortierturm", "LEGO-Sortierturm", "-turm", MASSE, LOSE)
    alle = np.concatenate([(M.netz(t["nr"]).reshape(-1, 3) @ t["m"][:3, :3].T + t["m"][:3, 3]) for t in teile])
    eigen = [t for t in teile if t["nr"] in M.eigen]
    print(len(teile) - len(eigen), "LEGO-Teile,", len(eigen), "Kaufteile,", len(schritte), "Schritte, Größe mm (x,y,z):", ((alle.max(0) - alle.min(0)) * .4).round())
