// 적: 병사, 총병, 방패병, 흑철 기사. 공격 차례를 나눠 갖고, 공격 전에 빛으로 알린다
import { sin, cos, clamp, lerp, damp, turn, wrap, hypot, d2, yawTo, fwd, add, sub, scl, norm, len, dot, cross, max, min, abs, rnd, pick, PI, TAU, atan2, mix3 } from './math.js';
import { Fighter } from './fighter.js'; import { MASK } from './anim.js'; import { G, hitstop, slowmo } from './game.js'; import { Snd } from './sound.js';
const GOLD = [7, 5.2, 2.2], RED = [9, 0.9, 0.35];
export const KIND = {
  soldier: { hp: 86, po: 58, idle: 'f_idle', run: 4.3, near: 2.5, ring: 3.9, atk: [['f_chop', 14, 3], ['f_slash', 10, 3], ['f_lunge', 20, 2, 'red']], blade: [0.2, 0.92] },
  rifle: { hp: 56, po: 42, idle: 'r_idle', run: 4.0, near: 2.1, ring: 10.5, atk: [['r_butt', 10, 1]], blade: [0.1, 0.4] },
  shield: { hp: 96, po: 90, idle: 's_idle', run: 3.6, near: 2.6, ring: 3.6, atk: [['s_thrust', 14, 3], ['s_bash', 12, 2, 'red']], blade: [0.7, 1.4] },
  knight: { hp: 560, po: 250, idle: 'k_idle', run: 4.2, near: 3.4, ring: 4.6, k: 1.2, r: 0.62, heavy: 1, atk: [['k_sweep', 20, 4], ['k_slam', 30, 3], ['k_charge', 26, 2, 'red']], blade: [0.35, 1.6] },
};
export class Foe extends Fighter {
  constructor(kind, p, yaw, o = {}) { const K = KIND[kind]; super(kind, p, yaw, { k: K.k ?? 1, r: K.r ?? 0.42 }); this.K = K; this.max = this.hp = K.hp; this.poMax = K.po; this.po = 0; this.st = 'idle'; this.sT = 0; this.cd = rnd(0.3, 1.3); this.combo = 0; this.slot = rnd(TAU); this.side = pick([-1, 1]); this.awake = o.awake ?? true; this.execs = kind === 'knight' ? 2 : 1; this.aimT = 0; this.rim = 1.25; this.play(K.idle, { at: rnd(1) }); this.animate(0.01); Object.assign(this, o); }
  go(st) { this.st = st; this.sT = 0; }
  get armor() { return this.K.heavy && !this.broken; }
  update(dt) {
    const W = G.W, H = G.hero, fx = G.fx; this.sT += dt; this.cd -= dt; if (this.st !== 'atk' && this.st !== 'broken') this.po = max(0, this.po - dt * (this.K.heavy ? 7 : 5)); this.tint = null;
    if (this.dead) { this.goneT += dt; if (this.goneT > 2.6) { this.gone = min(1, this.gone + dt * 0.55); if (Math.random() < dt * 24 && this.gone < 0.8) fx.ember(this.point('chest', [rnd(-0.4, 0.4), rnd(-0.6, 0.3), rnd(-0.2, 0.2)]), 1, { s: 0.028 }); } if (this.gone >= 1) this.out_ = true; this.animate(dt); this.physics(dt, W); return; }
    if (this.held) { if (H.st !== 'exec' && this.sT > 0.1) this.held = false; this.animate(dt); return; }
    const d = d2(this.p, H.p), to = yawTo(this.p, H.p); let sp = 0, dir = this.yaw, face = to;
    switch (this.st) {
      case 'enter': { const e = this.dest; dir = yawTo(this.p, e); face = dir; sp = this.K.run + 0.6; if (d2(this.p, e) < 1 || this.sT > 4) this.go('idle'); break; }
      case 'idle': {
        if (!this.awake) { if (d < (this.see ?? 11) && !H.dead && !G.cut) { this.awake = true; Snd.at('warn', this.p, 1, 1.4); for (const f of G.foes) if (f.pack === this.pack && this.pack) f.awake = true; } else { this.move(dt, 0, this.yaw, this.yaw); break; } }
        if (H.dead || G.cut) { this.move(dt, 0, this.yaw, to); break; }
        if (this.kind === 'rifle') { [sp, dir] = this.rifle(d, to); if (this.st !== 'idle') break; }
        else { // 자기 자리에서 빙 돌다가 차례가 오면 달려든다
          const ring = this.K.ring + (this.slot % 1) * 1.6, want = this.token || this.ask(d); if (want) { this.token = true; if (d < this.K.near + this.r + 0.5 && abs(wrap(to - this.yaw)) < 0.7) { this.attack(d); break; } sp = this.K.run; dir = to; } else { const e = d - ring; if (abs(e) > 0.9) { sp = e > 0 ? (e > 4 ? this.K.run : 2.4) : 1.9; dir = e > 0 ? to : to + PI; } else { sp = 1.25; dir = to + (PI / 2) * this.side; if (Math.random() < dt * 0.25) this.side *= -1; if (!W.free(this.p[0] + sin(dir) * 1.2, this.p[2] + cos(dir) * 1.2, 0.5)) this.side *= -1; } } }
        break; }
      case 'atk': this.atkStep(dt, d, to); this.animate(dt); this.physics(dt, W); return;
      case 'aim': this.aimStep(dt, d, to); this.animate(dt); this.physics(dt, W); return;
      case 'hit': if (this.done || this.sT > 0.62) { this.go('idle'); this.cd = min(this.cd, rnd(0.1, 0.6)); } this.animate(dt); this.physics(dt, W); return;
      case 'down': if (this.done) this.go('idle'); this.animate(dt); this.physics(dt, W); return;
      case 'broken': this.tint = [0.10 + 0.08 * sin(G.time * 12), 0.05, 0.0]; if (this.sT > (this.K.heavy ? 5 : 4.2)) { this.broken = false; this.po = 0; this.go('idle'); } this.animate(dt); this.physics(dt, W); return;
    }
    if (this.st !== 'idle' && this.st !== 'enter') { this.animate(dt); this.physics(dt, W); return; }
    this.move(dt, sp, dir, face); this.animate(dt); this.physics(dt, W);
    for (const f of G.foes) if (f !== this && !f.dead && !f.giant) { const q = d2(this.p, f.p), r = this.r + f.r + 0.35; if (q < r && q > 0.01) { const k = ((r - q) / q) * 0.35; this.p[0] += (this.p[0] - f.p[0]) * k; this.p[2] += (this.p[2] - f.p[2]) * k; } }
  }
  move(dt, sp, dir, face) { this.spd = damp(this.spd ?? 0, sp, 9, dt); this.yaw = turn(this.yaw, face, 9, dt); this.p[0] += sin(dir) * this.spd * dt; this.p[2] += cos(dir) * this.spd * dt; const s = this.spd; if (s < 0.25) { if (this.name !== this.K.idle) this.play(this.K.idle, { fade: 0.2 }); this.layer('u', null, MASK.up, false); } else { const a = wrap(dir - this.yaw), n = s < 2.7 ? (abs(a) < 0.9 ? 'walk' : abs(a) > 2.2 ? 'runB' : a > 0 ? 'runL' : 'runR') : 'run'; this.play(n, { fade: 0.18, sp: n === 'walk' ? clamp(s / 1.5, 0.7, 1.7) : n === 'run' ? s / 5 : clamp(s / 3.2, 0.45, 1.2) }); this.layer('u', this.K.idle, MASK.up, true, 9); } this.feet(dt, s, 0.55 * this.k); }
  // 공격 차례: 동시에 덤빌 수 있는 수를 제한한다
  ask(d) { if (this.cd > 0 || d > 14) return false; const n = G.foes.filter(f => !f.dead && f.token).length, cap = G.foes.some(f => f.kind === 'knight' && !f.dead) && this.kind !== 'knight' ? 1 : [1, 2, 3][G.diff]; return n < cap; }
  attack(d) { const L = this.K.atk.filter(a => a[0] !== this.lastA || this.K.atk.length < 3); let w = rnd(L.reduce((s, a) => s + a[2], 0)), a = L[0]; for (const q of L) { w -= q[2]; if (w <= 0) { a = q; break; } } if (this.force) { a = this.K.atk.find(q => q[0] === this.force) ?? a; } this.lastA = a[0]; this.A = a; this.red = a[3] === 'red'; this.go('atk'); this.lay = []; this.play(a[0], { fade: 0.12, force: true, sp: this.slowA ?? [0.88, 1, 1.12][G.diff] }); this.struck = {}; }
  atkStep(dt, d, to) {
    const c = this.clip, H = G.hero, fx = G.fx, w = [c.warn ?? 0.3, c.warn2], h = [c.hit, c.hit2], n = this.t > h[0][1] + 0.05 && h[1] ? 1 : 0; this.token = true;
    if (this.crossed(w[0], 'w0') || (w[1] && this.crossed(w[1], 'w1'))) { const p = this.point('wpnR', [this.K.blade[1] * 0.8, 0, 0]), C = this.red ? RED : GOLD; fx.flash(p, this.red ? 0.95 : 0.65, C, 0.24); for (const a of [0, 1.57]) fx.add({ k: 1, p: add(p, [0, a ? 0 : 0.45, 0]), v: a ? scl(G.R.right, 9) : [0, 9, 0], l: 0.17, s: 0.05, s1: 0.01, c: C, st: 0.1 }); Snd.at(this.red ? 'red' : 'glint', this.p, 1, 1.4); this.glow = 0.4; if (this.tut) G.onTell?.(this); }
    this.glow = max(0, (this.glow ?? 0) - dt); if (this.red && this.t < h[0][1]) this.tint = [0.32, 0.01, 0.0]; if (this.t < h[n][0] - 0.03) this.yaw = turn(this.yaw, to, this.t < (w[n] ?? 0) ? 9 : 5, dt);
    if (this.crossed(h[n][0] - 0.09, 's' + n)) { Snd.at(this.K.heavy ? 'heavy' : 'swing', this.p, 0); const trav = c.name === 'f_lunge' ? 0.8 : c.name === 'k_charge' ? 0.5 : 0.35; this.warp = clamp((d - this.r - 1.0) / trav, 0.2, c.name === 'f_lunge' ? 5 : c.name === 'k_charge' ? 3 : 3.2); }
    if (c.name === 'k_charge' && this.t > h[0][0] && this.t < h[0][1]) { const f = fwd(this.yaw); this.p[0] += f[0] * 13 * dt; this.p[2] += f[2] * 13 * dt; fx.spark(this.point('wpnR', [0.8, 0, 0]), 1, scl(f, -1), { v: 3 }); }
    if (c.name === 'k_slam' && this.crossed(1.13, 'boom')) { const p = add(this.p, fwd(this.yaw), 2.2); p[1] = G.W.y(p[0], p[2]); fx.crack(p, 2.6); fx.ring(p, 5, [6, 1.6, 0.4], 0.5); fx.puff(p, 14, { v: 3 }); fx.spark(p, 26, [0, 1, 0], { v: 9 }); fx.shake(0.55); Snd.at('stomp', p, 1, 1.2); if (!this.struck.boom && d2(p, H.p) < 3.3) { this.struck.boom = 1; this.struck[0] = 1; this.deal(H, 26, { big: true, red: true }); } }
    const t0 = h[n], reach = this.K.near + (c.name === 'f_lunge' || c.name === 's_thrust' ? 0.35 : 0) + (this.K.heavy ? 0.5 : 0); if (this.t > t0[0] && this.t < t0[1] && !this.struck[n]) { if (d < reach + 0.35 && abs(wrap(to - this.yaw)) < (c.name === 'k_sweep' ? 1.5 : 0.85)) { const r = this.deal(H, this.A[1], { big: this.K.heavy || c.name === 's_bash' || c.name === 'f_lunge', red: this.red, po: this.A[1] * (this.K.heavy ? 2.4 : 1.7) }); if (r !== 'miss') this.struck[n] = 1; if (r === 'parry') { this.parried(); return; } } }
    const on = this.t > h[0][0] - 0.06 && this.t < h[0][1] + 0.03 || (h[1] && this.t > h[1][0] - 0.06 && this.t < h[1][1] + 0.03); fx.trail(this, this.point('wpnR', [this.K.blade[0], 0, 0]), this.point('wpnR', [this.K.blade[1] * (this.K.heavy ? 1 : 1.02), 0, 0]), on, this.red ? [5, 0.6, 0.25] : [2.6, 1.7, 0.9], 0.13);
    if (this.done) { this.token = false; this.go('idle'); this.cd = rnd(...(this.K.heavy ? [0.5, 1.3] : [1.1, 2.6])) * [1.5, 1, 0.65][G.diff]; }
  }
  deal(H, dmg, o) { return H.hurt(dmg, { ...o, from: this.p, foe: this }); }
  parried() { this.token = false; const H = G.hero, heavy = this.K.heavy; this.addPo(heavy ? 46 : 60); if (this.broken) return; this.go('hit'); this.play('parried', { force: true, fade: 0.04, sp: heavy ? 1.15 : 1 }); this.v = scl(fwd(yawTo(H.p, this.p)), heavy ? 2.5 : 5); this.cd = rnd(1, 2); if (G.parryCb) G.parryCb(this); }
  addPo(n) { if (this.broken || this.dead) return; this.po += n; if (this.po >= this.poMax) this.snap(); }
  snap() { this.po = this.poMax; this.broken = true; this.token = false; this.lay = []; this.go('broken'); this.play('broken', { force: true, fade: 0.06 }); const c = this.chest(); G.fx.flash(c, 1.6, [8, 5, 2], 0.18); G.fx.ring(this.p, 1.7, [2.2, 1.5, 0.6], 0.3); G.fx.spark(c, 30, [0, 1, 0], { v: 8 }); G.fx.shake(0.3); Snd.at('break', this.p, 1, 1.3); hitstop(0.10); G.ui.pop('자세 붕괴'); G.breakCb?.(this); }
  stun(t) { if (this.K.heavy) return; this.token = false; this.lay = []; this.go('hit'); this.play('hitB', { force: true }); this.sT = -t; }
  hurt(dmg, o = {}) {
    if (this.dead || this.held) return 'miss'; const front = abs(wrap(yawTo(this.p, o.from) - this.yaw)) < 1.15; this.awake = true; if (this.pack) for (const f of G.foes) if (f.pack === this.pack) f.awake = true;
    if (this.kind === 'shield' && !this.broken && front && !o.fire && this.st !== 'hit' && this.st !== 'down' && !(this.st === 'atk' && this.t > this.clip.hit[0] - 0.05)) { this.addPo(o.po * (o.big ? 2.2 : o.gun ? 0.6 : 1.0)); if (!this.broken) { if (o.big) { this.go('hit'); this.play('parried', { force: true, fade: 0.05 }); } this.v = scl(fwd(yawTo(o.from, this.p)), 1.5); G.shieldTip?.(); } return 'block'; }
    if (this.broken) dmg *= 1.4; this.hp -= dmg; this.flinch(o.from, o.big ? 1.5 : 1); this.v = scl(fwd(yawTo(o.from, this.p)), (o.k ?? 2) * (this.K.heavy ? 0.35 : 1)); G.ui.bar(this);
    if (this.red && this.st === 'atk' && this.t < this.clip.hit[0] && (o.gun || o.big)) { this.addPo(this.K.heavy ? 38 : 60); if (!this.broken) { this.go('hit'); this.play('parried', { force: true, fade: 0.04 }); } this.token = false; G.ui.pop('공격 끊기'); G.fx.flash(this.chest(), 1, RED); Snd.at('break', this.p, 1, 0.7); }
    if (this.hp <= 0) { if (this.K.heavy && this.execs > 0) { this.hp = 1; this.snap(); return 'hit'; } this.kill(o); return 'hit'; } this.addPo(o.po ?? 6); if (this.broken) return 'hit';
    const set = this.st === 'atk' && this.t > (this.clip.warn ?? 0.3) - 0.08 && !o.big && !o.gun && !o.fire; if (G.time - (this.hitAt ?? -9) > 1.6) this.combo = 0; this.hitAt = G.time; if (!o.gun && !o.big) this.combo++;
    if (!this.armor && !set && this.combo > 3 && this.kind !== 'rifle' && !o.big) { this.combo = 0; this.force = null; this.token = true; this.yaw = yawTo(this.p, o.from); this.attack(1.5); this.t = max(0, (this.clip.warn ?? 0.3) - 0.10); G.fx.spark(this.chest(1.3), 10, [0, 1, 0], { v: 4, c: [4, 3, 1.4] }); return 'hit'; }
    if (!this.armor && !set && !(this.st === 'atk' && this.red && !o.big)) { this.token = false; this.lay = []; if (this.aiming) this.aiming = false; if (o.big && this.kind !== 'shield') { this.go('down'); this.play('down', { force: true, fade: 0.05 }); } else { this.go('hit'); this.play(this.hs ? 'hitA' : 'hitB', { force: true, fade: 0.04, sp: 1.1 }); this.hs = !this.hs; } }
    return 'hit';
  }
  stabbed() { this.lay = []; this.play('impaled', { fade: 0.04, force: true }); this.fl = 1; this.flinch(G.hero.p, 1.2); }
  finish(H) { if (--this.execs > 0) { this.held = false; this.broken = false; this.po = 0; this.hp = min(this.hp, this.max * 0.5); if (this.hp < this.max * 0.25) this.hp = this.max * 0.5; this.go('down'); this.play('down', { force: true, fade: 0.05 }); this.v = scl(fwd(H.yaw), 8); this.phase2 = true; G.ui.bar(this); return; } this.held = false; this.v = scl(fwd(H.yaw), 7); this.kill({ exec: true }); }
  kill(o) { this.hp = 0; this.dead = true; this.goneT = 0; this.token = false; this.broken = false; this.lay = []; this.play(o.exec ? 'kicked' : 'die', { force: true, fade: 0.05, sp: 1.1 }); Snd.at('die', this.p); G.fx.ember(this.chest(), 14); G.kills++; G.ui.bar(this); if (!G.foes.some(f => !f.dead && !f.giant && f.awake) && !o.quiet) { slowmo(0.3, 0.5); G.onClear?.(); } }
  // ── 총병 ──
  rifle(d, to) { const see = G.W.clear(this.p, G.hero.p); if (d < 2.6 && this.cd < 1.5) { this.attack(d); return [0, to]; } if (d < 5.5) return [3.0, to + PI + 0.5 * this.side]; if (d > 16 || !see) return [this.K.run, to]; if (this.cd <= 0 && see && G.foes.filter(f => f.st === 'aim').length < [1, 2, 3][G.diff]) { this.go('aim'); this.lay = []; this.play('r_aim', { fade: 0.15, force: true }); this.shotAt = null; Snd.at('click', this.p); return [0, to]; } return d < 8 ? [1.8, to + PI] : [1.0, to + (PI / 2) * this.side]; }
  aimStep(dt, d, to) {
    const H = G.hero, fx = G.fx, T = [1.7, 1.35, 1.05][G.diff], mz = this.point('wpnR', [1.12, -0.026, 0]), t = this.sT; if (this.name === 'r_shoot') { if (this.t > 1.9) { this.go('idle'); this.cd = rnd(1.4, 3) * [1.4, 1, 0.7][G.diff]; } return; }
    if (t < T - 0.24) { this.yaw = turn(this.yaw, to, 7, dt); this.shotAt = add(H.chest(1.2), scl(H.v, 0)); } const v = sub(this.shotAt ?? H.chest(), mz), L = len(v), n = norm(v), hot = t > T - 0.24; if (t > 0.35) { const s = norm(cross(n, sub(G.cam.eye, mz))), w = hot ? 0.03 : 0.009 + 0.008 * (t / T), e = add(mz, n, min(L + 6, 24)); G.R.ribbon([[add(e, s, w), add(e, s, -w)], [add(mz, s, w), add(mz, s, -w)]], hot ? [9, 1.4, 0.5] : [2.4, 0.20, 0.10], 1, 0.3, 0.7); } if (t > T - 0.24 && this.crossedS) { this.crossedS = false; Snd.at('glint', this.p, 1, 1.3); fx.flash(mz, 0.5, RED, 0.2); } if (t < 0.4) this.crossedS = true;
    if (t > T) { G.shots.push({ p: mz, v: scl(n, 30), t: 0, d: 12, foe: this }); fx.flash(mz, 0.6, [9, 4.6, 1.5]); fx.puff(mz, 4, { s: 0.15, s1: 0.8 }); fx.light(mz, 22); Snd.at('eshot', mz, 1, 1.5); this.play('r_shoot', { force: true, fade: 0.03 }); }
  }
}
export function shots(dt) { // 날아가는 탄
  const H = G.hero, W = G.W, fx = G.fx; for (const s of G.shots) { const o = s.p; s.p = add(o, s.v, dt); s.t += dt; if (s.t > 2.2 || (s.p[1] < 8 && W.constructor.at(W.cam, s.p[0], s.p[2]) < 0)) { s.dead = true; fx.spark(s.p, 8, scl(norm(s.v), -1)); continue; } if (!s.back) { const c = H.chest(1.1), v = sub(c, o), n = norm(s.v), t = clamp(dot(v, n), 0, len(sub(s.p, o))), q = len(sub(add(o, n, t), c)); if (q < 0.55 && !H.dead) { const r = H.hurt(s.d, { from: o, foe: s.foe, po: 16, shot: true }); if (r === 'parry') { s.back = true; s.t = 0; s.v = scl(norm(sub(s.foe.chest(), s.p)), 46); G.ui.pop('탄을 되받아쳤다'); G.shotCb?.(); } else if (r !== 'dodge' && r !== 'miss') s.dead = true; } } else for (const f of G.foes) if (!f.dead && !f.giant && len(sub(f.chest(), s.p)) < 0.8) { f.hurt(60, { po: 60, from: s.p, k: 6, big: true }); fx.spark(s.p, 20, norm(s.v)); Snd.at('crush', s.p); s.dead = true; break; }
    const n = norm(s.v), c = s.back ? [6, 5, 3] : [8, 2.4, 0.8]; G.R.put(1, ...s.p, 0.045, ...c, 0, n[0] * 1.5, n[1] * 1.5, n[2] * 1.5); G.R.put(0, ...s.p, 0.16, ...c, 0); } G.shots = G.shots.filter(s => !s.dead);
}
