"""Kleiner LDraw-Leser: Teile auflösen, Dreiecke und Bounding-Box liefern. LDU: 20 = 1 Noppe, 8 = 1 Platte, -y = oben."""
import os, functools
import numpy as np
ROOT = os.environ.get("LDRAW", "C:/Program Files/Studio 2.0/ldraw")
DIRS = ["parts", "p", "UnOfficial/parts", "UnOfficial/p"]

@functools.lru_cache(None)
def lines(name):
    name = name.replace("\\", "/").lower()
    for d in DIRS:
        try:
            with open(f"{ROOT}/{d}/{name}", encoding="utf8", errors="replace") as f:
                return [l.split() for l in f if l.strip()]
        except FileNotFoundError:
            pass
    raise FileNotFoundError(name)

@functools.lru_cache(None)
def tris(name):
    out = []
    for t in lines(name):
        if t[0] == "1":
            v = list(map(float, t[2:14]))
            m = np.array(v[3:]).reshape(3, 3)
            sub = tris(" ".join(t[14:]))
            if len(sub): out.append(sub @ m.T + v[:3])
        elif t[0] in "34" and len(t) >= 11:
            p = np.array(list(map(float, t[2:2 + 3 * int(t[0])]))).reshape(-1, 3)
            out.append(p[[0, 1, 2]][None])
            if t[0] == "4": out.append(p[[0, 2, 3]][None])
    return np.concatenate(out) if out else np.zeros((0, 3, 3))

def bbox(name):
    p = tris(name).reshape(-1, 3)
    return p.min(0), p.max(0)

def prims(name, words, m=np.eye(3), o=np.zeros(3)):
    """Positionen von Primitiven (z.B. peghole, axlehol) samt Achse."""
    for t in lines(name):
        if t[0] != "1": continue
        v = list(map(float, t[2:14])); sub = " ".join(t[14:]).lower()
        m2 = m @ np.array(v[3:]).reshape(3, 3); o2 = o + m @ np.array(v[:3])
        if any(w in sub for w in words): yield sub, o2.round(2).tolist(), (m2 @ [0, 1, 0]).round(2).tolist()
        else:
            yield from prims(sub, words, m2, o2)

@functools.lru_cache(None)
def kanten(name):
    """Sichtbare Kantenlinien (Zeilentyp 2)."""
    out = []
    for t in lines(name):
        if t[0] == "1":
            v = list(map(float, t[2:14])); sub = kanten(" ".join(t[14:]))
            if len(sub): out.append(sub @ np.array(v[3:]).reshape(3, 3).T + v[:3])
        elif t[0] == "2":
            out.append(np.array(list(map(float, t[2:8]))).reshape(1, 2, 3))
    return np.concatenate(out) if out else np.zeros((0, 2, 3))
