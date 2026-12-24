// 부서지는 것들: 통과 상자, 4장의 얼음 덩이, 5장의 붉은 결정. 베거나 구르거나 쏘거나 화약통에 휘말리면 깨지고, 영혼 조각이 나온다
import { G } from './game.js'; import { Snd } from './sound.js'; import { add, sub, scl, d2, len, dot, abs, min, max, floor, sin, cos, PI, TAU, rnd, qyaw, qaxis, qmul } from './math.js'; import { fill } from './guide.js';
const KIND = { 1: ['crate', 'barrel', 'crate'], 2: ['barrel', 'crate', 'red'], 3: ['crate', 'barrel', 'crate'], 4: ['crate', 'barrel', 'barrel'] }, LOOK = { ice: [0.10, 0.34, 0.62], red: [0.06, 0.24, 0.62] };
let L = [];
export function set(ch) {
  L = []; const h = G.hero, K = KIND[ch]; if (!K || G.run?.arena) return; const F = fill(h); if (!F) return; let s = ch * 7919 + 13; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647), B = F.b, keep = [...(G.chests ?? []).map(c => c.p), ...(G.kegs ?? []).map(k => k.p), ...(G.notes ?? []).map(n => n.p), h.p], ok = (x, z) => { const k = F.id(x, z); return F.D[k] < 1e8; };
  // 벽에 붙은 자리를 앞으로 가며 띄엄띄엄 고른다
  for (let z = B.z + 4; z < B.z + B.h * B.c - 4; z += 7 + r() * 7) { const side = r() < 0.5 ? 1 : -1, xs = []; for (let x = B.x + 1; x < B.x + B.w * B.c - 1; x += 0.35) { const w = G.W.wallAt(x, z); if (w > 0.5 && w < 0.9 && ok(x, z)) xs.push(x); } if (!xs.length) continue; const x = side > 0 ? xs.at(-1) : xs[0], n = 2 + floor(r() * 2.2); for (let i = 0; i < n; i++) { const px = x - side * (i % 2) * 0.55 * r(), pz = z + (i - (n - 1) / 2) * 0.92, w = G.W.wallAt(px, pz); if (w < 0.42 || w > 1.5 || !ok(px, pz) || keep.some(q => d2(q, [px, 0, pz]) < 2.2) || L.some(q => d2(q.p, [px, 0, pz]) < 0.8)) continue; const k = K[floor(r() * K.length)]; L.push({ p: [px, G.W.y(px, pz), pz], k, y: r() * TAU, s: k === 'crate' ? 0.72 + r() * 0.2 : k === 'barrel' ? 0.9 + r() * 0.15 : 0.62 + r() * 0.3 }); } }
}
export function crack(o, dir) {
  if (o.dead) return; o.dead = true; const p = add(o.p, [0, 0.45, 0]), fx = G.fx, wood = o.k === 'crate' || o.k === 'barrel'; for (let i = 0; i < 6; i++) G.debris(p, 4.5, wood ? 'plank' : 'rock', wood ? rnd(0.5, 0.9) : rnd(0.12, 0.3)); fx.puff(p, 5, { v: 2, s: 0.2, s1: 0.9, a: 0.3, c: wood ? undefined : LOOK[o.k] }); fx.spark(p, 8, dir ?? [0, 0.6, 0], { v: 5, c: wood ? [4, 2.4, 1] : o.k === 'ice' ? [1.4, 3.6, 5.5] : [7, 0.8, 1.2] }); Snd.at(wood ? 'wood' : 'break', p, rnd(0.95, 1.25), 0.9); G.soul(p, 1 + floor(rnd(2.4)));
  const h = G.hero, q = Math.random(); if (q < 0.05 && h.flask < 5) { h.flask++; G.inv.pot = h.flask; G.ui.pop('물약 하나'); Snd.sfx('heal', 1.3, 0.6); } else if (q < 0.16 && h.gun && h.ammo < h.ammoMax) { h.ammo = min(h.ammoMax, h.ammo + 3); G.ui.pop('단검 셋'); Snd.sfx('click'); }
}
export const near = (p, r) => { for (const o of L) if (!o.dead && d2(o.p, p) < r && abs(o.p[1] - p[1]) < 2.4) crack(o); };
export const line = (a, b) => { const v = sub(b, a), D = len(v) || 1, u = scl(v, 1 / D); for (const o of L) { if (o.dead) continue; const c = sub(add(o.p, [0, 0.45, 0]), a), t = dot(c, u); if (t > 0 && t < D + 0.4 && len(sub(c, scl(u, t))) < 0.5) crack(o, u); } };
export function tick(put2) {
  const h = G.hero, I = G.inst; if (h.ride) return; const cut = h.inHit?.() && ['atk', 'skill', 'air'].includes(h.st), R = cut ? (h.A?.r ?? 2.6) - 0.3 : 0, fast = h.st === 'dodge' || h.spd > 7.2;
  for (const o of L) { if (o.dead) continue; const d = d2(o.p, h.p); if (d > 48) continue; const c = LOOK[o.k]; c ? put2(I.spike, o.p, o.s, qyaw(o.y), 0, c) : put2(I[o.k], o.p, o.s, qyaw(o.y)); if (d > 4 || abs(o.p[1] - h.p[1]) > 2) continue; if (cut && d < R + 0.3 && (d < 0.9 || abs(((h.yaw - Math.atan2(o.p[0] - h.p[0], o.p[2] - h.p[2]) + PI * 3) % TAU) - PI) < (h.A?.a ?? 1.3) + 0.2)) { crack(o, [sin(h.yaw), 0.4, cos(h.yaw)]); continue; } if (d < 0.85 && fast) { crack(o); continue; } if (d < 0.68 && d > 0.01 && !h.air) { const k = (0.68 - d) / d; h.p[0] += (h.p[0] - o.p[0]) * k; h.p[2] += (h.p[2] - o.p[2]) * k; } }
}
export const list = () => L; void max; void qaxis; void qmul;
