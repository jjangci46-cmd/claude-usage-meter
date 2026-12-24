// 승객: 쓰러뜨린 적을 막차에 태운다. 부르면 내려서 함께 싸우고, 쓰러져도 잠시 뒤 다시 내린다
import { Mate } from './mate.js'; import { G, hitstop } from './game.js'; import { Snd } from './sound.js'; import * as Sys from './sys.js'; import { crewMax } from './items.js'; import { add, fwd, d2, rnd, sin, cos, min, max, PI, TAU, clamp, pick, yawTo, damp } from './math.js';
const GLOW = [0.95, 0.56, 0.16];
// 종류마다 [모형, 크기, 체력, 피해, 칼 길이, 이름]
export const TYPE = { rat: ['rat', 0.88, 90, 10, 0.6, '굴쥐'], bat: ['rat', 0.88, 80, 10, 0.6, '굴쥐'], usher: ['usher', 1, 150, 14, 0.95, '승무원 인형'], lampman: ['usher', 1, 120, 13, 0.95, '등불 승무원'], chief: ['usher', 1.12, 240, 20, 1.05, '객실장'], mole: ['mole', 1.14, 260, 22, 1.1, '두더지 광부'], digger: ['mole', 1.14, 220, 20, 1.1, '두더지 광부'], punch: ['punch', 1.06, 700, 40, 1.35, '검표원'], iron: ['iron', 1.5, 900, 52, 1.5, '무쇠코'] };
// 열차 문: 빛나는 네모 문이 열렸다 닫힌다
export function door(p, yaw, k = 1, c = GLOW) { let t = 0; const w = 0.62 * k, h = 2.15 * k, R = [cos(yaw), 0, -sin(yaw)]; G.things.push({ update(dt) { t += dt; if (t > 0.95) this.dead = true; }, draw() { const u = clamp(t / 0.16) * clamp((0.95 - t) / 0.3), a = w * u, L = (x0, x1, y0, y1, col, al) => G.R.ribbon([[add(add(p, R, x0), [0, y0, 0]), add(add(p, R, x1), [0, y0, 0])], [add(add(p, R, x0), [0, y1, 0]), add(add(p, R, x1), [0, y1, 0])]], col, al, 0.0, 0.2); L(-a, a, 0.02, h, [c[0] * 2.2, c[1] * 2.2, c[2] * 2.2], 0.55 * u); L(-a - 0.05, -a, 0, h, [6, 4, 1.6], u); L(a, a + 0.05, 0, h, [6, 4, 1.6], u); } }); G.fx.light(add(p, [0, 1.2, 0]), 26, [1, 0.72, 0.36], 6); }
export class Rider extends Mate {
  constructor(c, p, yaw) { const T = TYPE[c.k], lv = c.lv; super(T[0], p, yaw, c.n, { k: T[1], hp: T[2] * (1 + 0.16 * (lv - 1)), d: T[3] * (1 + 0.10 * (lv - 1)), blade: T[4], slot: slot(G.mates.length), atk: c.k === 'mole' || c.k === 'iron' || c.k === 'digger' ? ['f_chop', 'f_slash'] : ['f_chop', 'f_slash', 'f_combo', 'f_lunge'] }); this.c = c; this.shade = GLOW; this.boss = c.boss; this.r = 0.42 * T[1]; if (!c.boss) this.tagE.classList.add('mini'); }
  // 카메라를 가로막으면 흐려진다
  update(dt) { super.update(dt); { const e = G.cam.eye, d = Math.hypot(e[0] - this.p[0], e[2] - this.p[2]); this.near = damp(this.near ?? 0, G.cut ? 0 : max(clamp((3.3 * this.k - d) / 1.1) * 0.8, veil(this, e)), 10, dt); } if (!this.dead && !(this.near > 0.3)) this.eyes(); if (this.off2) { this.gone = min(1, this.gone + dt * 2.6); if (this.gone >= 1) { this.off(); G.npcs = G.npcs.filter(n => n !== this); G.mates = G.mates.filter(n => n !== this); } } }
  tag() { if (this.c.boss || this.hp < this.max * 0.98) super.tag(); else if (this.sh !== 0) { this.sh = 0; this.tagE.style.opacity = 0; } }
  fall() { super.fall(); this.c.back = G.time + (this.c.boss ? 14 : 9); G.fx.ember(this.chest(), 24, { c: [5, 3, 0.9], v: 2 }); Snd.at('stone', this.p, 1.6, 0.6); }
}
// 카메라와 새벽 사이에 끼어 있으면 가리는 만큼 흐려진다
const veil = (m, e) => { const h = G.hero.p, x = h[0] - e[0], z = h[2] - e[2], L = x * x + z * z || 1, t = ((m.p[0] - e[0]) * x + (m.p[2] - e[2]) * z) / L; if (t < 0 || t > 0.93) return 0; const q = Math.abs((m.p[0] - e[0]) * z - (m.p[2] - e[2]) * x) / Math.sqrt(L); return clamp((0.85 * m.k - q) / 0.35) * 0.72; };
const slot = i => { const r = 1.9 + 1.25 * Math.floor(i / 5), a = PI + ((i % 5) - 2) * 0.52; return [sin(a) * r * 1.15, cos(a) * r]; };
export const out = () => G.mates.filter(m => m.c);
const spot = i => { const h = G.hero, s = slot(i), y = h.yaw; for (let k = 1; k > 0.15; k -= 0.2) { const x = h.p[0] + (cos(y) * s[0] + sin(y) * s[1]) * k, z = h.p[2] + (-sin(y) * s[0] + cos(y) * s[1]) * k; if (G.W.free(x, z, 0.5)) return [x, G.W.y(x, z), z]; } return [...h.p]; };
export function board1(c, i) { const p = spot(i), m = new Rider(c, p, G.hero.yaw); m.gone = 1; G.mates.push(m); G.npcs.push(m); door(p, G.hero.yaw, m.k); let t = 0; G.things.push({ update(dt) { t += dt; m.gone = clamp(1 - (t - 0.12) / 0.4); if (t > 0.6) { m.gone = 0; this.dead = true; } } }); return m; }
export const limit = () => ({ low: 9, mid: 14, high: 20 }[G.R.qname] ?? 12);
// G: 모두 내리게 하거나 다시 태운다
export function call(quiet) {
  const v = G.inv; if (!v.auth) return; if (!v.crew.length) { G.ui.toast('탄 승객이 없다. 쓰러진 적 곁에서 F 를 누른다'); return; } const L = out(); if (L.length) { L.forEach(m => { m.off2 = true; m.dead = true; G.mates = G.mates.filter(q => q !== m); }); G.onDuty = false; Snd.sfx('ok', 0.7, 0.7); return; }
  G.onDuty = true; const A = [...v.crew].sort((a, b) => (b.boss ? 9 : 0) + b.lv - (a.boss ? 9 : 0) - a.lv).slice(0, limit()); A.forEach((c, i) => { c.back = 0; board1(c, i); }); if (!quiet) { const h = G.hero; G.ui.skillName('하차'); Snd.sfx('horn', 1.25, 0.9); G.fx.ring(h.p, 6, [5, 3, 1], 0.6); G.fx.shake(0.25); if (['free'].includes(h.st)) h.wave(); }
}
// 태울 수 있는 자리: 쓰러진 적이 아직 남아 있을 때
export const near = () => (G.inv.auth ? G.foes.filter(f => f.dead && !f.took && TYPE[f.type] && !f.air && f.goneT > 0.5 && d2(f.p, G.hero.p) < 4.6) : []);
export function take() {
  const L = near(), v = G.inv, h = G.hero; if (!L.length) { G.ui.toast('태울 이가 곁에 없다'); return false; } h.wave(); Snd.sfx('ok', 0.8, 1); Snd.sfx('bell', 1.5, 0.6); let n = 0; for (const f of L) { f.took = true; const T = TYPE[f.type], c = { k: f.type, n: f.boss ? f.title ?? T[5] : T[5], lv: max(1, Math.round(G.lv ?? 1)), boss: !!f.boss }; ride(f); if (v.crew.length < crewMax() || c.boss) { v.crew.push(c); n++; } else { const i = v.crew.reduce((b, q, j) => (!q.boss && (b < 0 || q.lv < v.crew[b].lv) ? j : b), -1); if (i >= 0 && v.crew[i].lv < c.lv) { v.crew[i] = c; n++; } else { v.soul += 12; } }
    if (G.onDuty && out().length < limit()) { let t = 0; G.things.push({ update(dt) { t += dt; if (t > 0.9) { this.dead = true; if (v.crew.includes(c) && G.onDuty) board1(c, out().length); } } }); } }
  Sys.board([`${L.length}명이 표를 받았다`, `승객 ${v.crew.length} / ${crewMax()}`], { t: 1.7, pitch: 1.1 }); G.ui.skillName('승차'); G.saveGame?.(); return true;
}
// 몸이 빛으로 풀려 문 안으로 들어간다
export function ride(f) { const p = [...f.p]; door(p, yawTo(p, G.hero.p), f.k); let t = 0; f.shade = GLOW; G.things.push({ update(dt) { t += dt; f.goneT = 0; f.gone = clamp(t / 0.7); if (Math.random() < 0.8) G.fx.ember(add(p, [rnd(-0.5, 0.5), rnd(0.1, 0.8), rnd(-0.5, 0.5)]), 2, { c: [5, 3, 0.9], v: 0.5, up: 3.4 }); if (t > 0.75) { this.dead = true; f.gone = 1; f.goneT = 9; } } }); }
// 쓰러진 승객은 시간이 지나면 기력을 조금 쓰고 다시 내린다
export function tick() { const v = G.inv, h = G.hero; if (!v?.auth || G.mode !== 'play' || G.cut || h.dead) return; if (G.onDuty) for (const c of v.crew) if (c.back && G.time > c.back && h.mp > 6 && out().length < limit()) { c.back = 0; h.mp -= 5; board1(c, out().length); }
  for (const f of G.foes) if (f.dead && !f.took && TYPE[f.type] && f.goneT > 0.5) { const d = d2(f.p, h.p); if (d < 16) { const y = f.p[1] + 0.95 + 0.06 * sin(G.time * 3 + f.p[0]), k = d < 4.6 ? 1 : 0.55; G.R.put(0, f.p[0], y, f.p[2], 0.42 * k, 1.6, 0.95, 0.3, 0); G.R.put(4, f.p[0], y, f.p[2], 0.15, 5 * k, 3.2 * k, 1.0 * k, 0); if (Math.random() < 0.06) G.fx.ember([f.p[0], y - 0.3, f.p[2]], 1, { c: [4, 2.4, 0.8], v: 0.3, s: 0.02 }); } } }
export const reset = () => { const on = G.onDuty; if (on && G.inv?.auth && G.inv.crew.length) { G.onDuty = false; let t = 0; G.things.push({ update(dt) { t += dt; if (t > 0.7 && !G.cut) { this.dead = true; call(true); } } }); } };
void hitstop; void fwd; void TAU; void pick;
