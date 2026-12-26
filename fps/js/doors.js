// 여닫이문: 걸어가 밀거나 F 로 조용히 열고, 달려들면 차서 연다. 닫힌 문은 시야를 막고, 나무라서 총알은 뚫린다. 적과 분대원도 문을 열고 다닌다
import * as T from 'three'; import { Tris } from './solid.js'; import { patch } from './world.js'; import { AMB } from './man.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), a = V(), b = V(), H = 2.09, TH = 0.021, R = Math.random, HIT = {};
// 문이 달릴 자리: [돌쩌귀 x, y, 반대쪽 x, y, 바닥] (블렌더 좌표. 게임의 z 는 -y). 산업단지 사무동의 방 입구들
const O = (x, y, L) => L.map(([p, q, r, s]) => [p + x, q + y, r + x, s + y, 0]);
export const DOORS = { yard: O(16, 14, [[3.2, 8.8, 4.25, 8.8], [8.85, 8.8, 7.8, 8.8], [15.1, 8.8, 16.15, 8.8], [21.55, 8.8, 20.5, 8.8], [1.6, 11.2, 2.65, 11.2], [8.65, 11.2, 7.6, 11.2], [14.3, 11.2, 15.35, 11.2], [10.9, 3.6, 10.9, 4.65], [13.1, 16.7, 13.1, 15.65], [5.6, 5.05, 5.6, 4.0], [18.4, 1.0, 18.4, 2.05], [18.8, 17.85, 18.8, 16.8]]),
  // 지하철역: 유리창이 난 철문. 역무실과 기계실, 승강장 끝 방, 터널 방
  metro: [[-24.1, 25.1, -24.1, 24.0, 4.4], [-24.1, 9.6, -24.1, 10.7, 4.4], [-36.1, 18.0, -36.1, 19.1, 4.4], [-36.1, 12.7, -36.1, 11.6, 4.4], [-24.1, 5.1, -24.1, 6.2, 4.4], [33.1, 11.7, 33.1, 10.6, 4.4], [24.1, 17.1, 24.1, 16.0, 4.4], [24.1, 24.0, 24.1, 25.1, 4.4], [5.0, 33.9, 6.1, 33.9, 1.1], [11.7, 33.9, 10.6, 33.9, 1.1], [-37.6, 49.3, -36.5, 49.3, 0], [-28.6, 49.3, -27.5, 49.3, 0], [-2, 49.3, -0.9, 49.3, 0], [23.4, 49.3, 24.5, 49.3, 0], [33, 49.3, 34.1, 49.3, 0], [-31, 51.2, -31, 50.1, 0], [29.5, 50.1, 29.5, 51.2, 0]],
  // 사막 마을: 판자문. 끝의 0 은 청록, 1 은 초록
  village: [[-9.78, 10.03, -9.81, 11.01, 0.045, 0], [-11.68, 12.7, -12.66, 12.7, 0.045, 0], [-17.8, 5.33, -17.8, 6.36, 0.045, 0], [-20.57, 8.58, -19.59, 8.61, 0.045, 0], [-27.08, 12.75, -28.16, 12.72, 0.045, 0], [-23.37, 12.7, -22.34, 12.7, 0.045, 0], [-27.17, 26.76, -27.23, 27.84, 0.045, 0], [-29.61, 34.81, -30.69, 34.75, 0.045, 0], [4.65, 23.93, 4.68, 25.01, 0.045, 0], [10.93, 22.18, 11.91, 22.21, 0.045, 0], [10.43, 27.25, 11.56, 27.22, 0.045, 0], [13.75, 19.92, 13.72, 18.84, 0.045, 0], [32.12, 19.02, 32.18, 20.1, 0.045, 0], [32.33, 27.12, 32.39, 28.2, 0.045, 0], [37.29, 30.7, 36.21, 30.7, 0.045, 0], [-27.57, 58.73, -26.39, 58.7, 0.045, 0], [14.31, 65.28, 14.31, 66.36, 0.045, 0], [-19.78, 31.43, -19.81, 32.41, 0.045, 1], [-23.2, 34.03, -23.2, 35.06, 0.045, 1], [4.56, 5.29, 4.56, 6.37, 0.045, 1], [13.86, 11.66, 13.86, 10.58, 0.045, 1], [-7.37, 57.25, -6.24, 57.28, 0.045, 1], [-3.75, 64.03, -3.78, 65.11, 0.045, 1], [-13.2, 59.67, -13.2, 58.64, 0.045, 1], [26.92, 46.35, 28.1, 46.35, 0.045, 1], [31.47, 54.03, 31.47, 55.01, 0.045, 1], [25.35, 54.26, 25.29, 53.18, 0.045, 1], [34.15, 57.19, 35.23, 57.13, 0.045, 1]] };

// 문짝: 모서리를 깎은 판, 발판 쇠, 손잡이, 돌쩌귀. x 는 돌쩌귀에서 바깥으로, z 가 두께
function plank(w) {
  const P = [], N = [], K = [], U = [], n = Math.max(5, Math.round(w / 0.155)), add = (g, k, x, y, z) => { g.translate(x, y, z); const q = g.toNonIndexed(), a = q.attributes; for (let i = 0; i < a.position.count; i++) { P.push(a.position.getX(i), a.position.getY(i), a.position.getZ(i)); N.push(a.normal.getX(i), a.normal.getY(i), a.normal.getZ(i)); K.push(k); const e = Math.abs(a.normal.getX(i)) > 0.7; U.push((e ? a.position.getZ(i) : a.position.getX(i)) + x * 0.37, a.position.getY(i) + x * 1.7); } q.dispose(); };
  for (let i = 0; i < n; i++) { const pw = w / n, dz = (R() - 0.5) * 0.004, s = new T.Shape(), h = H - 0.02 - R() * 0.012, b = 0.004; s.moveTo(b, 0); s.lineTo(pw - 0.004 - b, 0); s.lineTo(pw - 0.004 - b, h); s.lineTo(b, h); s.closePath(); add(new T.ExtrudeGeometry(s, { depth: 0.022, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.004, bevelSegments: 1 }), 0.15 + R() * 0.6, i * pw, 0.016, -0.015 + dz); }
  for (const y of [0.24, 1.04, 1.76]) { add(new T.BoxGeometry(w - 0.05, 0.115, 0.024), 0.1 + R() * 0.5, w / 2, y, 0.027); add(new T.BoxGeometry(w * 0.66, 0.042, 0.004), 2, w * 0.33, y, -0.021); for (let i = 0; i < 4; i++) add(new T.CylinderGeometry(0.008, 0.009, 0.005, 10).rotateX(Math.PI / 2), 2, 0.07 + i * w * 0.19, y, -0.0245); add(new T.CylinderGeometry(0.011, 0.011, 0.07, 12), 2, -0.004, y, -0.018); }
  for (const e of [-1, 1]) { const z = e > 0 ? 0.045 : -0.024; add(new T.CylinderGeometry(0.03, 0.032, 0.005, 20).rotateX(Math.PI / 2), 2, w - 0.09, 1.02, e > 0 ? 0.0415 : -0.0215); add(new T.TorusGeometry(0.036, 0.0055, 10, 28), 2, w - 0.09, 0.985, z + e * 0.006); }
  add(new T.BoxGeometry(0.10, 0.12, 0.004), 0.5, w - 0.09, 1.02, 0.037);
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array(N), 3)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(U), 2)); g.setAttribute('kd', new T.BufferAttribute(new Float32Array(K), 1)); return g;
}
function leaf(w, iron) {
  const wood = [], met = [], rub = [], add = (L, g, x, y, z) => { g.translate(x, y, z); L.push(g.toNonIndexed()); }, c = 0.004;
  const s = new T.Shape(); s.moveTo(0, 0); s.lineTo(w - c * 2, 0); s.lineTo(w - c * 2, H - c * 2); s.lineTo(0, H - c * 2); s.closePath(); const x0 = w * 0.34, x1 = w * 0.66, y0 = 1.32, y1 = 1.80, k = 0.02; let gls = null;
  if (iron) { const o = new T.Path(); o.moveTo(x0 + k, y0); o.lineTo(x0, y0 + k); o.lineTo(x0, y1 - k); o.lineTo(x0 + k, y1); o.lineTo(x1 - k, y1); o.lineTo(x1, y1 - k); o.lineTo(x1, y0 + k); o.lineTo(x1 - k, y0); o.closePath(); s.holes.push(o); gls = new T.BoxGeometry(x1 - x0 + 0.02, y1 - y0 + 0.02, 0.006).translate((x0 + x1) / 2 + c, (y0 + y1) / 2 + c + 0.012, 0); }
  const g = new T.ExtrudeGeometry(s, { depth: TH * 2 - c * 2, bevelEnabled: true, bevelThickness: c, bevelSize: c, bevelSegments: 2 }); add(wood, g, c, c + 0.012, -TH + c);
  if (iron) for (const e of [-1, 1]) { // 창틀 고무, 닫힘 장치, 돌쩌귀 쪽 덧판
    const X = (x0 + x1) / 2 + c, Y = (y0 + y1) / 2 + c + 0.012, W2 = x1 - x0, H2 = y1 - y0, z = e * (TH + 0.0035); for (const [bw, bh, x, y] of [[W2 + 0.05, 0.026, X, Y - H2 / 2], [W2 + 0.05, 0.026, X, Y + H2 / 2], [0.026, H2, X - W2 / 2, Y], [0.026, H2, X + W2 / 2, Y]]) add(rub, new T.BoxGeometry(bw, bh, 0.007), x, y, z);
    if (e > 0) { add(met, new T.CapsuleGeometry(0.021, 0.20, 6, 16).rotateZ(Math.PI / 2), 0.24, H - 0.10, e * (TH + 0.023)); add(met, new T.BoxGeometry(0.27, 0.052, 0.008), 0.24, H - 0.10, e * (TH + 0.004)); add(met, new T.CylinderGeometry(0.014, 0.014, 0.03, 16), 0.17, H - 0.075, e * (TH + 0.023)); add(met, new T.BoxGeometry(0.20, 0.007, 0.018).rotateY(0.35), 0.10, H - 0.058, e * (TH + 0.045)); }
  }
  for (const e of [-1, 1]) {
    add(met, new T.BoxGeometry(w - 0.06, 0.20, 0.0016), w / 2, 0.13, e * (TH + 0.0008)); add(met, new T.CylinderGeometry(0.026, 0.026, 0.007, 24).rotateX(Math.PI / 2), w - 0.065, 1.0, e * (TH + 0.0035)); add(met, new T.CylinderGeometry(0.0095, 0.0095, 0.045, 14).rotateX(Math.PI / 2), w - 0.065, 1.0, e * (TH + 0.026)); add(met, new T.CapsuleGeometry(0.0095, 0.105, 6, 14).rotateZ(Math.PI / 2), w - 0.112, 1.0, e * (TH + 0.046)); add(met, new T.CylinderGeometry(0.014, 0.015, 0.006, 20).rotateX(Math.PI / 2), w - 0.065, 0.9, e * (TH + 0.003));
  }
  add(met, new T.BoxGeometry(0.0015, 0.20, 0.026), w + 0.0004, 1.0, 0); for (const y of [0.22, 1.05, 1.86]) add(met, new T.CylinderGeometry(0.0075, 0.0075, 0.10, 12), -0.004, y, 0);
  const join = (L, k) => { let n = 0; for (const q of L) n += q.attributes.position.count; const r = new T.BufferGeometry(), P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2); let i = 0; for (const q of L) { P.set(q.attributes.position.array, i * 3); N.set(q.attributes.normal.array, i * 3); i += q.attributes.position.count; q.dispose(); } for (let j = 0; j < n; j++) { U[j * 2] = Math.abs(N[j * 3]) > 0.7 ? P[j * 3 + 2] : P[j * 3] + k; U[j * 2 + 1] = P[j * 3 + 1]; } r.setAttribute('position', new T.BufferAttribute(P, 3)); r.setAttribute('normal', new T.BufferAttribute(N, 3)); r.setAttribute('uv', new T.BufferAttribute(U, 2)); return r; };
  return [join(wood, iron ? R() : R() * 3), join(met, 0), rub.length ? join(rub, 0) : null, gls];
}
const AMBI = { key: 'door', pars: AMB + '\n#ifndef IRR\n#define IRR 1.8\n#endif\nuniform float uRef;', baked: '{ vec3 wn = normalize((vec4(normal, 0.) * viewMatrix).xyz); bakedIrr = acube(wn) * IRR; bakedSpec = clamp(dot(bakedIrr, vec3(.3, .6, .1)) / uRef, .02, 2.); }' };

export class Doors {
  constructor(world) {
    this.world = world; this.L = []; this.irr = world.map === 'metro' ? 1.15 : 1.8; const iron = world.map === 'metro', pl = world.map === 'village', find = n => world.arch.find(m => m.name === n)?.material; (DOORS[world.map] || []).forEach(([x0, y0, x1, y1, f, g], i) => { const n = this.L.length; this.make(V(x0, f, -y0), V(x1, f, -y1), find(iron ? 'sdoor' : pl ? (g ? 'doorg' : 'doorb') : 'door'), iron, pl ? 1 + g : 0); if (this.L.length > n) this.L[n].lit = world.doorLit?.L[i]; }); this.reset();
  }
  make(h, e, tile, iron, pl) {
    // 벽 사이를 재서 문틀에 꼭 맞춘다
    const W = this.world, u = e.clone().sub(h).normalize(), mid = h.clone().add(e).multiplyScalar(0.5).setY(h.y + 1.2), n = V(-u.z, 0, u.x), l = W.ray(mid, u.clone().negate(), 1.2, {})?.d, r = W.ray(mid, u, 1.2, {})?.d; if (!l || !r || l + r < 0.7 || l + r > 1.4) return console.warn('문 자리를 못 쟀다', h.x, h.z, l, r);
    const p = mid.clone().addScaledVector(u, -l + 0.008).setY(h.y), w = l + r - 0.014, [g, k, ru, gl] = pl ? [plank(w)] : leaf(w, iron), uAC = { value: Array.from({ length: 6 }, () => new T.Color(0.1, 0.1, 0.1)) }, m = patch(new T.MeshStandardMaterial({ map: tile?.map, normalMap: tile?.normalMap, roughnessMap: tile?.roughnessMap, roughness: 1, metalness: 0 }), { ...AMBI, uniforms: { uAC }, key: iron ? 'doori' : 'door', color: iron ? '{ float d = fbm(vMapUv * 2.3), e = fbm(vMapUv * 19.); diffuseColor.rgb = vec3(.160, .214, .203) * mix(.80, 1.12, d); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.085, .060, .042), smoothstep(.62, .74, e) * smoothstep(.45, .7, d) * .8); }' : 'float l_ = dot(diffuseColor.rgb, vec3(.6, .3, .1)) * 5.0; l_ = mix(l_, .30, .52); diffuseColor.rgb = l_ * vec3(1., .60, .36) * mix(.78, 1.1, fbm(vMapUv * 1.7));' }), s = patch(new T.MeshStandardMaterial({ color: '#8d8f8e', roughness: 0.36, metalness: 0.9 }), { ...AMBI, uniforms: { uAC }, key: 'doorm' });
    if (iron) for (const q of [m, s]) q.defines = { ...q.defines, IRR: '1.15' };
    const o = new T.Group(); if (pl) { const q = patch(new T.MeshStandardMaterial({ map: tile?.map, normalMap: tile?.normalMap, roughnessMap: tile?.roughnessMap, roughness: 1, metalness: 1 }), { ...AMBI, uniforms: { uAC }, key: 'doorp' + pl, vPars: 'attribute float kd; varying float vKd;', vMain: '\nvKd = kd;', pars: AMBI.pars + ' varying float vKd;', normal: 'metalnessFactor = step(1.5, vKd) * .55;', rough: 'if (vKd > 1.5) roughnessFactor = .62;', color: `{ float l = dot(diffuseColor.rgb, vec3(.3, .6, .1)) / .060, w = smoothstep(.40, .62, fbm(vMapUv * vec2(9., 2.2)) * .55 + fbm(vMapUv * 1.6 + 7. + vKd * 5.) * .45); vec3 c = mix(${pl > 1 ? 'vec3(.085, .165, .085)' : 'vec3(.045, .175, .205)'} * mix(.72, 1.25, clamp(l * .55, 0., 1.)), vec3(.185, .125, .075) * l * .85, w * .8) * mix(.72, 1.15, vKd); diffuseColor.rgb = vKd > 1.5 ? vec3(.105, .088, .074) * mix(.6, 1.2, fbm(vMapUv * 22.)) : c; }` }); o.add(new T.Mesh(g, q)); } else o.add(new T.Mesh(g, m), new T.Mesh(k, s)); if (ru) o.add(new T.Mesh(ru, patch(new T.MeshStandardMaterial({ color: '#141516', roughness: 0.75 }), { ...AMBI, uniforms: { uAC }, key: 'doorm' }))); if (gl) { const q = new T.Mesh(gl, new T.MeshBasicMaterial({ color: '#1b2624', transparent: true, opacity: 0.45, depthWrite: false })); q.renderOrder = 2; q.name = 'pane'; o.add(q); } for (const q of o.children) q.receiveShadow = true; o.position.copy(p); W.add(o); const bx = new T.BoxGeometry(w, H, TH * 2).translate(w / 2, H / 2 + 0.012, 0), D = { o, p, u, n, w, uAC, a: 0, v: 0, to: null, lat: true, push: 0, base: Math.atan2(-u.z, u.x), max: [0, 0], dec: [] };
    D.s = { t: new Tris(bx.attributes.position.array, bx.index.array), kind: 'prop', name: iron ? 'steel_door' : 'wooden_door', M: new T.Matrix4(), W: new T.Matrix4(), s: 1, box: new T.Box3(), door: D }; D.bb = new T.Box3(V(0, 0, -TH), V(w, H + 0.02, TH));
    // 어느 쪽으로 얼마나 열리나: 벽에 닿기 직전까지
    for (const e of [0, 1]) { let q = 0; for (let t = 0.09; t < 1.75; t += 0.08) { let ok = true; for (const y of [0.25, 1.0, 1.7]) { this.dir(D, e ? -t : t, a); b.copy(p).setY(p.y + y).addScaledVector(a, pl ? 0.20 : 0.14); if (W.ray(b, a, w - (pl ? 0.30 : 0.13), HIT)) { ok = false; break; } } if (!ok) break; q = t; } D.max[e] = q; }
    this.L.push(D); W.solids.push(D.s); this.pose(D);
  }
  dir(D, t, out) { const c = Math.cos(t), s = Math.sin(t); return out.set(D.u.x * c + D.n.x * s, 0, D.u.z * c + D.n.z * s); }
  pose(D) {
    D.o.rotation.y = D.base - D.a; D.o.updateMatrixWorld(true); D.s.M.copy(D.o.matrixWorld); D.s.W.copy(D.s.M).invert(); D.s.box.copy(D.bb).applyMatrix4(D.s.M).expandByScalar(0.01);
    for (const q of D.dec) if (q.fx.stamp[q.i] === q.s) { q.fx.dec.setMatrixAt(q.i, q.m.clone().premultiply(D.s.M)); q.fx.dec.instanceMatrix.needsUpdate = true; }
  }
  // 총알 자국은 문과 함께 움직인다
  stick(D, fx) { if (D.dec.length > 40) D.dec.shift(); const m = new T.Matrix4(); fx.dec.getMatrixAt(fx.lastDec, m); D.dec.push({ fx, i: fx.lastDec, s: fx.stamp[fx.lastDec], m: m.premultiply(D.s.W) }); }
  // 새 판: 거의 닫혀 있고, 몇은 조금 열려 있다
  reset() { for (const D of this.L) { D.lock = 0; const k = R(), e = R() < 0.5 ? 0 : 1; D.a = k < 0.72 ? 0 : (e ? -1 : 1) * D.max[e] * (k < 0.86 ? 0.25 + R() * 0.3 : 1); D.lat = D.a === 0; D.v = 0; D.to = null; D.push = 0; D.dec = []; this.pose(D); } }
  side(D, x, z) { this.dir(D, D.a, a); return (x - D.p.x) * (D.u.x * -Math.sin(D.a) + D.n.x * Math.cos(D.a)) + (z - D.p.z) * (D.u.z * -Math.sin(D.a) + D.n.z * Math.cos(D.a)); }
  far(D, x, z) { return Math.hypot(x - D.p.x - D.u.x * D.w * 0.5, z - D.p.z - D.u.z * D.w * 0.5); }
  // 열거나 닫는다. from: 여는 사람 자리, k: 1 조용히, 2 보통, 4 걷어차기
  swing(G, D, from, k = 1) {
    const sd = this.side(D, from.x, from.z) > 0 ? -1 : 1, shut = Math.abs(D.a) > 0.5 && k < 4, at = V(D.p.x + D.u.x * D.w * 0.7, D.p.y + 1.1, D.p.z + D.u.z * D.w * 0.7); let e = sd > 0 ? 0 : 1; if (!shut && D.max[e] < 0.6) e = 1 - e;
    D.to = shut ? 0 : (e ? -1 : 1) * D.max[e]; D.v = k === 4 ? 15 : k === 2 ? 5.2 : 3.1; D.kick = k === 4; if (D.lat) G.snd.play(k === 4 ? 'doorkick' : 'dooropen', k === 4 ? 1.15 : k === 2 ? 0.75 : 0.42, 0.94 + R() * 0.12, at, { near: k === 4 ? 6 : 2 }); D.lat = false; return at;
  }
  // 차서 열면 문 너머 가까이 있던 적이 잠깐 휘청인다
  kick(G, D, by) {
    const p = by || G.pl.pos, s = Math.sign(this.side(D, p.x, p.z)) || 1, at = this.swing(G, D, p, 4); if (!by) { G.noise(30); G.arms.land(2.2); G.arms.raise = Math.max(G.arms.raise, 0.7); }
    for (const f of by ? [] : G.foes) { if (f.dead || f.K.shield || /heavy|boss|keeper/.test(f.kind)) continue; const d = Math.hypot(f.m.pos.x - at.x, f.m.pos.z - at.z); if (d < 1.9 && Math.sign(this.side(D, f.m.pos.x, f.m.pos.z)) !== s) { f.stunned(d < 1.2 ? 1.5 : 0.9); f.m.kb?.set((f.m.pos.x - p.x) * 1.2, 0, (f.m.pos.z - p.z) * 1.2); } }
  }
  blast(G, p, r) { for (const D of this.L) if (!D.lock && !D.gone && this.far(D, p.x, p.z) < r) this.swing(G, D, p, 4); }
  // 몸을 문짝 밖으로 민다. 밀고 있으면 문이 비켜난다
  body(G, p, r, dt, who) {
    for (const D of this.L) {
      if (D.gone || Math.abs(p.x - D.p.x) > 1.6 || Math.abs(p.z - D.p.z) > 1.6 || Math.abs((p.y || 0) - D.p.y) > 1.2) continue; this.dir(D, D.a, a); const dx = p.x - D.p.x, dz = p.z - D.p.z, t = clamp(dx * a.x + dz * a.z, 0, D.w), cx = dx - a.x * t, cz = dz - a.z * t, d = Math.hypot(cx, cz), m = r + TH; if (d >= m) { if (who === 'me' && D.push) D.push = Math.max(0, D.push - dt * 2); continue; }
      const s = this.side(D, p.x, p.z) > 0 ? -1 : 1, v = who === 'me' ? G.pl.vel : who.m.vel, sp = Math.hypot(v.x, v.z), into = -(v.x * cx + v.z * cz) / (d || 1), k = (m - d) / (d || 1); p.x += cx * k; p.z += cz * k; if (into < 0.25 || D.lock) continue;
      if (D.lat) { D.push += dt; if (who === 'me') { if (sp > 4.7) this.kick(G, D); else if (D.push > 0.16) this.swing(G, D, p, 2); } else if (D.push > 0.12) { who.alert && sp > 3.2 ? this.kick(G, D, p) : this.swing(G, D, p, who.alert ? 2 : 1); D.push = 0; } } else if (D.to === null || (Math.sign(D.to - D.a) !== s && D.max[s > 0 ? 0 : 1] >= 0.6)) { const lim = s > 0 ? D.max[0] : -D.max[1], q = D.a + s * Math.min(3.4, 0.8 + into) * dt; D.to = null; D.a = s > 0 ? Math.min(lim, q) : Math.max(lim, q); this.pose(D); }
    }
  }
  // 바라보는 문
  near(G) {
    const p = G.pl, fx = -Math.sin(p.yaw), fz = -Math.cos(p.yaw); let B = null, bd = 1.75; for (const D of this.L) { if (D.gone || D.lock || Math.abs((p.pos.y || 0) - D.p.y) > 1.2) continue; for (const t of Math.abs(D.a) > 0.5 ? [D.a, 0] : [D.a]) { this.dir(D, t, a); const x = D.p.x + a.x * D.w * 0.66 - p.pos.x, z = D.p.z + a.z * D.w * 0.66 - p.pos.z, d = Math.hypot(x, z); if (d < bd && (x * fx + z * fz) / (d || 1) > 0.72) { bd = d; B = D; } } } return B;
  }
  use(G) { const D = this.near(G); if (!D) return false; this.swing(G, D, G.pl.pos, 1); if (Math.abs(D.to) > 0.1) G.noise(3); return true; }
  update(dt, G) {
    const e = G.pl.eye, live = this.world.fresh <= 0; for (const D of this.L) {
      const d2 = (D.p.x - e.x) ** 2 + (D.p.z - e.z) ** 2; D.o.visible = d2 < 3600; for (const q of D.o.children) q.castShadow = live && d2 < 260 && !q.material.transparent;
      if (D.to !== null) { const g = D.to - D.a, st = D.v * dt * (D.kick ? 1 : clamp(Math.abs(g) * 2.2 + 0.25, 0.25, 1)); if (Math.abs(g) <= st) { D.a = D.to; const hit = D.kick; D.kick = false; D.to = null; if (hit && Math.abs(D.a) > 0.5) { D.to = D.a * 0.86; D.v = 2.2; } if (Math.abs(D.a) < 0.01) { D.a = 0; D.lat = true; D.push = 0; b.set(D.p.x + D.u.x * D.w, D.p.y + 1, D.p.z + D.u.z * D.w); G.snd.play('doorshut', 0.45, 0.95 + R() * 0.1, b, { near: 2 }); } } else D.a += Math.sign(g) * st; this.pose(D); }
      if (d2 < 3600 && (D.lt = (D.lt || 0) - dt) <= 0) { D.lt = 0.25 + R() * 0.2; this.dir(D, D.a, a); b.copy(D.p).addScaledVector(a, D.w * 0.5); const s = this.side(D, e.x, e.z) > 0 ? 1 : -1; b.y += 1.3; const px = -a.z * s, pz = a.x * s, mk = () => Array.from({ length: 6 }, () => new T.Color()), lm = L => L.reduce((q, c) => q + c.r + c.g * 2 + c.b * 0.4, 0); D.am ||= mk(); D.a2 ||= mk(); b.x += px * 0.3; b.z += pz * 0.3; this.world.ambient(b, D.am); b.x += px * 0.6; b.z += pz * 0.6; this.world.ambient(b, D.a2); if (lm(D.a2) > lm(D.am)) [D.am, D.a2] = [D.a2, D.am]; // 문틈이나 벽 옆이라 어둡게 재지면 조금 떨어진 자리의 빛을 쓴다
        const q = D.lit, h = s > 0 ? 0 : 3; if (q && q[h] >= 0) { // 문 옆 벽이 받는 빛(구워 둔 것)에 밝기를 맞춘다
          const nx = px * px, nz = pz * pz, X = D.am[px < 0 ? 1 : 0], Z = D.am[pz < 0 ? 5 : 4], k = this.irr, o = (this.world.ref || 0) * 0.04; ['r', 'g', 'b'].forEach((c, i) => { const g = clamp((q[h + i] * this.world.doorLit.K + o) / Math.max(1e-6, (X[c] * nx + Z[c] * nz) * k), 0.01, 8); for (const e of D.am) e[c] *= g; });
        }
        D.uAC.value.forEach((c, i) => c.lerp(D.am[i], D.li ? 0.5 : 1)); D.li = 1; { const g = D.gp ??= D.o.getObjectByName('pane') || 0, m = lm(D.uAC.value) / 20; if (g) g.material.color.setRGB(m * 0.022, m * 0.031, m * 0.029); } /* 유리의 옅은 색도 그 자리의 밝기를 따른다 */ }
    }
  }
}
