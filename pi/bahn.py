"""Steuerlogik des Sortierturms: Es darf immer nur ein Teil fallen, und erst, wenn die Drehrutsche richtig steht. Reine Rechnung ohne Hardware.
Dieselbe Klasse läuft im Hauptprogramm (turm_sortieren.py) und in der Physikprüfung (werkzeug/turm_simulation.py).
Längen in mm entlang Band 2, Nullpunkt wie im Modell (werkzeug/turm.py, dort 1 LDU = 0,4 mm)."""
import collections, math
from dataclasses import dataclass

KIPP = 184.                                           # liegt die Mitte eines Teils weiter vorn, kippt es vom Band
RUECKLAUF = 6                                         # diese Schachtel kommt wieder in den Trichter
WINKEL = [27., 81., 131., -131., -81., -27.]          # Stellung der Rutsche für Schachtel 1 bis 6 in Grad, 0 = Laufrichtung der Bänder. Schachtel 3 und 4 stehen bei 135°, der Servo behält so 4° Reserve
TAKT = .06                                            # Sekunden von Foto zu Foto, Startwert. Danach zählt, was der Rechner wirklich schafft
BESCHL, TEMPO = 1000., 360.                           # Drehrutsche: Grad/s² und Grad/s, gleich wie in firmware/lego_sortierturm/rutsche.h

def schwenkzeit(grad):
    """So lange braucht die Rutsche für diesen Weg, ohne Rampe zu verletzen."""
    grad = abs(grad); return 2 * math.sqrt(grad / BESCHL) if grad < TEMPO ** 2 / BESCHL else grad / TEMPO + TEMPO / BESCHL

@dataclass
class Spur:
    """Ein Teil auf Band 2. s0, s1 = Hinter- und Vorderkante zur Zeit t."""
    s0: float; s1: float; stimmen: collections.Counter; ziel: int = 0; blind: int = 0
    def wahl(self): return self.ziel or (self.stimmen.most_common(1)[0][0] if self.stimmen else RUECKLAUF)
    def mitte(self): return (self.s0 + self.s1) / 2

class Bahn:
    def __init__(self, v2=150., eng=8., fall=.55, ruhe=.12, voll=3):
        self.v2, self.eng, self.fall, self.ruhe, self.voll = v2, eng, fall, ruhe, voll      # eng: kleinster Abstand zweier Mitten; fall: so lange fällt und rutscht ein Teil bis in die Schachtel
        self.spuren = []; self.zahl = collections.Counter(); self.zuletzt = 0.; self.takte = collections.deque([(-1e9, False)], 400); self.t = self.knapp = None; self.takt = TAKT
        self.sperre = -1e9; self.ort = RUECKLAUF; self.steht = -1e9                         # Rutsche: bis wann gesperrt, wohin gestellt, ab wann sie dort ruhig steht
    def fuhr(self, a, b):
        """So viele Sekunden lief Band 2 zwischen a und b."""
        summe = 0.; ende = b
        for t, an in reversed(self.takte):
            if t < ende:
                if an: summe += ende - max(t, a)
                ende = max(t, a)
            if t <= a: break
        return summe
    def sicht(self, t, teile):
        """Ein ausgewertetes Foto von der Zeit t. teile: [(hinten, vorn, Schachtel)] auf Band 2, Schachtel 0 = liegt noch halb unter Band 1."""
        if self.t is not None and t - self.t < 1: self.takt = max(t - self.t, .8 * self.takt + .2 * (t - self.t))
        weg = self.v2 * self.fuhr(self.t, t) if self.t is not None else 0.; self.t = t; offen = list(self.spuren)
        for s in offen: s.s0 += weg; s.s1 += weg
        if teile: self.zuletzt = t
        for s0, s1, k in sorted(teile, reverse=True):
            nah = [s for s in offen if abs(s.s0 - s0) < 20]; s = min(nah, key=lambda s: abs(s.s0 - s0) + (8 if k and s.stimmen and k != s.wahl() else 0), default=None)      # gleiche Sorte bevorzugt, sonst tauschen zwei Teile nebeneinander ihre Spuren
            if s: offen.remove(s)
            else: s = Spur(s0, s1, collections.Counter()); self.spuren.append(s)
            s.s1 = s1 if s1 < KIPP - 4 else max(s1, s0 + s.s1 - s.s0); s.s0 = s0; s.blind = 0; s.stimmen.update([k] if k else [])      # vorn über der Kante sieht die Kamera das Teil nicht mehr ganz
        for s in offen:                                                              # nicht wiedergefunden: gefallen oder verschwunden
            s.blind += 1
            if s.mitte() > KIPP - 12: self.spuren.remove(s); self.zahl[self.ort] += 1; self.sperre = t + self.fall
            elif s.blind > 3: self.spuren.remove(s)
        self.spuren.sort(key=Spur.mitte, reverse=True)
        for a, b in zip(self.spuren, self.spuren[1:]):                               # fallen zu dicht hintereinander: beide in den Rücklauf
            if a.mitte() - b.mitte() < self.eng and a.wahl() != b.wahl(): a.ziel = b.ziel = RUECKLAUF
    def stelle(self, t):
        """Was jetzt gelten soll: (Band 1 an?, Band 2 an?, Schachtel vor der Rutsche)."""
        an2 = True
        if self.spuren:
            s = self.spuren[0]
            if t >= self.sperre and s.wahl() != self.ort:
                self.steht = max(t, self.steht) + schwenkzeit(WINKEL[s.wahl() - 1] - WINKEL[self.ort - 1]) + self.ruhe; self.ort = s.wahl()
            fertig = max(self.steht, self.sperre + (0 if s.wahl() == self.ort else 1))
            weg = self.v2 * self.fuhr(self.t, t); an2 = t >= fertig or (KIPP - 12 - s.mitte() - weg) / self.v2 > fertig - t
            if an2 and len(self.spuren) > 1 and (u := self.spuren[1]).wahl() != s.wahl() and u.mitte() + weg + self.v2 * self.takt > KIPP - 6:      # erst sehen, dass das vordere Teil gefallen ist
                if self.knapp is None: self.knapp = t
                if t - self.knapp > .5: s.ziel = u.ziel = RUECKLAUF; self.knapp = None      # es hängt am nächsten fest
                an2 = False
            elif an2: self.knapp = None
        if an2 != self.takte[-1][1]: self.takte.append((t, an2))
        return an2 and len(self.spuren) < self.voll, an2, self.ort
