// 무대: 걸을 수 있는 땅, 높이, 빛, 불
import { clamp, lerp, sin, PI, floor, max, min, hypot, sub, len, rnd } from './math.js';
export class World {
  constructor(p) {
    const m = (this.m = p.meta); this.nav = { ...m.nav, d: p.a.nav }; this.cam = { ...m.cam, d: p.a.cam }; this.fires = m.fires ?? []; this.hg = m.hgt ? { ...m.hgt, d: p.a.hgt } : null; this.gap = m.gap; this.walls = []; const s = p.a.probe, n = s.length / 4; this.pr = new Float32Array(n * 3); for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) this.pr[i * 3 + j] = (s[i * 4 + j] / 255) ** 2 * (s[i * 4 + 3] / 255) * 8;
  }
  static at(g, x, z) { const u = (x - g.x) / g.c - 0.5, v = (z - g.z) / g.c - 0.5, i = clamp(floor(u), 0, g.w - 2), j = clamp(floor(v), 0, g.h - 2), a = clamp(u - i), b = clamp(v - j), k = j * g.w + i, d = g.d; return ((lerp(lerp(d[k], d[k + 1], a), lerp(d[k + g.w], d[k + g.w + 1], a), b) - 128) / 127) * 4; }
  wallAt(x, z) { let d = World.at(this.nav, x, z); for (const w of this.walls) if (w.on) d = min(d, w.f(x, z)); return d; }
  // 벽에서 밀어낸다
  push(p, r) { for (let k = 0; k < 3; k++) { const d = this.wallAt(p[0], p[2]); if (d >= r) return k > 0; const e = 0.2, gx = this.wallAt(p[0] + e, p[2]) - this.wallAt(p[0] - e, p[2]), gz = this.wallAt(p[0], p[2] + e) - this.wallAt(p[0], p[2] - e), l = hypot(gx, gz) || 1; p[0] += (gx / l) * (r - d); p[2] += (gz / l) * (r - d); } return true; }
  y(x, z) { const g = this.hg; if (!g) return (z > 105 && z < 143 ? 1.5 * sin(PI * clamp((z - 106) / 36)) : 0) + 0.03; const u = clamp((x - g.x) / g.c, 0, g.w - 1.001), v = clamp((z - g.z) / g.c, 0, g.h - 1.001), i = floor(u), j = floor(v), a = u - i, b = v - j, k = j * g.w + i, d = g.d; return lerp(lerp(d[k], d[k + 1], a), lerp(d[k + g.w], d[k + g.w + 1], a), b) / 100 + 0.03; }
  free(x, z, r = 0.5) { return this.wallAt(x, z) > r; }
  clear(a, b) { const n = Math.ceil(hypot(b[0] - a[0], b[2] - a[2]) / 0.6); for (let i = 1; i < n; i++) { const t = i / n; if (World.at(this.cam, lerp(a[0], b[0], t), lerp(a[2], b[2], t)) < 0) return false; } return true; }
  // 카메라가 벽에 부딪히는 거리
  cast(a, d, L) { let t = 0.4; while (t < L) { const x = a[0] + d[0] * t, z = a[2] + d[2] * t, y = a[1] + d[1] * t, w = World.at(this.cam, x, z); if (w < 0.28 && y < this.y(x, z) + 9) return max(0.5, t - 0.15); if (y < this.y(x, z) + 0.25) return max(0.5, t - 0.1); t += max(0.12, min(w * 0.7, 0.5)); } return L; }
  // 그 자리의 빛: 위에서 오는 빛, 아래에서 튀는 빛
  light(x, z, out, o) { const g = this.m.probe, u = clamp((x - g.x) / g.c, 0, g.w - 1.001), v = clamp((z - g.z) / g.c, 0, g.h - 1.001), i = floor(u), j = floor(v), a = u - i, b = v - j, P = this.pr; for (let s = 0; s < 2; s++) for (let c = 0; c < 3; c++) { const q = (J, I) => P[((J * g.w + I) * 2 + s) * 3 + c]; out[o + s * 4 + c] = lerp(lerp(q(j, i), q(j, i + 1), a), lerp(q(j + 1, i), q(j + 1, i + 1), a), b); } }
}
