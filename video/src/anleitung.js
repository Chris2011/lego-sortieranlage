// Standbilder für die Bauanleitung: ein Bild je Bauschritt, ein Bild je Teil.
import {bauen, THREE, V} from './szene.js';

const kiste = (objekte) => {
  const b = new THREE.Box3(), c = new THREE.Box3(), m = new THREE.Matrix4();
  objekte.forEach((o) => { c.copy(o.geometry.boundingBox).applyMatrix4(m.fromArray(o.userData.m)); b.union(c); });
  return b;
};
const richtung = (az, el) => { const a = az * Math.PI / 180, e = el * Math.PI / 180; return V(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)); };
const einpassen = (s, box, seiten, dir) => { // Abstand so, dass die Kiste ins Bild passt
  const m = box.getCenter(V(0, 0, 0)), r = V(0, 1, 0).cross(dir).normalize(), h = dir.clone().cross(r), g = box.getSize(V(0, 0, 0)).multiplyScalar(0.5);
  const mass = (a) => Math.abs(a.x) * g.x + Math.abs(a.y) * g.y + Math.abs(a.z) * g.z, t = Math.tan(9 * Math.PI / 180);
  const d = Math.max(mass(h) / t, mass(r) / t / seiten) * 1.1 + mass(dir);
  s.blick(m.clone().addScaledVector(dir, d), m, 18);
};

export const schritteBauen = (modell, groesse) => {
  const s = bauen(modell, {...groesse, anleitung: true}), {schritte} = s.daten; s.renderer.setClearColor('#ffffff', 1);
  const zeigen = (n) => {
    const P = schritte[n].bild;
    const sichtbar = s.objekte.filter((o) => {
      const u = o.userData; o.visible = u.schritt <= n && (!P.nur || P.nur.includes(schritte[u.schritt].bau)) && !(P.allein && u.schritt !== n); return o.visible;
    });
    const neu = sichtbar.filter((o) => o.userData.schritt === n || P.neu?.includes(schritte[o.userData.schritt].bau));
    sichtbar.forEach((o) => {
      const alt = neu.length && !neu.includes(o), f = o.userData.farbe;
      const h = '#' + new THREE.Color(s.farbe[f]).lerp(new THREE.Color('#ffffff'), 0.68).getHexString();
      o.material = s.mat(alt ? h : f); o.children[0].material = alt ? s.strichAlt : f === 0 ? s.strichHell : s.strich;
    });
    const alles = kiste(sichtbar), box = neu.length ? kiste(neu) : alles.clone();
    // Nahansicht, aber nie enger als ein gutes Drittel des Ganzen
    const ziel = alles.getSize(V(0, 0, 0)).multiplyScalar(0.42), ist = box.getSize(V(0, 0, 0));
    box.expandByVector(V(Math.max(8, (ziel.x - ist.x) / 2), Math.max(8, (ziel.y - ist.y) / 2), Math.max(8, (ziel.z - ist.z) / 2))).intersect(alles.clone().expandByScalar(6));
    einpassen(s, box, groesse.breite / groesse.hoehe, richtung(P.az, P.el)); s.zeichnen();
  };
  return {...s, zeigen};
};

export const teilliste = (daten) => [...new Set(daten.teile.map((t) => `${t.nr}/${t.farbe}`))].sort().map((x) => { const [nr, farbe] = x.split('/'); return {nr, farbe: +farbe}; });
export const teileBauen = (modell, groesse) => {
  const s = bauen(modell, {...groesse, anleitung: true}), liste = teilliste(modell.daten); s.renderer.setClearColor('#ffffff', 1);
  s.scene.children.filter((c) => c.isGroup).forEach((c) => { c.visible = false; }); s.sonne.castShadow = false;
  let o;
  return {...s, zeigen: (n) => {
    if (o) s.scene.remove(o);
    const t = liste[n]; o = s.koerper(t.nr, t.farbe); o.rotation.x = Math.PI; s.scene.add(o); o.updateMatrixWorld();
    einpassen(s, new THREE.Box3().setFromObject(o), 1, richtung(38, 30)); s.zeichnen();
  }};
};
