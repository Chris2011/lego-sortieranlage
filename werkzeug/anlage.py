"""Erzeugt die große Sortieranlage: Trichter, zwei Bänder, Kamera, großer Schwenkarm (SCARA) mit Parallelgreifer.
Koordinaten: x = Laufrichtung der Bänder, y nach oben, z quer (Arm steht bei -z). Einheit LDU (20 = 1 Noppe, 8 = 1 Platte, 1 LDU = 0,4 mm).
Aufruf: python anlage.py  ->  schreibt modell-anlage.json, netze-anlage.bin und lego-sortieranlage.mpd
"""
import modell as M
M.VARIANTE = "arm"
from vorbau import *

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
