// 길잡이: 싸움도 없이 한참 헤매면, 잿불이 땅 위를 흘러 다음 자리까지 길을 보여 준다
import { G } from './game.js'; import { World } from './world.js'; import { sin, floor, min, max, lerp, hypot, smooth } from './math.js'; import { bark } from './tools.js'; import { Snd } from './sound.js';
const C = 1; let F = null, ft = 0, best = -1e9, stall = 0, on = 0, t = 0, path = [], pt = 0, told = null, lp = null;
// 갈 수 있는 가장 먼 앞쪽에서부터 거리를 채운다
export function fill(h) {
  const W = G.W, b = W.nav, nx = Math.ceil((b.w * b.c) / C), nz = Math.ceil((b.h * b.c) / C), D = new Float32Array(nx * nz).fill(1e9), ok = new Uint8Array(nx * nz), vis = new Uint8Array(nx * nz), id = (x, z) => floor((z - b.z) / C) * nx + floor((x - b.x) / C);
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const x = b.x + (i + 0.5) * C, z = b.z + (j + 0.5) * C; ok[j * nx + i] = World.at(b, x, z) > 0.55 && W.wallAt(x, z) > 0.4 ? 1 : 0; }
  let s = id(h.p[0], h.p[2]), top = -1, tz = -1; if (!ok[s]) { for (const d of [1, -1, nx, -nx, nx + 1, nx - 1, 1 - nx, -nx - 1]) if (ok[s + d]) { s += d; break; } } const st = [s]; vis[s] = 1; while (st.length) { const k = st.pop(), z = floor(k / nx); if (z > tz) { tz = z; top = k; } for (const d of [1, -1, nx, -nx]) { const n = k + d; if (n >= 0 && n < nx * nz && !vis[n] && ok[n]) { vis[n] = 1; st.push(n); } } }
  if (top < 0) return null; D[top] = 0; const q = [top]; for (let i = 0; i < q.length; i++) { const k = q[i]; for (const d of [1, -1, nx, -nx, nx + 1, nx - 1, 1 - nx, -nx - 1]) { const n = k + d, w = d === 1 || d === -1 || d === nx || d === -nx ? 1 : 1.41; if (n >= 0 && n < nx * nz && ok[n] && D[k] + w < D[n] - 0.01) { D[n] = D[k] + w; q.push(n); } } } return { D, nx, nz, b, id };
}
const at = p => { const k = F.id(p[0], p[2]); return F.D[k] ?? 1e9; };
function trace(h) { const L = [[h.p[0], h.p[2]]]; let k = F.id(h.p[0], h.p[2]); if (F.D[k] > 1e8) return L; for (let i = 0; i < 24 && F.D[k] > 0.5; i++) { let n = k; for (const d of [1, -1, F.nx, -F.nx, F.nx + 1, F.nx - 1, 1 - F.nx, -F.nx - 1]) if (F.D[k + d] < F.D[n]) n = k + d; if (n === k) break; k = n; L.push([F.b.x + ((k % F.nx) + 0.5) * C, F.b.z + (floor(k / F.nx) + 0.5) * C]); } for (let r = 0; r < 2; r++) for (let i = 1; i < L.length - 1; i++) L[i] = [(L[i - 1][0] + L[i][0] * 2 + L[i + 1][0]) / 4, (L[i - 1][1] + L[i][1] * 2 + L[i + 1][1]) / 4]; return L; }
export const reset = () => { F = null; best = -1e9; stall = on = 0; path = []; lp = null; };
export function tick(dt) {
  const h = G.hero; if (G.mode !== 'play' || G.cut || h.ride || h.dead || !G.run || G.run.arena || G.ch > 5) { on = max(0, on - dt * 2); return; }
  // 싸우는 동안에는 재지 않는다
  if (h.combat > 0 || G.foes.some(f => !f.dead && !f.hide && f.awake)) { stall = 0; on = max(0, on - dt * 2); return; }
  t += dt; if (t >= 1) { t -= 1; if (lp && hypot(h.p[0] - lp[0], h.p[2] - lp[1]) > 30) { best = -1e9; F = null; } if (h.p[2] > best + 4) { best = h.p[2]; stall = 0; F = null; } else stall += lp && hypot(h.p[0] - lp[0], h.p[2] - lp[1]) < 0.5 ? 0.5 : 1; lp = [h.p[0], h.p[2]]; if (stall >= 12 && (!F || ++ft > 10)) { F = fill(h); ft = 0; } if (F && stall >= 12 && told !== G.ch && at(h.p) > 6 && at(h.p) < 1e8) { told = G.ch; if (h.gun) bark('ashka', '길을 잃었나? 잿불을 따라가라.'); Snd.sfx('ember', 1, 0.8); } }
  on = stall >= 12 ? min(1, on + dt) : max(0, on - dt); if (on <= 0 || !F) return; pt -= dt; if (pt <= 0) { pt = 0.3; path = trace(h); } const n = path.length - 1; if (n < 2) return;
  for (let k = 0; k < 6; k++) { const s = (G.time * 7 + k * 4) % 24; if (s >= n) continue; const i = floor(s), u = s - i, a = path[i], b = path[i + 1], x = lerp(a[0], b[0], u), z = lerp(a[1], b[1], u), y = G.W.y(x, z) + 0.45 + 0.2 * sin(s * 1.3 + k), o = on * smooth(0.5, 4, s) * smooth(Math.min(24, n), Math.min(24, n) - 5, s); G.R.put(0, x, y, z, 0.42, 1.8 * o, 0.7 * o, 0.16 * o, 0); G.R.put(0, x, y, z, 0.12, 9 * o, 5 * o, 2 * o, 0); if (Math.random() < 0.35 * o) G.fx.ember([x, y, z], 1, { v: 0.3, s: 0.04, up: 0.3 }); }
}
