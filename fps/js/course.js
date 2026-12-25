// 사격 코스: 정해진 길을 달리며 튀어나오는 과녁을 쏘고 시간을 잰다. 길과 과녁 자리는 맵마다 늘 같다
import * as T from 'three'; import { GUNS } from './armory.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), $ = id => document.getElementById(id), sec = t => t.toFixed(2);
const seed = s => { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619); const r = () => ((h = Math.imul(h ^ (h >>> 15), 2246822507) ^ (h >>> 13)) >>> 0) / 4294967296; for (let i = 0; i < 6; i++) r(); return r; };
const LONG = { warehouse: 62, metro: 105, yard: 120, village: 115 }, REACH = { warehouse: 13, metro: 17, yard: 24, village: 21 };
// 길: 시작 자리에서 이름 붙은 곳들을 알맞은 거리로 이어 간다. 과녁: 길을 5~7m 갈 때마다 그 자리에서 보이는 곳에 하나
export function plan(W, M, map) {
  const N = W.nav, r = seed('course3' + map), left = [...M.intel, ...(M.zones || [])].filter((q, i, L) => L.findIndex(p => Math.hypot(p.p[0] - q.p[0], p.p[2] - q.p[2]) < 4) === i), P = []; let x = M.start[0], z = M.start[1], L = 0, name = ''; const len = w => w.slice(1).reduce((a, p, i) => a + Math.hypot(p[0] - w[i][0], p[1] - w[i][1]), 0);
  while (L < LONG[map] && left.length) {
    const C = left.map(q => { for (let k = 0; k < 40; k++) { const a = k * 2.4, d = k * 0.07, u = q.p[0] + Math.cos(a) * d, v = q.p[2] + Math.sin(a) * d; if (N.dist(u, v) < 0.45) continue; const w = N.path(x, z, u, v, 0.42) || N.path(x, z, u, v); return w && { q, w, l: len(w), u, v }; } }).filter(Boolean); if (!C.length) break;
    const f = LONG[map] * 0.28, back = w => { let n = 0; for (const p of w) if (P.some(o => Math.hypot(o[0] - p[0], o[1] - p[1]) < 1.6)) n++; return n / w.length; }; for (const c of C) c.s = Math.abs(c.l - f) / f + back(c.w) * 1.6 + r() * 0.35; C.sort((a, b) => a.s - b.s); const c = C[0]; left.splice(left.indexOf(c.q), 1); if (c.l < 3) continue; P.push(...c.w); L += c.l; x = c.u; z = c.v; name = c.q.n;
  }
  const S = []; let s = 0; for (let i = 1; i < P.length; i++) { const [ax, az] = P[i - 1], [bx, bz] = P[i], l = Math.hypot(bx - ax, bz - az); if (l < 1e-4) continue; for (let d = 0; d < l; d += 0.5) S.push([ax + ((bx - ax) * d) / l, az + ((bz - az) * d) / l, s + d]); s += l; } S.push([x, z, s]);
  const at = d => S[Math.min(S.length - 1, Math.max(0, S.findIndex(p => p[2] >= d) < 0 ? S.length - 1 : S.findIndex(p => p[2] >= d)))], off = (u, v) => S.reduce((m, p) => Math.min(m, Math.hypot(p[0] - u, p[1] - v)), 9), sees = (p, u, v) => { const e = V(p[0], N.ground(p[0], p[1]) + 1.55, p[1]); return [1.62, 1.0].every(h => { const d = V(u, N.ground(u, v) + h, v).sub(e), l = d.length(), t = W.ray(e, d.multiplyScalar(1 / l), l, {}); return !t; }); };
  const Q = []; for (let d = 3.5; d < s - 3; d += 4.6 + r() * 2.2) {
    const p = at(d), n = at(d + 3), h = Math.atan2(n[1] - p[1], n[0] - p[0]); let b = null; for (let k = 0; k < 70; k++) { const a = h + (r() - 0.5) * 2.3, l = 4.5 + r() * (REACH[map] - 4.5), u = p[0] + Math.cos(a) * l, v = p[1] + Math.sin(a) * l; if (N.dist(u, v) < 0.42 || Math.abs(N.ground(u, v) - N.ground(p[0], p[1])) > 2.6 || off(u, v) < 0.95 || Q.some(q => Math.hypot(q.x - u, q.z - v) < 2.6) || !sees(p, u, v)) continue; const c = r() + (sees(at(d - 4), u, v) ? 0 : 0.8) + (N.dist(u, v) < 1.4 ? 0.4 : 0); if (!b || c > b.c) b = { x: u, z: v, s: d, c, yaw: Math.atan2(p[0] - u, p[1] - v) }; }
    if (!b) continue; Q.push(b); if (Q.filter(q => !q.good).length % 4 === 3) { for (const w of [0.72, -0.72, 0.95, -0.95]) { const u = b.x + Math.cos(b.yaw) * w, v = b.z - Math.sin(b.yaw) * w; if (N.dist(u, v) > 0.3 && off(u, v) > 0.7 && sees(p, u, v)) { Q.push({ x: u, z: v, s: d, yaw: b.yaw, good: 1 }); break; } } }
  }
  const foe = Q.filter(q => !q.good).length; return { S, Q, L: s, name, foe, par: s / 3.2 + foe * 0.75 };
}
let TB; const paint = f => { const c = new OffscreenCanvas(256, 512), x = c.getContext('2d'); f(x); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };
// 인질 과녁: 흰 판에 두 손을 든 파란 사람
const good = () => (TB ||= paint(x => { x.fillStyle = '#e9ecea'; x.fillRect(0, 0, 256, 512); x.fillStyle = '#2f6fae'; x.beginPath(); x.ellipse(128, 118, 40, 52, 0, 0, 7); x.fill(); x.beginPath(); x.roundRect(66, 186, 124, 340, 34); x.fill(); x.lineWidth = 34; x.lineCap = 'round'; x.strokeStyle = '#2f6fae'; for (const s of [-1, 1]) { x.beginPath(); x.moveTo(128 + s * 50, 216); x.lineTo(128 + s * 98, 170); x.lineTo(128 + s * 88, 66); x.stroke(); } x.fillStyle = '#fff'; x.font = '700 58px sans-serif'; x.textAlign = 'center'; x.fillText('인질', 128, 330); }));
export const course = (Base, target) => class Course extends Base {
  start() {
    const G = this.G, W = G.world, map = G.mis.map, C = (this.C = W.crs ||= plan(W, this.M, map)), N = W.nav, st = t => [0, 1, 2, 3, 4, 5].map(i => (i === 4 ? new T.MeshStandardMaterial({ map: t, roughness: 0.85 }) : wood)), wood = new T.MeshStandardMaterial({ color: '#8a7350', roughness: 0.9 }), pm = new T.MeshStandardMaterial({ color: '#3a3f39', roughness: 0.7, metalness: 0.4 }), bg = new T.BoxGeometry(0.46, 0.92, 0.02), pg = new T.BoxGeometry(0.05, 1.0, 0.05), mats = [st(target()), st(good())]; this.trash = [bg, pg, wood, pm, mats[0][4], mats[1][4]];
    this.L = C.Q.map(q => { const g = new T.Group(), a = new T.Group(), m = new T.Mesh(bg, mats[q.good ? 1 : 0]), p = new T.Mesh(pg, pm); m.position.y = 1.24; p.position.y = 0.4; m.castShadow = p.castShadow = true; a.add(m, p); a.rotation.x = -1.45; g.add(a); g.position.set(q.x, N.ground(q.x, q.z), q.z); g.rotation.y = q.yaw; G.scene.add(g); return { ...q, g, a, up: 0, hp: 100, out: false, on: false, cs: Math.cos(q.yaw), sn: Math.sin(q.yaw) }; });
    // 바닥의 길 표시
    const s = new T.Shape(); s.moveTo(0, 0.26); s.lineTo(0.22, -0.02); s.lineTo(0.22, -0.16); s.lineTo(0, 0.10); s.lineTo(-0.22, -0.16); s.lineTo(-0.22, -0.02); s.closePath(); const cg = new T.ShapeGeometry(s); cg.rotateX(-Math.PI / 2); const cm = new T.MeshBasicMaterial({ color: '#7fd0ff', transparent: true, opacity: G.night ? 0.34 : 0.62, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }), I = []; for (let i = 3; i < C.S.length - 1; i += 4) I.push(i); this.ar = new T.InstancedMesh(cg, cm, I.length); this.ar.frustumCulled = false; this.ar.renderOrder = 1.5; const o = new T.Object3D(); I.forEach((i, k) => { const a = C.S[i - 1], b = C.S[i + 1]; o.position.set(C.S[i][0], N.ground(C.S[i][0], C.S[i][1]) + 0.035, C.S[i][1]); o.rotation.y = Math.atan2(-(b[0] - a[0]), -(b[1] - a[1])); o.updateMatrix(); this.ar.setMatrixAt(k, o.matrix); }); G.scene.add(this.ar); this.trash.push(cg, cm);
    this.i = 0; this.go = 0; this.pen = 0; this.hit = 0; this.heads = 0; this.bad = 0; this.split = []; this.key = `ct_${map}_${G.mis.time}`; this.best = G.rec.store.get(this.key, null); this.end3 = V(...((e) => [e[0], N.ground(e[0], e[1]), e[1]])(C.S.at(-1))); G.say(`바닥의 푸른 화살표를 따라가라. 움직이거나 쏘면 시계가 돈다${this.best ? `. 최고 ${sec(this.best.t)}초` : ''}`, 6);
  }
  get time() { return this.go ? this.t - this.go : 0; }
  label() { return ['시간', `${this.time.toFixed(1)}초`]; }
  run() { if (this.go) return; this.go = this.t; this.G.snd.play('beep', 0.7, 1.4); }
  ray(o, d, max) {
    let best = null; for (const q of this.L) {
      if (q.up < 0.6 || q.out) continue; const px = o.x - q.x, pz = o.z - q.z, oz = px * q.sn + pz * q.cs, dz = d.x * q.sn + d.z * q.cs, t = (0.01 - oz) / (dz || 1e-9); if (t <= 0 || t > max || (best && t > best.d)) continue; const x = px * q.cs - pz * q.sn + (d.x * q.cs - d.z * q.sn) * t, y = o.y + d.y * t - q.g.position.y; if (Math.abs(x) < 0.23 && y > 0.78 && y < 1.70) best = { d: t, q, n: V(q.sn, 0, q.cs), part: Math.hypot(x, (y - 1.52) * 0.9) < 0.10 ? 'head' : Math.hypot(x * 1.1, y - 1.16) < 0.24 ? 'chest' : 'arm' };
    } return best;
  }
  shot(h, dmg) {
    const G = this.G, q = h.q; if (q.out) return; this.run(); if (q.good) { q.out = true; this.pen += 5; this.bad++; G.snd.play('beep', 0.8, 0.5); this.word('인질을 쐈다. 5초 더한다', 1.6); return; }
    q.hp -= dmg; if (h.part === 'head') q.hp -= 40; if (q.hp > 0) return; q.out = true; this.hit++; G.st.kills++; if (h.part === 'head') { this.heads++; G.st.heads++; this.pen -= 0.3; } const k = this.L.indexOf(q), t = this.time + this.pen, b = this.best?.k?.[k]; this.split[k] = +t.toFixed(2); G.mark(true, h.part); this.word(b ? `${sec(t)}  ${t <= b ? '−' : '+'}${sec(Math.abs(t - b))}` : sec(t), 1.1, b ? (t <= b ? '#8fe6b0' : '#ff9a80') : '');
  }
  word(s, d, c = '') { const e = $('say'); e.textContent = s; e.style.color = c; e.classList.add('on'); this.sy = d; }
  update(dt) {
    const G = this.G, p = G.pl.pos, S = this.C.S; this.t += dt; if (this.sy > 0 && (this.sy -= dt) <= 0) { $('say').classList.remove('on'); $('say').style.color = ''; } if (!this.go && Math.hypot(p.x - S[0][0], p.z - S[0][1]) > 0.7) this.run();
    let bi = -1, bd = 3.2; for (let k = this.i; k < Math.min(S.length, this.i + 26); k++) { const d = Math.hypot(S[k][0] - p.x, S[k][1] - p.z); if (d < bd) { bd = d; bi = k; } } if (bi > this.i) this.i = bi; const s = S[this.i][2];
    for (const q of this.L) { if (!q.on && s >= q.s - 0.3) { q.on = true; q.g.updateMatrixWorld(); G.snd.play('snap', 0.7, 0.85, q.g.position, { near: 3 }); } const to = q.on && !q.out ? 1 : 0; if (q.up !== to) { q.up = clamp(q.up + Math.sign(to - q.up) * dt * 6.5); q.a.rotation.x = -1.45 * (1 - q.up * q.up * (3 - 2 * q.up)); } }
    if (this.go && this.i >= S.length - 6 && Math.hypot(p.x - this.end3.x, p.z - this.end3.z) < 1.8) { this.left3 = this.L.filter(q => !q.good && !q.out).length; this.pen += this.left3 * 3; this.total = this.time + this.pen; G.snd.play('beep', 0.8, 1.6); G.finish(true); }
  }
  mark() { return [{ p: this.end3, c: 'goal', n: '도착' }]; }
  score() {
    const G = this.G, t = this.total, P = this.C.par, g = t <= P ? 'S' : t <= P * 1.22 ? 'A' : t <= P * 1.5 ? 'B' : t <= P * 2 ? 'C' : 'D', gid = G.arms.W[0]?.gid || G.arms.w.gid, b = this.best; this.msg = b ? (t < b.t ? `새 기록이다. ${sec(b.t - t)}초 줄였다` : `최고 기록은 ${sec(b.t)}초 (${GUNS[b.g]?.name || ''})`) : '이 코스의 첫 기록이다'; if (!b || t < b.t) G.rec.store.set(this.key, { t: +t.toFixed(2), g: gid, k: this.split });
    const n = this.C.foe; return { g, p: Math.round(clamp(P / t) * 100), s: Math.round(clamp(P / t, 0, 2) * 1000), L: [['시간', 50, clamp(P / t)], ['과녁', 25, this.hit / n], ['머리', 10, clamp(this.heads / n / 0.4)], ['인질', 15, this.bad ? clamp(1 - this.bad / 3) : 1]] };
  }
  note() { $('es').textContent = `${sec(this.total)}초`; $('eb').textContent = `${this.msg}. S 는 ${sec(this.C.par)}초`; }
  end() { for (const q of this.L || []) this.G.scene.remove(q.g); if (this.ar) { this.G.scene.remove(this.ar); this.ar.dispose(); } for (const x of this.trash || []) x.dispose(); this.L = []; this.ar = null; this.trash = null; $('say').style.color = ''; }
  result() { return [this.left3 ? `과녁 ${this.left3}개를 놓쳤다` : this.bad ? '인질이 다쳤다' : '코스를 모두 통과했다', '']; }
};
