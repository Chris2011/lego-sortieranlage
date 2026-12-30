"""Bewegungs- und Kraftprüfung für die Sortieranlage, aufgerufen von pruefen.py."""
import math, collections
import numpy as np, fcl
import anlage as A
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pi")); import arm
from arm import gelenk, laengs, fahrt
assert (arm.XA, arm.ZA, arm.L1, arm.L2, arm.LG, arm.KNICK, arm.KISTEN, arm.R_KISTE) == (A.XA, A.ZA, A.L1, A.L2, A.LG, A.KNICK, A.KISTEN, A.R_KISTE), "pi/arm.py passt nicht zum Modell"

BEWEGT = ("ober", "unter", "ritzel", "hub", "hand", "z8", "r1", "r2", "l1", "l2", "br", "bl")
def los(P, obj, treffer, fehler, text):
    fest = [t for t in P if t["gruppe"] not in BEWEGT]; bew = [t for t in P if t["gruppe"] in BEWEGT]
    hin = [(t, obj(t)) for t in fest]; mgr = fcl.DynamicAABBTreeCollisionManager(); mgr.registerObjects([o for _, o in hin]); mgr.setup()
    idx = {id(o): t for t, o in hin}; gef = collections.defaultdict(list); n = 0
    # 1. Freier Weg: Greifstellen auf dem Band (unten und oben), alle Schachteln, Fahrten dazwischen oben
    lagen = []
    ecken = [(x, z) for x in (A.XA - 180, A.XA, A.XA + 180) for z in (-265, 0, 265)]
    for i, (x, z) in enumerate(ecken):
        p1, p2 = gelenk(x, z)
        for h, a in ((arm.tief(55), 55), (arm.tief(45), 45), (0, -3), (66, 55)): lagen.append((f"Greifen {x - A.XA:+d}/{z:+d} Hub {h}", p1, p2, h, laengs(p1 + p2) if z else 45 * i % 180, a))
    for i, w in enumerate(A.KISTEN):
        b = math.radians(w); p1, p2 = gelenk(A.XA + math.sin(b) * A.R_KISTE, A.ZA + math.cos(b) * A.R_KISTE); p1 -= 360 * (p1 > 100)
        lagen += [(f"Schachtel {i + 1}", p1, p2, 66, 0, a) for a in (-3, 55)]
    for x, z in ((A.XA - 180, 265), (A.XA, 0), (A.XA + 180, 265), (A.XA - 180, -265), (A.XA + 180, -265)):
        for i in (0, 5):
            p0, k0 = gelenk(x, z); pe, ke = lagen[2 * i + 36][1:3]
            lagen += [(f"Fahrt {x - A.XA:+d}/{z:+d} nach {i + 1} {u:.2f}", *fahrt(p0, k0, pe, ke, u), 66, 90 * u, 10) for u in np.linspace(0, 1, 41 if i == 0 else 9)]
    grund = {}
    def stellung(t, z): return z[t["gruppe"]] @ t["m"]
    teil_, von = map(int, os.environ.get("TEIL", "0/1").split("/"))      # TEIL=0/3 … 2/3: die Stellungen auf mehrere Läufe verteilen
    for name, p1, p2, h, w, a in lagen[teil_::von]:
        z = A.kette(p1, p2, h, w, a)
        for t in bew:
            if t["gruppe"] == "ober" and t["m"][1, 3] < A.YO + 40 and abs(np.linalg.inv(A.ORTO) @ t["m"][:, 3])[2] < 45: continue   # Drehkranz sitzt auf dem Turm
            cd = fcl.CollisionData(request=fcl.CollisionRequest(num_max_contacts=1)); mgr.collide(obj(t, stellung(t, z)), cd, fcl.defaultCollisionCallback); n += 1
            if cd.result.is_collision:
                o = obj(t, stellung(t, z)); u = next(u for u, uo in hin if treffer(o, uo)); gef[t["nr"] + " " + t["gruppe"], text(u)].append(name)
    print(f"Arm gegen Umgebung: {len(lagen[teil_::von])} von {len(lagen)} Stellungen, {'frei' if not gef else 'KOLLISION'}")
    if teil_: return
    # 2. Baugruppen des Arms gegeneinander; Kontakte in der Bauhaltung (Pins, Zahnräder) sind gewollt
    gruppen = [("ober",), ("unter", "ritzel"), ("hub",), ("hand", "z8", "r1", "r2", "l1", "l2", "br", "bl")]
    wo = {g: i for i, gs in enumerate(gruppen) for g in gs}
    ecke = {}
    def kasten(t, m):
        if t["nr"] not in ecke:
            v = np.asarray(A.M.netz(t["nr"])).reshape(-1, 3); a, b = v.min(0), v.max(0); ecke[t["nr"]] = np.array([[(a, b)[i][0], (a, b)[j][1], (a, b)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
        w = ecke[t["nr"]] @ m[:3, :3].T + m[:3, 3]; return w.min(0), w.max(0)
    def paare(z, nur=None):
        os = [(t, obj(t, stellung(t, z))) for t in bew]; aus = set(); kaesten = [kasten(t, stellung(t, z)) for t in bew]
        for i in range(len(os)):
            for j in range(i):
                s, t = os[i][0], os[j][0]
                if wo[s["gruppe"]] == wo[t["gruppe"]] and (wo[s["gruppe"]] < 3 or s["gruppe"] == t["gruppe"]): continue
                if (kaesten[i][0] > kaesten[j][1]).any() or (kaesten[j][0] > kaesten[i][1]).any(): continue
                if treffer(os[i][1], os[j][1]): aus.add((i, j))
        return aus
    basis = paare(A.kette())
    vor = collections.Counter((f'{bew[i]["nr"]} {bew[i]["gruppe"]}', f'{bew[j]["nr"]} {bew[j]["gruppe"]}') for i, j in basis); print("Gewollte Berührungen in Bauhaltung:", dict(vor))
    for name, p1, p2, h, w, a in [("offen", -90, 0, 0, 0, 55), ("zu", -90, 0, 0, 0, -3), ("oben", -90, 0, 66, 90, 20), ("unten", -90, 0, -28, 45, 55), *[l for l in lagen if l[0].startswith(("Greifen -180/-265", "Greifen +180/-265", "Schachtel 1"))]]:
        for i, j in paare(A.kette(p1, p2, h, w, a)) - basis: gef[bew[i]["nr"] + " " + bew[i]["gruppe"], text(bew[j]) + " " + bew[j]["gruppe"]].append(name)
    for (a, b), v in gef.items(): fehler.append(f"Bewegung: {a} trifft {b} bei {v[:3]} ({len(v)}×)")
    # Rechnung im Pi-Programm gegen das Modell: Lage, Richtung und Abstand der Backen
    lip = {q: next(t for t in bew if t["nr"] == "lippe" and t["gruppe"] == q) for q in ("br", "bl")}
    for x, z, r, b in ((A.XA - 150, 200, 20, 8), (A.XA + 120, -240, 95, 32), (A.XA, 0, -40, 48)):
        p, k = gelenk(x, z); a = arm.oeffnung(b); kz = A.kette(p, k, arm.tief(a), arm.hand(p, k, r), a); e = np.array([math.cos(math.radians(r)), math.sin(math.radians(r))]); ecken_ = {}
        for q, t in lip.items(): v = np.asarray(A.M.netz("lippe")).reshape(-1, 3); m = stellung(t, kz); ecken_[q] = v @ m[:3, :3].T + m[:3, 3]
        l = sorted(((w[:, [0, 2]] - [x, z]) @ e for w in ecken_.values()), key=np.mean); spalt = (l[1].min() - l[0].max()) * .4; versatz = (l[1].min() + l[0].max()) / 2 * .4; hoehe = min(w[:, 1].min() for w in ecken_.values())
        print(f"Griff {b} mm: Modell {spalt:.1f} mm, Versatz {versatz:.2f} mm, Unterkante y {hoehe:.1f}")
        if abs(spalt - b) > .8 or abs(versatz) > .5: fehler.append(f"pi/arm.py und Modell weichen ab: {b} mm")
    # 3. Winkelgrenzen, Kräfte (Dichte ABS 1,05 g/cm³, Teile zu rund 45 % massiv)
    p = np.array([l[1:3] for l in lagen]); print("Schulter %.0f…%.0f°, Knick %.0f…%.0f°" % (p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()))
    if np.ptp(p[:, 0]) > 262 or np.ptp(p[:, 1]) > 262: fehler.append("Servoweg über 262°")
    M = A.M; MASSE = {"geekservo": 13, "ds3225": 67, "m3x35": 2, "lippe": .7}
    def masse(t):
        if t["nr"] in MASSE: return MASSE[t["nr"]]
        a, b = M.L.bbox(t["nr"] + ".dat"); return float(np.prod((b - a) * .04)) * 1.05 * .45
    z = A.kette(-90, 0, 30, 0, 0); teil = [(masse(t), np.linalg.norm((stellung(t, z)[[0, 2], 3] - [A.XA, A.ZA])) * .04, t["gruppe"]) for t in bew]
    g = sum(m for m, _, _ in teil); I = sum(m * r * r for m, r, _ in teil); kipp = sum(m * r for m, r, _ in teil)
    hub = sum(m for m, _, q in teil if wo[q] >= 2); w, t_ = math.radians(95), .8; al = 5.77 * w / t_ ** 2        # sanfte Rampe (Polynom 5. Grades)
    schulter = I * al / 980.7
    print(f"Arm {g:.0f} g, Greifer {hub:.0f} g; Schulter beim Schwenken 95° in {t_} s: {schulter / 1000:.1f} kg·cm von 21 (5 V); Kippmoment {kipp / 1000:.1f} kg·cm")
    print(f"Hubservo: {(hub + 25) * .8:.0f} von 500 g·cm")
    if schulter > 21000 * .5: fehler.append("Schulterservo über 50 % belastet")
    if (hub + 25) * .8 > 250: fehler.append("Hubservo über 50 % belastet")
    # 4. Kippen ohne Grundbrett: Schwerpunkt von Turm + Arm + 30 g Last, dazu die Trägheitskraft beim Anfahren. Die Standfläche ist der Turmfuß allein, mit den vier Laschen, der Rahmen zählt nicht mit.
    turm = [t for t in fest if A.schritte[t["schritt"]]["bau"] == "Turm"]
    def mitte(ts, z=None):
        m = np.array([masse(t) for t in ts]); o = []
        for t in ts:
            v = np.asarray(M.netz(t["nr"])).reshape(-1, 3); w = t["m"] if z is None else stellung(t, z); o.append(w[:3, :3] @ (v.min(0) + v.max(0)) / 2 + w[:3, 3])
        return m.sum(), m @ np.array(o)
    BALLAST = 700; mt, st = mitte(turm); mt += BALLAST; st = st + BALLAST * np.array([A.XA, 110, A.ZA + 20])      # Stahl im Schacht, siehe Schritt „Turm: Schacht unten“
    boden = [t for t in turm + [t for t in fest if t["nr"] == "4282" and t["m"][2, 3] == -300] if t["a"][1] < 1]; ecken_f = np.array([(x, z) for t in boden for x in (t["a"][0], t["b"][0]) for z in (t["a"][2], t["b"][2])])
    # konvexe Hülle der Standfläche
    def huelle(p):
        p = sorted(map(tuple, p)); kr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
        def halb(q):
            h = []
            for x in q:
                while len(h) > 1 and kr(h[-2], h[-1], x) <= 0: h.pop()
                h.append(x)
            return h[:-1]
        return np.array(halb(p) + halb(p[::-1]))
    H = huelle(ecken_f); schlimm = []
    for name, p1, p2, h, w, a in lagen:
        z = A.kette(p1, p2, h, w, a); ma, sa = mitte(bew, z); g_ = z["hub"] @ np.linalg.inv(A.kette()["hub"]) @ A.ORTG; last = np.array([g_[0, 3], 200, g_[2, 3]])
        ges = mt + ma + 30; s = (st + sa + 30 * last) / ges; r = (sa / ma)[[0, 2]] - [A.XA, A.ZA]; hoch = sa[1] / ma
        stoss = ma * np.linalg.norm(r) * .0004 * al / 9.81 * hoch / ges   # waagerechte Kraft mal Höhe, als Verschiebung des Schwerpunkts in LDU
        rand = min(np.cross(H[(i + 1) % len(H)] - H[i], s[[0, 2]] - H[i]) / np.linalg.norm(H[(i + 1) % len(H)] - H[i]) for i in range(len(H)))
        schlimm.append(((rand - stoss) * .4, rand * .4, name))
    print(f"Kippen: Turm {mt:.0f} g, Arm {ma:.0f} g; ruhig mindestens {min(s[1] for s in schlimm):.0f} mm, beim Anfahren {min(schlimm)[0]:.0f} mm bis zur Kippkante ({min(schlimm)[2]})")
    if min(schlimm)[0] < 25: fehler.append("Turm kippt ohne Befestigung")
