# LEGO sorting tower

A sorting machine made of 1358 LEGO parts, with instructions, shopping list, video and software.

| | |
|---|---|
| Speed (calculated) | about 35 parts per minute, about 13 right first time, most of the rest goes to the return box |
| Size | 66 × 62 cm, 63 cm high |
| Motors | 2 small servos, 1 vibration motor |
| Cost (partly estimated) | €510–640, without computer and ESP32 |

At the top, a slow belt spreads the pile out. The parts drop into a sloping vibrating trough and travel to its outlet in a row while the camera recognises them. From there they drop straight onto a chute that turns to the right box, without any funnel. If two parts lie too close together, both go to the return box: only one part at a time.

[![Clip from the video: the tower sorting](bilder/turm-sortieren.gif)](out/lego-sortierturm-en.mp4)

Full video: [English](out/lego-sortierturm-en.mp4) · [German](out/lego-sortierturm-de.mp4)

| The tower | Recognition in the vibrating trough |
|---|---|
| ![The whole tower](bilder/turm.jpg) | ![Vibrating trough from above, with box numbers](bilder/turm-erkennen.jpg) |

**Not yet built for real.** In a physics calculation with 312 simplified parts, 117 were sorted correctly, 179 were returned, 14 landed in a wrong box and 2 missed the boxes; none got stuck in the trough. Only a trial with the trough will show whether the vibration motor is strong enough.

## Technic and regular parts, in several passes

Groups follow the BrickLink categories. Box 6 takes returns and everything the camera is unsure about.

| Box | 1. `turm_sortieren.py trennen` | 2. `turm_sortieren.py technic` | 3. `turm_sortieren.py normal` |
|---|---|---|---|
| 1 | Technic | liftarms, Technic bricks | bricks |
| 2 | regular parts | pins and connectors | plates |
| 3 | special shapes (neither of the two) | axles | tiles |
| 4 | – | gears | slopes |
| 5 | – | panels | round parts |
| Common parts: right / wrong box | 88% / 1% | 86% / 2% | 70% / 2% |
| All parts: right / wrong box | 63% / 7% | 74% / 2% | 53% / 4% |

Learned and checked only with pictures drawn from 3D shapes, one part at a time, **not with real photos**. The rest goes to box 6 and can be loaded again.

## Files

| | |
|---|---|
| Instructions | [English](Sorting-Tower-Instructions-EN.pdf), [German](Sortierturm-Bauanleitung-DE.pdf) |
| Shopping list (German) | [Kaufliste-Sortierturm-DE.pdf](Kaufliste-Sortierturm-DE.pdf) |
| BrickLink lists | [any colour](bricklink-turm-farbe-egal.xml), [colours as pictured](bricklink-turm-wie-im-bild.xml), [all parts, without BlueBrixx](bricklink-turm-alles-lego.xml) |
| BrickLink Studio | [lego-sortierturm.mpd](lego-sortierturm.mpd) |
| Program | `pi/turm_sortieren.py`, rules by size or colour: `pi/regeln.json` |
| Rules page in the browser | on the computer: `python3 pi/server.py`, then `http://<name of the computer>:8080`. No login, home network only. |
| ESP32 sketch (Arduino core 3.x) | `firmware/lego_sortierturm/` |

## Rebuild, in this order

- `python werkzeug/turm.py`, check: `python werkzeug/pruefen.py turm` (`pip install numpy python-fcl`, needs BrickLink Studio or `LDRAW=<path>`)
- Physics: `python werkzeug/turm_simulation.py 12`, for the video: `python werkzeug/turm_simulation.py film` (`pip install mujoco==2.3.7`)
- Recognition of the groups: `python werkzeug/sorten_lernen.py <folder>` (about 20 minutes, needs BrickLink Studio, `pip install mujoco==2.3.7`), test: `python pi/test_sorten.py`
- Tests: `python pi/test_turm.py befehle.txt` (`pip install numpy opencv-python-headless`), then in `firmware/`: `g++ -std=c++20 -Iattrappe -Ilego_sortierturm test_turm.cpp -o test_turm && ./test_turm ../befehle.txt`
- Rules page: sources in `regelseite/` (Vue), run `npm install` and `npm run build:pi` there (writes `pi/web`); test: `python pi/test_server.py`
- Video: in `video/`, `npm install`, `bash film.sh Turm`
- Instruction pictures: in `video/`, `npx remotion render src/index.jsx Schritte-turm <folder>/schritte --sequence --image-format=jpeg` and likewise `Teile-turm <folder>/teile`; add `titel.jpg` and `einbau.jpg`
- PDFs (`pip install pymupdf`, Google Chrome): `python werkzeug/anleitung.py <folder> turm` and `python werkzeug/kaufliste.py <folder> turm`
- Preview single video frames: in `video/`, `node werkbank.mjs <bundle> Turm3D <prefix> 60,700 0.5`

## Notes

- Brick models: [LDraw library](https://www.ldraw.org), CC BY 2.0, converted for pictures and video.
- Rules page: own licence in `regelseite/LICENSE`.
- LEGO® is a trademark of the LEGO Group, which does not sponsor or endorse this project.
