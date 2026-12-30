"""Hauptprogramm, läuft auf dem PC (USB-Kamera) und auf dem Raspberry Pi (Pi-Kamera oder USB-Kamera).
  python3 sortieren.py              sortiert (Taster = Start/Pause, Schalter = nach Farbe)
  python3 sortieren.py einrichten   leeren Gurt lernen und Kamera ausrichten
  python3 sortieren.py mitte        alle Gelenke in Mittelstellung (zum Zusammenbau)
  python3 sortieren.py gelenk 1..5  ein Gelenk aus der Mitte kurz bewegen (Drehrichtung prüfen)
  python3 sortieren.py kiste 1..6   Arm über eine Schachtel stellen
  python3 sortieren.py zeigen       ein Foto auswerten, nichts bewegen; Ergebnis in erkannt.jpg
"""
import json, math, pathlib, sys, time
import cv2
import numpy as np
import arm, sehen
from regeln import Regeln

ORT = pathlib.Path(__file__).parent; ABGLEICH = ORT / "abgleich.json"; REGELN = ORT / "regeln.json"
KAMERA_NR = 0                 # nur USB-Kamera: 0 ist die erste. Laptop mit eingebauter Kamera: meist 1

class Leitung:
    """Verbindung zum ESP32: Wegpunkte schicken, auf das Ende der Bewegung warten."""
    def __init__(self, port=None):
        import serial
        from serial.tools import list_ports
        port = port or next((p.device for p in list_ports.comports() if p.vid in (0x10C4, 0x1A86, 0x0403, 0x303A)), None)      # USB-Chips der ESP32-Platinen: CP210x, CH340, FTDI, Espressif
        if not port: sys.exit("ESP32 nicht gefunden: USB-Datenkabel prüfen")
        self.s = serial.Serial(port, 115200, timeout=3); time.sleep(2); self.s.reset_input_buffer()
    def sende(self, text):
        self.s.write((text + "\n").encode()); a = self.s.readline().decode(errors="replace").strip()
        if not a.startswith("ok"): raise RuntimeError(f"ESP32 meldet bei '{text}': {a or 'keine Antwort'}")
        return a
    def taster(self):
        """(Schalter an?, wie oft der Taster gedrückt wurde)"""
        _, farbe, zahl = self.sende("T").split(); return farbe == "1", int(zahl)
    def fahre(self, weg, dt=arm.TAKT):
        for p, k, h, w, a in weg:
            frei = int(self.sende(f"W {p:.2f} {k:.2f} {h * .4:.2f} {w:.2f} {a:.2f} {dt * 1000:.0f}").split()[1])
            while frei < 2: time.sleep(dt); frei = 32 - int(self.sende("?").split()[1])
        while self.sende("?").split()[1] != "0": time.sleep(.02)
    def band(self, zu, sortier, sekunden):
        ende = time.monotonic() + sekunden
        try:
            while (rest := ende - time.monotonic()) > 0: self.sende(f"B {zu} {sortier}"); time.sleep(min(rest, .3))
        finally: self.sende("B 0 0")

class PiKamera:
    def __init__(self):
        from picamera2 import Picamera2
        self.c = Picamera2(); self.c.configure(self.c.create_still_configuration(main={"size": (2304, 1296), "format": "RGB888"}))
        self.c.start(); time.sleep(1.5)
        m = self.c.capture_metadata()     # Belichtung, Weißabgleich und Schärfe festhalten, sonst wandern die Farben
        self.c.set_controls({"AeEnable": False, "AwbEnable": False, "ExposureTime": m["ExposureTime"], "AnalogueGain": m["AnalogueGain"], "ColourGains": m["ColourGains"], "AfMode": 0, "LensPosition": 3.4}); time.sleep(.5)
    def foto(self): return self.c.capture_array()
class UsbKamera:
    def __init__(self, nr=KAMERA_NR):
        linux = sys.platform == "linux"; self.c = c = cv2.VideoCapture(nr, cv2.CAP_V4L2 if linux else cv2.CAP_ANY)
        if not c.isOpened(): sys.exit(f"USB-Kamera {nr} nicht gefunden: Kabel und KAMERA_NR prüfen")
        for was, wert in ((cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG")), (cv2.CAP_PROP_FRAME_WIDTH, 1920), (cv2.CAP_PROP_FRAME_HEIGHT, 1080), (cv2.CAP_PROP_BUFFERSIZE, 1)): c.set(was, wert)
        ende = time.monotonic() + 2
        while time.monotonic() < ende: c.read()                      # einregeln lassen, dann festhalten, sonst wandern Farben und Schärfe
        for name, auto, aus, wert in (("Schärfe", cv2.CAP_PROP_AUTOFOCUS, 0, cv2.CAP_PROP_FOCUS), ("Belichtung", cv2.CAP_PROP_AUTO_EXPOSURE, 1 if linux else .25, cv2.CAP_PROP_EXPOSURE), ("Weißabgleich", cv2.CAP_PROP_AUTO_WB, 0, cv2.CAP_PROP_WB_TEMPERATURE)):
            jetzt = c.get(wert)
            if not c.set(auto, aus): print(f"Achtung: {name} lässt sich an dieser Kamera nicht festhalten")
            c.set(wert, jetzt)
        if self.foto().shape[1] < 1280: sys.exit("USB-Kamera liefert zu kleine Bilder, nötig sind mindestens 1280 × 720")
    def foto(self):
        for _ in range(3): self.c.grab()                             # alte Bilder aus dem Puffer verwerfen, der Arm wäre sonst noch darauf
        ok, bild = self.c.read()
        if not ok: raise RuntimeError("USB-Kamera liefert kein Bild")
        return bild
def Kamera():
    """Pi-Kamera, wenn eine angeschlossen ist, sonst USB-Kamera."""
    try: from picamera2 import Picamera2
    except ImportError: return UsbKamera()
    return PiKamera() if Picamera2.global_camera_info() else UsbKamera()

class Sortierer:
    def __init__(self, leitung, kamera, regeln, ton, H, daten, farbe=lambda: False, melde=print):
        self.l, self.k, self.regeln, self.ton, self.H, self.farbe, self.melde = leitung, kamera, regeln, ton, H, farbe, melde
        self.steht = (1, 20.); self.zahl = {}; self.stand = REGELN.stat().st_mtime_ns; self.einstellen(daten)
    def einstellen(self, daten): self.tempo, self.schritt = daten["band_mm_s"], daten["vorschub_mm"]
    def nachladen(self):
        """Geänderte Regeln übernehmen. Sorten, die schon eine Schachtel haben, behalten sie."""
        if (stand := REGELN.stat().st_mtime_ns) == self.stand: return
        self.stand = stand
        try: daten = json.load(open(REGELN, encoding="utf8")); neu = Regeln(daten)
        except ValueError as f: self.melde(f"Neue Regeln nicht übernommen: {f}"); return
        neu.gelernt = self.regeln.gelernt; self.regeln = neu; self.einstellen(daten); self.melde("Neue Regeln übernommen")
    def blick(self): return sehen.finden(sehen.entzerren(self.k.foto(), self.H), self.ton)
    def runde(self):
        """Band vorrücken, fotografieren, alles Greifbare wegnehmen. Rückgabe: Anzahl gegriffener Teile."""
        self.nachladen(); self.l.band(100, 100, self.schritt / self.tempo); n = 0; fehl = []
        for _ in range(4):                # Nach dem Leeren ein neues Foto: Nachbarn werden erst dann greifbar
            teile, m = self.blick()
            plan = [(t, g) for t in sorted(teile, key=lambda t: -t.laenge * t.breite) if (g := sehen.griff(t, m)) and not any(math.hypot(t.x - x, t.z - z) < 3 for x, z in fehl)]
            if not plan: break
            for t, g in plan:
                ziel, name = self.regeln.kiste(t, self.farbe()); x, z, r, b = g
                weg, _ = arm.greifen((arm.XA + x * 2.5, z * 2.5, r, b), ziel, *self.steht); self.l.fahre(weg); self.steht = (ziel, weg[-1][4])
                self.zahl[ziel] = self.zahl.get(ziel, 0) + 1; n += 1; fehl.append((t.x, t.z)); self.melde(f"{name}: {t.noppen[1]}×{t.noppen[0]} Noppen, {t.farbe} -> Schachtel {ziel}")
        return n

def main(was):
    daten = json.load(open(REGELN, encoding="utf8")); regeln = Regeln(daten)
    if was[:1] == ["mitte"]: Leitung().sende("M"); return
    if was[:1] == ["gelenk"]:
        mitte = [-45., -90., 19., 0., 22.]; aus = mitte[:]; aus[int(was[1]) - 1] += 10; l = Leitung(); l.sende("M"); time.sleep(2); l.fahre([aus], 1); time.sleep(1); l.fahre([mitte], 1); return
    if was[:1] == ["kiste"]: p, k = arm.kiste(int(was[1])); Leitung().fahre([(p, k, arm.OBEN, 0, 20)], 2); return
    kamera = Kamera()
    if was[:1] == ["einrichten"]:
        input("Gurt leer räumen, Arm zur Seite, dann Enter. "); ton = sehen.gurtton(kamera.foto())
        input("Platte 6×16 längs genau unter die Kamera legen, 2 cm dahinter Richtung Bandende einen Stein 2×2. Dann Enter. ")
        H = sehen.kalibrieren(kamera.foto(), ton); json.dump({"ton": ton, "H": H.tolist()}, open(ABGLEICH, "w")); print("Gespeichert. Gurtton", ton); return
    if not ABGLEICH.exists(): sys.exit("Zuerst: python3 sortieren.py einrichten")
    ab = json.load(open(ABGLEICH)); H = np.array(ab["H"])
    if was[:1] == ["zeigen"]:
        eben = sehen.entzerren(kamera.foto(), H); teile, m = sehen.finden(eben, ab["ton"])
        for t in teile:
            g = sehen.griff(t, m); cv2.drawContours(eben, [t.kontur], -1, (0, 200, 0) if g else (0, 0, 255), 2); print(t, "-> greifbar" if g else "-> nicht greifbar")
        cv2.imwrite(str(ORT / "erkannt.jpg"), eben); return
    l = Leitung(); s = Sortierer(l, kamera, regeln, ab["ton"], H, daten, lambda: l.taster()[0])
    p, k = arm.kiste(1); l.fahre([(p, k, arm.OBEN, 0, 20)], 2)        # langsam in die Ausgangslage
    def warte():
        """Auf einen neuen Tastendruck warten, Rückgabe: Zählerstand danach."""
        alt = l.taster()[1]
        while (neu := l.taster()[1]) == alt: time.sleep(.05)
        return neu
    print("Bereit. Taster drücken."); stand = warte(); leer = 0
    while True:
        leer = 0 if s.runde() else leer + 1
        if leer >= 8 or l.taster()[1] != stand:      # nichts mehr da oder Taster gedrückt
            print("Pause. Taster drücken.", s.zahl); stand = warte(); leer = 0
if __name__ == "__main__": main(sys.argv[1:])
