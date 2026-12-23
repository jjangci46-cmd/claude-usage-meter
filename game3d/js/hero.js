// 렌: 조작, 연속 베기, 쳐 내기, 구르기, 조준, 용의 발톱, 기억 태우기
import { sin, cos, clamp, lerp, damp, turn, wrap, hypot, d2, yawTo, fwd, add, sub, scl, norm, len, dot, max, min, abs, rnd, PI, qrot, qyaw, atan2, smooth, cross } from './math.js';
import { Fighter } from './fighter.js'; import { MASK } from './anim.js'; import { G, hitstop, slowmo, DMG_IN, DMG_OUT } from './game.js'; import { In } from './input.js'; import { Snd } from './sound.js';
// 피해, 체간, 닿는 거리, 각도, 밀치는 힘, 멈칫
const ATK = { atk1: { d: 14, po: 9, r: 2.5, a: 1.25, k: 2.2, s: 0.05, next: 0.33 }, atk2: { d: 14, po: 9, r: 2.5, a: 1.3, k: 2.4, s: 0.05, next: 0.33 }, atk3: { d: 18, po: 13, r: 2.8, a: 1.9, k: 3.5, s: 0.06, next: 0.42 }, atk4: { d: 34, po: 28, r: 2.9, a: 1.0, k: 6, s: 0.11, next: 0.62, big: 1 }, heavy: { d: 40, po: 34, r: 2.9, a: 1.3, k: 5, s: 0.12, next: 0.5, big: 1, up: 1 }, lunge: { d: 24, po: 18, r: 3.0, a: 0.8, k: 5, s: 0.07, next: 0.42 }, plunge: { d: 38, po: 36, r: 3.6, a: 3.2, k: 7, s: 0.12, next: 0.5, big: 1, aoe: 1 } };
const COMBO = ['atk1', 'atk2', 'atk3', 'atk4'], BLADE = [2.4, 2.9, 4.2], HOT = [6.5, 2.6, 0.7];
export class Hero extends Fighter {
  constructor(p, yaw) { super('hero', p, yaw); this.max = 100; this.hp = 100; this.po = 0; this.poMax = 100; this.flask = 3; this.ammo = 6; this.ammoMax = 6; this.mem = 5; this.claws = 2; this.clawT = 0; this.gun = false; this.hasClaw = false; this.st = 'free'; this.inv = 0; this.combo = 0; this.comboT = 0; this.pw = 0; this.lastQ = -9; this.gcd = 0; this.lock = null; this.spd = 0; this.aimA = 0; this.combat = 0; this.play('idle'); this.animate(0.01); this.rim = 0.95; }
  go(st) { this.st = st; this.sT = 0; }
  get busy() { return this.st !== 'free'; }
  // 때릴 상대: 누르는 방향에 있는 가까운 적
  pickFoe(range = 6.5, wide = 1.5, dirYaw) { const m = In.move(), y = dirYaw ?? (m[0] || m[1] ? G.cam.yaw + atan2(m[0], m[1]) : this.lock ? yawTo(this.p, this.lock.p) : this.yaw); let best = null, bs = 1e9; for (const f of G.foes) { if (f.dead || f.hide) continue; const d = d2(this.p, f.p) - f.r, a = abs(wrap(yawTo(this.p, f.p) - y)); if (d > range || a > wide + (d < 2 ? 0.8 : 0)) continue; const s = d + a * 2.2 - (f === this.lock ? 2 : 0) - (f.broken ? 1.5 : 0); if (s < bs) { bs = s; best = f; } } return best; }
  attack(name, foe) {
    const A = ATK[name]; this.go('atk'); this.A = A; this.an = name; this.hitSet = new Set(); this.play(name, { fade: name === 'atk1' ? 0.07 : 0.06, force: true, sp: name === 'atk4' ? 1.12 : 1.18 }); this.tg = foe ?? null; const m = In.move();
    if (foe) { this.face = yawTo(this.p, foe.p); const c = this.clip, travel = max(0.25, (c.h[(Math.round(c.hit[0] * 30) + 1) * 3 + 2] - c.h[2]) / 1000), want = d2(this.p, foe.p) - foe.r - 1.15; this.warp = clamp(want / travel, 0, name === 'lunge' ? 5.5 : 3.4); } else { this.face = m[0] || m[1] ? G.cam.yaw + atan2(m[0], m[1]) : this.yaw; this.warp = 1; }
    this.swung = false;
  }
  tryExec() { let b = null, bd = 3.6; for (const f of G.foes) if (f.broken && !f.dead && !f.giant) { const d = d2(this.p, f.p); if (d < bd) { bd = d; b = f; } } if (!b) return false; this.exec(b); return true; }
  exec(f) { this.go('exec'); this.tg = f; this.inv = 2.2; f.held = true; f.lay = []; f.play('parried', { fade: 0.06, force: true, at: 0.1, sp: 0.7 }); this.face = yawTo(this.p, f.p); this.yaw = this.face; f.yaw = this.face + PI; const d = 1.18 * (f.k > 1.1 ? 1.12 : 1); const c = fwd(this.face); this.pull = [f.p[0] - c[0] * d, f.p[1], f.p[2] - c[2] * d]; this.play('exec', { fade: 0.05, force: true }); this.noRoot = true; G.cam.exec(this, f); Snd.sfx('slow', 1, 0.5); }
  update(dt) {
    const W = G.W, fx = G.fx, cam = G.cam, cut = G.cut || this.dead; this.sT = (this.sT ?? 0) + dt; for (const k of ['inv', 'gcd', 'comboT', 'pw', 'invis']) if (this[k] > 0) this[k] -= dt; if (this.sT > 0.9 || this.st === 'free') this.po = max(0, this.po - dt * 16); if (this.hasClaw && this.claws < 2) { this.clawT += dt; if (this.clawT > 6) { this.clawT = 0; this.claws++; Snd.sfx('ok', 1, 0.4); } }
    const m = cut ? [0, 0] : In.move(), mv = hypot(...m) > 0, my = cam.yaw + atan2(m[0], m[1]), aim = !cut && this.gun && In.held.aim && ['free', 'aim'].includes(this.st); let want = 0; this.aimA = damp(this.aimA, aim ? 1 : 0, 14, dt); this.noRoot = this.st === 'exec' || this.st === 'fly';
    if (this.lock && (this.lock.dead || d2(this.p, this.lock.p) > 26)) this.lock = this.lock.dead ? this.pickFoe(12, 3.2) : null; if (!cut && In.take('lock')) { this.lock = this.lock ? null : this.pickFoe(22, 0.9, cam.yaw) ?? this.pickFoe(16, 3.2); Snd.sfx('ui', 1, 0.5); } if (!cut && In.take('swap') && this.lock) { const L = G.foes.filter(f => !f.dead && d2(this.p, f.p) < 22); if (L.length > 1) this.lock = L[(L.indexOf(this.lock) + 1) % L.length]; }
    if (this.dead) { this.v = [0, 0, 0]; this.animate(dt); this.physics(dt, W); return; }
    if (cut && !this.act) { if (this.st !== 'cut') { this.go('cut'); this.lay.forEach(l => (l.on = false)); } if (this.walk) { const d = d2(this.p, this.walk); if (d < 0.15) { this.walk = null; this.play(this.cutPose ?? 'idle', { fade: 0.3 }); } else { this.yaw = turn(this.yaw, yawTo(this.p, this.walk), 9, dt); const s = this.walkV ?? 1.5, f = fwd(this.yaw); this.play(s > 3 ? 'run' : 'walk', { fade: 0.2, sp: s > 3 ? s / 5 : s / 1.5 }); this.p[0] += f[0] * s * dt; this.p[2] += f[2] * s * dt; this.feet(dt, s, 0.7); } } else if (this.faceTo !== undefined) this.yaw = turn(this.yaw, this.faceTo, 6, dt); }
    else if (this.st === 'cut') { this.go('free'); this.walk = null; this.faceTo = undefined; this.cutPose = null; }

    // ── 새 동작 시작 ──
    if (!cut) {
      const can = this.st === 'free' || this.st === 'aim' || (this.st === 'atk' && this.t > this.A.next * 0.98) || (this.st === 'guard') || (this.st === 'parry' && this.sT > 0.12) || (this.st === 'dodge' && this.sT > 0.42), canDodge = can || (this.st === 'atk' && !(this.A.big && this.t > this.clip.hit[0] - 0.06 && this.t < this.clip.hit[1])) || this.st === 'charge' || (this.st === 'hurt' && this.sT > 0.24);
      if (canDodge && this.st !== 'dodge' && In.take('dodge')) this.dodge(mv ? my : this.lock ? yawTo(this.p, this.lock.p) + PI : this.yaw + (this.combat > 0 ? PI : 0));
      else if (can && this.mem > 0 && this.gun && In.take('memory')) this.burn();
      else if (can && this.hasClaw && In.peek('claw') && this.claws > 0) { In.take('claw'); this.claw(); }
      else if (can && In.take('potion')) this.drink();
      else if (aim && can) { if (this.st !== 'aim') { this.go('aim'); const f = this.lock?.giant ? null : this.pickFoe(26, 0.5, cam.yaw); if (f && !f.giant) cam.assist = { f, t: 0.24 }; } if (In.take('atk') || (In.held.atk && this.gcd < -0.05)) this.shoot(); }
      else if (can && In.take('guard')) { const fast = G.time - this.lastQ < 0.42; this.lastQ = G.time; this.pw = fast ? 0.11 : 0.21; this.go('guard'); }
      else if (can && In.take('atk')) { if (!this.tryExec()) { if (this.st === 'dodge' && this.perfect > 0) this.attack('lunge', this.pickFoe(9, 3.2)); else if (this.st === 'free' && this.spd > 6.4) this.attack('lunge', this.pickFoe(8, 1.0)); else { const n = this.comboT > 0 ? this.combo : 0; const f = this.pickFoe(); this.attack(COMBO[n], f); this.combo = (n + 1) % 4; } } }
      else if (this.st === 'atk' && this.t > this.A.next && In.held.atk && In.long.atk > 0.26 && !this.A.big) { this.go('charge'); this.play('charge', { fade: 0.1, force: true, sp: 1.25 }); Snd.sfx('claw', 1, 0.35); }
    }
    this.perfect = max(0, (this.perfect ?? 0) - dt); if (this.combat > 0) this.combat -= dt;

    // ── 상태별 ──
    switch (this.st) {
      case 'free': { const run = In.held.run && mv; want = mv ? (run ? 7.4 : 5.1) : 0; const L = this.lock && !run; if (mv) this.yaw = turn(this.yaw, L ? yawTo(this.p, this.lock.p) : my, 13, dt); else if (L) this.yaw = turn(this.yaw, yawTo(this.p, this.lock.p), 8, dt); this.legs(dt, mv ? my : this.yaw, want); break; }
      case 'aim': { if (!aim) { this.go('free'); break; } this.yaw = turn(this.yaw, cam.yaw, 22, dt); want = mv ? 2.7 : 0; this.legs(dt, mv ? my : this.yaw, want, true); this.layer('aim', this.gcd > 0 ? 'shoot' : 'aim', MASK.up, true, 18); break; }
      case 'guard': { this.yaw = turn(this.yaw, this.lock ? yawTo(this.p, this.lock.p) : (this.pickFoe(5, 3.2) ? yawTo(this.p, this.pickFoe(5, 3.2).p) : cam.yaw), 14, dt); want = mv ? 2.0 : 0; this.legs(dt, mv ? my : this.yaw, want); this.layer('g', this.shock > 0 ? 'blocked' : 'guard', MASK.up, true, 26); if (this.shock > 0) this.shock -= dt; if (!In.held.guard && this.sT > 0.2) this.go('free'); break; }
      case 'atk': { this.yaw = turn(this.yaw, this.tg && !this.tg.dead && this.t < this.clip.hit[0] ? yawTo(this.p, this.tg.p) : this.face, 24, dt); this.strike(); if (this.done || (this.t > this.A.next + 0.12 && mv && !In.held.atk)) { this.comboT = 0.42; this.go('free'); } break; }
      case 'charge': { const f = this.pickFoe(5, 1.6); if (f) this.yaw = turn(this.yaw, yawTo(this.p, f.p), 10, dt); this.tint = this.sT > 0.34 ? [0.10, 0.04, 0.0] : null; if (this.crossed(0.34, 'full')) { Snd.sfx('glint'); fx.flash(this.tip(), 0.5, HOT, 0.15); } if (!In.held.atk || cut) { this.tint = null; this.attack(this.sT > 0.3 ? 'heavy' : 'atk4', this.pickFoe(5, 1.6)); this.combo = 0; } break; }
      case 'dodge': { const t = this.sT / 0.56, s = t < 0.62 ? 8.6 * (1 - t * 0.55) : 2.6; this.p[0] += sin(this.dy) * s * dt; this.p[2] += cos(this.dy) * s * dt; this.yaw = turn(this.yaw, this.dy, 26, dt); if (this.sT > 0.56) this.go('free'); break; }
      case 'parry': if (this.done || (this.sT > 0.2 && mv)) this.go('free'); break;
      case 'hurt': if (this.done) this.go('free'); break; case 'down': if (this.done) { this.go('free'); this.inv = 0.4; } break;
      case 'drink': this.legs(dt, mv ? my : this.yaw, (want = mv ? 1.8 : 0)); if (this.sT > 0.35 && !this.drunk) { this.drunk = true; this.hp = min(this.max, this.hp + 45); fx.ember(this.chest(), 16, { c: [3.5, 0.5, 0.4] }); Snd.sfx('heal'); } if (this.sT > 0.6) this.go('free'); break;
      case 'exec': this.execStep(dt); break; case 'claw': this.clawStep(dt); break; case 'fly': this.flyStep(dt); break; case 'burn': this.burnStep(dt); break; case 'climb': break;
    }
    if (this.st !== 'aim') this.layer('aim', null, MASK.up, false); if (this.st !== 'guard') this.layer('g', null, MASK.up, false); this.aimPitch = -cam.pitch * this.aimA * 0.95 + (this.st === 'burn' ? 0 : 0);
    if (this.st === 'free' || this.st === 'aim' || this.st === 'guard' || this.st === 'drink') { this.spd = damp(this.spd, want, want > this.spd ? 13 : 17, dt); const y = mv ? my : (this.vy ?? this.yaw); this.vy = y; this.p[0] += sin(y) * this.spd * dt; this.p[2] += cos(y) * this.spd * dt; this.feet(dt, this.spd); } else this.spd = this.st === 'dodge' ? 5 : 0;
    this.animate(dt); if (this.st !== 'climb') this.physics(dt, W);
    for (const f of G.foes) if (!f.dead && !f.giant && this.st !== 'exec' && this.st !== 'dodge') { const d = d2(this.p, f.p), r = this.r + f.r; if (d < r && d > 0.01) { const k = (r - d) / d; this.p[0] += (this.p[0] - f.p[0]) * k * 0.6; this.p[2] += (this.p[2] - f.p[2]) * k * 0.6; } }
    const c = this.clip, on = ['atk', 'exec'].includes(this.st) && c.hit && this.t > c.hit[0] - 0.05 && this.t < c.hit[1] + 0.05; fx.trail('hero', this.point('wpnR', [0.28, 0, 0]), this.tip(), on, this.A?.big && this.st === 'atk' ? HOT : BLADE, 0.15);
  }
  tip() { return this.point('wpnR', [1.04, 0, 0]); }
  muzzle() { return this.point('wpnL', [0.53, -0.028, 0]); }
  // 다리: 가는 방향과 보는 방향의 차이로 앞·뒤·옆걸음을 고른다
  legs(dt, dir, want, slow) { if (want < 0.1) { if (this.name !== 'idle') this.play('idle', { fade: 0.18 }); return; } const a = wrap(dir - this.yaw), n = abs(a) < 0.9 ? 'run' : abs(a) > 2.25 ? 'runB' : a > 0 ? 'runL' : 'runR', sp = clamp(this.spd / (n === 'run' ? 5.4 : 4.6), 0.55, 1.45); if (this.name !== n) this.play(n, { fade: 0.14, sp, at: this.clip.loop && this.name?.startsWith('run') ? (this.t % this.clip.len) : 0 }); this.sp = sp; }
  dodge(y) { this.go('dodge'); this.dy = y; this.inv = max(this.inv, 0.40); this.dT = 0.26; this.play('roll', { fade: 0.05, force: true, sp: 1.08 }); this.lay.forEach(l => (l.on = false)); Snd.sfx('roll', 1, 1.2); G.fx.puff(this.p, 5, { s: 0.2, s1: 0.8, l: 0.5, a: 0.35 }); this.tint = null; this.comboT = 0.5; }
  drink() { if (this.flask <= 0 || this.hp >= this.max) { Snd.sfx('click'); return; } this.flask--; this.drunk = false; this.go('drink'); }
  strike() {
    const c = this.clip, A = this.A, fx = G.fx; if (this.t > c.hit[0] - 0.07 && !this.swung) { this.swung = true; Snd.at(A.big ? 'heavy' : 'swing', this.p, this.combo); }
    if (this.an === 'atk4' && this.crossed(0.36)) { const t = this.point('wpnR', [0.9, 0, 0]); t[1] = G.W.y(t[0], t[2]); fx.crack(t, 1.7); fx.ring(t, 2.6, [3, 1.5, 0.6]); fx.puff(t, 9); fx.spark(t, 16, [0, 1, 0], { v: 7 }); fx.shake(0.32); Snd.at('crush', t); }
    if (this.t < c.hit[0] || this.t > c.hit[1]) return;
    for (const f of G.foes) { if (f.dead || f.hide || this.hitSet.has(f)) continue; if (f.giant) { const h = f.near(this.p, A.r + 0.4, this.yaw, A.a); if (h) { this.hitSet.add(f); this.land(f, h); } continue; } const d = d2(this.p, f.p) - f.r; if (d > A.r - 0.3 || (abs(wrap(yawTo(this.p, f.p) - this.yaw)) > A.a && d > 0.6)) continue; this.hitSet.add(f); this.land(f); }
  }
  land(f, spot) {
    const A = this.A, fx = G.fx, k = DMG_OUT[G.diff] * (this.perfect > 0 ? 1.5 : 1), t = spot?.p ?? [lerp(f.p[0], this.p[0], 0.25), f.p[1] + (this.an === 'atk4' ? 1.5 : 1.22) * min(1.2, f.k), lerp(f.p[2], this.p[2], 0.25)], s = cross([0, 1, 0], fwd(this.yaw)), dir = this.an === 'atk2' ? scl(s, -1) : this.an === 'atk4' ? [0, -0.6, 0] : A.up ? [0, 1, 0] : s;
    const r = f.hurt(A.d * k * (spot?.k ?? 1), { po: A.po * (spot?.k ?? 1), from: this.p, k: A.k, big: A.big, up: A.up, spot, sword: true }); if (r === 'block') { hitstop(0.06); fx.spark(t, 14, scl(fwd(this.yaw), -1), { v: 5 }); fx.shake(0.12); Snd.at('guard', t); this.v = scl(fwd(this.yaw), -3); return; }
    hitstop(A.s); fx.shake(A.big ? 0.34 : 0.14); fx.fov = A.big ? -0.05 : -0.02; fx.flash(t, A.big ? 0.9 : 0.55); fx.spark(t, A.big ? 26 : 13, add(dir, fwd(this.yaw), 0.4), { v: A.big ? 9 : 7 }); fx.add({ k: 2, p: t, v: scl(dir, 1.5), s: 0.12, s1: 0.55, l: 0.35, c: [0.18, 0.02, 0.02], a: 0.75 }); fx.light(t, A.big ? 26 : 13); Snd.at(A.big ? 'crush' : 'cut', t); if (this.gun && this.ammo < this.ammoMax) this.ammo++; if (this.claws < 2) this.clawT += A.big ? 1.2 : 0.6; this.combat = 4;
  }
  shoot() {
    if (this.gcd > 0) return; if (this.ammo <= 0) { this.gcd = 0.3; Snd.sfx('click'); G.ui.toast('탄이 없다. 검으로 베면 다시 찬다'); return; } this.ammo--; this.gcd = 0.30; const l = this.lay.find(q => q.id === 'aim'); if (l) { l.n = null; this.layer('aim', 'shoot', MASK.up, true, 30); }
    const cam = G.cam, fx = G.fx, o = cam.eye, d = cam.dir(), W = G.W; let best = 60, tg = null, head = false, spot = null; for (const f of G.foes) { if (f.dead || f.hide) continue; if (f.giant) { const h = f.ray(o, d); if (h && h.t < best) { best = h.t; tg = f; spot = h; head = false; } continue; } const H = f.at('head'); H[1] += 0.08 * f.k; const seg = [[H, 0.20 * f.k, 1], [f.chest(1.15), 0.40 * f.k, 0], [f.chest(0.6), 0.36 * f.k, 0]]; for (const [c, r, hd] of seg) { const v = sub(c, o), t = dot(v, d); if (t < 0.8 || t > best) continue; if (len(sub(v, scl(d, t))) < r + 0.05 + t * 0.004) { best = t; tg = f; head = !!hd; spot = null; break; } } }
    let end = add(o, d, best); if (!tg) { let t = 0.5; while (t < 60) { const p = add(o, d, t); if (p[1] < W.y(p[0], p[2]) || (p[1] < 9 && W.constructor.at(W.cam, p[0], p[2]) < 0.05)) break; t += 0.35; } end = add(o, d, t); fx.spark(end, 9, scl(d, -1), { v: 4 }); fx.puff(end, 2, { s: 0.1, s1: 0.4, l: 0.5 }); }
    const mz = this.muzzle(), v = sub(end, mz); fx.add({ k: 1, p: end, v: scl(v, 14), l: 0.07, s: 0.03, s1: 0.01, c: [7, 3.4, 1.2], st: 1 / 14 }); fx.flash(mz, 0.55, [9, 4.6, 1.4], 0.07); fx.spark(mz, 9, d, { v: 9, sp: 0.35, l: 0.2 }); fx.puff(mz, 2, { s: 0.10, s1: 0.5, l: 0.6, a: 0.4 }); fx.light(mz, 30); fx.shake(0.13); fx.fov = -0.03; cam.pitch += 0.022; Snd.sfx('shot'); this.combat = 4;
    if (tg) { const r = tg.hurt((head ? 34 : 15) * DMG_OUT[G.diff] * (spot?.k ?? 1), { po: (head ? 24 : 9) * (spot?.k ?? 1), from: this.p, k: 2, gun: true, head, spot }); if (r !== 'block') { fx.spark(end, head ? 22 : 12, scl(d, -0.6), { v: 6 }); fx.flash(end, head ? 0.8 : 0.45); if (head) { Snd.sfx('glint', 1, 1.6); G.ui.pop('급소'); hitstop(0.05); } Snd.at('hit', end); } else { fx.spark(end, 12, scl(d, -1)); Snd.at('guard', end); } G.ui.mark(head); }
  }
  // 적의 공격이 닿았다. 결과: 'hit' | 'dodge' | 'parry' | 'block'
  hurt(dmg, o) {
    if (this.dead || G.cut || this.st === 'exec' || this.st === 'climb' || this.god) return 'miss'; const fx = G.fx, from = o.from;
    if (this.st === 'dodge' || this.inv > 0) { if (this.st === 'dodge' && this.sT < this.dT && !this.pd) { this.pd = true; setTimeout(() => (this.pd = false), 500); this.perfect = 1.6; slowmo(0.25, 0.75); Snd.sfx('slow'); G.ui.pop('간발의 회피'); this.combo = 0; this.clawT += 2; } return 'dodge'; }
    const front = abs(wrap(yawTo(this.p, from) - this.yaw)) < 1.7 || this.pw > 0;
    if (this.st === 'guard' && front && !o.red) { const at = add(this.chest(1.35), fwd(yawTo(this.p, from)), 0.7);
      if (this.pw > 0) { this.pw = 0; this.yaw = yawTo(this.p, from); this.go('parry'); this.play('parry', { fade: 0.03, force: true }); this.lay = []; this.inv = 0.35; this.po = max(0, this.po - 25); hitstop(0.13); fx.shake(0.3); fx.fov = -0.06; fx.flash(at, 1.5, [9, 7, 4], 0.12); fx.add({ k: 4, p: at, s: 0.1, s1: 1.1, l: 0.2, c: [3, 2.2, 1.2] }); fx.spark(at, 40, [0, 0.4, 0], { v: 10, sp: 1.2, c: [8, 5.6, 2.6] }); fx.light(at, 60, [1, 0.8, 0.5], 9); Snd.sfx('parry'); this.combat = 4; if (this.claws < 2) this.clawT += 2; if (this.gun) this.ammo = min(this.ammoMax, this.ammo + 2); this.parries = (this.parries ?? 0) + 1; return 'parry'; }
      this.po += o.po ?? dmg * 1.6; this.shock = 0.26; this.v = scl(fwd(yawTo(from, this.p)), 4); fx.spark(at, 12, fwd(this.yaw), { v: 5 }); fx.shake(0.16); Snd.at('guard', at); hitstop(0.04); if (this.po >= this.poMax) { this.po = 40; this.go('hurt'); this.play('parried', { force: true, fade: 0.05 }); Snd.sfx('break'); G.ui.pop('자세가 무너졌다'); return 'hit'; } this.lose(dmg * 0.12); return 'block'; }
    this.lose(dmg * DMG_IN[G.diff]); this.tint = null; hitstop(0.07); fx.shake(o.big ? 0.6 : 0.34); G.ui.hurt(); Snd.sfx('hurt'); fx.spark(this.chest(), 10, fwd(yawTo(from, this.p)), { c: [5, 0.8, 0.4], v: 5 }); this.yaw = yawTo(this.p, from); this.comboT = 0; this.v = scl(fwd(yawTo(from, this.p)), o.big ? 9 : 4.5); this.lay = []; if (this.hp <= 0) { this.die(); return 'hit'; }
    if (o.big) { this.go('down'); this.play('down', { force: true, fade: 0.05 }); this.inv = 1.35; } else { this.go('hurt'); this.play('hurt', { force: true, fade: 0.04 }); this.inv = 0.5; } return 'hit';
  }
  lose(d) { this.hp -= d; if (this.hp > 0 && this.hp < 28) Snd.sfx('heart'); }
  die() { this.hp = 0; this.dead = true; this.go('dead'); this.play('die', { force: true, fade: 0.08 }); slowmo(0.3, 1.4); Snd.sfx('boom', 1, 0.6); Snd.play(null); G.onDeath(); }
  execStep(dt) {
    const f = this.tg, fx = G.fx; for (let i = 0; i < 3; i++) this.p[i] = damp(this.p[i], this.pull[i], 22, dt); this.yaw = this.face;
    if (this.crossed(0.19)) { f.stabbed(); const t = f.chest(1.18); hitstop(0.16); fx.shake(0.4); fx.flash(t, 1.1, [8, 3, 1.2], 0.12); fx.spark(t, 30, fwd(this.yaw), { v: 9 }); fx.light(t, 40); Snd.sfx('exec'); G.post.rad = 1; }
    if (this.crossed(0.78)) { const t = f.chest(1.1); f.finish(this); hitstop(0.09); fx.shake(0.45); fx.spark(t, 34, add(fwd(this.yaw), [0, 0.5, 0]), { v: 10 }); fx.ember(t, 30, { v: 2.4, up: 3 }); fx.ring([f.p[0], f.p[1], f.p[2]], 2.4); Snd.sfx('crush'); this.hp = min(this.max, this.hp + 20); this.ammo = min(this.ammoMax, this.ammo + 3); this.clawT += 3; this.inv = 0.7; }
    if (this.t > 1.08) { this.noRoot = false; this.go('free'); this.comboT = 0; }
  }
  // 용의 발톱: 갈고리 지점이나 적에게 날아간다
  claw() {
    const cam = G.cam; let tg = null, bs = 1e9; for (const h of G.hooks) { if (!h.on) continue; const v = sub(h.p, this.p), d = len(v); if (d > (h.r ?? 26) || d < 3) continue; const a = abs(wrap(atan2(v[0], v[2]) - cam.yaw)); if (a > 0.95) continue; const s = d * 0.2 + a * 12 - (h.pri ?? 0); if (s < bs) { bs = s; tg = h; } }
    if (!tg) { const f = this.lock && d2(this.p, this.lock.p) < 17 && !this.lock.giant ? this.lock : this.pickFoe(16, 0.8, cam.yaw); if (f && !f.giant && G.W.clear(this.p, f.p)) tg = { foe: f, p: f.chest() }; } if (!tg) { G.ui.toast('발톱이 닿을 곳이 없다'); return; }
    this.claws--; this.clawT = 0; this.hk = tg; this.noChain = false; this.go('claw'); this.yaw = atan2(tg.p[0] - this.p[0], tg.p[2] - this.p[2]); this.play('claw', { fade: 0.05, force: true }); this.lay = []; this.inv = max(this.inv, 1.1); Snd.sfx('claw');
  }
  clawStep() { const h = this.hk; if (h.foe) h.p = h.foe.chest(); this.yaw = atan2(h.p[0] - this.p[0], h.p[2] - this.p[2]); if (this.t > 0.14) this.chain(clamp((this.t - 0.14) / 0.12)); if (this.t > 0.27) { this.go('fly'); this.play('fly', { fade: 0.08, force: true }); this.a0 = [...this.p]; const e = h.foe ? add(h.foe.p, fwd(this.yaw), -1.25) : h.land ?? h.p; this.a1 = [...e]; this.fT = 0; this.fL = clamp(len(sub(e, this.p)) / 26, 0.22, 0.8); this.fly = true; this.ghost = true; Snd.sfx('heavy'); G.fx.fov = 0.12; h.foe?.stun?.(1.4); } }
  chain(k) { const a = this.point('handL', [0, 0, 0]), b = [lerp(a[0], this.hk.p[0], k), lerp(a[1], this.hk.p[1], k), lerp(a[2], this.hk.p[2], k)], v = sub(b, a), s = norm(cross(v, sub(G.cam.eye, a))), L = []; for (let i = 0; i <= 14; i++) { const t = i / 14, p = add(a, v, t), w = 0.10 + 0.05 * sin(t * 20 - G.time * 40); p[1] += sin(t * PI) * 0.15 + sin(t * 26 - G.time * 50) * 0.05 * (1 - t); L.push([add(p, s, w), add(p, s, -w)]); } G.R.ribbon(L, [5.5, 1.7, 0.4], 1.3, 0.1, 0.9); G.R.ribbon(L.map(([p, q]) => [add(p, s, 0.05), add(q, s, -0.05)]).reverse(), [4, 0.9, 0.2], 1, 0.1, 0.9); G.R.put(0, ...b, 0.55, 5, 1.8, 0.5, 0); }
  flyStep(dt) {
    this.fT += dt / this.fL; const t = min(1, this.fT), e = t * t * (3 - 2 * t), h = this.hk; if (h.foe && !h.foe.dead) this.a1 = add(h.foe.p, fwd(this.yaw), -1.25); for (let i = 0; i < 3; i++) this.p[i] = lerp(this.a0[i], this.a1[i], e); this.p[1] += sin(t * PI) * (h.foe ? 0.9 : h.arc ?? 2.2); if (t < 0.92 && !this.noChain) this.chain(1); G.fx.ember(this.chest(1), 1, { v: 0.4 });
    if (t >= 1) { this.fly = false; this.ghost = false; this.inv = 0.3; if (h.go) { this.go('free'); h.go(this); return; } this.p[1] = G.W.y(this.p[0], this.p[2]); this.attack('plunge', null); this.face = this.yaw; this.warp = 0; this.t = 0.03; const q = [...this.p]; G.fx.ring(q, 4, [5, 2, 0.7], 0.45); G.fx.crack(add(q, fwd(this.yaw), 0.7), 2.4); G.fx.puff(q, 12, { v: 3 }); G.fx.shake(0.5); G.fx.light(add(q, [0, 1, 0]), 50); Snd.sfx('crush'); Snd.sfx('stomp', 1, 0.5); }
  }
  // 기억 태우기: 용의 숨결
  burn() { this.mem--; this.go('burn'); this.play('breath', { fade: 0.1, force: true }); this.lay = []; this.inv = 3.1; this.beamT = 0; const f = this.lock ?? this.pickFoe(20, 1.0, G.cam.yaw); this.face = f ? yawTo(this.p, f.p) : G.cam.yaw; G.cam.burn(this); Snd.sfx('memory'); slowmo(0.5, 0.5); G.ui.memory(this.mem); }
  burnStep(dt) {
    this.yaw = turn(this.yaw, this.face, 8, dt); const fx = G.fx, m = this.muzzle(); if (this.t < 0.5) { fx.ember(m, 3, { v: 1.8 }); G.R.put(0, ...m, 0.3 + this.t * 1.6, 5, 2, 0.5, 0); return; }
    if (this.t < 2.35) { if (this.crossed(0.5)) { Snd.sfx('fire'); fx.shake(0.7); G.post.rad = 1; } fx.sh = max(fx.sh, 0.16); const f = fwd(this.yaw), s = [f[2], 0, -f[0]], reach = min(24, (this.t - 0.5) * 46); for (let i = 0; i < 5 * G.R.q.part; i++) { const q = rnd(0.2, 1); fx.add({ k: rnd() < 0.7 ? 2 : 0, p: add(m, f, 0.2), v: add(add(scl(f, rnd(17, 27)), s, rnd(-3.4, 3.4)), [0, rnd(-1.6, 2.6), 0]), l: rnd(0.5, 0.95), s: 0.18, s1: rnd(1.3, 2.7), c: q > 0.6 ? [2.6, 0.85, 0.15] : [1.5, 0.34, 0.04], a: 0.14, dr: 1.0, rv: rnd(-2, 2) }); } fx.add({ k: 3, p: add(m, f, rnd(2, reach)), v: scl(f, 6), l: 0.4, s: 0.9, s1: 1.7, c: [6, 5, 4], ro: 0 }); fx.light(add(m, f, min(7, reach * 0.5)), 60, [1, 0.5, 0.16], 14, 5);
      this.beamT -= dt; if (this.beamT <= 0) { this.beamT = 0.16; for (const e of G.foes) { if (e.dead || e.hide) continue; if (e.giant) { e.hurt(26, { po: 14, from: this.p, spot: { k: 1, p: e.at('chest') }, fire: true }); continue; } const v = sub(e.p, this.p), z = v[0] * f[0] + v[2] * f[2], x = abs(v[0] * s[0] + v[2] * s[2]); if (z > 0 && z < reach && x < 1.6 + z * 0.22) e.hurt(17, { po: 12, from: this.p, k: 3, fire: true }); } for (const q of G.shots) q.dead = true; } }
    if (this.done) this.go('free');
  }
}
