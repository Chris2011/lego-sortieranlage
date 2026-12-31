import {overlay} from './anlage-overlay.jsx';
import {EINSTELLUNGEN} from './turm-film.js';
import EINBAU from './einbau-turm.json';

const TEXTE = {
  de: {
    titel: ['LEGO-Sortierturm', 'Ohne Arm: Bänder oben, Drehrutsche unten'],
    aufbau: ['{LEGO} LEGO-Teile', '71 cm hoch, auf 71 × 47 cm, im Zeitraffer'],
    haufen: ['1  Vorsortieren', 'Das langsame Band zieht den Haufen unter drei Schlitzen durch. Stehendes kippt an den gelben Fingern'],
    erkennen: ['2  Erkennen', 'Das schnelle Band zieht die Teile auseinander. Die Kamera misst im Lauf. Zu dicht beieinander heißt Schachtel 6'],
    fallen: ['3  Verteilen', 'Die Rutsche dreht sich zur Schachtel, bevor das Teil fällt'],
    alles: ['4  Sortieren', 'Rund 25 richtig sortierte Teile pro Minute, berechnet'],
    fachTitel: 'Welche Zahl ist welche Schachtel?', ruecklauf: 'Rest und Rücklauf: noch einmal einfüllen',
    regelTitel: 'Schachteln', regeln: ['Bis 2 Noppen lang', 'Schmal, 1 Noppe breit', '2 breit, bis 4 lang', '2 breit, ab 5 lang', 'Große Platten'], schalter: 'Schalter umlegen: sortiert nach Farbe',
    technik: ['Technik', [['Raspberry Pi 4 oder 5, oder PC', 'Kamera, Erkennung, Regeln'], ['ESP32', 'bewegt die drei Servos'], ['3 Geekservos', '2 für die Bänder, 1 für die Rutsche'], ['5 V / 4 A', 'eigenes Netzteil für die Servos'], ['71 × 47 × 71 cm', 'sechs Schachteln im Ring']]],
    einbau: 'Was sitzt wo?', physik: 'Physik-Simulation mit vereinfachten Teilen, echte Geschwindigkeit', hinweis: 'Animation, noch nicht real gebaut',
  },
  en: {
    titel: ['LEGO sorting tower', 'No arm: belts on top, rotating chute below'],
    aufbau: ['{LEGO} LEGO parts', '71 cm high on 71 × 47 cm, in time lapse'],
    haufen: ['1  Pre-sort', 'The slow belt pulls the pile under three slots. Standing parts topple at the yellow fingers'],
    erkennen: ['2  Recognise', 'The fast belt pulls the parts apart. The camera measures on the move. Too close together means box 6'],
    fallen: ['3  Distribute', 'The chute turns to the box before the part drops'],
    alles: ['4  Sort', 'About 25 correctly sorted parts per minute, calculated'],
    fachTitel: 'Which number is which box?', ruecklauf: 'Rest and returns: refill',
    regelTitel: 'Boxes', regeln: ['Up to 2 studs long', 'Narrow, 1 stud wide', '2 wide, up to 4 long', '2 wide, 5 or longer', 'Large plates'], schalter: 'Flip the switch: sorts by colour',
    technik: ['Hardware', [['Raspberry Pi 4 or 5, or a PC', 'camera, recognition, rules'], ['ESP32', 'moves the three servos'], ['3 Geekservos', '2 for the belts, 1 for the chute'], ['5 V / 4 A', 'separate supply for the servos'], ['71 × 47 × 71 cm', 'six boxes in a ring']]],
    einbau: 'What goes where?', physik: 'Physics simulation with simplified parts, real speed', hinweis: 'Animation, not yet built for real',
  },
};
export const Turm = overlay({TEXTE, EINSTELLUNGEN, EINBAU, datei: 'film3d-turm.mp4'});
