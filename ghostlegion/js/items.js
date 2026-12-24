// 장비, 기술, 능력치. 숫자는 모두 여기 모아 둔다
import { G } from './game.js'; import { max, min, floor } from './math.js';
export const SWORDS = {
  steel: { n: '녹슨 단검 한 쌍', d: 'E급 헌터가 중고로 산 칼. 이가 빠졌지만 손에 익었다.', atk: 1, sp: 1, po: 1, c: [3.2, 3.2, 3.6], fx: '치우침 없는 칼. 다섯 번 이어 벤다' },
  fang: { n: '쇠뱀의 이빨', d: '폐선의 쇠뱀에게서 뽑은 이빨. 톱니에 닿으면 상처가 벌어진다.', atk: 1.35, sp: 0.98, po: 1.4, c: [6.0, 1.2, 0.8], fx: '자세를 40% 더 무너뜨린다. 끝 두 번이 피를 흘리게 한다', bleed: 1 },
  knight: { n: '맹세의 조각', d: '칼렌의 대검을 둘로 벼린 것. 목을 잃은 기사의 맹세가 식지 않았다.', atk: 1.8, sp: 1.08, po: 1.3, c: [3.4, 4.8, 6.0], fx: '빠르고 무겁다. 여덟 번째 타격마다 진혼의 종이 울려 둘레가 비틀거린다', bell: 8 },
  oni: { n: '귀골도', d: '도깨비 왕의 뿔로 깎은 칼. 붉은 도깨비불이 갇혀 있다.', atk: 2.4, sp: 1.1, po: 1.5, c: [7.0, 1.0, 1.8], fx: '마무리에 도깨비불이 옆 적에게 튄다. 벨 때마다 체력이 찬다', bolt: 1, drain: 1 },
};
export const CHARMS = {
  coat: { n: '꿰맨 가죽', d: '최대 체력 +60', hp: 60, cost: 260 }, bell: { n: '진혼 방울', d: '마력이 40% 빨리 찬다', mp: 1.4, cost: 420 }, glove: { n: '쇠사슬 장갑', d: '쳐 내기 판정이 넉넉해진다', parry: 0.07, cost: 300 }, shoe: { n: '맹수의 발톱', d: '회피 뒤 틈이 짧고, 간발의 회피가 쉬워진다', dodge: 1, cost: 380 },
  magnet: { n: '투척 띠', d: '던진 단검 피해 +35%, 두 자루 더', gun: 1.35, ammo: 2, cost: 340 }, clip: { n: '검은 송곳니', d: '치명타 확률 +15%', crit: 0.15, cost: 620 }, stamp: { n: '사형수의 표식', d: '처형하면 체력 40을 더 얻는다', exec: 40, cost: 300 }, fuse: { n: '꺼져 가는 심장', d: '체력이 40% 아래면 피해 +35%', low: 1.35, cost: 560 }, purse: { n: '마석 주머니', d: '마석을 40% 더 얻는다', soul: 1.4, cost: 480 }, tea: { n: '재생하는 살점', d: '싸움이 끝나면 체력이 조금씩 찬다', regen: 1, cost: 360 }, vest: { n: '기사의 흉갑 조각', d: '받는 피해 -15%', armor: 0.85, cost: 700 },
};
export const SKILLS = {
  flash: { n: '단숨', d: '눈에 보이지 않게 지나가며 벤다. 지나간 자리가 늦게 갈라진다.', cost: 32, lv: 2, up: ['한 줄을 벤다', '두 번 잇는다', '닿은 적의 자세를 크게 무너뜨린다'] },
  wave: { n: '참격', d: '날을 떠난 칼자국이 날아간다. 줄지어 선 적을 꿰뚫는다.', cost: 24, lv: 3, up: ['칼자국 하나', '칼자국 둘', '셋, 지나간 자리가 탄다'] },
  vital: { n: '급소 난자', d: '멈추지 않고 급소를 잇달아 찌른다. 한 적에게 가장 아프다.', cost: 42, lv: 5, up: ['여덟 번 찌른다', '치명타가 잘 난다', '마지막 찌르기가 자세를 무너뜨린다'] },
  whirl: { n: '칼바람', d: '돌면서 움직인다. 둘러싸였을 때.', cost: 34, lv: 7, up: ['1.1초 동안 돈다', '1.6초, 적을 끌어당긴다', '2.0초, 마지막에 모두 띄운다'] },
  roar: { n: '망자의 위압', d: '죽음의 기운을 터뜨려 둘레를 얼어붙게 한다. 막기도 마법도 부순다.', cost: 38, lv: 10, up: ['둘레 5m', '둘레 7m, 적이 오래 비틀거린다', '둘레 8m, 체력 20을 얻는다'] },
  rise: { n: '승천참', d: '둘레의 적을 띄우고 함께 솟는다. 바로 공중 연속기로 이어진다.', cost: 34, lv: 13, up: ['둘레 3m', '둘레 4m, 더 높이 띄운다', '둘레 5m, 불길이 남는다'] },
  scale: { n: '뼈의 갑옷', d: '뼛조각이 몸을 돌며 피해를 대신 받는다. 깨질 때 터지며 되갚는다.', cost: 40, lv: 16, up: ['피해 60을 막는다', '피해 110, 시간이 다 돼도 터진다', '피해 170, 도는 뼈가 적을 벤다'] },
  echo: { n: '잔영', d: '잠시 뒤 내 고스트가 같은 자리를 한 번 더 벤다.', cost: 45, lv: 19, up: ['8초, 피해의 40%', '10초, 피해의 50%', '12초, 피해의 65%'] },
};
export const NOTES = {
  a1: ['찢어진 계약서', '사망 시 유족에게 지급되는 금액. A급 12억. C급 8천만. E급, 해당 없음.'],
  a2: ['벽에 긁힌 글씨', '문을 열어 줘. 우리 아직 살아 있어. 문을 열어 줘. 문을.'],
  b1: ['말라붙은 일지', '쇳소리를 내는 것이 터널을 기어 다닌다. 버려진 열차를 통째로 삼켰다. 불 켜진 창문 안에, 아직 사람 그림자가 있다.'],
  c1: ['납골당의 문패', '이름을 적힌 자는 눕고, 이름을 적는 자만 걷는다.'],
  c2: ['칼렌의 맹세', '목이 떨어져도 문을 지킨다. 그렇게 말했더니 신께서 정말로 목을 가져가셨다.'],
  e1: ['주차 요금표 뒤의 글', '오늘 일당 8만 원. 선우 형이 끝나고 국밥 사 준댔다. 짐은 40킬로. 문은 왜 밖에서 잠그지?'],
  e2: ['젖은 이름표', '박선우. 짐꾼. 연락처: 아버지. 뒷면에 작은 글씨. “늦어도 밥은 드시고 계세요.”'],
  f1: ['천금 길드 사내 공지', '3분기 소모 인원이 예산을 초과했습니다. E급은 두 명씩 묶어 구매하면 단가가 내려갑니다. 문의: 자산관리실 구백진.'],
  g1: ['현관문에 붙은 쪽지', '여보, 애들 방에 꽃이 피었어. 천장까지. 예쁜데 무서워. 졸리다. 당신 오면 같이 치우자.'],
  g2: ['나무껍질에 새긴 글', '씨앗 하나에 마흔을 담았다. 어머니와 숲은 두고 왔다. 두고 온 것들이 이제 우리를 쫓는다.'],
  h1: ['택시 라디오', '…측정기가 세 대째 터졌습니다. 협회는 공식 등급을 「측정 불가」로 발표했습니다. 다음 소식입니다. 한강 다리에 검은 비가…'],
  h2: ['물에 젖은 낱장', '서른두 살. 회사원. 다리를 건너던 중. 여기까지 적혀 있고, 이름 칸은 번져서 읽을 수 없다.'],
  d1: ['헌터 협회 급보', '도심에서 균열이 터졌다. S급은 모두 해외에 있다. 도착까지 여섯 시간. 그때까지 버틸 사람을 찾는다. 등급은 묻지 않는다.'],
};
export const LINE = { str: ['힘', '칼과 던진 단검의 피해가 오른다'], agi: ['민첩', '칼이 빨라지고 달리기가 빨라진다'], vit: ['체력', '최대 체력이 오르고 덜 아프다'], int: ['지배', '마력이 늘고, 고스트가 많아지고 강해진다'], sen: ['감각', '치명타와 쳐 내기 판정이 오른다'] };
export const newInv = () => ({ swords: ['steel'], charms: [], sword: 'steel', worn: [null, null, null], sk: {}, slot: [null, null, null], lv: 1, xp: 0, pt: 0, st: { str: 0, agi: 0, vit: 0, int: 0, sen: 0 }, pot: 3, soul: 0, notes: [], crew: [], auth: false, awake: false, snake: false, task: null, best: {} });
export const RANK = ['E', 'D', 'C', 'B', 'A', 'S'], RL = [1, 4, 9, 15, 21, 27], rankOf = lv => min(5, RL.filter(q => lv >= q).length - 1);
export const crewMax = () => min(28, 5 + floor((G.inv.st.int + G.inv.lv) / 1.8));
export const ghostK = () => 1 + G.inv.st.int * 0.03;
// 지금 장비와 능력치로 계산한 힘. 깨어나기 전에는 한참 모자라다
export function stats() {
  const v = G.inv, q = v.st, w = SWORDS[v.sword] ?? SWORDS.steel, C = v.worn.map(c => CHARMS[c]).filter(Boolean), sum = k => C.reduce((s, c) => s + (c[k] ?? 0), 0), mul = k => C.reduce((s, c) => s * (c[k] ?? 1), 1), weak = !v.awake;
  return { w, hp: weak ? 58 : 96 + v.lv * 9 + q.vit * 11 + sum('hp'), atk: weak ? 0.30 : w.atk * (1 + v.lv * 0.032 + q.str * 0.044), sp: (weak ? 0.90 : 1) * w.sp * (1 + min(0.26, q.agi * 0.0075)), run: (weak ? 0.92 : 1) * (1 + min(0.18, q.agi * 0.006)), po: (weak ? 0.5 : 1) * w.po * (1 + q.str * 0.008), leech: 0, rage: 12, rageK: 1 + q.int * 0.012, mp: 90 + v.lv * 2 + q.int * 4, mpk: (1 + q.int * 0.02) * mul('mp'), gun: (1 + v.lv * 0.032 + q.str * 0.036) * mul('gun'), ammo: 5 + sum('ammo'), crit: weak ? 0 : 0.06 + min(0.34, q.sen * 0.009) + sum('crit'), parry: min(0.08, q.sen * 0.003) + sum('parry'), dodge: sum('dodge') || (q.agi >= 18 ? 1 : 0), exec: sum('exec'), low: mul('low'), soul: mul('soul'), regen: sum('regen'), air: 1, armor: mul('armor') * max(0.65, 1 - q.vit * 0.006), flask: v.pot };
}
export function give(type, id) { const v = G.inv; if (type === 'sword' && !v.swords.includes(id)) { v.swords.push(id); return SWORDS[id]; } if (type === 'charm' && !v.charms.includes(id)) { v.charms.push(id); const i = v.worn.indexOf(null); if (i >= 0) v.worn[i] = id; return CHARMS[id]; } if (type === 'skill') { v.sk[id] = max(v.sk[id] ?? 0, 1); if (!v.slot.includes(id)) { const i = v.slot.indexOf(null); if (i >= 0) v.slot[i] = id; } return SKILLS[id]; } return null; }
