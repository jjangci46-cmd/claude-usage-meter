// 끝없는 다리: 무너지는 다리 위를 어디까지 달리는가. 갈수록 빨라지고, 불씨를 이어서 모으면 점수가 불어난다
import { G } from './game.js'; import { Snd } from './sound.js'; import { cut, wait, until, bark, narr, shot, until2, T } from './tools.js'; import { mount, riders, block } from './ch3.js'; import { HALF } from './ride.js'; import { feat } from './feats.js';
import { add, sin, cos, abs, min, max, rnd, pick, floor, clamp, lerp } from './math.js';
const ways = {
  // 이름: [가장 이른 거리, 무게, 하는 일]
  pair: [0, 3, async () => { riders([['soldier', pick([1, -1])], ...(G.run.wave > 1 ? [['soldier', pick([1, -1]), -32]] : [])]); await wait(1.6); }],
  zig: [120, 3, async (R, s) => { let e = pick([1, -1]); for (let i = 0; i < 2 + min(3, s); i++) { block(e * 2.4, 58, 2.2); e *= -1; await wait(gap(1.25)); } }],
  fence: [200, 2.4, async R => { block(0, 62, 4.6); embers(R, 0, 56, 7, i => 0.6 + 2.2 * sin((i / 6) * Math.PI)); await wait(gap(1.5)); }],
  line: [0, 2, async R => { const a = rnd(-3, 3), b = rnd(-3.6, 3.6); embers(R, a, 48, 10, null, i => lerp(a, b, i / 9)); await wait(gap(1.2)); }],
  snake: [300, 2, async R => { const f = rnd(6); embers(R, 0, 48, 16, null, i => 3.4 * sin(i * 0.55 + f)); block(pick([-3.2, 3.2]), 66, 1.4); await wait(gap(1.8)); }],
  shells: [500, 2, async (R, s) => { for (let i = 0; i < 4 + s; i++) { R.shell(add(R.horse.p, [rnd(30, 50) * pick([1, -1]), 30, 70]), i % 3 ? rnd(-HALF, HALF) : R.horse.p[0], 1.6, { d: 13 }); await wait(0.45); } await wait(0.8); }],
  guns: [700, 2, async () => { riders([['rifle', 1, 34], ...(Math.random() < 0.5 ? [['rifle', -1, 38]] : [])]); block(pick([-2.4, 2.4]), 60, 2.0); await wait(1.8); }],
  row: [900, 1.6, async (R, s) => { for (let i = 0; i < 3; i++) { const x = pick([-3.2, 0, 3.2]); for (const q of [-3.2, 0, 3.2]) if (q !== x) R.shell([q + rnd(-3, 3), 26, R.horse.p[2] + 44], q, 1.5, { r: 1.9, d: 12 }); embers(R, x, 28, 4); await wait(gap(1.25)); } void s; }],
  elite: [1100, 1.6, async () => { riders([['elite', pick([1, -1])], ['soldier', pick([1, -1]), -34]]); await wait(2.4); }],
  double: [1300, 1.6, async R => { block(0, 60, 4.6); block(0, 60 + G.hero.ride.v * 1.05, 4.6); embers(R, 0, 54, 6, i => 0.6 + 2.2 * sin((i / 5) * Math.PI)); await wait(gap(2.4)); }],
};
const gap = s => (s * 19) / max(17, G.hero.ride.v); let L = [];
// 길 위에 늘어선 불씨
const embers = (R, x, dz, n, up, fx) => { for (let i = 0; i < n; i++) L.push({ d: R.dist + dz + i * 2.6, x: fx ? fx(i) : x, y: up ? up(i) : 0.9 }); };
export async function play(end) {
  const h = G.hero, ui = G.ui; L = []; G.lv = 1.2; h.gun = h.hasClaw = true; h.flask = 1; G.run.wave = 1; G.fade = 1; Snd.play('ride'); h.p = [0, G.W.y(0, 40), 40]; const R = mount(17, 17); cut(true); const box = ui.el('div', ''); box.id = 'far'; const big = ui.el('b', '', '0'), sub = ui.el('span', '', ''); box.append(big, sub); document.querySelector('#far')?.remove(); document.querySelector('#hud').append(box); G.flyOff = () => box.remove(); let pts = 0, chain = 0, ct = 0, told = 0, kills0 = G.kills, best = 0; end.score = 0;
  G.things.push({
    update(dt) { ct -= dt; if (ct <= 0) chain = 0; const p = R.horse.p; for (const q of L) { const dz = q.d - R.dist; if (dz < -3) { q.off = true; continue; } if (abs(dz) < 1.5 && abs(q.x - p[0]) < 1.25 && abs(q.y - 0.9 - R.up) < 1.5) { q.off = true; chain++; best = max(best, chain); ct = 2.2; pts += min(10, 1 + floor(chain / 6)) * 2; Snd.sfx('soul', 1 + min(1, chain * 0.03), 0.55); G.fx.ember([q.x, q.y + 0.4, p[2] + 0.6], 5, { c: [7, 3.4, 0.9], v: 1.6, s: 0.04 }); h.mp = min(h.mpMax, h.mp + 1); } } L = L.filter(q => !q.off); const kills = G.kills - kills0; if (!h.dead) end.score = floor(R.dist) + pts + kills * 25; big.textContent = `${floor(R.dist)} m`; sub.textContent = `점수 ${end.score}` + (chain > 4 ? `   불씨 ${chain} 연속` : ''); },
    draw() { const p = R.horse.p; for (const q of L) { const dz = q.d - R.dist; if (dz > 75) continue; const z = p[2] + dz, w = 0.10 * sin(G.time * 5 + q.d); G.R.put(0, q.x, q.y + w, z, 0.85, 3.0, 1.4, 0.35, 0); G.R.put(0, q.x, q.y + w, z, 0.30, 11, 7, 2.6, 0); } },
  });
  shot([{ eye: () => add(R.horse.p, [5.4, 1.1, 5.5]), at: () => add(R.horse.p, [-1, 1.9, 3]), t: 1e9, fov: 0.95 }]); G.fadeTo = 0; ui.card('', '끝없는 다리'); await until2(2.4); T.skip = false; G.cam.free0(0.8); G.cam.mode = 'ride'; cut(false); ui.hint('A D  옆으로   왼쪽 클릭  벤다   스페이스  뛴다   오른쪽 클릭  돌진', 8); await wait(1.2);
  let last = '';
  for (;;) {
    const d = R.dist, s = floor(d / 700); R.goal = 17 + min(16, d / 140); G.lv = 1.2 + d / 700; const K = Object.entries(ways).filter(([k, w]) => d >= w[0] && k !== last); let r = rnd(K.reduce((a, [, w]) => a + w[1], 0)), n = K[0]; for (const q of K) { r -= q[1][1]; if (r <= 0) { n = q; break; } } last = n[0]; const busy = G.foes.filter(f => !f.dead && f.rider).length; if (busy >= 3 + min(3, s) && ['pair', 'guns', 'elite'].includes(last)) { await wait(0.4); continue; }
    await n[1][2](R, s); await wait(gap(lerp(1.2, 0.05, clamp(d / 1800))));
    const m = floor(R.dist / 500); if (m > told) { told = m; G.run.wave = m + 1; ui.card('', `${m * 500} m`); h.hp = min(h.max, h.hp + h.max * 0.15); if (m % 3 === 0) h.flask = min(h.flask + 1, 3); Snd.sfx('ok'); bark('ashka', ['바람이 좋군. 더 달려.', '이 다리, 끝이 있긴 한 거냐?', '말이 웃는다. 정말이야.', '날개가 있던 시절 같아.', '천 년 전에도 이렇게는 안 달렸어.'][(m - 1) % 5]); }
  }
}
export async function over() { const e = G.sideEnd, d = floor(G.hero.ride?.dist ?? e.dist ?? 0); void cos; G.fadeC = [0, 0, 0]; G.fadeTo = 1; await wait(0.9); G.foes = []; document.body.classList.add('cine'); await narr([d < 1000 ? '말이 멈춰 섰다. 다리는 아직도 끝이 보이지 않았다.' : '다리 끝에서 해가 뜨는 것을 보았다고, 말은 나중에 다른 말들에게 자랑했다.']); if (d >= 1500) feat('gallop'); return ['끝없는 다리', `${d} m   점수 ${e.score}`]; }
void until;
