// 그림자 칼잡이: 연기로 사라져 땅 위를 그림자로 미끄러지다가, 등 뒤에서 나타나 찌른다. 미끄러지는 그림자를 눈으로 쫓으면 막을 수 있다
import { sin, cos, clamp, damp, lerp, d2, yawTo, add, max, min, rnd, PI, wrap, smooth } from './math.js'; import { G } from './game.js'; import { Snd } from './sound.js';
export const SHADE = { mesh: 'soldier', hp: 150, po: 74, idle: 'f_idle', run: 6.0, near: 2.6, ring: 5.2, wise: 0.3, soul: 24, atk: [['f_slash', 12, 2], ['f_combo', 10, 2], ['f_lunge', 17, 2, 'red']], blade: [0.2, 0.92], fast: 1.08, shade: 1 };
const INK = [0.055, 0.02, 0.10], GLOW = [2.6, 0.5, 4.6];
const smoke = (p, n, v = 1.4) => G.fx.puff(p, n, { s: 0.3, s1: 1.3, v, up: 0.8, l: 0.8, a: 0.75, c: INK });
let told = false;
// 나타날 자리: 렌의 등 뒤, 벽이 아니고 서로 보이는 곳
function spot(f) { const H = G.hero, y0 = H.vyaw !== undefined && H.spd > 2 ? H.vyaw : H.yaw; for (let i = 0; i < 14; i++) { const a = y0 + PI + (i % 2 ? 1 : -1) * i * 0.24, r = 2.5 + (i > 8 ? 0.6 : 0), p = [H.p[0] + sin(a) * r, 0, H.p[2] + cos(a) * r]; if (G.W.free(p[0], p[2], 0.55) && G.W.clear(H.p, p)) { p[1] = G.W.y(p[0], p[2]); return p; } } return null; }
export function vanish(f) { f.token = true; f.lay = []; f.hipYaw = 0; f.chain = 0; f.go('vanish'); f.play('f_hop', { fade: 0.05, force: true, sp: 1.3 }); f.from = null; Snd.at('dash', f.p, 0.7, 1.2); smoke(f.chest(0.9), 10); G.fx.flash(f.chest(1), 1.3, GLOW, 0.2); if (!told && !G.cut) { told = true; G.ui.hint('그림자를 눈으로 쫓아라. 등 뒤에서 나타나 찌른다', 7); } }
export function step(f, dt) {
  const H = G.hero, fx = G.fx; if (f.dead) return false; f.edge = [0.13, 0.015, 0.25];
  if (f.st !== 'vanish') { f.hide = f.lurk = false; f.gone = damp(f.gone, f.held || f.broken ? 0 : 0.17, 6, dt); if (!f.air && Math.random() < 14 * dt) fx.puff(f.chest(rnd(0.2, 1.4)), 1, { s: 0.12, s1: 0.6, v: 0.4, up: 0.9, l: 0.7, a: 0.55, c: INK }); if (f.st === 'idle' && f.awake && !G.cut && !H.dead && f.cd <= 0 && !(f.frozen > 0) && f.ask(d2(f.p, H.p))) { if (Math.random() < 0.68) { vanish(f); return true; } f.token = true; } return false; }
  f.sT += dt; const t = f.sT; if (f.frozen > 0 || H.dead || G.cut) { f.go('idle'); f.hide = f.lurk = false; f.token = false; f.cd = 1; return false; }
  const T0 = 0.26, T1 = T0 + [0.95, 0.72, 0.58][G.diff], T2 = T1 + 0.16;
  if (t < T0) { f.gone = max(f.gone, t / T0); f.animate(dt); f.physics(dt, G.W); if (Math.random() < 0.5) smoke(f.chest(rnd(0.2, 1.5)), 1, 0.8); return true; }
  if (t < T1) { // 땅 위의 그림자
    if (!f.from) { f.from = [...f.p]; f.hide = f.lurk = true; f.w0 = Math.random() < 0.5 ? 1 : -1; } const q = spot(f); if (q) f.to2 = q; const e = f.to2 ?? f.from, u = smooth(T0, T1, t), a = f.from, dx = e[0] - a[0], dz = e[2] - a[2], b = sin(u * PI) * 0.45 * f.w0; f.p = [lerp(a[0], e[0], u) + dz * b, 0, lerp(a[2], e[2], u) - dx * b]; f.p[1] = G.W.y(f.p[0], f.p[2]); G.R.put(6, f.p[0], f.p[1] + 0.05, f.p[2], 1.05, 0, 0, 0, 0.95, 0, 0, 0, 0, 1); G.R.put(4, f.p[0], f.p[1] + 0.06, f.p[2], 0.95 + 0.1 * sin(t * 30), 1.3, 0.25, 2.3, 0, 0, 0, 0, 0, 1); if (Math.random() < 0.8) fx.puff([f.p[0], f.p[1] + 0.1, f.p[2]], 1, { s: 0.25, s1: 0.8, v: 0.5, up: 0.5, l: 0.5, a: 0.7, c: INK }); if (Math.random() < 0.4) fx.ember([f.p[0], f.p[1] + 0.15, f.p[2]], 1, { c: GLOW, v: 0.6, up: 0.8, s: 0.04 }); return true; }
  if (f.hide) { f.hide = f.lurk = false; f.yaw = yawTo(f.p, H.p); f.gone = 0.9; f.play('f_idle', { force: true, fade: 0 }); smoke(f.chest(0.8), 12, 2); fx.flash(f.chest(1.1), 1.5, GLOW, 0.2); Snd.at('dash', f.p, 1.3, 1); }
  if (t < T2) { f.gone = damp(f.gone, 0.17, 14, dt); f.yaw = yawTo(f.p, H.p); f.animate(dt); return true; }
  f.cd = 0; f.attack(d2(f.p, H.p), Math.random() < 0.6 ? 'f_lunge' : 'f_combo'); return false;
}
// 연달아 맞으면 연기로 빠져나간다. 이미 연기가 된 뒤에는 맞지 않는다
export const slip = (f, o) => f.st === 'vanish' ? f.sT > 0.1 : o.light && f.chain >= 2 && !f.broken && !f.air && !(f.frozen > 0) && Math.random() < [0.3, 0.6, 0.8][G.diff] ? (vanish(f), true) : false;
void clamp; void min; void add; void cos; void wrap;
