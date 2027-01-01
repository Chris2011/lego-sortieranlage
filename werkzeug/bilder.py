"""Gezeichnete Bilder (SVG) für alle Kaufteile außer LEGO und das Anschlussbild. Schema, nicht maßstäblich."""
K = "#1d2226"; ROT, BRAUN, SIG, BLAU = "#c4161c", "#6b4226", "#e06c00", "#0a56b8"

def r(x, y, w, h, f="#fff", rx=2, s=K, b=1.5): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" stroke="{s}" stroke-width="{b}"/>'
def c(x, y, a, f="#fff", s=K, b=1.5): return f'<circle cx="{x}" cy="{y}" r="{a}" fill="{f}" stroke="{s}" stroke-width="{b}"/>'
def p(d, s=K, b=2, f="none"): return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{b}" stroke-linejoin="round" stroke-linecap="round"/>'
def t(x, y, s, g=9, f=K, a="middle", fett=600): return f'<text x="{x}" y="{y}" font-size="{g}" fill="{f}" text-anchor="{a}" font-weight="{fett}">{s}</text>'
def draht(x, y, farben, d="c8 10 18 4 30 14", ab=4): return "".join(p(f"M{x} {y + i * ab} {d}", f, 2.6) for i, f in enumerate(farben))

def servo(farbe, text, dunkel="#fff", gross=False):
    kopf = c(38, 24, 10, "#d9dcde") + c(38, 24, 3, K) if gross else r(33, 17, 10, 12, "#f4f4f4", 1) + p("M38 18 V28 M34 23 H42", K, 2)
    return r(10, 34, 82, 8, farbe) + r(20, 28, 62, 50, farbe, 3) + kopf + r(26, 52, 50, 16, "#fff" if gross else farbe, 1, K if gross else farbe) + t(51, 64, text, 10, K if gross else dunkel) + draht(82, 60, (BRAUN, ROT, SIG))
def stecker(x, y, f="#2b2f33"): return r(x, y, 16, 12, f, 1) + "".join(p(f"M{x + 16} {y + 3 + 3 * i} h5", "#b98a2f", 1.6) for i in range(3))
def brett(f, w=100, h=56): return r(10, 16, w, h, f, 4)
def pi_klein():
    s = brett("#2e7d46") + r(18, 19, 64, 8, "#222", 1) + "".join(c(21 + 4.6 * i, y, .9, "#e2c15a", "#e2c15a", .5) for i in range(13) for y in (21.2, 24.8))
    return s + r(40, 36, 20, 18, "#c9cdd0") + r(24, 40, 11, 13, "#222") + r(96, 20, 20, 14, "#c9cdd0") + r(96, 37, 20, 14, "#3568b0") + r(96, 54, 20, 14, "#d5d8da") + r(15, 66, 13, 9, "#c9cdd0") + r(34, 67, 9, 7, "#c9cdd0") + r(48, 67, 9, 7, "#c9cdd0") + r(64, 50, 5, 23, "#eee")
def esp(): return brett("#222", 100, 44) + r(16, 22, 36, 32, "#c9cdd0") + t(34, 41, "ESP32", 9) + r(98, 30, 16, 15, "#d5d8da") + "".join(p(f"M{18 + 6 * i} {y} v4", "#e2c15a", 2.4) for i in range(15) for y in (17, 55)) + r(78, 22, 7, 6, "#eee") + r(78, 47, 7, 6, "#eee")
def rolle(f, innen="#eee"): return c(60, 45, 34, f) + c(60, 45, 17, innen) + p("M60 79 H104 V71", f, 5)
def kabelring(f): return "".join(p(f"M60 {20 + 3 * i} C95 {20 + 3 * i} 95 {68 - 3 * i} 60 {68 - 3 * i} C25 {68 - 3 * i} 25 {20 + 3 * i} 60 {20 + 3 * i}", f, 2.6) for i in range(3))
def kiste(w): x = 60 - w / 2; return p(f"M{x} 36 L{x + 12} 22 H{x + w + 2} L{x + w - 10} 36 Z", K, 1.5, "#a98254") + r(x, 36, w - 10, 38, "#cda475", 1) + p(f"M{x + w - 10} 36 L{x + w + 2} 22 V60 L{x + w - 10} 74 Z", K, 1.5, "#b98f60")
def schraube(kopf, spitz): return kopf + r(34, 40, 66, 10, "#c9cdd0", 1) + "".join(p(f"M{40 + 5 * i} 39 l3 12", "#7b8287", 1.4) for i in range(12)) + (p("M100 40 L112 45 L100 50 Z", K, 1.5, "#c9cdd0") if spitz else "")

BILDER = {
    "ds3225": servo("#3a3f44", "25 kg", gross=True),
    "scheibe": c(60, 45, 34, "#d9dcde") + c(60, 45, 13, "#c3c7ca") + c(60, 45, 6, "#777") + "".join(c(x, y, 3.4, "#fff") for x, y in ((38, 45), (82, 45), (60, 23), (60, 67))) + p("M38 82 H82 M38 79 V85 M82 79 V85", ROT, 1.6) + t(60, 90, "16 mm", 8, ROT),
    "geek_grau": servo("#9aa1a6", "270°", K), "geek_dauer": servo("#ee7a22", "360°", K),
    "pi": pi_klein(), "esp32": esp(),
    "pinetz": r(12, 26, 34, 40, "#f4f4f4", 5) + p("M12 38 H3 M12 54 H3", "#888", 4) + p("M46 46 C70 46 60 72 84 64", K, 3) + r(84, 57, 18, 14, "#f4f4f4", 4) + r(102, 60, 9, 8, "#c9cdd0", 3) + t(29, 50, "USB-C", 8),
    "sd": p("M42 16 H70 L78 26 V74 H42 Z", K, 1.8, "#222") + "".join(r(46 + 5 * i, 20, 3, 10, "#e2c15a", 0, "#e2c15a", .3) for i in range(5)) + t(60, 52, "32 GB", 9, "#fff") + t(60, 64, "microSD", 7, "#fff"),
    "kamera": r(34, 14, 52, 50, "#2e7d46", 3) + r(47, 24, 26, 26, "#222") + c(60, 37, 9, "#444") + c(60, 37, 4, "#8fb8d8") + "".join(c(x, y, 2.4) for x in (39, 81) for y in (19, 58)) + r(44, 62, 32, 7, "#eee", 1) + p("M47 69 V86 H73 V69", K, 1.2, "#f7f7f7"),
    "kamkabel": p("M14 24 H34 C70 24 50 66 86 66 H106", "#f0f0ec", 20) + p("M14 14 H34 C78 14 60 56 86 56 H106 M14 34 H34 C62 34 42 76 86 76 H106", K, 1.3) + r(8, 14, 10, 20, "#4a90d9") + r(102, 56, 10, 20, "#4a90d9") + t(60, 88, "15-polig, 50 cm", 8),
    "usbkabel": r(8, 34, 24, 16, "#222") + r(0, 37, 9, 10, "#c9cdd0", 1) + p("M32 42 C60 20 60 70 88 46", K, 3.5) + r(88, 39, 18, 13, "#222") + r(106, 42, 8, 7, "#c9cdd0", 1) + t(60, 82, "Daten, nicht nur Laden", 7.5),
    "netzteil": r(10, 24, 62, 38, "#2b2f33", 5) + t(41, 41, "5 V", 12, "#fff") + t(41, 55, "10 A", 12, "#fff") + p("M72 43 C92 43 84 70 98 64", K, 3) + r(94, 56, 14, 11, "#222") + r(108, 58.5, 9, 6, "#c9cdd0", 1) + p("M10 43 H1", K, 4),
    "buchse": c(28, 45, 15, "#222") + c(28, 45, 8, "#fff") + c(28, 45, 3, "#c9cdd0") + r(38, 31, 26, 28, "#222") + r(64, 27, 36, 36, "#3f9c55") + "".join(c(x, 45, 6.5, "#d9dcde") + p(f"M{x - 4} 45 h8", K, 1.8) for x in (74, 91)) + t(74, 23, "+", 13, ROT) + t(91, 23, "–", 13),
    "sicherung": r(26, 32, 62, 26, "#222", 5) + r(36, 14, 38, 24, "#e33b3b", 3) + t(55, 31, "10", 14, "#fff") + p("M26 45 C12 45 14 66 4 66 M88 45 C104 45 102 66 114 66", ROT, 4),
    "elko": r(42, 8, 34, 54, "#1f3f77", 5) + r(64, 8, 12, 54, "#cfd6e2", 4) + t(70, 40, "–", 16) + t(53, 38, "2200", 8, "#fff") + t(53, 48, "µF", 8, "#fff") + p("M50 62 V88 M68 62 V80", "#8a9196", 2.4),
    "verteiler": r(10, 28, 100, 34, "#d9dcde") + "".join(c(21 + 15.6 * i, 45, 6, "#f4f4f4") + p(f"M{17 + 15.6 * i} 45 h8", K, 1.8) for i in range(6)) + p("M21 28 V14 M37 28 V14 M52 28 V14", ROT, 3) + p("M68 28 V14 M83 28 V14 M99 28 V14", K, 3) + t(37, 76, "+5 V", 10, ROT) + t(83, 76, "GND", 10),
    "led": r(12, 36, 80, 16, "#fff") + "".join(r(18 + 14 * i, 40, 7, 8, "#ffe27a", 1) for i in range(5)) + p("M92 41 C104 41 104 58 116 58", ROT) + p("M92 47 C100 47 100 66 116 66", K) + t(52, 68, "8 cm, 5 V", 9),
    "schalter": r(36, 40, 40, 26, "#222") + r(46, 32, 20, 9, "#c9cdd0") + p("M56 32 L70 10", "#aeb4b8", 6) + p("M44 66 V80 M56 66 V80 M68 66 V80", "#b98a2f", 3),
    "taster": r(40, 36, 40, 12, "#c9cdd0", 3) + r(48, 22, 24, 14, "#d23a3a", 4) + r(46, 48, 28, 20, "#222") + p("M53 68 V82 M67 68 V82", "#b98a2f", 3),
    "dose": p("M22 34 L38 20 H102 L88 34 Z", K, 1.5, "#eee") + r(22, 34, 66, 38, "#d9dcde") + p("M88 34 L102 20 V58 L88 72 Z", K, 1.5, "#c3c7ca"),
    "verlaengerung": stecker(8, 20) + draht(8, 24, (BRAUN, ROT, SIG), "c-14 20 60 30 84 34", 2.6) + r(90, 54, 18, 13, "#222", 1) + t(60, 84, "3-polig", 9),
    "jumper": "".join(r(8, 14 + 16 * i, 18, 9, "#222", 1) + p(f"M26 {18.5 + 16 * i} C56 {4 + 18 * i} 66 {34 + 14 * i} 94 {18.5 + 16 * i}", f, 3) + r(94, 14 + 16 * i, 18, 9, "#222", 1) for i, f in enumerate((ROT, SIG, "#2e9e4f", BLAU))),
    "litze": f'<g transform="translate(-24 0)">{kabelring(ROT)}</g><g transform="translate(24 0)">{kabelring("#222")}</g>',
    "leiste_strom": r(4, 32, 96, 30, "#f4f4f4", 6) + r(9, 38, 16, 18, "#e33b3b") + t(17, 51, "I/0", 8, "#fff") + "".join(c(38 + 24 * i, 47, 10, "#e3e5e6") + c(34 + 24 * i, 47, 1.6, K) + c(42 + 24 * i, 47, 1.6, K) for i in range(3)) + p("M100 47 H117", K, 4),
    "m3": schraube(r(20, 32, 14, 26, "#c9cdd0"), False) + p("M98 62 l8 -5 l8 5 v9 l-8 5 l-8 -5 Z", K, 1.5, "#c9cdd0") + c(106, 66.5, 4) + t(56, 76, "M3 × 35", 9),
    "stoff": p("M12 24 H92 C112 24 112 46 92 46 H40 V72 H12 Z", K, 1.6, "#d6247f") + c(92, 35, 11, "#b01a67") + c(92, 35, 4, "#f0a3c8") + t(72, 66, "85 × 50 cm", 9),
    "silikon": p("M20 50 L40 30 H104 L84 50 Z", K, 1.6, "#c9d3da") + r(20, 50, 64, 6, "#a8b4bc", 0) + p("M84 50 L104 30 V36 L84 56 Z", K, 1.6, "#93a0a9") + t(56, 74, "2 mm dick", 9),
    "ballast": p("M30 30 C10 50 14 78 34 78 H86 C106 78 110 50 90 30 Z", K, 1.6, "#d9c7a0") + p("M30 30 C44 38 76 38 90 30 L84 18 H36 Z", K, 1.6, "#c9b487") + p("M34 30 C46 36 74 36 86 30", "#8a5a2b", 2.4) + t(60, 63, "700 g", 15),
    "kiste": kiste(72), "kiste7": kiste(104), "gewebeband": rolle("#8b9399"), "doppelband": rolle("#e9d9a8", "#d9b98a"),
    "kleber": p("M44 26 H76 L82 80 H38 Z", K, 1.6, "#f2c230") + r(52, 10, 16, 16, "#d23a3a") + t(60, 58, "Textil", 9),
    "dreher": r(8, 34, 42, 20, "#e0432f", 8) + r(50, 41, 50, 6, "#c9cdd0", 1) + p("M100 39 L114 42 V46 L100 49 Z", K, 1.4, "#c9cdd0"),
    "zange": p("M8 24 C40 28 50 40 62 44 M8 66 C40 62 50 50 62 46", "#d23a3a", 9) + p("M62 40 L104 34 L112 45 L104 56 L62 50 Z", K, 1.6, "#c9cdd0") + p("M70 45 H110", K, 1.6) + c(66, 45, 4, "#777") + c(88, 45, 3),
    "multimeter": r(38, 6, 44, 74, "#f2c230", 6) + r(44, 13, 32, 17, "#cfe0c8") + t(60, 26, "5.02", 11) + c(60, 48, 11, "#333") + p("M60 48 L66 41", "#fff", 2) + p("M52 74 C52 90 20 90 14 62", K, 2) + p("M68 74 C68 90 100 90 106 62", ROT, 2),
    "schere": c(26, 28, 13, "none", "#d23a3a", 6) + c(26, 62, 13, "none", "#d23a3a", 6) + p("M36 36 L108 66 M36 54 L108 24", "#8a9196", 6) + c(58, 45, 3, K),
    "lineal": r(6, 36, 108, 20, "#f0dfa8", 1) + "".join(p(f"M{12 + 6 * i} 36 v{10 if i % 5 == 0 else 6}", K, 1.2) for i in range(17)),
    "bohrer": p("M20 22 H78 V46 H46 L40 76 H20 L26 46 H20 Z", K, 1.6, "#2f6fb0") + r(78, 27, 12, 14, "#444") + p("M90 34 H114", "#8a9196", 4) + r(44, 48, 5, 8, "#222"),
    "ruettler": r(16, 28, 52, 34, "#c9cdd0", 8) + r(68, 42, 12, 6, "#8a9196", 1) + p("M80 45 V20 C112 20 112 70 80 70 Z", K, 1.6, "#8a9196") + p("M16 38 H3", ROT, 3) + p("M16 52 H3", K, 3) + t(60, 86, "großes Gewicht", 9),
    "mosfet": r(24, 16, 72, 58, "#2468a8", 3) + "".join(r(x, 20, 14, 50, "#3f9c55", 1) + c(x + 7, 32, 4.5, "#d9dcde") + c(x + 7, 58, 4.5, "#d9dcde") for x in (27, 79)) + "".join(r(48, y, 11, 13, "#222", 1) for y in (26, 48)) + r(64, 30, 9, 6, "#eee", 1) + r(64, 52, 9, 6, "#e33b3b", 1) + t(60, 86, "D4184", 9),
    "diode": p("M4 45 H116", "#8a9196", 3) + r(34, 32, 52, 26, "#222", 3) + r(40, 32, 8, 26, "#d9dcde", 0) + t(66, 49, "5819", 9, "#fff") + t(60, 76, "Strich an Plus", 9),
    "folie": p("M16 24 H84 V70 H16 Z", K, 1.6, "#d6247f") + r(84, 18, 14, 58, "#b01a67", 6) + p("M16 24 L34 24 L16 42 Z", K, 1.4, "#fff") + t(50, 86, "34 × 12 cm", 9),
    "moosgummi": "".join(p(f"M{x} {y} l10 -10 h22 l-10 10 Z", K, 1.4, "#4a4f54") + r(x, y, 22, 14, "#2b2f33", 1) + p(f"M{x + 22} {y} l10 -10 v14 l-10 10 Z", K, 1.4, "#1d2226") for x, y in ((14, 24), (62, 24), (14, 54), (62, 54))) + t(60, 86, "10 mm dick", 9),
    "kabelbinder": p("M20 40 C20 6 84 6 84 40 C84 70 32 72 24 48", "#444", 5) + r(12, 38, 16, 12, "#222", 2) + p("M28 44 H112", "#444", 5),
    "pc": r(28, 14, 64, 42, "#2b2f33", 3) + r(32, 18, 56, 34, "#dcebf7", 1) + t(60, 39, "USB", 11) + p("M16 68 L28 56 H92 L104 68 Z", K, 1.6, "#c9cdd0"),
}
BILDER["netzteil4"] = BILDER["netzteil"].replace("10 A", "4 A"); BILDER["kamkabel150"] = BILDER["kamkabel"].replace("50 cm", "150 cm")
EN = {"15-polig, 150 cm": "15 pins, 150 cm", "großes Gewicht": "large weight", "10 mm dick": "10 mm thick", "Strich an Plus": "stripe to plus", "15-polig, 50 cm": "15 pins, 50 cm", "Daten, nicht nur Laden": "data, not charge-only", "3-polig": "3 pins", "6 mm und 2 mm dick": "6 mm and 2 mm thick", "2 mm dick": "2 mm thick", "Textil": "fabric"}
def bild(k, w, l=0):
    b = BILDER[k]
    for a, n in EN.items() if l else (): b = b.replace(f">{a}<", f">{n}<")
    return f'<svg class="bi" viewBox="0 0 120 92" style="width:{w}mm;height:{w * .767:.1f}mm">{b}</svg>'

def anschluss(l, turm=False):
    """Pi und ESP32 mit markierten Anschlüssen, darunter der Weg des Stroms."""
    u = [("Raspberry Pi 4, von oben (am PC: Kamera und ESP32 an USB)", "Kamerakabel, Kontakte weg von der USB-Seite", "Strom für den Pi", "Netzwerk (frei)", "USB zum ESP32", "Schalter", "Taster", "Speicherkarte: unten", "ESP32, Aufdruck auf der Platine zählt", "USB zum Rechner", "Der Weg des Stroms", ("Netzteil", "Buchse", "Sicherung", "Verteiler", "Servo"), "Schulter Ellbogen Heben Handgelenk Greifer Zuführband Sortierband".split(), "GND vom Verteiler", ("braun = GND", "rot = +5 V", "orange = Signal vom ESP32")),
         ("Raspberry Pi 4, from above (with a PC: camera and ESP32 on USB)", "camera cable, contacts away from the USB side", "power for the Pi", "network (unused)", "USB to the ESP32", "switch", "button", "memory card: below", "ESP32, go by the print on the board", "USB to the computer", "The path of the power", ("Supply", "Socket", "Fuse", "Terminals", "Servo"), ["shoulder", "elbow", "lift", "wrist", "grip", "feeder belt", "sorting belt"], "GND from the terminals", ("brown = GND", "red = +5 V", "orange = signal from the ESP32"))][l]
    u = list(u); gpio, weg = ("18", "19", "25", "26", "27", "32", "33"), ("netzteil", "buchse", "sicherung", "verteiler", "geek_grau")
    if turm: u[11] = [n for i, n in enumerate(u[11]) if i != 2]; u[12] = [("Servo Drehrutsche", "Servo Band", "MOSFET-Modul, Signal"), ("servo, rotating chute", "servo, belt", "MOSFET module, signal")][l]; gpio, weg = ("18", "32", "33"), ("netzteil4", "buchse", "verteiler", "geek_grau")
    o = [t(20, 24, u[0], 16, a="start"), r(60, 95, 420, 270, "#2e7d46", 12), r(95, 103, 262, 34, "#222")]
    for n in range(1, 41):
        x = 105 + 12.7 * ((n - 1) // 2); y = 128 if n % 2 else 112
        o.append(c(x, y, 3, "#e2c15a", "#e2c15a", .5))
    o += [t(100, 90, "1", 11), t(357, 90, "40", 11), t(82, 116, "2", 10, "#fff"), t(82, 132, "1", 10, "#fff")]
    o += [r(425, 105, 75, 62, "#d5d8da"), t(508, 140, u[3], 12, a="start"), r(425, 185, 75, 62, "#3568b0"), r(425, 265, 75, 62, "#d5d8da"), t(508, 220, u[4], 14, BLAU, "start", 700)]
    o += [r(80, 345, 42, 28, "#c9cdd0"), p("M101 373 V400", ROT, 5), t(101, 418, "USB-C: " + u[2], 13, ROT), r(150, 347, 30, 24, "#c9cdd0"), r(205, 347, 30, 24, "#c9cdd0"), r(262, 262, 16, 100, "#f4f4f4"), p("M270 362 V432", "#4a90d9", 14), t(290, 440, u[1], 13, "#2468a8", "start"), r(320, 230, 70, 66, "#c9cdd0"), t(66, 330, u[7], 11, "#fff", "start")]
    y0 = 480; o += [t(20, y0, u[8], 16, a="start"), r(200, y0 + 20, 300, 236, "#222", 8), r(330, y0 + 70, 110, 120, "#c9cdd0"), t(385, y0 + 135, "ESP32", 16), r(485, y0 + 110, 34, 40, "#d5d8da"), t(528, y0 + 135, u[9], 14, BLAU, "start", 700)]
    for i, (g, n) in enumerate(zip((*gpio, "22", "23"), (*u[12], u[5], u[6]))):
        y = y0 + 38 + 22 * i; o += [c(216, y, 6, "#fff", SIG, 3), t(230, y + 5, f"GPIO {g}", 12, "#fff", "start"), p(f"M210 {y} H180", SIG, 2.5), t(172, y + 5, n, 13, a="end")]
    y = y0 + 38 + 22 * (len(gpio) + 2); o += [c(216, y, 6, "#fff", "#999", 3), t(230, y + 5, "GND", 12, "#fff", "start"), p(f"M208 {y} H180", K, 2.5), t(172, y + 5, u[13], 13, a="end")]
    y1 = 760; o.append(t(20, y1, u[10], 16, a="start"))
    for i, (b, n) in enumerate(zip(weg, u[11])):
        x = 10 + 140 * i; o += [f'<g transform="translate({x} {y1 + 14})">{BILDER[b]}</g>', t(x + 60, y1 + 122, n, 14)] + ([p(f"M{x + 121} {y1 + 60} h14 m-5 -5 l5 5 l-5 5", ROT, 3)] if i < len(weg) - 1 else [])
    o += [t(20 + 215 * i, y1 + 148, s, 13, f, "start") for i, (s, f) in enumerate(zip(u[14], (BRAUN, ROT, SIG)))]
    return f'<svg viewBox="0 0 720 920" style="display:block;margin:auto;width:auto;height:222mm">{"".join(o)}</svg>'
