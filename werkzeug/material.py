"""Alle Kaufteile außer LEGO, eine Liste für Kaufliste und Anleitung.
Zeile: Bild, Menge, (Name, Hinweis) deutsch, (Name, Hinweis) englisch, Quelle, Preis der Zeile, geprüft?  Ungeprüfte Preise sind grobe Schätzungen."""
def L(url, text): return f'<a href="{url}">{text}</a>'
ALI, BABA, BERRY = "https://de.aliexpress.com/item/", "https://www.alibaba.com/product-detail/", "https://www.berrybase.de/"
E, B, DA = "Elektronikhandel", "Baumarkt", "vorhanden"
MOTOREN = [
    ("ds3225", 2, ("Servo DS3225, <b>270°</b>, 25 kg", "Schulter, Ellbogen. Paket „2pcs 270“ wählen, nicht 180°"), ("Servo DS3225, <b>270°</b>, 25 kg", "shoulder, elbow. Not the 180° version"), L(ALI + "1005005073143851.html", "AliExpress"), 36.99, True),
    ("scheibe", 2, ("Runde Metallscheibe 25T, etwa 25 mm", "Löcher M3 mit <b>16 bis 16,5 mm</b> Abstand, mit Schrauben. Der Hebel aus dem Servopaket passt nicht"), ("Round metal disc 25T, about 25 mm", "M3 holes <b>16 to 16.5 mm</b> apart, with screws. The lever in the servo pack does not fit"), "Modellbau, Suche: „Servohorn rund 25T Alu“", 21, False),
    ("geek_grau", 3, ("Geekservo klein, <b>270°</b>, grau", "Heben, Handgelenk, Greifer. 40 × 16 × 34 mm, nicht der 2-kg-Servo. 4 kaufen, 1 Ersatz"), ("Small Geekservo, <b>270°</b>, grey", "lift, wrist, grip. 40 × 16 × 34 mm, not the 2 kg servo. Buy 4, 1 spare"), L(BABA + "Grey-Geekservo-9g-Servo-270-Degree_1601948001590.html", "Alibaba"), 11.96, True),
    ("geek_dauer", 2, ("Geekservo klein, <b>Dauerlauf 360°</b>", "zwei Bänder. Orange oder grün. Satz mit 4 Stück, 2 Ersatz"), ("Small Geekservo, <b>continuous 360°</b>", "two belts. Orange or green. Set of 4, 2 spare"), L(BABA + "Geekservo-360-Degree-Continuous-Rotation-Programmable_62432642664.html", "Alibaba"), 13.29, True)]
ELEKTRO = [
    ("pi", 1, ("Raspberry Pi 4", "rechnet und erkennt die Teile"), ("Raspberry Pi 4", "recognises the parts"), DA, 0, True),
    ("pinetz", 1, ("Netzteil für den Pi, USB-C", "5 V / 3 A, eigenes Netzteil nur für den Pi"), ("USB-C supply for the Pi", "5 V / 3 A, only for the Pi"), DA, 0, True),
    ("sd", 1, ("microSD-Karte, ab 16 GB", "für Raspberry Pi OS. Falls keine da ist"), ("microSD card, 16 GB or more", "for Raspberry Pi OS, if you have none"), E, 10, False),
    ("esp32", 1, ("ESP32 DevKit (WROOM)", "steuert die sieben Servos"), ("ESP32 DevKit (WROOM)", "drives the seven servos"), DA, 0, True),
    ("kamera", 1, ("Raspberry Pi Camera Module 3", "normal, nicht „Wide“"), ("Raspberry Pi Camera Module 3", "standard, not “Wide”"), L("https://shop.technik-lpe.de/kameras-displays/2215-raspberry-pi-camera-module-3-12mp-5056561803241.html", "Technik-LPE"), 28.90, True),
    ("kamkabel", 1, ("Kamerakabel 50 cm, <b>15-polig auf 15-polig</b>", "für den Pi 4. Ein Pi 5 braucht „Standard – Mini“"), ("Camera cable 50 cm, <b>15 to 15 pins</b>", "for the Pi 4. A Pi 5 needs “Standard – Mini”"), L(BERRY + "flexkabel-fuer-raspberry-pi-kameramodul-display", "BerryBase") + ", Länge 0,50 m", 3, False),
    ("usbkabel", 1, ("USB-Datenkabel", "vom Pi zum ESP32. Stecker passend zum ESP32"), ("USB data cable", "from the Pi to the ESP32. Plug to match the ESP32"), "vorhanden?", 5, False),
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
    ("jumper", 20, ("Jumperkabel, 20 cm, gemischt", "Signale zum ESP32, Schalter und Taster zum Pi"), ("Jumper wires, 20 cm, mixed", "signals to the ESP32, switch and button to the Pi"), E, 4, False),
    ("litze", "je 2 m", ("Litze rot und schwarz", "1,5 mm² für die Hauptleitung, 0,75 mm² zu den starken Servos"), ("Stranded wire, red and black", "2 m each: 1.5 mm² main wires, 0.75 mm² to the strong servos"), B + ", " + E, 10, False)]
MATERIAL = [
    ("platte", 1, ("Holzplatte 90 × 90 cm", "Grundbrett"), ("Wooden board 90 × 90 cm", "base board"), B + ", Zuschnitt", 18, False),
    ("leiste", 8, ("Holzleisten, 32 mm breit", "Keile für die Servos: 4× 40 und 2× 20 mm lang, 6 mm dick; 2× 20 mm lang, 2 mm dick"), ("Wood strips, 32 mm wide", "wedges for the servos: 4× 40 and 2× 20 mm long, 6 mm thick; 2× 20 mm long, 2 mm thick"), B, 5, False),
    ("m3", 4, ("Schraube M3 × 35", "Drehkränze an die Metallscheiben"), ("Screw M3 × 35", "turntables to the metal discs"), B, 3, False),
    ("holzschraube", 4, ("Holzschraube mit Unterlegscheibe", "Turmfuß auf das Grundbrett"), ("Wood screw with washer", "tower foot to the base board"), B, 2, False),
    ("stoff", 1, ("Glatter Stoff, <b>Magenta</b>, 1 mm", "mindestens 85 × 50 cm. Zwei Gurte: 236 × 780 und 236 × 790 mm"), ("Smooth fabric, <b>magenta</b>, 1 mm", "at least 85 × 50 cm. Two belts: 236 × 780 and 236 × 790 mm"), "Stoffladen", 15, False),
    ("silikon", 2, ("Silikon- oder Gummistreifen", "Lippen am Greifer: 16 × 17 mm, 2 mm dick"), ("Silicone or rubber strip", "lips of the gripper: 16 × 17 mm, 2 mm thick"), B + ", Bastelladen", 4, False),
    ("kiste", 6, ("Schachtel 180 × 100 mm, 75 mm hoch", "offen, für die Sorten"), ("Box 180 × 100 mm, 75 mm high", "open, for the sorted parts"), "Karton, selbst zuschneiden", 0, False),
    ("kiste7", 1, ("Schachtel 250 × 100 mm, <b>75 mm hoch</b>", "am Bandende, nicht höher"), ("Box 250 × 100 mm, <b>75 mm high</b>", "at the end of the belt, no higher"), "Karton, selbst zuschneiden", 0, False),
    ("gewebeband", 1, ("Gewebeband", "Walzen straff umwickeln"), ("Cloth tape", "wrap the rollers tightly"), B, 4, False),
    ("doppelband", 1, ("Doppelseitiges Klebeband, stark", "Kamera, Platinen, Schachteln"), ("Strong double-sided tape", "camera, boards, boxes"), B, 4, False),
    ("kleber", 1, ("Textilkleber", "Gurte und Gummilippen. Muss auf Silikon halten, sonst Silikonkleber"), ("Fabric glue", "belts and rubber lips. Must stick to silicone, otherwise use silicone glue"), B + ", Bastelladen", 5, False)]
WERKZEUG = [
    ("dreher", 1, ("Schraubendreher", "klein für Klemmen und M3, groß für Holzschrauben"), ("Screwdrivers", "small for terminals and M3, large for wood screws"), DA + "?", 0, False),
    ("zange", 1, ("Abisolierzange", "Kabelenden freilegen"), ("Wire stripper", "strip the wire ends"), DA + "?", 0, False),
    ("saege", 1, ("Kleine Säge, Schleifpapier", "Holzkeile zuschneiden"), ("Small saw, sandpaper", "cut the wooden wedges"), DA + "?", 0, False),
    ("bohrer", 1, ("Bohrer", "Löcher für den Turmfuß und die Dose"), ("Drill", "holes for the tower foot and the plastic box"), DA + "?", 0, False),
    ("multimeter", 1, ("Multimeter", "vor dem ersten Einschalten 5 V und Plus / Minus prüfen"), ("Multimeter", "check 5 V and polarity before the first start"), DA + "?", 0, False),
    ("schere", 1, ("Schere oder Cutter", "Stoff, Gummi, Karton"), ("Scissors or cutter", "fabric, rubber, cardboard"), DA + "?", 0, False),
    ("lineal", 1, ("Lineal, Winkel, Stift", "Gurte müssen rechtwinklig sein"), ("Ruler, set square, pen", "belts must be square"), DA + "?", 0, False),
    ("pc", 1, ("Computer mit USB", "Programm auf ESP32 und Speicherkarte bringen"), ("Computer with USB", "loads the ESP32 and the memory card"), DA, 0, False)]
def teil(liste): return sum(z[5] for z in liste)
KAUF = teil(MOTOREN) + teil(ELEKTRO) + teil(MATERIAL)
