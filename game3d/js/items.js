// 장비, 부적, 스킬, 성장. 숫자는 모두 여기 모아 둔다
import { G } from './game.js'; import { clamp, min, max } from './math.js';
export const SWORDS = {
  knight: { n: '기사단의 검', d: '왕국 기사가 처음 받는 검. 손에 익어 다루기 쉽다.', atk: 1, sp: 1, po: 1, c: [2.4, 2.9, 4.2], fx: '치우침 없는 검. 네 번 이어 벤다' },
  black: { n: '흑철 대검 카르둔', d: '흑철 기사가 쓰던 검을 깎아 만들었다. 막은 자세째로 부순다.', atk: 1.22, sp: 0.92, po: 1.55, c: [3.4, 1.2, 0.8], fx: '두 손으로 크게 세 번 벤다. 공격력 22%, 자세 피해 55% 증가' },
  bell: { n: '종지기의 검', d: '종을 녹여 벼렸다. 휘두를 때마다 낮게 운다.', atk: 1.08, sp: 1, po: 1.15, c: [4.2, 3.4, 1.6], fx: '무겁게 베고 돌아 벤다. 열 번째 타격마다 종소리가 둘레의 적을 비틀거리게 한다', bell: 10 },
  wolf: { n: '늑대 송곳니', d: '숲의 늑대왕에게서 얻은 이빨. 가볍고 사납다.', atk: 0.94, sp: 1.14, po: 0.85, c: [4.2, 0.7, 0.9], fx: '몸을 낮춰 다섯 번 몰아친다. 속도 14% 증가, 끝 두 번이 상처를 벌린다', bleed: 1 },
  storm: { n: '흑일호의 닻', d: '하늘 전함의 닻사슬로 만든 검. 아직 번개가 흐른다.', atk: 1.14, sp: 1.02, po: 1.1, c: [1.6, 2.6, 5.4], fx: '찌르고, 돌고, 솟구쳐 내리긋는다. 마무리에 번개가 옆 적에게 튄다', bolt: 1 },
  frost: { n: '세리온의 발톱', d: '어머니 용이 놓고 간 것. 쥐면 숨이 하얘진다.', atk: 1.2, sp: 1.04, po: 1.1, c: [1.4, 3.8, 5.2], fx: '춤추듯 돌며 벤다. 벤 적을 느리게 하고, 쌓이면 얼린다', frost: 1 },
  sun: { n: '검은 태양의 조각', d: '이안이 들던 검. 빛을 먹는다.', atk: 1.34, sp: 1.02, po: 1.2, c: [5.2, 0.5, 1.4], fx: '큰 베기와 두 번 찌르기를 섞는다. 공격력 34% 증가, 벨 때마다 체력이 조금 찬다', drain: 1 },
};
export const CHARMS = {
  oak: { n: '떡갈나무 부적', d: '최대 체력 +25', hp: 25 }, ember: { n: '잿불 부적', d: '용기가 40% 빨리 찬다', mp: 1.4 }, mirror: { n: '거울 조각', d: '쳐 내기 판정이 넉넉해진다', parry: 0.07 }, feather: { n: '까마귀 깃', d: '회피 뒤 틈이 짧고, 간발의 회피가 쉬워진다', dodge: 1 },
  powder: { n: '마른 화약', d: '총 피해 +35%, 탄 2발 더', gun: 1.35, ammo: 2 }, fang: { n: '붉은 송곳니', d: '치명타 확률 +15%', crit: 0.15 }, grave: { n: '묘지기의 동전', d: '처형하면 체력 25를 더 얻는다', exec: 25 }, crown: { n: '금 간 왕관', d: '체력이 40% 아래면 피해 +35%', low: 1.35 }, purse: { n: '행상인의 주머니', d: '영혼 조각을 40% 더 얻는다', soul: 1.4 }, flower: { n: '마른 꽃', d: '전투가 끝나면 체력이 조금씩 찬다', regen: 1 }, chain: { n: '끊긴 사슬', d: '공중 연계와 띄우기 피해 +30%', air: 1.3 }, iron: { n: '흑철 단추', d: '받는 피해 -15%', armor: 0.85 },
};
export const SKILLS = {
  wave: { n: '검기', d: '초승달 검기를 날린다. 줄지어 선 적을 꿰뚫는다.', cost: 25, up: ['검기가 하나 나간다', '검기가 두 번 나간다', '검기가 세 번, 불길이 남는다'] },
  whirl: { n: '회오리 베기', d: '돌면서 움직인다. 둘러싸였을 때.', cost: 35, up: ['1.1초 동안 돈다', '1.6초, 적을 끌어당긴다', '2.0초, 마지막에 모두 띄운다'] },
  flash: { n: '일섬', d: '눈 깜짝할 새 지나가며 벤다. 지나간 자리가 늦게 갈라진다.', cost: 40, up: ['한 줄을 벤다', '두 번 잇는다', '닿은 적의 자세를 크게 무너뜨린다'] },
  roar: { n: '용의 포효', d: '칼을 꽂아 둘레를 뒤흔든다. 막기도 총알도 부순다.', cost: 40, up: ['둘레 5m', '둘레 7m, 적이 오래 비틀거린다', '둘레 8m, 체력 20을 얻는다'] },
  storm: { n: '용골 난사', d: '돌면서 둘레의 적을 모두 쏜다.', cost: 35, up: ['12발', '16발, 급소를 자주 맞힌다', '20발, 탄이 터진다'] },
  field: { n: '잿불 장막', d: '발밑에 불의 고리를 깐다. 안에서는 적이 타고 렌은 낫는다.', cost: 45, up: ['5초', '7초, 더 뜨겁다', '9초, 안에서 피해 +20%'] },
  rise: { n: '승천', d: '불의 회오리로 둘레의 적을 띄우고 함께 솟는다. 바로 공중 연속기로 이어진다.', cost: 35, up: ['둘레 3m', '둘레 4m, 더 높이 띄운다', '둘레 5m, 불길이 남는다'] },
  scale: { n: '용의 비늘', d: '비늘이 몸을 돌며 피해를 대신 받는다. 깨질 때 터지며 되갚는다.', cost: 40, up: ['피해 45를 막는다', '피해 70, 시간이 다 돼도 터진다', '피해 100, 도는 비늘이 적을 벤다'] },
  echo: { n: '메아리 검', d: '잠시 뒤 잔상이 같은 자리를 한 번 더 벤다.', cost: 45, up: ['8초, 피해의 40%', '10초, 피해의 50%', '12초, 피해의 65%'] },
};
export const SHOTS = {
  bone: { n: '용골탄', d: '용의 뼛가루를 다져 만든 기본 탄. 곧고 빠르다.' }, scatter: { n: '산탄', d: '다섯 갈래로 퍼진다. 가까울수록 아프고 적을 밀어낸다.' }, pierce: { n: '관통탄', d: '줄지어 선 적을 모두 꿰뚫는다. 다음 발까지 조금 느리다.' }, ember: { n: '불씨탄', d: '맞은 적이 3초 동안 탄다.' },
};
// 길에서 줍는 기록. [제목, 글]
export const NOTES = {
  n1a: ['성벽 병사의 쪽지', '오늘도 해가 붉다. 대원수께서는 “곧 밤이 온다. 밤에게도 주인이 필요하다”고 하셨다. 무슨 뜻인지 아무도 묻지 못했다.'],
  n1b: ['빵집 문에 붙은 글', '당분간 쉽니다. 밀이 익지 않습니다. 햇볕이 돌아오면 첫 빵은 종지기 할아버지께.'],
  n1c: ['그을린 장부', '용골총 삼백 정, 용골탄 사만 발. 남은 용의 뼈: 없음. 장부의 마지막 줄에 누군가 덧붙였다. “그럼 이제 무엇으로 쏘지?”'],
  n2a: ['종지기의 일기', '종은 용의 울음을 흉내 낸 것이다. 할아버지의 할아버지가 그랬다. 사과하려고 만든 것이라고.'],
  n2b: ['묘비에 새긴 글', '여기 이름을 모르는 용 하나를 묻는다. 우리가 쏘았다. 미안하다.'],
  n2c: ['아이의 그림', '뿔에 꽃이 잔뜩 걸린 커다란 사슴. 구석에 삐뚤빼뚤 쓴 글씨. “숲 아저씨, 생일 축하해요.”'],
  n3a: ['기병의 편지', '어머니, 다리만 건너면 북쪽입니다. 로엔 님은 저희 이름을 다 외우십니다. 천 명을 전부요.'],
  n3b: ['흑일호 항해 일지', '고도 삼백. 해가 가까워지면 따뜻할 줄 알았다. 더 춥다.'],
  n4a: ['얼어붙은 탐험가의 수첩', '산맥이 아니었다. 전부 용이다. 서로를 감싸 안은 채로 굳어 있다. 알을 지키던 자세 그대로.'],
  n4b: ['돌에 새긴 옛 글', '용이 죽으면 불은 하늘로 돌아가 해를 데운다. 그러니 그들을 울게 하지 마라. 천 년이 춥다.'],
  n5a: ['왕의 마지막 일기', '나는 알고 있었다. 방아쇠를 당길 때마다 해가 식는다는 것을. 백성에게 말하지 못했다. 겁이 났다.'],
  n5b: ['발로크의 계산서', '백만 가운데 오십만. 숫자로 적으면 견딜 만하다. 그래서 나는 숫자만 보기로 했다.'],
};
// 모습: 발자취를 남기면 다른 이의 모습으로 싸울 수 있다. [이름, 글, 필요한 발자취, 어떻게]
export const SKINS = {
  hero: ['렌', '왕국 최연소 총기사.'], captain: ['단장', '문을 안에서 닫은 사람.', 'gate', '1장을 넘기면'], mirel: ['미렐', '왕도에는 종이 천 개나 있대요.', 'bell', '마을의 종을 울리면'], roen: ['로엔', '이름 천 개를 외우는 변경백.', 'mercy', '포로를 놓아주면'], ian: ['가면 기사', '눈 속에서 사흘을 기다린 아이.', 'brother', '이안의 가면을 벗기면'], valok: ['발로크', '숫자만 보기로 한 대원수.', 'sun', '검은 해를 쓰러뜨리면'], king: ['왕', '겁이 나서 말하지 못했다.', 'note', '기록을 모두 주우면'], nea: ['네아', '떠돌이 대장장이.', 'a10', '투기장 물결 10을 넘으면'],
};
export const UPS = { hp: { n: '심장', d: '최대 체력 +15', max: 8, cost: i => 60 + i * 45 }, atk: { n: '검', d: '공격력 +7%', max: 8, cost: i => 70 + i * 55 }, mp: { n: '용기', d: '용기 최대 +12, 조금 빨리 찬다', max: 5, cost: i => 60 + i * 60 }, gun: { n: '용골총', d: '총 피해 +12%', max: 5, cost: i => 50 + i * 50 }, flask: { n: '물약병', d: '물약 한 병 더', max: 3, cost: i => 120 + i * 140 } };
export const newInv = () => ({ swords: ['knight'], charms: [], sword: 'knight', worn: [null, null], sk: { wave: 1 }, slot: ['wave', null, null], up: { hp: 0, atk: 0, mp: 0, gun: 0, flask: 0 }, soul: 0, shots: ['bone'], shot: 'bone', notes: [] });
export const skillCost = l => [0, 90, 170, 280][l] ?? 0;
// 지금 장비로 계산한 능력치
export function stats() {
  const v = G.inv, X = v.ex ?? {}, w = SWORDS[v.sword] ?? SWORDS.knight, C = v.worn.map(c => CHARMS[c]).filter(Boolean), sum = k => C.reduce((s, c) => s + (c[k] ?? 0), 0), mul = k => C.reduce((s, c) => s * (c[k] ?? 1), 1);
  return { w, hp: 100 + v.up.hp * 15 + sum('hp') + (v.breath ? 20 : 0) + (X.hp ?? 0), atk: w.atk * (1 + v.up.atk * 0.07) * (1 + (X.atk ?? 0)), sp: w.sp * (1 + (X.sp ?? 0)), po: w.po * (1 + (X.po ?? 0)), leech: X.leech ?? 0, rage: 10 + (X.rage ?? 0), rageK: 1 + (X.rageK ?? 0), mp: 100 + v.up.mp * 12, mpk: (1 + v.up.mp * 0.08) * mul('mp') * (1 + (X.mp ?? 0)), gun: (1 + v.up.gun * 0.12) * mul('gun') * (v.heart ? 1.4 : 1) * (1 + (X.gun ?? 0)), ammo: 6 + sum('ammo') + (X.ammo ?? 0), crit: 0.06 + sum('crit') + (X.crit ?? 0), parry: sum('parry') + (X.parry ?? 0), dodge: sum('dodge'), exec: sum('exec'), low: mul('low'), soul: mul('soul'), regen: sum('regen'), air: mul('air'), armor: mul('armor') * Math.max(0.35, 1 - (X.armor ?? 0)), flask: 3 + v.up.flask };
}
export function give(type, id) { const v = G.inv; if (type === 'sword' && !v.swords.includes(id)) { v.swords.push(id); return SWORDS[id]; } if (type === 'charm' && !v.charms.includes(id)) { v.charms.push(id); const i = v.worn.indexOf(null); if (i >= 0) v.worn[i] = id; return CHARMS[id]; } if (type === 'skill') { v.sk[id] = max(v.sk[id] ?? 0, 1); if (!v.slot.includes(id)) { const i = v.slot.indexOf(null); if (i >= 0) v.slot[i] = id; } return SKILLS[id]; } if (type === 'shot') { v.shots ??= ['bone']; if (v.shots.includes(id)) return null; v.shots.push(id); v.shot = id; return SHOTS[id]; } return null; }
