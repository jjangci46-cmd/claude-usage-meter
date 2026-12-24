// 장비, 기술, 능력치. 숫자는 모두 여기 모아 둔다
import { G } from './game.js'; import { max, min } from './math.js';
export const SWORDS = {
  steel: { n: '점검용 칼 한 쌍', d: '선로 점검원에게 나오는 연장. 날은 짧지만 손에 익었다.', atk: 1, sp: 1, po: 1, c: [3.4, 3.2, 2.8], fx: '치우침 없는 칼. 다섯 번 이어 벤다', at: 0 },
  rail: { n: '녹슨 선로', d: '만차의 비늘에서 떨어진 선로 토막을 갈아 만들었다. 무겁고 뜨겁다.', atk: 1.24, sp: 0.95, po: 1.5, c: [5.4, 2.0, 0.6], fx: '자세를 50% 더 무너뜨린다. 끝 두 번이 상처를 벌린다', bleed: 1, at: 1 },
  punch: { n: '검표 가위', d: '검표원의 긴 칼을 둘로 나눈 것. 벨 때마다 찰칵 소리가 난다.', atk: 1.42, sp: 1.08, po: 1.1, c: [1.6, 5.0, 3.0], fx: '빠르다. 여덟 번째 타격마다 표에 구멍이 뚫려 둘레의 적이 비틀거린다', bell: 8, at: 2 },
  lamp: { n: '첫차의 전조등', d: '밤을 끝내러 오는 열차의 불빛을 벼린 유리칼.', atk: 1.72, sp: 1.08, po: 1.3, c: [6.0, 4.2, 1.6], fx: '마무리에 빛줄기가 옆 적에게 튄다. 벨 때마다 체력이 조금 찬다', bolt: 1, drain: 1, at: 3 },
};
export const CHARMS = {
  coat: { n: '두툼한 솔기', d: '최대 체력 +40', hp: 40, cost: 260 }, bell: { n: '안내 방송 종', d: '기력이 40% 빨리 찬다', mp: 1.4, cost: 420 }, glove: { n: '고무 장갑', d: '쳐 내기 판정이 넉넉해진다', parry: 0.07, cost: 300 }, shoe: { n: '소리 안 나는 신', d: '회피 뒤 틈이 짧고, 간발의 회피가 쉬워진다', dodge: 1, cost: 380 },
  magnet: { n: '자석 띠', d: '던진 칼 피해 +35%, 두 자루 더', gun: 1.35, ammo: 2, cost: 340 }, clip: { n: '빨간 집게', d: '치명타 확률 +15%', crit: 0.15, cost: 620 }, stamp: { n: '도장', d: '처형하면 체력 25를 더 얻는다', exec: 25, cost: 300 }, fuse: { n: '타 버린 퓨즈', d: '체력이 40% 아래면 피해 +35%', low: 1.35, cost: 560 }, purse: { n: '동전 지갑', d: '동전을 40% 더 얻는다', soul: 1.4, cost: 480 }, tea: { n: '보온병', d: '싸움이 끝나면 체력이 조금씩 찬다', regen: 1, cost: 360 }, vest: { n: '야광 조끼', d: '받는 피해 -15%', armor: 0.85, cost: 700 },
};
export const SKILLS = {
  flash: { n: '급행', d: '한 정거장을 건너뛰듯 스쳐 지나가며 벤다. 지나간 자리가 늦게 갈라진다.', cost: 32, lv: 2, up: ['한 줄을 벤다', '두 번 잇는다', '닿은 적의 자세를 크게 무너뜨린다'] },
  wave: { n: '전조등', d: '초승달 모양 빛줄기를 날린다. 줄지어 선 적을 꿰뚫는다.', cost: 24, lv: 3, up: ['빛줄기 하나', '빛줄기 둘', '셋, 지나간 자리가 탄다'] },
  whirl: { n: '순환선', d: '돌면서 움직인다. 둘러싸였을 때.', cost: 34, lv: 5, up: ['1.1초 동안 돈다', '1.6초, 적을 끌어당긴다', '2.0초, 마지막에 모두 띄운다'] },
  roar: { n: '경적', d: '열차 경적이 둘레를 뒤흔든다. 막기도 날아오던 것도 부순다.', cost: 38, lv: 7, up: ['둘레 5m', '둘레 7m, 적이 오래 비틀거린다', '둘레 8m, 체력 20을 얻는다'] },
  vital: { n: '무정차', d: '멈추지 않고 급소를 잇달아 찌른다. 한 적에게 가장 아프다.', cost: 42, lv: 9, up: ['여덟 번 찌른다', '치명타가 잘 난다', '마지막 찌르기가 자세를 무너뜨린다'] },
  rise: { n: '고가선', d: '둘레의 적을 띄우고 함께 솟는다. 바로 공중 연속기로 이어진다.', cost: 34, lv: 11, up: ['둘레 3m', '둘레 4m, 더 높이 띄운다', '둘레 5m, 불길이 남는다'] },
  scale: { n: '차창', d: '유리창이 몸을 돌며 피해를 대신 받는다. 깨질 때 터지며 되갚는다.', cost: 40, lv: 13, up: ['피해 60을 막는다', '피해 110, 시간이 다 돼도 터진다', '피해 170, 도는 유리가 적을 벤다'] },
  echo: { n: '뒤따르는 열차', d: '잠시 뒤 잔상이 같은 자리를 한 번 더 벤다.', cost: 45, lv: 15, up: ['8초, 피해의 40%', '10초, 피해의 50%', '12초, 피해의 65%'] },
};
export const NOTES = {
  a1: ['분실물 대장', '우산 41, 장갑 한 짝 17, 이름표 없는 도시락 3. 맨 아래 줄. “0시 47분, 사람 하나. 찾아간 이 없음.”'],
  a2: ['벽에 붙은 종이', '사람을 찾습니다. 윤새봄, 스물넷. 3년 전 막차를 타고 돌아오지 않았습니다. 보신 분은 야간 점검실 윤새벽에게.'],
  b1: ['젖은 근무 일지', '터널 끝에서 전조등이 보인다. 그런데 바퀴 소리가 아니라 숨소리가 난다.'],
  c1: ['종착역 안내문', '승객 여러분께서는 첫차가 올 때까지 자리에 앉아 기다려 주십시오. 첫차 시각은 정해지는 대로 알려 드리겠습니다.'],
  c2: ['접힌 표 한 장', '달맞이 → 종착역. 뒷면에 연필로 적혀 있다. “새벽아, 언니 조금 늦어. 밥 먼저 먹어.”'],
  d1: ['두더지의 도면', '땅 위 길을 거꾸로 그린 그림. 한가운데 붉은 글씨로 “밤이 끝나지 않으면 우리도 볕을 두려워할 일이 없다.”'],
};
export const LINE = { str: ['힘', '칼과 던진 칼의 피해가 오른다'], agi: ['빠르기', '칼이 빨라지고 달리기가 빨라진다'], vit: ['몸', '최대 체력이 오르고 덜 아프다'], int: ['정신', '기력이 늘고, 더 많은 승객을 부린다'], sen: ['눈썰미', '치명타와 쳐 내기 판정이 오른다'] };
export const newInv = () => ({ swords: ['steel'], charms: [], sword: 'steel', worn: [null, null, null], sk: {}, slot: [null, null, null], lv: 1, xp: 0, pt: 0, st: { str: 0, agi: 0, vit: 0, int: 0, sen: 0 }, pot: 3, soul: 0, notes: [], crew: [], auth: false, awake: false, task: null, best: {} });
export const RANK = ['임시', '완행', '급행', '특급', '심야', '막차'], rankOf = lv => min(5, [1, 3, 7, 12, 18, 25].filter(q => lv >= q).length - 1);
export const crewMax = () => min(20, 5 + Math.floor((G.inv.st.int + G.inv.lv * 0.6) / 2.2));
// 지금 장비와 능력치로 계산한 힘
export function stats() {
  const v = G.inv, q = v.st, w = SWORDS[v.sword] ?? SWORDS.steel, C = v.worn.map(c => CHARMS[c]).filter(Boolean), sum = k => C.reduce((s, c) => s + (c[k] ?? 0), 0), mul = k => C.reduce((s, c) => s * (c[k] ?? 1), 1);
  return { w, hp: 90 + v.lv * 7 + q.vit * 9 + sum('hp'), atk: w.atk * (1 + v.lv * 0.022 + q.str * 0.038), sp: w.sp * (1 + min(0.26, q.agi * 0.0075)), run: 1 + min(0.18, q.agi * 0.006), po: w.po * (1 + q.str * 0.008), leech: 0, rage: 12, rageK: 1 + q.int * 0.012, mp: 90 + v.lv * 2 + q.int * 5, mpk: (1 + q.int * 0.02) * mul('mp'), gun: (1 + v.lv * 0.022 + q.str * 0.03) * mul('gun'), ammo: 5 + sum('ammo'), crit: 0.06 + min(0.34, q.sen * 0.009) + sum('crit'), parry: min(0.08, q.sen * 0.003) + sum('parry'), dodge: sum('dodge') || (q.agi >= 18 ? 1 : 0), exec: sum('exec'), low: mul('low'), soul: mul('soul'), regen: sum('regen'), air: 1, armor: mul('armor') * max(0.7, 1 - q.vit * 0.006), flask: v.pot };
}
export function give(type, id) { const v = G.inv; if (type === 'sword' && !v.swords.includes(id)) { v.swords.push(id); return SWORDS[id]; } if (type === 'charm' && !v.charms.includes(id)) { v.charms.push(id); const i = v.worn.indexOf(null); if (i >= 0) v.worn[i] = id; return CHARMS[id]; } if (type === 'skill') { v.sk[id] = max(v.sk[id] ?? 0, 1); if (!v.slot.includes(id)) { const i = v.slot.indexOf(null); if (i >= 0) v.slot[i] = id; } return SKILLS[id]; } return null; }
