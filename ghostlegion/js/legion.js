// 고스트: 쓰러뜨린 적의 이름을 명부에 적으면 고스트가 된다. 부르면 땅에서 일어나 싸우고, 쓰러져도 잠시 뒤 다시 일어난다
import { Mate } from './mate.js'; import { G, slowmo } from './game.js'; import { Snd } from './sound.js'; import * as Sys from './sys.js'; import { crewMax, ghostK } from './items.js'; import { add, fwd, d2, rnd, sin, cos, min, max, PI, TAU, clamp, yawTo, damp } from './math.js';
const GLOW = [0.62, 0.78, 0.86], C1 = [2.6, 3.4, 3.9], C2 = [1.0, 1.4, 1.7];
// 종류마다 [모형, 크기, 체력, 피해, 칼 길이, 이름]
export const TYPE = { ghoul: ['ghoul', 0.98, 150, 17, 0.62, '구울'], spit: ['ghoul', 0.98, 130, 16, 0.62, '구울'], bone: ['boneman', 1.02, 230, 24, 1.02, '해골 병사'], bonemage: ['boneman', 1.02, 180, 22, 1.02, '해골 주술사'], boneking: ['boneman', 1.16, 380, 36, 1.1, '해골 대장'], dokk: ['dokk', 1.18, 420, 40, 0.95, '도깨비'], dokkmage: ['dokk', 1.10, 340, 34, 0.95, '도깨비'], headless: ['headless', 1.14, 1500, 90, 1.7, '칼렌'], jeok: ['jeok', 1.55, 1900, 115, 1.45, '적귀'] };
// 땅이 갈라지며 흰 불기둥이 솟는다
export function burst(p, k = 1, c = C1) { let t = 0; const s = rnd(9); G.things.push({ update(dt) { t += dt; if (t > 0.9) this.dead = true; if (t < 0.4 && Math.random() < 0.22) G.fx.puff(p, 1, { s: 0.25 * k, s1: 0.9 * k, l: 0.5, v: 0.5, up: 2.2, c: [0.012, 0.013, 0.016], a: 0.5 }); }, draw() { const u = clamp(t / 0.10) * clamp((0.9 - t) / 0.55); for (let i = 0; i < 5; i++) { const a = s + (i / 5) * TAU + t * 2, r = 0.42 * k, x = p[0] + sin(a) * r, z = p[2] + cos(a) * r, h = (1.3 + 0.7 * sin(s + i * 2.1)) * k * u; G.R.put(3, x, p[1] + h, z, 0.55 * k, c[0] * u, c[1] * u, c[2] * u, 0.1, 0, h, 0, 0, 0, (i * 0.37 + s) % 1); } G.R.put(4, p[0], p[1] + 0.06, p[2], (0.5 + t * 1.6) * k, c[0] * u, c[1] * u, c[2] * u, 0, 0, 0, 0, 0, 1); } }); G.fx.light(add(p, [0, 1, 0]), 22, [0.75, 0.9, 1], 6); }
export const door = (p, y, k) => burst(p, k);
export class Ghost extends Mate {
  constructor(c, p, yaw) { const T = TYPE[c.k], lv = G.inv.lv, g = ghostK(), big = c.k === 'dokk' || c.k === 'jeok' || c.k === 'dokkmage'; super(T[0], p, yaw, c.n, { k: T[1], hp: T[2] * (1 + 0.17 * (lv - 1)) * g, d: T[3] * (1 + 0.12 * (lv - 1)) * g, blade: T[4], slot: slot(G.mates.length), atk: big ? ['f_chop', 'f_slash'] : c.k === 'headless' ? ['g1', 'g2', 'g3'] : ['f_chop', 'f_slash', 'f_combo', 'f_lunge'] }); this.c = c; this.shade = GLOW; this.boss = c.boss; this.r = 0.42 * T[1]; if (!c.boss) this.tagE.classList.add('mini'); }
  // 카메라를 가로막으면 흐려진다
  update(dt) { super.update(dt); { const e = G.cam.eye, d = Math.hypot(e[0] - this.p[0], e[2] - this.p[2]); this.near = damp(this.near ?? 0, G.cut ? 0 : max(clamp((3.3 * this.k - d) / 1.1) * 0.8, veil(this, e)), 10, dt); } if (!this.dead && !(this.near > 0.3)) this.kind === 'headless' ? flame(this) : this.eyes(); if (!this.dead && Math.random() < 0.05 * G.R.q.part) G.fx.puff(this.p, 1, { s: 0.25, s1: 0.9, l: 0.8, v: 0.3, up: 0.9, c: [0.010, 0.011, 0.014], a: 0.35 }); if (this.off2) { this.gone = min(1, this.gone + dt * 2.6); if (this.gone >= 1) { this.off(); G.npcs = G.npcs.filter(n => n !== this); G.mates = G.mates.filter(n => n !== this); } } }
  tag() { if (this.c.boss || this.hp < this.max * 0.98) super.tag(); else if (this.sh !== 0) { this.sh = 0; this.tagE.style.opacity = 0; } }
  fall() { super.fall(); this.c.back = G.time + (this.c.boss ? 12 : 7); G.fx.ember(this.chest(), 24, { c: C1, v: 2 }); Snd.at('stone', this.p, 1.6, 0.6); }
}
// 목 없는 기사의 목에서 타는 흰 불
export function flame(f) { if (f.gone > 0.5 || f.hide) return; const p = f.at('neck'), k = f.k; for (let i = 0; i < 3; i++) { const a = i * 2.1, h = (0.62 + 0.14 * sin(G.time * 7 + i * 2)) * k; G.R.put(3, p[0] + sin(a) * 0.05 * k, p[1] + 0.02 + h, p[2] + cos(a) * 0.05 * k, 0.30 * k, 1.15, 1.45, 1.65, 0.15, 0, h * 0.95, 0, 0, 0, (i * 0.37 + (f.sdd ??= rnd(1))) % 1); } G.R.put(0, p[0], p[1] + 0.25 * k, p[2], 0.5 * k, 0.28, 0.38, 0.45, 0); }
const slot = i => { const r = 2.0 + 1.3 * Math.floor(i / 6), a = PI + ((i % 6) - 2.5) * 0.46; return [sin(a) * r * 1.25, cos(a) * r]; };
// 카메라와 도운 사이에 끼어 있으면 가리는 만큼 흐려진다
const veil = (m, e) => { const h = G.hero.p, x = h[0] - e[0], z = h[2] - e[2], L = x * x + z * z || 1, t = ((m.p[0] - e[0]) * x + (m.p[2] - e[2]) * z) / L; if (t < 0 || t > 0.93) return 0; const q = Math.abs((m.p[0] - e[0]) * z - (m.p[2] - e[2]) * x) / Math.sqrt(L); return clamp((0.85 * m.k - q) / 0.35) * 0.72; };
export const out = () => G.mates.filter(m => m.c);
const spot = i => { const h = G.hero, s = slot(i), y = h.yaw; for (let k = 1; k > 0.15; k -= 0.2) { const x = h.p[0] + (cos(y) * s[0] + sin(y) * s[1]) * k, z = h.p[2] + (-sin(y) * s[0] + cos(y) * s[1]) * k; if (G.W.free(x, z, 0.5)) return [x, G.W.y(x, z), z]; } return [...h.p]; };
export function raise(c, i, wait = 0) { const p = spot(i), m = new Ghost(c, p, G.hero.yaw); m.gone = 1; G.mates.push(m); G.npcs.push(m); let t = -wait, b = 0; G.things.push({ update(dt) { t += dt; if (t < 0) { m.gone = 1; return; } if (!b) { b = 1; burst(p, m.k); Snd.at('stone', p, 0.8, 0.5); } m.gone = clamp(1 - (t - 0.18) / 0.55); if (t > 0.8) { m.gone = 0; this.dead = true; } } }); return m; }
export const limit = () => ({ low: 10, mid: 18, high: 28 }[G.R.qname] ?? 14);
// G: 모두 일으키거나 거둔다
export function call(quiet) {
  const v = G.inv; if (!v.auth) return; if (!v.crew.length) { G.ui.toast('적힌 이름이 없다. 쓰러진 적 곁에서 F 를 누른다'); return; } const L = out(); if (L.length) { L.forEach(m => { m.off2 = true; m.dead = true; G.mates = G.mates.filter(q => q !== m); burst(m.p, m.k * 0.7, C2); }); G.onDuty = false; Snd.sfx('claw', 0.7, 0.7); return; }
  G.onDuty = true; const A = [...v.crew].sort((a, b) => (b.boss ? 9 : 0) - (a.boss ? 9 : 0) || TYPE[b.k][3] - TYPE[a.k][3]).slice(0, limit()); A.forEach((c, i) => { c.back = 0; raise(c, i, quiet ? 0 : 0.05 * i); }); if (!quiet) { const h = G.hero; G.ui.skillName('일으킨다'); Snd.sfx('horn', 0.7, 0.8); Snd.sfx('stomp', 0.7, 1); Snd.sfx('memory', 0.6, 1); G.fx.ring(h.p, 9, C1, 0.8); G.fx.ring(h.p, 5, C2, 0.6); G.fx.crack(h.p, 3, 4); G.fx.shake(0.55); G.post.rad = 0.8; if (A.length > 3) slowmo(0.4, 0.7); if (h.st === 'free') h.wave(); }
}
// 이름을 적을 수 있는 자리: 쓰러진 적이 아직 남아 있을 때
export const near = () => (G.inv.auth ? G.foes.filter(f => f.dead && !f.took && TYPE[f.type] && !f.air && f.goneT > 0.4 && d2(f.p, G.hero.p) < 6) : []);
export function take() {
  const L = near(), v = G.inv, h = G.hero; if (!L.length) { G.ui.toast('적을 이름이 곁에 없다'); return false; } h.wave(); Snd.sfx('memory', 0.7, 1); Snd.sfx('ok', 0.6, 0.8); G.fx.ring(h.p, 6, C2, 0.5); for (const f of L) { f.took = true; const T = TYPE[f.type], c = { k: f.type, n: f.boss ? f.nm ?? T[5] : T[5], boss: !!f.boss }; bind(f); if (v.crew.length < crewMax() || c.boss) v.crew.push(c); else { const i = v.crew.reduce((b, q, j) => (!q.boss && (b < 0 || TYPE[q.k][3] < TYPE[v.crew[b].k][3]) ? j : b), -1); if (i >= 0 && TYPE[v.crew[i].k][3] < T[3]) v.crew[i] = c; else { v.soul += 12; continue; } }
    if (G.onDuty !== false && out().length < limit()) { G.onDuty = true; const at = [...f.p]; let t = 0; G.things.push({ update(dt) { t += dt; if (t > 0.75) { this.dead = true; if (v.crew.includes(c) && G.onDuty) { const m = raise(c, out().length); if (G.W.free(at[0], at[2], 0.4)) m.p = [at[0], G.W.y(at[0], at[2]), at[2]]; } } } }); } }
  Sys.board([`이름 ${L.length}개를 적었다`, `고스트 ${v.crew.length} / ${crewMax()}`], { t: 1.6 }); G.ui.skillName('내 것이 되어라'); G.saveGame?.(); return true;
}
// 몸이 검게 타 사라지고, 흰 불만 남는다
export function bind(f) { const p = [...f.p]; burst(p, f.k, C2); let t = 0; f.shade = GLOW; G.things.push({ update(dt) { t += dt; f.goneT = 0; f.gone = clamp(t / 0.6); if (Math.random() < 0.8) G.fx.ember(add(p, [rnd(-0.5, 0.5), rnd(0.1, 0.8), rnd(-0.5, 0.5)]), 2, { c: C1, v: 0.5, up: 3.4 }); if (t > 0.65) { this.dead = true; f.gone = 1; f.goneT = 99; } } }); }
// 쓰러진 고스트는 시간이 지나면 마력을 조금 쓰고 다시 일어난다
export function tick() { const v = G.inv, h = G.hero; if (!v?.auth || G.mode !== 'play' || G.cut || h.dead) return; if (G.onDuty) for (const c of v.crew) if (c.back && G.time > c.back && h.mp > 5 && out().length < limit()) { c.back = 0; h.mp -= 4; raise(c, out().length); }
  for (const f of G.foes) if (f.dead && !f.took && TYPE[f.type] && f.goneT > 0.4) { const d = d2(f.p, h.p); if (d < 18) { const y = f.p[1] + 0.5, k = d < 6 ? 1 : 0.5; G.R.put(3, f.p[0], y + 0.5 * k, f.p[2], 0.34, C1[0] * k, C1[1] * k, C1[2] * k, 0.1, 0, 0.62 * k, 0, 0, 0, (f.p[0] * 3.1 + 9) % 1); G.R.put(0, f.p[0], y, f.p[2], 0.6 * k, 0.5, 0.7, 0.8, 0); } } }
export const reset = () => { G.onDuty = undefined; };
void fwd; void yawTo; void TAU;
