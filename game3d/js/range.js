// 겨루기 「네아의 사격장」: 네아가 지붕 너머로 던지는 통과 상자를 육십 초 동안 쏜다. 빗나가지 않고 이어 맞힐수록 점수가 커진다
import { G } from './game.js'; import { Snd } from './sound.js'; import { In } from './input.js'; import { wait, until, until2, say, bark, cut, npc, hold, back, wall, T } from './tools.js'; import { feat } from './feats.js';
import { add, sub, scl, dot, len, norm, sin, cos, sqrt, abs, min, max, rnd, pick, floor, PI, qaxis } from './math.js';
void sin; void cos;
// 표적: [모형, 크기, 반지름, 점수, 빛깔]
const KIND = { barrel: ['barrel', 1.30, 0.76, 10, [5, 3.2, 1.2]], crate: ['crate', 1.18, 0.72, 15, [5, 3.2, 1.2]], stone: ['ball', 0.80, 0.46, 30, [2.4, 4, 6]], keg: ['keg', 1.35, 0.78, 25, [8, 3, 0.8]] };
let L = [];
class Target {
  constructor(k, p, v, g = 7.5) { const K = KIND[k]; Object.assign(this, { giant: true, noMesh: true, noBlob: true, kind: 'target', type: 'target', k: 1, r: K[2], K: {}, tk: k, m: K[0], s: K[1], pts: K[3], c: K[4], p, v, g, t: 0, a: norm([rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)]), w: rnd(2, 6), awake: true }); }
  ray(o, d) { const v = sub(this.p, o), t = dot(v, d), q = len(sub(v, scl(d, t))), R = this.r * 1.18; if (t < 0 || q > R) return null; const e = t - sqrt(R * R - q * q); return { t: e, k: 1, n: 'target', p: add(o, d, e) }; }
  near() { return null; } chest() { return [...this.p]; } weak() { return [...this.p]; } at() { return [...this.p]; }
  hurt() { this.pop(); return 'miss'; } // 점수는 따로 띄운다
  pop() { if (this.dead) return; this.dead = true; this.on?.(this); const p = this.p; for (let i = 0; i < 6; i++) G.debris(p, 5, this.m === 'ball' ? 'rock' : 'plank', rnd(0.3, 0.8)); G.fx.flash(p, 1.3, this.c, 0.14); G.fx.spark(p, 16, [0, 0.4, 0], { v: 8 }); Snd.at(this.m === 'ball' ? 'stone' : 'wood', p, 1, 1.5); if (this.tk === 'keg') { G.fx.flash(p, 4.5, [10, 5, 1.6], 0.22); G.fx.ring(p, 7, [6, 2.4, 0.6], 0.4); G.fx.shake(0.3); Snd.at('boom', p, 1.1, 1.3); for (const q of L) if (q !== this && !q.dead && len(sub(q.p, p)) < 5.5) q.pop(); } }
  update(dt) { this.t += dt; this.v[1] -= this.g * dt; for (let i = 0; i < 3; i++) this.p[i] += this.v[i] * dt; if (this.p[1] < G.W.y(this.p[0], this.p[2]) + 0.3 && this.v[1] < 0) { this.dead = this.fell = true; G.fx.puff(this.p, 6, { v: 2, c: [0.8, 0.86, 0.95], a: 0.6 }); Snd.at('hit', this.p, 1, 0.5); } }
}
const toss = (k, side, z, h = rnd(5.5, 8), T0 = rnd(1.5, 2.1)) => { const g = 7.5, x0 = side * 7.4, x1 = -side * rnd(-1, 5), y0 = rnd(3.4, 5.4), vy = sqrt(max(1, 2 * g * (h - y0 + 1))); return new Target(k, [x0, y0, z], [(x1 - x0) / T0, vy * 0.86, rnd(-0.6, 0.6)], g); };
export async function play(end) {
  const h = G.hero, ui = G.ui, Z = 10; L = []; G.fade = 1; Snd.play('camp'); h.gun = true; h.hasClaw = false; h.p = [0, G.W.y(0, Z), Z]; h.yaw = h.faceTo = 0; wall((x, z) => Z + 3.4 - z, [0, -90], [0.1, -90]); const nea = npc('nea', [-2.6, 0, Z + 1.6], 0.74, 'talk', { who: 'smith' }); nea.watch = false; cut(true); hold([-0.7, 1.55, Z + 3.6], [-2.6, 1.35, Z + 1.5], 0.6); G.fadeTo = 0; ui.card('겨루기', '네아의 사격장'); await until2(1.8); await say('smith', '그 총, 성격은 나빠도 조준은 똑바르더라.'); await say('ashka', '들리거든.'); await say('smith', '육십 초. 떨어지기 전에 맞혀. 빗나가면 처음부터 다시 세는 거야.'); T.skip = false; back(0, 0.7); cut(false); ui.hint('R  누르고 있으면 겨눈다. 왼쪽 클릭으로 쏜다. 붉은 통은 둘레까지 터진다', 9);
  const box = ui.el('div', ''); box.id = 'far'; const big = ui.el('b', '', '60'), sub_ = ui.el('span', '', ''); box.append(big, sub_); document.querySelector('#far')?.remove(); document.querySelector('#hud').append(box); G.flyOff = () => box.remove(); let left = 60, go = false, score = 0, row = 0, top = 0, hit = 0, shots = 0, am = h.ammo, seen = 0; end.score = 0; const mul = () => min(5, 1 + floor(row / 5)), got = t => { hit++; row++; top = max(top, row); const n = t.pts * mul(); score += n; G.ui.num(t.p, n, row % 5 === 0 ? 'crit' : 'gun'); if (row % 10 === 0) { bark('smith', pick(['좋아, 눈이 살아 있네!', '그 총 나한테 팔 생각 없어?', '야, 통 값은 받아야겠다!', '계속해, 계속!'])); Snd.sfx('ok'); } };
  const send = t => { t.on = got; L.push(t); G.foes.push(t); };
  G.things.push({
    update(dt) { if (go) left = max(0, left - dt); if (h.ammo < am) { shots += am - h.ammo; seen = 0.12; this.h0 = this.ph ?? 0; } am = h.ammo; if (seen > 0) { seen -= dt; if (seen <= 0 && hit === this.h0) row = 0; } this.ph = hit; if (h.ammo < 2) { h.ammo = h.ammoMax; am = h.ammo; Snd.sfx('click', 1.3, 0.7); } h.hp = h.max; L = L.filter(t => !t.dead); G.foes = G.foes.filter(t => !t.dead); big.textContent = left.toFixed(left < 10 ? 1 : 0); sub_.textContent = `점수 ${score}` + (row > 1 ? `   이어 맞히기 ${row}  ×${mul()}` : ''); },
    draw(put2) { for (const t of L) { if (t.dead) continue; put2(G.inst[t.m], add(t.p, [0, -0.45 * t.s, 0]), t.s, qaxis(t.a, t.t * t.w)); G.R.put(0, ...t.p, t.r * 2.6, t.c[0] * 0.30, t.c[1] * 0.30, t.c[2] * 0.30, 0); } },
  });
  await wait(1.4); ui.card('', '시작'); Snd.sfx('horn', 1.5, 0.8); go = true; const side = () => pick([1, -1]), z = () => rnd(Z + 9, Z + 21);
  while (left > 0) {
    const t = 60 - left; if (t < 14) { send(toss(pick(['barrel', 'crate']), side(), z())); await wait(1.15); }
    else if (t < 30) { const s = side(), q = z(); send(toss('barrel', s, q)); await wait(0.25); send(toss(pick(['crate', 'keg', 'stone']), -s, q + rnd(-2, 2))); await wait(1.2); }
    else if (t < 45) { const s = side(), q = z(); for (let i = 0; i < 3; i++) { send(toss(i === 1 && Math.random() < 0.5 ? 'keg' : pick(['crate', 'stone', 'barrel']), s, q + i * 1.6, 6.5 + i * 0.6, 1.5)); await wait(0.22); } await wait(1.0); }
    else { send(toss(pick(['barrel', 'crate', 'stone', 'keg']), side(), z(), rnd(6, 9), rnd(1.2, 1.7))); await wait(0.42); }
  }
  go = false; await until(() => !L.length || abs(left) > 1); Snd.sfx('bell', 1.2, 1); await wait(0.6); end.score = score; cut(true); h.aim = false; void In; nea.yaw = 0.74; hold([-0.7, 1.55, Z + 3.6], [-2.6, 1.35, Z + 1.5], 0.6); await until2(0.5); await say('smith', score >= 1800 ? '…됐어. 내가 졌다. 그 통, 다 새것이었는데.' : score >= 900 ? '제법인데? 손이 총보다 먼저 웃네.' : '괜찮아. 통은 또 만들면 되니까.'); await say('ashka', score >= 1800 ? '당연하지. 내가 쐈는데.' : '방금 건 연습이었다. 다시 해.'); T.skip = false; G.fadeTo = 1; await wait(1.1); box.remove(); if (score >= 1500) feat('shot'); const acc = shots ? Math.round((100 * min(hit, shots)) / shots) : 0; G.sideDone(['네아의 사격장', `점수 ${score}\n맞힌 표적 ${hit}   맞힌 비율 ${acc}%   가장 길게 이어 맞히기 ${top}`]);
}
