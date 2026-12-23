// 장 성적표: 장마다 어떻게 싸웠는지 세어 두었다가, 끝나면 등급과 영혼으로 돌려준다
import { G } from './game.js'; import { max, min } from './math.js'; const { round, floor } = Math; import { Snd } from './sound.js';
export const GRADE = ['견습', '검사', '기사', '영웅', '전설']; const NEED = [0, 45, 62, 78, 90], PAY = [10, 25, 45, 70, 110];
const zero = () => ({ t: 0, dmg: 0, parry: 0, evade: 0, exec: 0, combo: 0, best: 0, dead: 0, mem: 0 });
export const now = () => (G.run ? (G.run.tl ??= zero()) : zero()), reset = () => { if (G.run) G.run.tl = zero(); };
export const add = (k, n = 1) => { if (G.run && !G.run.arena) now()[k] += n; };
export function tick(raw) { const h = G.hero; if (G.mode !== 'play' || G.cut || !G.run || G.run.arena || h.dead) return; const T = now(); T.t += raw; if (h.hits > T.combo) T.combo = h.hits; if (h.rank > T.best) T.best = h.rank; }
// 100점에서 시작해 맞고 쓰러진 만큼 깎고, 솜씨를 부린 만큼 더한다
export function grade(T = now()) { const hp = max(100, G.hero?.max ?? 100), s = 70 - min(34, (T.dmg / hp) * 7) - min(40, T.dead * 13) + min(12, T.parry * 1.1) + min(8, T.exec * 0.6) + min(5, T.evade * 0.6) + min(6, T.combo * 0.12) + T.best * 1.6; let g = 0; while (g < 4 && s >= NEED[g + 1]) g++; return { s: round(min(100, max(0, s))), g }; }
export const clock = t => `${floor(t / 60)}분 ${round(t % 60) % 60}초`;
// 성적표를 띄우고, 누를 때까지 기다린다
export const show = (store, ch, name) => new Promise(ok => {
  const u = G.ui, T = now(), { s, g } = grade(T), all = store.get('best') ?? {}, old = all[ch], pay = PAY[g] + ch * 5; if (old === undefined || s > old) { all[ch] = s; store.set('best', all); } G.run.inv.soul += pay; const row = (k, v) => { const d = u.el('div', 'tr'); d.append(u.el('span', '', k), u.el('b', '', v)); return d; }, box = u.el('div', 'tally'), rows = [['싸운 시간', clock(T.t)], ['받은 피해', round(T.dmg)], ['쓰러진 횟수', T.dead], ['쳐 내기', T.parry], ['간발의 회피', T.evade], ['처형', T.exec], ['최고 연격', T.combo], ['받은 영혼', `+${pay}`]].map(r => row(...r));
  const left = u.el('div', 'rows'); left.append(...rows); const seal = u.el('div', `seal g${g}`); seal.append(u.el('small', '', '평가'), u.el('b', '', GRADE[g]), u.el('small', '', old !== undefined && s > old ? '새 기록' : old !== undefined ? `최고 ${GRADE[of(old)]}` : '')); box.append(left, seal);
  document.body.classList.remove('play', 'cine'); document.querySelector('#skip').classList.remove('on'); u.sheet('dark', u.el('p', 'dim', `제${ch}장`), u.el('h2', '', name), box, u.btn('계속', '', () => { u.close(); ok(); }, 'main')); rows.forEach((r, i) => (r.style.animationDelay = `${0.12 + i * 0.09}s`)); setTimeout(() => { Snd.sfx('break', 0.8, 1); Snd.sfx('bell', 1 + g * 0.08, 0.7); }, 950); reset();
});
export const of = s => { let g = 0; while (g < 4 && s >= NEED[g + 1]) g++; return g; };
