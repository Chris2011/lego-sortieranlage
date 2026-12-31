// Was die Filme beider Anlagen gemeinsam haben: gerechnete Teile, Schilder, Einbauansicht.
import {THREE, V} from './szene.js';
export const einstellungIn = (liste) => (t) => { const e = liste.find((x) => t < x.bis) ?? liste.at(-1); return {...e, u: (t - e.von) / (e.bis - e.von), s: t - e.von}; };
export const bausteine = (s, sim) => {
  const N = s.daten.anlage, G = Math.PI / 180;
  const neu = (d) => { const o = new THREE.Mesh(s.geo(d.nr), s.mat(d.farbe)); o.castShadow = o.receiveShadow = true; o.matrixAutoUpdate = false; s.scene.add(o); return o; };
  // Teile im Trichter, während sie durch die Schlitztreppe laufen: gerechnete Physik aus werkzeug/schlitz_simulation.py
  const simteile = sim.teile.map((d) => ({...d, o: neu(d)})), HALB = new THREE.Matrix4().makeRotationX(Math.PI);
  const simStellen = (n) => simteile.forEach(({o, h}, i) => {
    o.visible = n >= 0; if (n < 0) return; const [x, y, z, ...q] = sim.bilder[Math.min(n, sim.bilder.length - 1)].slice(7 * i, 7 * i + 7);
    o.matrix.compose(V(x, y, z), new THREE.Quaternion(...q).normalize(), V(1, 1, 1)).multiply(new THREE.Matrix4().makeTranslation(0, h / 2, 0)).multiply(HALB); o.visible = x < 2000;
  });
  const finger = s.objekte.filter((o) => o.userData.nr === '32523').map((o) => { const [x, y] = N.klappen.reduce((a, b) => Math.abs(b[0] - o.userData.m[12]) < Math.abs(a[0] - o.userData.m[12]) ? b : a); return {o, x, y}; });
  const fingerStellen = (n) => finger.forEach(({o, x, y}, i) => { // pendeln um ihre Achse, Winkel aus derselben Simulation
    if (n >= 0) o.matrix.copy(o.userData.heim).premultiply(new THREE.Matrix4().makeTranslation(x, y, 0).multiply(new THREE.Matrix4().makeRotationZ(sim.finger[Math.min(n, sim.finger.length - 1)][i] * G)).multiply(new THREE.Matrix4().makeTranslation(-x, -y, 0)));
  });
  const schildchen = (text, hell, rund, breite) => { // steht immer zur Kamera, nie verdeckt
    const c = document.createElement('canvas'); c.width = rund ? 128 : 384; c.height = 128; const q = c.getContext('2d'); q.fillStyle = hell; q.beginPath(); q.roundRect(4, 4, c.width - 8, 120, 60); q.fill(); q.lineWidth = 7; q.strokeStyle = '#fffaf0'; q.stroke();
    q.fillStyle = '#fffaf0'; q.font = '700 74px "Segoe UI",Arial'; q.textAlign = 'center'; q.textBaseline = 'middle'; q.fillText(text, c.width / 2, 68);
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; const o = new THREE.Sprite(new THREE.SpriteMaterial({map: tx, depthTest: false, fog: false, toneMapped: false})); o.scale.set(breite, breite * 128 / c.width, 1); o.renderOrder = 30; s.scene.add(o); return o;
  };
  // Elektronik liegt teils im Gehäuse: Tiefe löschen, dann obenauf zeichnen
  const loeschen = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({colorWrite: false, depthWrite: false})); loeschen.frustumCulled = false; loeschen.renderOrder = 9; loeschen.onBeforeRender = (r) => r.clearDepth(); s.scene.add(loeschen);
  const geraet = new Set(N.einbau.map((d) => d.teil)), blass = (f) => s.mat('#' + new THREE.Color(s.farbe[f]).lerp(new THREE.Color('#ffffff'), 0.62).getHexString());
  const einbauZeigen = (zeigt) => {
    loeschen.visible = zeigt;
    s.objekte.forEach((o) => { const g = geraet.has(o.userData.i); o.material = zeigt && !g ? blass(o.userData.farbe) : s.mat(o.userData.farbe); o.renderOrder = zeigt && g ? 10 : 0; });
  };
  return {simStellen, fingerStellen, schildchen, einbauZeigen};
};
