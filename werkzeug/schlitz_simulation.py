"""Physikprüfung der Schlitztreppe: ein Haufen LEGO-Teile im Trichter, beide Bänder laufen (pip install mujoco==2.3.7 numpy).
Aufruf: python schlitz_simulation.py [Zahl der Teile]     vergleicht einen Schlitz mit der Treppe
        python schlitz_simulation.py film                 schreibt video/public/haufen-anlage.json
Einheiten: cm, g, s; z nach oben, Gurtfläche = 0. Teile sind Quader mit Noppenschicht, unten geschlossen. Bandtempo doppelt so hoch wie in der Anlage."""
import json, os, random, sys, time
from concurrent.futures import ProcessPoolExecutor
import mujoco, numpy as np

# Noppen lang, breit, Höhe in mm, Häufigkeit, LDraw-Nummer
ARTEN = [(4, 2, 9.6, 5, "3001"), (2, 2, 9.6, 5, "3003"), (2, 1, 9.6, 4, "3004"), (4, 1, 9.6, 4, "3010"), (1, 1, 9.6, 3, "3005"), (3, 2, 9.6, 3, "3002"), (8, 1, 9.6, 1, "3008"), (4, 2, 3.2, 4, "3020"), (2, 1, 3.2, 3, "3023"), (6, 1, 3.2, 3, "3666"),
         (6, 2, 3.2, 3, "3795"), (4, 4, 3.2, 2, "3031"), (8, 2, 3.2, 1, "3034"), (6, 4, 3.2, 1, "3032"), (2, 2, 28.8, 1, "30145")]
GROSS = (4, 4, 28.8, 0, "block")            # 3 Steine dick, passt in keiner Lage unter den Klappen durch
STARR = [(-7.6, 3.24), (-2.8, 2.6), (1.2, 1.96)]      # früherer Aufbau zum Vergleich: x-Mitte, freie Höhe über dem Gurt
SCHIEBER = [(-7.6, 4.2)]; KLAPPEN = [(-5.6, 4.76), (-2.4, 4.12)]     # x und Höhe der Achsen über dem Gurt, wie KLAPPEN in anlage.py
FINGER = [z for z in range(-290, 300, 20) if z not in (-110, -90, 130, 150)]     # Liftarme 3L je Achse, an den Achsverbindern keine
ENDE, V = 2.3, 3.3                          # hier zählt ein Teil als durch; Tempo des Zuführbands

def lauf(name, sperren, klappen, gross, saat, zahl, dauer=60., film=None):
    r = random.Random(saat); teile = [GROSS] * gross + r.choices(ARTEN, [a[3] for a in ARTEN], k=zahl - gross); r.shuffle(teile); k = []
    wand = lambda x0, x1, y0, y1, z0, z1: f'<geom type="box" pos="{(x0 + x1) / 2} {(y0 + y1) / 2} {(z0 + z1) / 2}" size="{(x1 - x0) / 2} {(y1 - y0) / 2} {(z1 - z0) / 2}" contype="2" conaffinity="1"/>'
    k += [wand(-34, 38, s * 12.4 - .4, s * 12.4 + .4, -6, 70) for s in (-1, 1)] + [wand(-33.6, -32.8, -12, 12, .1, 70)]
    for i, (x, h) in enumerate(sperren): k.append(wand(x - .4, x + .4, -12, 12, h, (70, h + 1.92, h + 1.28)[i]))
    for i, (l, b, h, *_) in enumerate(teile):
        l, b, h = l * .8 - .02, b * .8 - .02, h / 10; m = l * b * h * .47
        lang = l > 3.3; e = (r.uniform(-8, 8), r.uniform(-8, 8), 90 + r.uniform(-8, 8)) if lang else [r.uniform(0, 360) for _ in range(3)]      # Startplätze ohne Überlappung
        k.append(f'<body pos="{-29.5 + 5.8 * (i % 4):.3f} {7.4 * (i // 4 % 3 - 1):.3f} {2.6 + i // 12 * 4:.3f}" euler="{e[0]:.0f} {e[1]:.0f} {e[2]:.0f}"><freejoint/>'
                 f'<geom type="box" size="{l / 2} {b / 2} {h / 2}" mass="{m}" contype="1" conaffinity="3"/><geom type="box" pos="0 0 {h / 2 + .085}" size="{l / 2 - .15} {b / 2 - .15} .085" mass="{m * .05}" contype="1" conaffinity="3"/></body>')
    for x, y in klappen:                        # Finger hängen lose an der Achse, 0,65 g je Stück
        for z in FINGER: k.append(f'<body pos="{x} {-z * .04} {y}"><joint type="hinge" axis="0 -1 0" damping="2" limited="true" range="-15 88"/><geom type="box" pos="0 0 -.8" size=".36 .39 1.18" mass=".65" contype="2" conaffinity="1"/></body>')
    band = lambda x0, x1, z: f'<body><joint type="slide" axis="1 0 0"/><geom type="box" pos="{(x0 + x1) / 2} 0 {z - .92}" size="{(x1 - x0) / 2} 11.8 .92" mass="1e6" friction=".5 .005 .0001" contype="2" conaffinity="1"/><geom type="cylinder" pos="{x1} 0 {z - .92}" euler="90 0 0" size=".92 11.8" mass="1" friction=".5 .005 .0001" contype="2" conaffinity="1"/></body>'
    m = mujoco.MjModel.from_xml_string(f'<mujoco><option timestep=".002" gravity="0 0 -981" integrator="implicitfast" iterations="20" tolerance="1e-6"/><size memory="200M"/><default><geom friction=".3 .005 .0001" solref=".006 1"/></default>'
        f'<worldbody>{band(-33.6, 2.4, 0)}{band(.8, 37.6, -4.76)}{"".join(k)}</worldbody></mujoco>')
    d = mujoco.MjData(m); n = len(teile); da = {}; hoch = []; start = time.time(); bilder = []; qp = 2 + 7 * np.arange(n); qv = 2 + 6 * np.arange(n); fort = set()
    while d.time < 2.5 + dauer:
        t = d.time - 2.5; u = 0.
        if t > 0: u = V
        d.qpos[:2] = 0; d.qvel[:2] = u, 3 * max(u, 0); mujoco.mj_step(m, d); assert not d.warning.number.any(), "Rechnung instabil"; s = round(d.time / .002)      # Lage der Bänder zurücksetzen: endloser Gurt
        if film and t >= film[0] and len(bilder) < (t - film[0]) * 30: bilder.append(np.concatenate([d.qpos[q:q + 7] for q in qp] + [d.qpos[2 + 7 * n:]]))
        if s % 10 == 0:
            for i in range(n):
                q = qp[i]
                if i not in da and d.qpos[q] > ENDE:
                    da[i] = t; l, b, h, *_ = teile[i]; R = np.abs(d.xmat[i + 3].reshape(3, 3)[2]); hoch.append(d.qpos[q + 2] - R @ [l * .4, b * .4, h / 20] > .22)
                if d.qpos[q] > (100 if i in fort else 36 if film else 9): fort.add(i); d.qvel[qv[i]:qv[i] + 6] = 0; d.qpos[q:q + 3] = [200 + 10 * i, 0, 3]
    x = np.array([d.qpos[qp[i]] for i in range(n) if i not in da]); s = [q[0] for q in sperren + klappen] + [99]
    if film: return teile, bilder
    rest = [int(((x > a) & (x < b)).sum()) for a, b in zip([-99] + s, s)]; g = sum(i in da for i in range(n) if teile[i] is GROSS); zeiten = sorted(da.values()) or [0]
    return f"{name:22s} Saat {saat}: {len(da):3d}/{n} durch, davon {sum(hoch):2d} obenauf; große durch {g}/{gross}; Rest vor Schlitz {rest}; letzte nach {zeiten[-1]:.0f} s, längste Pause {max(np.diff([0] + zeiten)) if da else dauer:.0f} s ({time.time() - start:.0f} s Rechenzeit)"

if __name__ == "__main__":
    if sys.argv[1:] == ["film"]:
        teile, bilder = lauf("Film", SCHIEBER, KLAPPEN, 4, 5, 110, 13., film=(.5,)); b = np.array(bilder); n = 7 * len(teile); finger = np.degrees(b[:, n:]).round().astype(int).tolist(); f = b[:, :n].reshape(len(b), -1, 7); f[..., :3] *= 25; r = random.Random(7)
        # Weltachsen des Modells: x, y oben, z = -y der Simulation; je Bild und Teil: Ort in LDU, Drehung (x, y, z, w)
        aus = np.stack([f[..., 0], f[..., 2] + 319, -f[..., 1], f[..., 4], f[..., 6], -f[..., 5], f[..., 3]], -1)
        ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "video", "public", "haufen-anlage.json")
        json.dump(dict(teile=[dict(nr=t[4], h=t[2] * 2.5, farbe=r.choice([4, 14, 1, 2, 15, 25, 71, 322, 0])) for t in teile], bilder=[[round(float(v), 1 if i % 7 < 3 else 3) for i, v in enumerate(b.ravel())] for b in aus], finger=finger), open(ziel, "w"), separators=(",", ":"))
        print(len(bilder), "Bilder,", os.path.getsize(ziel) // 1024, "KB"); sys.exit()
    zahl = int(sys.argv[1]) if sys.argv[1:] else 90
    faelle = [(n, s, k, g, saat, zahl) for saat in (1, 2) for n, s, k, g in (("starre Treppe", STARR, [], 0), ("Klappen", SCHIEBER, KLAPPEN, 0), ("starr + 4 zu dicke", STARR, [], 4), ("Klappen + 4 zu dicke", SCHIEBER, KLAPPEN, 4))]
    with ProcessPoolExecutor(8) as p:
        for z in p.map(lauf, *zip(*faelle)): print(z, flush=True)
