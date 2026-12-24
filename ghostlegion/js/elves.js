// 잿빛 숲의 엘프: 눈을 가리고 소리만 듣고 쏜다. 붙으면 굽은 칼을 뽑는다. 사냥대장 실바엔은 가장 빠른 우두머리다
import { sin, cos, clamp, lerp, turn, wrap, d2, yawTo, fwd, add, sub, scl, norm, len, max, min, abs, rnd, pick, PI, TAU } from './math.js';
import { Foe, lvDmg, lvHp } from './foes.js'; import { Duelist } from './bosses.js'; import { G, hitstop } from './game.js'; import { Snd } from './sound.js';
const LEAF = [2.2, 4.6, 2.8], RED = [9, 0.9, 0.35];
export const ELF = { mesh: 'elf', hp: 105, po: 56, idle: 'bow_idle', run: 6.2, near: 2.3, ring: 12, wise: 0.2, soul: 14, xp: 70, k: 1.0, fast: 1.15, atk: [['f_slash', 13, 3], ['f_combo', 12, 2]], blade: [0.1, 0.56], far: 'bow', reach: 24 };
const spotHand = f => f.point('handL', [0, 0, 0]);
// 화살 한 대. 칼로 되받아칠 수 있다
export function arrow(f, to, o = {}) { const a = add(spotHand(f), fwd(f.yaw), 0.3), v = scl(norm(sub(to, a)), o.v ?? 34); G.shots.push({ p: a, v, t: 0, d: (o.d ?? 13) * lvDmg(), foe: f, c: o.c ?? LEAF, red: o.red }); Snd.at('eshot', a, 1.5, 0.7); G.fx.flash(a, 0.4, LEAF, 0.06); }
export class Elf extends Foe {
  constructor(kind, p, yaw, o = {}) { super('elf', p, yaw, { K: ELF, ...o }); this.type = 'elf'; this.edge = [0.05, 0.12, 0.08]; }
  // 뛰면 멀리서도 듣고, 살살 걸으면 코앞까지 모른다
  get see() { const s = G.hero?.spd ?? 0; return s > 6.4 ? 24 : s > 3 ? 11 : 4.5; } set see(v) { void v; }
  ranged(d, to) { const see = G.W.clear(this.p, G.hero.p); if (d < 3.0) { if (this.cd < 1.2) { this.attack(d); return [0, to]; } } if (d < 7 && Math.random() < 0.02) { this.leap(); return [0, to]; } if (!see || d > 24) return [this.K.run, to]; if (this.cd <= 0 && G.foes.filter(f => f.st === 'bow').length < [2, 4, 6][G.diff]) { this.go('bow'); this.lay = []; this.hipYaw = 0; this.play('bow_aim', { fade: 0.12, force: true, sp: [0.8, 1, 1.15][G.diff] }); this.n = 0; return [0, to]; } return d < 9 ? [3.2, to + PI + 0.6 * this.side] : [2.4, to + (PI / 2) * this.side]; }
  // 옆 나무로 뛰어 자리를 옮긴다
  leap() { const to = yawTo(this.p, G.hero.p); let q = null; for (let i = 0; i < 10 && !q; i++) { const a = to + PI + rnd(-1.3, 1.3), r = rnd(5, 9), x = this.p[0] + sin(a) * r, z = this.p[2] + cos(a) * r; if (G.W.free(x, z, 0.6)) q = [x, G.W.y(x, z), z]; } if (!q) return; this.token = false; this.go('leapt'); this.a0 = [...this.p]; this.a1 = q; this.lay = []; this.play('bow_leap', { fade: 0.08, force: true }); Snd.at('dash', this.p, 1.2, 0.7); for (let i = 0; i < 8; i++) G.fx.add({ k: 0, p: this.chest(rnd(0.4, 1.5)), v: [rnd(-2, 2), rnd(0, 2), rnd(-2, 2)], l: 0.8, s: 0.07, s1: 0.02, c: [0.5, 1.0, 0.6], gr: 2 }); }
  update(dt) {
    if (this.dead || this.air || this.held || this.frozen > 0 || !['bow', 'leapt'].includes(this.st)) { super.update(dt); return; } this.sT += dt; this.cd -= dt; const H = this.vsM ?? G.hero, to = yawTo(this.p, H.p);
    if (this.st === 'leapt') { const u = clamp(this.sT / 0.62); for (const i of [0, 2]) this.p[i] = lerp(this.a0[i], this.a1[i], u); this.fly = true; this.p[1] = lerp(this.a0[1], this.a1[1], u) + sin(u * PI) * 2.6; this.yaw = turn(this.yaw, to, 10, dt); if (u >= 1) { this.fly = false; this.go('idle'); this.cd = min(this.cd, 0.15); } this.animate(dt); if (!this.fly) this.physics(dt, G.W); return; }
    if (G.cut || G.hero.dead) { this.go('idle'); this.rest(dt); return; } if (this.name === 'bow_aim') { this.yaw = turn(this.yaw, to, this.sT < 0.8 ? 10 : 2.5, dt); if (this.sT < 0.86) this.at2 = H.chest(1.15); const a = spotHand(this), b = this.at2, v = sub(b, a), n = norm(v); if (this.sT > 0.35) { const s = [n[2] * 0.012, 0, -n[0] * 0.012]; G.R.ribbon([[add(a, s), sub(a, s)], [add(b, s), sub(b, s)]], [1.6, 3.4, 2.0], 0.55 * clamp((this.sT - 0.35) / 0.4), 0.2, 0.6); } if (this.crossed(0.62, 'g')) { Snd.at('glint', this.p, 1.3, 1); G.fx.flash(a, 0.5, LEAF, 0.16); } if (this.sT > 1.0) { arrow(this, this.at2); this.n++; this.play('bow_shot', { force: true, fade: 0.03 }); } }
    else if (this.done) { if (this.n < (G.diff > 1 ? 2 : 1)) { this.go('bow'); this.sT = 0.35; this.play('bow_aim', { force: true, fade: 0.06, at: 0.3 }); } else { this.go('idle'); this.cd = rnd(0.9, 2.2) * [1.5, 1, 0.7][G.diff]; if (Math.random() < 0.35) this.leap(); } } this.rest(dt);
  }
}
// ── 사냥대장 실바엔 ── 물러서며 화살로 몰고, 단숨에 붙어 두 칼로 몰아친다
const SIL = {
  three: [['d:k1', 0.34, 12, { r: 2.9 }], ['d:k2', 0.20, 12, { r: 2.9 }], ['d:k3', 0.30, 16, { r: 3.0, a: 1.6 }]], five: [['d:k1', 0.32, 10, { r: 2.9 }], ['d:k2', 0.18, 10, { r: 2.9 }], ['d:k1', 0.18, 10, { r: 2.9 }], ['d:k2', 0.18, 10, { r: 2.9 }], ['d:k5', 0.46, 24, { big: 1, r: 3.1 }]], dash: [['d:dash', 0.38, 17, { far: 1, r: 3.0, a: 2.4 }], ['d:k3', 0.34, 15, { r: 3.0, a: 1.6 }]], lunge: [['d:lunge', 0.40, 19, { far: 1, r: 3.0 }], ['d:k4', 0.34, 13, { r: 3.0, a: 3.2 }]], heavy: [['d:h1', 0.70, 28, { red: 1, big: 1, r: 3.2, far: 1 }]],
  whirl: [['d:k4', 0.36, 12, { r: 3.0, a: 3.2 }], ['d:dash', 0.26, 15, { far: 1, r: 3.0, a: 2.4 }], ['d:dash', 0.26, 15, { far: 1, r: 3.0, a: 2.4 }]], drop: [['d:k5', 0.62, 28, { red: 1, big: 1, r: 3.3, a: 3.2, boom: 1, leap: 1 }]], dance: [['d:dash', 0.34, 13, { far: 1, r: 3.0, a: 2.4 }], ['d:k2', 0.20, 11, { r: 2.9 }], ['d:k4', 0.26, 12, { r: 3.0, a: 3.2 }], ['d:h1', 0.44, 24, { big: 1, r: 3.2 }]],
};
export class Silvaen extends Duelist {
  constructor(p, yaw, o = {}) { super('silvaen', p, yaw, { K: { mesh: 'silvaen', hp: [1900, 3000, 3800][G.diff] * lvHp(), po: 210, idle: 'd:idle', run: 7.2, near: 2.6, ring: 5.5, wise: 0, soul: 300, xp: 900, k: 1.02, blade: [0.1, 0.80], atk: [['f_slash', 12, 1]], boss: 1 }, boss: true, L: SIL, ...o }); this.trailC = [2.4, 5.4, 3.4]; this.nm = '실바엔'; }
  sp2(d) { return this.volley(d); } sp3() { Math.random() < 0.55 ? this.rain() : this.volley(8); }
  evade(y) { super.evade(y); if (this.stage > 1 && Math.random() < 0.6) { const H = G.hero; for (let k = 0; k < 14; k++) { const a = rnd(TAU), r = rnd(5, 9), x = H.p[0] + sin(a) * r, z = H.p[2] + cos(a) * r; if (!G.W.free(x, z, 0.7)) continue; this.leaves(); this.p = [x, G.W.y(x, z), z]; this.leaves(); this.yaw = yawTo(this.p, H.p); break; } } }
  leaves() { for (let i = 0; i < 26; i++) G.fx.add({ k: 0, p: this.chest(rnd(0.1, 1.8)), v: [rnd(-3, 3), rnd(0, 3), rnd(-3, 3)], l: rnd(0.5, 1.1), s: 0.08, s1: 0.02, c: [0.6, 1.5, 0.9], gr: 2.5, dr: 1.5 }); Snd.at('dash', this.p, 1.4, 0.8); }
  // 부채꼴로 잇달아 쏜다
  volley() { this.go('cast2'); this.kind2 = 'fan'; this.lay = []; this.hipYaw = 0; this.play('bow_aim', { fade: 0.1, force: true, sp: 1.3 }); this.tell2(); this.i = 0; }
  // 하늘로 쏘아 올린 화살이 비처럼 떨어진다
  rain() { this.go('cast2'); this.kind2 = 'rain'; this.lay = []; this.hipYaw = 0; this.play('bow_leap', { fade: 0.1, force: true }); this.tell2(); this.i = 0; G.ui.skillName('화살비'); }
  castBig(dt, d, to) {
    this.sT += dt; const t = this.sT, H = G.hero; this.yaw = turn(this.yaw, to, 9, dt);
    if (this.kind2 === 'fan') { const N = this.stage > 1 ? 4 : 3; if (t > 0.55 + this.i * 0.34 && this.i < N) { const c = H.chest(1.15), a = spotHand(this), y = Math.atan2(c[0] - a[0], c[2] - a[2]), L = Math.hypot(c[0] - a[0], c[2] - a[2]), n = 2 + this.i; for (let i = 0; i < n; i++) { const q = y + (i - (n - 1) / 2) * 0.16; arrow(this, [a[0] + sin(q) * L, c[1], a[2] + cos(q) * L], { v: 30, d: 11 }); } this.i++; this.play('bow_shot', { force: true, fade: 0.03, sp: 1.6 }); } if (t > 0.75 + N * 0.34) { this.go('idle'); this.cd = rnd(0.1, 0.5); } }
    else { if (t > 0.7 && this.i < (this.stage > 1 ? 18 : 12) && t > 0.7 + this.i * 0.09) { const f = scl(fwd(H.vyaw ?? 0), H.spd * 0.55), q = this.i % 3 ? add(H.p, [rnd(-6, 6), 0, rnd(-6, 6)]) : add(H.p, f); if (G.W.free(q[0], q[2], 0.2)) shaft(q); this.i++; } if (t > 2.6) { this.go('idle'); this.cd = rnd(0.3, 0.8); } } void d;
  }
}
// 위에서 꽂히는 화살 한 대
export function shaft(p, o = {}) { const y = G.W.y(p[0], p[2]), T = o.T ?? 0.75, r = o.r ?? 1.0; let t = 0, b = 0; G.things.push({ update(dt) { t += dt; if (t >= T && !b) { b = 1; Snd.at('hit', p, 1.4, 0.5); G.fx.spark([p[0], y + 0.1, p[2]], 6, [0, 1, 0], { c: LEAF, v: 4 }); if (o.mine) { for (const f of G.foes) if (!f.dead && !f.hide && !f.giant && d2(f.p, p) < r + f.r) { f.hurt(o.d, { po: 8, from: add(p, [0.1, 0, 0.1]), k: 1, re: 'A', mate: true }); G.ui.num(f.chest(1.4), o.d, 'gun'); } else if (f.giant && !f.dead) { const h = f.near(p, r, 0, 9); if (h) f.hurt(o.d, { po: 4, from: p, spot: h }); } } else if (d2(p, G.hero.p) < r) G.hero.hurt(13 * lvDmg(), { from: p }); } if (t > T + 0.8) this.dead = true; }, draw() { if (t < T) { o.mine || G.R.put(7, p[0], y + 0.07, p[2], r, 3.4, 0.6, 0.3, 0, 0, 0, 0, 0, 1, clamp(t / T, 0.001, 0.999)); const u = clamp((T - t) / 0.28); if (u < 1) G.R.put(1, p[0], y + u * 14 + 0.5, p[2], 0.05, ...(o.mine ? [2.6, 3.4, 3.9] : [3, 5.4, 3.6]), 0, 0, -1.6, 0); } else G.R.put(1, p[0], y + 0.35, p[2], 0.03, ...(o.mine ? [1.3, 1.7, 1.9] : [1.2, 2.2, 1.4]), 0, 0.1, 0.7, 0); } }); }
void hitstop; void len; void wrap; void max; void abs; void pick; void RED;
