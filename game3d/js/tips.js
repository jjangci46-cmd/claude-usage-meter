// 불러오는 동안 보여 줄 한 줄. 아직 모를 만한 것부터
const TIPS = [
  '금빛으로 번쩍이면 Q로 쳐 낸다. 붉은빛은 막을 수 없으니 스페이스로 비켜선다.',
  '같은 공격만 되풀이하면 적이 읽고 받아친다. 왼쪽 클릭 사이에 오른쪽 클릭을 섞는다.',
  '오른쪽 클릭을 누르고 있으면 검마다 다른 기술이 나간다.',
  '맞기 직전에 피하면 잠깐 시간이 느려진다. 그때가 벨 때다.',
  '적의 자세가 무너지면 가까이서 왼쪽 클릭. 처형하면 체력이 돌아온다.',
  'T로 검을 바꿔 쥔 뒤의 첫 공격은 훨씬 아프다.',
  '붉은 공격을 모으는 적에게 총을 쏘면 공격이 끊긴다.',
  '적을 띄운 뒤 왼쪽 클릭을 이으면 공중에서 계속 벤다.',
  'E, 용의 발톱은 멀리 있는 적에게 단숨에 날아간다.',
  'F로 기억을 태우면 강해진다. 태운 기억은 돌아오지 않고, 이야기가 달라진다.',
  '용의 분노가 가득 차면 V. 등에서 불꽃 날개가 돋는다.',
  '벽가의 나무통과 얼음은 부술 수 있다. 가끔 영혼 조각이 나온다.',
  '한참 길을 헤매면, 잿불이 가야 할 쪽으로 흘러 준다.',
  '방패병은 오른쪽 클릭으로 방패부터 깨뜨린다.',
  '물약은 싸우는 중에도 C로 마신다. 다만 그동안은 빈틈이 생긴다.',
  'Tab 키나 휠 클릭으로 적 하나를 놓치지 않고 바라본다.',
  '단장이 말했다. 총은 마지막에 뽑는 거라고. 그 전에 사람을 먼저 보라고.',
  '로엔은 병사 천 명의 이름을 외운다. 틀린 적은 한 번뿐이라고 한다.',
];
let t0 = -1e9, i = Math.floor(Math.random() * TIPS.length);
export const tip = () => { const n = performance.now(); if (n - t0 < 5200) return; t0 = n; const e = document.querySelector('#load small'); if (e) e.textContent = TIPS[i++ % TIPS.length]; };
// 지난 이야기: 첫 화면에서 이어 하거나 장을 골라 시작할 때, 검은 화면에 잠깐 들려준다. 아무 키나 누르면 넘어간다
const PAST = {
  2: ['왕도의 문은 안에서 열렸다. 연 사람은 대원수 발로크.', '렌은 죽어 가는 왕에게서 마지막 용의 총, 아슈카를 받았다.', '단장은 홀로 안에 남아 문을 닫았다. 문은 안에서만 닫히니까.'],
  3: ['종이 멈춘 숲에서 종지기의 손녀 미렐을 만났다.', '함께 종을 울리자 잿빛 저주가 물러나고 마을이 깨어났다.', '미렐은 종이 천 개나 있다는 왕도까지 따라오기로 했다.'],
  4: ['변경백 로엔의 기병들과 다리를 달려 하늘 전함을 떨어뜨렸다.', '그 앞을 가면 쓴 기사가 막아섰다. 렌과 같은 검을 쓰는 사람이었다.', '해가 식는 까닭을 알려면 북쪽, 용의 무덤으로 가야 한다.'],
  5: ['해는 첫 번째 용의 심장이었다. 용이 죽을 때마다 그 불로 데워지던.', '사람은 그 불을 총에 넣어 땅에다 쏘았다. 남은 용은 이제 하나뿐이다.', '그 하나를 손에 들고, 렌은 발로크가 기다리는 왕성으로 돌아왔다.'],
};
export async function past(ch) {
  const T = PAST[ch], L = document.querySelector('#load'); if (!T || !L) return; const b = document.createElement('div'); b.id = 'past'; b.append(Object.assign(document.createElement('b'), { textContent: '지난 이야기' }), ...T.map(t => Object.assign(document.createElement('p'), { textContent: t })), Object.assign(document.createElement('small'), { textContent: '아무 키나 누르면 시작한다' })); L.classList.add('told'); L.classList.remove('off'); L.append(b);
  await new Promise(r => { const end = e => { if (e) { if (performance.now() - t < 350) return; e.preventDefault(); e.stopImmediatePropagation(); } clearTimeout(q); removeEventListener('keydown', end, true); removeEventListener('mousedown', end, true); r(); }, t = performance.now(), q = setTimeout(() => end(), 14000); addEventListener('keydown', end, true); addEventListener('mousedown', end, true); });
  L.classList.add('off'); setTimeout(() => { b.remove(); L.classList.remove('told'); }, 900);
}
