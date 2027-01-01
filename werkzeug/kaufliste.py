"""Baut die Kaufliste (PDF) und zwei Wunschlisten für BrickLink aus dem Modell.
Aufruf: python kaufliste.py <Ordner mit den Bildern der Anleitung> [turm]   (Unterordner teile/). Braucht BrickLink Studio."""
import collections, json
import anleitung as A
import bilder
from material import KAUF, ELEKTRO, L, MATERIAL, MOTOREN, TURM, WERKZEUG, teil

STUDIO = "C:/Program Files/Studio 2.0/data/"
FARBE = {0: 11, 4: 5, 14: 3, 25: 4, 71: 86, 72: 85, 322: 156}                       # LDraw -> BrickLink
NAME = {11: "Schwarz", 5: "Rot", 3: "Gelb", 4: "Orange", 86: "Hellgrau", 85: "Dunkelgrau", 156: "Azur"}
nummer, kaufbar, gewicht = {"18938": "18938"}, collections.defaultdict(set), {}
for z in open(STUDIO + "StudioPartDefinition2.txt", encoding="utf8", errors="replace"):
    f = z.split("\t")
    if len(f) > 6 and f[2]: nummer.setdefault(f[4].lower().removesuffix(".dat"), f[2])
for x in json.load(open(STUDIO + "elementInfoList.json", encoding="utf8")):
    if x["blColorCode"]: kaufbar[x["blItemNo"]].add(int(x["blColorCode"]))
    gewicht[x["blItemNo"]] = max(gewicht.get(x["blItemNo"], 0), float(x["weight"] or 0))
for x in json.load(open(A.WURZEL + "/werkzeug/bricklink_preise.json", encoding="utf8"))["nicht_im_angebot"]:  # laut Studio vorhanden, bei BrickLink kaum oder gar nicht zu haben
    b, c = x.split("/"); kaufbar[b].discard(int(c))
liste, bild = collections.Counter(), {}; ersatz = set()
for (nr, f), n in A.gesamt.items():
    if nr in A.ELEKTRONIK: continue
    b, c = nummer[nr], FARBE[f]
    if c not in kaufbar[b]:                                                  # diese Farbe gibt es nicht: ausweichen
        c = next(x for x in (86, 85, 11) if x in kaufbar[b]); ersatz.add((b, c))
    liste[b, c] += n; bild.setdefault((b, c), (nr, f))
assert sum(liste.values()) == A.LEGO
egal = collections.Counter()
for (b, _), n in liste.items(): egal[b] += n
def xml(datei, zeilen):
    open(f"{A.WURZEL}/{datei}", "w", encoding="utf8", newline="\n").write("<INVENTORY>\n" + "".join(f"<ITEM><ITEMTYPE>P</ITEMTYPE><ITEMID>{b}</ITEMID>{f'<COLOR>{c}</COLOR>' if c else ''}<MINQTY>{n}</MINQTY></ITEM>\n" for b, c, n in zeilen) + "</INVENTORY>\n")
# Große Posten in Packs von BlueBrixx: BrickLink-Nummer -> (Packs, Steine je Pack, Preis, Farbe, Seite im Shop). Kleine Mengen lohnen dort nicht
BLUE = {"2465": (2, 60, 27.95, "Hellgrau", "900596/brick-1x16-x-60"), "3033": (1, 60, 35.95, "Dunkelgrau", "905028/plate-6x10-x-60"),
        "3001": (1, 120, 23.95, "Hellgrau", "900241/brick-2x4-x-120"), "4282": (1, 60, 19.95, "Hellgrau", "900494/plate-2x16-x-60"),
        "3008": (3, 15, 5.95, "Dunkelgrau", "606061/brick-1x8-x-15"), "3009": (3, 20, 5.95, "Dunkelgrau", "600503/brick-1x6-x-20"),
        "60479": (2, 25, 4.95, "Hellgrau", "602747/plate-1x12-x-25"), "3003": (1, 50, 6.95, "Dunkelgrau", "600168/brick-2x2-x-50")}
if TURM: BLUE = {b: (n, *BLUE[b][1:]) for b, n in {"2465": 1, "3001": 3, "4282": 1, "3008": 2, "3009": 2, "60479": 1}.items()}
rest = collections.Counter(liste)                                           # was nach BlueBrixx noch bei BrickLink fehlt, Grau zuerst ersetzt
for b, (packs, je, *_) in BLUE.items():
    offen = packs * je
    for k in sorted((k for k in liste if k[0] == b), key=lambda k: (k[1] not in (85, 86), k[1])):
        ab = min(offen, rest[k]); rest[k] -= ab; offen -= ab
rest = collections.Counter({k: n for k, n in rest.items() if n}); REST = sum(rest.values()); AUS_BLUE = A.LEGO - REST
restegal = collections.Counter()
for (b, _), n in rest.items(): restegal[b] += n
XML = "bricklink-turm-" if TURM else "bricklink-"
xml(XML + "wie-im-bild.xml", [(b, c, n) for (b, c), n in sorted(rest.items())])
xml(XML + "farbe-egal.xml", [(b, None, n) for b, n in sorted(restegal.items())])
xml(XML + "alles-lego.xml", [(b, None, n) for b, n in sorted(egal.items())])

# LEGO: Mittelpreise aus dem BrickLink-Preisführer (bricklink_preise.json); fehlende Positionen nach Gewicht hochgerechnet
PREIS = json.load(open(A.WURZEL + "/werkzeug/bricklink_preise.json", encoding="utf8"))
def mass(b): return .04 + .12 * gewicht.get(b, 1)
da = {k: PREIS["preise"][f"{k[0]}/{k[1]}"] for k in liste if f"{k[0]}/{k[1]}" in PREIS["preise"]}
def lego(spalte, was):
    s = sum(liste[k] * p[spalte] for k, p in da.items()); m = sum(liste[k] * mass(k[0]) for k in da)
    return sum(n * (da[k][spalte] if k in da else s / m * mass(k[0])) for k, n in was.items())
GEBRAUCHT, NEU, ALLES = lego(3, rest), lego(2, rest), (lego(3, liste), lego(2, liste))
BLAU = sum(p * preis for p, _, preis, *_ in BLUE.values())
VERSAND = (40, 80)                                                          # Schätzung: mehrere BrickLink-Händler, Shops, Zoll
rund = lambda x: int(round(x / 10) * 10)
VON, BIS = rund(KAUF + BLAU + GEBRAUCHT + VERSAND[0]), rund(KAUF + BLAU + NEU + VERSAND[1])
euro = lambda x: f"{x:.2f} €".replace(".", ",")
for sprache in ("de", "en"):                                                # der Gesamtpreis steht auch in der Anleitung
    assert (f"{VON} bis {BIS} €" if sprache == "de" else f"€{VON} to €{BIS}") in A.TXT[sprache]["vorn"][2], ("Preis in " + A.ART + " anpassen", VON, BIS)
def tabelle(zeilen):
    def preis(z): return "vorhanden" if z[4] == "vorhanden" else "–" if not z[5] else euro(z[5]) if z[6] else f"ca. {z[5]} €"
    summe = f'<tr><td colspan="4"><b>Zusammen</b></td><td></td><td><b>ca. {teil(zeilen):.0f} €</b></td></tr>' if teil(zeilen) else ""
    return '<table class="k"><tr><th></th><th></th><th>Menge</th><th>Teil</th><th>Wo</th><th>Preis</th></tr>' + "".join(f'<tr><td>{A.CK}</td><td>{bilder.bild(z[0], 13)}</td><td>{z[1]}</td><td>{z[2][0]}<br><i>{z[2][1]}</i></td><td>{z[4].replace("vorhanden", "–") if z[4] == "vorhanden" else z[4]}</td><td>{preis(z)}</td></tr>' for z in zeilen) + summe + '</table>'
blau = '<table class="k"><tr><th></th><th></th><th>Packs</th><th>Teil</th><th>Gebraucht werden</th><th>Farbe, Artikel</th><th>Preis</th></tr>' + "".join(f'<tr><td>{A.CK}</td><td><img class="klein" src="{A.teilbild(*next(v for k, v in bild.items() if k[0] == b))}" alt=""></td><td>{p} × {je}</td><td>{A.e(A.name(next(v[0] for k, v in bild.items() if k[0] == b), 0))}</td><td>{egal[b]}{f", {egal[b] - p * je} davon über BrickLink" if egal[b] > p * je else ""}</td><td>{f}, {L("https://www.bluebrixx.com/de/prod/" + url + "/", url[:6])}</td><td>{euro(p * preis)}</td></tr>' for b, (p, je, preis, f, url) in BLUE.items()) + f'<tr><td colspan="4"><b>Zusammen</b></td><td></td><td></td><td><b>{euro(BLAU)}</b></td></tr></table>'
TITEL = "LEGO-Sortierturm" if TURM else "LEGO-Sortieranlage"; STAND = "31.12.2026" if TURM else "30.12.2026"; KLEIN = "Stoff, Kleber, Schachteln" if TURM else "Stoff, Ballast, Kleinteile"
REST_ART = "Schrägen, Drehkranz, Zahnräder, Achsen, Pins, Lochsteine, Rundsteine" if TURM else "Drehkränze, Zahnräder, Zahnstange, Achsen, Pins, Lochsteine, Rundsteine"
ZUERST = "<b>Zuerst Servos, Rüttelmotor, MOSFET-Modul und einen Drehkranz kaufen</b> und den Probeaufbau aus der Anleitung (Seite 6) machen, erst danach den Rest bestellen." if TURM else "<b>Zuerst Servos, Scheiben und einen Drehkranz kaufen</b> und den Probeaufbau aus der Anleitung (Seite 6) machen, erst danach die LEGO-Teile bestellen. Häufig sind Scheiben mit 20 mm Durchmesser und 14 mm Lochabstand: Die passen nicht."
gesamt = f"""<table class="g"><tr><th>Was</th><th>Kosten</th></tr><tr><td>Motoren</td><td>ca. {teil(MOTOREN):.0f} €</td></tr><tr><td>Elektronik</td><td>ca. {teil(ELEKTRO):.0f} €</td></tr><tr><td>{KLEIN}</td><td>ca. {teil(MATERIAL):.0f} €</td></tr><tr><td>{AUS_BLUE} normale Steine und Platten von BlueBrixx</td><td>ca. {BLAU:.0f} €</td></tr><tr><td>{REST} LEGO-Teile von BrickLink, gebraucht bis neu</td><td>ca. {rund(GEBRAUCHT)} bis {rund(NEU)} €</td></tr><tr><td>Versand und Zoll, geschätzt</td><td>ca. {VERSAND[0]} bis {VERSAND[1]} €</td></tr><tr><td><b>Alles zusammen</b></td><td><b>ca. {VON} bis {BIS} €</b></td></tr></table>"""
seiten = [f"""<h1>Kaufliste</h1><p>{TITEL}. Preise vom {STAND}. Genaue Preise stammen aus den Shops, „ca.“ ist geschätzt. Rechner (Raspberry Pi mit Netzteil oder PC) und ESP32 sind schon vorhanden und nicht mitgerechnet. Kästchen lassen sich im PDF anklicken: abhaken, was du schon hast, dann speichern.</p>
<h2>Was kostet das Ganze?</h2>{gesamt}<p style="margin-top:3mm">Jeder Stein aus der eigenen Sammlung senkt den Preis.</p>
<h2>1. Motoren</h2>{tabelle(MOTOREN)}<p style="margin-top:3mm">{ZUERST} Alibaba nennt Mindestmengen, die kleine Menge ließ sich aber auswählen. Ob die Kasse sie annimmt, zeigt sich erst dort. Zoll kann dazukommen.</p>""",
f"""<h2>2. Elektronik</h2>{tabelle(ELEKTRO)}""",
f"""<h2>3. {KLEIN}</h2>{tabelle(MATERIAL)}<h2 style="margin-top:7mm">Werkzeug</h2><p>Nicht im Gesamtpreis enthalten.</p>{A.karten(WERKZEUG, 0)}""",
f"""<h2>4. Steine und Platten von BlueBrixx</h2><p>Große Mengen, einfache Formen. Farbe spielt keine Rolle, darum alles in Grau: Farbige Teile der Anleitung werden damit zum Teil grau. Am 30.12.2026 waren alle Packs sofort verfügbar. Der Versand ist in Deutschland ab 99 € frei.</p>{blau}
<h2 style="margin-top:9mm">5. LEGO-Teile von BrickLink</h2><p>Die übrigen {REST} Teile: {REST_ART} und alle Formen in kleiner Menge. BlueBrixx verkauft nur ganze Packs, vier Steine kosten dort schnell 5 €. Den Stein 1×12 gab es dort in Grau gerade nicht.</p><p>Nach dem Preisführer etwa <b>{rund(GEBRAUCHT)} € gebraucht bis {rund(NEU)} € neu</b>, zum Teil hochgerechnet.</p><ol><li>Auf {L("https://www.bricklink.com", "bricklink.com")} anmelden.</li><li>Wanted List öffnen, Upload, Reiter „Upload BrickLink XML format“.</li><li>Inhalt einer Datei einfügen und prüfen lassen.</li><li>Händler suchen, die möglichst viel auf einmal haben. Am besten in der EU, dann fällt kein Zoll an.</li></ol>
<table><tr><th>Datei</th><th>Inhalt</th></tr><tr><td><code>{XML}farbe-egal.xml</code></td><td><b>Empfohlen.</b> Die {REST} Teile ohne Farbvorgabe. Kein Magenta oder kräftiges Pink nehmen, das ist die Bandfarbe.</td></tr><tr><td><code>{XML}wie-im-bild.xml</code></td><td>Die {REST} Teile in den Farben der Anleitung.</td></tr><tr><td><code>{XML}alles-lego.xml</code></td><td>Alle {A.LEGO} Teile, falls du nichts bei BlueBrixx kaufst. Etwa {rund(ALLES[0])} bis {rund(ALLES[1])} €.</td></tr></table>"""]
if TURM: seiten.append(f"""<h2>Häufige Fragen</h2><h3>Welche Farbe bei den Servos?</h3><p>Orange und Grün drehen endlos: für das Band. Der kleine graue fährt auf einen Winkel (270°): für die Drehrutsche. Das Gehäuse muss 40 × 16 × 34 mm groß sein. Ein starker Servo, Metallscheiben und Ballast sind bei diesem Turm nicht nötig.</p><h3>Sind das LEGO-Servos?</h3><p>Nein, sie kommen von Kittenbot. Das Gehäuse passt auf LEGO-Pins, die Achse ist eine LEGO-Kreuzachse. Kein Umbau nötig.</p><h3>Welcher Rüttelmotor?</h3><p>Entscheidend ist das Gewicht an der Achse: groß und nicht mittig befestigt. Der linke Motor aus einem Xbox-360-Controller hat so eines, der rechte ist kleiner. Gerechnet braucht die Rinne rund 90 g·mm Unwucht bei etwa 45 Umdrehungen pro Sekunde. Ob der gekaufte Motor reicht, zeigt erst der Probeaufbau. Darum <b>zuerst Rinne und Motor</b> ausprobieren.</p><h3>Warum rote Schrägen?</h3><p>Die Drehrutsche braucht {sum(n for (b, _), n in liste.items() if b in ("3037", "3038", "3039", "3046"))} Schrägen. In Rot kostet die Schräge 2×4 nur 4 bis 8 Cent, in Orange fast 4 €. Schwarz oder Dunkelgrau gehen auch.</p><h3>Welcher Rechner?</h3><p>Pi 4, Pi 5 oder ein PC mit Linux. Hier zählt Tempo: Das Programm sollte mindestens acht Bilder pro Sekunde auswerten. Darunter landet mehr in der falschen Schachtel. Ein Pi 3 ist dafür wohl zu langsam. Getestet ist der Turm bisher auf keinem davon. Am PC entfallen Pi-Netzteil, Speicherkarte, Pi-Kamera und Kamerakabel, dafür kommt eine USB-Kamera dazu (ca. 20 bis 30 €).</p>""")
else: seiten.append(f"""<h2>Häufige Fragen</h2><h3>Welche Farbe bei den kleinen Servos?</h3><p>Die Farbe zeigt meist die Funktion. Orange und Grün drehen endlos: nur für die Bänder. Der kleine graue fährt auf einen Winkel (270°): für Heben, Handgelenk und Greifer. Das Gehäuse muss 40 × 16 × 34 mm groß sein. Der 2-kg-Servo wird <b>nicht</b> gebraucht, er hat ein anderes Gehäuse und passt nicht.</p>
<h3>Sind das LEGO-Servos?</h3><ul><li><b>Geekservos:</b> von Kittenbot, nicht von LEGO. Das Gehäuse passt auf LEGO-Pins, die Achse ist eine LEGO-Kreuzachse. Kein Umbau nötig.</li><li><b>DS3225:</b> normaler Modellbau-Servo mit viel mehr Kraft. Er sitzt in einer Tasche aus Steinen, verkeilt mit LEGO-Keilen. Die Metallscheibe wird mit dem LEGO-Drehkranz verschraubt.</li><li><b>LEGO-Motoren</b> (Powered Up, Spike) passen nicht: anderer Stecker, andere Steuerung, andere Maße.</li></ul><h3>Warum kippt der Turm nicht?</h3><p>Der Turm steht auf einem breiten Kreuz aus LEGO-Platten, ist in den Bandrahmen eingehängt und trägt unten 700 g Ballast. Holz und Schrauben im Tisch sind nicht nötig. Ein Gegengewicht am Arm wie beim Kran wäre schlechter: Es dreht mit und belastet den Servo zusätzlich.</p>
<h3>Welcher Rechner?</h3><p>Kein neuer nötig: <b>Pi 3, Pi 4 oder ein PC mit Linux</b>. Der Prozessor zählt mehr als der Speicher, die längste Zeit braucht aber der Arm. Das Programm belegt rund 100 MB, 1 GB reicht am Pi, 2 GB am PC. Der Datenträger sollte mindestens 16 GB haben. Der Pi 3 passt mit demselben Kamerakabel, braucht aber ein Netzteil mit Micro-USB. Am PC entfallen Pi-Netzteil, Speicherkarte, Pi-Kamera und Kamerakabel, dafür kommt eine USB-Kamera dazu (ca. 20 bis 30 €). Der Pi Zero 2 W hat nur 512 MB Speicher und braucht andere Kabel. Der erste Pi Zero ist zu langsam. Getestet ist die Anlage bisher auf keinem davon.</p>""")
pos = sorted(rest.items(), key=lambda x: (A.name(bild[x[0]][0], 0), x[0][1]))
for i in range(0, len(pos), 35):
    z = "".join(f'<div>{A.CK}<img src="{A.teilbild(*bild[k])}" alt=""><b>{n}×</b> {A.e(A.name(bild[k][0], 0))}<br>{NAME[k[1]]}{"*" if k in ersatz else ""} · {k[0]}</div>' for k, n in pos[i:i + 35])
    seiten.append(f'<h2>LEGO-Teile von BrickLink{" (Fortsetzung)" if i else ""}</h2><p>Menge, Form, Farbe, BrickLink-Nummer. Stern: In der Farbe aus der Anleitung kaum oder gar nicht zu haben, darum eine andere.</p><div class="teile">{z}</div>')
A.drucken("kaufliste", "Kaufliste-Sortierturm-DE.pdf" if TURM else "Kaufliste-DE.pdf", "Kaufliste " + TITEL, "de", [(s, "") for s in seiten], ".k td{vertical-align:middle;padding:.45mm 1.5mm}.k td:nth-child(3),.k td:last-child{white-space:nowrap}.k i{font-style:normal;color:#565e63;font-size:8pt}.k .bi,.klein{display:block}.klein{width:11mm;height:11mm}.g td{padding:1mm 2mm}h1{font-size:28pt}a{color:#0a56b8}")
print("BlueBrixx", AUS_BLUE, BLAU, "| BrickLink", REST, len(rest), GEBRAUCHT, NEU, "| alles LEGO", ALLES, "| gesamt", VON, BIS, "| Kauf", KAUF)
