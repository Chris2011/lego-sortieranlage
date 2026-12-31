import React from 'react';
import {AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame} from 'remotion';
import {weich} from './szene.js';
import {einstellungIn} from './film-bausteine.js';
import {FPS, EINSTELLUNGEN} from './anlage-film.js';
import EINBAU from './einbau.json';

const TINTE = '#1d2226';
const TEXTE = {
  de: {
    titel: ['LEGO-Sortieranlage', 'Vom Haufen bis in die Schachtel'],
    aufbau: ['{LEGO} LEGO-Teile', 'Zwei Bänder, Kamera und Schwenkarm, im Zeitraffer'],
    haufen: ['1  Vorsortieren', 'Rein mechanisch, von groß nach klein. Stehendes kippt an den gelben Fingern. Zu dicke Blöcke klappen sie hoch und laufen weiter'],
    erkennen: ['2  Erkennen', 'Die Kamera misst Größe und Form. Die Zahl hinter dem Pfeil ist die Schachtel'],
    greifen: ['3  Greifen', 'Zwei parallele Backen mit weichen Lippen fassen auch flache Fliesen'],
    rund: ['Auch runde Teile', 'Die Backen zentrieren das Teil von selbst'],
    alles: ['4  Sortieren', 'Etwa 6 Sekunden je Teil, hier 3,6-fach beschleunigt'],
    fachTitel: 'Welche Zahl ist welche Schachtel?', ruecklauf: 'Rücklauf: nicht greifbar, wieder einfüllen',
    regelTitel: 'Schachteln', regeln: ['Runde Teile', 'Bis 2 Noppen lang', 'Schmal, 1 Noppe breit', '2 Noppen breit', 'Große Platten', 'Rest'], schalter: 'Schalter umlegen: sortiert nach Farbe',
    technik: ['Technik', [['Raspberry Pi 4 oder 5', 'Kamera, Erkennung, Regeln'], ['ESP32', 'steuert sieben Servos'], ['2 starke Servos, 5 Geekservos', 'Metallgetriebe in Schulter und Ellbogen'], ['5 V / 10 A', 'eigenes Netzteil für die Servos'], ['90 × 90 cm', 'Band 24 cm breit, Teile bis 16 Noppen lang']]],
    einbau: 'Was sitzt wo?', physik: 'Physik-Simulation mit vereinfachten Teilen, doppeltes Bandtempo',
    hinweis: 'Animation, keine Physik-Simulation',
  },
  en: {
    titel: ['LEGO sorting plant', 'From the pile to the right bin'],
    aufbau: ['{LEGO} LEGO parts', 'Two belts, a camera and a swing arm, in time lapse'],
    haufen: ['1  Pre-sort', 'Purely mechanical, from large to small. Standing parts topple at the yellow fingers. Blocks that are too thick push them up and move on'],
    erkennen: ['2  Recognise', 'The camera measures size and shape. The number after the arrow is the bin'],
    greifen: ['3  Grip', 'Two parallel jaws with soft lips also hold flat tiles'],
    rund: ['Round parts too', 'The jaws centre the part by themselves'],
    alles: ['4  Sort', 'About 6 seconds per part, shown here at 3.6× speed'],
    fachTitel: 'Which number is which box?', ruecklauf: 'Return: could not be gripped, refill',
    regelTitel: 'Boxes', regeln: ['Round parts', 'Up to 2 studs long', 'Narrow, 1 stud wide', '2 studs wide', 'Large plates', 'Rest'], schalter: 'Flip the switch: sorts by colour',
    technik: ['Hardware', [['Raspberry Pi 4 or 5', 'camera, recognition, rules'], ['ESP32', 'drives seven servos'], ['2 strong servos, 5 Geekservos', 'metal gears in shoulder and elbow'], ['5 V / 10 A', 'separate supply for the servos'], ['90 × 90 cm', 'belt 24 cm wide, parts up to 16 studs long']]],
    einbau: 'What goes where?', physik: 'Physics simulation with simplified parts, belts at double speed',
    hinweis: 'Animation, not a physics simulation',
  },
};
const karte = {position: 'absolute', background: '#fffaf0', borderRadius: 18, boxShadow: '0 10px 40px rgba(60,45,20,.18)'};

const Zahl = ({n, g}) => <b style={{width: g, height: g, borderRadius: g, background: '#0a56b8', color: '#fffaf0', fontSize: g * 0.58, display: 'grid', placeItems: 'center', flex: 'none'}}>{n}</b>;

export const overlay = ({TEXTE, EINSTELLUNGEN, EINBAU, datei}) => ({sprache, lego}) => { const einstellung = einstellungIn(EINSTELLUNGEN);
  const t = useCurrentFrame() / FPS, e = einstellung(t), T = TEXTE[sprache], len = e.bis - e.von;
  const sicht = weich(e.s / 0.4) * weich((len - e.s) / 0.35), eintrag = T[e.id];
  const blende = Math.max(0, 1 - Math.min(...EINSTELLUNGEN.slice(1).map((x) => Math.abs(t - x.von))) / 0.17);
  return <AbsoluteFill style={{background: '#f3ead9', fontFamily: '"Segoe UI Variable Display","Segoe UI",Arial,sans-serif', color: TINTE}}>
    <OffthreadVideo src={staticFile(datei)} muted />
    <AbsoluteFill style={{background: '#f3ead9', opacity: blende * 0.9}} />
    {!['technik', 'einbau', 'schachteln'].includes(e.id) && <div style={{...karte, left: 70, bottom: 70, maxWidth: 820, padding: '26px 38px 30px', opacity: sicht, transform: `translateY(${(1 - weich(e.s / 0.4)) * 18}px)`}}>
      <div style={{fontSize: e.id === 'titel' ? 84 : 60, fontWeight: 700, lineHeight: 1.05, letterSpacing: '-0.02em', whiteSpace: 'pre'}}>{eintrag[0].replace('{LEGO}', lego)}</div>
      <div style={{fontSize: 34, marginTop: 10, lineHeight: 1.3}}>{eintrag[1]}</div>
    </div>}
    {e.id === 'einbau' && <div style={{...karte, left: 50, top: 30, width: 700, padding: '22px 34px 14px', opacity: sicht}}>
      <div style={{fontSize: 58, fontWeight: 700, letterSpacing: '-0.02em', marginBottom: 10}}>{T.einbau}</div>
      {EINBAU.map((d, i) => <div key={i} style={{display: 'flex', gap: 20, alignItems: 'center', height: 69}}>
        <b style={{width: 46, height: 46, borderRadius: 23, background: '#8d1450', color: '#fffaf0', fontSize: 26, display: 'grid', placeItems: 'center', flex: 'none'}}>{i + 1}</b>
        <div style={{lineHeight: 1.2}}><div style={{fontSize: 29, fontWeight: 650}}>{d[sprache][0]}</div><div style={{fontSize: 24}}>{d[sprache][1]}</div></div></div>)}
    </div>}
    {e.id === 'technik' && <div style={{position: 'absolute', left: 90, top: 170, width: 640, opacity: weich(e.s / 0.5)}}>
      <div style={{fontSize: 76, fontWeight: 700, letterSpacing: '-0.02em', marginBottom: 34}}>{eintrag[0]}</div>
      {eintrag[1].map(([a, b], i) => <div key={a} style={{opacity: weich((e.s - 0.4 - i * 0.35) / 0.4), marginBottom: 26}}>
        <div style={{fontSize: 42, fontWeight: 650}}>{a}</div><div style={{fontSize: 32}}>{b}</div></div>)}
    </div>}
    {e.id === 'schachteln' && <div style={{...karte, left: 50, top: 150, width: 760, padding: '34px 40px', opacity: sicht}}>
      <div style={{fontSize: 52, fontWeight: 700, letterSpacing: '-0.02em', lineHeight: 1.1, marginBottom: 26}}>{T.fachTitel}</div>
      {[...T.regeln, T.ruecklauf].map((r, i) => <div key={r} style={{display: 'flex', gap: 22, alignItems: 'center', fontSize: 34, lineHeight: 1.15, minHeight: 76}}><Zahl n={i + 1} g={54} />{r}</div>)}
    </div>}
    {['erkennen', 'alles'].includes(e.id) && <div style={{...karte, left: 40, top: 40, width: 460, padding: '20px 28px 22px', opacity: sicht}}>
      <div style={{fontSize: 34, fontWeight: 700, marginBottom: 8}}>{T.regelTitel}</div>
      {[...T.regeln, T.ruecklauf.split(':')[0]].map((r, i) => <div key={r} style={{display: 'flex', gap: 16, alignItems: 'center', fontSize: 30, height: 48}}><Zahl n={i + 1} g={36} />{r}</div>)}
      {e.id === 'alles' && <div style={{fontSize: 26, marginTop: 10, lineHeight: 1.3}}>{T.schalter}</div>}
    </div>}
    <div style={{position: 'absolute', right: 40, bottom: 26, fontSize: 24, opacity: 0.75}}>{e.physik || e.id === 'haufen' ? T.physik : T.hinweis}</div>
  </AbsoluteFill>;
};
export const Anlage = overlay({TEXTE, EINSTELLUNGEN, EINBAU, datei: 'film3d-anlage.mp4'});
