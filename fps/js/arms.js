// 손에 든 총의 모든 움직임: 조준, 반동, 흔들림, 달리기, 재장전, 살펴보기, 탄피
import * as T from 'three'; import { Rifle } from './gun.js'; import { Hand } from './hands.js'; import { plain } from './lit.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sst = (x, a = 0, b = 1) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, damp = (a, b, k, dt) => b + (a - b) * Math.exp(-k * dt), rnd = (a = 1, b) => (b === undefined ? (Math.random() - 0.5) * 2 * a : a + Math.random() * (b - a));
// 용수철: 때리면 튀었다가 제자리로 온다. 프레임이 들쭉날쭉해도 같은 모양이 되게 잘게 나눠 푼다
class Spring { constructor(k, c) { this.k = k; this.c = c; this.x = 0; this.v = 0; this.to = 0; } step(dt) { let n = Math.max(1, Math.ceil(dt / 0.004)); const h = dt / n; while (n--) { this.v += (-(this.x - this.to) * this.k - this.v * this.c) * h; this.x += this.v * h; } return this.x; } }
// [시각, 값...] 사이를 부드럽게 잇는다
const key = (t, K) => { let i = 0; while (i < K.length - 1 && t >= K[i + 1][0]) i++; const a = K[i], b = K[Math.min(i + 1, K.length - 1)], u = a === b ? 0 : sst(t, a[0], b[0]); return a.slice(1).map((x, j) => x + (b[j + 1] - x) * u); };
const e1 = new T.Euler(0, 0, 0, 'YXZ'), q1 = new T.Quaternion(), q2 = new T.Quaternion(), v1 = V(), v2 = V(), GRIP = V(0, -0.055, 0.545);

export const HIP = { at: [0.070, -0.115, -0.68], rot: [0.03, 0.05, 0.0] }, ADS = { at: [0, -0.0693, -0.615], rot: [0, 0, 0] }, RUN = { at: [0.02, -0.125, -0.70], rot: [-0.10, 0.60, 0.38] };

export class Arms extends T.Group {
  static async load(max) { const [g, h] = await Promise.all([Rifle.load('data/gun', max), Hand.load()]); return new Arms(g, h); }
  constructor(gun, hands) {
    super(); this.gun = gun; this.H = hands; this.rig = new T.Group(); this.add(this.rig); this.rig.add(gun, hands.L, hands.R); this.p = gun.part; this.on = {};
    this.S = { rx: new Spring(210, 17), ry: new Spring(190, 17), rz: new Spring(150, 13), z: new Spring(300, 20), y: new Spring(220, 20), sx: new Spring(120, 15), sy: new Spring(120, 15), roll: new Spring(90, 12), land: new Spring(170, 15) };
    this.aim = 0; this.run = 0; this.walk = 0; this.wk = 0; this.t = 0; this.bolt = 0; this.boltV = 0; this.lock = false; this.dust = 0; this.trig = 0; this.act = null; this.cases = []; this.mag0 = this.p.mag.position.clone(); this.heat = 0; this.flashT = 0; this.raise = 1;
    // 탄피
    const cm = plain(new T.MeshPhysicalMaterial({ color: '#c79a4a', metalness: 1, roughness: 0.24 })); this.caseMesh = new T.InstancedMesh(gun.caseG, cm, 12); this.caseMesh.count = 0; this.caseMesh.frustumCulled = false; this.add(this.caseMesh);
    // 총구 화염
    this.flash = new T.Group(); this.rig.add(this.flash); this.flash.position.set(0, 0, -0.03); this.flash.visible = false;
    const fm = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, uniforms: { uS: { value: 0 }, uK: { value: 1 } }, vertexShader: 'varying vec2 u; void main(){ u = uv * 2. - 1.; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: `varying vec2 u; uniform float uS, uK; float h(float n){ return fract(sin(n * 91.7 + uS) * 4375.5); } float n1(float x){ float i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(h(i), h(i + 1.), f); }
      void main(){ float r = length(u), a = atan(u.y, u.x); float k = 3. + floor(h(1.) * 3.); float petal = pow(abs(cos(a * k * .5 + uS)), 5.) * .55 + .28 + n1(a * 5. + 20.) * .22; float b = smoothstep(petal, petal * .15, r); float core = exp(-r * r * 26.); vec3 c = mix(vec3(1., .36, .08), vec3(1., .80, .48), smoothstep(.0, .7, b)) * b * b * 9. + vec3(1., .88, .66) * core * 28.; gl_FragColor = vec4(c * uK, 1.); }` });
    this.fm = fm; const f1 = new T.Mesh(new T.PlaneGeometry(0.17, 0.17), fm); this.flash.add(f1); for (const r of [0, Math.PI / 2]) { const m = new T.Mesh(new T.PlaneGeometry(0.24, 0.11), fm); m.rotation.set(r, Math.PI / 2, 0, 'ZYX'); m.position.z = -0.085; this.flash.add(m); }
    this.traverse(o => { if (o.isMesh && !o.material.transparent) { o.castShadow = o.receiveShadow = true; } }); for (const o of [gun.front, gun.rear, gun.dot]) o.castShadow = false; this.traverse(o => (o.castShadow = false)); this.pose(0, 0);
  }
  get busy() { return !!this.act; }
  // 방아쇠 한 번. 반동은 방향이 매번 조금씩 다르다
  shoot(last) {
    const a = 1 - this.aim * 0.82, S = this.S; S.z.v += 0.85 * (1 - this.aim * 0.62); S.rx.v += (1.25 + rnd(0.2)) * a; S.ry.v += rnd(0.55) * a; S.rz.v += rnd(1.5) * a; S.y.v += 0.12 * a; this.bolt = 0.001; this.boltV = 26; this.dustOpen = true; this.trig = 1; this.lock = last; this.flashT = 0.034; this.flash.rotation.z = rnd(Math.PI); this.fm.uniforms.uS.value = Math.random() * 90; this.flash.scale.setScalar(rnd(0.75, 1.25)); this.heat = Math.min(1, this.heat + 0.07);
    this.eject = 0.022;
  }
  dry() { this.trig = 1; }
  reload(empty) { if (this.act) return false; this.act = { k: 'reload', t: 0, d: empty ? 2.75 : 2.15, empty, ev: {} }; return true; }
  look() { if (!this.act) this.act = { k: 'look', t: 0, d: 5.2, ev: {} }; }
  land(v) { this.S.land.v -= Math.min(1.1, v * 0.16); }
  stop() { if (this.act?.k === 'look') this.act = null; }
  ev(n, t) { const a = this.act; if (a && a.t >= t && !a.ev[n]) { a.ev[n] = 1; this.on[n]?.(); return true; } return false; }

  update(dt, o) { // o: { aim, run, speed, dx, dy, ground, strafe }
    const S = this.S; this.t += dt; const act = this.act, rel = act?.k === 'reload'; this.aim = damp(this.aim, o.aim && !act && this.run < 0.3 ? 1 : 0, 15, dt); this.run = damp(this.run, o.run && !act ? 1 : 0, 9, dt); this.wk = damp(this.wk, o.ground ? clamp(o.speed / 5.6, 0, 1.25) : 0, 8, dt); this.walk += dt * (o.run ? 10.6 : 5.2 + o.speed * 0.95) * (o.speed > 0.3 ? 1 : 0); this.raise = damp(this.raise, 0, 6, dt); this.heat = damp(this.heat, 0, 0.5, dt);
    const soft = 1 - this.aim * 0.72; S.sx.to = clamp(-o.dx * 0.9, -0.09, 0.09) * soft; S.sy.to = clamp(-o.dy * 0.9, -0.07, 0.07) * soft; S.roll.to = clamp(-o.dx * 0.8 - o.strafe * 0.035, -0.12, 0.12) * soft; for (const k in S) S[k].step(dt);
    // 노리쇠: 뒤로 갔다가 앞으로. 마지막 발이면 뒤에서 멈춘다
    if (this.bolt > 0 || this.boltV > 0) { this.bolt += this.boltV * dt; if (this.bolt >= 1) { this.bolt = 1; this.boltV = this.lock ? 0 : -20; } if (this.bolt <= 0) { this.bolt = 0; this.boltV = 0; } }
    this.dust = damp(this.dust, this.dustOpen ? 1 : 0, 26, dt); this.trig = damp(this.trig, o.fire ? 1 : 0, 24, dt); this.p.bolt.position.z = this.p.bolt.userData.home.z + sst(this.bolt) * 0.062; this.p.dust.rotation.z = this.dust * -2.35; this.p.trigger.rotation.x = this.trig * 0.2;
    if (this.eject > 0 && (this.eject -= dt) <= 0) this.spit();
    if (this.flashT > 0) this.flashT -= dt; this.flash.visible = this.flashT > 0; this.fm.uniforms.uK.value = clamp(this.flashT / 0.034) * (1 - this.aim * 0.45);
    if (act) { act.t += dt; if (act.t >= act.d) { this.act = null; this.on.done?.(act.k); } }
    this.pose(dt, o.speed); this.shells(dt); this.gun.eye(this.cam ?? EYE);
  }
  pose() {
    const S = this.S, a = sst(this.aim), r = sst(this.run) * (1 - a), P = [0, 0, 0], R = [0, 0, 0]; for (let i = 0; i < 3; i++) { P[i] = HIP.at[i] + (ADS.at[i] - HIP.at[i]) * a + (RUN.at[i] - HIP.at[i]) * r; R[i] = HIP.rot[i] + (ADS.rot[i] - HIP.rot[i]) * a + (RUN.rot[i] - HIP.rot[i]) * r; }
    // 숨, 걸음
    const br = 1 - a * 0.80, t = this.t, w = this.walk, k = this.wk * (1 - a * 0.86), kr = k * (1 + r * 2.0); P[1] += Math.sin(t * 1.55) * 0.0016 * br; R[0] += Math.sin(t * 1.55 + 0.8) * 0.0042 * br; R[1] += Math.sin(t * 0.83) * 0.0040 * br; P[0] += Math.sin(w) * 0.0072 * kr; P[1] -= Math.abs(Math.cos(w)) * 0.0080 * kr - 0.004 * kr; R[2] += Math.sin(w) * 0.016 * kr; R[1] += Math.sin(w) * 0.010 * kr; R[0] += Math.sin(w * 2 + 0.5) * 0.007 * kr;
    P[1] += S.land.x * 0.10 - this.raise * 0.22; R[0] += S.land.x * 0.12 - this.raise * 0.5; P[0] += S.sx.x * 0.10; P[1] -= S.sy.x * 0.08; R[1] += S.sx.x * 0.8; R[0] += S.sy.x * 0.7; R[2] += S.roll.x; P[2] += S.z.x; P[1] += S.y.x; R[0] += S.rx.x * 0.75; R[1] += S.ry.x * 0.6; R[2] += S.rz.x * 0.6;
    const L = this.H.L, H = this.H.R; let lo = null, lq = null, magO = null; H.set('hold', 'fire', clamp(this.trig * 1.0 + a * 0.55 + (this.heat > 0.01 ? 0.45 : 0))); L.set('hold'); this.p.mag.visible = true; const A = this.act;
    if (A?.k === 'reload') {
      const u = A.t, E = A.empty, tilt = key(u, [[0, 0], [0.32, 1], [1.42, 1], [E ? 2.35 : 1.95, 0]])[0], bump = key(u, [[1.30, 0], [1.36, 1], [1.52, 0]])[0], tug = key(u, [[0.46, 0], [0.55, 1], [0.72, 0]])[0]; P[0] += -0.035 * tilt; P[1] += 0.050 * tilt + 0.012 * bump - 0.010 * tug; P[2] += -0.045 * tilt; R[0] += 0.24 * tilt + 0.05 * bump - 0.04 * tug; R[1] += 0.16 * tilt; R[2] += -0.52 * tilt + 0.05 * bump;
      const down = key(u, [[0, 0, 0, 0, 0], [0.50, 0, 0, 0, 0], [0.62, 0, -0.05, 0.006, 0.06], [0.86, -0.10, -0.40, 0.16, 0.7], [0.94, -0.10, -0.42, 0.18, 0.7], [1.20, -0.004, -0.058, 0.012, 0.10], [1.32, 0, 0.0, 0, 0], [3, 0, 0, 0, 0]]);
      if (u < 0.22) L.set('hold', 'open', sst(u, 0, 0.22)); else if (u < 0.44) L.set('open', 'mag', sst(u, 0.22, 0.44)); else if (u < 1.42) { L.set('mag'); lo = v1.set(down[0], down[1], down[2]); lq = q1.setFromEuler(e1.set(down[3], 0, down[3] * 0.4)); magO = 1; } else if (E && u < 2.2) { const b = sst(u, 1.42, 1.74), c = sst(u, 1.90, 2.2); if (c > 0) L.set('slap', 'hold', c); else L.set('mag', 'slap', b); const hit = key(u, [[1.70, 0], [1.76, 1], [1.88, 0]])[0]; lo = v1.set(0.017 * hit - 0.04 * Math.sin(b * Math.PI) * (1 - c), 0, 0); } else L.set(E ? 'hold' : 'mag', 'hold', E ? 1 : sst(u, 1.42, 1.80));
      this.ev('magout', 0.48); this.ev('magin', 1.29); if (E && this.ev('boltgo', 1.74)) { this.lock = false; this.boltV = -20; S.rx.v += 0.35; S.z.v += 0.25; } this.ev('loaded', 1.36);
    } else if (A?.k === 'look') {
      const u = A.t, w1 = key(u, [[0, 0], [0.6, 1], [2.2, 1], [2.9, 0]])[0], w2 = key(u, [[2.3, 0], [3.0, 1], [4.5, 1], [5.2, 0]])[0]; P[0] += -0.045 * w1 - 0.10 * w2; P[1] += 0.055 * w1 + 0.075 * w2; P[2] += 0.02 * w1 - 0.10 * w2; R[0] += 0.18 * w1 + 0.05 * w2; R[1] += 0.62 * w1 - 0.75 * w2; R[2] += -0.42 * w1 + 0.55 * w2;
    }
    const g = this.rig; g.quaternion.setFromEuler(e1.set(R[0], R[1], R[2])); g.position.set(P[0], P[1], P[2]); // 손잡이를 축으로 돈다
    v2.copy(GRIP).applyQuaternion(g.quaternion); g.position.add(GRIP).sub(v2); L.update(lo, lq); H.update();
    const m = this.p.mag; if (magO) { const o = L.pose.mag.at; m.quaternion.copy(lq); m.position.copy(this.mag0).sub(o).applyQuaternion(lq).add(o).add(lo); } else { m.quaternion.identity(); m.position.copy(this.mag0); }
  }
  // 탄피: 오른쪽 뒤로 빙글 돌며 튀어 나간다. 화면을 벗어나면 세상 쪽 탄피가 이어받는다
  spit() { this.rig.updateMatrix(); const p = V(0.018, 0.004, 0.455).applyMatrix4(this.rig.matrix), q = this.rig.quaternion, v = V(rnd(2.5, 3.6), rnd(0.8, 1.5), rnd(-0.9, 0.1)).applyQuaternion(q); this.cases.push({ p, v, q: q.clone(), w: V(rnd(16), rnd(30), rnd(16)), t: 0 }); if (this.cases.length > 12) this.cases.shift(); }
  shells(dt) { const M = this.caseMesh; for (const c of this.cases) { c.t += dt; c.v.y -= 9.8 * dt; c.p.addScaledVector(c.v, dt); q2.set(c.w.x * dt * 0.5, c.w.y * dt * 0.5, c.w.z * dt * 0.5, 1).normalize(); c.q.premultiply(q2); } this.cases = this.cases.filter(c => c.t < 0.42 || (this.on.case?.(c), false)); M.count = this.cases.length; const m = new T.Matrix4(), o = V(1, 1, 1); this.cases.forEach((c, i) => M.setMatrixAt(i, m.compose(c.p, c.q, o))); M.instanceMatrix.needsUpdate = true; }
}
const EYE = new T.Object3D();
