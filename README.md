# LEGO-Sortieranlage / LEGO sorting plant

Zwei Anlagen zur Wahl, beide komplett mit Anleitung, Kaufliste, Video und Programm. / Two machines to choose from, each with instructions, shopping list, video and software.

| | [Anlage mit Arm / with arm](#anlage-mit-arm--plant-with-arm) | [Sortierturm / sorting tower](#sortierturm-ohne-arm--sorting-tower-without-arm) |
|---|---|---|
| Verteilen / distributing | Schwenkarm mit Greifer / swivel arm with gripper | Drehrutsche / rotating chute |
| Tempo (berechnet) / speed (calculated) | 9–11 Teile/min | rund 35 Teile/min, davon rund 13 gleich richtig, Rest Rücklauf / about 35 parts per min, about 13 right first time, the rest returns |
| Größe / size | 84 × 84 × 39 cm | 66 × 62 cm, 63 cm hoch / high |
| LEGO-Teile / parts | 1141 | 1358 |
| Motoren / motors | 7 Servos (2 stark / strong) | 2 kleine Servos, 1 Rüttelmotor / 2 small servos, 1 vibration motor |
| Kosten (teils geschätzt) / cost (partly estimated) | 620–740 € | 510–640 € |

## Anlage mit Arm / plant with arm

Eine Sortiermaschine aus 1141 LEGO-Teilen. Du kippst einen Haufen Steine hinein, zwei Bänder ziehen ihn auseinander, eine Kamera erkennt jedes Teil und ein Schwenkarm legt es in die passende Schachtel.

A sorting machine made of 1141 LEGO parts. Tip in a pile of bricks: two belts spread them out, a camera recognises each part and a swivel arm puts it into the right box.

![Die ganze Anlage / the whole plant](bilder/anlage.jpg)

**Digital geprüft, noch nicht real gebaut. / Checked digitally, not yet built for real.**

### Video

[![Ausschnitt aus dem Video: Die Anlage sortiert / clip from the video: the plant sorting](bilder/sortieren.gif)](out/lego-sortieranlage-de.mp4)

Ganzes Video: [Deutsch](out/lego-sortieranlage-de.mp4) · Full video: [English](out/lego-sortieranlage-en.mp4)

| Vorsortieren ohne Kamera / pre-sorting without a camera | Greifen / gripping |
|---|---|
| ![Schlitze 42, 28 und 22 mm](bilder/vorsortieren.jpg) | ![Greifer über dem Band](bilder/greifer.jpg) |

### Bauen / build

Gesamtkosten etwa 620 bis 740 €, teils geschätzt (Stand 30.12.2026), ohne Rechner und ESP32. Als Rechner reicht ein Raspberry Pi 3 oder 4 oder ein PC mit Linux und USB-Kamera. / Total cost about €620 to €740, partly estimated, without computer and ESP32. A Raspberry Pi 3 or 4, or a Linux PC with a USB camera, will do.

| Teile zum Abhaken / parts to tick off | Anschlüsse / connections |
|---|---|
| ![Teileliste](bilder/teile.png) | ![Anschlüsse an Raspberry Pi und ESP32](bilder/anschluesse.png) |

> **Achtung:** Der Arm ist kräftig und kann Finger quetschen. Der Turm braucht 700 g Ballast und muss im Bandrahmen eingehängt sein, sonst kippt er. Netzteil nur über eine Steckdosenleiste mit Schalter betreiben. Kinder nur mit Erwachsenen. / **Warning:** the arm is strong and can pinch fingers. The tower needs 700 g of ballast and must be hooked into the belt frame, or it may tip. Use a switched power strip. Children only with adults.

## Sortierturm ohne Arm / sorting tower without arm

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
| Turm: Anleitung / tower: instructions | [Sortierturm-Bauanleitung-DE.pdf](Sortierturm-Bauanleitung-DE.pdf), [Sorting-Tower-Instructions-EN.pdf](Sorting-Tower-Instructions-EN.pdf) |
| Turm: Kaufliste / tower: shopping list (DE) | [Kaufliste-Sortierturm-DE.pdf](Kaufliste-Sortierturm-DE.pdf), für BrickLink / for BrickLink: [bricklink-turm-farbe-egal.xml](bricklink-turm-farbe-egal.xml), [bricklink-turm-wie-im-bild.xml](bricklink-turm-wie-im-bild.xml); ohne BlueBrixx / without BlueBrixx: [bricklink-turm-alles-lego.xml](bricklink-turm-alles-lego.xml) |
| Turm: BrickLink Studio, ESP32, Programm / program | [lego-sortierturm.mpd](lego-sortierturm.mpd), `firmware/lego_sortierturm/`, `pi/turm_sortieren.py` |
| Anleitung / instructions | [Sortieranlage-Bauanleitung-DE.pdf](Sortieranlage-Bauanleitung-DE.pdf), [Sorting-Plant-Instructions-EN.pdf](Sorting-Plant-Instructions-EN.pdf) |
| Kaufliste / shopping list (DE) | [Kaufliste-DE.pdf](Kaufliste-DE.pdf), für BrickLink / for BrickLink: [bricklink-farbe-egal.xml](bricklink-farbe-egal.xml), [bricklink-wie-im-bild.xml](bricklink-wie-im-bild.xml); ohne BlueBrixx / without BlueBrixx: [bricklink-alles-lego.xml](bricklink-alles-lego.xml) |
| Video | [out/lego-sortieranlage-de.mp4](out/lego-sortieranlage-de.mp4), [out/lego-sortieranlage-en.mp4](out/lego-sortieranlage-en.mp4) |
| BrickLink Studio | [lego-sortieranlage.mpd](lego-sortieranlage.mpd) |
| Regelseite im Browser / rules page | auf dem Rechner / on the computer: `python3 pi/server.py`, dann / then `http://<Name des Rechners>:8080`. Ohne Anmeldung, nur im Heimnetz. / No login, home network only. |
| Raspberry Pi oder PC: Erkennung, Regeln, Ablauf / recognition, rules, sequence | `pi/` (Regeln / rules: `pi/regeln.json`) |
| ESP32-Sketch (Arduino-Core 3.x) | `firmware/lego_sortieranlage/` |

## Neu erzeugen, in dieser Reihenfolge / rebuild, in this order

- Turm / tower: `python werkzeug/turm.py`, Prüfung `python werkzeug/pruefen.py turm`, Physik `python werkzeug/turm_simulation.py 12`, für den Film `… film`; Tests `python pi/test_turm.py befehle.txt`, dann in `firmware/`: `g++ -std=c++20 -Iattrappe -Ilego_sortierturm test_turm.cpp -o test_turm && ./test_turm ../befehle.txt`. Film, Bilder, Anleitung und Kaufliste wie unten, mit `bash film.sh Turm`, `Schritte-turm`, `Teile-turm` und dem Zusatz `turm`, zum Beispiel `python werkzeug/anleitung.py <Ordner> turm`

- `python werkzeug/anlage.py`, `python werkzeug/film_anlage.py`, Prüfung: `python werkzeug/pruefen.py` (`pip install numpy python-fcl`, braucht BrickLink Studio oder `LDRAW=<Pfad>` / needs BrickLink Studio or `LDRAW=<path>`)
- Physik der Schlitztreppe / slot staircase physics: `python werkzeug/schlitz_simulation.py 130`, für den Film / for the video: `… film` (`pip install mujoco==2.3.7`)
- Tests: `python pi/test_pi.py wege.txt` (`pip install numpy opencv-python-headless`), dann in `firmware/`: `g++ -std=c++20 -Iattrappe -Ilego_sortieranlage test_anlage.cpp -o test_anlage && ./test_anlage ../wege.txt`
- Regelseite: Quellen in `regelseite/` (Vue), dort `npm install` und `npm run build:pi` (schreibt `pi/web`); Test: `python pi/test_server.py`
- Film: in `video/` `npm install`, `bash film.sh`; Bilder der Anleitung: `npx remotion render src/index.jsx Schritte-anlage <Ordner>/schritte --sequence --image-format=jpeg` und ebenso `Teile-anlage <Ordner>/teile`, `titel.jpg` und `einbau.jpg` dazulegen, dann (`pip install pymupdf`, Google Chrome) `python werkzeug/anleitung.py <Ordner>` und `python werkzeug/kaufliste.py <Ordner>`
- Einzelne Filmbilder schnell ansehen: in `video/` `node werkbank.mjs <Bündel> Anlage3D <Präfix> 60,700 0.5`

## Hinweise / notes

- Modelle der Steine: [LDraw-Bibliothek](https://www.ldraw.org), CC BY 2.0, umgewandelt für Bilder und Video. / Brick models: LDraw library, CC BY 2.0, converted for pictures and video.
- Regelseite: eigene Lizenz in `regelseite/LICENSE`. / Rules page: own licence.
- LEGO® ist eine Marke der LEGO Gruppe, die dieses Projekt weder sponsert noch unterstützt. / LEGO® is a trademark of the LEGO Group, which does not sponsor or endorse this project.
