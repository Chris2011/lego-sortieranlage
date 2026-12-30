import React, {useEffect, useRef, useState} from 'react';
import {Composition, continueRender, delayRender, registerRoot, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {laden} from './szene.js';
import {schritteBauen, teileBauen, teilliste} from './anleitung.js';
import {anlageFilmBauen, DAUER, FPS} from './anlage-film.js';
import {Anlage} from './anlage-overlay.jsx';

const Buehne = ({bauen, zeigen, endung}) => {
  const ref = useRef(), frame = useCurrentFrame(), {width, height} = useVideoConfig(), [s, setS] = useState();
  const [warte] = useState(() => delayRender('Modell laden'));
  useEffect(() => { Promise.all([laden(endung), ...(bauen === anlageFilmBauen ? ['ablauf-anlage.json', 'haufen-anlage.json'].map((f) => fetch(staticFile(f)).then((r) => r.json())) : [])]).then(([d, ablauf, haufen]) => { const n = bauen(d, {breite: width, hoehe: height}, ablauf, haufen); ref.current.replaceChildren(n.renderer.domElement); setS(n); }); }, []);
  React.useLayoutEffect(() => { if (s) { zeigen(s, frame); continueRender(warte); } }, [s, frame]);
  return <div ref={ref} />;
};
const Anlage3D = () => <Buehne endung="-anlage" bauen={anlageFilmBauen} zeigen={(s, f) => s.zeigen(f / FPS)} />;
const Schritte = ({endung}) => <Buehne endung={endung} bauen={schritteBauen} zeigen={(s, f) => s.zeigen(f)} />;
const Teile = ({endung}) => <Buehne endung={endung} bauen={teileBauen} zeigen={(s, f) => s.zeigen(f)} />;
const lesen = (endung) => fetch(staticFile(`modell${endung}.json`)).then((r) => r.json());
const laenge = (zahl, endung) => async () => ({durationInFrames: zahl(await lesen(endung))});
const anlageDaten = async ({props}) => ({props: {...props, lego: (await lesen('-anlage')).teile.filter((t) => /^\d/.test(t.nr)).length}});

registerRoot(() => <>
  <Composition id="Anlage3D" component={Anlage3D} width={1920} height={1080} fps={FPS} durationInFrames={DAUER} />
  {['de', 'en'].map((sprache) => <Composition key={sprache} id={`Anlage-${sprache}`} component={Anlage} defaultProps={{sprache}} calculateMetadata={anlageDaten} width={1920} height={1080} fps={FPS} durationInFrames={DAUER} />)}
  {['-anlage'].map((endung) => <React.Fragment key={endung}>
    <Composition id={`Schritte${endung}`} component={Schritte} defaultProps={{endung}} width={1500} height={1000} fps={1} durationInFrames={1} calculateMetadata={laenge((d) => d.schritte.length, endung)} />
    <Composition id={`Teile${endung}`} component={Teile} defaultProps={{endung}} width={260} height={260} fps={1} durationInFrames={1} calculateMetadata={laenge((d) => teilliste(d).length, endung)} />
  </React.Fragment>)}
</>);
