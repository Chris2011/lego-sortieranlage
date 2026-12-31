"""Prüft das Modell der Sortieranlage: Überschneidungen, Noppenverbund, freie Bewegung, Kräfte. Aufruf: python pruefen.py [turm]"""
import functools, math, sys, collections
import numpy as np, fcl
import modell as M, ldraw as L
TURM = sys.argv[1:] == ["turm"]
if TURM: import turm as A
else: import anlage as A
fehler = []
P = M.teile
RUND = {"2780","3705","3707","3737","44294","59443","32123a","3713","57520","6589","geekservo","32316","32526","32524","57518","3941","sensor","esp32","3709b","2654","3647","3648b","3706","41239","40490","32525","32523","32140","32556","32063"}
RUND |= {"3708","4519","32062","94925","3649","18938","18939","32278","64781","11478"} | set(M.eigen)
VERBINDER = {"2780","3705","3707","3737","44294","3706","32556","3708","32062","4519"}
def lokal(nr):
    if nr in M.eigen: p = M.eigen[nr][0].reshape(-1, 3); return p.min(0), p.max(0)
    a, b = L.bbox(nr + ".dat"); a = a.copy()
    if a[1] == -4 and nr not in RUND or nr in ("3941", "3709b", "2654"): a[1] = 0
    return a, b
def text(t): return f'{t["nr"]}@{t["m"][:3,3].round().astype(int).tolist()} Schritt {t["schritt"]+1}'
def welt(p, m): return p @ m[:3, :3].T + m[:3, 3]
for t in P:
    a, b = lokal(t["nr"]); e = np.array([[(a, b)[i][0], (a, b)[j][1], (a, b)[k][2]] for i in (0,1) for j in (0,1) for k in (0,1)])
    w = welt(e, t["m"]); t["a"], t["b"] = w.min(0), w.max(0)
def schraeg(t): return np.abs(t["m"][:3, :3]).max(0).min() < .999            # verdreht eingebaut: der achsparallele Kasten wäre zu groß
def quader(t):
    a, b = lokal(t["nr"]); d = np.maximum(b - a - 1, .1); m = t["m"] @ M.T(*((a + b) / 2)); return fcl.CollisionObject(fcl.Box(*d), fcl.Transform(m[:3, :3].copy(), m[:3, 3].copy()))
# 1. Kästen der festen Steine
S = [t for t in P if t["nr"] not in RUND - {"3709b", "geekservo"}]
SA, SB = np.array([t["a"] for t in S]), np.array([t["b"] for t in S])
for i, s in enumerate(S):
    for j in np.flatnonzero((np.minimum(s["b"], SB) - np.maximum(s["a"], SA) > 1).all(1)):
        if j <= i: continue
        t = S[j]
        if (schraeg(s) or schraeg(t)) and not fcl.collide(quader(s), quader(t), fcl.CollisionRequest(), fcl.CollisionResult()): continue
        o = np.minimum(s["b"], t["b"]) - np.maximum(s["a"], t["a"])
        if (o > 1).all() and "geekservo" not in (s["nr"], t["nr"]) and not {s["nr"], t["nr"]} & {"3039", "3038"}: fehler.append(f"Überschneidung {text(s)} / {text(t)} {o.round(1)}")
# 2. Noppenverbund (auch in Rutsche und Schachteln) + Pins/Achsen
@functools.lru_cache(None)
def noppen(nr): return [np.array(o) for n, o, d in L.prims(nr + ".dat", ["stud"]) if n.startswith(("stud.", "stud2.", "stud2a", "studp01", "stud10", "stud15", "stud6a", "studel")) and abs(d[1]) > .9 and o[1] <= .1]
eltern = list(range(len(P)))
def finde(i):
    while eltern[i] != i: i = eltern[i]
    return i
halt = collections.Counter(); mit = collections.defaultdict(set)
inv = [np.linalg.inv(t["m"]) for t in P]; box = [lokal(t["nr"]) for t in P]
nur = [i for i, t in enumerate(P) if t["nr"] not in M.eigen]
PA, PB = np.array([t["a"] for t in P]), np.array([t["b"] for t in P]); istnur = np.isin(np.arange(len(P)), nur)
for i in nur:
    if P[i]["nr"] in ("57518", "32316", "2780"): continue
    for n in noppen(P[i]["nr"]):
        w = welt((n - [0, 2, 0])[None], P[i]["m"])[0]
        for j in np.flatnonzero((w >= PA - 3).all(1) & (w <= PB + 3).all(1) & istnur):
            if j == i: continue
            q = welt(w[None], inv[j])[0]; a, b = box[j]
            if a[0] + 3 < q[0] < b[0] - 3 and a[2] + 3 < q[2] < b[2] - 3 and b[1] - 5 < q[1] <= b[1]:
                eltern[finde(i)] = finde(j); halt[i] += 1; halt[j] += 1; mit[i].add(j); mit[j].add(i)
for i, t in enumerate(P):   # Verbinder: alles, was der Pin/die Achse durchdringt
    if t["nr"] in VERBINDER:
        n = 0
        for x in np.linspace(-1, 1, 21) * (box[i][1][0] - 2):
            w = welt(np.array([[x, 0, 0.]]), t["m"])[0]
            for j in np.flatnonzero((w > PA).all(1) & (w < PB).all(1)):
                if j != i:
                    if finde(i) != finde(j): eltern[finde(i)] = finde(j)
                    n += 1
        if not n: fehler.append("Verbinder ohne Teil: " + text(t))
gr = collections.defaultdict(list)
for i, t in enumerate(P):
    if t["gruppe"] not in ("band",) and t["nr"] not in ("sensor", "esp32", "59443", "32123a", "6589", "57520", "3713", "3647", *(set(M.eigen) | {"94925", "3648b", "3649"})) and t["gruppe"] != "finger": gr[finde(i)].append(i)
print("Baugruppen (Teile):", sorted((len(g) for g in gr.values()), reverse=True))
keil = lambda i: P[i]["nr"] in ("2456", "32063") and abs(P[i]["m"][1, 1]) < .1       # lose Keile neben dem Servo, sitzen zwischen Wand und Servo
for g in gr.values():
    if len(g) < 5 and not all(map(keil, g)): fehler.append("Lose: " + "; ".join(text(P[i]) for i in g[:4]))
# Baubarkeit: jeder feste Stein hängt in seinem Schritt an etwas, das dann schon da ist
for i, t in enumerate(P):
    if t["gruppe"] == "fest" and t["nr"] not in RUND - {"3709b"} and t["schritt"] and t["a"][1] > 9 and not keil(i) and not any(P[j]["schritt"] <= t["schritt"] for j in mit[i]): fehler.append("Hängt in der Luft: " + text(t))
# 3. Bewegung mit echten Netzen
def netz(t):
    v = np.asarray(M.netz(t["nr"])).reshape(-1, 3) * ([1, .97, 1] if t["nr"] in ("41239", "40490", "32525", "32316", "32523", "32140", "32278", "32526", "11478", "64781") else 1); m = fcl.BVHModel(); m.beginModel(len(v), len(v) // 3); m.addSubModel(v, np.arange(len(v)).reshape(-1, 3)); m.endModel(); return m
_n = {}
def obj(t, m=None):
    g = _n.setdefault(t["nr"], None) or netz(t); _n[t["nr"]] = g; m = t["m"] if m is None else m
    return fcl.CollisionObject(g, fcl.Transform(m[:3, :3].copy(), m[:3, 3].copy()))
def treffer(o, r): return fcl.collide(o, r, fcl.CollisionRequest(num_max_contacts=1), fcl.CollisionResult())
# Starke Servos: nichts darf sie durchdringen, die Keile müssen seitlich knapp anliegen
for t in P:
    if t["nr"] != "ds3225": continue
    o = obj(t); nah = [q for q in P if q is not t and (q["a"] < t["b"] + 5).all() and (q["b"] > t["a"] - 5).all()]
    for q in nah:
        if q["nr"] not in ("18938", "18939", "m3x35") and treffer(o, obj(q)): fehler.append(f"Servo steckt in {text(q)}")
    d = [fcl.distance(o, obj(q), fcl.DistanceRequest(), fcl.DistanceResult()) * .4 for q in nah if q["nr"] == "32063"]
    print("Servo:", len(nah), "Nachbarn, Luft zu den Keilen mm:", sorted({round(v, 2) for v in d}))
# Walzen und Zahnräder der Bänder drehen sich an Ort und Stelle: nichts darf hineinragen (Zahnräder kämmen, Achsen und Buchsen sitzen in Lagern)
SATT = {"3941", "3708", "32123a", *M.LOCH.values(), "gurt1", "gurt2", "gurt3", "geekservo", "3647", "3648b", "3649", "94925"}
for t in P:
    if t["gruppe"] not in ("w1", "w2", "w3", "w4", "w5", "w6", "z2", "z4", "z6") or t["nr"] in ("3708", "32123a"): continue
    for q in P:
        if q is not t and q["nr"] not in SATT and (q["a"] < t["b"]).all() and (q["b"] > t["a"]).all() and treffer(obj(t), obj(q)): fehler.append(f"Dreht nicht frei: {text(t)} / {text(q)}")
if TURM: import pruefen_turm as weiter
else: import pruefen_anlage as weiter
weiter.los(P, obj, treffer, fehler, text)
print(len(P), "Teile;", len(fehler), "Fehler"); print("\n".join(fehler[:45])); sys.exit(bool(fehler))
