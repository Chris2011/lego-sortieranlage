"""Werkzeugkasten für das LEGO-Modell der Sortieranlage: Drehungen, Teile setzen, Reihen füllen, Export. Benutzt von anlage.py.
Einheit LDU (20 = 1 Noppe, 8 = 1 Platte, 1 LDU = 0,4 mm), y nach oben.
"""
import json, math, os, sys
import numpy as np
import ldraw as L

HIER = os.path.dirname(os.path.abspath(__file__)); WURZEL = os.path.dirname(HIER)
F = np.diag([1., -1, -1, 1])

# --- Farben (LDraw-Nummern) ---
WEISS, SCHWARZ, ROT, BLAU, GELB, GRUEN = 15, 0, 4, 1, 14, 2
HELL, DUNKEL, ORANGE, AZUR = 71, 72, 25, 322

teile, schritte = [], []

def T(x, y, z): m = np.eye(4); m[:3, 3] = x, y, z; return m
def Ry(g): a = math.radians(g); m = np.eye(4); m[0, 0] = m[2, 2] = math.cos(a); m[0, 2] = math.sin(a); m[2, 0] = -math.sin(a); return m
def Rx(g): a = math.radians(g); m = np.eye(4); m[1, 1] = m[2, 2] = math.cos(a); m[1, 2] = -math.sin(a); m[2, 1] = math.sin(a); return m
def Rz(g): a = math.radians(g); m = np.eye(4); m[0, 0] = m[1, 1] = math.cos(a); m[0, 1] = -math.sin(a); m[1, 0] = math.sin(a); return m

basis = np.eye(4)
def teil(nr, farbe, m, gruppe="fest"):
    teile.append(dict(nr=nr, farbe=farbe, m=basis @ m @ F, gruppe=gruppe, schritt=len(schritte) - 1))
def setz(nr, farbe, x, oben, z, dreh=0, gruppe="fest"):
    """Stein/Platte: x,z = Mitte, oben = Höhe der Oberkante ohne Noppe."""
    teil(nr, farbe, T(x, oben, z) @ Ry(dreh), gruppe)

# --- Teilenummern nach Länge ---
STEIN = {1: "3005", 2: "3004", 3: "3622", 4: "3010", 6: "3009", 8: "3008", 10: "6111", 12: "6112", 16: "2465"}
LOCH = {2: "3700", 4: "3701", 6: "3894", 8: "3702", 10: "2730", 12: "3895", 16: "3703"}
PLATTE = {1: "3024", 2: "3023", 3: "3623", 4: "3710", 6: "3666", 8: "3460", 10: "4477", 12: "60479"}

def reihe(a, b, arten, loecher=(), fugen_unten=(), erstes=1):
    """Reihe von Noppe a bis b mit wenig Teilen füllen; Fugen versetzt zur Lage darunter. Löcher liegen auf ganzen Noppen."""
    best = {a: (0, None, None, None)}
    for p in range(a, b):
        if p not in best: continue
        for art, tab in arten.items():
            for n in tab:
                q = p + n
                if q > b or p == a and n < erstes: continue
                drin = [l for l in loecher if p < l < q]
                if any(l == q for l in loecher if q < b) or any(l == p for l in loecher if p > a): continue
                if bool(drin) != (art == "loch"): continue
                k = best[p][0] + 1 + (n == 1) * 1.6 + (n == 3) * .1 + (n > 12) * .3 + (art == "loch") * .3 * n
                if q < b: k += 2.5 * (q in fugen_unten)
                if q not in best or k < best[q][0]: best[q] = (k, p, tab[n], n)
    out, q = [], b
    while q != a:
        _, p, nr, n = best[q]; out.append((nr, p, q)); q = p
    return out[::-1]

# ===================================================================== EIGENE NETZE (kein LEGO)
def kasten(a, b):
    a, b = np.array(a, float), np.array(b, float); c = np.array([[(a, b)[i][0], (a, b)[j][1], (a, b)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return np.array([t for w in q for t in (c[[w[0], w[1], w[2]]], c[[w[0], w[2], w[3]]])]), np.array([c[[i, j]] for i in range(8) for j in range(i) if bin(i ^ j).count("1") == 1])
def zyl(r, a, b, achse=1, mitte=(0, 0), n=24):
    w = np.linspace(0, 2 * math.pi, n + 1); t = []; k = []
    def p(ww, h, rr=r):
        u, v = mitte[0] + rr * math.cos(ww), mitte[1] + rr * math.sin(ww)
        return [(h, u, v), (u, h, v), (u, v, h)][achse]
    for i in range(n):
        A, B = w[i], w[i + 1]
        t += [[p(A, a), p(B, a), p(B, b)], [p(A, a), p(B, b), p(A, b)]]
        for h in (a, b): t.append([p(A, h), p(B, h), p(0, h, 0)]); k.append([p(A, h), p(B, h)])
    return np.array(t), np.array(k)
def bau(*stuecke):
    t = np.concatenate([s[0] for s in stuecke]).astype(float); k = np.concatenate([s[1] for s in stuecke]).astype(float)
    t[..., 1:] *= -1; k[..., 1:] *= -1      # nach LDraw-Achsen (y unten)
    return t, k
# Servo: Maße Hersteller 40 × 16 × 34,4 mm, Lage der Ohren und Achse aus dem Produktbild abgelesen. Ursprung = Achse auf Höhe der Ohrlöcher.
eigen = {
    "geekservo": bau(kasten((-10, -39, -20), (50, 25, 20)), kasten((-30, -14, -20), (-10, 10, 20)), kasten((50, -14, -20), (70, 10, 20)),
                     zyl(17, 25, 31), zyl(9, 25, 30, mitte=(20, 0)), kasten((-6, 31, -2), (6, 49, 2)), kasten((-2, 31, -6), (2, 49, 6)),
                     *[zyl(6, 10, 14, mitte=(x, z)) for x in (-20, 60) for z in (-10, 10)]),
    "esp32": bau(kasten((-35, 0, -69), (35, 4, 69)), kasten((-22, -0.5, 20), (22, 0, 66)), kasten((-34, 4, -60), (-28, 26, 60)), kasten((28, 4, -60), (34, 26, 60)), kasten((-9, 4, -74), (9, 11, -60))),
}
def netz(nr_): return eigen[nr_][0] if nr_ in eigen else L.tris(nr_ + ".dat")
def kanten(nr_): return eigen[nr_][1] if nr_ in eigen else L.kanten(nr_ + ".dat")
def name(nr_):
    return {"geekservo": "Geekservo", "esp32": "ESP32"}.get(nr_) or nr_ in eigen and nr_ or " ".join(" ".join(L.lines(nr_ + ".dat")[0][1:]).split())

def export(datei, titel, endung, masse, zusatz=()):
    nrn = sorted({t["nr"] for t in teile} | set(zusatz) | {"3001", "3002", "3003", "3004", "3010", "3020", "3023", "3622"}); netze = {}; blob = []; off = 0
    for n in nrn:
        a = np.asarray(netz(n), "f4").reshape(-1); b = np.asarray(kanten(n), "f4").reshape(-1)
        netze[n] = dict(name=name(n), t=[off, len(a)], k=[off + len(a), len(b)]); off += len(a) + len(b); blob += [a, b]
    daten = dict(teile=[dict(t, m=[round(float(v), 4) for v in t["m"].T.reshape(-1)]) for t in teile], schritte=schritte, netze=netze, **masse)
    ziel = f"{WURZEL}/video/public"; os.makedirs(ziel, exist_ok=True)
    json.dump(daten, open(f"{ziel}/modell{endung}.json", "w", encoding="utf8"), ensure_ascii=False)
    np.concatenate(blob).tofile(f"{ziel}/netze{endung}.bin")
    # LDraw/BrickLink Studio
    z = [f"0 FILE {datei}.ldr", f"0 {titel}", f"0 Name: {datei}.ldr"]
    for i in range(len(schritte)):
        for t in teile:
            if t["schritt"] != i: continue
            m = F @ t["m"]; z.append("1 %d %s %s.dat" % (t["farbe"], " ".join("%g" % round(float(v), 4) for v in [*m[:3, 3], *m[:3, :3].reshape(-1)]), t["nr"]))
        z.append("0 STEP")
    for n in sorted({t["nr"] for t in teile} & set(eigen)):
        z += [f"0 FILE {n}.dat", f"0 {name(n)}", f"0 Name: {n}.dat"]
        z += ["3 16 " + " ".join("%g" % round(float(v), 3) for v in t.reshape(-1)) for t in eigen[n][0]]
        z += ["2 24 " + " ".join("%g" % round(float(v), 3) for v in k.reshape(-1)) for k in eigen[n][1]]
    open(f"{WURZEL}{'' if VARIANTE == 'turm' else '/anlage-mit-arm'}/{datei}.mpd", "w", encoding="utf8", newline="\r\n").write("\n".join(z) + "\n")
    return daten
