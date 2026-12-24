// 특급 운행: 등 뒤에 노선도 고리가 뜨고, 역마다 불이 켜진다
import { G } from './game.js'; import { sin, cos, TAU, damp, add, scl, fwd, clamp } from './math.js';
export class Halo {
  constructor() { this.o = 0; this.t = 0; }
  update(h, on, dt) {
    this.t += dt; this.o = damp(this.o, on ? 1 : 0, on ? 6 : 9, dt); if (this.o < 0.02 || h.hide) return; const k = this.o, c = add(h.chest(1.38), fwd(h.yaw), -0.34), R = [cos(h.yaw), 0, -sin(h.yaw)], r = 0.78 * k, C = [[6, 3.4, 1.0], [1.2, 5, 3.6]], P = (a, q) => add(add(c, R, sin(a) * q), [0, cos(a) * q, 0]);
    for (let j = 0; j < 2; j++) { const q = r * (1 - j * 0.24), n = 28, L = [], w = 0.022 - j * 0.006; for (let i = 0; i <= n; i++) { const a = (i / n) * TAU; L.push([P(a, q - w), P(a, q + w)]); } G.R.ribbon(L, C[j], 0.9 * k, 0, 0.6); }
    const N = 12, lit = (h.rage / (h.rageM || 1)) * N; for (let i = 0; i < N; i++) { const a = this.t * 0.35 + (i / N) * TAU, p = P(a, r), f = i < lit ? 1 : 0.2; G.R.put(0, ...p, 0.13 * k * (0.5 + f * 0.5), 8 * f, 5.4 * f, 2 * f, 0); } for (const e of [-1, 1]) { const p = add(add(h.p, R, e * 0.42), [0, 1.0, 0]); G.R.put(0, ...add(p, fwd(h.yaw), -0.9), 0.5 * k, 1.5, 1.0, 0.45, 0); }
  }
}
void scl; void clamp;
