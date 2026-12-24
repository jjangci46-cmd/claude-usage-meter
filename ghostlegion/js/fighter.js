// 싸우는 이들의 공통 몸: 동작 재생과 이어 붙이기, 발걸음, 넘어짐, 그리기 자료
import { clamp, lerp, smooth, sin, cos, qyaw, qrot, qaxis, qmul, add, scl, wrap, hypot, damp, turn, fwd, d2, max, min, TAU, abs } from './math.js';
import { Pose, Skel, Cloth, Inertia, B, NB, MASK } from './anim.js';
import { G } from './game.js'; import { WIDE } from './render.js'; import { Snd } from './sound.js';
const tmp = new Pose(), tmp2 = new Pose();
const M0 = [0, 0, 0];
export const LIB = { dowun: 'd:', dowun0: 'd:' }; // 다른 뼈대를 쓰는 인물만 앞말을 적는다
export class Fighter {
  constructor(kind, p, yaw, o = {}) { this.kind = kind; this.p = [...p]; this.yaw = yaw; this.v = [0, 0, 0]; this.r = 0.42; this.k = 1; this.h = 1.8; Object.assign(this, o); this.skel = new Skel(G.meshes[kind].rest); this.cloth = new Cloth(); this.out = new Pose(); this.pre = LIB[kind] ?? ''; this.base = new Pose(); this.base1 = new Pose(); this.mo = new Inertia(); this.jump = null; this.ldt = 0.016; this.hipYaw = 0; this.clip = null; this.t = 0; this.sp = 1; this.flash = [0, 0, 0]; this.fl = 0; this.gone = 0; this.lay = []; this.fx = [0, 0, 0]; this.fv = [0, 0, 0]; this.warp = 1; this.stepT = 0; this.lit = new Float32Array(8); this.hist = {}; }
  // 고스트의 눈: 붉은 두 점
  eyes() { if (!this.shade || this.gone > 0.5) return; const f = fwd(this.yaw), h = this.at('head'), k = this.k; for (const e of [-1, 1]) G.R.put(0, h[0] + f[0] * 0.105 * k + cos(this.yaw) * e * 0.04 * k, h[1] + 0.085 * k, h[2] + f[2] * 0.105 * k - sin(this.yaw) * e * 0.04 * k, 0.085 * k, 9, 0.9, 0.6, 0); }
  has(name) { return !!(G.clips[this.pre + name] ?? G.clips[name]); }
  play(name, o = {}) { const c = G.clips[this.pre + name] ?? G.clips[name]; if (!c) throw new Error('동작 없음 ' + name); if (this.clip === c && !o.force) { if (o.sp) this.sp = o.sp; return this; } this.jump = (o.fade ?? 0.1) * 0.62 + 0.012; if (o.fade === 0) this.jump = null; this.clip = c; this.name = name; this.t = o.at ?? 0; this.sp = o.sp ?? 1; this.warp = 1; this.rx = c.h[0] / 1000; this.rz = c.h[2] / 1000; if (o.at) { c.sample(this.t, tmp); this.rx = tmp.h[0]; this.rz = tmp.h[2]; } this.hist = {}; return this; }
  get done() { return !this.clip.loop && this.t >= this.clip.len - 0.001; }
  // 윗몸만 다른 동작으로 덮는다
  layer(id, name, mask, on, k = 12) { let l = this.lay.find(q => q.id === id); if (!l) { if (!on) return; this.lay.push((l = { id, w: 0, t: 0 })); } if (name && l.n !== name) { l.n = name; l.c = G.clips[this.pre + name] ?? G.clips[name]; l.t = 0; } l.mask = mask; l.on = on; l.k = k; return l; }
  crossed(t, id = t) { if (this.t >= t && !this.hist[id]) { this.hist[id] = 1; return true; } return false; }
  animate(dt) {
    const c = this.clip; this.t += dt * this.sp; c.sample(this.t, tmp); const root = !c.loop || c.root, flat = p => { if (root) { p.h[0] = p.h[2] = 0; } };
    if (root) { const x = tmp.h[0], z = tmp.h[2], dx = (x - this.rx) * this.k, dz = (z - this.rz) * this.k * this.warp; this.rx = x; this.rz = z; tmp.h[0] = tmp.h[2] = 0; if (!this.noRoot) { const s = sin(this.yaw), q = cos(this.yaw); this.p[0] += dx * q + dz * s; this.p[2] += -dx * s + dz * q; } }
    if (this.hipYaw) tmp.turn(MASK.low, qyaw(this.hipYaw)); if (this.spine) tmp.turn(MASK.up, this.spine);
    if (this.jump !== null) { if (dt > 0) { c.sample(this.t + dt * this.sp, tmp2); flat(tmp2); if (this.hipYaw) tmp2.turn(MASK.low, qyaw(this.hipYaw)); this.mo.start(this.base, this.base1, tmp, tmp2, dt, this.jump); this.jump = null; } }
    this.mo.apply(tmp, dt); if (dt > 0) { this.base1.copy(this.base); this.base.copy(tmp); } this.out.copy(tmp);
    for (const l of this.lay) { l.w = damp(l.w, l.on ? 1 : 0, l.k, dt); if (l.w < 0.01) continue; l.t += dt; l.c.sample(l.t, tmp2); this.out.mix(tmp2, l.w * (l.max ?? 1), l.mask); } this.lay = this.lay.filter(l => l.on || l.w > 0.01);
    // 맞았을 때 윗몸이 휘청이는 용수철
    for (let i = 0; i < 2; i++) { this.fv[i] += (-this.fx[i] * 150 - this.fv[i] * 15) * dt; this.fx[i] += this.fv[i] * dt; }
    if (abs(this.fx[0]) + abs(this.fx[1]) > 0.004) this.out.turn(MASK.up, qmul(qaxis([1, 0, 0], this.fx[0]), qaxis([0, 0, 1], this.fx[1])));
    if (this.aimPitch) this.out.turn(MASK.up, qaxis([1, 0, 0], this.aimPitch), this.aimW ?? 1); if (this.lookYaw) this.out.turn(MASK.head, qyaw(this.lookYaw));
    this.skel.solve(this.out); this.cloth.update(this.out, this.skel, this.p, this.yaw, this.k, Math.min(dt, 0.033), [0.5 * sin(G.time * 1.3) + 0.7, 0.25 * sin(G.time * 2.1), -0.5 + 0.4 * sin(G.time * 0.9)]); this.fl = max(0, this.fl - dt * 7);
  }
  flinch(from, k = 1) { const a = Math.atan2(from[0] - this.p[0], from[2] - this.p[2]) - this.yaw; this.fv[0] -= cos(a) * 5.5 * k; this.fv[1] += sin(a) * 5.5 * k; this.fl = 1; }
  // 밀려남과 벽
  physics(dt, W) { this.p[0] += this.v[0] * dt; this.p[2] += this.v[2] * dt; const f = Math.exp(-(this.fric ?? 9) * dt); this.v[0] *= f; this.v[2] *= f; if (!this.ghost) W.push(this.p, this.r); if (!this.fly) this.p[1] = damp(this.p[1], W.y(this.p[0], this.p[2]), 25, dt); }
  at(bone) { const q = this.skel.at(bone), r = qrot(qyaw(this.yaw), [q[0] * this.k, q[1] * this.k, q[2] * this.k]); return [this.p[0] + r[0], this.p[1] + r[1], this.p[2] + r[2]]; }
  // 뼈 기준의 한 점을 세상 좌표로
  point(bone, off) { const i = typeof bone === 'string' ? B[bone] : bone, o = qrot(this.out.get(i), off), P = this.skel.P, r = qrot(qyaw(this.yaw), [(P[i * 3] + o[0]) * this.k, (P[i * 3 + 1] + o[1]) * this.k, (P[i * 3 + 2] + o[2]) * this.k]); return [this.p[0] + r[0], this.p[1] + r[1], this.p[2] + r[2]]; }
  chest(y = 1.25) { return [this.p[0], this.p[1] + y * this.k, this.p[2]]; }
  feet(dt, sp, k = 1) { if (sp < 0.8) return; this.stepT += dt * sp; const L = 1.25 + sp * 0.16; if (this.stepT > L) { this.stepT -= L; Snd.at({ snow: 'snow', leaf: 'grass', petal: 'grass' }[G.look?.amb] ?? 'foot', this.p, k * (0.5 + sp * 0.12) * (G.look?.amb === 'snow' ? 0.72 : 1)); if (G.look?.amb === 'snow') { const q = G.prints, c = cos(this.yaw), s = sin(this.yaw); for (const [e, b] of [[0.13, 0], [-0.13, L * 0.5]]) q.push({ x: this.p[0] + c * e - s * b, y: this.p[1], z: this.p[2] - s * e - c * b, t: G.time, r: 0.19 * this.k }); while (q.length > 150) q.shift(); } } }
  write(R, W, row) {
    const o = row * WIDE * 4, b = R.bones; this.skel.write(this.out, this.p, qyaw(this.yaw), this.k, b, o); if (this.bare) b.fill(0, o + 252, o + 264); const c = this.tint ?? this.edge ?? [0, 0, 0], f = this.fl * 0.36; b[o + 360] = this.flash[0] + f * 1.6 + c[0]; b[o + 361] = this.flash[1] + f * 1.2 + c[1]; b[o + 362] = this.flash[2] + f * 0.8 + c[2]; b[o + 363] = this.gone; if (this.shade) { const q = this.shade; for (let i = 0; i < 3; i++) b[o + 360 + i] = q[i] * (1 + this.fl * 1.6); b[o + 363] = -2 - max(this.gone, this.near ?? 0); }
    W.light(this.p[0], this.p[2], b, o + 364); for (let i = 0; i < 3; i++) { b[o + 364 + i] = b[o + 364 + i] * 0.95 + 0.035; b[o + 368 + i] = b[o + 368 + i] * 0.9 + 0.02; } b[o + 367] = this.rim ?? 1.1;
    // 머리카락과 눈: 몸이 움직이면 머리카락이 늦게 따라온다
    const e = (this.hr ??= { p: [...this.p], v: [0, 0, 0], o: [0, 0, 0], b: 2 + Math.random() * 3, t: 0 }), dt = clamp(G.time - (e.t || G.time), 0, 0.05); e.t = G.time; const hd = this.at('head'); for (let i = 0; i < 3; i++) { const sp = dt > 0 ? (hd[i] - e.p[i]) / dt : 0; e.p[i] = hd[i]; e.v[i] += ((-clamp(sp, -9, 9) * 0.020 - e.o[i]) * 130 - e.v[i] * 11) * dt; e.o[i] += e.v[i] * dt; } e.o[1] = clamp(e.o[1], -0.05, 0.06); e.b -= dt; if (e.b < -0.16) e.b = 1.6 + Math.random() * 3.4; b[o + 372] = e.o[0] + 0.012 * sin(G.time * 2.3); b[o + 373] = e.o[1]; b[o + 374] = e.o[2] - 0.008 + 0.008 * sin(G.time * 1.7); b[o + 375] = max(this.shut ?? 0, e.b < 0 ? sin(clamp(-e.b / 0.16) * 3.14159) : 0); { const m = (this.mf ??= [0, 0, 0]), T = this.look?.() ?? this.md ?? M0; for (let i = 0; i < 3; i++) { m[i] += (T[i] - m[i]) * (1 - Math.exp(-7 * dt)); b[o + 377 + i] = m[i]; } b[o + 375] *= 1 - m[2] * 0.9; } b[o + 376] = this.talk ?? 0;
  }
}
