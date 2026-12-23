// 발자취: 이룬 일을 기억한다. 0.5초마다 상태를 살펴 새로 이룬 것이 있으면 알린다
import { G } from './game.js'; import { SWORDS, CHARMS, NOTES } from './items.js';
export const FEATS = {
  gate: ['문은 안에서만 닫힌다', '공성 거인을 쓰러뜨린다'], bell: ['첫 종소리', '잠든 마을을 깨운다'], stag: ['마른 꽃 한 송이', '숲의 주인을 잠재운다'], ship: ['하늘에서 떨어진 배', '하늘 전함 흑일호를 떨어뜨린다'], mercy: ['사람을 먼저 보고', '포로를 놓아준다'], song: ['자장가', '어머니 용에게 노래를 불러 준다'], brother: ['집에 가자', '이안의 가면을 벗긴다'], sun: ['밤의 주인', '검은 해가 된 발로크를 쓰러뜨린다'], first: ['끝, 그리고', '결말을 하나 본다'], fly: ['약속', '아슈카를 타고 해까지 난다'], door: ['붉은 목도리', '팔 년 전의 겨울을 겪는다'], shot: ['통 값', '네아의 사격장에서 1500점을 넘긴다'], gallop: ['천 리를 달리는 말', '끝없는 다리에서 1500m를 달린다'], chime: ['불 켜진 왕도', '종을 쳐서 왕도의 창문에 불을 켠다'], clear: ['맑은 종소리', '그림자를 하나도 놓치지 않고 노래를 마친다'], names: ['모두의 이름', '로엔의 열두 사람 가운데 열 넘게 지킨다'], ends: ['네 갈래 길', '네 가지 결말을 모두 본다'], whole: ['하나도 잃지 않고', '기억을 하나도 태우지 않고 결말에 닿는다'],
  wings: ['불꽃 날개', '용의 분노를 처음 펼친다'], rank: ['용의 기세', '기세를 끝까지 올린다'], combo: ['멈추지 않는 검', '50 연격을 잇는다'], parry: ['거울 같은 칼날', '한 번도 맞지 않고 다섯 번 잇따라 쳐 낸다'], air: ['땅에 닿지 않게', '공중에서 여섯 번 잇따라 벤다'], sword: ['일곱 자루', '검을 모두 모은다'], charm: ['주렁주렁', '부적을 모두 모은다'], note: ['잊힌 글씨', '기록을 모두 줍는다'], a10: ['열 번째 물결', '투기장에서 물결 10을 넘는다'], a25: ['기억의 끝', '투기장에서 물결 25를 넘는다'], keg: ['한 방에 셋', '화약통 하나로 적 셋을 날린다'], keeper: ['문지기', '외전에서 여섯 번째 물결까지 문을 지킨다'], wait: ['발자국 두 쌍', '외전 「눈 속에서」를 끝까지 본다'], master: ['모두 익혔다', '연습장의 기술을 모두 해낸다'], rush: ['다섯 이름', '우두머리 연전에서 다섯을 이긴다'], ng: ['두 번째 여정', '한 번 끝낸 이야기를 다시 떠난다'], legend: ['전설', '전설 난이도로 결말에 닿는다'],
};
let store, got = {}, t = 0; export const init = s => { store = s; got = s.get('feats') ?? {}; }, have = () => got;
export const feat = id => { if (got[id] || !FEATS[id]) return; got[id] = 1; store.set('feats', got); G.ui?.item('feat', { n: FEATS[id][0], d: FEATS[id][1] }); };
export function tick(dt, now) {
  t += dt; if (t < 0.5) return; t = 0; const h = G.hero, r = G.run; if (!h || !r || !['play', 'camp', 'end'].includes(G.mode) || (G.cut && !now)) return;
  // 연출 중에는 알리지 않는다
  const f = r.flags ?? {}, v = G.inv; if (h.rage > 0) feat('wings'); if (h.rank >= 6) feat('rank'); if (h.hits >= 50) feat('combo'); if ((h.pstreak ?? 0) >= 5) feat('parry'); if ((h.airHits ?? 0) >= 6) feat('air'); if (r.arena) return;
  if (r.ch > 1) feat('gate'); if (r.ng) feat('ng'); if (f.village) feat('bell'); if (r.ch > 2) feat('stag'); if (r.ch > 3 || (r.ch === 3 && G.cp >= 2)) feat('ship'); if (f.mercy) feat('mercy'); if (f.serion) feat('song'); if (f.ian) feat('brother'); if (r.ch === 5 && G.cp >= 6) feat('sun'); if (v?.swords?.length >= Object.keys(SWORDS).length) feat('sword'); if (v?.charms?.length >= Object.keys(CHARMS).length) feat('charm'); if (v?.notes?.length >= Object.keys(NOTES).length) feat('note');
}
