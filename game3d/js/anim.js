// 뼈대 동작. 자세 = 뼈마다 '쉬는 자세에서 돌아간 만큼'(사원수) + 엉덩이 위치
import { qmul, qrot, qconj, qyaw, clamp, sqrt, floor, sin, cos, lerp, min, max, norm, qfrom, add, sub, len, hypot } from './math.js';
export const BONES = ['hips', 'spine', 'chest', 'neck', 'head', 'clavL', 'armL', 'foreL', 'handL', 'clavR', 'armR', 'foreR', 'handR', 'thighL', 'shinL', 'footL', 'toeL', 'thighR', 'shinR', 'footR', 'toeR', 'wpnR', 'wpnL', 'skF', 'skB', 'skL', 'skR', 'cape1', 'cape2', 'cape3'];
export const B = Object.fromEntries(BONES.map((n, i) => [n, i])), NB = BONES.length, KEYED = 23;
const PAR = [-1, 0, 1, 2, 3, 2, 5, 6, 7, 2, 9, 10, 11, 0, 13, 14, 15, 0, 17, 18, 19, 12, 8, 0, 0, 0, 0, 2, 27, 28];
const UP = new Set(['spine', 'chest', 'neck', 'head', 'clavL', 'armL', 'foreL', 'handL', 'clavR', 'armR', 'foreR', 'handR', 'wpnR', 'wpnL'].map(n => B[n]));
const side = c => new Set(['clav', 'arm', 'fore', 'hand', 'wpn'].map(n => B[n + c]));
const LOW = new Set(['hips', 'thighL', 'shinL', 'footL', 'toeL', 'thighR', 'shinR', 'footR', 'toeR'].map(n => B[n]));
export const MASK = { low: LOW, all: null, up: UP, armL: side('L'), armR: side('R'), head: new Set([B.head, B.neck]) };

export class Pose {
  constructor() { this.q = new Float32Array(NB * 4); this.h = new Float32Array(3); for (let i = 0; i < NB; i++) this.q[i * 4 + 3] = 1; }
  copy(o) { this.q.set(o.q); this.h.set(o.h); return this; }
  // 다른 자세를 w만큼 섞는다. mask가 있으면 그 뼈만
  mix(o, w, mask, turn = 0) {
    if (w <= 0) return this; const a = this.q, b = o.q, r = turn ? qyaw(turn) : null;
    for (let i = 0; i < KEYED; i++) {
      if (mask && !mask.has(i)) continue; const k = i * 4; let x = b[k], y = b[k + 1], z = b[k + 2], u = b[k + 3]; if (r) [x, y, z, u] = qmul(r, [x, y, z, u]);
      const s = a[k] * x + a[k + 1] * y + a[k + 2] * z + a[k + 3] * u < 0 ? -w : w, v = 1 - w, X = a[k] * v + x * s, Y = a[k + 1] * v + y * s, Z = a[k + 2] * v + z * s, U = a[k + 3] * v + u * s, l = 1 / (sqrt(X * X + Y * Y + Z * Z + U * U) || 1); a[k] = X * l; a[k + 1] = Y * l; a[k + 2] = Z * l; a[k + 3] = U * l;
    }
    if (!mask) for (let i = 0; i < 3; i++) this.h[i] = lerp(this.h[i], o.h[i], w); return this;
  }
  get(n) { const k = (typeof n === 'string' ? B[n] : n) * 4; return [this.q[k], this.q[k + 1], this.q[k + 2], this.q[k + 3]]; }
  set(i, q) { this.q.set(q, i * 4); }
  // 뼈 묶음을 통째로 돌린다 (조준, 고개)
  turn(set, q, w = 1) { for (const i of set) { const c = this.get(i), r = qmul(q, c); if (w < 1) { for (let j = 0; j < 4; j++) r[j] = lerp(c[j], r[j], w); const l = hypot(...r); for (let j = 0; j < 4; j++) r[j] /= l; } this.set(i, r); } }
}
export class Clip {
  constructor(name, q, h, info) { this.name = name; this.q = q; this.h = h; this.n = q.length / (KEYED * 4); this.loop = !!info.loop; this.len = (this.n - 1) / 30; Object.assign(this, info); }
  sample(t, out) {
    let f = t * 30; const m = this.n - 1; if (this.loop) f = ((f % m) + m) % m; else f = clamp(f, 0, m); const i = min(floor(f), m - 1), w = f - i, A = i * KEYED * 4, N = KEYED * 4, q = this.q, o = out.q;
    for (let k = 0; k < N; k += 4) { let a = q[A + k], b = q[A + k + 1], c = q[A + k + 2], d = q[A + k + 3], x = q[A + N + k], y = q[A + N + k + 1], z = q[A + N + k + 2], u = q[A + N + k + 3]; if (a * x + b * y + c * z + d * u < 0) { x = -x; y = -y; z = -z; u = -u; } a += (x - a) * w; b += (y - b) * w; c += (z - c) * w; d += (u - d) * w; const l = 1 / (sqrt(a * a + b * b + c * c + d * d) || 1); o[k] = a * l; o[k + 1] = b * l; o[k + 2] = c * l; o[k + 3] = d * l; }
    for (let j = 0; j < 3; j++) out.h[j] = lerp(this.h[i * 3 + j], this.h[i * 3 + 3 + j], w) / 1000; return out;
  }
}
// 동작이 바뀌는 순간의 '차이'를 용수철처럼 없앤다. 몸이 가던 속도까지 이어받아 뚝 끊기지 않는다
export class Inertia {
  constructor() { this.x = new Float32Array(KEYED * 3 + 3); this.v = new Float32Array(KEYED * 3 + 3); this.on = false; this.y = 20; }
  // prev: 지금까지 보이던 자세, prev1: 그 한 장면 전, to: 새 동작의 자세, to1: 새 동작의 다음 장면
  start(prev, prev1, to, to1, dt, hl) {
    const L = (a, b, k, o, i, s) => { let x = -b[k], y = -b[k + 1], z = -b[k + 2], w = b[k + 3], ax = a[k], ay = a[k + 1], az = a[k + 2], aw = a[k + 3], qx = aw * x + ax * w + ay * z - az * y, qy = aw * y - ax * z + ay * w + az * x, qz = aw * z + ax * y - ay * x + az * w, qw = aw * w - ax * x - ay * y - az * z; if (qw < 0) { qx = -qx; qy = -qy; qz = -qz; qw = -qw; } const l = sqrt(qx * qx + qy * qy + qz * qz), t = l < 1e-5 ? 2 : (2 * Math.atan2(l, qw)) / l; o[i] += qx * t * s; o[i + 1] += qy * t * s; o[i + 2] += qz * t * s; };
    const { x, v } = this; x.fill(0); v.fill(0); const r = 1 / max(dt, 0.004); for (let i = 0; i < KEYED; i++) { L(prev.q, to.q, i * 4, x, i * 3, 1); L(prev.q, prev1.q, i * 4, v, i * 3, r); L(to1.q, to.q, i * 4, v, i * 3, -r); for (let j = 0; j < 3; j++) v[i * 3 + j] = clamp(v[i * 3 + j], -14, 14); }
    for (let j = 0; j < 3; j++) { x[KEYED * 3 + j] = prev.h[j] - to.h[j]; v[KEYED * 3 + j] = clamp((prev.h[j] - prev1.h[j] - to1.h[j] + to.h[j]) * r, -4, 4); } this.y = 1.386 / hl; this.on = true; this.t = 0;
  }
  apply(p, dt) {
    if (!this.on) return; const { x, v, y } = this, e = Math.exp(-y * dt); let m = 0; for (let i = 0; i < x.length; i++) { const j = v[i] + x[i] * y, n = e * (x[i] + j * dt); v[i] = e * (v[i] - j * y * dt); x[i] = n; m = max(m, Math.abs(n)); } if (m < 0.002) { this.on = false; return; }
    const q = p.q; for (let i = 0; i < KEYED; i++) { const a = x[i * 3], b = x[i * 3 + 1], c = x[i * 3 + 2], l = sqrt(a * a + b * b + c * c); if (l < 1e-4) continue; const s = sin(l / 2) / l, w = cos(l / 2), X = a * s, Y = b * s, Z = c * s, k = i * 4, bx = q[k], by = q[k + 1], bz = q[k + 2], bw = q[k + 3]; q[k] = w * bx + X * bw + Y * bz - Z * by; q[k + 1] = w * by - X * bz + Y * bw + Z * bx; q[k + 2] = w * bz + X * by - Y * bx + Z * bw; q[k + 3] = w * bw - X * bx - Y * by - Z * bz; }
    for (let j = 0; j < 3; j++) p.h[j] += x[KEYED * 3 + j];
  }
}
export function clipsOf(p, pre = '') { const o = {}; for (const k in p.meta.clips) o[pre + k] = new Clip(k, p.a['q_' + k], p.a['h_' + k], p.meta.clips[k]); return o; }

// 뼈대 하나: 쉬는 위치와, 자세를 세상 좌표로 푸는 일
export class Skel {
  constructor(rest) { this.J = rest; this.P = new Float32Array(NB * 3); this.off = rest.map((p, i) => (i ? sub(p, rest[PAR[i]]) : [0, 0, 0])); }
  // 인물 기준 위치만 구한다
  solve(p) { const P = this.P, q = p.q; P[0] = p.h[0]; P[1] = p.h[1]; P[2] = p.h[2]; for (let i = 1; i < NB; i++) { const a = PAR[i], k = a * 4, r = qrot([q[k], q[k + 1], q[k + 2], q[k + 3]], this.off[i]); P[i * 3] = P[a * 3] + r[0]; P[i * 3 + 1] = P[a * 3 + 1] + r[1]; P[i * 3 + 2] = P[a * 3 + 2] + r[2]; } return P; }
  at(n) { const i = B[n] * 3; return [this.P[i], this.P[i + 1], this.P[i + 2]]; }
  // 뼈 행렬(3×4)을 세상 좌표로 out에 쓴다
  write(p, pos, rot, s, out, o) {
    const P = this.P, J = this.J, [rx, ry, rz, rw] = rot;
    for (let i = 0; i < NB; i++, o += 12) {
      const k = i * 4, ax = p.q[k], ay = p.q[k + 1], az = p.q[k + 2], aw = p.q[k + 3], x = rw * ax + rx * aw + ry * az - rz * ay, y = rw * ay - rx * az + ry * aw + rz * ax, z = rw * az + rx * ay - ry * ax + rz * aw, w = rw * aw - rx * ax - ry * ay - rz * az;
      const a = (1 - 2 * (y * y + z * z)) * s, b = 2 * (x * y - z * w) * s, c = 2 * (x * z + y * w) * s, d = 2 * (x * y + z * w) * s, e = (1 - 2 * (x * x + z * z)) * s, f = 2 * (y * z - x * w) * s, g = 2 * (x * z - y * w) * s, h = 2 * (y * z + x * w) * s, l = (1 - 2 * (x * x + y * y)) * s;
      const q = P[i * 3] * s, u = P[i * 3 + 1] * s, v = P[i * 3 + 2] * s, tx = 2 * (ry * v - rz * u), ty = 2 * (rz * q - rx * v), tz = 2 * (rx * u - ry * q), wx = pos[0] + q + rw * tx + ry * tz - rz * ty, wy = pos[1] + u + rw * ty + rz * tx - rx * tz, wz = pos[2] + v + rw * tz + rx * ty - ry * tx, j = J[i];
      out[o] = a; out[o + 1] = b; out[o + 2] = c; out[o + 3] = wx - (a * j[0] + b * j[1] + c * j[2]); out[o + 4] = d; out[o + 5] = e; out[o + 6] = f; out[o + 7] = wy - (d * j[0] + e * j[1] + f * j[2]); out[o + 8] = g; out[o + 9] = h; out[o + 10] = l; out[o + 11] = wz - (g * j[0] + h * j[1] + l * j[2]);
    }
  }
}
// 천: 허리 자락과 망토를 흔들리는 추로 흉내 낸다. 뼈의 아래 방향이 목표점을 뒤쫓는다
const DOWN = [0, -1, 0];
export class Cloth {
  constructor() { this.s = [B.skF, B.skB, B.skL, B.skR, B.cape1, B.cape2, B.cape3].map(i => ({ i, p: null, v: [0, 0, 0] })); }
  update(p, skel, pos, yaw, scale, dt, wind) {
    const Q = qyaw(yaw), iQ = qconj(Q), cap = [];
    for (const c of this.s) {
      const cape = c.i >= B.cape1, L = cape ? 0.36 : 0.5, par = c.i === B.cape2 || c.i === B.cape3 ? c.i - 1 : PAR[c.i], pq = p.get(par), base = skel.off[c.i], pp = [skel.P[par * 3], skel.P[par * 3 + 1], skel.P[par * 3 + 2]], a = add(pp, qrot(pq, base)), wa = add(pos, qrot(Q, a), 1);
      const lean = c.i === B.skB ? [0, -1, -0.22] : c.i === B.skF ? [0, -1, 0.1] : c.i === B.skL ? [0.1, -1, 0] : c.i === B.skR ? [-0.1, -1, 0] : [0, -1, -0.16], restDir = cape ? norm(add(qrot(pq, lean), lean, 0.6)) : norm(add(qrot(p.get(0), lean), lean, 1)); let goal = add(wa, qrot(Q, restDir), L);
      if (!c.p) c.p = goal.slice(); const g = cape ? 5.5 : 9, k = cape ? 34 : 90; for (let j = 0; j < 3; j++) { c.v[j] += ((goal[j] - c.p[j]) * k + wind[j] * (cape ? 5 : 2)) * dt; c.v[j] *= Math.exp(-g * dt); c.p[j] += c.v[j] * dt; }
      let d = sub(c.p, wa); const l = len(d) || 1; d = [d[0] / l, d[1] / l, d[2] / l]; let ld = qrot(iQ, d);
      if (c.i === B.skB || cape) ld[2] = min(ld[2], -0.05); if (c.i === B.skF) ld[2] = max(ld[2], 0.02);                                            // 몸을 뚫지 않게
      for (const t of c.i === B.skF ? ['L', 'R'] : c.i === B.skB || cape ? ['L', 'R'] : []) { const th = skel.P, A = B['thigh' + t] * 3, K = B['shin' + t] * 3, z = (th[K + 2] - th[A + 2]) / 0.46; if (c.i === B.skF) ld[2] = max(ld[2], z * 0.95 + 0.06); else ld[2] = min(ld[2], z * 0.95 - 0.06); }
      if (c.i === B.skL || c.i === B.skR) { const t = c.i === B.skL ? 'L' : 'R', g = t === 'L' ? 1 : -1, A = B['thigh' + t] * 3, K = B['shin' + t] * 3, x = ((skel.P[K] - skel.P[A]) / 0.46) * g; ld[0] = g * max(g * ld[0], x * 0.9 + 0.10); ld[2] = lerp(ld[2], (skel.P[K + 2] - skel.P[A + 2]) / 0.46, 0.55); }
      ld = norm(ld); for (let j = 0; j < 3; j++) c.p[j] = wa[j]; const w = qrot(Q, ld); for (let j = 0; j < 3; j++) c.p[j] += w[j] * L; p.set(c.i, qfrom(DOWN, ld)); const P = skel.P; P[c.i * 3] = a[0]; P[c.i * 3 + 1] = a[1]; P[c.i * 3 + 2] = a[2];
    }
  }
}
