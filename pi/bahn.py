"""Steuerlogik des Sortierturms: Es darf immer nur ein Teil fallen, und erst, wenn die Drehrutsche richtig steht. Reine Rechnung ohne Hardware.
Dieselbe Klasse läuft im Hauptprogramm (turm_sortieren.py) und in der Physikprüfung (werkzeug/turm_simulation.py).
Längen in mm entlang der Rüttelrinne, 0 = Stirnwand, 336 = Auslauf (werkzeug/turm.py)."""
import collections, math
from dataclasses import dataclass

KIPP = 336.                                           # liegt die Mitte eines Teils weiter vorn, kippt es aus der Rinne
RUECKLAUF = 6                                         # diese Schachtel kommt wieder in den Vorrat
WINKEL = [27., 81., 131., -131., -81., -27.]          # Stellung der Rutsche für Schachtel 1 bis 6 in Grad, 0 = Laufrichtung der Rinne. Schachtel 3 und 4 stehen bei 135°, der Servo behält so 4° Reserve
TAKT = .06                                            # Sekunden von Foto zu Foto, Startwert. Danach zählt, was der Rechner wirklich schafft
BESCHL, TEMPO = 1000., 360.                           # Drehrutsche: Grad/s² und Grad/s, gleich wie in firmware/lego_sortierturm/rutsche.h

def schwenkzeit(grad):
    """So lange braucht die Rutsche für diesen Weg, ohne Rampe zu verletzen."""
    grad = abs(grad); return 2 * math.sqrt(grad / BESCHL) if grad < TEMPO ** 2 / BESCHL else grad / TEMPO + TEMPO / BESCHL

def raster(lang, breit):
    """Länge und Breite in Noppen oder None. Maße in mm, die nicht ins Raster passen, gehören zu Teilen, die auf der Seite liegen oder lehnen: 11,2 mm sind ein Stein von der Seite, 5 mm eine Platte."""
    if 6 < breit < 9.7 and 10 < lang < 12.4: return 1, 1                              # Stein 1×1, der liegt
    n = [round(m / 8) for m in (lang, breit)]; return tuple(n) if all(k and abs(m - 8 * k) < 2.2 for k, m in zip(n, (lang, breit))) else None

@dataclass
class Spur:
    """Ein Teil in der Rinne. s0, s1 = Hinter- und Vorderkante zur Zeit t. Es zählen nur die letzten Fotos: Beim Rütteln legen sich Teile noch um."""
    s0: float; s1: float; stimmen: collections.deque; ziel: int = 0; blind: int = 0
    def wahl(self): return self.ziel or (collections.Counter(self.stimmen).most_common(1)[0][0] if self.stimmen else RUECKLAUF)
    def mitte(self): return (self.s0 + self.s1) / 2

class Bahn:
    def __init__(self, v2=80., eng=12., fall=.55, ruhe=.12, voll=3, vorn=15.):
        self.v2, self.eng, self.fall, self.ruhe, self.voll, self.vorn = v2, eng, fall, ruhe, voll, vorn      # eng: kleinster Abstand zweier Mitten; fall: so lange fällt und rutscht ein Teil bis in die Schachtel; voll: so viele Teile dürfen in der Rinne sein; vorn: so weit vor der Kante hält das nächste Teil; v2: Tempo der Rinne in mm/s, lernt mit
        self.spuren = []; self.zahl = collections.Counter(); self.zuletzt = 0.; self.takte = collections.deque([(-1e9, False)], 400); self.t = self.knapp = None; self.takt = TAKT
        self.sperre = -1e9; self.ort = RUECKLAUF; self.steht = -1e9                         # Rutsche: bis wann gesperrt, wohin gestellt, ab wann sie dort ruhig steht
    def fuhr(self, a, b):
        """So viele Sekunden lief die Rinne zwischen a und b."""
        summe = 0.; ende = b
        for t, an in reversed(self.takte):
            if t < ende:
                if an: summe += ende - max(t, a)
                ende = max(t, a)
            if t <= a: break
        return summe
    def sicht(self, t, teile):
        """Ein ausgewertetes Foto von der Zeit t. teile: [(hinten, vorn, Schachtel)] in der Rinne, Schachtel 0 = noch nicht ganz zu sehen."""
        if self.t is not None and t - self.t < 1: self.takt = max(t - self.t, .8 * self.takt + .2 * (t - self.t))
        lief = self.fuhr(self.t, t) if self.t is not None else 0.; stetig = self.t is not None and lief > .95 * (t - self.t); weg = self.v2 * lief; self.t = t; offen = list(self.spuren)
        for s in offen: s.s0 += weg; s.s1 += weg
        if teile: self.zuletzt = t
        for s0, s1, k in sorted(teile, reverse=True):
            nah = [s for s in offen if abs(s.s0 - s0) < 20]; s = min(nah, key=lambda s: abs(s.s0 - s0) + (8 if k and s.stimmen and k != s.wahl() else 0), default=None)      # gleiche Sorte bevorzugt, sonst tauschen zwei Teile nebeneinander ihre Spuren
            if s:
                offen.remove(s)
                if stetig and s1 < KIPP - 4: self.v2 = min(200., max(30., self.v2 + .1 * (s0 - s.s0) / lief))      # Reibung und Motor streuen: Tempo aus den Fotos nachführen
            else: s = Spur(s0, s1, collections.deque(maxlen=5)); self.spuren.append(s)
            s.s1 = s1 if s1 < KIPP - 4 else max(s1, s0 + s.s1 - s.s0); s.s0 = s0; s.blind = 0; s.stimmen.extend([k] if k else [])      # vorn über der Kante sieht die Kamera das Teil nicht mehr ganz
        for s in offen:                                                              # nicht wiedergefunden: gefallen oder verschwunden
            s.blind += 1
            if s.mitte() > KIPP - 16: self.spuren.remove(s); self.zahl[self.ort] += 1; self.sperre = t + self.fall
            elif s.blind > 3: self.spuren.remove(s)
        self.spuren.sort(key=Spur.mitte, reverse=True)
        for a, b in zip(self.spuren, self.spuren[1:]):                               # fallen zu dicht hintereinander: beide in den Rücklauf
            if a.stimmen and b.stimmen and a.mitte() - b.mitte() < self.eng and a.wahl() != b.wahl(): a.ziel = b.ziel = RUECKLAUF
    def stelle(self, t):
        """Was jetzt gelten soll: (Band an?, Rinne an?, Schachtel vor der Rutsche)."""
        an2 = True
        if self.spuren:
            s = self.spuren[0]
            if t >= self.sperre and s.wahl() != self.ort:
                self.steht = max(t, self.steht) + schwenkzeit(WINKEL[s.wahl() - 1] - WINKEL[self.ort - 1]) + self.ruhe; self.ort = s.wahl()
            fertig = max(self.steht, self.sperre + (0 if s.wahl() == self.ort else 1))
            weg = self.v2 * self.fuhr(self.t, t); an2 = t >= fertig or (KIPP - 16 - s.mitte() - weg) / self.v2 > fertig - t
            if an2 and len(self.spuren) > 1 and (u := self.spuren[1]).wahl() != s.wahl() and u.mitte() + weg + self.v2 * self.takt > KIPP - self.vorn:      # erst sehen, dass das vordere Teil gefallen ist
                if self.knapp is None: self.knapp = t
                if t - self.knapp > .5: s.ziel = u.ziel = RUECKLAUF; self.knapp = None      # es hängt am nächsten fest
                an2 = False
            elif an2: self.knapp = None
        if an2 != self.takte[-1][1]: self.takte.append((t, an2))
        return an2 and len(self.spuren) < self.voll, an2, self.ort
