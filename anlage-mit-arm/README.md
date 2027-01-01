# LEGO-Sortieranlage mit Arm / LEGO sorting plant with arm

Eine Sortiermaschine aus 1141 LEGO-Teilen. Du kippst einen Haufen Steine hinein, zwei Bänder ziehen ihn auseinander, eine Kamera erkennt jedes Teil und ein Schwenkarm legt es in die passende Schachtel.

A sorting machine made of 1141 LEGO parts. Tip in a pile of bricks: two belts spread them out, a camera recognises each part and a swivel arm puts it into the right box.

![Die ganze Anlage / the whole plant](bilder/anlage.jpg)

9–11 Teile/min, 84 × 84 × 39 cm, 7 Servos (berechnet). / 9–11 parts/min, 84 × 84 × 39 cm, 7 servos (calculated).

**Digital geprüft, noch nicht real gebaut. / Checked digitally, not yet built for real.**

## Video

[![Ausschnitt aus dem Video: Die Anlage sortiert / clip from the video: the plant sorting](bilder/sortieren.gif)](lego-sortieranlage-de.mp4)

Ganzes Video: [Deutsch](lego-sortieranlage-de.mp4) · Full video: [English](lego-sortieranlage-en.mp4)

| Vorsortieren ohne Kamera / pre-sorting without a camera | Greifen / gripping |
|---|---|
| ![Schlitze 42, 28 und 22 mm](bilder/vorsortieren.jpg) | ![Greifer über dem Band](bilder/greifer.jpg) |

## Bauen / build

Gesamtkosten etwa 620 bis 740 €, teils geschätzt (Stand 30.12.2026), ohne Rechner und ESP32. Als Rechner reicht ein Raspberry Pi 3 oder 4 oder ein PC mit Linux und USB-Kamera. / Total cost about €620 to €740, partly estimated, without computer and ESP32. A Raspberry Pi 3 or 4, or a Linux PC with a USB camera, will do.

| Teile zum Abhaken / parts to tick off | Anschlüsse / connections |
|---|---|
| ![Teileliste](bilder/teile.png) | ![Anschlüsse an Raspberry Pi und ESP32](bilder/anschluesse.png) |

> **Achtung:** Der Arm ist kräftig und kann Finger quetschen. Der Turm braucht 700 g Ballast und muss im Bandrahmen eingehängt sein, sonst kippt er. Netzteil nur über eine Steckdosenleiste mit Schalter betreiben. Kinder nur mit Erwachsenen. / **Warning:** the arm is strong and can pinch fingers. The tower needs 700 g of ballast and must be hooked into the belt frame, or it may tip. Use a switched power strip. Children only with adults.

## Dateien / files

| | |
|---|---|
| Anleitung / instructions | [Sortieranlage-Bauanleitung-DE.pdf](Sortieranlage-Bauanleitung-DE.pdf), [Sorting-Plant-Instructions-EN.pdf](Sorting-Plant-Instructions-EN.pdf) |
| Kaufliste / shopping list (DE) | [Kaufliste-DE.pdf](Kaufliste-DE.pdf), für BrickLink / for BrickLink: [bricklink-farbe-egal.xml](bricklink-farbe-egal.xml), [bricklink-wie-im-bild.xml](bricklink-wie-im-bild.xml); ohne BlueBrixx / without BlueBrixx: [bricklink-alles-lego.xml](bricklink-alles-lego.xml) |
| BrickLink Studio | [lego-sortieranlage.mpd](lego-sortieranlage.mpd) |
| Programm und Werkzeuge, gemeinsam mit dem Turm / software and tools, shared with the tower | im Hauptordner / in the main folder: `pi/sortieren.py`, `firmware/lego_sortieranlage/`, `werkzeug/`, `video/` |

## Neu erzeugen, in dieser Reihenfolge / rebuild, in this order

Alle Befehle im Hauptordner. / Run all commands in the main folder.

- `python werkzeug/anlage.py`, `python werkzeug/film_anlage.py`, Prüfung / check: `python werkzeug/pruefen.py`
- Physik der Schlitztreppe / slot staircase physics: `python werkzeug/schlitz_simulation.py 130`, für den Film / for the video: `… film`
- Tests: `python pi/test_pi.py wege.txt`, dann in `firmware/`: `g++ -std=c++20 -Iattrappe -Ilego_sortieranlage test_anlage.cpp -o test_anlage && ./test_anlage ../wege.txt`
- Film in `video/`: `bash film.sh`; Bilder, Anleitung und Kaufliste wie beim [Turm](../README.md), mit `Schritte-anlage`, `Teile-anlage` und ohne den Zusatz `turm`
