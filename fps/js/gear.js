// 장비: 던지거나 놓는 것 셋과 몸에 지니는 것 둘. 하나만 고른다
import * as T from 'three'; import { NADE } from './nades.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = Math.random, rn = a => (R() - 0.5) * 2 * a, a = V(), b = V(), $ = id => document.getElementById(id), HIT = {};
export const GEAR = {
  fire: { name: '소이탄', n: 2, note: '떨어진 자리가 9초 동안 불탄다. 길을 막거나 숨은 적을 몰아낸다.' }, clay: { name: '지향성 지뢰', n: 2, note: '보는 쪽을 향해 놓는다. 적이 그 앞을 지나가면 터진다.' }, c4: { name: '원격 폭탄', n: 3, note: 'G 로 던져 붙이고, G 를 한 번 더 누르면 터진다.' },
  vest: { name: '방탄복', note: '맞는 피해를 60까지 대신 받아 준다.' }, sense: { name: '심박 감지기', note: '20m 안의 적이 위쪽 나침반에 빨간 점으로 뜬다.' },
};
Object.assign(NADE, { fire: { name: '소이탄', fuse: 1.9, r: 0.032 }, clay: { name: '지향성 지뢰', fuse: 1e9, r: 0.03 }, c4: { name: '원격 폭탄', fuse: 1e9, r: 0.02 } });
export class Gear {
  constructor(G) { this.G = G; this.M = []; this.C = null; this.F = []; this.t = 0; this.dots = []; }
  get id() { return this.G.kit.gear; }
  reset() { for (const m of this.M) this.G.nades.remove(m.o); this.M = []; this.C = null; this.F = []; this.dots = []; this.G.pl.armor = this.id === 'vest' ? 60 : 0; }
  give(nade) { const g = GEAR[this.id]; if (g?.n) nade[this.id] = this.G.cap(this.id); return nade; }
  // G 를 눌렀을 때 먼저 할 일이 있으면 참
  press(k) { if (k !== 'c4' || !this.C) return false; const c = this.C; this.C = null; if (c.t <= 0) return false; this.G.snd.play('beep', 0.7); c.boom = 0.28; return true; }
  // 되감기: 그 사이 놓은 지뢰와 원격 폭탄은 거두고, 그 사이 터진 지뢰는 도로 놓는다
  back(T0, M, C) { const N = this.G.nades; for (const m of this.M) if (!M.includes(m)) N.remove(m.o); for (const m of M) if (!this.M.includes(m)) { const o = N.model('clay'); o.position.copy(m.p); o.rotation.y = Math.atan2(-m.d.x, -m.d.z); N.add(o); m.o = o; m.arm = 0; } this.M = [...M]; if (this.C !== C) { if (this.C) { N.remove(this.C.o); N.L = N.L.filter(n => n !== this.C); } this.C = N.L.includes(C) ? C : null; } this.F = this.F.filter(f => f.t > T0); for (const f of this.F) f.t -= T0; }
  // 지뢰를 발 앞에 놓는다
  place() {
    const G = this.G, p = G.pl, W = G.world, d = V(-Math.sin(p.yaw), 0, -Math.cos(p.yaw)), h = W.ray(a.copy(p.eye).setY(p.eye.y - 0.7), d, 1.1, HIT), L = h ? Math.max(0.25, h.d - 0.12) : 0.95, at = p.pos.clone().addScaledVector(d, L); at.y = W.nav.ground(at.x, at.z) + 0.004; const o = G.nades.model('clay'); o.position.copy(at); o.rotation.y = p.yaw; G.nades.add(o); this.M.push({ o, p: at, d, arm: 1.1 }); G.snd.play('bounce', 0.5, 0.8, at); G.say('지뢰를 놓았다. 앞을 지나가지 마라', 1.8);
  }
  update(dt) {
    const G = this.G; this.t += dt;
    for (const m of [...this.M]) { m.arm -= dt; if (m.arm > 0) continue; if (m.arm < -0.1) m.arm = -0.02; else continue; for (const f of G.foes) { if (f.dead) continue; a.copy(f.m.pos).sub(m.p); if (Math.abs(a.y) > 1.4) continue; a.y = 0; const L = a.length(); if (L > 4.2 || L < 0.2 || a.multiplyScalar(1 / L).dot(m.d) < 0.55) continue; if (G.world.ray(b.copy(m.p).setY(m.p.y + 0.35), a, L - 0.3, HIT)) continue; this.blow(m); break; } }
    const c = this.C; if (c && c.boom === undefined && c.v.lengthSq() < 0.001 && !c.tip) { c.tip = 1; G.say('붙었다. G 를 누르면 터진다', 2.2); }
    for (const n of [...G.nades.L]) if (n.kind === 'c4' && n.boom !== undefined && (n.boom -= dt) <= 0) { n.t = 0; n.boom = undefined; }
    // 불바다: 안에 있으면 탄다. 적은 뛰쳐나온다
    for (const f of [...this.F]) { f.t += dt; if (f.t > f.d) { this.F.splice(this.F.indexOf(f), 1); continue; } f.k -= dt; const hot = f.k <= 0; if (hot) f.k = 0.3; const r = f.r * Math.min(1, 0.35 + f.t * 1.4); if (hot) { G.rew.past = f.past; for (const m of G.all) if (!m.dead && Math.abs(m.m.pos.y - f.p.y) < 1.5 && Math.hypot(m.m.pos.x - f.p.x, m.m.pos.z - f.p.z) < r) { m.hurt(m.side ? 5 : 13, 'leg', 0, V(0, 0.2, 0), m.m.P[2].clone(), 'burn'); if (!m.dead && !m.side && R() < 0.5) m.flee(f.p); } const p = G.pl; if (Math.hypot(p.pos.x - f.p.x, p.pos.z - f.p.z) < r && Math.abs((p.gy || 0) - f.p.y) < 1.2) G.hurt(9, f.p, 'fire'); G.rew.past = 0; } }
    if (this.id === 'sense' && G.mode === 'play') { this.pulse = (this.pulse || 0) - dt; if (this.pulse <= 0) { this.pulse = 1.4; this.dots = []; for (const f of G.foes) if (!f.dead) { const d = Math.hypot(f.m.pos.x - G.pl.pos.x, f.m.pos.z - G.pl.pos.z); if (d < 20) this.dots.push({ p: f.m.pos.clone(), d }); } this.at = this.t; if (this.dots.length) G.snd.play('tick', 0.35, this.dots.some(d => d.d < 8) ? 1.5 : 1); } }
  }
  blow(m) {
    const G = this.G, p = m.p.clone().setY(m.p.y + 0.25); this.M.splice(this.M.indexOf(m), 1); G.nades.remove(m.o); G.rew.tool = 1; G.nades.blast(p, null, 0.8); for (let i = 0; i < 60; i++) { a.copy(m.d).multiplyScalar(16 + R() * 26).add(b.set(rn(9), rn(3) + 1.5, rn(9))); G.fx.part(p, a.clone(), { s: 0.005, k: 0, c: [22, 12, 4], d: 0.12 + R() * 0.3, drag: 1.6 }); }
    for (const f of [...G.foes]) { if (f.dead) continue; a.copy(f.m.pos).sub(m.p); a.y = 0; const L = a.length(); if (L > 13 || L < 0.1 || a.multiplyScalar(1 / L).dot(m.d) < 0.6) continue; if (G.world.ray(b.copy(p).setY(p.y + 0.5), a, L - 0.3, HIT)) continue; f.hurt(190 * (1 - L / 16), 'chest', 2, a.clone().setY(0.25).normalize().multiplyScalar(1.5), f.m.P[2].clone(), 'frag'); } G.rew.tool = 0;
  }
  burn(p) { const G = this.G, q = p.clone(); q.y = Math.max(0, G.world.nav.ground(p.x, p.z)); if (q.y > p.y + 0.4) q.y = 0; this.F.push({ p: q, t: 0, d: 9, r: 2.5, k: 0, past: this.G.rew?.past || 0 }); for (let i = 0; i < 7; i++) { const t = (i / 6) * 6.28, k = i ? 1.55 : 0; G.nades.fires.push({ p: q.clone().add(b.set(Math.cos(t) * k, 0.12, Math.sin(t) * k)), t: -i * 0.05, d: 8.6 + R() * 0.8, em: 0, pool: 1 }); } G.nades.fire(p); const g = G.world.ray(q.clone().setY(q.y + 0.4), V(0, -1, 0), 0.8, HIT), L = G.fx.amb(a.copy(q).setY(q.y + 0.4)); if (g) for (const s of [2.6, 1.8, 1.1]) G.fx.decal(q.clone().setY(q.y + 0.4 - g.d), g.n.clone(), 0, s, L.map(x => x * 0.07)); G.snd.play('hiss', 0.9, 0.55, q, { near: 7 }); for (const f of G.foes) if (!f.dead && f.m.pos.distanceTo(q) < 4) f.flee(q); }
}
