// 기록과 도전 과제. 과제를 이루면 총 색이 열린다
import { GUNS } from './armory.js';
const $ = id => document.getElementById(id), el = (t, c, s) => { const e = document.createElement(t); if (c) e.className = c; if (s !== undefined) e.textContent = s; return e; };
export const GOALS = {
  first: ['첫 작전 완수', '아무 작전이나 끝낸다', r => r.wins >= 1], head50: ['머리만 노린다', '머리로 50명', r => r.heads >= 50, 'gold'], kill300: ['삼백 명째', '모두 합쳐 300명', r => r.kills >= 300, 'crimson'], knife: ['소리 없이', '칼로 10명', r => r.knife >= 10], nade: ['한 방에 셋', '수류탄이나 드럼통 하나로 셋', r => r.multi >= 3], ghost: ['아무도 못 봤다', '침투를 들키지 않고 끝낸다', r => r.ghost >= 1, 'snow'], night: ['밤눈', '밤 작전 세 번 완수', r => r.nights >= 3, 'urban'], hold10: ['버틴다', '생존 10번째 물결', r => r.hold >= 10, 'tiger'], pistol: ['권총이면 충분', '권총으로 40명', r => r.side >= 40], sniper: ['멀리서 한 발', '40m 밖에서 10명', r => r.long >= 10], shield: ['방패를 넘어서', '방패병 10명', r => r.shield >= 10], fire: ['불장난', '불로 10명', r => r.fire >= 10], boss: ['머리를 자르다', '대장을 쓰러뜨린다', r => r.boss >= 1], run: ['한 목숨으로 끝까지', '연속 작전을 모두 끝낸다', r => r.runs >= 1, 'carbon'], every: ['무기 수집가', '모든 총으로 한 명씩', r => Object.keys(GUNS).every(g => r.guns[g] > 0), 'neon'], hell: ['지옥에서 돌아왔다', '지옥 난이도 완수', r => r.hell >= 1, 'obsidian'],
};
export class Record {
  constructor(store, say) { this.store = store; this.say = say; this.r = { shield: 0, fire: 0, boss: 0, kills: 0, heads: 0, knife: 0, multi: 0, ghost: 0, nights: 0, hold: 0, side: 0, long: 0, hell: 0, wins: 0, plays: 0, time: 0, guns: {}, got: {}, ...store.get('rec', {}) }; this.bt = 0; this.bn = 0; }
  has(skin) { return Object.entries(GOALS).some(([k, g]) => g[3] === skin && this.r.got[k]); }
  kill(f, part, how, G) { const r = this.r; r.kills++; if (f.kind === 'shield') r.shield++; if (f.kind === 'boss') r.boss++; if (how === 'burn') r.fire++; if (part === 'head') r.heads++; if (how === 'knife') r.knife++; else if (how === 'frag') { if (G.t - this.bt > 0.6) this.bn = 0; this.bt = G.t; r.multi = Math.max(r.multi, ++this.bn); if (G.t - (G.heT ?? -9) < 0.1) r.guns.mgl = (r.guns.mgl || 0) + 1; } else { const w = G.arms.w; r.guns[w.gid] = (r.guns[w.gid] || 0) + 1; if (w.st.side) r.side++; if (f.m.pos.distanceTo(G.pl.pos) > 40) r.long++; } this.check(); }
  done(G, win) { const r = this.r, m = G.mis; r.plays++; r.time += G.st.t; if (win) { r.wins++; if (m.time !== 'day') r.nights++; if (m.mode === 'sneak' && !G.st.seen) r.ghost++; if (G.lv === 'hell') r.hell++; } if (m.mode === 'hold') r.hold = Math.max(r.hold, G.st.held); this.check(); this.store.set('rec', r); }
  check() { const r = this.r; for (const k in GOALS) if (!r.got[k] && GOALS[k][2](r)) { r.got[k] = 1; this.say(`도전 과제 달성: ${GOALS[k][0]}${GOALS[k][3] ? '. 새 총 색이 열렸다' : ''}`); this.store.set('rec', r); } }
  draw() {
    const r = this.r, a = $('rnum'), b = $('rgoal'); a.replaceChildren(); b.replaceChildren(); const fav = Object.entries(r.guns).sort((x, y) => y[1] - x[1])[0]; for (const [n, v] of [['쓰러뜨린 적', r.kills], ['머리', r.heads], ['작전 완수', `${r.wins}/${r.plays}`], ['생존 최고', r.hold ? `${r.hold}번째` : '없음'], ['가장 많이 쓴 총', fav ? GUNS[fav[0]].name : '없음'], ['싸운 시간', `${Math.floor(r.time / 60)}분`]]) a.append(el('dd', '', v), el('dt', '', n));
    for (const k in GOALS) { const [n, d, , s] = GOALS[k], e = el('div', r.got[k] ? 'goal on' : 'goal'); e.append(el('b', '', n), el('span', '', d + (s ? ' (총 색)' : ''))); b.append(e); }
  }
}
