// 협공: 싸우는 적이 셋 이상이면 한 명이 제자리에서 계속 쏘아 나를 묶고, 한두 명이 내 옆이나 뒤로 돌아간다
import * as T from 'three';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = Math.random, rnd = (a, b) => a + R() * (b - a), wrap = x => Math.atan2(Math.sin(x), Math.cos(x)), a = V(), b = V(), HIT = {};
const GAP = { easy: [28, 38], normal: [15, 23], hard: [11, 16], hell: [8, 12] };
export class Tactics {
  constructor(G) { this.G = G; this.reset(); }
  reset() { this.op = null; this.t = rnd(6, 10); this.n = this.in = 0; }
  clear() { for (const f of this.G.foes) f.cov = f.flk = 0; this.op = null; }
  update(dt) {
    const G = this.G; if (G.mode !== 'play') return; if (G.rew?.loop) { for (const f of G.foes) f.cov = f.flk = 0; this.op = null; this.t = Math.max(this.t, 3); return; } const o = this.op;
    if (!o) { if ((this.t -= dt) > 0) return; this.t = 1.5; this.clear(); if (this.plan()) return; return; }
    o.t += dt; if (o.M.length && o.F.length < 2) { const f = o.M.shift(); if (!f.dead && !f.flk && f.st !== 'stun') this.send(f, o.a0, o.used, o.F); } const s = o.s; if (s.dead || s.tg !== G.pl || s.st === 'stun') s.cov = 0; else if (s.cov) { if (s.st !== 'peek' && !(s.stun > 0) && !s.rl && s.ammo > 0 && /^(hide|think|react)$/.test(s.st)) { s.peek(3); s.sup = Math.min(s.sup, 0.5); } s.t = Math.max(s.t, 0.6); s.sup = Math.min(s.sup, 0.9); }
    let go = 0; for (const f of o.F) { if (f.dead || !f.flk) continue; if (f.st === 'move' && f.next === 'flk') go++; else { f.flk = 0; if (!f.dead && f.st === 'peek') { this.in++; G.snd.voice(f, 'push', { p: 0.8 }); } } }
    if (o.t > 13 || (!go && (o.q = (o.q || 0) + dt) > 2.5)) { this.clear(); const g = GAP[G.lv] || GAP.normal; this.t = rnd(...g); }
  }
  // 돌아갈 자리: 엄호하는 적과 나를 잇는 줄에서 60도 넘게 벗어난 엄폐물. 가는 길이 내 눈에 덜 띄는 쪽을 고른다
  spot(f, a0, used) {
    const G = this.G, P = G.pl.pos, C = []; for (const c of G.covers) { if (c.by && c.by !== f) continue; const dx = c.x - P.x, dz = c.z - P.z, d = Math.hypot(dx, dz); if (d < 5 || d > 16) continue; const an = Math.atan2(dx, dz), w = Math.abs(wrap(an - a0)); if (w < 1.0 || used.some(u => Math.abs(wrap(an - u)) < 0.7)) continue; C.push([Math.abs(d - 9.5) * 0.6 + Math.hypot(c.x - f.m.pos.x, c.z - f.m.pos.z) * 0.35 - Math.min(w, 2) * 2 + R() * 3, c, an]); } C.sort((x, y) => x[0] - y[0]);
    let best = null, bs = 1e9; for (const [k, c, an] of C.slice(0, 5)) { const p = G.world.nav.path(f.m.pos.x, f.m.pos.z, c.x, c.z); if (!p) continue; let L = 0, ex = 0; for (let i = 1; i < p.length; i++) { const l = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); L += l; if (i % 2 || l > 3) { b.set(p[i][0], G.world.nav.ground(p[i][0], p[i][1]) + 1.3, p[i][1]).sub(a.copy(G.pl.eye)); const d = b.length(); if (!G.world.ray(a, b.multiplyScalar(1 / d), d - 0.4, HIT)) ex += Math.min(l, 4); } } if (L > 46) continue; const s = k + L * 0.25 + ex * 0.8; if (s < bs) { bs = s; best = [c, an]; } } return best;
  }
  send(f, a0, used, F) { const q = this.spot(f, a0, used); if (!q) return; f.free(); f.spot = q[0]; q[0].by = f; if (!f.goto(q[0].x, q[0].z, 'flk')) return f.free(); f.flk = 1; f.rush = 0; used.push(q[1]); F.push(f); }
  plan() {
    const G = this.G, P = G.pl.pos, A = G.foes.filter(f => !f.dead && f.alert && !f.again && f.tg === G.pl && !f.K.shield && !/vip|boss|keeper|sniper/.test(f.kind) && f.st !== 'stun' && !(f.bt > 0) && f.m.pos.distanceTo(P) < 40); if (A.length < 3) return false;
    const S = A.filter(f => f.seenT < 4).map(f => [(f.kind === 'heavy' ? -10 : /rifle|m4/.test(f.kind) ? -4 : 0) - (f.see ? 8 : 0) - Math.min(20, f.m.pos.distanceTo(P)) * 0.2 + R() * 2, f]).sort((x, y) => x[0] - y[0]); if (!S.length) return false; const s = S[0][1], a0 = Math.atan2(s.m.pos.x - P.x, s.m.pos.z - P.z), used = [], F = [];
    const L = A.filter(f => f !== s && f.kind !== 'heavy').map(f => [(f.K.flank ? -9 : f.K.rush ? -5 : 0) + f.m.pos.distanceTo(P) * 0.3 + R() * 3, f]).sort((x, y) => x[0] - y[0]); const M = L.slice(0, 3).map(q => q[1]); while (M.length && !F.length) this.send(M.shift(), a0, used, F); // 둘째는 다음 화면에서 고른다. 길 찾기가 한 화면에 몰리지 않게
    if (!F.length) return false; s.cov = 1; s.peek(4); s.cd = Math.min(s.cd, 0.2); G.shooters.add(s); G.snd.voice(s, 'flnk', { p: 1 }); this.op = { s, F, t: 0, a0, used, M: G.lv === 'easy' ? [] : M }; this.n++; if (!G.toldC && G.st.t > 5) { G.toldC = 1; G.say('한 명이 쏘며 붙잡고, 다른 적이 옆으로 돌아온다', 3); } return true;
  }
}
