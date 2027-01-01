// Film des Sortierturms. Jede Bewegung der Teile, Rüttelrinne und Rutsche stammt aus einem Lauf von werkzeug/turm_simulation.py mit der echten Steuerung.
import {bauen, THREE, V, weich, klemm} from './szene.js';
import {bausteine, einstellungIn} from './film-bausteine.js';
import {FPS} from './anlage-film.js';
export const EINSTELLUNGEN = [ // ab = Sekunde im gerechneten Lauf
  {id: 'titel', von: 0, bis: 4}, {id: 'aufbau', von: 4, bis: 14}, {id: 'einbau', von: 14, bis: 24}, {id: 'schachteln', von: 24, bis: 29},
  {id: 'haufen', von: 29, bis: 37, ab: 0, physik: true}, {id: 'rinne', von: 37, bis: 45, ab: 13, physik: true}, {id: 'erkennen', von: 45, bis: 53, ab: 19, physik: true},
  {id: 'fallen', von: 53, bis: 63, ab: 24, physik: true}, {id: 'alles', von: 63, bis: 75, ab: 31, physik: true}, {id: 'technik', von: 75, bis: 82},
];
export const DAUER = 82 * FPS;
const einstellung = einstellungIn(EINSTELLUNGEN), EINBAU_AB = (i) => 0.5 + i * 0.6;

export const turmFilmBauen = (modell, groesse, sim) => {
  const s = bauen(modell, groesse), N = s.daten.anlage, G = Math.PI / 180, {simStellen, fingerStellen, schildchen, einbauZeigen} = bausteine(s, sim);
  [...s.objekte].sort((a, b) => a.userData.schritt - b.userData.schritt || a.userData.i - b.userData.i).forEach((o, i) => { o.userData.platz = i / s.objekte.length; });
  const nummern = N.einbau.map((d, i) => { const o = schildchen(String(i + 1), '#8d1450', true, 84); o.position.set(d.ort[0], d.ort[1] + 40, d.ort[2]); return o; });
  const fachnummern = N.kisten.map(([x, z], i) => { const o = schildchen(String(i + 1), '#0a56b8', true, 120); o.position.set(x, 190, z); return o; });
  const hoehen = N.sperren.map(([x, y]) => { const o = schildchen(`${Math.round((y - N.hoch - 319) * 0.4)} mm`, '#1d2226', false, 100); o.position.set(x, y + 62, 215); return o; });
  // Umrisse, die die Kamera sieht: vier Leisten auf dem Rinnenboden und eine Schachtelnummer je Teil
  const R = new THREE.Matrix4().fromArray(N.rinne), boden = new THREE.Group(); boden.matrixAutoUpdate = false; boden.matrix.copy(R); s.scene.add(boden);
  const gruen = new THREE.MeshBasicMaterial({color: '#12f08c', toneMapped: false}), rahmen = [0, 1, 2, 3, 4, 5].map(() => ({
    leisten: [0, 1, 2, 3].map(() => { const m = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), gruen); boden.add(m); return m; }),
    zahlen: [1, 2, 3, 4, 5, 6].map((k) => schildchen(`→ ${k}`, '#0c1f17', false, 84)),
  }));
  const umrisse = (liste) => rahmen.forEach(({leisten, zahlen}, i) => {
    const d = liste[i]; [...leisten, ...zahlen].forEach((o) => { o.visible = false; }); if (!d) return;
    const [x0, x1, z0, z1, k] = [d[2] - 5, d[3] + 5, d[0] - 5, d[1] + 5, d[4]], y = 30; // x quer, z vom Auslauf zurück
    [[(x0 + x1) / 2, z0, x1 - x0, 3], [(x0 + x1) / 2, z1, x1 - x0, 3], [x0, (z0 + z1) / 2, 3, z1 - z0], [x1, (z0 + z1) / 2, 3, z1 - z0]].forEach(([x, z, b, t], j) => { leisten[j].position.set(x, y, z); leisten[j].scale.set(b, 1, t); leisten[j].visible = true; });
    zahlen[k - 1].position.set(-70, y, (z0 + z1) / 2).applyMatrix4(R); zahlen[k - 1].visible = true;
  });
  const M = V(0, 640, 150), kreis = (g, r, h, m) => V(m.x + Math.sin(g * G) * r, h, m.z + Math.cos(g * G) * r);
  const kamera = {
    titel: (u) => [kreis(40 + 16 * u, 4700, 2300, M), M, 25, 0.16, 0],
    aufbau: (u) => [kreis(-20 + 90 * u, 4700, 2100, M), M, 25, 0.16, 0],
    einbau: (u) => [kreis(35 + 8 * u, 4700, 2000, M), M, 26, 0.2, 0],
    schachteln: () => [kreis(40, 3300, 2700, V(180, 100, 560)), V(180, 150, 560), 27, 0.2, 0],
    haufen: (u) => [V(330 + 120 * u, N.hoch + 1080 - 60 * u, 980), V(-70 + 60 * u, N.hoch + 330, 0), 30, 0.03, -0.06],
    rinne: (u) => [V(1150 - 150 * u, 1750, 900 - 250 * u), V(130, 700, 60), 30, 0.17, -0.1],
    erkennen: () => [V(...N.kamera), V(80, 625, 80), 58, 0.1, -0.13],
    fallen: (u) => [kreis(48 + 14 * u, 2350, 1500, V(180, 0, 560)), V(180, 380, 480), 30, 0.24, -0.03],
    alles: (u) => [kreis(62 - 26 * u, 4500, 2500, M), V(60, 620, 150), 25.5, 0.24, 0],
    technik: (u) => [kreis(30 + 16 * u, 4700, 2200, M), M, 27, 0.19, 0],
  };
  const zeigen = (t) => {
    const e = einstellung(t), baut = e.id === 'aufbau', n = e.ab === undefined ? -1 : Math.min(sim.bilder.length - 1, Math.floor((e.ab + e.s) * 30)), [dreh, band1, motor] = n < 0 ? [0, 0, 0] : sim.lauf[n];
    const [von, auf, fov, dx, dy] = kamera[e.id](e.u); s.blick(von, auf, fov, dx, dy); s.stellen({dreh, band1, ruettel: motor * 0.5 * Math.sin(n * 2.4)}); // echter Hub, 0,4 mm
    s.objekte.forEach((o) => {
      const f = baut ? klemm((e.s - 0.2 - o.userData.platz * 8.6) / 0.35) : 1, im = ['erkennen', 'haufen', 'rinne'].includes(e.id) && s.daten.schritte[o.userData.schritt].bau === 'Kamera';
      o.visible = f > 0 && !im; o.matrix.copy(o.userData.heim);
      if (f > 0 && f < 1) o.matrix.premultiply(new THREE.Matrix4().makeTranslation(0, 420 * (1 - f) ** 2, 0));
    });
    simStellen(n); fingerStellen(n); umrisse(e.id === 'erkennen' ? sim.sicht[n].filter((d) => d[3] < 175) : []);      // was noch fällt, liegt außerhalb der Rinne
    const zeigt = e.id === 'einbau'; einbauZeigen(zeigt);
    nummern.forEach((o, i) => { const f = zeigt ? weich((e.s - EINBAU_AB(i)) / 0.3) : 0; o.visible = f > 0; o.material.opacity = f; });
    fachnummern.forEach((o) => { o.visible = ['schachteln', 'fallen', 'alles'].includes(e.id); });
    hoehen.forEach((o, i) => { o.visible = e.id === 'haufen' && e.s > 0.6 + i * 0.5; });
    s.zeichnen();
  };
  return {...s, zeigen};
};
