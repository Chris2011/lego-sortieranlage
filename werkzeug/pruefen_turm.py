"""Bewegungs- und Kraftprüfung für den Sortierturm, aufgerufen von pruefen.py."""
import collections, math
import fcl, numpy as np
import turm as A

def gewicht(t):
    """Gramm, aus dem Kasten geschätzt: Stein rund 45 % voll, Schrägen 35 %."""
    a, b = A.M.L.bbox(t["nr"] + ".dat"); a = a.copy(); a[1] = max(a[1], 0); return float(np.prod((b - a) * .04)) * 1.05 * (.35 if t["nr"] in ("3037", "3038", "3039", "3040b", "3046") else .45)

def los(P, obj, treffer, fehler, text):
    dreh = [t for t in P if t["gruppe"] == "t1"]; rest = [t for t in P if t["gruppe"] != "t1"]
    # 1. Rutsche einmal über den ganzen Servoweg drehen, dazu 4° Reserve
    nah = [(t, obj(t)) for t in rest if (t["b"][[0, 2]] > np.array([A.AX, A.AZ]) - 420).all() and (t["a"][[0, 2]] < np.array([A.AX, A.AZ]) + 420).all() and t["a"][1] < 660]; gef = collections.defaultdict(list); winkel = range(-135, 136, 3)
    for w in winkel:
        z = A.kette(w)
        for t in dreh:
            m = z @ t["m"]; o = obj(t, m); a, b = t["a"], t["b"]
            for q, qo in nah:
                if q["b"][1] <= a[1] or q["a"][1] >= b[1]: continue
                if q["nr"] == "geekservo" and t["nr"] == "3941" or {q["nr"], t["nr"]} == {"18938", "18939"}: continue      # Achse im Kreuzloch; Drehkranz ist ineinander gerastet
                if treffer(o, qo): gef[text(t), text(q)].append(w)
    for (a, b), v in gef.items(): fehler.append(f"Rutsche: {a} trifft {b} bei {v[0]} bis {v[-1]}°")
    print(f"Rutsche: {len(winkel)} Stellungen, {'frei' if not gef else 'KOLLISION'}")
    # 2. Schachteln: frei von Beinen und voneinander, Rand unter der Rutsche
    f = [t for t in P if t["nr"] == "fach"]
    for i, t in enumerate(f):
        for q in f[:i] + [q for q in rest if q["nr"] != "fach" and q["a"][1] < A.FACH[1]]:
            if treffer(obj(t), obj(q)): fehler.append(f"Schachtel {i + 1} trifft {text(q)}")
    unten = min(t["a"][1] for t in dreh if t["a"][2] > A.AZ + 100); print(f"Rutsche {(unten - A.FACH[1]) * .4:.1f} mm über dem Schachtelrand")
    if unten < A.FACH[1] + 8: fehler.append("Rutsche streift die Schachteln")
    # 3. Antriebe
    for n, a, b, soll_v in (("Band", (20, A.HA + 296), (A.ZUF[1], A.HA + A.YR1), 2),):
        zahn = [{"3647": 8, "94925": 16, "3648b": 24, "3649": 40}[t["nr"]] for g in (a, b) for t in P if t["nr"] in ("3647", "94925", "3648b", "3649") and np.hypot(t["m"][0, 3] - g[0], t["m"][1, 3] - g[1]) < 1]
        d, soll = math.dist(a, b), sum(zahn) * 1.25; tempo = 52 / 60 * zahn[0] / zahn[1] * 2 * math.pi * (A.WR + 2) * .04
        print(f"{n}: Zähne {zahn[0]}:{zahn[1]}, Achsabstand {d:.1f} (Soll {soll:.0f}), höchstens {tempo:.1f} cm/s, gebraucht {soll_v}; Zugkraft am Gurt {500 * zahn[1] / zahn[0] / ((A.WR + 2) * .04):.0f} g")
        if not -.3 <= d - soll <= 1.2: fehler.append(f"{n}: Zahnräder greifen nicht")
        if tempo < soll_v * 1.2: fehler.append(f"{n}: zu langsam")
    # 4. Servo der Rutsche: Trägheit bei 1000 Grad/s²
    m = traeg = 0
    for t in dreh:
        g = gewicht(t); mitte = (t["a"] + t["b"]) / 2; m += g; traeg += g * ((mitte[0] - A.AX) ** 2 + (mitte[2] - A.AZ) ** 2 + ((t["b"] - t["a"])[[0, 2]] ** 2).sum() / 12) * .0016
    kraft = traeg * math.radians(1000) / 981; print(f"Rutsche: {m:.0f} g, Drehmoment beim Schwenken {kraft:.0f} von 500 g·cm")
    if kraft > 325: fehler.append("Servo der Rutsche über 65 % belastet")
    # 5. Rüttelrinne: Schwung, Luft ringsum (ohne die Moosgummis), Unterseite nahe an den Säulen
    r = [t for t in P if t["gruppe"] == "r1"]; mr = sum(gewicht(t) for t in r if t["nr"] not in A.M.eigen) + 25; hub = 90 / mr
    print(f"Rinne: {mr:.0f} g mit Motor; Unwucht 90 g·mm ergibt {hub:.2f} mm Hub")
    if not .25 < hub < .7: fehler.append("Rinne zu schwer oder zu leicht für den Motor")
    for t in r:
        for q in P:
            if q["gruppe"] == "r1" or q["nr"] == "puffer" or not ((q["a"] < t["b"] + 6).all() and (q["b"] > t["a"] - 6).all()): continue
            luft = fcl.distance(obj(t), obj(q), fcl.DistanceRequest(), fcl.DistanceResult())
            if luft < 5: fehler.append(f"Rinne stößt an: {text(t)} / {text(q)}, {luft * .4:.1f} mm")
    # 6. Standfestigkeit: Schwerpunkt gegen die Verbindungslinien der äußeren Beinkanten; alles, was auf dem Tisch steht und nicht verbunden ist, zählt nicht
    k = [(gewicht(t), (t["a"] + t["b"]) / 2) for t in P if t["nr"] not in A.M.eigen]; g = sum(a for a, _ in k); s = sum(a * b for a, b in k) / g
    ecken = np.array([(-600, -440), (220, -440), (220, 200), (-600, 440)], float); kanten = np.roll(ecken, -1, 0) - ecken; d = s[[0, 2]] - ecken; kante = float(((kanten[:, 0] * d[:, 1] - kanten[:, 1] * d[:, 0]) / np.linalg.norm(kanten, axis=1)).min())
    print(f"Gewicht ohne Elektronik {g:.0f} g, Schwerpunkt x {s[0]:.0f}, z {s[2]:.0f}, Höhe {s[1] * .4:.0f} mm, kippt erst ab {math.degrees(math.atan2(kante, s[1])):.0f}° Neigung")
    if math.atan2(kante, s[1]) < math.radians(15): fehler.append("Turm kippt zu leicht")
