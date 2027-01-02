"""Test der Sortenerkennung ohne Hardware: python test_sorten.py
test_sorten.jpg zeigt je Sorte zwei gezeichnete Teile in der vorderen Hälfte der Rinne (werkzeug/sorten_lernen.py)."""
import pathlib, time
import cv2
import numpy as np
import sehen, sorten
import turm_sortieren as W

def pruefe_schachteln():
    p = lambda **w: [w.get(n[:3], 0.) for n in sorten.NAMEN]
    s = sorten.schachtel; assert s(p(Zah=.9), "trennen") == 1 and s(p(Zah=.9), "technic") == 4 and s(p(Zah=.9), "normal") == 6
    assert s(p(Ste=.5, Pla=.45), "trennen") == 2 and s(p(Ste=.5, Pla=.45), "normal") == 6, "Stein oder Platte: sicher normal, aber die Sorte ist offen"
    assert s(p(Son=.8), "trennen") == 3 and s(p(Son=.5, Zah=.5), "trennen") == 6 and s(p(Tec=.9), "trennen") == 1 and s(p(Tec=.9), "technic") == 6
    assert all(len(z) <= 5 for z in sorten.DURCHGAENGE.values()) and sorten.beschriftung("trennen")[0] == "Technic" and sorten.beschriftung(None) == []
def pruefe_bilder():
    """Dieselben Bilder durch das Hauptprogramm: Ausschnitt, Erkennung, Schachtel."""
    tafel = cv2.imread(str(pathlib.Path(__file__).parent / "test_sorten.jpg")); h, b = W.FELD[1] * sehen.PX, (W.FELD[0] - 150) * sehen.PX; gut = falsch = 0; zeit = 0.
    leer = np.zeros((h, W.FELD[0] * sehen.PX), "uint8"); leer[: 2 * sehen.PX] = 255
    for i, name in enumerate(sorten.NAMEN):
        for j in (0, 1):
            foto = np.full((h, W.FELD[0] * sehen.PX, 3), (150, 40, 200), "uint8"); foto[:, 150 * sehen.PX:] = tafel[i * h: i * h + h, j * b: j * b + b]
            for d in ("trennen", "normal" if sorten.GRUPPE[i] == "normal" else "technic"):
                t = W.Turm.__new__(W.Turm); t.H, t.ton, t.durchgang, t.netz = np.eye(3), 159, d, NETZ; t.gurt = cv2.erode(cv2.bitwise_not(leer), np.ones((5, 5), "uint8"))
                t0 = time.perf_counter(); f, _ = t.auswerten(foto); zeit = max(zeit, time.perf_counter() - t0); assert len(f) == 1, (name, j, f)
                ziele = sorten.DURCHGAENGE[d]; soll = next((k for k, z in enumerate(ziele, 1) if z in (name, sorten.GRUPPE[i])), 6); ok = f[0][2] == soll; gut += ok
                if not ok: falsch += f[0][2] != 6; print(f"  {name} {j + 1}, {d}: Schachtel {f[0][2]} statt {soll}")
    print(f"Sorten: {gut} von {len(sorten.NAMEN) * 4} richtig, {falsch} in falscher Schachtel, langsamstes Bild {zeit * 1000:.0f} ms"); assert gut >= 38 and falsch <= 3

if __name__ == "__main__":
    NETZ = sorten.Netz(); pruefe_schachteln(); pruefe_bilder(); print("Sortenerkennung: alle Tests bestanden.")
