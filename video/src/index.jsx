import React, {useEffect, useRef, useState} from 'react';
import {Composition, continueRender, delayRender, registerRoot, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {laden} from './szene.js';
import {schritteBauen, teileBauen, teilliste} from './anleitung.js';
import {anlageFilmBauen, DAUER, FPS} from './anlage-film.js';
import {Anlage} from './anlage-overlay.jsx';
import {turmFilmBauen, DAUER as TURMDAUER} from './turm-film.js';
import {Turm} from './turm-overlay.jsx';

const Buehne = ({bauen, zeigen, endung, dateien = []}) => {
  const ref = useRef(), frame = useCurrentFrame(), {width, height} = useVideoConfig(), [s, setS] = useState();
  const [warte] = useState(() => delayRender('Modell laden'));
  useEffect(() => { Promise.all([laden(endung), ...dateien.map((f) => fetch(staticFile(f)).then((r) => r.json()))]).then(([d, ...plan]) => { const n = bauen(d, {breite: width, hoehe: height}, ...plan); ref.current.replaceChildren(n.renderer.domElement); setS(n); }); }, []);
  React.useLayoutEffect(() => { if (s) { zeigen(s, frame); continueRender(warte); } }, [s, frame]);
  return <div ref={ref} />;
};
const Anlage3D = () => <Buehne endung="-anlage" dateien={['ablauf-anlage.json', 'haufen-anlage.json']} bauen={anlageFilmBauen} zeigen={(s, f) => s.zeigen(f / FPS)} />;
const Turm3D = () => <Buehne endung="-turm" dateien={['haufen-turm.json']} bauen={turmFilmBauen} zeigen={(s, f) => s.zeigen(f / FPS)} />;
const Schritte = ({endung}) => <Buehne endung={endung} bauen={schritteBauen} zeigen={(s, f) => s.zeigen(f)} />;
const Teile = ({endung}) => <Buehne endung={endung} bauen={teileBauen} zeigen={(s, f) => s.zeigen(f)} />;
const lesen = (endung) => fetch(staticFile(`modell${endung}.json`)).then((r) => r.json());
const laenge = (zahl, endung) => async () => ({durationInFrames: zahl(await lesen(endung))});
const legoZahl = (endung) => async ({props}) => ({props: {...props, lego: (await lesen(endung)).teile.filter((t) => /^\d/.test(t.nr)).length}});

registerRoot(() => <>
  <Composition id="Anlage3D" component={Anlage3D} width={1920} height={1080} fps={FPS} durationInFrames={DAUER} />
  {['de', 'en'].map((sprache) => <Composition key={sprache} id={`Anlage-${sprache}`} component={Anlage} defaultProps={{sprache}} calculateMetadata={legoZahl('-anlage')} width={1920} height={1080} fps={FPS} durationInFrames={DAUER} />)}
  <Composition id="Turm3D" component={Turm3D} width={1920} height={1080} fps={FPS} durationInFrames={TURMDAUER} />
  {['de', 'en'].map((sprache) => <Composition key={sprache} id={`Turm-${sprache}`} component={Turm} defaultProps={{sprache}} calculateMetadata={legoZahl('-turm')} width={1920} height={1080} fps={FPS} durationInFrames={TURMDAUER} />)}
  {['-anlage', '-turm'].map((endung) => <React.Fragment key={endung}>
    <Composition id={`Schritte${endung}`} component={Schritte} defaultProps={{endung}} width={1500} height={1000} fps={1} durationInFrames={1} calculateMetadata={laenge((d) => d.schritte.length, endung)} />
    <Composition id={`Teile${endung}`} component={Teile} defaultProps={{endung}} width={260} height={260} fps={1} durationInFrames={1} calculateMetadata={laenge((d) => teilliste(d).length, endung)} />
  </React.Fragment>)}
</>);
