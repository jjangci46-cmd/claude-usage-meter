// 검의 기술: 강공격을 끝까지 모아 풀면 쥔 검마다 다른 힘이 터진다
import { G, hitstop, slowmo } from './game.js'; import { Snd } from './sound.js'; import { add, sub, scl, fwd, norm, d2, yawTo, qyaw, sin, cos, min, max, clamp, rnd, TAU, PI, wrap, abs } from './math.js';
const near = (p, r, n = 9) => G.foes.filter(f => !f.dead && !f.hide && (f.giant || d2(f.p, p) - f.r < r)).sort((a, b) => d2(a.p, p) - d2(b.p, p)).slice(0, n), up = (p, y) => [p[0], G.W.y(p[0], p[2]) + y, p[2]];
const hit = (h, f, A, k = 1, from) => { if (f.giant) { const s = f.near(h.p, 5, h.yaw, 2); if (s) h.land(f, s, { A, k, from: h.p }); } else h.land(f, null, { A, k, from: from ?? h.p }); };
// 일정한 틈을 두고 이어지는 일
const seq = (n, gap, fn, first = 0) => { let t = -first, i = 0; G.things.push({ update(dt) { t += dt; while (i < n && t >= i * gap) fn(i++); if (i >= n) this.dead = true; } }); };
const ice = (p, hgt) => G.things.push({ t: 0, r: rnd(TAU), update(dt) { this.t += dt; if (this.t > 1.3) this.dead = true; }, draw(put) { const u = this.t < 0.08 ? this.t / 0.08 : this.t > 0.95 ? max(0, 1 - (this.t - 0.95) / 0.35) : 1; for (const [a, k] of [[0, 1], [2.2, 0.66], [4.3, 0.6]]) put(G.inst.spike, [p[0] + sin(a + this.r) * 0.28 * (k < 1), p[1] - (1 - u) * hgt * 1.1, p[2] + cos(a + this.r) * 0.28 * (k < 1)], hgt * k, qyaw(this.r + a), 0, [0.10, 0.42, 0.62]); } });
const ARTS0 = {
  // 앞을 꿰뚫는 큰 빛줄기
  knight(h) { G.waves.push({ p: add(add(h.p, fwd(h.yaw), 1), [0, 1.1, 0]), y: h.yaw, v: 26, t: 0, hit: new Set(), c: [4.0, 4.4, 5.0], r: 2.3, tilt: 0.1 }); Snd.sfx('wave', 1, 1.2); },
  // 바닥이 갈라지며 달려간다
  black(h) { const y = h.yaw, p0 = [...h.p]; seq(6, 0.07, i => { const p = up(add(p0, fwd(y), 1.6 + i * 1.5), 0.05); if (!G.W.free(p[0], p[2], 0)) return; G.fx.crack(p, 2.2, 3); G.fx.puff(p, 7, { v: 3, s: 0.3, s1: 1.4 }); G.fx.spark(p, 14, [0, 1, 0], { v: 9 }); G.fx.ring(p, 2.2, [4, 1.2, 0.5], 0.3); G.fx.shake(0.4); Snd.at('stomp', p, 1.2, 0.8); for (const f of near(p, 1.7)) if (!f.giant || i === 1) hit(h, f, { d: 26, po: 40, k: 3, s: 0.04, re: 'up', big: 1, brk: 1, dir: [0, 1] }, 1, p); }); },
  // 종이 세 번 퍼지고 모두 멈춘다
  bell(h) { const p = [...h.p]; seq(3, 0.22, i => { Snd.sfx('bell', 1.25 - i * 0.12, 1.1); const r = 4 + i * 2.4; G.fx.ring(p, r * 1.1, [5, 4, 1.6], 0.55); G.fx.light(add(p, [0, 1.4, 0]), 40, [1, 0.8, 0.4], 10); G.fx.shake(0.25); for (const f of near(p, r)) { hit(h, f, { d: 9, po: 26, k: 2, s: 0, re: 'stag', brk: 1, dir: [1, 0] }, 1, p); f.stun?.(1.6); } for (const s of G.shots) if (d2(s.p, p) < r) s.dead = true; }); },
  // 위에서 빛이 차례로 떨어진다
  storm(h) { const p = add(h.p, fwd(h.yaw), 3), L = near(p, 9, 5); for (let i = L.length; i < 4; i++) L.push(null); G.R.flash?.(0.3); seq(L.length, 0.10, i => { const f = L[i], q = f && !f.dead ? (f.giant ? f.near(h.p, 6, h.yaw, 3.2)?.p ?? add(p, [0, 0, 0]) : f.p) : add(p, [rnd(-4, 4), 0, rnd(-4, 4)]), g = up(q, 0.1); for (let k = 0; k < 3; k++) G.fx.bolt(add(g, [rnd(-1.5, 1.5), 13, rnd(-1.5, 1.5)]), g, [7, 1.2, 1.0]); G.fx.flash(add(g, [0, 0.6, 0]), 2.4, [9, 2.2, 1.6], 0.14); G.fx.light(add(g, [0, 1.5, 0]), 90, [1, 0.35, 0.3], 10); G.fx.ring(g, 2.6, [6, 1.0, 0.8], 0.35); G.fx.spark(g, 18, [0, 1, 0], { v: 9, c: [8, 1.6, 1.2] }); G.fx.shake(0.35); Snd.at('zap', g, 1, 1.4); for (const e of near(g, 1.6)) if (!e.giant || e === f) hit(h, e, { d: 24, po: 18, k: 2, s: 0.03, re: 'stag', big: 1, brk: 1, dir: [0, -1] }, 1, g); }); },
};
// 칼 네 쌍이 저마다 다른 힘을 쓴다
export const ARTS = { steel: ARTS0.knight, fang: ARTS0.black, knight: ARTS0.bell, oni: ARTS0.storm };
export const NAME = { steel: '꿰뚫는 이', fang: '땅 물어뜯기', knight: '진혼의 종', oni: '도깨비불 비' }, TEXT = { steel: '큰 칼자국이 줄지어 선 적을 꿰뚫는다', fang: '바닥이 갈라지며 앞의 적을 모두 띄운다', knight: '종이 세 번 울려 둘레를 멈춰 세운다', oni: '붉은 불이 여러 적에게 차례로 떨어진다' };
void slowmo; void PI; void wrap; void abs; void min; void yawTo;
