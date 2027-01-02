"""Erkennung der Sorten lernen: python sorten_lernen.py <Ordner für Zwischenstände>   -> pi/sorten.npz
Braucht BrickLink Studio (3D-Formen und BrickLink-Kategorien), numpy, opencv und mujoco==2.3.7.
Jedes Teil fällt in die gekippte Rinne, bis es liegt, und wird dort aus Sicht der Kamera gezeichnet. Das echte Programm (sehen.py, sorten.py) wertet das Bild aus."""
import csv, math, os, pathlib, sys, time
from concurrent.futures import ProcessPoolExecutor
HIER = pathlib.Path(__file__).parent; sys.path[:0] = [str(HIER), str(HIER.parent / "pi")]; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1" if __name__ != "__main__" else "12")
import cv2
import numpy as np
import ldraw as L, sehen, sorten

DATEN = pathlib.Path(L.ROOT).parent / "data"; FELD = (344, 68); AUGE = np.array([172., 34., 300.]); GURT = (150, 40, 200)      # Kamera im Bildausschnitt, wie in pi/turm_sortieren.py
LAGEN, FOTOS = 10, 2                                  # so oft fällt jedes Teil, so viele Fotos je Lage
FARBEN = [(35, 30, 190), (40, 190, 235), (60, 140, 40), (170, 90, 20), (225, 228, 230), (150, 150, 148), (100, 95, 92), (32, 30, 30), (30, 120, 235), (120, 180, 210), (30, 60, 100)]
# Häufige Teile: zählen beim Lernen mehrfach und werden extra geprüft
ALLTAG = """3001 3002 3003 3004 3005 3006 3007 3008 3009 3010 3622 2456 2357 3245b 98283 87087 4070 11211 3659 3020 3021 3022 3023b 3024 3031 3032 3034 3035 3460 3623 3666 3710 3795 2420 2445 3832 3958 3030 15573 99206 85984 2431 3068b 3069b 3070b 6636 63864 87079 26603 14719 4162
3037 3038 3039 3040b 3044b 3045 3298 3297 3660b 3665 3747b 11477 15068 50950 61678 54200 92946 3941 3062b 4032a 6141 4740 3960 4589 3942c 98138 85861 30367c 41539 2654 32523 32316 32524 32525 40490 41239 32278 43857 32140 32526 60483 6629 32271 32348 3700 3701 3702 3894 3703 3895
2780 3673 6558 32054 43093 3749 11214 32556 6536 32013 32034 32016 32192 32184 59443 42003 32291 48989 41678 87082 3713 32123a 3704 3705 3706 3707 32062 4519 32073 44294 60485 55013 87083 24316 3647 3648b 3649 3650c 94925 10928 32270 32269 32198 6589 4019 4716 64391 64683 64179""".split()

def teile():
    """[(LDraw-Nummer, Sorte)], was in die Rinne passt: unbedruckt, keine Baugruppen, höchstens 130 × 56 × 22 mm. Sonderformen gibt es so viele, dass ein knappes Drittel reicht."""
    wo = {(k, u): i for i, n in enumerate(sorten.NAMEN) for k, us in sorten.SORTEN[n][1].items() for u in us}; aus = {}; rest = {k for k, _ in wo}
    zeichen = {(int(z[4]), int(z[5])): z[0].strip() for z in csv.reader(open(DATEN / "StudioCategoryDefinition.txt", encoding="utf8", errors="replace"), delimiter="\t") if len(z) > 5 and z[4].isdigit()}; r = np.random.default_rng(7)
    for z in csv.DictReader(open(DATEN / "StudioPartDefinition2.txt", encoding="utf8", errors="replace"), delimiter="\t"):
        try: k, u = int(z["BLCatalogIndex"]), int(z["BLCatalogSubIndex"])
        except (ValueError, TypeError): continue
        if k < 2 or "TRUE" in (z["IsDecorated"].upper(), z["IsAssembly?"].upper()) or not z["LDraw ItemNo"].endswith(".dat") or any(w in zeichen.get((k, u), "") for w in ("Decorated", "Sticker", "Duplo", "Baseplate", "Electric", "Foil", "Cloth", "String", "Modulex", "Quatro", "Primo", "Fabuland", "Scala", "Belville", "Clikits")): continue
        if (k, u) in wo or k not in rest and (r.random() < .3 or z["LDraw ItemNo"][:-4] in ALLTAG): aus[z["LDraw ItemNo"][:-4]] = wo.get((k, u), len(sorten.NAMEN) - 1)
    return sorted(aus.items())
def form(nr):
    """Dreiecke in mm, Mitte im Ursprung, oder None."""
    try: t = L.tris(nr + ".dat") * [.4, -.4, -.4]
    except (FileNotFoundError, RecursionError, ValueError): return None
    finally: L.tris.cache_clear() if L.tris.cache_info().currsize > 3000 else None
    if not 8 <= len(t) <= 30000: return None
    p = t.reshape(-1, 3); g = np.sort(np.ptp(p, 0))
    return None if g[0] > 22 or g[1] > 56 or g[2] > 130 or g[2] < 5 or g[0] < .5 else t - (p.min(0) + p.max(0)) / 2
def lagen(t, r):
    """Drehung und Ort, wie das Teil in der Rinne liegt: Boden z = 0, Wand y = 0, 20° zur Wand gekippt, 12° Gefälle."""
    import mujoco
    p = np.unique(t.reshape(-1, 3).round(2), axis=0)
    if len(p) > 1500:                                 # nur äußerste Punkte, die Hülle bleibt gleich
        d = r.normal(size=(600, 3)); p = p[np.unique(np.argmax(p @ d.T, 0))]
    g = 9810.; a, b = math.radians(12), math.radians(20); ecken = " ".join(f"{v:.2f}" for v in p.ravel())
    m = mujoco.MjModel.from_xml_string(f'<mujoco><compiler inertiafromgeom="true" boundmass="1e-9" boundinertia="1e-9"/><option timestep=".001" gravity="{g * math.sin(a):.0f} {-g * math.cos(a) * math.sin(b):.0f} {-g * math.cos(a) * math.cos(b):.0f}"/><asset><mesh name="t" vertex="{ecken}"/></asset><worldbody>'
        '<geom type="plane" size="500 500 1" friction=".25 .005 .0001"/><geom type="plane" size="500 500 1" zaxis="0 1 0" friction=".25 .005 .0001"/><body><freejoint/><geom type="mesh" mesh="t" density="1e-6" friction=".25 .005 .0001"/></body></worldbody></mujoco>')
    d = mujoco.MjData(m); aus = []; off, dreh = m.geom_pos[2].copy(), np.zeros(9); mujoco.mju_quat2Mat(dreh, m.geom_quat[2]); hm, hr = m.mesh_vert.copy(), dreh.reshape(3, 3)
    halb = np.linalg.norm(p, axis=1).max()
    for _ in range(LAGEN):
        mujoco.mj_resetData(m, d); q = r.normal(size=4); d.qpos[:] = [0, halb + 4, halb + 4, *(q / np.linalg.norm(q))]; d.qvel[3:] = r.normal(size=3) * 3
        for i in range(700):
            mujoco.mj_step(m, d)
            if i < 450 and i % 22 == 0: d.qvel[2] += r.uniform(0, 60); d.qvel[3:] += r.normal(size=3) * .8      # Rütteln
        R = d.geom_xmat[2].reshape(3, 3) @ hr.T; aus.append((R.copy(), (d.geom_xpos[2] - R @ off).copy()))
    return aus
def zeichne(tri, r):
    """Bild der Rinne mit einem Teil, entzerrt wie im Programm. tri: Dreiecke in Rinnen-mm."""
    P = sehen.PX; bild = np.empty((FELD[1] * P, FELD[0] * P, 3), "uint8"); bild[:] = GURT; bild[:2 * P] = (150, 150, 148)
    f = np.array(FARBEN[r.integers(len(FARBEN))], float) * r.uniform(.85, 1.15); px = lambda q: ((AUGE[:2] + (q[..., :2] - AUGE[:2]) * AUGE[2] / (AUGE[2] - q[..., 2:])) * P * 16).round().astype("i4")
    schatten = tri * [1, 1, 0] + tri[..., 2:] * [*r.uniform(-.35, .35, 2), 0]; s = px(schatten); dunkel = tuple(int(c * r.uniform(.55, .8)) for c in GURT)
    for d in s: cv2.fillConvexPoly(bild, d, dunkel, shift=4)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); lang = np.linalg.norm(n, axis=1); gut = lang > 1e-6; tri, n = tri[gut], n[gut] / lang[gut, None]
    blick = AUGE - tri.mean(1); n *= np.sign((n * blick).sum(1))[:, None] + 1e-9; licht = np.array([*r.uniform(-.8, .8, 2), 1.]); licht /= np.linalg.norm(licht)
    hell = r.uniform(.35, .6) + r.uniform(.4, .65) * np.maximum(0, n @ licht); glanz = np.maximum(0, n @ licht) ** 30 * r.uniform(0, 40); farbe = np.clip(f * hell[:, None] + glanz[:, None], 0, 255)
    folge = np.argsort(-np.linalg.norm(blick, axis=1)); q = px(tri)
    for i in folge: cv2.fillConvexPoly(bild, q[i], farbe[i].tolist(), cv2.LINE_8, 4)
    bild = cv2.GaussianBlur(bild, (0, 0), r.uniform(.6, 1.6)).astype("f4") * np.linspace(r.uniform(.85, 1.1), r.uniform(.85, 1.1), bild.shape[1])[None, :, None]
    rausch = np.empty(bild.shape, "f4"); cv2.setRNGSeed(int(r.integers(1 << 30))); cv2.randn(rausch, 0, r.uniform(1, 5)); return np.clip(bild + rausch, 0, 255).astype("uint8")
def eines(a):
    nr, sorte, saat = a; cv2.setNumThreads(1); t = form(nr)
    if t is None: return nr, sorte, None
    r = np.random.default_rng(saat); aus = []; ton = int(cv2.cvtColor(np.uint8([[GURT]]), cv2.COLOR_BGR2HSV)[0, 0, 0]); gurt = np.full((FELD[1] * sehen.PX, FELD[0] * sehen.PX), 255, "uint8"); gurt[:2 * sehen.PX + 2] = 0
    try: alle = lagen(t, r)
    except Exception as f: return nr, sorte, None
    for j, (R, o) in enumerate(alle):
        u = t @ R.T + o; lo, hi = u.reshape(-1, 3).min(0), u.reshape(-1, 3).max(0)
        if lo[2] < -2 or hi[2] > 45 or hi[1] > 64: continue
        for _ in range(FOTOS):
            lg = hi[0] - lo[0]; v = u + [r.uniform(160, max(161, 334 - lg)) - lo[0], 2 + r.uniform(0, 2), 0]      # zuletzt zählt die vordere Hälfte der Rinne
            bild = zeichne(v, r); gef, m = sehen.finden(bild, ton, FELD, gurt)
            if len(gef) == 1: aus.append((j, sorten.merkmale(bild, m, gef[0])))
    return nr, sorte, aus
BEISPIELE = ["3001 3004", "3020 3710", "2431 63864", "3039 3298", "3941 4740", "32316 32526", "2780 32013", "3705 3706", "3648b 10928", "64391 64683", "32474 3736", "30374 30162"]      # je Sorte zwei Teile für pi/test_sorten.py
def beispiele(datei):
    """Testbild für den Pi: je Sorte eine Zeile, zwei Teile in der vorderen Hälfte der Rinne."""
    zeilen = []
    for i, paar in enumerate(BEISPIELE):
        zeile = []
        for nr in paar.split():
            r = np.random.default_rng([99, i]); t = form(nr); R, o = lagen(t, r)[0]; u = t @ R.T + o; u[..., 0] += 230 - u[..., 0].min(); u[..., 1] += 2.5; zeile.append(zeichne(u, r)[:, 150 * sehen.PX:])
        zeilen.append(np.hstack(zeile))
    cv2.imwrite(str(datei), np.vstack(zeilen), [cv2.IMWRITE_JPEG_QUALITY, 85])
def erzeuge(ordner, saat):
    datei = ordner / f"merkmale{saat}.npz"
    if datei.exists(): d = np.load(datei); return [d[k] for k in ("x", "y", "nr", "lage")]
    x, y, nrn, lage, leer = [], [], [], [], 0; auf = teile(); t0 = time.time()
    with ProcessPoolExecutor(6) as pool:
        for nr, s, aus in pool.map(eines, [(n, s, [saat, i]) for i, (n, s) in enumerate(auf)], chunksize=8):
            if not aus: leer += 1; continue
            for j, v in aus: x.append(v.astype("f2")); y.append(s); nrn.append(nr); lage.append(j)
    print(f"{len(auf) - leer} von {len(auf)} Teilen passen in die Rinne, {len(x)} Bilder, {time.time() - t0:.0f} s", flush=True)
    x, y, nrn, lage = np.array(x), np.array(y), np.array(nrn), np.array(lage); np.savez(datei, x=x, y=y, nr=nrn, lage=lage); return x, y, nrn, lage
def lerne(x, y, gewicht, breiten=(256, 96), runden=30, saat=1):
    """Kleines Netz mit Adam, weichem Ziel, Dropout und Gewichtsschwund."""
    r = np.random.default_rng(saat); mitte, breite = x.mean(0, dtype="f8").astype("f4"), x.std(0, dtype="f8").astype("f4") + .02; x = ((x - mitte) / breite).astype("f4"); k = len(sorten.NAMEN); g = [x.shape[1], *breiten, k]
    W = [r.normal(0, math.sqrt(2 / a), (a, b)).astype("f4") for a, b in zip(g, g[1:])]; B = [np.zeros(b, "f4") for b in g[1:]]; par = W + B; m1, m2 = [np.zeros_like(p) for p in par], [np.zeros_like(p) for p in par]; n = 0; p = gewicht / gewicht.sum(); je = len(x) // 256; gesamt = runden * je
    for _ in range(gesamt):
        i = r.choice(len(x), 256, p=p) if n % 50 else r.integers(len(x), size=256); a = [x[i] * (r.random((256, x.shape[1])) > .1)]; n += 1
        for w, b in zip(W[:-1], B[:-1]): h = np.maximum(a[-1] @ w + b, 0); a.append(h * (r.random(h.shape) > .25) / .75)
        z = a[-1] @ W[-1] + B[-1]; z = np.exp(z - z.max(1, keepdims=True)); z /= z.sum(1, keepdims=True); ziel = np.full_like(z, .03 / k); ziel[np.arange(256), y[i]] += .97; d = (z - ziel) / 256; gw, gb = [], []
        for l in range(len(W) - 1, -1, -1):
            gw.insert(0, a[l].T @ d); gb.insert(0, d.sum(0))
            if l: d = (d @ W[l].T) * (a[l] > 0) / .75
        rate = 1e-3 * .5 * (1 + math.cos(math.pi * n / gesamt)) + 1e-5
        for q, gr, e, f in zip(par, gw + gb, m1, m2):
            e += .1 * (gr - e); f += .001 * (gr * gr - f); q -= rate * (e / (1 - .9 ** n) / (np.sqrt(f / (1 - .999 ** n)) + 1e-8) + (1e-2 * q if q.ndim > 1 else 0))
    return dict(mitte=mitte, breite=breite, **{f"w{i}": w.astype("f2") for i, w in enumerate(W)}, **{f"b{i}": b for i, b in enumerate(B)})
def pruefe(netz, x, y, was):
    p = netz.sicher(x.astype("f4")); print(f"\n{was}: {len(x)} Bilder")
    for d, ziele in sorten.DURCHGAENGE.items():
        k = np.array([sorten.schachtel(q, d) for q in p]); soll = np.array([next((i for i, z in enumerate(ziele, 1) if z in (sorten.NAMEN[s], sorten.GRUPPE[s])), 6) for s in y]); drin = soll < 6 if d == "trennen" else np.array([sorten.GRUPPE[s] == d for s in y])
        k, soll = k[drin], soll[drin]; print(f"  {d:8s} richtig {np.mean(k == soll):.1%}, Schachtel 6 {np.mean((k == 6) & (soll < 6)):.1%}, falsch {np.mean((k != soll) & (k < 6)):.1%}   " + ", ".join(f"{z} {np.mean(k[soll == i] == i):.0%}/{np.mean(k[(soll == i)] % 6 * (k[soll == i] != i) > 0):.0%}" for i, z in enumerate(ziele, 1)))
if __name__ == "__main__":
    ordner = pathlib.Path(sys.argv[1]); ordner.mkdir(exist_ok=True); x, y, nr, lage = erzeuge(ordner, 1); print({n: len(set(nr[y == i])) for i, n in enumerate(sorten.NAMEN)})
    alltag = np.isin(nr, ALLTAG); je = np.bincount(y, minlength=len(sorten.NAMEN)); gewicht = (1 + 7 * alltag) / np.sqrt(je[y]); fehlt = set(ALLTAG) - set(nr); print("Häufige Teile ohne Bild:", sorted(fehlt))
    fremd = np.array([hash_ % 5 == 0 for hash_ in (sum(map(ord, n)) * 7919 for n in nr)]); pruef = lage >= 8      # ganze Teile bzw. einzelne Lagen, die das Netz nie gesehen hat
    def probe(was, lern, test):
        datei = ordner / f"probe-{was}.npz"; np.savez(datei, **lerne(x[lern], y[lern], gewicht[lern])); netz = sorten.Netz(datei)
        pruefe(netz, x[test], y[test], f"{was}, alle Teile"); pruefe(netz, x[test & alltag], y[test & alltag], f"{was}, häufige Teile")
    probe("neue-Lagen", ~pruef, pruef); probe("fremde-Teile", ~fremd, fremd)
    np.savez_compressed(HIER.parent / "pi" / "sorten.npz", **lerne(x, y, gewicht)); beispiele(HIER.parent / "pi" / "test_sorten.jpg"); print("\npi/sorten.npz und pi/test_sorten.jpg geschrieben")
