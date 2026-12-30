# LEGO-Sortieranlage / LEGO sorting plant

Eine Sortiermaschine aus 1142 LEGO-Teilen. Du kippst einen Haufen Steine hinein, zwei Bänder ziehen ihn auseinander, eine Kamera erkennt jedes Teil und ein Schwenkarm legt es in die passende Schachtel.

A sorting machine made of 1142 LEGO parts. Tip in a pile of bricks: two belts spread them out, a camera recognises each part and a swivel arm puts it into the right box.

![Die ganze Anlage / the whole plant](bilder/anlage.jpg)

**Digital geprüft, noch nicht real gebaut. / Checked digitally, not yet built for real.**

## Video

[![Ausschnitt aus dem Video: Die Anlage sortiert / clip from the video: the plant sorting](bilder/sortieren.gif)](out/lego-sortieranlage-de.mp4)

Ganzes Video: [Deutsch](out/lego-sortieranlage-de.mp4) · Full video: [English](out/lego-sortieranlage-en.mp4)

| Vorsortieren ohne Kamera / pre-sorting without a camera | Greifen / gripping |
|---|---|
| ![Schlitze 42, 28 und 22 mm](bilder/vorsortieren.jpg) | ![Greifer über dem Band](bilder/greifer.jpg) |

## Bauen / build

Gesamtkosten etwa 620 bis 750 €, teils geschätzt (Stand 30.12.2026), ohne Rechner und ESP32. Als Rechner reicht ein Raspberry Pi 3 oder 4 oder ein PC mit Linux und USB-Kamera. / Total cost about €620 to €750, partly estimated, without computer and ESP32. A Raspberry Pi 3 or 4, or a Linux PC with a USB camera, will do.

| Teile zum Abhaken / parts to tick off | Anschlüsse / connections |
|---|---|
| ![Teileliste](bilder/teile.png) | ![Anschlüsse an Raspberry Pi und ESP32](bilder/anschluesse.png) |

> **Achtung:** Der Arm ist kräftig und kann Finger quetschen. Der Turm braucht 700 g Ballast und muss im Bandrahmen eingehängt sein, sonst kippt er. Netzteil nur über eine Steckdosenleiste mit Schalter betreiben. Kinder nur mit Erwachsenen. / **Warning:** the arm is strong and can pinch fingers. The tower needs 700 g of ballast and must be hooked into the belt frame, or it may tip. Use a switched power strip. Children only with adults.

## Dateien / files

| | |
|---|---|
| Anleitung / instructions | [Sortieranlage-Bauanleitung-DE.pdf](Sortieranlage-Bauanleitung-DE.pdf), [Sorting-Plant-Instructions-EN.pdf](Sorting-Plant-Instructions-EN.pdf) |
| Kaufliste / shopping list (DE) | [Kaufliste-DE.pdf](Kaufliste-DE.pdf), für BrickLink / for BrickLink: [bricklink-farbe-egal.xml](bricklink-farbe-egal.xml), [bricklink-wie-im-bild.xml](bricklink-wie-im-bild.xml); ohne BlueBrixx / without BlueBrixx: [bricklink-alles-lego.xml](bricklink-alles-lego.xml) |
| Video | [out/lego-sortieranlage-de.mp4](out/lego-sortieranlage-de.mp4), [out/lego-sortieranlage-en.mp4](out/lego-sortieranlage-en.mp4) |
| BrickLink Studio | [lego-sortieranlage.mpd](lego-sortieranlage.mpd) |
| Regelseite im Browser / rules page | auf dem Rechner / on the computer: `python3 pi/server.py`, dann / then `http://<Name des Rechners>:8080`. Ohne Anmeldung, nur im Heimnetz. / No login, home network only. |
| Raspberry Pi oder PC: Erkennung, Regeln, Ablauf / recognition, rules, sequence | `pi/` (Regeln / rules: `pi/regeln.json`) |
| ESP32-Sketch (Arduino-Core 3.x) | `firmware/lego_sortieranlage/` |

## Neu erzeugen, in dieser Reihenfolge / rebuild, in this order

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
