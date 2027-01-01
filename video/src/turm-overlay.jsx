import {overlay} from './anlage-overlay.jsx';
import {EINSTELLUNGEN} from './turm-film.js';
import EINBAU from './einbau-turm.json';

const TEXTE = {
  de: {
    titel: ['LEGO-Sortierturm', 'Ohne Arm: Band, Rüttelrinne, Drehrutsche'],
    aufbau: ['{LEGO} LEGO-Teile', '63 cm hoch, auf 66 × 62 cm, im Zeitraffer'],
    haufen: ['1  Vorsortieren', 'Das langsame Band zieht den Haufen unter drei Schlitzen durch. Stehendes kippt an den gelben Fingern'],
    rinne: ['2  Vereinzeln', 'Die Rinne rüttelt. Die Teile legen sich an die Wand und wandern in einer Reihe zum Auslauf'],
    erkennen: ['3  Erkennen', 'Die Kamera misst Größe und Form in der Rinne. Zu dicht beieinander heißt Schachtel 6'],
    fallen: ['4  Verteilen', 'Kein Trichter, nichts klemmt: Die Teile fallen direkt auf die Drehrutsche'],
    alles: ['5  Sortieren', 'Rund 35 Teile pro Minute, davon rund 13 gleich richtig. Der Rest läuft noch einmal durch. Berechnet'],
    fachTitel: 'Welche Zahl ist welche Schachtel?', ruecklauf: 'Rest und Rücklauf: noch einmal einfüllen',
    regelTitel: 'Schachteln', regeln: ['Bis 2 Noppen lang', 'Schmal, 1 Noppe breit', '2 breit, bis 4 lang', '2 breit, ab 5 lang', 'Große Platten'], schalter: 'Schalter umlegen: sortiert nach Farbe',
    technik: ['Technik', [['Raspberry Pi 4 oder 5, oder PC', 'Kamera, Erkennung, Regeln'], ['ESP32', 'steuert Servos und Rüttelmotor'], ['2 Geekservos, 1 Rüttelmotor', 'Band, Drehrutsche und Rinne'], ['5 V / 4 A', 'eigenes Netzteil für die Motoren'], ['66 × 62 × 63 cm', 'sechs Schachteln im Ring']]],
    einbau: 'Was sitzt wo?', physik: 'Physik-Simulation mit vereinfachten Teilen, echte Geschwindigkeit', hinweis: 'Animation, noch nicht real gebaut',
  },
  en: {
    titel: ['LEGO sorting tower', 'No arm: belt, vibrating trough, rotating chute'],
    aufbau: ['{LEGO} LEGO parts', '63 cm high on 66 × 62 cm, in time lapse'],
    haufen: ['1  Pre-sort', 'The slow belt pulls the pile under three slots. Standing parts topple at the yellow fingers'],
    rinne: ['2  Separate', 'The trough shakes. The parts settle against the wall and travel to the outlet in a row'],
    erkennen: ['3  Recognise', 'The camera measures size and shape in the trough. Too close together means box 6'],
    fallen: ['4  Distribute', 'No funnel, nothing to jam: the parts drop straight onto the rotating chute'],
    alles: ['5  Sort', 'About 35 parts per minute, about 13 of them right first time. The rest runs again. Calculated'],
    fachTitel: 'Which number is which box?', ruecklauf: 'Rest and returns: refill',
    regelTitel: 'Boxes', regeln: ['Up to 2 studs long', 'Narrow, 1 stud wide', '2 wide, up to 4 long', '2 wide, 5 or longer', 'Large plates'], schalter: 'Flip the switch: sorts by colour',
    technik: ['Hardware', [['Raspberry Pi 4 or 5, or a PC', 'camera, recognition, rules'], ['ESP32', 'drives servos and vibration motor'], ['2 Geekservos, 1 vibration motor', 'belt, rotating chute and trough'], ['5 V / 4 A', 'separate supply for the motors'], ['66 × 62 × 63 cm', 'six boxes in a ring']]],
    einbau: 'What goes where?', physik: 'Physics simulation with simplified parts, real speed', hinweis: 'Animation, not yet built for real',
  },
};
export const Turm = overlay({TEXTE, EINSTELLUNGEN, EINBAU, datei: 'film3d-turm.mp4'});
