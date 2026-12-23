// 불꽃, 불똥, 연기, 검 궤적. 입자는 배열 몇 개로 굴리고 한 번에 그린다
import { sin, cos, TAU, rnd, clamp, lerp, max, min, floor, len, sub, add, norm, cross, hypot, scl } from './math.js';
const N = 900;
export class Fx {
  constructor(R, W) {
    this.R = R; this.W = W; this.ambient = 'ash'; this.n = 0; const f = () => new Float32Array(N); this.p = { x: f(), y: f(), z: f(), vx: f(), vy: f(), vz: f(), t: f(), l: f(), s: f(), s1: f(), r: f(), g: f(), b: f(), a: f(), gr: f(), dr: f(), k: f(), st: f(), ro: f(), rv: f(), fl: f(), sd: f() };
    this.trails = []; this.marks = []; this.bolts = []; this.lights = [0, 1, 2, 3].map(() => ({ p: [0, 0, 0], c: [1, 0.6, 0.3], r: 7, k: 0, d: 6, pri: -5, lv: 1 })); R.lights.push(...this.lights); this.li = 0; this.sh = 0; this.kick = [0, 0]; this.fov = 0;
    this.fire = W.fires.map(([x, y, z, k, l, big], i) => { const o = { x, y, z, k, big, sd: i * 0.37 % 1, L: { p: [x, y + 0.4 + k * 0.4, z], c: [1, 0.5, 0.17], r: 6 + 7 * k, k: 0, b: 7 * l * (0.7 + k), pri: 0, lv: 1 } }; R.lights.push(o.L); return o; });
    this.amb = Array.from({ length: 110 }, () => [rnd(-14, 14), rnd(0, 9), rnd(-14, 14), rnd(1), rnd(0.5, 1.4)]);
  }
  add(o) { // k 그림, s 크기→s1, 색 rgb, a 가림(0이면 빛), gr 중력, dr 저항, st 늘림
    let i = this.n; if (i >= N) { i = floor(rnd(N)); } else this.n++; const p = this.p, v = o.v ?? [0, 0, 0]; p.x[i] = o.p[0]; p.y[i] = o.p[1]; p.z[i] = o.p[2]; p.vx[i] = v[0]; p.vy[i] = v[1]; p.vz[i] = v[2]; p.t[i] = 0; p.l[i] = o.l ?? 0.4; p.s[i] = o.s ?? 0.1; p.s1[i] = o.s1 ?? 0; p.r[i] = o.c[0]; p.g[i] = o.c[1]; p.b[i] = o.c[2]; p.a[i] = o.a ?? 0; p.gr[i] = o.gr ?? 0; p.dr[i] = o.dr ?? 0; p.k[i] = o.k ?? 0; p.st[i] = o.st ?? 0; p.ro[i] = o.ro ?? rnd(TAU); p.rv[i] = o.rv ?? 0; p.fl[i] = o.fl ?? 0; p.sd[i] = rnd(1);
  }
  spark(at, n, dir, o = {}) { const { v = 6, c = [6, 3.2, 1.0], sp = 0.8, l = 0.42, s = 0.018, gr = 11 } = o; n = Math.ceil(n * this.R.q.part); for (let i = 0; i < n; i++) { const d = norm([dir[0] + rnd(-sp, sp), dir[1] + rnd(-sp, sp) * 0.8 + 0.15, dir[2] + rnd(-sp, sp)]), q = v * rnd(0.35, 1.25); this.add({ k: 1, p: at, v: scl(d, q), l: l * rnd(0.5, 1.4), s, s1: s * 0.3, c, gr, dr: 1.6, st: 0.055 }); } }
  puff(at, n, o = {}) { const { c = [0.16, 0.13, 0.13], s = 0.35, s1 = 1.1, l = 1.0, v = 1.1, up = 0.7, a = 0.6 } = o; n = Math.ceil(n * this.R.q.part); for (let i = 0; i < n; i++) { const t = rnd(TAU); this.add({ k: 2, p: [at[0] + cos(t) * s * 0.5, at[1] + rnd(0.2), at[2] + sin(t) * s * 0.5], v: [cos(t) * v * rnd(0.4, 1.2), up * rnd(0.3, 1.3), sin(t) * v * rnd(0.4, 1.2)], l: l * rnd(0.7, 1.4), s: s * rnd(0.7, 1.2), s1: s1 * rnd(0.8, 1.3), c, a, dr: 1.7, rv: rnd(-0.8, 0.8) }); } }
  flash(at, s = 0.8, c = [7, 4, 1.6], l = 0.09) { s *= 0.42; this.add({ k: 0, p: at, s, s1: s * 1.5, l, c, ro: 0 }); }
  ring(at, s = 2, c = [3, 1.6, 0.6], l = 0.4) { this.add({ k: 4, p: [at[0], at[1] + 0.06, at[2]], s: s * 0.15, s1: s, l, c, fl: 1 }); }
  crack(at, s = 2.4, l = 4) { this.add({ k: 5, p: [at[0], at[1] + 0.05, at[2]], s, s1: s, l, c: [2.6, 0.75, 0.16], fl: 1, a: 0.0 }); }
  ember(at, n, o = {}) { const { v = 1.2, s = 0.03, c = [4, 1.5, 0.35], l = 1.2, up = 1.6 } = o; n = Math.ceil(n * this.R.q.part); for (let i = 0; i < n; i++) this.add({ k: 0, p: [at[0] + rnd(-0.35, 0.35), at[1] + rnd(-0.5, 0.5), at[2] + rnd(-0.35, 0.35)], v: [rnd(-v, v), rnd(0.2, up), rnd(-v, v)], l: l * rnd(0.5, 1.5), s: s * rnd(0.6, 1.4), s1: 0, c, gr: -0.7, dr: 0.8 }); }
  // 베인 자리에 번쩍이는 선
  slash(at, dir, L = 1.4, c = [6, 4, 2], l = 0.13) { const v = scl(dir, L); this.add({ k: 8, p: add(at, v, 0.5), v, l, s: 0.085 * Math.sqrt(L), s1: 0.01, c: scl(c, 1.5), st: 1 }); this.add({ k: 8, p: add(at, v, 0.35), v: scl(v, 0.7), l: l * 0.7, s: 0.03, s1: 0.0, c: [9, 9, 9], st: 1 }); }
  bolt(a, b, c = [2, 3, 7]) { const n = 9, L = []; for (let i = 0; i <= n; i++) { const t = i / n, j = i && i < n ? 0.35 : 0; L.push([a[0] + (b[0] - a[0]) * t + rnd(-j, j), a[1] + (b[1] - a[1]) * t + rnd(-j, j), a[2] + (b[2] - a[2]) * t + rnd(-j, j)]); } this.bolts.push({ L, c, t: 0.16 }); this.flash(b, 1.1, c, 0.12); this.spark(b, 14, [0, 1, 0], { c, v: 6 }); this.light(b, 40, [0.5, 0.7, 1]); }
  light(p, k = 20, c = [1, 0.6, 0.28], r = 7, d = 9) { const l = this.lights[this.li++ % 4]; l.p = [...p]; l.k = k; l.c = c; l.r = r; l.d = d; }
  shake(k) { this.sh = max(this.sh, k); }
  // 검 궤적: 매 순간 칼의 뿌리와 끝을 이어 띠를 만든다
  trail(id, a, b, on, c = [2.2, 2.6, 3.6], T = 0.16, g = 1) { let t = this.trails.find(q => q.id === id && q.open); if (!on) { if (t) t.open = false; return; } if (!t) this.trails.push((t = { id, L: [], open: true })); t.c = c; t.T = T; t.g = g; t.L.push({ a: [...a], b: [...b], t: 0 }); }
  update(dt) {
    const p = this.p; for (let i = 0; i < this.n; i++) { p.t[i] += dt; if (p.t[i] >= p.l[i]) { const j = --this.n; for (const k in p) p[k][i] = p[k][j]; i--; continue; } const d = 1 / (1 + p.dr[i] * dt); p.vx[i] *= d; p.vz[i] *= d; p.vy[i] = p.vy[i] * d - p.gr[i] * dt; p.x[i] += p.vx[i] * dt; p.y[i] += p.vy[i] * dt; p.z[i] += p.vz[i] * dt; p.ro[i] += p.rv[i] * dt; if (p.k[i] === 1 && p.y[i] < 0.03 && p.vy[i] < 0 && p.gr[i] > 0) { p.y[i] = 0.03; p.vy[i] *= -0.35; } }
    for (const b of this.bolts) b.t -= dt; this.bolts = this.bolts.filter(b => b.t > 0); for (const l of this.lights) l.k *= Math.exp(-l.d * dt); this.sh = max(0, this.sh - dt * (2.2 + this.sh * 3.2)); this.fov *= Math.exp(-9 * dt); for (const t of this.trails) { for (const q of t.L) q.t += dt; t.L = t.L.filter(q => q.t < t.T); } this.trails = this.trails.filter(t => t.L.length || t.open);
  }
  draw(time, eye, calm) {
    const R = this.R, q = R.q.part;
    // 배경 불: 가까운 것부터, 멀면 가볍게
    for (const f of this.fire) {
      const dx = f.x - eye[0], dz = f.z - eye[2], d = hypot(dx, dz), front = dx * R.fwd[0] + dz * R.fwd[2]; f.L.k = d < 46 ? f.L.b * (0.82 + 0.18 * sin(time * 11 + f.sd * 40) * sin(time * 7.3 + f.sd * 9)) : 0; if (d > 95 || (front < -2 && d > 8)) continue; const k = f.k, n = f.big ? 4 : d > 40 ? 1 : 3;
      if (f.big) for (let i = 0; i < (d > 60 ? 2 : 4); i++) { const u = (time * 0.10 + f.sd + i / 4) % 1; R.put(2, f.x + sin(f.sd * 9 + u * 3) * k * 0.6 + u * 3.5, f.y + k * 1.2 + u * k * 5.5, f.z + u * 1.5, k * (0.6 + u * 1.7), 0.05 + 0.09 * (1 - u), 0.03 + 0.03 * (1 - u), 0.03, 0.62 * sin(u * Math.PI), 0, 0, 0, u * 2 + f.sd * 6, 0, f.sd + i * 0.21); }
      for (let i = 0; i < n; i++) { const a = f.sd * 20 + i * 2.4, w = k * (0.62 + 0.25 * sin(a * 3)), h = k * (1.15 + 0.4 * sin(a * 1.7)) * 1.12; R.put(3, f.x + sin(a) * k * 0.34, f.y - k * 0.10 + h * 0.80, f.z + cos(a) * k * 0.34, w * 0.80, 1.05, 0.92, 0.80, 0.42, 0, h * 1.7, 0, 0, 0, (f.sd * 7 + i * 0.317) % 1); }
      R.put(0, f.x, f.y + k * 0.9, f.z, k * 2.8, 0.20, 0.075, 0.018, 0); if (d < 40 && Math.random() < 0.10 * q) this.ember([f.x, f.y + k, f.z], 1, { s: 0.022, l: 1.6, up: 2.4 });
    }
    // 장마다 다른 떠다니는 것: 재, 나뭇잎과 반딧불, 눈, 불씨, 꽃잎
    const A = { ash: [28, 0.7, -0.35, -0.4], leaf: [28, 0.5, 0.2, -0.5], snow: [28, -0.9, 0.5, -1.5], dust: [28, 2.6, 0.2, 0.1], sun: [28, 0.3, 0.2, 0.7], petal: [28, 0.8, 0.3, -0.6], none: null }[this.ambient]; if (A) for (let i = 0; i < this.amb.length * q; i++) { const m = this.amb[i], w = (v, c) => c + ((((v - c + 14) % 28) + 28) % 28) - 14, f = 0.55 + 0.45 * sin(time * 5 + i * 2.1), s = 0.011 + 0.012 * m[3], gl = this.ambient === 'ash' ? i % 3 : this.ambient === 'sun' ? 1 : this.ambient === 'leaf' ? i % 2 : 0, x = w(m[0] + time * A[1] * m[4] + sin(time * 0.6 + i) * 0.8, eye[0]), z = w(m[2] + time * A[2] + cos(time * 0.5 + i) * 0.5, eye[2]), y = eye[1] - 3.5 + ((m[1] + (gl ? time * 0.55 * m[4] : time * A[3])) % 9 + 9) % 9;
      if (this.ambient === 'ash') gl ? R.put(0, x, y, z, s * 1.6, 3.6 * f, 1.25 * f, 0.28 * f, 0) : R.put(0, x, y, z, s * 1.5, 0.06, 0.055, 0.06, 0.6); else if (this.ambient === 'snow') R.put(0, x, y, z, s * 1.9, 0.75, 0.82, 0.95, 0.75); else if (this.ambient === 'leaf') gl ? R.put(0, x, y, z, s * 1.7, 0.9 * f * f, 2.4 * f * f, 1.1 * f * f, 0) : R.put(0, x, y, z, s * 1.6, 0.05, 0.06, 0.06, 0.6); else if (this.ambient === 'sun') R.put(0, x, y, z, s * 1.5, 3.8 * f, 0.5 * f, 0.7 * f, 0); else if (this.ambient === 'petal') R.put(0, x, y, z, s * 2.2, 0.95, 0.62, 0.70, 0.8); else R.put(0, x, y, z, s * 1.3, 0.55, 0.42, 0.3, 0.4); }
    const p = this.p; for (let pass = 0; pass < 2; pass++) for (let i = 0; i < this.n; i++) { if ((p.a[i] > 0.3) === !!pass) continue; const t = p.t[i] / p.l[i], f = p.a[i] > 0.3 ? min(1, t * 8) * (1 - t) : 1 - t * t, s = lerp(p.s[i], p.s1[i], p.k[i] === 4 ? 1 - (1 - t) ** 3 : p.k[i] === 2 ? Math.sqrt(t) : t), st = p.st[i]; R.put(p.k[i], p.x[i], p.y[i], p.z[i], s, p.r[i] * f, p.g[i] * f, p.b[i] * f, p.a[i] * f, p.vx[i] * st, p.vy[i] * st, p.vz[i] * st, p.ro[i], p.fl[i], p.sd[i]); }
    for (const t of this.trails) if (t.L.length > 1) { const n = t.L.length - 1; R.ribbon(curve(t.L.map((q, i) => { const k = 0.18 + 0.80 * (1 - i / n) ** 1.1; return [[q.a[0] + (q.b[0] - q.a[0]) * k, q.a[1] + (q.b[1] - q.a[1]) * k, q.a[2] + (q.b[2] - q.a[2]) * k], q.b]; })), t.c, t.g); }
    for (const b of this.bolts) { const s = R.right, k = b.t / 0.16; for (const w of [0.07, 0.022]) R.ribbon(b.L.map(p => [add(p, s, w * k), add(p, s, -w * k)]), w < 0.05 ? [9, 9, 9] : b.c, -k, 0, 1); }
  }
}
// 띠를 둥글게 이어 준다
function curve(L) { if (L.length < 3) return L; const o = [], c = (a, b, d, e, t) => { const r = [0, 0, 0]; for (let i = 0; i < 3; i++) r[i] = 0.5 * (2 * b[i] + (d[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * d[i] - e[i]) * t * t + (3 * b[i] - a[i] - 3 * d[i] + e[i]) * t * t * t); return r; }; for (let i = 0; i < L.length - 1; i++) { const A = L[max(0, i - 1)], B = L[i], C = L[i + 1], D = L[min(L.length - 1, i + 2)]; for (const t of [0, 0.33, 0.67]) o.push([c(A[0], B[0], C[0], D[0], t), c(A[1], B[1], C[1], D[1], t)]); } o.push(L[L.length - 1]); return o; }
