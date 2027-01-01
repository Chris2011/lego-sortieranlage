# LEGO-Sortierturm / LEGO sorting tower

Eine Sortiermaschine aus 1358 LEGO-Teilen, mit Anleitung, Kaufliste, Video und Programm. / A sorting machine made of 1358 LEGO parts, with instructions, shopping list, video and software.

| | |
|---|---|
| Tempo (berechnet) / speed (calculated) | rund 35 Teile/min, davon rund 13 gleich richtig, Rest Rücklauf / about 35 parts per min, about 13 right first time, the rest returns |
| Größe / size | 66 × 62 cm, 63 cm hoch / high |
| Motoren / motors | 2 kleine Servos, 1 Rüttelmotor / 2 small servos, 1 vibration motor |
| Kosten (teils geschätzt) / cost (partly estimated) | 510–640 €, ohne Rechner und ESP32 / without computer and ESP32 |

Oben zieht ein langsames Band den Haufen auseinander. Die Teile fallen in eine schräge Rüttelrinne und wandern darin in einer Reihe zum Auslauf, die Kamera erkennt sie dabei. Von dort fallen sie direkt auf eine Rutsche, die sich zur passenden Schachtel dreht, ganz ohne Trichter. Liegen zwei Teile zu dicht beieinander, gehen beide in den Rücklauf: immer nur ein Teil auf einmal.

At the top, a slow belt spreads the pile out. The parts drop into a sloping vibrating trough and travel to its outlet in a row while the camera recognises them. From there they drop straight onto a chute that turns to the right box, without any funnel. If two parts lie too close together, both go to the return box: only one part at a time.

[![Ausschnitt aus dem Video: Der Turm sortiert / clip from the video: the tower sorting](bilder/turm-sortieren.gif)](out/lego-sortierturm-de.mp4)

Ganzes Video: [Deutsch](out/lego-sortierturm-de.mp4) · Full video: [English](out/lego-sortierturm-en.mp4)

| Der Turm / the tower | Erkennen in der Rüttelrinne / recognition in the vibrating trough |
|---|---|
| ![Der ganze Turm](bilder/turm.jpg) | ![Rüttelrinne von oben, mit Schachtelnummern](bilder/turm-erkennen.jpg) |

In einer Physikrechnung mit 312 vereinfachten Teilen: 117 richtig, 179 im Rücklauf, 14 in einer falschen Schachtel, 2 daneben; in der Rinne blieb keines hängen. Noch nicht real gebaut. Ob der Rüttelmotor stark genug ist, zeigt erst ein Versuch mit der Rinne. / In a physics calculation with 312 simplified parts: 117 correct, 179 returned, 14 in a wrong box, 2 missed; none got stuck in the trough. Not yet built for real. Only a trial with the trough will show whether the vibration motor is strong enough.

## Dateien / files

| | |
|---|---|
| Anleitung / instructions | [Sortierturm-Bauanleitung-DE.pdf](Sortierturm-Bauanleitung-DE.pdf), [Sorting-Tower-Instructions-EN.pdf](Sorting-Tower-Instructions-EN.pdf) |
| Kaufliste / shopping list (DE) | [Kaufliste-Sortierturm-DE.pdf](Kaufliste-Sortierturm-DE.pdf), für BrickLink / for BrickLink: [bricklink-turm-farbe-egal.xml](bricklink-turm-farbe-egal.xml), [bricklink-turm-wie-im-bild.xml](bricklink-turm-wie-im-bild.xml); ohne BlueBrixx / without BlueBrixx: [bricklink-turm-alles-lego.xml](bricklink-turm-alles-lego.xml) |
| BrickLink Studio | [lego-sortierturm.mpd](lego-sortierturm.mpd) |
| Programm / program | `pi/turm_sortieren.py`, Regeln / rules: `pi/regeln.json` |
| Regelseite im Browser / rules page | auf dem Rechner / on the computer: `python3 pi/server.py`, dann / then `http://<Name des Rechners>:8080`. Ohne Anmeldung, nur im Heimnetz. / No login, home network only. |
| ESP32-Sketch (Arduino-Core 3.x) | `firmware/lego_sortierturm/` |

## Neu erzeugen, in dieser Reihenfolge / rebuild, in this order

- `python werkzeug/turm.py`, Prüfung / check: `python werkzeug/pruefen.py turm` (`pip install numpy python-fcl`, braucht BrickLink Studio oder `LDRAW=<Pfad>` / needs BrickLink Studio or `LDRAW=<path>`)
- Physik / physics: `python werkzeug/turm_simulation.py 12`, für den Film / for the video: `… film` (`pip install mujoco==2.3.7`)
- Tests: `python pi/test_turm.py befehle.txt` (`pip install numpy opencv-python-headless`), dann in `firmware/`: `g++ -std=c++20 -Iattrappe -Ilego_sortierturm test_turm.cpp -o test_turm && ./test_turm ../befehle.txt`
- Regelseite: Quellen in `regelseite/` (Vue), dort `npm install` und `npm run build:pi` (schreibt `pi/web`); Test: `python pi/test_server.py`
- Film: in `video/` `npm install`, `bash film.sh Turm`; Bilder der Anleitung: `npx remotion render src/index.jsx Schritte-turm <Ordner>/schritte --sequence --image-format=jpeg` und ebenso `Teile-turm <Ordner>/teile`, `titel.jpg` und `einbau.jpg` dazulegen, dann (`pip install pymupdf`, Google Chrome) `python werkzeug/anleitung.py <Ordner> turm` und `python werkzeug/kaufliste.py <Ordner> turm`
- Einzelne Filmbilder schnell ansehen: in `video/` `node werkbank.mjs <Bündel> Turm3D <Präfix> 60,700 0.5`

## Hinweise / notes

- Modelle der Steine: [LDraw-Bibliothek](https://www.ldraw.org), CC BY 2.0, umgewandelt für Bilder und Video. / Brick models: LDraw library, CC BY 2.0, converted for pictures and video.
- Regelseite: eigene Lizenz in `regelseite/LICENSE`. / Rules page: own licence.
- LEGO® ist eine Marke der LEGO Gruppe, die dieses Projekt weder sponsert noch unterstützt. / LEGO® is a trademark of the LEGO Group, which does not sponsor or endorse this project.
