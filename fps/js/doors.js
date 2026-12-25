// 여닫이문: 걸어가 밀거나 F 로 조용히 열고, 달려들면 차서 연다. 닫힌 문은 시야를 막고, 나무라서 총알은 뚫린다. 적과 분대원도 문을 열고 다닌다
import * as T from 'three'; import { Tris } from './solid.js'; import { patch } from './world.js'; import { AMB } from './man.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), a = V(), b = V(), H = 2.09, TH = 0.021, R = Math.random, HIT = {};
// 문이 달릴 자리: [돌쩌귀 x, y, 반대쪽 x, y, 바닥] (블렌더 좌표. 게임의 z 는 -y). 산업단지 사무동의 방 입구들
const O = (x, y, L) => L.map(([p, q, r, s]) => [p + x, q + y, r + x, s + y, 0]);
export const DOORS = { yard: O(16, 14, [[3.2, 8.8, 4.25, 8.8], [8.85, 8.8, 7.8, 8.8], [15.1, 8.8, 16.15, 8.8], [21.55, 8.8, 20.5, 8.8], [1.6, 11.2, 2.65, 11.2], [8.65, 11.2, 7.6, 11.2], [14.3, 11.2, 15.35, 11.2], [10.9, 3.6, 10.9, 4.65], [13.1, 16.7, 13.1, 15.65], [5.6, 5.05, 5.6, 4.0], [18.4, 1.0, 18.4, 2.05], [18.8, 17.85, 18.8, 16.8]]) };

// 문짝: 모서리를 깎은 판, 발판 쇠, 손잡이, 돌쩌귀. x 는 돌쩌귀에서 바깥으로, z 가 두께
function leaf(w) {
  const wood = [], met = [], add = (L, g, x, y, z) => { g.translate(x, y, z); L.push(g.toNonIndexed()); }, c = 0.004;
  const s = new T.Shape(); s.moveTo(0, 0); s.lineTo(w - c * 2, 0); s.lineTo(w - c * 2, H - c * 2); s.lineTo(0, H - c * 2); s.closePath(); const g = new T.ExtrudeGeometry(s, { depth: TH * 2 - c * 2, bevelEnabled: true, bevelThickness: c, bevelSize: c, bevelSegments: 2 }); add(wood, g, c, c + 0.012, -TH + c);
  for (const e of [-1, 1]) {
    add(met, new T.BoxGeometry(w - 0.06, 0.20, 0.0016), w / 2, 0.13, e * (TH + 0.0008)); add(met, new T.CylinderGeometry(0.026, 0.026, 0.007, 24).rotateX(Math.PI / 2), w - 0.065, 1.0, e * (TH + 0.0035)); add(met, new T.CylinderGeometry(0.0095, 0.0095, 0.045, 14).rotateX(Math.PI / 2), w - 0.065, 1.0, e * (TH + 0.026)); add(met, new T.CapsuleGeometry(0.0095, 0.105, 6, 14).rotateZ(Math.PI / 2), w - 0.112, 1.0, e * (TH + 0.046)); add(met, new T.CylinderGeometry(0.014, 0.015, 0.006, 20).rotateX(Math.PI / 2), w - 0.065, 0.9, e * (TH + 0.003));
  }
  add(met, new T.BoxGeometry(0.0015, 0.20, 0.026), w + 0.0004, 1.0, 0); for (const y of [0.22, 1.05, 1.86]) add(met, new T.CylinderGeometry(0.0075, 0.0075, 0.10, 12), -0.004, y, 0);
  const join = (L, k) => { let n = 0; for (const q of L) n += q.attributes.position.count; const r = new T.BufferGeometry(), P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2); let i = 0; for (const q of L) { P.set(q.attributes.position.array, i * 3); N.set(q.attributes.normal.array, i * 3); i += q.attributes.position.count; q.dispose(); } for (let j = 0; j < n; j++) { U[j * 2] = Math.abs(N[j * 3]) > 0.7 ? P[j * 3 + 2] : P[j * 3] + k; U[j * 2 + 1] = P[j * 3 + 1]; } r.setAttribute('position', new T.BufferAttribute(P, 3)); r.setAttribute('normal', new T.BufferAttribute(N, 3)); r.setAttribute('uv', new T.BufferAttribute(U, 2)); return r; };
  return [join(wood, R() * 3), join(met, 0)];
}
const AMBI = { key: 'door', pars: AMB + 'uniform float uRef;', baked: '{ vec3 wn = normalize((vec4(normal, 0.) * viewMatrix).xyz); bakedIrr = acube(wn) * 1.8; bakedSpec = clamp(dot(bakedIrr, vec3(.3, .6, .1)) / uRef, .02, 2.); }' };

export class Doors {
  constructor(world) {
    this.world = world; this.L = []; const tile = world.arch.find(m => m.name === 'door')?.material; for (const [x0, y0, x1, y1, f] of DOORS[world.map] || []) this.make(V(x0, f, -y0), V(x1, f, -y1), tile); this.reset();
  }
  make(h, e, tile) {
    // 벽 사이를 재서 문틀에 꼭 맞춘다
    const W = this.world, u = e.clone().sub(h).normalize(), mid = h.clone().add(e).multiplyScalar(0.5).setY(h.y + 1.2), n = V(-u.z, 0, u.x), l = W.ray(mid, u.clone().negate(), 1.2, {})?.d, r = W.ray(mid, u, 1.2, {})?.d; if (!l || !r || l + r < 0.7 || l + r > 1.4) return console.warn('문 자리를 못 쟀다', h.x, h.z, l, r);
    const p = mid.clone().addScaledVector(u, -l + 0.008).setY(h.y), w = l + r - 0.014, [g, k] = leaf(w), uAC = { value: Array.from({ length: 6 }, () => new T.Color(0.1, 0.1, 0.1)) }, m = patch(new T.MeshStandardMaterial({ map: tile?.map, normalMap: tile?.normalMap, roughnessMap: tile?.roughnessMap, roughness: 1, metalness: 0 }), { ...AMBI, uniforms: { uAC }, color: 'diffuseColor.rgb = vec3(dot(diffuseColor.rgb, vec3(.6, .3, .1))) * 5.0 * vec3(1., .60, .36); diffuseColor.rgb *= mix(.78, 1.1, fbm(vMapUv * 1.7));' }), s = patch(new T.MeshStandardMaterial({ color: '#8d8f8e', roughness: 0.36, metalness: 0.9 }), { ...AMBI, uniforms: { uAC }, key: 'doorm' });
    const o = new T.Group(); o.add(new T.Mesh(g, m), new T.Mesh(k, s)); for (const q of o.children) q.receiveShadow = true; o.position.copy(p); W.add(o); const bx = new T.BoxGeometry(w, H, TH * 2).translate(w / 2, H / 2 + 0.012, 0), D = { o, p, u, n, w, uAC, a: 0, v: 0, to: null, lat: true, push: 0, base: Math.atan2(-u.z, u.x), max: [0, 0], dec: [] };
    D.s = { t: new Tris(bx.attributes.position.array, bx.index.array), kind: 'prop', name: 'wooden_door', M: new T.Matrix4(), W: new T.Matrix4(), s: 1, box: new T.Box3(), door: D }; D.bb = new T.Box3(V(0, 0, -TH), V(w, H + 0.02, TH));
    // 어느 쪽으로 얼마나 열리나: 벽에 닿기 직전까지
    for (const e of [0, 1]) { let q = 0; for (let t = 0.09; t < 1.75; t += 0.08) { let ok = true; for (const y of [0.25, 1.0, 1.7]) { this.dir(D, e ? -t : t, a); b.copy(p).setY(p.y + y).addScaledVector(a, 0.14); if (W.ray(b, a, w - 0.13, HIT)) { ok = false; break; } } if (!ok) break; q = t; } D.max[e] = q; }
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
  reset() { for (const D of this.L) { const k = R(), e = R() < 0.5 ? 0 : 1; D.a = k < 0.72 ? 0 : (e ? -1 : 1) * D.max[e] * (k < 0.86 ? 0.25 + R() * 0.3 : 1); D.lat = D.a === 0; D.v = 0; D.to = null; D.push = 0; D.dec = []; this.pose(D); } }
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
    for (const f of by ? [] : G.foes) { if (f.dead || f.K.shield || /heavy|boss/.test(f.kind)) continue; const d = Math.hypot(f.m.pos.x - at.x, f.m.pos.z - at.z); if (d < 1.9 && Math.sign(this.side(D, f.m.pos.x, f.m.pos.z)) !== s) { f.stunned(d < 1.2 ? 1.5 : 0.9); f.m.kb?.set((f.m.pos.x - p.x) * 1.2, 0, (f.m.pos.z - p.z) * 1.2); } }
  }
  blast(G, p, r) { for (const D of this.L) if (this.far(D, p.x, p.z) < r) this.swing(G, D, p, 4); }
  // 몸을 문짝 밖으로 민다. 밀고 있으면 문이 비켜난다
  body(G, p, r, dt, who) {
    for (const D of this.L) {
      if (Math.abs(p.x - D.p.x) > 1.6 || Math.abs(p.z - D.p.z) > 1.6 || Math.abs((p.y || 0) - D.p.y) > 1.2) continue; this.dir(D, D.a, a); const dx = p.x - D.p.x, dz = p.z - D.p.z, t = clamp(dx * a.x + dz * a.z, 0, D.w), cx = dx - a.x * t, cz = dz - a.z * t, d = Math.hypot(cx, cz), m = r + TH; if (d >= m) { if (who === 'me' && D.push) D.push = Math.max(0, D.push - dt * 2); continue; }
      const s = this.side(D, p.x, p.z) > 0 ? -1 : 1, v = who === 'me' ? G.pl.vel : who.m.vel, sp = Math.hypot(v.x, v.z), into = -(v.x * cx + v.z * cz) / (d || 1), k = (m - d) / (d || 1); p.x += cx * k; p.z += cz * k; if (into < 0.25) continue;
      if (D.lat) { D.push += dt; if (who === 'me') { if (sp > 4.7) this.kick(G, D); else if (D.push > 0.16) this.swing(G, D, p, 2); } else if (D.push > 0.12) { who.alert && sp > 3.2 ? this.kick(G, D, p) : this.swing(G, D, p, who.alert ? 2 : 1); D.push = 0; } } else if (D.to === null || Math.sign(D.to - D.a) !== s) { const lim = s > 0 ? D.max[0] : -D.max[1], q = D.a + s * Math.min(3.4, 0.8 + into) * dt; D.to = null; D.a = s > 0 ? Math.min(lim, q) : Math.max(lim, q); this.pose(D); }
    }
  }
  // 바라보는 문
  near(G) {
    const p = G.pl, fx = -Math.sin(p.yaw), fz = -Math.cos(p.yaw); let B = null, bd = 1.75; for (const D of this.L) { if (Math.abs((p.pos.y || 0) - D.p.y) > 1.2) continue; for (const t of Math.abs(D.a) > 0.5 ? [D.a, 0] : [D.a]) { this.dir(D, t, a); const x = D.p.x + a.x * D.w * 0.66 - p.pos.x, z = D.p.z + a.z * D.w * 0.66 - p.pos.z, d = Math.hypot(x, z); if (d < bd && (x * fx + z * fz) / (d || 1) > 0.72) { bd = d; B = D; } } } return B;
  }
  use(G) { const D = this.near(G); if (!D) return false; this.swing(G, D, G.pl.pos, 1); if (Math.abs(D.to) > 0.1) G.noise(3); return true; }
  update(dt, G) {
    const e = G.pl.eye, live = this.world.fresh <= 0; for (const D of this.L) {
      const d2 = (D.p.x - e.x) ** 2 + (D.p.z - e.z) ** 2; D.o.visible = d2 < 3600; for (const q of D.o.children) q.castShadow = live && d2 < 260;
      if (D.to !== null) { const g = D.to - D.a, st = D.v * dt * (D.kick ? 1 : clamp(Math.abs(g) * 2.2 + 0.25, 0.25, 1)); if (Math.abs(g) <= st) { D.a = D.to; const hit = D.kick; D.kick = false; D.to = null; if (hit && Math.abs(D.a) > 0.5) { D.to = D.a * 0.86; D.v = 2.2; } if (Math.abs(D.a) < 0.01) { D.a = 0; D.lat = true; D.push = 0; b.set(D.p.x + D.u.x * D.w, D.p.y + 1, D.p.z + D.u.z * D.w); G.snd.play('doorshut', 0.45, 0.95 + R() * 0.1, b, { near: 2 }); } } else D.a += Math.sign(g) * st; this.pose(D); }
      if (d2 < 3600 && (D.lt = (D.lt || 0) - dt) <= 0) { D.lt = 0.25 + R() * 0.2; this.dir(D, D.a, a); b.copy(D.p).addScaledVector(a, D.w * 0.5); const s = this.side(D, e.x, e.z) > 0 ? 1 : -1; b.x += -a.z * -s * 0.25; b.z += a.x * -s * 0.25; b.y += 1.3; this.world.ambient(b, D.am ||= Array.from({ length: 6 }, () => new T.Color())); D.uAC.value.forEach((c, i) => c.lerp(D.am[i], D.li ? 0.5 : 1)); D.li = 1; }
    }
  }
}
