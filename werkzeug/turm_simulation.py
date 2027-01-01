"""Physikprüfung des Sortierturms: Haufen im Trichter, langsames Band, Rüttelrinne, Drehrutsche, sechs Schachteln (pip install mujoco==2.3.7 numpy opencv-python).
Die Steuerung ist dieselbe wie im Hauptprogramm (pi/bahn.py). Die Kamera ist durch den wahren Umriss der Teile ersetzt, beurteilt wird er mit derselben Regel wie dort (bahn.raster).
Aufruf: python turm_simulation.py [Saaten]     Haufen aus je 26 Teilen, bei Reibung 0,2 / 0,3 / 0,4 in der Rinne, Gefälle passend 9 / 12 / 14°
        python turm_simulation.py film         schreibt video/public/haufen-turm.json
Einheiten: cm, g, s; z nach oben, Fläche des Bands = 0, y = -z des Modells. Teile sind Quader mit Noppenschicht. Angenommen: Die Rinne schwingt überall gleich (Kreis, 0,4 bis 0,5 mm, 45 Hz)."""
import json, math, os, random, sys, time
from concurrent.futures import ProcessPoolExecutor
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HIER, os.path.join(HIER, "..", "pi")]
import cv2, mujoco, numpy as np
import bahn
from bahn import raster
from schlitz_simulation import ARTEN, SCHIEBER, KLAPPEN, FINGER
# Maße wie in turm.py, dort in LDU
G, H, HOCH = .04, 720, 319                            # cm je LDU, Höhe des Aufsatzes über dem Tisch, Fläche des Bands im Aufsatz
AX, AZ, XR, YR, ZR, KIPPUNG, RL, RB, RW = 180, 560, 205, 648, 520, 20., 840, 160, 120
INNEN, FACH, ORTE = 250, (320, 250, 125), (27, 81, 135, -135, -81, -27)      # Schachteln: Abstand von der Achse; Länge, Breite, Höhe; Richtungen
hoch = lambda y: (y - H - HOCH) * G
TISCH = hoch(0); ECKE = np.array([XR * G, -ZR * G, hoch(YR)])      # tiefste Kante am Auslauf
def neige(grad):
    """Gefälle der Rinne einstellen, wie mit den Platten unter den hinteren Säulen: Laufrichtung, Bodenbreite, Senkrechte."""
    global VOR, QUER, OBEN
    n, k = math.radians(grad), math.radians(KIPPUNG); VOR = np.array([0, -math.cos(n), -math.sin(n)]); auf = np.array([0, -math.sin(n), math.cos(n)]); QUER = np.array([-math.cos(k), 0, 0]) + math.sin(k) * auf; OBEN = np.array([math.sin(k), 0, 0]) + math.cos(k) * auf
neige(12)

def sorte(l, b): return 1 if l <= 2 else 2 if b <= 1 else 3 if b <= 2 and l <= 4 else 4 if b <= 2 else 5
def platte(p, e, laenge, n, breite, dick=1., extra=""):
    """Schiefe Fläche als Quader: p = Mitte der unteren Kante, Fläche läuft in Richtung e, der Körper liegt hinter der Fläche."""
    e, n = np.array(e, float), np.array(n, float); e /= np.linalg.norm(e); n /= np.linalg.norm(n); q = np.cross(n, e); m = np.array(p) + e * laenge / 2 - n * dick / 2
    return f'<geom type="box" pos="{m[0]:.4f} {m[1]:.4f} {m[2]:.4f}" xyaxes="{e[0]:.5f} {e[1]:.5f} {e[2]:.5f} {q[0]:.5f} {q[1]:.5f} {q[2]:.5f}" size="{laenge / 2:.4f} {breite / 2:.4f} {dick / 2:.4f}" contype="2" conaffinity="1" {extra}/>'
def box(x0, x1, y0, y1, z0, z1): return f'<geom type="box" pos="{(x0 + x1) / 2:.4f} {(y0 + y1) / 2:.4f} {(z0 + z1) / 2:.4f}" size="{(x1 - x0) / 2:.4f} {(y1 - y0) / 2:.4f} {(z1 - z0) / 2:.4f}" contype="2" conaffinity="1"/>'
def welt(teile, r, reib):
    k = [box(-34, 4, s * 12.4 - .4, s * 12.4 + .4, hoch(H + 224), 30) for s in (-1, 1)] + [box(-33.6, -32.8, -12, 12, .1, 30)] + [box(x - .4, x + .4, -12, 12, h, 30) for x, h in SCHIEBER]
    # Rüttelrinne: Boden, Wand, Stirnwand; schwingt längs und auf und ab
    l, glatt = RL * G, f'friction="{reib} .005 .0001" mass="200" priority="1"'; mitte = ECKE - VOR * l / 2
    k.append(f'<body pos="{mitte[0]:.4f} {mitte[1]:.4f} {mitte[2]:.4f}"><joint type="slide" axis="0 1 0"/><joint type="slide" axis="0 0 1"/>{platte((0, 0, 0), QUER, RB * G, OBEN, l, 1, glatt)}{platte((0, 0, 0), OBEN, RW * G, QUER, l, 1, glatt)}{platte(-VOR * l / 2 + QUER * RB * G / 2, OBEN, 48 * G, VOR, RB * G, 1, glatt)}</body>')
    # Drehrutsche, örtlich um die Achse
    s = math.hypot(24, 20) * G; c = [platte((260 * G, 0, hoch(147)), (-20, 0, 24), 18 * s, (24, 0, 20), 9.6)] + [box(-120 * G, -100 * G, -4.8, 4.8, hoch(560), hoch(600))]
    for v in (-1, 1): c += [box(a * G, b * G, v * 110 * G - .4, v * 110 * G + .4, hoch(u), hoch(o)) for a, b, u, o in ((-120, 100, 380, 600), (100, 180, 260, 420), (180, 300, 144, 330))]
    k.append(f'<body pos="{AX * G} {-AZ * G} 0"><joint type="hinge" axis="0 0 1"/>{"".join(c)}</body>'); k.append(box(-60, 60, -80, 40, TISCH - 2, TISCH))
    for w in ORTE:                             # Schachteln
        l, b, h = (v * G for v in FACH); i = INNEN * G
        k.append(f'<body pos="{AX * G} {-AZ * G} {TISCH}" euler="0 0 {w - 90}">{box(i, i + l, -b / 2, b / 2, 0, .2)}{box(i, i + .2, -b / 2, b / 2, 0, h)}{box(i + l - .2, i + l, -b / 2, b / 2, 0, h)}{box(i, i + l, -b / 2, .2 - b / 2, 0, h)}{box(i, i + l, b / 2 - .2, b / 2, 0, h)}</body>')
    for i, (l, b, h, *_) in enumerate(teile):
        l, b, h = l * .8 - .02, b * .8 - .02, h / 10; m = l * b * h * .47; e = (r.uniform(-8, 8), r.uniform(-8, 8), 90 + r.uniform(-8, 8)) if l > 3.3 else [r.uniform(0, 360) for _ in range(3)]
        k.append(f'<body name="t{i}" gravcomp="1e-9" pos="{-29.5 + 5.8 * (i % 4):.3f} {7.4 * (i // 4 % 3 - 1):.3f} {2.6 + i // 12 * 4:.3f}" euler="{e[0]:.1f} {e[1]:.1f} {e[2]:.1f}"><freejoint/><geom type="box" size="{l / 2} {b / 2} {h / 2}" mass="{m}" contype="1" conaffinity="3"/><geom type="box" pos="0 0 {h / 2 + .085}" size="{l / 2 - .15} {b / 2 - .15} .085" mass="{m * .05}" contype="1" conaffinity="3"/></body>')
    for x, y in KLAPPEN:
        for z in FINGER: k.append(f'<body pos="{x} {-z * G} {y}"><joint type="hinge" axis="0 -1 0" damping="2" limited="true" range="-15 88"/><geom type="box" pos="0 0 -.8" size=".36 .39 1.18" mass=".65" contype="2" conaffinity="1"/></body>')
    band = '<body><joint type="slide" axis="1 0 0"/><geom type="box" pos="-15.6 0 -.92" size="18 11.8 .92" mass="1e6" friction=".5 .005 .0001" contype="2" conaffinity="1"/><geom type="cylinder" pos="2.4 0 -.92" euler="90 0 0" size=".92 11.8" mass="1" friction=".5 .005 .0001" contype="2" conaffinity="1"/></body>'
    return (f'<mujoco><compiler inertiafromgeom="true"/><option timestep=".002" gravity="0 0 -981" integrator="implicitfast" iterations="20" tolerance="1e-6"/><size memory="200M"/><default><geom friction=".3 .005 .0001" solref=".005 1"/></default>'
            f'<worldbody>{band}{"".join(k)}</worldbody></mujoco>')

def lauf(saat, zahl=26, dauer=150., v1=2., hz=45., hub=.05, kreis=1., reib=.3, grad=12, film=False, rechnen=100, spur=False, foto=.12, **mit):
    neige(grad); r = random.Random(saat); rausch = random.Random(saat + 99); teile = r.choices(ARTEN, [a[3] for a in ARTEN], k=zahl); n = zahl; b = bahn.Bahn(**mit)
    m = mujoco.MjModel.from_xml_string(welt(teile, r, reib)); d = mujoco.MjData(m); ids = [m.body(f"t{i}").id for i in range(n)]; qp = 4 + 7 * np.arange(n); qv = 4 + 6 * np.arange(n); fi = 4 + 7 * n      # Reihenfolge: Band, Rinne längs, Rinne hoch, Rutsche, Teile, Finger
    halb = np.array([[t[0] * .4, t[1] * .4, t[2] / 20] for t in teile]); ecken = np.array([[a, c, e] for a in (-1, 1) for c in (-1, 1) for e in (-1, 1)], float); noppen = np.array([[.15, .15, -.17] if e[2] > 0 else [0, 0, 0] for e in ecken])      # auf der Seite liegende Teile zeigen der Kamera ihre Noppen
    wirk = (False, False, 6); plan = []; wink = float(bahn.WINKEL[5]); wtempo = motor = phase = weg = 0.; da = {}; faellt = {}; still = set(); art = {}; start = time.time(); bilder = []; u = []; t0 = 2.5
    ort = lambda p: ((p - ECKE) @ -VOR, (p - ECKE) @ QUER, (p - ECKE) @ OBEN)                # Lage in der Rinne: vom Auslauf zurück, quer, hoch
    while d.time < t0 + dauer and len(da) < n and time.time() - start < rechnen:
        t = d.time - t0; s = round(d.time / .002); laeuft = t > 0
        while plan and plan[0][0] <= t: wirk = plan.pop(0)[1]
        # Rutsche fährt mit Rampe auf ihr Ziel, wie firmware/lego_sortierturm/rutsche.h
        rest = bahn.WINKEL[wirk[2] - 1] - wink; soll = math.copysign(min(bahn.TEMPO, math.sqrt(2 * bahn.BESCHL * abs(rest))), rest); wtempo += max(-bahn.BESCHL * .002, min(bahn.BESCHL * .002, soll - wtempo))
        if abs(rest) < .3 and abs(wtempo) < 12: wtempo = 0.; wink += rest
        wink += wtempo * .002; motor += max(-.002 / .12, min(.002 / .12, wirk[1] * laeuft - motor)); w = 2 * math.pi * hz; phase += w * .002 * (.4 + .6 * motor); o = hub * motor      # der Rüttelmotor braucht 0,12 s zum An- und Auslaufen
        d.qpos[:4] = 0, -o * math.sin(phase) * kreis, o * math.cos(phase), math.radians(wink - 90); d.qvel[:4] = v1 * wirk[0] * laeuft, -o * w * math.cos(phase) * kreis, -o * w * math.sin(phase), math.radians(wtempo); weg += v1 * wirk[0] * laeuft * .05
        if film and laeuft and len(bilder) < t * 30: bilder.append((d.qpos[4:fi].copy(), np.degrees(d.qpos[fi:]), [round(wink, 1), round(weg), round(motor, 1)], [(q, wer) for wer, q in u]))
        if s % 10 == 0 and laeuft:
            P = d.qpos[qp[:, None] + np.arange(3)]
            for i in range(n):
                if i in da: d.qvel[qv[i]:qv[i] + 6] = 0; continue
                x, y, z = P[i]
                if i not in faellt and (ort(P[i])[0] < 0 or z < hoch(YR - 60)): faellt[i] = t
                if i in faellt and z < TISCH + 5 and np.abs(d.qvel[qv[i]:qv[i] + 3]).max() < 3 or z < TISCH - 3:
                    q = np.array([x - AX * G, y + AZ * G]); wi = math.degrees(math.atan2(q[1], q[0])) + 90; rad = np.hypot(*q) / G; k = min(range(6), key=lambda j: abs((ORTE[j] - wi + 180) % 360 - 180))
                    da[i] = (t, k + 1 if INNEN - 5 < rad * math.cos(math.radians(ORTE[k] - wi)) < INNEN + FACH[0] + 5 and z > TISCH - 1 else 0)
                    g = m.body_geomadr[ids[i]]; m.geom_contype[g:g + 2] = m.geom_conaffinity[g:g + 2] = 0; m.body_gravcomp[ids[i]] = 1.; d.qvel[qv[i]:qv[i] + 6] = 0      # liegt: nicht mehr mitrechnen
        if s % round(foto / .002) == 0 and laeuft:    # ab Foto dauert es einen Takt und 30 ms, bis die Motoren reagieren
            u = []
            for i in range(n):
                if i in da or i in faellt or P[i][0] < 1.2 or ort(P[i])[2] > 7: continue
                dreh = d.xmat[ids[i]].reshape(3, 3).T; e = np.concatenate([ecken * halb[i], ecken * (halb[i] - noppen)]) @ dreh + P[i]; a, q, _ = ort(e); u.append([[i], cv2.convexHull(np.stack([RL * .4 - a * 10, q * 10], 1).astype("f4")).reshape(-1, 2)])
            nah = lambda a, c: any(cv2.pointPolygonTest(g.reshape(-1, 1, 2), tuple(map(float, p)), True) > -1.2 for f, g in ((a, c), (c, a)) for p in f) or cv2.intersectConvexConvex(a, c)[0] > 0
            while True:                               # was sich berührt, sieht die Kamera als eine Fläche
                paar = next(((a, c) for a in range(len(u)) for c in range(a) if nah(u[a][1], u[c][1])), None)
                if not paar: break
                a, c = paar; u[c] = [u[c][0] + u[a][0], cv2.convexHull(np.concatenate([u[c][1], u[a][1]])).reshape(-1, 2)]; del u[a]
            f = []
            for e in u:
                wer, q = e; masse = sorted(v + rausch.gauss(0, .4) for v in cv2.minAreaRect(q)[1])[::-1]; nop = raster(*masse); k = 6 if len(wer) > 1 or not nop else sorte(*nop); e[0] = k
                for i in wer: art[i] = "zusammen" if len(wer) > 1 else "schief" if k == 6 else "gut"
                f.append((q[:, 0].min() + rausch.gauss(0, .5), q[:, 0].max() + rausch.gauss(0, .5), k))
            b.sicht(t, f); plan.append((t + foto + .03, b.stelle(t + foto + .02)))
        mujoco.mj_step(m, d); v = d.qvel[4:4 + 6 * n].reshape(n, 6); h = np.maximum(np.abs(v[:, :3]).max(1) / 250, np.abs(v[:, 3:]).max(1) / 80)
        if h.max() > 1: v /= np.maximum(h, 1)[:, None]
        if d.warning.number.any(): raise RuntimeError("Rechnung instabil")
    if film: return teile, bilder
    richtig = sum(k == sorte(*teile[i][:2]) for i, (_, k) in da.items()); rueck = sum(k == 6 for _, k in da.values()); neben = sum(k == 0 for _, k in da.values()); falsch = len(da) - richtig - rueck - neben; ende = max(v[0] for v in da.values()) if len(da) == n else t
    grund = {g: sum(art.get(i) == g for i, (_, k) in da.items() if k == 6) for g in ("zusammen", "schief", "gut")}      # „gut“ im Rücklauf: lag zu dicht am Nachbarn
    if spur:
        for i, (t, k) in da.items():
            if k not in (6, sorte(*teile[i][:2])): print("  falsch:", saat, teile[i][4], "soll", sorte(*teile[i][:2]), "ist", k, "fiel %.2f" % faellt.get(i, 0), "davor", [(teile[j][4], round(faellt.get(j, 0) - faellt.get(i, 0), 2), da[j][1]) for j in da if j != i and abs(faellt.get(j, 0) - faellt.get(i, 0)) < 1.3], flush=True)
    if len(da) < n: print("  hängt:", [(teile[i][4], "in der Rinne (mm vom Auslauf, quer, hoch)" if P[i][0] > 1.2 else "Band", [round(float(v) * 10) for v in (ort(P[i]) if P[i][0] > 1.2 else P[i])]) for i in range(n) if i not in da], "Spuren", [(round(s.s0), round(s.s1), s.wahl()) for s in b.spuren], "an", b.takte[-1], flush=True)
    print(f"Saat {saat} Reibung {reib}: {richtig} richtig, {rueck} Rücklauf {tuple(grund.values())}, {falsch} falsch, {neben} daneben, {n - len(da)} hängen; {ende:.0f} s, Rinne {b.v2:.0f} mm/s, Rechenzeit {time.time() - start:.0f} s", flush=True)
    return richtig, rueck, falsch, neben, n - len(da), ende
def filmen(saat):
    """Ein Lauf für das Video. Weltachsen des Modells: x, y oben, z = -y der Simulation; je Bild und Teil Ort in LDU, Drehung (x, y, z, w). sicht: Umriss in der Rinne (LDU vom Auslauf zurück, quer) und Schachtel."""
    teile, bilder = lauf(saat, film=True, foto=.06); r = random.Random(7); aus = []; sicht = []
    for q, *_, blick in bilder:
        f = q.reshape(-1, 7); f = np.stack([f[:, 0] * 25, f[:, 2] * 25 + H + HOCH, -f[:, 1] * 25, f[:, 4], f[:, 6], -f[:, 5], f[:, 3]], -1); aus.append([round(float(v), 1 if i % 7 < 3 else 3) for i, v in enumerate(f.ravel())])
        sicht.append([[round(float(v)) for v in (RL - p[:, 0].max() * 2.5, RL - p[:, 0].min() * 2.5, p[:, 1].min() * 2.5, p[:, 1].max() * 2.5)] + [k] for p, k in blick])
    ziel = os.path.join(HIER, "..", "video", "public", "haufen-turm.json")
    json.dump(dict(teile=[dict(nr=t[4], h=t[2] * 2.5, farbe=r.choice([4, 14, 1, 2, 15, 25, 322, 0])) for t in teile], bilder=aus, finger=[b[1].round().astype(int).tolist() for b in bilder], lauf=[b[2] for b in bilder], sicht=sicht), open(ziel, "w"), separators=(",", ":"))
    print(len(aus), "Bilder,", os.path.getsize(ziel) // 1024, "KB")
def _lauf(a): return lauf(a[1], **a[0])
def reihe(varianten, saaten):
    with ProcessPoolExecutor(12) as p: e = list(p.map(_lauf, [(v, s) for v in varianten for s in saaten]))
    for i, v in enumerate(varianten):
        a = np.array(e[i * len(saaten):(i + 1) * len(saaten)]).sum(0); print("==", v, "richtig %d, Rücklauf %d, falsch %d, daneben %d, hängen %d" % tuple(a[:5]), "| %.1f richtige/min, %.1f Teile/min" % (a[0] / a[5] * 60, a[:4].sum() / a[5] * 60))
    return e
if __name__ == "__main__":
    if sys.argv[1:] == ["film"]: filmen(5); sys.exit()
    e = reihe([dict(reib=v, grad=g) for v, g in ((.2, 9), (.3, 12), (.4, 14))], range(1, 1 + (int(sys.argv[1]) if sys.argv[1:] else 8)))
