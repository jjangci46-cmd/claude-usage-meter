// 용의 분노: 등에 돋는 불꽃 날개. 손가락뼈 다섯과 그 사이의 불꽃 막을 띠로 그린다
import { G } from './game.js'; import { sin, cos, clamp, damp, lerp, add, sub, scl, norm, cross, rnd, PI, min, max } from './math.js';
const F = [[1.62, 1.22], [1.92, 0.46], [1.72, -0.36], [1.12, -0.98], [0.20, -0.86]], W = [0.58, 0.62], N = 9; // 손가락 끝과 손목 (바깥, 위)
export class Wings {
  constructor() { this.o = 0; this.v = 0; this.t = 0; }
  update(h, on, dt) {
    this.t += dt; const T = on ? (h.st === 'dodge' ? 0.55 : h.st === 'atk' || h.st === 'air' ? 1.08 : 0.94) : 0, a = (T - this.o) * (on ? 190 : 120) - this.v * (on ? 15 : 20); this.v += a * dt; this.o = max(0, this.o + this.v * dt); if (this.o < 0.02 && !on) return; const w = h.air ? 15 : h.spd > 6 ? 9 : 5.2; this.ph = (this.ph ?? 0) + dt * w;
    const amp = (h.air ? 0.55 : 0.24) * this.o, y = h.yaw, O = [cos(y), 0, -sin(y)], K = [-sin(y), 0, -cos(y)], c = h.point('chest', [0, 0.10, -0.12]), S = this.o * (this.big ?? 0.80), eye = G.cam.eye, R = G.R, A = (h.aimA > 0.3 ? 0.2 : 0.62) * clamp(this.o * 1.4) * (G.cam.mode === 'free' ? clamp((G.cam.cd - 1.2) / 2.4, 0.12, 1) : 1), col = [5.6, 1.9, 0.42];
    for (const s of [1, -1]) {
      const at = (x, u) => { const r = Math.hypot(x, u) / 2, th = 0.10 + amp * sin(this.ph - r * 1.5) + (h.air ? 0.15 : 0), X = x * cos(th) - u * sin(th) * 0.9, U = x * sin(th) + u * cos(th); return add(add(add(c, O, s * (0.07 + X * S)), [0, U * S, 0]), K, (0.30 * X + 0.22 * r * r * (1 + 0.6 * cos(this.ph - r * 1.5))) * S); };
      const wr = f => { const L = []; for (let i = 0; i <= N; i++) { const t = i / N, q = f(t); L.push(at(q[0], q[1])); } return L; }, arm = wr(t => [W[0] * t, W[1] * t + 0.10 * sin(t * PI)]), fin = F.map((e, i) => wr(t => i < 4 ? [lerp(W[0], e[0], t), lerp(W[1], e[1], t) + 0.16 * sin(t * PI) * (1 - i * 0.2)] : [e[0] * t, e[1] * t]));
      for (let i = 0; i < 4; i++) { const P = fin[i], Q = i < 3 ? fin[i + 1] : null, L = []; if (Q) for (let j = 0; j <= N; j++) L.push([P[j], Q[j]]); else for (let j = 0; j <= N; j++) L.push([add(scl(arm[Math.min(N, j * 2)], j * 2 <= N ? 1 : 0), scl(fin[3][Math.max(0, j * 2 - N)], j * 2 <= N ? 0 : 1)), fin[4][j]]); R.ribbon(L, col, 10 + A); }
      const spar = (P, w0, w1, k) => { const L = []; for (let j = 0; j <= N; j++) { const d = sub(P[min(N, j + 1)], P[max(0, j - 1)]), q = norm(cross(d, sub(eye, P[j]))), z = lerp(w0, w1, j / N) * S; L.push([add(P[j], q, z), add(P[j], q, -z)]); } R.ribbon(L, [7 * k, 3.4 * k, 1.1 * k], -A); };
      spar(arm, 0.055, 0.045, 1); fin.forEach((P, i) => i < 4 && spar(P, 0.040, 0.006, 0.8)); if (Math.random() < 0.5 * R.q.part) { const p = fin[(Math.random() * 4) | 0][N - ((Math.random() * 3) | 0)]; G.fx.ember(p, 1, { v: 0.5, s: 0.03, l: 0.8 }); }
    }
    G.fx.light(add(c, K, 0.5), 16 * this.o, [1, 0.5, 0.18], 7);
  }
}
