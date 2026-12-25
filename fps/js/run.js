// 연속 작전: 다섯 판을 한 목숨으로 이어서 한다. 한 판을 끝낼 때마다 능력 하나를 고른다
import { MAPS, MODES, TIMES } from './missions.js';
const $ = id => document.getElementById(id), R = Math.random, mix = L => [...L].sort(() => R() - 0.5), pick = L => L[Math.floor(R() * L.length)], el = (t, c, s) => { const e = document.createElement(t); if (c) e.className = c; if (s !== undefined) e.textContent = s; return e; };
// 이름, 설명, 몇 번까지 겹치나
export const PERKS = {
  plate: ['방탄판', '맞는 피해가 20% 줄어든다', 2], medic: ['응급 상자', '붕대를 세 개 더 갖고 두 배 빨리 감는다', 1], hands: ['빠른 손', '재장전이 22% 빨라진다', 2], ammo: ['탄약 가방', '예비 탄이 60% 늘어난다', 1], bomb: ['폭발물 가방', '던지는 것마다 두 개씩 더 갖는다', 2],
  light: ['가벼운 차림', '이동이 12% 빨라진다', 2], calm: ['고른 숨', '반동이 30% 줄어든다', 2], ap: ['강한 탄', '총 피해가 15% 늘고 벽을 더 잘 뚫는다', 2], soft: ['고무 밑창', '발소리와 총소리가 들리는 거리가 절반이 된다', 1], eye: ['지원 우선권', '정찰 무인기와 박격포를 하나씩 들고 시작한다', 2],
  up: ['다시 일어서기', '작전마다 한 번, 쓰러질 때 버티고 일어선다', 1], drain: ['끈질김', '적을 쓰러뜨릴 때마다 체력 6을 얻는다', 2], crew: ['단단한 분대', '분대원이 한 명 늘고 체력이 60% 오른다', 1], head: ['정밀 사격', '머리를 맞힐 때마다 탄창이 세 발 찬다', 1], mag: ['긴 탄창', '탄창에 30% 더 들어간다', 1],
  rew: ['시계태엽', '작전마다 되감기를 한 번 더 할 수 있다', 2], echo: ['단단한 지난 나', '지난 나의 체력이 두 배가 되고 총알이 40% 더 아프다', 1], slow: ['느린 귀환', '되감은 직후 세상이 느려지는 시간이 세 배로 길어진다', 1],
};
// 다섯 판을 짠다. 같은 곳이 잇달아 나오지 않고, 낮과 밤이 섞인다
function plan() {
  const big = mix(Object.keys(MAPS).filter(m => m !== 'warehouse' && MAPS[m].modes.includes('take') && document.querySelector(`[data-m="${m}"]`))), at = i => big[i % big.length], T = (m, L) => { const a = L.filter(t => (MAPS[m].times || Object.keys(TIMES)).includes(t)); return pick(a.length ? a : ['day']); };
  const M = mix(['take', 'sneak', 'clear', 'bomb', 'hunt']), nt = mix(['day', 'dark', 'dark']), t = (m, k) => T(m, k === 'day' ? ['day'] : ['night', 'rain']); const L = [{ map: 'warehouse', mode: 'clear', time: R() < 0.6 ? 'day' : 'night' }]; for (let i = 0; i < 3; i++) L.push({ map: at(i), mode: M[i], time: t(at(i), nt[i]) }); const last = big.length > 2 ? at(pick([0, 1])) : at(0) === L[3].map ? at(1) : at(0); L.push({ map: last, mode: 'hold', time: t(last, pick(['day', 'dark'])) }); return L;
}
export class Run {
  constructor(G) { this.G = G; this.i = 0; this.p = {}; this.sum = { t: 0, kills: 0, heads: 0 }; this.plan = plan(); this.was = { ...G.mis }; this.state = 'pick'; this.waves = 4; this.deal(); }
  // 능력 셋을 펼친다
  deal() { this.cards = mix(Object.keys(PERKS).filter(k => (this.p[k] || 0) < PERKS[k][2])).slice(0, 3); }
  get stage() { return this.plan[Math.min(this.i, 4)]; }
  // 갈수록 정확하고 아프고 많이 몰려온다
  level(L) { const i = this.i; return (this.lv ||= [])[i] ||= { ...L, acc: L.acc * [1.16, 1.1, 1.04, 1, 0.96][Math.min(i, 4)], dmg: L.dmg * [0.82, 0.9, 0.96, 1.02, 1.08][Math.min(i, 4)], crowd: L.crowd - 1 + Math.floor(i / 2) }; }
  tune(s) {
    const n = k => this.p[k] || 0, h = 0.78 ** n('hands'), c = 0.7 ** n('calm'); return { ...s, rel: s.rel.map(x => x * h), rec: s.rec.map(x => x * c), mv: s.mv * 1.12 ** n('light'), dmg: s.dmg * 1.15 ** n('ap'), pen: Math.max(s.pen, Math.min(0.92, s.pen + 0.14 * n('ap'))), loud: s.loud * (n('soft') ? 0.5 : 1), mag: n('mag') && !/rev|mgl|brk/.test(s.act) ? Math.round(s.mag * 1.3) : s.mag };
  }
  apply() { Object.assign(this.G.mis, this.stage); }
  won() {
    const G = this.G, s = G.st; this.note = `${this.i + 1}번째 작전을 끝냈다. ${Math.floor(s.t / 60)}분 ${Math.floor(s.t % 60)}초, ${s.kills}명, 명중률 ${s.shots ? Math.round((s.hits / s.shots) * 100) : 0}%.`; this.add(); this.i++; if (this.i >= 5) { this.state = 'won'; this.best(); G.rec.r.runs = (G.rec.r.runs || 0) + 1; G.rec.check(); } else { this.state = 'pick'; this.deal(); this.apply(); G.ahead(); } this.draw(); G.show('run');
  }
  add() { const s = this.G.st, S = this.sum; S.t += s.t; S.kills += s.kills; S.heads += s.heads; }
  lost() { this.add(); this.state = 'lost'; this.best(); }
  best() { const G = this.G, b = G.best('run'), v = [this.i, this.sum.kills]; if (!b || v[0] > b[0] || (v[0] === b[0] && v[1] > b[1])) G.best('run', v); }
  take(k) { if (this.state !== 'pick') return; this.p[k] = (this.p[k] || 0) + 1; this.state = 'ready'; }
  draw() {
    const G = this.G, b = G.best('run'), S = this.sum, W = this.state === 'won', own = Object.entries(this.p).map(([k, n]) => PERKS[k][0] + (n > 1 ? ` ×${n}` : '')).join(', '); $('rh').textContent = W ? '다섯 작전을 모두 끝냈다' : this.state === 'pick' && this.i ? '능력을 하나 골라라' : '연속 작전';
    $('rp').textContent = W ? `${Math.floor(S.t / 60)}분 ${Math.floor(S.t % 60)}초 동안 ${S.kills}명을 쓰러뜨렸다. 그중 머리는 ${S.heads}명이다.` : this.state === 'pick' && this.i ? `${this.note}${own ? ` 가진 능력은 ${own}.` : ''}` : `다섯 작전을 한 목숨으로 이어서 한다. 하나를 끝낼 때마다 능력을 하나 더 얻고, 갈수록 적이 정확해진다. 마지막에는 대장이 나온다. 가지고 시작할 능력을 하나 골라라.${b ? ` 최고 기록은 ${b[0] >= 5 ? '완주' : `${b[0]}개 완수`}, ${b[1]}명.` : ''}`;
    $('rs').replaceChildren(...this.plan.map((q, i) => { const e = el('li', i < this.i ? 'did' : i === this.i ? 'now' : ''); e.append(el('b', '', MAPS[q.map].name), el('span', '', `${q.mode === 'hold' ? `물결 ${this.waves}번 버티기` : MODES[q.mode].name}, ${(MAPS[q.map].tn || {})[q.time] || TIMES[q.time].name}`)); return e; }));
    $('rc').replaceChildren(...(this.state === 'pick' ? this.cards : []).map(k => { const e = el('button', 'card'), n = this.p[k] || 0; e.append(el('b', '', PERKS[k][0] + (n ? ` ×${n + 1}` : '')), el('span', '', PERKS[k][1])); e.onclick = () => { this.take(k); G.go(); }; return e; })); $('rc').hidden = this.state !== 'pick'; $('rg').hidden = this.state === 'pick'; $('rg').textContent = W ? '새로 짜서 다시 한다' : '첫 작전으로 들어간다';
  }
}
