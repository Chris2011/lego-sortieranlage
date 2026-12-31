"""Physikprüfung des Sortierturms: Teile laufen über beide Bänder, durch Sammeltrichter und Drehrutsche in sechs Schachteln (pip install mujoco==2.3.7 numpy opencv-python).
Die Steuerung ist dieselbe wie im Hauptprogramm (pi/bahn.py), nur die Kamera ist durch die wahre Lage der Teile ersetzt.
Aufruf: python turm_simulation.py [Saaten]     Haufen aus je 26 Teilen im Trichter
        python turm_simulation.py film         schreibt video/public/haufen-turm.json
Einheiten: cm, g, s; z nach oben, Fläche von Band 1 = 0. Teile sind Quader mit Noppenschicht."""
import json, math, os, random, sys, time
from concurrent.futures import ProcessPoolExecutor
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HIER, os.path.join(HIER, "..", "pi")]
import cv2, mujoco, numpy as np
import bahn
from schlitz_simulation import ARTEN, SCHIEBER, KLAPPEN, FINGER
G, H, HOCH = .04, 800, 319                            # cm je LDU, Höhe des Aufsatzes über dem Tisch, Fläche von Band 1 im Aufsatz
XT, YF = 320, 608                                     # Drehachse der Rutsche, Unterkante des Sammeltrichters, wie in turm.py
INNEN, FACH, ORTE = 250, (320, 250, 125), (27, 81, 135, -135, -81, -27)      # Schachteln: Abstand von der Achse; Länge, Breite, Höhe; Richtungen
hoch = lambda y: (y - H - HOCH) * G
B2 = hoch(H + 198); TISCH = hoch(0)

def sorte(l, b): return 1 if l <= 2 else 2 if b <= 1 else 3 if b <= 2 and l <= 4 else 4 if b <= 2 else 5
def platte(p, richtung, laenge, normale, breite, dick=1.):
    """Schiefe Ebene als Quader: p = Mitte der unteren Kante, Fläche läuft in richtung, der Körper liegt hinter der Fläche."""
    e, n = np.array(richtung, float), np.array(normale, float); e /= np.linalg.norm(e); n /= np.linalg.norm(n); q = np.cross(n, e); m = np.array(p) + e * laenge / 2 - n * dick / 2
    return f'<geom type="box" pos="{m[0]:.4f} {m[1]:.4f} {m[2]:.4f}" xyaxes="{e[0]:.5f} {e[1]:.5f} {e[2]:.5f} {q[0]:.5f} {q[1]:.5f} {q[2]:.5f}" size="{laenge / 2:.4f} {breite / 2:.4f} {dick / 2:.4f}" contype="2" conaffinity="1"/>'
def box(x0, x1, y0, y1, z0, z1, e=""): return f'<geom type="box" pos="{(x0 + x1) / 2:.4f} {(y0 + y1) / 2:.4f} {(z0 + z1) / 2:.4f}" size="{(x1 - x0) / 2:.4f} {(y1 - y0) / 2:.4f} {(z1 - z0) / 2:.4f}" contype="2" conaffinity="1" {e}/>'
def welt(teile, r):
    k = [box(-34, 28.8, s * 12.4 - .4, s * 12.4 + .4, hoch(H + 96), 30) for s in (-1, 1)] + [box(-33.6, -32.8, -12, 12, .1, 30)] + [box(x - .4, x + .4, -12, 12, h, 30) for x, h in SCHIEBER]
    # Sammeltrichter: rechte Schräge, zwei seitliche Schrägen, Rückwand links, Stirnwand
    s = math.hypot(24, 20) * G
    k += [platte((400 * G, 0, hoch(YF)), (20, 0, 24), 15 * s, (-24, 0, 20), 24), box(28, 28.8, -12, 12, hoch(YF + 345), 0), box(200 * G, 240 * G, -12.8, 12.8, hoch(YF), hoch(H + 96))]
    k += [platte((470 * G, v * 60 * G, hoch(YF)), (0, v * 20, 24), 12 * s, (0, -v * 24, 20), 470 * G) for v in (-1, 1)]
    # Drehrutsche, örtlich um die Achse
    c = [platte((260 * G, 0, hoch(147)), (-20, 0, 24), 18 * s, (24, 0, 20), 9.6)] + [box(-120 * G, -100 * G, -4.8, 4.8, hoch(560), hoch(600))]
    for v in (-1, 1): c += [box(a * G, b * G, v * 110 * G - .4, v * 110 * G + .4, hoch(u), hoch(o)) for a, b, u, o in ((-120, 100, 380, 600), (100, 180, 260, 420), (180, 300, 144, 330))]
    k.append(f'<body pos="{XT * G} 0 0"><joint type="hinge" axis="0 0 1"/>{"".join(c)}</body>')
    k.append(box(-40, 60, -40, 40, TISCH - 2, TISCH))
    for w in ORTE:                             # Schachteln
        l, b, h = (v * G for v in FACH); i = INNEN * G
        k.append(f'<body pos="{XT * G} 0 {TISCH}" euler="0 0 {w}">{box(i, i + l, -b / 2, b / 2, 0, .2)}{box(i, i + .2, -b / 2, b / 2, 0, h)}{box(i + l - .2, i + l, -b / 2, b / 2, 0, h)}{box(i, i + l, -b / 2, .2 - b / 2, 0, h)}{box(i, i + l, b / 2 - .2, b / 2, 0, h)}</body>')
    for i, (l, b, h, *_) in enumerate(teile):
        l, b, h = l * .8 - .02, b * .8 - .02, h / 10; m = l * b * h * .47; e = (r.uniform(-8, 8), r.uniform(-8, 8), 90 + r.uniform(-8, 8)) if l > 3.3 else [r.uniform(0, 360) for _ in range(3)]
        k.append(f'<body name="t{i}" pos="{-29.5 + 5.8 * (i % 4):.3f} {7.4 * (i // 4 % 3 - 1):.3f} {2.6 + i // 12 * 4:.3f}" euler="{e[0]:.1f} {e[1]:.1f} {e[2]:.1f}"><freejoint/><geom type="box" size="{l / 2} {b / 2} {h / 2}" mass="{m}" contype="1" conaffinity="3"/><geom type="box" pos="0 0 {h / 2 + .085}" size="{l / 2 - .15} {b / 2 - .15} .085" mass="{m * .05}" contype="1" conaffinity="3"/></body>')
    for x, y in KLAPPEN:
        for z in FINGER: k.append(f'<body pos="{x} {-z * G} {y}"><joint type="hinge" axis="0 -1 0" damping="2" limited="true" range="-15 88"/><geom type="box" pos="0 0 -.8" size=".36 .39 1.18" mass=".65" contype="2" conaffinity="1"/></body>')
    band = lambda x0, x1, z: f'<body><joint type="slide" axis="1 0 0"/><geom type="box" pos="{(x0 + x1) / 2} 0 {z - .92}" size="{(x1 - x0) / 2} 11.8 .92" mass="1e6" friction=".5 .005 .0001" contype="2" conaffinity="1"/><geom type="cylinder" pos="{x1} 0 {z - .92}" euler="90 0 0" size=".92 11.8" mass="1" friction=".5 .005 .0001" contype="2" conaffinity="1"/></body>'
    return (f'<mujoco><compiler inertiafromgeom="true"/><option timestep=".002" gravity="0 0 -981" integrator="implicitfast" iterations="20" tolerance="1e-6"/><size memory="200M"/><default><geom friction=".3 .005 .0001" solref=".006 1"/></default>'
            f'<worldbody>{band(-33.6, 2.4, 0)}{band(.8, 18.4, B2)}{"".join(k)}</worldbody></mujoco>')

def lauf(saat, zahl=26, dauer=150., v1=2., film=None, rechnen=170, spur=False, foto=.12, **mit):
    r = random.Random(saat); rausch = random.Random(saat + 99); teile = r.choices(ARTEN, [a[3] for a in ARTEN], k=zahl); n = zahl; b = bahn.Bahn(**mit); v2 = b.v2 / 10
    m = mujoco.MjModel.from_xml_string(welt(teile, r)); d = mujoco.MjData(m); qp = 3 + 7 * np.arange(n); qv = 3 + 6 * np.arange(n); ids = [m.body(f"t{i}").id for i in range(n)]
    halb = np.array([[t[0] * .4, t[1] * .4, t[2] / 20] for t in teile]); ecken = np.array([[a, c, e] for a in (-1, 1) for c in (-1, 1) for e in (-1, 1)], float)
    wirk = (False, False, 6); plan = []; fotos = []; wink = float(bahn.WINKEL[5]); wtempo = 0.; da = {}; faellt = {}; wegs = {}; start = time.time(); bilder = []; u = []; weg = [0., 0.]; t0 = 2.5; d.qpos[2] = math.radians(wink)
    while d.time < t0 + dauer and len(da) < n and time.time() - start < rechnen:
        t = d.time - t0; s = round(d.time / .002)
        while plan and plan[0][0] <= t: wirk = plan.pop(0)[1]
        # Rutsche fährt mit Rampe auf ihr Ziel, wie firmware/lego_sortierturm/rutsche.h
        rest = bahn.WINKEL[wirk[2] - 1] - wink; soll = math.copysign(min(bahn.TEMPO, math.sqrt(2 * bahn.BESCHL * abs(rest))), rest); wtempo += max(-bahn.BESCHL * .002, min(bahn.BESCHL * .002, soll - wtempo))
        if abs(rest) < .3 and abs(wtempo) < 12: wtempo = 0.; wink += rest
        wink += wtempo * .002
        d.qpos[:3] = 0, 0, math.radians(wink); d.qvel[:3] = (v1 * wirk[0] * (t > 0), v2 * wirk[1] * (t > 0), math.radians(wtempo))
        weg[0] += v1 * wirk[0] * (t > 0) * .05; weg[1] += v2 * wirk[1] * (t > 0) * .05          # Bandwege in LDU
        if film and t >= 0 and len(bilder) < t * 30: bilder.append((np.concatenate([d.qpos[q:q + 7] for q in qp]), np.degrees(d.qpos[3 + 7 * n:]), [round(wink, 1), *(round(w) for w in weg)], [(q, wer) for wer, q in u]))
        if s % 10 == 0 and t > 0:
            P = np.array([d.qpos[q:q + 3] for q in qp])
            for i in range(n):
                if i in da: continue
                x, y, z = P[i]
                if i not in faellt and z < B2 - 1.5: faellt[i] = t
                if i in faellt and z < TISCH + 5 and np.abs(d.qvel[qv[i]:qv[i] + 3]).max() < 3 or z < TISCH - 3:
                    q = np.array([x - XT * G, y]); w = math.degrees(math.atan2(q[1], q[0])); rad = np.hypot(*q) / G; k = min(range(6), key=lambda j: abs((ORTE[j] - w + 180) % 360 - 180))
                    da[i] = (t, k + 1 if INNEN - 5 < rad * math.cos(math.radians(ORTE[k] - w)) < INNEN + FACH[0] + 5 and z > TISCH - 1 else 0)
        if s % round(foto / .002) == 0 and t > 0:     # ab Foto dauert es einen Takt und 30 ms, bis die Motoren reagieren
            u = []
            for i in range(n):
                if i in da or P[i][2] < B2 - .3 or P[i][2] > B2 + 3.2 or not .8 < P[i][0] < 20.5: continue
                e = (ecken * halb[i]) @ d.xmat[ids[i]].reshape(3, 3).T + P[i]; u.append([[i], cv2.convexHull((e[:, :2] * 10).astype("f4")).reshape(-1, 2)])
            nah = lambda a, c: any(cv2.pointPolygonTest(g.reshape(-1, 1, 2), tuple(map(float, p)), True) > -1.2 for f, g in ((a, c), (c, a)) for p in f) or cv2.intersectConvexConvex(a, c)[0] > 0
            while True:                               # was sich berührt, sieht die Kamera als eine Fläche
                paar = next(((a, c) for a in range(len(u)) for c in range(a) if nah(u[a][1], u[c][1])), None)
                if not paar: break
                a, c = paar; u[c] = [u[c][0] + u[a][0], cv2.convexHull(np.concatenate([u[c][1], u[a][1]])).reshape(-1, 2)]; del u[a]
            f = []
            for wer, q in u:
                x0, x1 = max(34., q[:, 0].min()) + rausch.gauss(0, .5), min(192., q[:, 0].max()) + rausch.gauss(0, .5)
                if x1 - x0 > 2: f.append((x0, x1, 0 if x0 < 37 else sorte(*teile[wer[0]][:2]) if len(wer) == 1 else 6))
            b.sicht(t, f); plan.append((t + foto + .03, b.stelle(t + foto + .02)))
        mujoco.mj_step(m, d); v = d.qvel[3:3 + 6 * n].reshape(n, 6); h = np.maximum(np.abs(v[:, :3]).max(1) / 250, np.abs(v[:, 3:]).max(1) / 80)
        if h.max() > 1: v /= np.maximum(h, 1)[:, None]
        if d.warning.number.any(): raise RuntimeError("Rechnung instabil")
    if film: return teile, bilder
    richtig = sum(k == sorte(*teile[i][:2]) for i, (_, k) in da.items()); rueck = sum(k == 6 for _, k in da.values()); neben = sum(k == 0 for _, k in da.values()); falsch = len(da) - richtig - rueck - neben; ende = max((v[0] for v in da.values()), default=dauer)
    if spur:
        for i, (t, k) in da.items():
            if k not in (6, sorte(*teile[i][:2])): print("  falsch:", saat, teile[i][4], "soll", sorte(*teile[i][:2]), "ist", k, "fiel %.2f" % faellt.get(i, 0), "davor", [(teile[j][4], round(faellt.get(j, 0) - faellt.get(i, 0), 2), da[j][1]) for j in da if j != i and abs(faellt.get(j, 0) - faellt.get(i, 0)) < 1.3], flush=True)
    fallzeit = [da[i][0] - faellt[i] for i in da if i in faellt]; offen = [(teile[i][4], [round(float(v), 1) for v in d.qpos[qp[i]:qp[i] + 3]]) for i in range(n) if i not in da]
    print(f"Saat {saat}: {richtig} richtig, {rueck} Rücklauf, {falsch} falsch, {neben} daneben, {len(offen)} hängen {offen[:3]}; {ende:.0f} s, {richtig / ende * 60:.0f} richtige/min, Fallzeit {np.median(fallzeit or [0]):.2f}/{max(fallzeit or [0]):.2f} s, Rechenzeit {time.time() - start:.0f} s", flush=True)
    return richtig, rueck, falsch, neben, len(offen), ende
def filmen(saat):
    """Ein Lauf für das Video. Weltachsen des Modells: x, y oben, z = -y der Simulation; je Bild und Teil Ort in LDU, Drehung (x, y, z, w)."""
    teile, bilder = lauf(saat, film=True, foto=.06); r = random.Random(7); aus = []; sicht = []
    for q, *_, blick in bilder:
        f = q.reshape(-1, 7); f = np.stack([f[:, 0] * 25, f[:, 2] * 25 + H + HOCH, -f[:, 1] * 25, f[:, 4], f[:, 6], -f[:, 5], f[:, 3]], -1); aus.append([round(float(v), 1 if i % 7 < 3 else 3) for i, v in enumerate(f.ravel())])
        sicht.append([[round(float(v)) for v in (p[:, 0].min() * 2.5, p[:, 0].max() * 2.5, -p[:, 1].max() * 2.5, -p[:, 1].min() * 2.5)] + [sorte(*teile[wer[0]][:2]) if len(wer) == 1 else 6] for p, wer in blick if p[:, 0].min() > 37])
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
    e = reihe([{}], range(1, 1 + (int(sys.argv[1]) if sys.argv[1:] else 6)))
