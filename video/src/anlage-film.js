// Film der Sortieranlage. Alle Armfahrten stammen aus dem Pi-Programm (werkzeug/film_anlage.py).
import {bauen, THREE, V, weich, klemm} from './szene.js';
export const EINSTELLUNGEN = [
  {id: 'titel', von: 0, bis: 4}, {id: 'aufbau', von: 4, bis: 14}, {id: 'einbau', von: 14, bis: 28}, {id: 'haufen', von: 28, bis: 40}, {id: 'schachteln', von: 40, bis: 46},
  {id: 'erkennen', von: 46, bis: 52}, {id: 'greifen', von: 52, bis: 58.5}, {id: 'rund', von: 58.5, bis: 64},
  {id: 'alles', von: 64, bis: 76, tempo: 3.6}, {id: 'technik', von: 76, bis: 83},
];
export const FPS = 30;
export const DAUER = 83 * FPS;
export const EINBAU_AB = (i) => 0.5 + i * 0.6; // Sekunde, in der Nummer i erscheint
export const einstellung = (t) => { const e = EINSTELLUNGEN.find((x) => t < x.bis) ?? EINSTELLUNGEN.at(-1); return {...e, u: (t - e.von) / (e.bis - e.von), s: t - e.von}; };

export const anlageFilmBauen = (modell, groesse, plan, sim) => {
  const s = bauen(modell, groesse), N = s.daten.anlage, G = Math.PI / 180, {weg, takt, teile, haufen, baender, vor, gurt} = plan;
  const bauteile = s.objekte; // im Zeitraffer: Reihenfolge der Bauanleitung
  [...bauteile].sort((a, b) => a.userData.schritt - b.userData.schritt || a.userData.i - b.userData.i).forEach((o, i) => { o.userData.platz = i / bauteile.length; });
  const zeiten = {erkennen: () => teile[0].foto + 0.2, greifen: (e) => teile[0].fest - 1.6 + e.s * 0.5, rund: (e) => teile[1].fest - 1.4 + e.s * 0.5,
    alles: (e) => baender[1][0] + e.s * e.tempo, technik: (e) => teile[7].start + e.s};
  const maschine = (e) => zeiten[e.id]?.(e) ?? -99;
  const stand = (t) => {
    const x = Math.max(0, Math.min(weg.length - 1.001, t / takt)), i = Math.floor(x), u = x - i, [p, k, h, w, a] = weg[i].map((v, j) => v + (weg[i + 1][j] - v) * u);
    return {p, k, h, w, a};
  };
  const bandweg = (t) => baender.reduce((d, [a, b]) => d + vor * klemm((t - a) / (b - a)), 0) + (t < 0 ? t * 125 : 0); // vor dem ersten Halt laufen die Bänder schon

  const neu = (d) => { const o = new THREE.Mesh(s.geo(d.nr), s.mat(d.farbe)); o.castShadow = o.receiveShadow = true; o.matrixAutoUpdate = false; s.scene.add(o); return o; };
  const lage = (x, y, z, w, kipp = 0, roll = 0) => new THREE.Matrix4().makeTranslation(x, y, z).multiply(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(kipp * G, -w * G, roll * G, 'YXZ'))).multiply(new THREE.Matrix4().makeRotationX(Math.PI));
  const griffteile = teile.map((d) => ({...d, o: neu(d)})), haufenteile = haufen.map((d) => ({...d, o: neu(d)}));
  const KANTE1 = 82, KANTE2 = 100; // hier fällt ein Teil vom Zuführband auf das Sortierband
  const aufBand = (d, weit) => { // weit = Bandweg, der bis zum Greifpunkt noch fehlt
    const x = d.x - weit, y = gurt[1] + d.unten;
    if (x > KANTE2) return lage(x, y, d.z, d.w);
    const rest = KANTE2 - x; // Sortierband läuft dreimal so schnell wie das Zuführband
    if (rest < 40) { const u = rest / 40; return lage(KANTE2 - (KANTE2 - KANTE1) * u, y + (gurt[0] - gurt[1]) * (1 - (1 - u) ** 2), d.z, d.w, 0, -40 * Math.sin(Math.PI * u)); }
    return lage(KANTE1 - (rest - 40) / 3, gurt[0] + d.unten, d.z, d.w);
  };
  const handMatrix = (t) => { const z = stand(t); s.stellen({...z}); return s.knoten.hand.matrix.clone(); };
  const kisten = {};
  griffteile.forEach((d) => {
    const liegt = lage(d.x, gurt[1] + d.unten, d.z, d.w); d.inHand = handMatrix(d.fest).invert().multiply(liegt); d.boden = 8 + 26 * (kisten[d.kiste] ?? 0); kisten[d.kiste] = (kisten[d.kiste] ?? 0) + 1;
  });
  // Teile im Trichter, während sie durch die Schlitztreppe laufen: gerechnete Physik aus werkzeug/schlitz_simulation.py
  const simteile = sim.teile.map((d) => ({...d, o: neu(d)})), HALB = new THREE.Matrix4().makeRotationX(Math.PI);
  const simStellen = (n) => simteile.forEach(({o, h}, i) => {
    o.visible = n >= 0; if (n < 0) return; const [x, y, z, ...q] = sim.bilder[Math.min(n, sim.bilder.length - 1)].slice(7 * i, 7 * i + 7);
    o.matrix.compose(V(x, y, z), new THREE.Quaternion(...q).normalize(), V(1, 1, 1)).multiply(new THREE.Matrix4().makeTranslation(0, h / 2, 0)).multiply(HALB); o.visible = x < 2000;
  });
  const finger = bauteile.filter((o) => o.userData.nr === '32523').map((o) => { const [x, y] = N.klappen.reduce((a, b) => Math.abs(b[0] - o.userData.m[12]) < Math.abs(a[0] - o.userData.m[12]) ? b : a); return {o, x, y}; });
  const fingerStellen = (n) => finger.forEach(({o, x, y}, i) => { // pendeln um ihre Achse, Winkel aus derselben Simulation
    if (n >= 0) o.matrix.copy(o.userData.heim).premultiply(new THREE.Matrix4().makeTranslation(x, y, 0).multiply(new THREE.Matrix4().makeRotationZ(sim.finger[Math.min(n, sim.finger.length - 1)][i] * G)).multiply(new THREE.Matrix4().makeTranslation(-x, -y, 0)));
  });
  const schildchen = (text, hell, rund, breite) => { // steht immer zur Kamera, nie verdeckt
    const c = document.createElement('canvas'); c.width = rund ? 128 : 384; c.height = 128; const q = c.getContext('2d'); q.fillStyle = hell; q.beginPath(); q.roundRect(4, 4, c.width - 8, 120, 60); q.fill(); q.lineWidth = 7; q.strokeStyle = '#fffaf0'; q.stroke();
    q.fillStyle = '#fffaf0'; q.font = '700 74px "Segoe UI",Arial'; q.textAlign = 'center'; q.textBaseline = 'middle'; q.fillText(text, c.width / 2, 68);
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; const o = new THREE.Sprite(new THREE.SpriteMaterial({map: tx, depthTest: false, fog: false, toneMapped: false})); o.scale.set(breite, breite * 128 / c.width, 1); o.renderOrder = 30; s.scene.add(o); return o;
  };
  const nummern = N.einbau.map((d, i) => { const o = schildchen(String(i + 1), '#8d1450', true, 74); o.position.set(d.ort[0], d.ort[1] + (i === 8 ? -50 : 30), d.ort[2]); return o; });
  const fachnummern = [...N.kisten.map((w) => [N.xa + Math.sin(w * G) * N.r_kiste, N.za + Math.cos(w * G) * N.r_kiste]), [1096, 0]].map(([x, z], i) => { const o = schildchen(String(i + 1), '#0a56b8', true, 130); o.position.set(x, 215, z); return o; });
  const hoehen = N.sperren.map(([x, y]) => { const o = schildchen(`${Math.round((y - gurt[0]) * 0.4)} mm`, '#1d2226', false, 100); o.position.set(x, y + 62, 215); return o; });
  // Elektronik liegt teils im Gehäuse: Tiefe löschen, dann obenauf zeichnen
  const loeschen = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({colorWrite: false, depthWrite: false})); loeschen.frustumCulled = false; loeschen.renderOrder = 9; loeschen.onBeforeRender = (r) => r.clearDepth(); s.scene.add(loeschen);
  const geraet = new Set(N.einbau.map((d) => d.teil)), blass = (f) => s.mat('#' + new THREE.Color(s.farbe[f]).lerp(new THREE.Color('#ffffff'), 0.62).getHexString());

  const teileStellen = (t, z) => {
    const ganz = bandweg(t);
    for (const d of griffteile) {
      const ziel = bandweg(baender[d.halt][1] + 0.01); d.o.visible = t > -90;
      if (t < d.fest) d.o.matrix.copy(aufBand(d, ziel - ganz));
      else if (t < d.los) d.o.matrix.copy(s.knoten.hand.matrix).multiply(d.inHand);
      else { d.wurf ??= handMatrix(d.los).multiply(d.inHand); d.o.matrix.copy(d.wurf); d.o.matrix.elements[13] = Math.max(d.boden + d.unten, d.wurf.elements[13] - 12262 * (t - d.los) ** 2); s.stellen(z); }
    }
    for (const d of haufenteile) { // oberste Lagen hält der Schieber zurück, nur die unterste wandert mit
      const x = d.lage ? Math.min(-215, d.x + ganz / 3 * 0.25)  : Math.max(-775 + (d.x + 790) * 0.3, d.x + ganz / 3), fort = x > KANTE1 - 4;
      d.o.visible = t > -90 && !fort; d.o.matrix.copy(lage(x, gurt[0] + d.unten + d.lage * 22, d.z, d.w, d.kipp, d.roll));
    }
  };

  // Umrisse, die die Bilderkennung findet
  const rahmen = teile.filter((d) => d.halt === 0).map((d) => {
    const g = new THREE.Group(), rot = new THREE.Group(), farbe = new THREE.MeshBasicMaterial({color: '#12f08c', toneMapped: false}); g.position.set(d.x, gurt[1] + d.unten + 14, d.z); rot.rotation.y = -d.ww * G; g.add(rot);
    const l = d.l / 2 + 7, b = d.b / 2 + 7; for (const [w, h, x, z] of [[2 * l, 3, 0, b], [2 * l, 3, 0, -b], [3, 2 * b, l, 0], [3, 2 * b, -l, 0]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, 1, h), farbe); m.position.set(x, 0, z); rot.add(m); }
    const c = document.createElement('canvas'); c.width = 460; c.height = 120; const q = c.getContext('2d'); q.fillStyle = '#0c1f17'; q.beginPath(); q.roundRect(0, 0, 460, 120, 22); q.fill(); q.fillStyle = '#12f08c'; q.font = '700 78px "Segoe UI",Arial'; q.textAlign = 'center'; q.textBaseline = 'middle'; q.fillText(`${d.noppen}  →  ${d.kiste}`, 230, 64);
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; const schild = new THREE.Mesh(new THREE.PlaneGeometry(92, 24), new THREE.MeshBasicMaterial({map: tx, transparent: true, toneMapped: false})); schild.rotation.x = -Math.PI / 2; schild.position.set(0, 4, (Math.abs(Math.sin(d.ww * G)) * l + Math.abs(Math.cos(d.ww * G)) * b + 20) * (d.z > 60 || d.z < 0 ? -1 : 1)); g.add(schild);
    s.scene.add(g); return g;
  });

  const M = V(80, 230, -330), kreis = (g, r, h, m) => V(m.x + Math.sin(g * G) * r, h, m.z + Math.cos(g * G) * r);
  const nah = (d, az, r, h, zoom) => (u) => [kreis(az + 12 * u, r, h, V(d.x, 0, d.z)), V(d.x, 235 + 90 * weich((u - 0.45) / 0.3), d.z), zoom, 0.12, 0.02];
  const kamera = {
    titel: (u) => [kreis(28 + 14 * u, 4500, 2550, M), V(150, 330, -330), 25, 0.09, -0.03],
    aufbau: (u) => [kreis(-35 + 95 * u, 4400, 2150, M), V(150, 330, -330), 25, 0.09, -0.03],
    einbau: () => [kreis(62, 4500, 2650, M), V(250, 330, -330), 26, 0.18, 0.02],
    haufen: (u) => [V(330 + 120 * u, 1080 - 60 * u, 980), V(-70 + 60 * u, 330, 0), 30, 0.03, -0.06],
    schachteln: () => [kreis(50, 4700, 3100, M), V(330, 200, -330), 26.5, 0.185, 0.02],
    erkennen: () => [V(...N.kamera).add(V(0, 0, 1)), V(N.kamera[0], 200, 0), 48, 0.1, 0],
    greifen: nah(teile[0], 38, 560, 560, 30), rund: nah(teile[1], 60, 500, 480, 27),
    alles: (u) => [kreis(62 - 22 * u, 2950, 2850, V(330, 0, -350)), V(360, 200, -400), 31, 0.1, 0.02],
    technik: (u) => [kreis(25 + 16 * u, 4500, 2550, M), V(150, 330, -330), 29, 0.17, 0],
  };
  const mastTeile = new Set(['Kamera']);
  const zeigen = (t) => {
    const e = einstellung(t), m = maschine(e), baut = e.id === 'aufbau', z = m > -90 ? {...stand(m), band1: bandweg(m) / 3, band2: bandweg(m)} : baut || ['titel', 'einbau', 'schachteln'].includes(e.id) ? {} : e.id === 'haufen' ? {...stand(0), band1: e.s * 82.5, band2: e.s * 247.5} : stand(0);
    const [von, auf, fov, dx, dy] = kamera[e.id](e.u); s.blick(von, auf, fov, dx, dy);
    s.stellen(z); s.knoten.hand.updateWorldMatrix(true, false);
    bauteile.forEach((o) => {
      const f = baut ? klemm((e.s - 0.2 - o.userData.platz * 8.6) / 0.35) : 1, mast = mastTeile.has(s.daten.schritte[o.userData.schritt].bau); o.visible = f > 0 && !(e.id === 'erkennen' && mast); o.matrix.copy(o.userData.heim);
      if (f > 0 && f < 1) o.matrix.premultiply(new THREE.Matrix4().makeTranslation(V(0, 1, 0).transformDirection(o.parent.matrixWorld.clone().invert()).multiplyScalar(420 * (1 - f) ** 2)));
    });
    teileStellen(m, z); s.stellen(z); const bild = e.id === 'haufen' ? Math.floor(e.s * 30) : -1; simStellen(bild); fingerStellen(bild);
    const zeigt = e.id === 'einbau'; loeschen.visible = zeigt;
    bauteile.forEach((o) => { const g = geraet.has(o.userData.i); o.material = zeigt && !g ? blass(o.userData.farbe) : s.mat(o.userData.farbe); o.renderOrder = zeigt && g ? 10 : 0; });
    nummern.forEach((o, i) => { const f = zeigt ? weich((e.s - EINBAU_AB(i)) / 0.3) : 0; o.visible = f > 0; o.material.opacity = f; });
    fachnummern.forEach((o) => { o.visible = e.id === 'schachteln' || e.id === 'alles'; });
    hoehen.forEach((o, i) => { o.visible = e.id === 'haufen' && e.s > 0.6 + i * 0.5; });
    rahmen.forEach((r, i) => { r.visible = e.id === 'erkennen' && e.s > 1.2 + i * 0.7; });
    s.zeichnen();
  };
  return {...s, zeigen};
};
