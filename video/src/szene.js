// Gemeinsame 3D-Szene für Video und Bauanleitung. Rein rechnerisch: gleicher Frame, gleiches Bild.
import * as THREE from 'three';
import {toCreasedNormals} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {staticFile} from 'remotion';
import {kette, GRUPPEN} from './anlage-kette.js';

export const FARBE = {0: '#1b1d1f', 1: '#0a56b8', 2: '#1f8a3b', 4: '#c4161c', 14: '#f6c61a', 15: '#f3f3ee', 25: '#f07818', 71: '#a3a8ab', 72: '#5b6266', 322: '#2fb4d3', 26: '#b5277f', 19: '#d9c08c', 80: '#a9adb0'};
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const klemm = (t) => Math.min(1, Math.max(0, t));
export const weich = (t) => { t = klemm(t); return t * t * (3 - 2 * t); };

export const laden = async (endung = '') => {
  const [daten, roh] = await Promise.all([
    fetch(staticFile(`modell${endung}.json`)).then((r) => r.json()),
    fetch(staticFile(`netze${endung}.bin`)).then((r) => r.arrayBuffer()),
  ]);
  return {daten, zahlen: new Float32Array(roh)};
};

export const bauen = ({daten, zahlen}, {breite, hoehe, anleitung = false}) => {
  const renderer = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true, alpha: true});
  renderer.setPixelRatio(1); renderer.setSize(breite, hoehe, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.NeutralToneMapping;
  const scene = new THREE.Scene(), N = daten.anlage;
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture;
  scene.environmentIntensity = anleitung ? 0.95 : 0.7;
  const sonne = new THREE.DirectionalLight('#fff3e0', anleitung ? 1.2 : 2.1);
  sonne.position.set(500, 1200, 500); sonne.target.position.set(0, 150, 60); sonne.castShadow = true;
  sonne.shadow.mapSize.set(4096, 4096); sonne.shadow.bias = -0.0012; sonne.shadow.normalBias = 2.5; sonne.shadow.radius = 4;
  Object.assign(sonne.shadow.camera, {left: -700, right: 700, top: 700, bottom: -700, near: 100, far: 3000});
  if (N) { sonne.position.set(900, 2200, 900); sonne.target.position.set(200, 200, -350); Object.assign(sonne.shadow.camera, {left: -1300, right: 1300, top: 1300, bottom: -1300, far: 5000}); }
  if (N?.turm) { sonne.position.set(1500, 3400, 1700); sonne.target.position.set(0, 700, 0); Object.assign(sonne.shadow.camera, {left: -1700, right: 1700, top: 1700, bottom: -1700, far: 8000}); }
  scene.add(sonne, sonne.target);
  const kamera = new THREE.PerspectiveCamera(28, breite / hoehe, 20, N ? 16000 : 9000);
  if (!anleitung) {
    const tisch = new THREE.Mesh(new THREE.CircleGeometry(N ? 14000 : 6000, 64), new THREE.MeshStandardMaterial({color: '#d9d2c5', roughness: 0.85}));
    tisch.rotation.x = -Math.PI / 2; tisch.position.y = -0.5; tisch.receiveShadow = true; scene.add(tisch);
    scene.background = new THREE.Color('#f3ead9'); scene.fog = new THREE.Fog('#f3ead9', N ? 5500 : 2600, N ? 13000 : 6000);
  }

  const geos = {}, linien = {}, mats = {};
  const geo = (nr) => {
    if (!geos[nr]) {
      const [a, n] = daten.netze[nr].t, g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(zahlen.slice(a, a + n), 3));
      geos[nr] = toCreasedNormals(g, 0.6); geos[nr].computeBoundingBox();
    }
    return geos[nr];
  };
  const linie = (nr) => {
    if (!linien[nr]) {
      const [a, n] = daten.netze[nr].k;
      linien[nr] = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(zahlen.slice(a, a + n), 3));
    }
    return linien[nr];
  };
  const mat = (farbe) => {
    const k = farbe;
    if (!mats[k]) mats[k] = new THREE.MeshStandardMaterial({color: FARBE[farbe] ?? farbe, roughness: 0.32, metalness: 0, side: THREE.DoubleSide,
      ...(anleitung ? {polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1} : {})});
    return mats[k];
  };
  const strich = new THREE.LineBasicMaterial({color: '#111'}), strichHell = new THREE.LineBasicMaterial({color: '#8d9296'}), strichAlt = new THREE.LineBasicMaterial({color: '#aeb4b8'});
  const koerper = (nr, farbe) => {
    const m = new THREE.Mesh(geo(nr), mat(farbe)); m.castShadow = m.receiveShadow = true;
    if (anleitung) m.add(new THREE.LineSegments(linie(nr), farbe === 0 ? strichHell : strich));
    return m;
  };

  // Bewegte Gruppen
  const knoten = {};
  const gruppe = (name, ort, eltern = scene) => { const g = new THREE.Group(); g.position.copy(ort); eltern.add(g); g.updateWorldMatrix(true, false); knoten[name] = g; return g; };
  gruppe('fest', V(0, 0, 0));
  GRUPPEN.forEach((g) => { gruppe(g, V(0, 0, 0)).matrixAutoUpdate = false; });
  Object.entries(N.drehpunkte).forEach(([g, p]) => gruppe(g, V(...p)));
  const objekte = daten.teile.map((t, i) => {
    const o = koerper(t.nr, t.farbe), welt = new THREE.Matrix4().fromArray(t.m);
    const eltern = knoten[t.gruppe], inv = eltern.matrixWorld.clone().invert();
    o.matrixAutoUpdate = false; o.matrix.copy(inv.multiply(welt)); o.userData = {...t, i, heim: o.matrix.clone()};
    eltern.add(o); return o;
  });
  const stellen = N.turm ? ({dreh = 0, band1 = 0, band2 = 0}) => { // dreh = Stellung der Rutsche in Grad
    knoten.t1.rotation.y = dreh * Math.PI / 180; knoten.w1.rotation.z = knoten.w2.rotation.z = -band1 / 23; knoten.w3.rotation.z = knoten.w4.rotation.z = -band2 / 23; knoten.z2.rotation.z = band1 / 23; knoten.z4.rotation.z = band2 / 115;
  } : ({p = N.neutral, k = 0, h = 0, w = 0, a = 0, band1 = 0, band2 = 0}) => { // band1/2 = Weg der Bänder in LDU
    const m = kette(N, p, k, h, w, a); GRUPPEN.forEach((g) => { knoten[g].matrix.copy(m[g]); knoten[g].matrixWorldNeedsUpdate = true; });
    knoten.w1.rotation.z = knoten.w2.rotation.z = -band1 / 23; knoten.w3.rotation.z = knoten.w4.rotation.z = -band2 / 23; knoten.z2.rotation.z = band1 * 3 / 23; knoten.z4.rotation.z = band2 / 23;
  };
  stellen({});
  return {strich, strichHell, strichAlt, farbe: FARBE, renderer, scene, kamera, knoten, objekte, stellen, koerper, mat, geo, daten, sonne,
    blick: (von, auf, fov = 28, dx = 0, dy = 0) => { kamera.setViewOffset(breite, hoehe, -dx * breite, -dy * hoehe, breite, hoehe); kamera.position.copy(von); kamera.fov = fov; kamera.lookAt(auf); kamera.updateProjectionMatrix(); },
    zeichnen: () => renderer.render(scene, kamera)};
};
export {THREE, V, klemm};
