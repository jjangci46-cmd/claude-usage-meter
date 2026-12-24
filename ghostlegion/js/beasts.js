// 네발짐승: 늑대 무리와 사슴 왕, 그리고 말. 뼈대가 사람과 달라 동작을 따로 재생한다
import { sin, cos, clamp, lerp, damp, turn, wrap, hypot, d2, yawTo, fwd, add, sub, scl, norm, len, dot, cross, max, min, abs, rnd, pick, PI, TAU, atan2, qmul, qyaw, qaxis, qrot, smooth, sqrt, floor } from './math.js';
import { Skel, NB } from './anim.js'; import { WIDE } from './render.js'; import { G, hitstop, slowmo } from './game.js'; import { Foe, lvHp, lvDmg } from './foes.js'; import { Snd } from './sound.js'; import { put2 } from './main.js';
const RED = [9, 0.9, 0.35], TEAL = [0.8, 5, 4.2];
// 동작 재생기: 뼈마다 회전과 위치를 그대로 담아 둔 장면들을 잇는다
export class Rig4 {
  constructor(kind) { const m = G.meshes[kind]; this.B = m.beast; this.J = m.rest; this.n = this.B.bones.length; this.P = new Float32Array(NB * 3); this.q = new Float32Array(NB * 4); this.q0 = new Float32Array(NB * 4); this.p0 = new Float32Array(NB * 3); for (let i = 0; i < NB; i++) this.q[i * 4 + 3] = 1; this.t = 0; this.sp = 1; this.f = 1; this.id = Object.fromEntries(this.B.bones.map((b, i) => [b, i])); }
  play(n, o = {}) { const c = this.B.clips[n]; if (this.c === c && !o.force) { if (o.sp) this.sp = o.sp; return; } this.q0.set(this.q); this.p0.set(this.P); this.f = this.c ? 0 : 1; this.fd = o.fade ?? 0.14; this.c = c; this.name = n; this.t = o.at ?? 0; this.sp = o.sp ?? 1; this.hist = {}; }
  get done() { return !this.c.loop && this.t >= this.c.len - 0.001; }
  step(dt) {
    const c = this.c; this.t += dt * this.sp; let f = this.t * 30; const m = c.n - 1; f = c.loop ? ((f % m) + m) % m : clamp(f, 0, m); const i = min(floor(f), m - 1), w = f - i, N = this.n, a = i * N, b = a + N, q = this.q, P = this.P; this.f = min(1, this.f + dt / this.fd); const u = this.f < 1 ? this.f * this.f * (3 - 2 * this.f) : 1;
    for (let k = 0; k < N; k++) { const A = (a + k) * 4, B = (b + k) * 4; let x = c.q[A], y = c.q[A + 1], z = c.q[A + 2], s = c.q[A + 3], x1 = c.q[B], y1 = c.q[B + 1], z1 = c.q[B + 2], s1 = c.q[B + 3]; if (x * x1 + y * y1 + z * z1 + s * s1 < 0) { x1 = -x1; y1 = -y1; z1 = -z1; s1 = -s1; } x += (x1 - x) * w; y += (y1 - y) * w; z += (z1 - z) * w; s += (s1 - s) * w; let l = 1 / (sqrt(x * x + y * y + z * z + s * s) || 1); x *= l; y *= l; z *= l; s *= l; if (u < 1) { const o = k * 4, g = this.q0[o] * x + this.q0[o + 1] * y + this.q0[o + 2] * z + this.q0[o + 3] * s < 0 ? -1 : 1; x = lerp(this.q0[o] * g, x, u); y = lerp(this.q0[o + 1] * g, y, u); z = lerp(this.q0[o + 2] * g, z, u); s = lerp(this.q0[o + 3] * g, s, u); l = 1 / (sqrt(x * x + y * y + z * z + s * s) || 1); x *= l; y *= l; z *= l; s *= l; } const o = k * 4; q[o] = x; q[o + 1] = y; q[o + 2] = z; q[o + 3] = s; for (let j = 0; j < 3; j++) { let v = lerp(c.p[(a + k) * 3 + j], c.p[(b + k) * 3 + j], w) / 1000; if (u < 1) v = lerp(this.p0[k * 3 + j], v, u); P[k * 3 + j] = v; } }
  }
  at(b) { const i = (this.id[b] ?? 0) * 3; return [this.P[i], this.P[i + 1], this.P[i + 2]]; }
  write(rot, pos, k, out, o) { Skel.prototype.write.call({ P: this.P, J: this.J }, { q: this.q }, pos, rot, k, out, o); }
}
export class Beast extends Foe {
  constructor(kind, p, yaw, o = {}) { super(kind, p, yaw, { ...o, K: o.K ?? BK[kind] }); }
  has() { return false; }
  move(dt, sp, dir, face) { this.gait(dt, sp, dir, face); }
  play(n, o) { this.rg ??= new Rig4(this.kind); const map = { hitA: 'hitL', hitB: 'hitR', stag: 'hitL', parried: 'hitR', broken: 'idle2', down: 'hitR', impaled: 'hitL', kicked: 'die', launched: 'hitL', airhit: 'hitR', slammed: 'hitL', f_hop: 'leap' }; n = this.rg.B.clips[n] ? n : map[n] ?? 'idle'; this.rg.play(n, { ...o, sp: o?.sp ?? 1 }); this.name = n; this.hist = {}; return this; }
  get done() { return this.rg?.done ?? true; } set t(v) { if (this.rg) this.rg.t = v; } get t() { return this.rg?.t ?? 0; } get clip() { return this.rg?.c ?? { loop: true }; } set clip(v) {}
  animate(dt) { this.rg ??= new Rig4(this.kind); if (!this.rg.c) this.rg.play('idle'); this.rg.step(dt); for (let i = 0; i < 2; i++) { this.fv[i] += (-this.fx[i] * 120 - this.fv[i] * 12) * dt; this.fx[i] += this.fv[i] * dt; } this.fl = max(0, this.fl - dt * 7); if (this.air) this.roll = (this.roll ?? 0) + dt * 7; else this.roll = damp(this.roll ?? 0, 0, 12, dt); }
  rot() { return qmul(qmul(qyaw(this.yaw), qaxis([0, 0, 1], (this.roll ?? 0) + this.fx[1] * 0.6)), qaxis([1, 0, 0], this.fx[0] * 0.5 + (this.tilt ?? 0))); }
  at(b) { const q = this.rg.at(b === 'head' ? 'Head' : b === 'chest' ? 'Torso2' : this.rg.id[b] !== undefined ? b : 'Torso'), r = qrot(this.rot(), scl(q, this.k)); return add(this.p, r); }
  point(b, o) { const p = this.at(b); return [p[0] + o[0], p[1] + o[1], p[2] + o[2]]; }
  chest(y = 1.25) { return [this.p[0], this.p[1] + min(y, 1.6) * this.k * (this.hh ?? 0.7), this.p[2]]; }
  write(R, W, row) { const o = row * WIDE * 4, b = R.bones; this.rg.write(this.rot(), add(this.p, [0, this.lift ?? 0, 0]), this.k, b, o); const c = this.tint ?? [0, 0, 0], f = this.fl * 0.36; for (let i = 0; i < 3; i++) b[o + 360 + i] = this.flash[i] + f * [1.6, 1.2, 0.8][i] + c[i]; b[o + 363] = this.gone; W.light(this.p[0], this.p[2], b, o + 364); for (let i = 0; i < 3; i++) { b[o + 364 + i] = b[o + 364 + i] * 0.95 + 0.035; b[o + 368 + i] = b[o + 368 + i] * 0.9 + 0.02; } b[o + 367] = 1.2; b.fill(0, o + 372, o + 380); }
  gait(dt, s, dir, face, k = 7) { this.spd = damp(this.spd ?? 0, s, 6, dt); this.yaw = turn(this.yaw, face, k, dt); this.p[0] += sin(dir) * this.spd * dt; this.p[2] += cos(dir) * this.spd * dt; const v = this.spd, n = v < 0.3 ? this.rest4 ?? 'idle' : v < 3.2 ? 'walk' : 'run'; this.play(n, { fade: 0.2 }); this.rg.sp = n === this.rest4 || n === 'idle' ? 1 : clamp(v / (this.clip.v * this.k * (this.sk ?? 1)), 0.6, 2.2); this.feet(dt, v * 0.6, 0.35); }
}
// 늑대: 빙빙 돌다가 낮게 으르렁거린 뒤 덮친다. 물고 나면 물러난다
export class Wolf extends Beast {
  constructor(kind, p, yaw, o = {}) { super(kind, p, yaw, o); this.hh = 0.58; this.wide = 1.3; this.r = 0.45 * this.k; this.headBone = 'Head'; this.noExec = true; }
  brain(dt, d, to) {
    const H = G.hero, side = this.side; if (this.cd <= 0 && (this.token || this.ask(d)) && d < 7.5) { this.token = true; if (d > 3.0 && d < 6.4) { this.go('tell'); this.play('idle2', { fade: 0.1, force: true }); Snd.at('growl', this.p, this.k > 1.2 ? 0.7 : 1); this.tell4(); } else { const y = d < 3 ? to + PI : to; this.gait(dt, d < 3 ? 4.5 : 6.5, y, d < 3 ? to : to); this.rest(dt); } return null; }
    if (d > 11) { this.gait(dt, 8.5, to, to); } else { const R = 5.6 + (this.slot % 1) * 1.5, e = d - R, y = to + side * (PI / 2 - clamp(e * 0.35, -0.9, 0.9)); if (!G.W.free(this.p[0] + sin(y) * 1.6, this.p[2] + cos(y) * 1.6, 0.5)) this.side *= -1; this.gait(dt, abs(e) > 2 ? 5.5 : 2.6, y, y); } this.rest(dt); this.apart(); return null;
  }
  tell4() { const p = this.at('Head'); G.fx.flash(p, 1.2, this.red ? RED : [7, 5.2, 2.2], 0.25); Snd.at('glint', this.p, 1, 1.2); }
  update(dt) {
    const H = G.hero, d = d2(this.p, H.p), to = yawTo(this.p, H.p); if (this.st === 'tell') { this.sT += dt; this.yaw = turn(this.yaw, to, 9, dt); this.lift = -0.06 * smooth(0, 0.3, this.sT); if (this.sT > 0.48) { this.lift = 0; this.go('leap'); this.play('leap', { fade: 0.06, force: true, sp: 1.35, at: 0.12 }); this.lv = clamp((d + 1.1) / 0.52, 5, 14); this.bitten = false; Snd.at('swing', this.p); } this.rest(dt); return; }
    if (this.st === 'leap') { this.sT += dt; if (this.sT < 0.5) { const f = fwd(this.yaw); this.p[0] += f[0] * this.lv * dt; this.p[2] += f[2] * this.lv * dt; if (!this.bitten && d < 1.25 * this.k + 0.3 && this.sT > 0.08) { const r = H.hurt((this.K.bite ?? 11) * lvDmg(), { from: this.p, foe: this, po: 20, big: this.k > 1.3 }); if (r !== 'miss') this.bitten = true; if (r === 'parry') { this.parried(); return; } } } if (this.sT > 0.62) { this.token = false; this.cd = rnd(0.9, 2.4) * [1.4, 1, 0.65][G.diff]; this.side *= -1; this.go('idle'); } this.rest(dt); return; }
    super.update(dt);
  }
  attack() {} hop() {} guard() {}
  stabbed() { this.play('hitL', { force: true }); this.fl = 1; }
}
export const BK = { wolf: { hp: 58, po: 34, idle: 'idle', run: 8, near: 2, ring: 5, wise: 0, soul: 7, xp: 34, atk: [['bite', 11, 1]], blade: [0, 0.6], bite: 11 }, alpha: { mesh: 'wolf', hp: 260, po: 90, idle: 'idle', run: 8, near: 2, ring: 5, wise: 0, soul: 45, k: 1.55, atk: [['bite', 20, 1]], blade: [0, 0.6], bite: 20 }, stag: { hp: 1650, po: 330, idle: 'idle', run: 9, near: 4, ring: 9, wise: 0, soul: 260, r: 1.15, heavy: 1, boss: 1, atk: [['butt', 26, 1]], blade: [0, 1] } };
// 땅에서 솟는 가시: 붉은 표시 뒤에 솟구친다
export function spikes(p, r, o = {}) { const y = G.W.y(p[0], p[2]), z = { p: [p[0], y, p[2]], r, t: 9, warn: o.warn ?? 0.75, w0: o.warn ?? 0.75, quiet: true, n: 1e9, c: o.mark, go: () => { const n = o.n ?? 5; G.things.push({ t: 0, L: Array.from({ length: n }, (_, i) => { const a = (i / n) * TAU + rnd(0.6), q = i ? r * rnd(0.3, 0.8) : 0; return [p[0] + sin(a) * q, p[2] + cos(a) * q, rnd(TAU), rnd(1.3, 2.2) * (i ? 0.8 : 1.25) * (o.h ?? 1)]; }), update(dt) { this.t += dt; if (this.t > 1.5) this.dead = true; }, draw(put) { const u = this.t < 0.1 ? this.t / 0.1 : this.t > 1.15 ? max(0, 1 - (this.t - 1.15) / 0.35) : 1; for (const [x, w, a, h] of this.L) put(G.inst.spike, [x, G.W.y(x, w) - (1 - u) * h * 1.1, w], h, qyaw(a), 0, o.glow ?? [0.05, 0.20, 0.16]); } }); z.t = 0; G.fx.puff([p[0], y, p[2]], 8, { s: 0.3, s1: 1.3, v: 2.5 }); G.fx.spark([p[0], y + 0.4, p[2]], 16, [0, 1, 0], { v: 7, c: o.c ?? TEAL }); G.fx.ring([p[0], y, p[2]], r * 1.4, o.c ?? TEAL, 0.3); Snd.at('stone', p, 1, 0.8); G.fx.shake(0.15); if (d2(G.hero.p, p) < r + 0.2 && !G.hero.air) G.hero.hurt((o.d ?? 16) * lvDmg(), { from: p, big: o.big, red: true }); } }; G.zones.push(z); return z; }
// ── 사슴 왕 '뿔 달린 밤' ──
