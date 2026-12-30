// Kinematik der Sortieranlage. Gleiche Formeln wie kette() in werkzeug/anlage.py.
import * as THREE from 'three';
export const GRUPPEN = ['ober', 'unter', 'ritzel', 'hub', 'hand', 'z8', 'r1', 'r2', 'l1', 'l2', 'br', 'bl'];
const G = Math.PI / 180, T = (x, y, z) => new THREE.Matrix4().makeTranslation(x, y, z);
const Rx = (a) => new THREE.Matrix4().makeRotationX(a * G), Ry = (a) => new THREE.Matrix4().makeRotationY(a * G), Rz = (a) => new THREE.Matrix4().makeRotationZ(a * G);
const mal = (...m) => m.reduce((a, b) => a.clone().multiply(b));
const lagen = (N, p, k, h, w, a) => {
  const ober = mal(T(N.xa, 0, N.za), Ry(p)), unter = mal(ober, T(0, 0, N.l1), Ry(k)), hub = mal(unter, T(0, h, N.l2)), hand = mal(hub, Ry(w)), y = N.y0;
  const z = {ober, unter, hub, hand, ritzel: mal(unter, T(0, N.ye + 40, 520), Rx(-h / 20 / G)), z8: mal(hand, T(-20, y - 2, 60), Rz(-3 * a))};
  for (const [s, n] of [[1, 'r'], [-1, 'l']]) {
    for (const [i, x] of [[1, 20], [2, 60]]) z[n + i] = mal(hand, T(s * x, y, 0), Rz(s * a));
    z['b' + n] = mal(hand, T(s * N.lg * Math.sin(a * G), N.lg * (1 - Math.cos(a * G)), 0));
  }
  return z;
};
let null_;
export const kette = (N, p, k, h, w, a) => {
  null_ ??= Object.fromEntries(Object.entries(lagen(N, N.neutral, 0, 0, 0, 0)).map(([g, m]) => [g, m.invert()]));
  return Object.fromEntries(Object.entries(lagen(N, p, k, h, w, a)).map(([g, m]) => [g, m.multiply(null_[g])]));
};
