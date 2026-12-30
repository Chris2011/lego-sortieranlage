"""Welches Teil kommt in welche Schachtel? 1 bis 5 nach Regel, 6 = Rest."""
REST = 6
FORMEN = ("rechteck", "rund", "sonst"); FARBEN = ("rot", "orange", "gelb", "gruen", "blau", "violett", "weiss", "grau", "schwarz")

def pruefe(daten):
    """Wirft ValueError mit klarem Text, wenn regeln.json so nicht brauchbar ist."""
    def zahl(w, von, bis, was):
        if type(w) is not int or not von <= w <= bis: raise ValueError(f"{was} muss eine ganze Zahl von {von} bis {bis} sein")
    if not isinstance(daten, dict) or set(daten) != {"modus", "band_mm_s", "vorschub_mm", "groesse", "farbe"}: raise ValueError("Es braucht genau modus, band_mm_s, vorschub_mm, groesse und farbe")
    if daten["modus"] not in ("auto", "regeln"): raise ValueError('modus muss "auto" oder "regeln" sein')
    zahl(daten["band_mm_s"], 5, 200, "band_mm_s"); zahl(daten["vorschub_mm"], 20, 140, "vorschub_mm")   # mehr als 140 liefe am Greifbereich vorbei
    for liste in ("groesse", "farbe"):
        if not isinstance(daten[liste], list) or len(daten[liste]) > 50: raise ValueError(f"{liste} muss eine Liste mit höchstens 50 Regeln sein")
        for r in daten[liste]:
            if not isinstance(r, dict) or not {"name", "kiste"} <= set(r) <= {"name", "kiste", "form", "laenge", "breite", "farbe"}: raise ValueError(f"{liste}: Regel mit fehlenden oder unbekannten Angaben")
            if not isinstance(r["name"], str) or not 1 <= len(r["name"].strip()) <= 60: raise ValueError(f"{liste}: Name muss 1 bis 60 Zeichen haben")
            n = f'Regel "{r["name"]}"'; zahl(r["kiste"], 1, REST, f"{n}: Schachtel")
            if r.get("form", "rund") not in FORMEN: raise ValueError(f"{n}: unbekannte Form")
            for k in ("laenge", "breite"):
                if k in r:
                    if not isinstance(r[k], list) or len(r[k]) != 2: raise ValueError(f"{n}: {k} braucht von und bis")
                    for w in r[k]: zahl(w, 1, 16, f"{n}: {k}")
                    if r[k][0] > r[k][1]: raise ValueError(f"{n}: {k} von ist größer als bis")
            if "farbe" in r and (not isinstance(r["farbe"], list) or not r["farbe"] or any(f not in FARBEN for f in r["farbe"])): raise ValueError(f"{n}: unbekannte oder keine Farbe")

def passt(regel, t):
    l, b = t.noppen
    return (regel.get("form", t.form) == t.form and regel.get("laenge", [0, 99])[0] <= l <= regel.get("laenge", [0, 99])[1]
            and regel.get("breite", [0, 99])[0] <= b <= regel.get("breite", [0, 99])[1] and t.farbe in regel.get("farbe", [t.farbe]))
def gruppe(t, nach_farbe):
    """Sinnvolle Sorte für den Automatikbetrieb."""
    if nach_farbe: return t.farbe
    if t.form != "rechteck": return "rund" if t.form == "rund" else "Sonderform"
    l, b = t.noppen
    return "klein" if l <= 2 else f"{b} breit" if b <= 2 else "große Fläche"

class Regeln:
    def __init__(self, daten):
        pruefe(daten); self.auto = daten["modus"] == "auto"; self.saetze = {False: daten["groesse"], True: daten["farbe"]}; self.gelernt = {False: {}, True: {}}
    def kiste(self, t, nach_farbe):
        if self.auto:                     # jede neue Sorte bekommt die nächste freie Schachtel
            g, k = gruppe(t, nach_farbe), self.gelernt[nach_farbe]
            if g not in k and len(k) < REST - 1: k[g] = len(k) + 1
            return k.get(g, REST), g
        for r in self.saetze[nach_farbe]:
            if passt(r, t): return r["kiste"], r["name"]
        return REST, "Rest"
