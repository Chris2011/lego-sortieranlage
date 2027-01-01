"""Baut die Anleitung (DE und EN) als HTML und PDF.
Aufruf: python anleitung.py <Ordner mit Bildern> [turm]  (Unterordner schritte/ und teile/, dazu titel.jpg)
"""
import collections, html, json, os, re, subprocess, sys
import fitz
import bilder, material as M

HIER = os.path.dirname(os.path.abspath(__file__)); WURZEL = os.path.dirname(HIER); BILD = os.path.abspath(sys.argv[1]); ZIEL = WURZEL if M.TURM else WURZEL + "/anlage-mit-arm"
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"
ART = "turm" if M.TURM else "anlage"
D = json.load(open(f"{WURZEL}/video/public/modell-{ART}.json", encoding="utf8"))
teile, schritte = D["teile"], D["schritte"]
ELEKTRONIK = {t["nr"] for t in teile if not t["nr"][0].isdigit()}
key = lambda t: (t["nr"], t["farbe"])
bildliste = sorted({f'{t["nr"]}/{t["farbe"]}' for t in teile})

# --- Stückliste: gesamt und je Schritt. Beide Wege müssen dieselbe Summe ergeben. ---
gesamt = collections.Counter(key(t) for t in teile)
je = []
for i, s in enumerate(schritte):
    c = collections.Counter(key(t) for t in teile if t["schritt"] == i)
    je.append(c)
summe = collections.Counter()
for s, c in zip(schritte, je):
    for (nr, _), n in c.items(): summe[nr] += n * s["mal"]
nur_nr = collections.Counter()
for (nr, _), n in gesamt.items(): nur_nr[nr] += n
assert summe == nur_nr, (summe - nur_nr, nur_nr - summe)
LEGO = sum(n for (nr, _), n in gesamt.items() if nr not in ELEKTRONIK)

FARBE = {0: ("Schwarz", "Black"), 1: ("Blau", "Blue"), 2: ("Grün", "Green"), 4: ("Rot", "Red"), 14: ("Gelb", "Yellow"), 15: ("Weiß", "White"),
         25: ("Orange", "Orange"), 71: ("Hellgrau", "Light bluish gray"), 72: ("Dunkelgrau", "Dark bluish gray"), 322: ("Azur", "Medium azure"), 26: ("Magenta", "Magenta"), 19: ("Karton", "Cardboard"), 80: ("Metall", "Metal")}
SONDER = {
    "2780": ("Technic-Pin mit Reibung", "Technic pin with friction"), "3705": ("Achse 4L", "Axle 4L"), "3707": ("Achse 8L", "Axle 8L"), "3737": ("Achse 10L", "Axle 10L"), "44294": ("Achse 7L", "Axle 7L"),
    "3713": ("Buchse", "Bush"), "32123a": ("Halbe Buchse", "Half bush"), "59443": ("Achsverbinder", "Axle connector"), "57518": ("Kettenglied, 5 breit", "Tread link, 5 wide"),
    "57520": ("Kettenrad 25,4 mm", "Sprocket 25.4 mm"), "6589": ("Kegelrad 12 Zähne", "Bevel gear, 12 teeth"), "32316": ("Liftarm 5L", "Liftarm 5L"), "32524": ("Liftarm 7L", "Liftarm 7L"),
    "32526": ("Winkel-Liftarm 3×5", "L-shaped liftarm 3×5"), "3709b": ("Platte 2×4 mit 3 Löchern", "Plate 2×4 with 3 holes"), "3941": ("Rundstein 2×2 mit Kreuzloch", "Round brick 2×2 with axle hole"),
    "87580": ("Platte 2×2, eine Mittelnoppe", "Plate 2×2, one centre stud"), "60581": ("Paneel 1×4×3 mit Seitenstützen", "Panel 1×4×3 with side supports"), "54200": ("Schräge 1×1×⅔", "Slope 1×1×⅔"),
    "2654": ("Rundschale 2×2", "Dish 2×2"), "3647": ("Zahnrad 8 Zähne", "Gear, 8 teeth"), "3648b": ("Zahnrad 24 Zähne", "Gear, 24 teeth"), "3706": ("Achse 6L", "Axle 6L"), "41239": ("Liftarm 13L", "Liftarm 13L"),
    "32525": ("Liftarm 11L", "Liftarm 11L"), "32523": ("Liftarm 3L", "Liftarm 3L"), "32140": ("Winkel-Liftarm 2×4", "L-shaped liftarm 2×4"), "32556": ("Pin 3L ohne Reibung", "Pin 3L without friction"), "32000": ("Lochstein 1×2, zwei Löcher", "Technic brick 1×2, two holes"),
    "3708": ("Achse 12L", "Axle 12L"), "4519": ("Achse 3L", "Axle 3L"), "32062": ("Achse 2L", "Axle 2L"), "94925": ("Zahnrad 16 Zähne", "Gear, 16 teeth"), "18938": ("Drehkranz 60 Zähne, Oberteil", "Turntable 60 teeth, top"),
    "18939": ("Drehkranz 60 Zähne, Unterteil", "Turntable 60 teeth, bottom"), "40490": ("Liftarm 9L", "Liftarm 9L"), "32278": ("Liftarm 15L", "Liftarm 15L"), "64781": ("Zahnstange 1×13", "Gear rack 1×13"), "11478": ("Liftarm 5L, dünn, Kreuzlöcher", "Thin liftarm 5L, axle holes"),
    "32063": ("Liftarm 6L, dünn", "Thin liftarm 6L"), "93888": ("Stein 2×8", "Brick 2×8"), "3738": ("Lochplatte 2×8", "Technic plate 2×8"), "32001": ("Lochplatte 2×6", "Technic plate 2×6"),
    "gurt1": ("Stoffgurt 236 × 780 mm", "Fabric belt 236 × 780 mm"), "gurt2": ("Stoffgurt 236 × 790 mm", "Fabric belt 236 × 790 mm"), "ds3225": ("Starker Servo 270° mit Scheibe", "Strong servo 270° with disc"), "m3x35": ("Schraube M3×35", "Screw M3×35"),
    "lippe": ("Gummilippe 16 × 17 mm", "Rubber lip 16 × 17 mm"),
    "kamera": ("Pi-Kamera 3", "Pi Camera 3"), "led": ("LED-Leiste 5 V", "LED bar 5 V"), "raspi": ("Raspberry Pi", "Raspberry Pi"), "netzteil": ("Netzteil 5 V / 10 A", "Power supply 5 V / 10 A"), "schalter": ("Schalterbox", "Switch box"), "kiste": ("Schachtel", "Box"), "kiste7": ("Schachtel 250 × 100 mm", "Box 250 × 100 mm"),
    "3649": ("Zahnrad 40 Zähne", "Gear, 40 teeth"), "4032a": ("Rundplatte 2×2 mit Kreuzloch", "Round plate 2×2 with axle hole"), "3046": ("Schräge 45° 2×2, Innenecke", "Slope 45° 2×2, inner corner"), "fach": ("Schachtel 128 × 100 mm", "Box 128 × 100 mm"),
    "geekservo": ("Geekservo", "Geekservo"), "sensor": ("Farbsensor TCS34725", "TCS34725 colour sensor"), "esp32": ("ESP32 DevKit", "ESP32 DevKit"),
}
if M.TURM: SONDER |= {"ruettler": ("Rüttelmotor", "Vibration motor"), "puffer": ("Moosgummi 16 × 16 × 10 mm", "Foam rubber 16 × 16 × 10 mm"), "folie": ("Klebefolie 34 × 11 cm", "Adhesive film 34 × 11 cm"), "netzteil": ("Netzteil 5 V / 4 A", "Power supply 5 V / 4 A")}
def name(nr, l):
    if nr in SONDER: return SONDER[nr][l]
    n = D["netze"][nr]["name"]; mass = "×".join(re.findall(r"\d+", n.split("with")[0].replace("45", ""))[:2])
    for a, de, en in (("Technic Brick", "Lochstein", "Technic brick"), ("Slope", "Schräge 45°", "Slope 45°"), ("Brick", "Stein", "Brick"), ("Plate", "Platte", "Plate"), ("Tile", "Fliese", "Tile")):
        if n.startswith(a): return f"{(de, en)[l]} {mass}"
    raise KeyError(nr, n)
def lego_nr(nr): return {"32123a": "32123", "3709b": "3709", "3648b": "3648", "93888": "3007", "3069b": "3069", "3070b": "3070", "4032a": "4032"}.get(nr, nr)
def teilbild(nr, f):
    i = bildliste.index(f"{nr}/{f}"); w = len(str(len(bildliste) - 1)); return f"file:///{BILD}/teile/element-{i:0{w}d}.jpeg".replace("\\", "/")
def schrittbild(i): return f"file:///{BILD}/schritte/element-{i:0{len(str(len(schritte) - 1))}d}.jpeg".replace("\\", "/")
e = html.escape

EINBAU = json.load(open(f"{WURZEL}/video/src/einbau{'-turm' if M.TURM else ''}.json", encoding="utf8"))
def einbau(sp):
    zeilen = "".join(f'<tr><td><b class="nr">{i + 1}</b></td><td><b>{e(d[sp][0])}</b></td><td>{e(d[sp][1])}</td><td>{e(d[sp][2])}</td><td>{o["schritt"] + 1}</td></tr>' for i, (d, o) in enumerate(zip(EINBAU, D["anlage"]["einbau"], strict=True)))
    k = {"de": ("", "Bauteil", "Einbauort", "Aufgabe", "Schritt"), "en": ("", "Component", "Where it goes", "What it does", "Step")}[sp]
    return f'<img class="einbau" src="file:///{BILD.replace(chr(92), "/")}/einbau.jpg" alt=""><table class="eng"><tr>{"".join(f"<th>{x}</th>" for x in k)}</tr>{zeilen}</table>'
TXT = json.load(open(f"{HIER}/anleitung_texte_{ART}.json", encoding="utf8"))

def schaltplan(l):
    k = lambda x, y, w, h, a, b, f="#fff": f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{f}" stroke="#1d2226" stroke-width="2"/><text x="{x + w / 2}" y="{y + h / 2 - (4 if b else -5)}" text-anchor="middle" font-weight="650" font-size="17">{a}</text>' + (f'<text x="{x + w / 2}" y="{y + h / 2 + 17}" text-anchor="middle" font-size="14">{b}</text>' if b else "")
    d = lambda p, f: f'<path d="{p}" fill="none" stroke="{f}" stroke-width="3.5" stroke-linejoin="round"/>'
    pk = lambda x, y, f: f'<circle cx="{x}" cy="{y}" r="5" fill="{f}"/>'
    pin = lambda x, y, s, a="start": f'<text x="{x}" y="{y}" font-size="14" text-anchor="{a}">{s}</text>'
    R, S, B, O = "#c4161c", "#1d2226", "#0a56b8", "#e06c00"
    w = [("Schulter", "Ellbogen", "Heben", "Handgelenk", "Greifer", "Zuführband", "Sortierband"), ("Shoulder", "Elbow", "Lift", "Wrist", "Grip", "Feeder belt", "Sorting belt")][l]
    art = [("DS3225, 270°", "Geekservo grau", "Geekservo 360°"), ("DS3225, 270°", "Geekservo grey", "Geekservo 360°")][l]; gpio = (18, 19, 25, 26, 27, 32, 33); o = []; volt = "5 V / 10 A"; je = 82
    if M.TURM: w = [("Drehrutsche", "Band", "MOSFET-Modul"), ("Rotating chute", "Belt", "MOSFET module")][l]; art = [("Geekservo grau, 270°", "Geekservo 360°", "D4184"), ("Geekservo grey, 270°", "Geekservo 360°", "D4184")][l]; gpio = (18, 32, 33); volt = "5 V / 4 A"; je = 190
    u = [("Netzteil", "Netzteil", "USB-Kabel", "Kamera", "Schalter Farbe", "Starttaster", "LED-Leiste", "Elko 2200 µF", "Sicherung 10 A", "Verteiler"), ("Supply", "Supply", "USB cable", "Camera", "Colour switch", "Start button", "LED bar", "Cap. 2200 µF", "Fuse 10 A", "rail")][l]
    # Schienen senkrecht: 5 V x=620, GND x=590; oben läuft das Netzteil hinein
    o += [d("M170 45 H620 V640", R), d("M170 75 H590 V665", S), k(20, 25, 150, 70, u[0], volt)]
    if not M.TURM: o += ['<rect x="230" y="36" width="70" height="18" rx="4" fill="#fff" stroke="#1d2226" stroke-width="2"/>', pin(265, 28, u[8], "middle")]
    o += [d("M400 45 V56", R), d("M400 64 V75", S), '<path d="M384 56 H416 M384 64 H416" stroke="#1d2226" stroke-width="4"/>', pk(400, 45, R), pk(400, 75, S), pin(400, 98, u[7], "middle")]
    for i in range(len(gpio)):
        y = 60 + je * i; stark, winkel = (False, i < 1) if M.TURM else (i < 2, i < 5); ye = 235 + 38 * i; xs = 470 + 14 * (i if ye > y + 34 else 6 - i)
        o += [d(f"M430 {ye} H{xs} V{y + 34} H690", O), d(f"M620 {y + 12} H690", R), pk(620, y + 12, R), d(f"M590 {y + 56} H690", S), pk(590, y + 56, S)]
        o += [k(690, y, 190, 68, w[i], art[i if M.TURM else 0 if stark else 1 if winkel else 2], "#dfe6ea" if stark else "#e4e7e8" if winkel else "#fde3cb"), pin(424, ye + 5, f"GPIO {gpio[i]}", "end")]
    if M.TURM: o += [d("M735 508 V552", R), d("M835 508 V552", S), d("M735 530 H835", S), '<path d="M772 530 L796 520 V540 Z" fill="#1d2226"/><path d="M770 519 V541" stroke="#1d2226" stroke-width="4"/>', pin(841, 535, "1N5819"), k(690, 552, 190, 60, ("Rüttelmotor", "Vibration motor")[l], "3–5 V")]      # Freilaufdiode, Strich an Plus
    o += [d("M390 505 V545 H590", S), pk(590, 545, S), d("M150 370 H280", B), pin(215, 362, "USB", "middle"), k(280, 205, 150, 300, "", ""), '<text x="292" y="240" font-weight="650" font-size="17">ESP32</text>', pin(384, 497, "GND", "end")]
    o += [k(20, 300, 130, 140, ("Rechner", "Computer")[l], "Pi / PC", "#dcefe0"), d("M85 210 V300", B), k(20, 145, 130, 65, u[3], "CSI / USB", "#dcefe0"), d("M85 440 V480", R), k(20, 480, 130, 60, u[1], ("für den Rechner", "for the computer")[l])]
    o += [d("M298 505 V545 H225 V585", O), d("M340 505 V585", O), pin(298, 497, "22", "middle"), pin(340, 497, "23", "middle"), k(150, 585, 150, 62, u[4], "GPIO 22 – GND"), k(312, 585, 150, 62, u[5], "GPIO 23 – GND")]
    o += [d("M620 640 H690", R), d("M590 665 H690", S), k(690, 634, 190, 40, u[6], ""), pin(626, 30, f"+5 V"), pin(*((200, 92) if M.TURM else (500, 94)), "GND")]
    return f'<svg viewBox="0 0 900 690" style="width:86%;display:block;margin:auto" role="img" aria-label="{("Schaltplan", "Wiring diagram")[l]}">{"".join(o)}</svg>'

CSS = """
@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font:10.5pt/1.45 "Segoe UI",Arial,sans-serif;color:#1d2226;-webkit-print-color-adjust:exact}
.s{width:210mm;height:297mm;padding:15mm 16mm 16mm;position:relative;page-break-after:always;overflow:hidden;background:#fff}
.s>.fuss{position:absolute;left:16mm;right:16mm;bottom:7mm;font-size:8.5pt;color:#565e63;display:flex;justify-content:space-between}
h1{font-size:34pt;line-height:1.05;letter-spacing:-.02em;margin:0 0 4mm}h2{font-size:19pt;margin:0 0 4mm;letter-spacing:-.01em}h3{font-size:12pt;margin:5mm 0 1.5mm}
p{margin:0 0 2.5mm;max-width:165mm}ul,ol{margin:0 0 3mm;padding-left:5.5mm}li{margin-bottom:1.3mm;max-width:165mm}
.titel{background:#f3ead9;padding:0}.titel .t{padding:22mm 18mm 0}.titel .t p{font-size:15pt}.titel img{position:absolute;left:0;right:0;bottom:22mm;width:210mm}
.ck{display:inline-block;width:3.8mm;height:3.8mm;border:.35mm solid #1d2226;border-radius:.6mm;text-decoration:none;font-size:6pt;line-height:3mm;overflow:hidden}
.karten{display:grid;grid-template-columns:repeat(4,1fr);gap:2.5mm 4mm;margin-bottom:4mm}.karten div{font-size:8.3pt;line-height:1.22;position:relative}.karten .bi{display:block;margin:0 0 .5mm 5mm}.karten .ck,.teile .ck{position:absolute;left:0;top:0}.karten i{font-style:normal;color:#565e63;font-size:7.6pt}.teile div{position:relative}.teile img{margin-left:4mm}
table{border-collapse:collapse;width:100%;font-size:9.5pt}th{text-align:left;border-bottom:1.5px solid #1d2226;padding:1.5mm 2mm}td{border-bottom:.5px solid #c9cdd0;padding:1.4mm 2mm;vertical-align:top}
.teile{display:grid;grid-template-columns:repeat(5,1fr);gap:3mm 3mm}.teile div{font-size:8.2pt;line-height:1.25}.teile img{width:21mm;height:21mm;display:block}.teile b{font-size:11pt}
.b{height:129mm;position:relative;border-top:1.5px solid #1d2226;padding-top:3mm;margin-bottom:4mm}.b .k{display:flex;gap:4mm;align-items:baseline}.b .n{font-size:25pt;font-weight:700;line-height:1}.b .tt{font-size:13.5pt;font-weight:650}.b .bau{margin-left:auto;font-size:9pt;color:#565e63}
.b .tx{margin:1.5mm 0 2mm;max-width:178mm}.b .bild{position:absolute;right:0;bottom:0;width:131mm;height:87.3mm}.b .li{position:absolute;left:0;top:34mm;width:46mm}
.b .li div{display:flex;align-items:center;gap:1.5mm;font-size:8.3pt;line-height:1.15;margin-bottom:1mm}.b .li b{font-size:11.5pt;min-width:8.5mm}.b .li img{width:11.5mm;height:11.5mm}
.b .li.viel div{margin-bottom:0}.b .li.viel img{width:9mm;height:9mm}
.b .li.voll{top:27mm;z-index:1}.b .li.voll div{height:5.9mm;margin:0;font-size:7.5pt;white-space:nowrap}.b .li.voll img{width:5.6mm;height:5.6mm}.b .li.voll br{display:none}.b .li.voll b{font-size:9.5pt}
.einbau{display:block;width:100%;height:112mm;object-fit:contain;margin-bottom:2mm}.eng td{padding:1mm 1.5mm}.nr{display:inline-block;width:5.5mm;height:5.5mm;line-height:5.5mm;border-radius:3mm;background:#8d1450;color:#fff;text-align:center;font-size:8.5pt}
.warn{border:1.5px solid #c4161c;border-radius:3mm;padding:3.5mm 4.5mm;margin:4mm 0}code{font-family:Consolas,monospace;background:#f1efe9;padding:0 1mm;border-radius:1mm}svg{width:100%;font-family:"Segoe UI",Arial,sans-serif}
"""

CK = '<a class="ck" href="http://abhaken.invalid/">&nbsp;</a>'                     # wird nach dem Drucken ein anklickbares Kästchen
def karten(liste, l): return '<div class="karten">' + "".join(f'<div>{CK}{bilder.bild(b, 25, l)}<b>{str(n).replace("je 2 m", ("je 2 m", "2 m each")[l])}{"×" if isinstance(n, int) else ""}</b> {d[l][0]}<br><i>{d[l][1]}</i></div>' for b, n, *d in liste) + '</div>'
def baue(l):
    sp = ("de", "en")[l]; T = TXT[sp]; seiten = []
    zahl = dict(LEGO=LEGO, SCHRITTE=len(schritte), PINS=gesamt[("2780", 0)])
    f = lambda s: s.replace("{LEGO}", str(zahl["LEGO"])).replace("{SCHRITTE}", str(zahl["SCHRITTE"])).replace("{TEMPO}", "14").replace("{GEEK}", str(gesamt[("geekservo", 0)]))
    seite = lambda inhalt, k="": seiten.append((inhalt, k))
    seite(f'<div class="t"><h1>{T["titel"]}</h1><p>{f(T["unter"])}</p></div><img src="file:///{BILD.replace(chr(92), "/")}/titel.jpg" alt="">', "titel")
    for s in T["vorn"]: seite(f(s).replace("{EINBAU}", einbau(sp)).replace("{MOTOREN}", karten(M.MOTOREN, l)).replace("{ELEKTRO}", karten(M.ELEKTRO, l)).replace("{MATERIAL}", karten(M.MATERIAL, l)).replace("{WERKZEUG}", karten(M.WERKZEUG, l)))
    # LEGO-Teile, 40 je Seite
    pos = sorted(((k, n) for k, n in gesamt.items() if k[0] not in ELEKTRONIK), key=lambda x: (name(x[0][0], l), x[0][1]))
    for i in range(0, len(pos), 35):
        z = "".join(f'<div>{CK}<img src="{teilbild(*k)}" alt=""><b>{n}×</b> {e(name(k[0], l))}<br>{FARBE[k[1]][l]} · {lego_nr(k[0])}</div>' for k, n in pos[i:i + 35])
        seite(f'<h2>{T["teile"]}{"" if not i else " " + T["forts"]}</h2>' + (f'<p>{f(T["teile_text"])}</p>' if not i else "") + f'<div class="teile">{z}</div>')
    block = []
    for i, s in enumerate(schritte):
        t = s if l == 0 else s["en"]; zeilen = sorted(je[i].items(), key=lambda x: name(x[0][0], l))
        kasten = lambda nr, c: FARBE[c][l]
        li = "".join(f'<div><b>{n}×</b><img src="{teilbild(*k)}" alt=""><span>{e(name(k[0], l))}<br> {kasten(*k)}</span></div>' for k, n in zeilen)
        tief = 16 + 5.4 * -(-len(t["text"]) // 100); lang = f' style="top:{tief:.0f}mm"' if tief > (27 if len(zeilen) > 10 else 34) else ""      # langer Text schiebt die Liste nach unten
        mal = f' · {s["mal"]}×' if s["mal"] > 1 else ""
        block.append(f'<div class="b"><div class="k"><span class="n">{i + 1}</span><span class="tt">{e(t["titel"])}</span><span class="bau">{t["bau"]}{mal}</span></div>'
                     f'<div class="tx">{e(t["text"])}</div><div class="li{" voll" if len(zeilen) > 10 else " viel" if len(zeilen) > 6 else ""}"{lang}>{li}</div><img class="bild" src="{schrittbild(i)}" alt="{e(t["titel"])}"></div>')
    for i in range(0, len(block), 2): seite("".join(block[i:i + 2]))
    for s in T["hinten"]: seite(f(s).replace("{SCHALTPLAN}", schaltplan(l)).replace("{ANSCHLUSS}", bilder.anschluss(l, M.TURM)))
    drucken(f"anleitung-{sp}", T["datei"], T["titel"], sp, seiten)

def drucken(kurz, datei, titel, sp, seiten, stil=""):
    """Seiten (Inhalt, Klasse) als HTML in den Bilderordner und als PDF nach ZIEL schreiben."""
    aus = "".join(f'<section class="s {k}">{x}{"" if k else f"""<div class="fuss"><span>{titel}</span><span>{n + 1}</span></div>"""}</section>' for n, (x, k) in enumerate(seiten))
    h = f"{BILD}/{kurz}.html"; open(h, "w", encoding="utf8").write(f'<!DOCTYPE html><html lang="{sp}"><meta charset="utf-8"><title>{titel}</title><style>{CSS}{stil}</style>{aus}</html>')
    pdf = f"{ZIEL}/{datei}"; roh = f"{BILD}/{kurz}.pdf"
    if os.path.exists(roh): os.remove(roh)                                   # Chrome meldet keinen Fehler, wenn es nicht schreiben kann
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files", f"--user-data-dir={BILD}/profil-{kurz}", f"--print-to-pdf={roh}", "file:///" + h.replace("\\", "/")], check=True, capture_output=True, timeout=100)
    d = fitz.open(roh); n = 0
    for seite in d:
        for v in [v for v in seite.get_links() if "abhaken.invalid" in v.get("uri", "")]:
            w = fitz.Widget(); n += 1; w.field_name = f"habe-{n}"; w.field_type = fitz.PDF_WIDGET_TYPE_CHECKBOX; w.rect = v["from"]; w.field_value = False; w.text_fontsize = 0
            seite.delete_link(v); seite.add_widget(w)
    assert n, "keine Kästchen in " + datei
    d.save(pdf + ".neu", garbage=3, deflate=True); d.close(); os.replace(pdf + ".neu", pdf)
    print(datei, n, "Kästchen,", len(seiten), "Seiten,", os.path.getsize(pdf) // 1024, "KB")

if __name__ == "__main__":
    print("LEGO-Teile:", LEGO, "| Positionen:", len(gesamt))
    for l in range(2): baue(l)
