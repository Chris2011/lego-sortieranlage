"""Alle Kaufteile außer LEGO, eine Liste für Kaufliste und Anleitung.
Zeile: Bild, Menge, (Name, Hinweis) deutsch, (Name, Hinweis) englisch, Quelle, Preis der Zeile, geprüft?  Ungeprüfte Preise sind grobe Schätzungen."""
import sys
TURM = "turm" in sys.argv[1:]                          # Sortierturm statt Anlage mit Arm
def L(url, text): return f'<a href="{url}">{text}</a>'
ALI, BABA, BERRY = "https://de.aliexpress.com/item/", "https://www.alibaba.com/product-detail/", "https://www.berrybase.de/"
E, B, DA = "Elektronikhandel", "Baumarkt", "vorhanden"
MOTOREN = [
    ("ds3225", 2, ("Servo DS3225, <b>270°</b>, 25 kg", "Schulter, Ellbogen. Paket „2pcs 270“ wählen, nicht 180°"), ("Servo DS3225, <b>270°</b>, 25 kg", "shoulder, elbow. Not the 180° version"), L(ALI + "1005005073143851.html", "AliExpress"), 36.99, True),
    ("scheibe", 2, ("Runde Metallscheibe 25T, etwa 25 mm", "Löcher M3 mit <b>16 bis 16,5 mm</b> Abstand, mit Schrauben. Der Hebel aus dem Servopaket passt nicht"), ("Round metal disc 25T, about 25 mm", "M3 holes <b>16 to 16.5 mm</b> apart, with screws. The lever in the servo pack does not fit"), "Modellbau, Suche: „Servohorn rund 25T Alu“", 21, False),
    ("geek_grau", 3, ("Geekservo klein, <b>270°</b>, grau", "Heben, Handgelenk, Greifer. 40 × 16 × 34 mm, nicht der 2-kg-Servo. 4 kaufen, 1 Ersatz"), ("Small Geekservo, <b>270°</b>, grey", "lift, wrist, grip. 40 × 16 × 34 mm, not the 2 kg servo. Buy 4, 1 spare"), L(BABA + "Grey-Geekservo-9g-Servo-270-Degree_1601948001590.html", "Alibaba"), 11.96, True),
    ("geek_dauer", 2, ("Geekservo klein, <b>Dauerlauf 360°</b>", "zwei Bänder. Orange oder grün. Satz mit 4 Stück, 2 Ersatz"), ("Small Geekservo, <b>continuous 360°</b>", "two belts. Orange or green. Set of 4, 2 spare"), L(BABA + "Geekservo-360-Degree-Continuous-Rotation-Programmable_62432642664.html", "Alibaba"), 13.29, True)]
ELEKTRO = [
    ("pi", 1, ("Raspberry Pi 4 <b>oder</b> PC mit Linux", "auch Pi 3, alter Laptop oder Mini-PC"), ("Raspberry Pi 4 <b>or</b> PC with Linux", "also Pi 3, old laptop or mini PC"), DA, 0, True),
    ("pinetz", 1, ("Netzteil für den Pi, USB-C", "nur mit Pi 4. 5 V / 3 A, eigenes Netzteil"), ("USB-C supply for the Pi", "Pi 4 only. 5 V / 3 A, separate supply"), DA, 0, True),
    ("sd", 1, ("microSD-Karte, ab 16 GB", "nur mit Pi, für Raspberry Pi OS"), ("microSD card, 16 GB or more", "Pi only, for Raspberry Pi OS"), E, 10, False),
    ("esp32", 1, ("ESP32 DevKit (WROOM)", "steuert die sieben Servos"), ("ESP32 DevKit (WROOM)", "drives the seven servos"), DA, 0, True),
    ("kamera", 1, ("Raspberry Pi Camera Module 3", "nicht „Wide“. Am PC: USB-Kamera 1080p, Schärfe fest einstellbar"), ("Raspberry Pi Camera Module 3", "not “Wide”. With a PC: USB camera 1080p, lockable focus"), L("https://shop.technik-lpe.de/kameras-displays/2215-raspberry-pi-camera-module-3-12mp-5056561803241.html", "Technik-LPE"), 28.90, True),
    ("kamkabel", 1, ("Kamerakabel 50 cm, <b>15-polig auf 15-polig</b>", "nur mit Pi-Kamera, für Pi 3 und 4. Ein Pi 5 braucht „Standard – Mini“"), ("Camera cable 50 cm, <b>15 to 15 pins</b>", "Pi camera only, for Pi 3 and 4. A Pi 5 needs “Standard – Mini”"), L(BERRY + "flexkabel-fuer-raspberry-pi-kameramodul-display", "BerryBase") + ", Länge 0,50 m", 3, False),
    ("usbkabel", 1, ("USB-Datenkabel", "vom Rechner zum ESP32. Stecker passend zum ESP32"), ("USB data cable", "from the computer to the ESP32. Plug to match the ESP32"), "vorhanden?", 5, False),
    ("netzteil", 1, ("Tischnetzteil 5 V / 10 A, geschlossen", "Stecker 5,5 × <b>2,5</b> mm. Kein offenes Einbaunetzteil"), ("Enclosed desktop supply 5 V / 10 A", "plug 5.5 × <b>2.5</b> mm. Not an open-frame supply"), L("https://www.mediamarkt.de/de/product/_leicke-ull-netzteil-50w-5v-10a-b%C3%BCro-96232737.html", "Leicke über MediaMarkt"), 29.99, True),
    ("leiste_strom", 1, ("Steckdosenleiste mit Schalter", "schaltet im Notfall alles sofort aus"), ("Power strip with switch", "cuts all power at once in an emergency"), "Baumarkt", 8, False),
    ("buchse", 1, ("Buchse 5,5 × 2,5 mm, Schraubklemmen", "<b>für 10 A zugelassen</b>, viele können nur 5 A"), ("Socket 5.5 × 2.5 mm, screw terminals", "<b>rated for 10 A</b>, many only take 5 A"), E, 4, False),
    ("sicherung", 1, ("Sicherungshalter mit Sicherung 10 A", "direkt hinter die Buchse, in Plus"), ("Fuse holder with 10 A fuse", "right after the socket, in the plus wire"), E + ", Kfz", 5, False),
    ("elko", 1, ("Elko 2200 µF, ab 10 V", "zwischen +5 V und GND. Streifen ist Minus"), ("Capacitor 2200 µF, 10 V or more", "between +5 V and GND. Stripe is minus"), E, 1, False),
    ("verteiler", 1, ("Verteiler mit Schraubklemmen, ab 10 A", "je 12 Anschlüsse für +5 V und GND"), ("Screw terminal block, 10 A or more", "12 terminals each for +5 V and GND"), E, 6, False),
    ("led", 1, ("LED-Leiste weiß, 5 V, etwa 8 cm", "mit Kabel, möglichst mit Streuscheibe"), ("White LED bar, 5 V, about 8 cm", "with cable, ideally with a diffuser"), E, 5, False),
    ("schalter", 1, ("Kippschalter", "Farbe an / aus"), ("Toggle switch", "colour on / off"), E, 2, False),
    ("taster", 1, ("Taster", "Start / Pause"), ("Push button", "start / pause"), E, 2, False),
    ("dose", 1, ("Kleine Kunststoffdose", "Gehäuse für Schalter und Taster"), ("Small plastic box", "housing for switch and button"), E, 3, False),
    ("verlaengerung", 6, ("Servo-Verlängerung 30 bis 60 cm", "3-polig"), ("Servo extension lead 30 to 60 cm", "3 pins"), "Modellbau", 9, False),
    ("jumper", 20, ("Jumperkabel, 20 cm, gemischt", "Signale und Schalter zum ESP32"), ("Jumper wires, 20 cm, mixed", "signals and switches to the ESP32"), E, 4, False),
    ("litze", "je 2 m", ("Litze rot und schwarz", "1,5 mm² für die Hauptleitung, 0,75 mm² zu den starken Servos"), ("Stranded wire, red and black", "2 m each: 1.5 mm² main wires, 0.75 mm² to the strong servos"), B + ", " + E, 10, False)]
MATERIAL = [
    ("ballast", 1, ("Ballast, <b>700 g Metall</b> im Beutel", "Gegengewicht unten im Turm. Schrauben, Muttern oder Kleingeld. Sand ist zu leicht"), ("Ballast, <b>700 g of metal</b> in a bag", "counterweight at the bottom of the tower. Screws, nuts or coins. Sand is too light"), B + ", vorhanden?", 5, False),
    ("m3", 4, ("Schraube M3 × 35", "Drehkränze an die Metallscheiben"), ("Screw M3 × 35", "turntables to the metal discs"), B, 3, False),
    ("stoff", 1, ("Glatter Stoff, <b>Magenta</b>, 1 mm", "mindestens 85 × 50 cm. Zwei Gurte: 236 × 780 und 236 × 790 mm"), ("Smooth fabric, <b>magenta</b>, 1 mm", "at least 85 × 50 cm. Two belts: 236 × 780 and 236 × 790 mm"), "Stoffladen", 15, False),
    ("silikon", 2, ("Silikon- oder Gummistreifen", "Lippen am Greifer: 16 × 17 mm, 2 mm dick"), ("Silicone or rubber strip", "lips of the gripper: 16 × 17 mm, 2 mm thick"), B + ", Bastelladen", 4, False),
    ("kiste", 6, ("Schachtel 180 × 100 mm, 75 mm hoch", "offen, für die Sorten"), ("Box 180 × 100 mm, 75 mm high", "open, for the sorted parts"), "Karton, selbst zuschneiden", 0, False),
    ("kiste7", 1, ("Schachtel 250 × 100 mm, <b>75 mm hoch</b>", "am Bandende, nicht höher"), ("Box 250 × 100 mm, <b>75 mm high</b>", "at the end of the belt, no higher"), "Karton, selbst zuschneiden", 0, False),
    ("gewebeband", 1, ("Gewebeband", "Walzen straff umwickeln, eine Lage auf die starken Servos"), ("Cloth tape", "wrap the rollers tightly, one layer on the strong servos"), B, 4, False),
    ("doppelband", 1, ("Doppelseitiges Klebeband, stark", "Kamera, Platinen und Schachteln auf den Tisch"), ("Strong double-sided tape", "camera, boards and boxes to the table"), B, 4, False),
    ("kleber", 1, ("Textilkleber", "Gurte und Gummilippen. Muss auf Silikon halten, sonst Silikonkleber"), ("Fabric glue", "belts and rubber lips. Must stick to silicone, otherwise use silicone glue"), B + ", Bastelladen", 5, False)]
WERKZEUG = [
    ("dreher", 1, ("Schraubendreher", "klein, für Klemmen und M3"), ("Screwdrivers", "small, for terminals and M3"), DA + "?", 0, False),
    ("zange", 1, ("Abisolierzange", "Kabelenden freilegen"), ("Wire stripper", "strip the wire ends"), DA + "?", 0, False),
    ("bohrer", 1, ("Bohrer", "Löcher für Schalter und Taster in die Dose"), ("Drill", "holes for switch and button in the plastic box"), DA + "?", 0, False),
    ("multimeter", 1, ("Multimeter", "vor dem ersten Einschalten 5 V und Plus / Minus prüfen"), ("Multimeter", "check 5 V and polarity before the first start"), DA + "?", 0, False),
    ("schere", 1, ("Schere oder Cutter", "Stoff, Gummi, Karton"), ("Scissors or cutter", "fabric, rubber, cardboard"), DA + "?", 0, False),
    ("lineal", 1, ("Lineal, Winkel, Stift", "Gurte müssen rechtwinklig sein"), ("Ruler, set square, pen", "belts must be square"), DA + "?", 0, False),
    ("pc", 1, ("Computer mit USB", "Programm auf ESP32 und Speicherkarte bringen"), ("Computer with USB", "loads the ESP32 and the memory card"), DA, 0, False)]
if TURM:                                               # nur, was anders ist: 2 statt 7 Servos und ein Rüttelmotor, kein Ballast, kleineres Netzteil
    alt = {z[0]: z for z in MOTOREN + ELEKTRO + MATERIAL}
    neu = {"pi": ("pi", 1, ("Raspberry Pi 4 <b>oder</b> PC mit Linux", "auch Pi 5, Laptop oder Mini-PC. Ein Pi 3 ist hier wohl zu langsam"), ("Raspberry Pi 4 <b>or</b> PC with Linux", "also Pi 5, laptop or mini PC. A Pi 3 is probably too slow here"), DA, 0, True),
        "esp32": ("esp32", 1, ("ESP32 DevKit (WROOM)", "steuert zwei Servos und den Rüttelmotor"), ("ESP32 DevKit (WROOM)", "drives two servos and the vibration motor"), DA, 0, True),
        "kamkabel": ("kamkabel150", 1, ("Kamerakabel <b>150 cm</b>, 15-polig auf 15-polig", "nur mit Pi-Kamera, für Pi 3 und 4. Ein Pi 5 braucht „Standard – Mini“"), ("Camera cable <b>150 cm</b>, 15 to 15 pins", "Pi camera only, for Pi 3 and 4. A Pi 5 needs “Standard – Mini”"), "BerryBase, " + E, 6, False),
        "netzteil": ("netzteil4", 1, ("Tischnetzteil 5 V / 4 A, geschlossen", "Stecker 5,5 × 2,1 oder 2,5 mm, mit Schutz gegen Überlast und Kurzschluss"), ("Enclosed desktop supply 5 V / 4 A", "plug 5.5 × 2.1 or 2.5 mm, with overload and short-circuit protection"), E, 15, False),
        "buchse": ("buchse", 1, ("Buchse mit Schraubklemmen", "Größe passend zum Stecker des Netzteils, ab 4 A"), ("Socket with screw terminals", "size to match the plug of the supply, 4 A or more"), E, 3, False),
        "verteiler": ("verteiler", 1, ("Verteiler mit Schraubklemmen, ab 5 A", "je 6 Anschlüsse für +5 V und GND"), ("Screw terminal block, 5 A or more", "6 terminals each for +5 V and GND"), E, 5, False),
        "verlaengerung": ("verlaengerung", 2, ("Servo-Verlängerung 60 cm", "3-polig"), ("Servo extension lead 60 cm", "3 pins"), "Modellbau", 4, False),
        "litze": ("litze", "je 2 m", ("Litze rot und schwarz, 0,75 mm²", "Hauptleitung, Rüttelmotor und LED-Leiste oben am Mast"), ("Stranded wire, red and black, 0.75 mm²", "2 m each: main wires, vibration motor and the LED bar on the mast"), B + ", " + E, 6, False)}
    MOTOREN = [("geek_grau", 1, ("Geekservo klein, <b>270°</b>, grau", "Drehrutsche. 40 × 16 × 34 mm, nicht der 2-kg-Servo. 2 kaufen, 1 Ersatz"), ("Small Geekservo, <b>270°</b>, grey", "rotating chute. 40 × 16 × 34 mm, not the 2 kg servo. Buy 2, 1 spare"), alt["geek_grau"][4], 6, False),
        ("geek_dauer", 1, ("Geekservo klein, <b>Dauerlauf 360°</b>", "Band. Orange oder grün. Satz mit 4 Stück, 3 Ersatz"), ("Small Geekservo, <b>continuous 360°</b>", "belt. Orange or green. Set of 4, 3 spare"), *alt["geek_dauer"][4:]),
        ("ruettler", 1, ("Rüttelmotor mit <b>großem</b> Gewicht, 3 bis 6 V", "der linke aus einem Xbox-360-Controller, auch gebraucht. Winzige Handy-Motoren sind zu schwach"), ("Vibration motor with a <b>large</b> weight, 3 to 6 V", "the left one from an Xbox 360 controller, used is fine. Tiny phone motors are too weak"), "eBay, Suche: „Xbox 360 Controller Rumble Motor“", 5, False),
        ("mosfet", 1, ("MOSFET-Modul D4184, 5 bis 36 V", "schaltet den Rüttelmotor. Muss mit <b>3,3 V</b> Signal arbeiten"), ("MOSFET module D4184, 5 to 36 V", "switches the vibration motor. Must work with a <b>3.3 V</b> signal"), E + ", eBay", 5, False)]
    ELEKTRO = [neu.get(z[0], z) for z in ELEKTRO if z[0] != "sicherung"] + [
        ("diode", 1, ("Diode 1N5819", "direkt an den Rüttelmotor, Strich an Plus"), ("Diode 1N5819", "right at the vibration motor, stripe to plus"), E, 1, False)]
    MATERIAL = [("stoff", 1, ("Glatter Stoff, <b>Magenta</b>, 1 mm", "mindestens 85 × 25 cm. Ein Gurt: 236 × 780 mm"), ("Smooth fabric, <b>magenta</b>, 1 mm", "at least 85 × 25 cm. One belt: 236 × 780 mm"), "Stoffladen", 10, False),
        ("folie", 1, ("Glatte Klebefolie, <b>kräftiges Magenta</b>, matt", "34 × 12 cm, für die Rüttelrinne. Glänzende spiegelt das Licht"), ("Smooth adhesive film, <b>strong magenta</b>, matt", "34 × 12 cm, for the vibrating trough. Glossy film reflects the light"), B + ", Bastelladen", 5, False),
        ("moosgummi", 4, ("Moosgummi 16 × 16 mm, <b>10 mm dick</b>", "weiche Füße der Rinne, aus einer Platte schneiden"), ("Foam rubber 16 × 16 mm, <b>10 mm thick</b>", "soft feet of the trough, cut from a sheet"), B + ", Bastelladen", 3, False),
        ("kabelbinder", 10, ("Kabelbinder, dünn, 20 cm", "2 halten den Rüttelmotor, der Rest die Kabel"), ("Thin cable ties, 20 cm", "2 hold the vibration motor, the rest the cables"), B, 2, False),
        ("kiste", 6, ("Schachtel 128 × 100 mm, <b>50 mm hoch</b>", "offen, nicht höher. 5 Sorten und Rücklauf"), ("Box 128 × 100 mm, <b>50 mm high</b>", "open, no higher. 5 categories and returns"), "Karton, selbst zuschneiden", 0, False),
        ("gewebeband", 1, ("Gewebeband", "Walzen straff umwickeln"), ("Cloth tape", "wrap the rollers tightly"), B, 4, False),
        ("doppelband", 1, ("Doppelseitiges Klebeband, stark", "Kamera, Rüttelmotor, Moosgummi, Platinen, Schachteln"), ("Strong double-sided tape", "camera, vibration motor, foam rubber, boards, boxes"), B, 4, False),
        ("kleber", 1, ("Textilkleber", "Gurt stumpf verkleben"), ("Fabric glue", "butt-join the belt"), B + ", Bastelladen", 5, False)]
def teil(liste): return sum(z[5] for z in liste)
KAUF = teil(MOTOREN) + teil(ELEKTRO) + teil(MATERIAL)
