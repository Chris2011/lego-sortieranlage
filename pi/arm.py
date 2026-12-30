"""Bewegung des Schwenkarms: Umkehrrechnung, Schwenkweg, Greifablauf. Längen in LDU (1 LDU = 0,4 mm), Winkel in Grad.
Weltachsen wie im Modell: x = Laufrichtung, z = quer (+z = weg vom Arm). p = Oberarm, k = Knick, h = Hub, w = Handgelenk, a = Greifer."""
import math

XA, ZA = 560., -660.          # Schulterachse; die Bandmitte unter der Kamera liegt bei x = XA, z = 0
L1, L2, LG = 500., 490., 80.  # Oberarm, Unterarm, Schwingen des Greifers
KNICK = -133.                 # so weit zieht der Ellbogen beim Schwenken ein
AB = .25                      # erst ab diesem Anteil der Fahrt dreht die Schulter
OBEN = 66.                    # Hub beim Schwenken
KISTEN = [-80. - 25 * i for i in range(6)]; R_KISTE = 747.
A_MIN, A_MAX = -3.6, 55.; UNTEN = -28.   # Schwingen: zu, ganz offen (56 mm); tiefster Hub
PRESS = 4.                    # Grad, um die der Greifer weiter zu fährt als das Teil breit ist
HUB_S = 1. / 94               # s je LDU Hub: 270° am Servo in 1 s, schneller schafft er es nicht
TAKT = .04                    # s zwischen zwei Wegpunkten

def gelenk(x, z):
    """Punkt -> Oberarm, Knick. Der Ellbogen bleibt immer auf der Seite des Bandendes."""
    dx, dz = x - XA, z - ZA; r = math.hypot(dx, dz); c = (r * r - L1 ** 2 - L2 ** 2) / (2 * L1 * L2)
    if not -1 <= c <= 1: raise ValueError(f"Punkt außer Reichweite: {x:.0f}/{z:.0f}")
    k = math.acos(c); return math.degrees(math.atan2(dx, dz) + math.atan2(L2 * math.sin(k), L1 + L2 * c)), -math.degrees(k)
def kiste(i):
    """Haltung über Schachtel i (1…6)."""
    b = math.radians(KISTEN[i - 1]); p, k = gelenk(XA + math.sin(b) * R_KISTE, ZA + math.cos(b) * R_KISTE); return p - 360 * (p > 100), k
def halb(w): return (w + 90) % 180 - 90
def hand(p, k, richtung):
    """Handgelenk, damit die Backen in 'richtung' öffnen (Grad in Bandebene, 0 = Laufrichtung, 90 = quer zu +z)."""
    return halb(-richtung - p - k)
def laengs(p): return halb(-p)
def weich(t): t = max(0., min(1., t)); return t * t * t * (t * (6 * t - 15) + 10)
def sanft(t): return t * t * (3 - 2 * t)
def fahrt(p0, k0, p1, k1, u):
    """Band (u=0) -> Schachtel (u=1): erst Ellbogen einziehen, dann drehen, dann ausstrecken. So kommt der Greifer am Zuführband vorbei. Rückweg: u rückwärts."""
    k = k0 + (k1 - k0) * weich(u); zug = weich(u / .3) * (1 - weich((u - .6) / .4))
    return p0 + (p1 - p0) * weich((u - AB) / (1 - AB)), k + (KNICK - k) * zug
def oeffnung(mm):
    """Schwingenwinkel für einen Backenabstand in mm."""
    return max(A_MIN, min(A_MAX, math.degrees(math.asin(min(1, (mm / .8 - 5) / LG)))))
def tief(a): return max(UNTEN, -LG * (1 - math.cos(math.radians(a))))   # Hub, bei dem die Lippen das Band berühren: offen hängen sie höher

def dauer(p0, k0, p1, k1):
    """Sekunden für einen Schwenk: Schulter höchstens 250°/s, Ellbogen höchstens 350°/s."""
    return max(.7, abs(p1 - p0) * 1.875 / (1 - AB) / 250, abs(k0 - KNICK) * 1.875 / .3 / 350, abs(k1 - KNICK) * 1.875 / .4 / 350)
def greifen(griff, nach, start, a0=20.):
    """Wegpunkte (p, k, h, w, a) im Abstand TAKT und Marken: Teil vom Band in die Schachtel. griff = (x, z, Richtung, Breite mm), start = Nummer der Schachtel, über der der Arm steht, a0 = Greiferstellung dort."""
    x, z, richtung, breite = griff; p, k = gelenk(x, z); w = hand(p, k, richtung); auf, zu = oeffnung(breite + 10), max(A_MIN, oeffnung(breite) - PRESS)
    weg, marken = [], {}
    def bis(dauer, f):
        n = max(1, math.ceil(dauer / TAKT)); weg.extend(f(i / n) for i in range(1, n + 1))
    def schwenk(i, hin, wa, von, a):
        pi, ki = kiste(i); wi = halb(-pi - ki + 90 + KISTEN[i - 1])
        def f(u): v = u if hin else 1 - u; return (*fahrt(p, k, pi, ki, v), OBEN, wa + (wi - wa) * weich(v), von + (a - von) * weich(u))
        bis(dauer(p, k, pi, ki), f)
    schwenk(start, False, w, a0, auf); bis(.1, lambda u: (p, k, OBEN, w, auf))
    bis(HUB_S * (OBEN - tief(auf)), lambda u: (p, k, OBEN + (tief(auf) - OBEN) * sanft(u), w, auf)); marken["zu"] = len(weg)
    bis(.3, lambda u: (p, k, tief(auf + (zu - auf) * weich(u)), w, auf + (zu - auf) * weich(u))); marken["fest"] = len(weg)
    bis(HUB_S * (OBEN - tief(zu)), lambda u: (p, k, tief(zu) + (OBEN - tief(zu)) * sanft(u), w, zu))
    schwenk(nach, True, w, zu, zu); bis(.08, lambda u: weg[-1]); marken["los"] = len(weg)
    ende = weg[-1]; bis(.2, lambda u: (*ende[:4], min(A_MAX, zu + 15 * weich(u))))
    return weg, marken
