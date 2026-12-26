// 등급과 점수, 특별 규칙, 오늘의 작전, 총 숙련도
import { MAPS, MODES, TIMES } from './missions.js';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
// 특별 규칙: 이름, 설명, 점수 배율
export const RULES = {
  none: ['없음', '', 1], one: ['한 발 승부', '누구든 한 발이면 쓰러진다. 나도 그렇다.', 1.5], bare: ['표시 없음', '체력, 탄약, 조준점, 맞은 표시가 모두 사라진다.', 1.25], side: ['권총만', '주무장을 두고 들어간다.', 1.35], bleed: ['피 말리기', '체력이 계속 줄고 저절로 차지 않는다. 적을 쓰러뜨려야 찬다.', 1.4], swarm: ['떼거리', '적이 두 배 가까이 많지만 체력이 절반이다.', 1.3], echo: ['혼자서 분대', '분대원 없이 들어가고 적이 더 많다. 대신 되감기가 여덟 번이다. Z 로 되감으면 지난 내가 분대원으로 남고, 쓰러져서 되감았으면 나를 쏠 적을 먼저 막아야 남는다.', 1.3, '되감기 여덟 번. Z 로 되감아 지난 나를 분대원으로 남겨라'],
};
// 판이 끝나면: 시간, 명중, 머리, 덜 맞기, 분대. 합이 100
const PAR = { warehouse: { clear: 270, take: 330, sneak: 230, bomb: 140, twin: 170 }, twin: 240, clear: 540, take: 520, sneak: 420, bomb: 215, hunt: 330, hold: 600 }, MUL = { easy: 0.7, normal: 1, hard: 1.35, hell: 1.7 };
export function score(G, win) {
  if (G.mission.score) return G.mission.score();
  const s = G.st, m = G.mis, par = PAR[m.map]?.[m.mode] || PAR[m.mode] || 480, L = [['시간', 30, m.mode === 'hold' ? clamp(s.held / 10) : clamp(1.35 - (s.t / par) * 0.6)], ['명중', 20, s.shots ? clamp(s.hits / s.shots / 0.45) : null], ['머리', 10, s.kills ? clamp(s.heads / s.kills / 0.38) : null], ['덜 맞기', 25, clamp(1 - s.taken / 22)], [G.size ? '분대' : '혼자', 15, G.size ? Math.min(1, G.mates.filter(f => !f.dead && !f.down && !f.echo).length / Math.max(1, G.size)) : 1]].filter(q => q[2] !== null), p = (L.reduce((a, [, w, k]) => a + w * k, 0) / L.reduce((a, q) => a + q[1], 0)) * 100 * (win ? 1 : 0.4) - (m.rule === 'echo' ? 0 : 4) * (s.rew || 0), g = !win ? 'D' : p >= 88 ? 'S' : p >= 75 ? 'A' : p >= 60 ? 'B' : p >= 42 ? 'C' : 'D'; return { g, p: Math.round(p), s: Math.round(p * 10 * (MUL[G.lv] || 1) * (RULES[m.rule]?.[2] || 1)), L };
}
export const slot = m => `sc_${m.map}_${m.mode}_${m.time}`;
// 난이도마다 따로 남긴다. 표에는 가장 높은 등급과, 해낸 난이도 가운데 가장 어려운 것을 보인다
export const LVN = { easy: '쉬움', normal: '보통', hard: '어려움', hell: '지옥' }; const RANK = 'DCBAS', LVS = Object.keys(LVN);
export function keep(store, m, lv, g, s) { const k = slot(m), o = store.get(k, null) || {}, L = o.L || {}, b = L[lv] || (o.g && !o.L ? { g: o.g, s: o.s } : null); if (!L[lv] || s > L[lv].s) L[lv] = { g: L[lv] && RANK.indexOf(L[lv].g) > RANK.indexOf(g) ? L[lv].g : g, s }; let top = o.g || g; for (const x in L) if (RANK.indexOf(L[x].g) > RANK.indexOf(top)) top = L[x].g; store.set(k, { g: top, s: Math.max(o.s || 0, s), L }); return b; }
export const hardest = o => (o?.L ? LVS.filter(l => o.L[l] && o.L[l].g !== 'D').pop() : null);
// 오늘의 작전: 날짜로 씨앗을 심어 누구에게나 같은 판이 나온다
export function today() {
  const d = new Date(), key = `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; let h = 2166136261; for (const c of key) h = Math.imul(h ^ c.charCodeAt(0), 16777619); const r = () => ((h = Math.imul(h ^ (h >>> 15), 2246822507) ^ (h >>> 13)) >>> 0) / 4294967296, pick = L => L[Math.floor(r() * L.length)]; for (let i = 0; i < 5; i++) r();
  const map = pick(Object.keys(MAPS)), mode = pick(MAPS[map].modes.filter(m => !/range|course/.test(m))), time = pick(MAPS[map].times || Object.keys(TIMES)), rule = pick(Object.keys(RULES).filter(k => k !== 'none')); return { key, map, mode, time, rule, crew: rule === 'one' ? 1 : 2, name: `${MAPS[map].name}, ${MODES[mode].name}, ${MAPS[map].tn?.[time] || TIMES[time].name}, ${RULES[rule][0]}` };
}
// 총 숙련도: 그 총으로 쓰러뜨린 수에 따라 오르고, 손에 익는다
const STEP = [10, 30, 70, 150, 300];
export function skill(n = 0) { let l = 0; while (l < 5 && n >= STEP[l]) l++; return { l, n, next: STEP[l] || 0 }; }
export const master = (s, n) => { const l = skill(n).l; return l ? { ...s, ads: s.ads * (1 - 0.018 * l), rel: s.rel.map(x => x * (1 - 0.014 * l)), rec: s.rec.map(x => x * (1 - 0.012 * l)) } : s; };
// 분대원 숙련: 함께 살아 돌아온 작전과 쓰러뜨린 적만큼 오른다. 3단계가 되면 맡은 일을 한다
const MST = [6, 16, 32, 56, 90];
export function bond(n = 0) { let l = 0; while (l < 5 && n >= MST[l]) l++; return { l, n, next: MST[l] || 0 }; }
export const DUTY = { mate1: ['투척 담당', '내 수류탄을 하나 더 챙겨 준다'], mate2: ['탄약 담당', '내 예비 탄이 20% 늘어난다'], mate3: ['위생병', '쓰러진 분대원에게 가서 일으킨다'] };
