'use strict';
/* 이야기: 구간 배치, 대사, 선택과 결말 */

/* ── 연출 도구 ─────────────────────────────── */
const say = (who, text) => UI.say(who, text);
const choose = list => UI.choose(list);
const hint = (key, touch, f) => UI.hint(inputKind === 'touch' ? touch : key, f);
const until = fn => new Promise(ok => S.waits.push({ fn, ok }));
const wait = f => { const t = S.t + f; return until(() => S.t >= t); };
const mem = id => run().mem[id];
const flag = id => run().flags[id];
const setFlag = (id, v = true) => { run().flags[id] = v; };
const memLeft = () => MEMORIES.filter(m => mem(m.id)).length;
function cut(on) { S.cut = !!on; UI.letter(on); clearInput(); P.vx = 0; P.auto = 0; P.atk = null; if (on) S.shots = S.shots.filter(s => s.own === 'n'); if (!on) S.look = undefined; }
function npc(k, x, o = {}) { const n = { k, x, y: Math.min(groundY(x), 300), f: -1, ...o }; S.npcs.push(n); return n; }
function fade(to, f = 30, col = '#000000') { S.fade.to = to; S.fade.spd = 1 / f; S.fade.col = col; return until(() => Math.abs(S.fade.a - to) < 0.01); }
async function walkTo(x) { const d = Math.sign(x - P.x) || 1, end = S.t + 240; P.auto = d; await until(() => (P.x - x) * d >= 0 || S.t > end); P.auto = 0; P.vx = 0; }
const cleared = list => until(() => list.every(e => e.dead || e.gone || e.type === 'block'));
/* 구역을 잠근다. 구역 밖에 있던 적은 물러난다 */
function ring(x0, x1) { S.lock = [x0, x1]; for (const e of S.ents) if (!e.boss && (e.x < x0 || e.x > x1)) { if (Math.abs(e.x - (x0 + x1) / 2) < 900) e.gone = true; } }
async function arena(x0, x1, sets) {
  ring(x0, x1); S.arena = 1; Snd.combat = true;
  for (const set of sets) {
    const list = set.map((ty, i) => {
      const side = i % 2 ? 1 : -1; let x = side > 0 ? x1 - 20 - i * 9 : x0 + 20 + i * 9;
      if (Math.abs(x - P.x) < 50) x = side > 0 ? x0 + 24 : x1 - 24;
      const fly = ty === 'crow'; return spawn(ty, x, fly ? 60 : undefined, { spawn: 26 + i * 12, wake: true });
    });
    await cleared(list);
    if (flag('village') && L.id === 5) { Snd.sfx('bell', 1.5); P.hp = Math.min(P.max, P.hp + 18); P.heal = 30; }
    await wait(24);
  }
  S.lock = null; S.arena = 0;
}
function award(i) { const r = run(); if (r.cp < i) { r.cp = i; saveMeta(); } }

/* ── 보스 소환 ─────────────────────────────── */
const mkGiant = x => boss('공성 거인, 문을 먹는 자', 720, { x, y: 180, behind: true, keep: true, think: thinkGiant, draw: drawGiant, f1: { x: x - 74, y: 128 }, f2: { x: x + 58, y: 146 }, camX: x - 90, aim: e => ({ x: e.x - 6, y: 92 }), boxes: e => [{ x: e.x - 26, y: 74, w: 40, h: 38, k: 1 }, { x: e.x - 20, y: 24, w: 40, h: 32, k: 0.8 }, { x: e.f1.x - 19, y: e.f1.y - 18, w: 38, h: 36, k: 0.75 }] });
const mkStag = x => boss('뿔 달린 밤', 1150, { x, y: 180, w: 40, h: 70, think: thinkStag, draw: (g, e, t) => { if (e.st === 'jump' && e.t < 72 && e.t > 20) box(g, e.x - 24, 178, 48, 3, '#0f1a1a'); beast(g, { x: e.x, y: e.y, f: e.f, s: 3.3, ph: e.ph, mv: e.mv, t, head: e.head, rear: e.rear }, FOE_LOOK.stag); }, aim: e => ({ x: e.x, y: e.y - 48 }), boxes: e => [{ x: e.x - 30, y: e.y - 66, w: 60, h: 62, k: 1 }, { x: e.x + (e.f > 0 ? 16 : -56), y: e.y - 92, w: 40, h: 50, k: 1.25 }] });
const mkAirship = () => boss('하늘 전함 흑일호', 1200, { x: S.cam.x + VW + 160, y: 50, think: thinkAirship, draw: drawAirship, aim: e => ({ x: e.x - 6, y: e.y + 22 }), boxes: e => [{ x: e.x - 92, y: e.y - 26, w: 184, h: 54, k: 1 }, { x: e.x - 54, y: e.y + 28, w: 104, h: 26, k: 1.3 }] });
const mkDragon = x => boss('뼈의 어머니, 세리온', 1400, { x, y: 60, think: thinkDragon, draw: drawDragon, floor: 1400 * 0.38, sp: Array.from({ length: 19 }, (_, i) => ({ x: x + i * 12, y: 60 })), aim: e => ({ x: e.sp[0].x + e.f * 6, y: e.sp[0].y }), boxes: e => [{ x: e.sp[0].x - 22, y: e.sp[0].y - 16, w: 46, h: 32, k: 1.1 }, ...[2, 4, 6, 8].map(i => ({ x: e.sp[i].x - 9, y: e.sp[i].y - 9, w: 18, h: 18, k: 0.55 }))] });
const drawKnight = look => (g, e, t) => {
  const o = { x: e.x, y: e.y, f: e.f, t, ph: e.ph, mv: e.mv, air: !e.on, arm: 0.6, wa: -0.1, s: e.s || 1.08 }, w = e.st;
  const c = w === 'combo' ? e.t % 26 : 0, v = w === 'cleave' ? e.t % 48 : 0;
  if (w === 'dash') { const go1 = e.t > 22; o.arm = go1 ? 0 : -2.4; o.wa = go1 ? 0 : 2.8; o.lean = go1 ? 1.1 : 0.4; }
  if (w === 'combo') { o.arm = c < 14 ? -2.2 : 0.6; o.wa = c < 14 ? -2.7 : 0.8; o.lean = c < 14 ? -0.4 : 0.7; }
  if (w === 'cleave') { o.arm = v < 28 ? -2.4 : 0.8; o.wa = v < 28 ? -2.9 : 0.7; o.lean = v < 28 ? -0.6 : 0.9; }
  if (w === 'charge') { o.arm = 0.1; o.wa = e.t < 30 ? -0.5 : 0; o.lean = e.t < 30 ? -0.4 : 1.1; }
  if (w === 'volley') { o.wep = 'gun'; o.arm = 0; o.wa = 0; o.arm2 = 0.3; }
  if (w === 'parry') { o.arm = -0.5; o.wa = -1.9; o.cr = 0.3; if (e.t % 8 < 4) glow(g, e.x + e.f * 8, e.y - 20, 14, '#ffffff', 1); }
  if (w === 'counter') { o.arm = e.t > 4 ? 0.3 : -1.4; o.wa = e.t > 4 ? 0.2 : -2; o.lean = 0.8; }
  if (w === 'plunge') { o.arm = 1.2; o.wa = 1.5; }
  if (w === 'pillars' || w === 'orbs') { o.arm = -1.4; o.wa = -1.5; o.arm2 = -1.2; }
  if (e.ghost && Math.abs(e.vx) > 2) { FLASH = '#5a141c'; human(g, { ...o, x: e.x - e.vx * 3 }, look); FLASH = null; }
  human(g, o, look);
  if ((w === 'combo' && c >= 14 && c < 21) || (w === 'cleave' && v >= 28 && v < 37) || (w === 'counter' && e.t > 4 && e.t < 13)) { const R = (e.s || 1) > 1.2 ? 50 : 32, m = a => (e.f > 0 ? a : Math.PI - a); crescent(g, e.x, e.y - 16 * (e.s || 1), R, m(-1.9), m(0.9), R * 0.3, '#ff4a30'); crescent(g, e.x, e.y - 16 * (e.s || 1), R, m(-1), m(0.9), R * 0.18, '#fff0dc'); }
};
const mkIan = (x, hp, floor) => boss('가면 기사', hp, { x, y: 180, w: 13, h: 26, floor, think: thinkIan, guard: ianGuard, draw: drawKnight(FOE_LOOK.ian) });
const mkValok = x => boss('대원수 발로크', 1100, { x, y: 180, w: 18, h: 36, s: 1.35, think: thinkValok, draw: drawKnight(FOE_LOOK.valok) });
const mkGod = x => boss('발로크, 검은 태양의 왕', 1600, { x, y: 180, y0: 70, behind: true, keep: true, camX: x, think: thinkGod, draw: drawValokGiant, f1: { x: x - 118, y: 126 }, f2: { x: x + 118, y: 126 }, aim: e => ({ x: e.x, y: e.y0 + 14 }), boxes: e => [{ x: e.x - 36, y: e.y0 - 22, w: 72, h: 80, k: 1 }, { x: e.f1.x - 22, y: e.f1.y - 20, w: 44, h: 40, k: 0.8 }, { x: e.f2.x - 22, y: e.f2.y - 20, w: 44, h: 40, k: 0.8 }] });
const fallen = e => until(() => e.dead);

const mirelFollows = () => npc('mirel', P.x - 24, { s: 0.82, follow: 26 });

/* ── 구간 ─────────────────────────────────── */
const LEVELS = [
  /* 1장 */
  () => ({
    id: 0, theme: 'siege', song: 'siege', len: 2560,
    ground: [[-400, 1460, 180], [1502, 1900, 180], [1900, 1990, 166], [1990, 3200, 180]],
    plats: [[520, 142, 58], [1590, 142, 60], [1700, 108, 60], [2100, 138, 50]],
    props: [['banner', 70], ['torch', 200], ['swords', 300], ['barrel', 420], ['barrel', 434], ['torch', 560], ['banner', 700], ['statue', 930], ['torch', 1080], ['banner', 1240], ['swords', 1400], ['torch', 1560], ['grave', 1640], ['banner', 1940], ['torch', 2060], ['gate', 2500]],
    foes: [['soldier', 330], ['soldier', 480], ['soldier', 540], ['rifle', 590, 142], ['rifle', 700], ['soldier', 760], ['soldier', 790]],
    cps: [{ x: 60 }, { x: 850 }, { x: 990, manual: true }, { x: 1840 }],
    start(cp) { S.gun = cp >= 2; },
    ev: [
      { x: 0, cp: 1, async run() {
        cut(1); S.fade.a = 1; Snd.play('sad');
        await UI.narr(['천 년 전, 사람은 마지막 용까지 모두 죽였다.', '그리고 그 뼈를 빻아 화약을 만들었다.', '성벽이 서고, 총이 노래하고, 왕국이 태어났다.', '아무도 묻지 않았다.\n용이 사라진 하늘에서, 해는 왜 해마다 조금씩 식어 가는지.']);
        const c = npc('captain', 104, { f: -1 }); S.pose = { cr: 1.6, lean: 0.9 };
        Snd.play('siege'); shake(9); Snd.sfx('boom'); fade(0, 60); await UI.card('제1장', '불타는 성문');
        await say('captain', '렌! 일어나라. 아직 네가 죽을 차례가 아니다.'); S.pose = null;
        await say('ren', '단장님… 성문은요?');
        await say('captain', '열렸다. 부서진 게 아니야. 안에서 열어 줬다.');
        await say('captain', '발로크 대원수다. 왕국군 절반이 그자의 것이고, 나머지 절반은 지금 불타고 있지.');
        await say('captain', '왕께서 석상 광장에 계신다. 길을 뚫어라. 여긴 내가 맡으마.');
        c.to = -60; await wait(20); cut(0);
        hint('A D 로 이동, 스페이스로 점프', '왼쪽 패드로 이동, 오른쪽 단추로 점프', 260);
      } },
      { x: 235, cp: 1, async run() { hint('J 로 검을 휘두른다. 세 번 이으면 크게 벤다', '“검”을 세 번 이으면 크게 벤다', 300); } },
      { x: 590, cp: 1, async run() { hint('Shift 로 구른다. 붉은 조준선이 굵어지면 피하거나, 날아오는 탄을 검으로 쳐 내라', '“회피”로 구른다. 날아오는 탄은 “검”으로 쳐 낼 수 있다', 380); } },
      { x: 915, cp: 2, async run() {
        cut(1); Snd.combat = false; const k = npc('king', 962, { pose: { cr: 1.5, lean: -0.7, arm: 1.2 }, f: -1 });
        await walkTo(934); S.look = 960;
        await say('king', '총기사인가… 가까이 오게. 눈이 잘 보이지 않는군.');
        await say('ren', '폐하, 곧 의무관을 불러오겠습니다.');
        await say('king', '늦었네. 해와 마찬가지로. …올겨울이 유난히 길다고 생각한 적 없나?');
        await say('king', '해가 죽어 가고 있네. 우리가 죽였지. 천 년에 걸쳐, 방아쇠를 당길 때마다 조금씩.');
        await say('king', '이걸 가져가게. 마지막 용의 뼈로 만든 총일세. 아니… 마지막 용, 그 자체지.');
        k.pose = { cr: 1.9, lean: -1.4, arm: 1.5 }; S.gun = true; P.gunT = 200; P.ang = -0.5; flash(0.8, '#ff9a3c'); Snd.sfx('roar', 1.2); shake(6); burst(P.x + 10, P.y - 20, 30, EMBERS, { v: 3 });
        await UI.item('용골총 아슈카', '용의 뼈를 깎아 만든 총. 안쪽에서 무언가 숨을 쉰다.');
        await say('ashka', '…또 사람 손이군. 이번 손은 떨고 있네.');
        await say('ren', '총이… 말을 했다?');
        await say('ashka', '총이 아니라 아슈카다. 네 왕이 내 뼈를 깎아 이 꼴로 만들었지. 인사는 나중에 하고, 뒤에 셋.');
        award(2); cut(0);
      } },
      { x: 985, cp: 3, async run() {
        hint('K 또는 마우스 왼쪽으로 쏜다. 검으로 베면 탄이 한 발씩 찬다', '“총”을 누르고 있으면 가까운 적을 쏜다. 검으로 베면 탄이 찬다', 420);
        await arena(960, 1400, [['soldier', 'soldier', 'soldier'], ['rifle', 'soldier', 'crow', 'crow']]);
        cut(1); Snd.combat = false;
        await say('ashka', '떨면서도 맞히는군. 좋아, 하나 더 알려 주지.');
        await say('ashka', '보통 총알은 납이다. 하지만 난 더 뜨거운 것도 쏠 수 있어. 네 기억.');
        await say('ashka', '하나를 태우면 하늘이 한 번 갈라진다. 대신 그건 영영 돌아오지 않아.');
        await say('ashka', '겁주려는 게 아니야. 전 주인은 마지막에 자기 딸을 못 알아봤거든. 그래서 미리 말해 두는 거다.');
        cut(0); hint('F 로 기억을 태운다. 다섯 개뿐이고, 태운 기억은 이야기에서도 사라진다', '“기억”으로 기억을 태운다. 다섯 개뿐이고, 태운 기억은 이야기에서도 사라진다', 420);
      } },
      { x: 1660, cp: 3, async run() {
        await arena(1512, 1890, [['rifle', 'soldier', 'bomber', 'soldier'], ['shield', 'crow', 'soldier', 'crow'], ['shield', 'rifle', 'shield', 'bomber']]); hint('방패병은 검 세 번째 베기로 자세를 무너뜨린다', '방패병은 “검” 세 번째 베기로 무너뜨린다', 240);
      } },
      { x: 2070, cp: 9, async run() {
        ring(2030, 2450); cut(1); S.look = 2330; Snd.play(null);
        for (let i = 0; i < 3; i++) { Snd.sfx('thud'); shake(7 + i * 3); await wait(38); }
        const e = mkGiant(2380); e.sink = 170; Snd.sfx('roar', 0.6); await until(() => { e.sink = Math.max(0, e.sink - 2); shake(3); return e.sink <= 0; });
        await say('ashka', '공성 거인. 성을 부수라고 만든 것이 성보다 커졌군.');
        await say('ashka', '가슴의 화로를 쏴. 주먹이 땅에 박히면 그땐 베어도 좋다.');
        cut(0); Snd.play('boss'); await fallen(e);
        ring(2030, 2450); cut(1); Snd.play('sad'); await until(() => { e.sink += 1.6; shake(3); if (S.t % 4 === 0) burst(e.x + rnd(-40, 40), 150, 6, ['#9a6a5c', '#4b3f50', '#ff9a3c'], { v: 3 }); return e.sink > 190; }); e.hide = true;
        const c = npc('captain', P.x - 90, { f: 1, to: P.x - 30 }); P.f = -1; S.look = P.x; await wait(60);
        await say('captain', '…잘했다. 이제 가라. 북쪽 숲으로.'); await say('ren', '같이 가요.');
        await say('captain', '문은 누군가 닫아야 하고, 이 문은 안에서만 닫힌다.');
        await say('captain', '렌. 총은 마지막에 뽑아라. 사람을 먼저 보고. 그것만 기억하면, 넌 내 기사다.');
        c.to = P.x - 240; await wait(40); await fade(1, 50); S.npcs.length = 0;
        await UI.narr(['등 뒤에서 성문이 닫혔다.\n렌은 돌아보지 않았다. 돌아보면 달려갈 것 같아서.', '성벽 위에서 대원수 발로크가 외쳤다.\n“밤을 두려워 마라. 내가 새로운 해가 되어 주겠다.”', '그의 곁에는 흰 가면을 쓴 기사가 서 있었다.', '그날 아침, 해는 검게 떴다.']);
        nextLevel();
      } },
    ],
  }),

  /* 2장 */
  () => ({
    id: 1, theme: 'forest', song: 'forest', len: 2960,
    ground: [[-400, 420, 180], [420, 540, 166], [540, 640, 180], [684, 1180, 180], [1222, 1330, 168], [1372, 1470, 180], [1470, 2240, 180], [2290, 3400, 180]],
    plats: [[660, 146, 44], [1180, 138, 50], [1330, 132, 48], [1640, 138, 60], [1900, 138, 60], [2240, 146, 54], [2520, 138, 56], [2800, 138, 56]],
    props: [['grave', 90], ['stump', 230], ['grave', 260], ['stump', 580], ['swords', 760], ['stump', 1010], ['grave', 1270], ['stump', 1420], ['grave', 1530], ['bell', 1780], ['house', 1990], ['house', 2070], ['house', 2150], ['stump', 2340], ['bones', 2440], ['grave', 2900]],
    foes: [['crow', 300, 80], ['wolf', 420], ['wolf', 500], ['crow', 600, 70], ['soldier', 1290], ['crow', 1300, 60], ['wolf', 1430], ['soldier', 1450], ['shield', 1540], ['wolf', 2050], ['wolf', 2100], ['bomber', 2180], ['wolf', 2330], ['crow', 2380, 60], ['soldier', 2360]],
    cps: [{ x: 50 }, { x: 1110 }, { x: 1590 }, { x: 2400 }],
    start(cp) { if (cp >= 1) mirelFollows(); if (cp >= 3 && flag('village')) L.props.filter(p => p[0] === 'house').forEach(p => (p.lit = true)); },
    ev: [
      { x: 0, cp: 1, async run() {
        cut(1); await UI.card('제2장', '종이 울리지 않는 숲');
        await say('ren', '조용하다. 새도 없어.');
        await say('ashka', '재가 내리면 새가 먼저 떠난다. 그다음은 사슴, 그다음은 사람이지. 못 떠난 것들은… 변한다.');
        cut(0);
      } },
      { x: 780, cp: 1, async run() {
        ring(720, 1100); cut(1); const m = npc('mirel', 960, { s: 0.82, f: 1 }); S.look = 930; await wait(30);
        await say('mirel', '오지 마! 난 맛없어! 종만 치고 살아서 완전 질기다고!'); cut(0);
        await arena(720, 1100, [['wolf', 'wolf', 'wolf'], ['wolf', 'crow', 'wolf', 'crow']]);
        cut(1); Snd.combat = false; m.f = P.x > m.x ? 1 : -1;
        await say('mirel', '…살았다. 고마워요, 기사님. 난 미렐, 저 탑의 종지기예요.');
        await say('mirel', '할아버지가 그랬어요. 종이 울리면 재가 물러난대요. 그런데 종이 멈췄고, 할아버지는 종을 보러 올라가서… 안 내려왔어요.');
        await say('ashka', '용이 울던 소리를 흉내 낸 종이다. 사람들은 잊었겠지만.');
        await say('mirel', '방금 총이 말했어요?'); await say('ren', '익숙해질 거야.');
        m.follow = 26; cut(0);
      } },
      { x: 1740, cp: 3, async run() {
        cut(1); await walkTo(1772);
        await say('mirel', '여기예요. 종을 울리면 마을 사람들이 깨어나 피난할 수 있어요. 대신… 숲의 모든 게 소리를 듣고 몰려와요.');
        await say('ashka', '조용히 지나갈 수도 있다. 갈 길이 멀어.');
        const c = await choose([{ t: '종을 울린다. 마을을 깨우자.' }, { t: '조용히 지나간다. 더 큰 일이 남았다.' }]);
        const bell = L.props.find(p => p[0] === 'bell');
        if (c === 0) {
          bell.swing = 1; for (let i = 0; i < 3; i++) { Snd.sfx('bell'); shake(2); await wait(46); }
          await say('mirel', '와요! 사방에서!'); cut(0);
          await arena(1560, 2010, [['soldier', 'wolf', 'soldier', 'wolf'], ['shield', 'rifle', 'crow', 'crow'], ['wolf', 'shield', 'soldier', 'rifle']]);
          cut(1); setFlag('village'); saveMeta(); for (const p of L.props) if (p[0] === 'house') { p.lit = true; Snd.sfx('ok'); await wait(24); }
          await say('mirel', '봐요, 마을에 불이 켜졌어요. 하나, 둘… 전부 다요!'); bell.swing = 0;
        } else {
          setFlag('village', false); await say('mirel', '…알겠어요. 기사님도 이유가 있겠죠.');
          await UI.narr(['뒤쪽 어둠 속에서, 창문 하나가 꺼지는 것이 보였다.']);
        }
        cut(0);
      } },
      { x: 2560, cp: 9, async run() {
        ring(2480, 2900); cut(1); Snd.play(null); const n = S.npcs.find(q => q.k === 'mirel'); if (n) { n.follow = 0; n.to = 2500; }
        S.look = 2760; const e = mkStag(2800); e.hp = e.max; Snd.sfx('roar', 1.1); shake(8); await wait(50);
        await say('mirel', '숲의 주인이에요. 원래는 아이들이 뿔에 꽃을 걸어 주던 사슴인데…');
        await say('ashka', '검은 해가 저걸 껍데기로 만들었군. 달려들면 몸을 굴려 지나가.');
        if (n) n.hide = true; cut(0); Snd.play('boss'); await fallen(e);
        cut(1); Snd.play('sad'); burst(e.x, 140, 60, ['#f4efcf', '#fff', '#93a596'], { v: 3, l: 80, g: -0.02 }); await wait(70);
        await UI.narr(['사슴은 재가 되어 흩어졌다.\n뿔이 있던 자리에, 마른 꽃 한 송이가 떨어졌다.']);
        if (n) { n.hide = false; n.x = P.x - 40; n.f = 1; } P.f = -1; S.look = P.x;
        await say('mirel', '나도 갈래요. 종지기는 종이 있는 곳이 집인데, 왕도에는 종이 천 개나 있대요.');
        await say('ren', '거긴 지금 세상에서 제일 위험한 곳이야.'); await say('mirel', '그러니까 종을 쳐야죠.');
        nextLevel();
      } },
    ],
  }),

  /* 3장: 돌격 */
  () => ({
    id: 2, theme: 'plain', song: 'ride', len: 1e7, ground: [[-1e4, 1e7, 180]], plats: [], props: [['banner', 60], ['banner', 210], ['swords', 330]], foes: [],
    cps: [{ x: 90 }, { x: 90, manual: true }],
    tick() { for (const n of S.npcs) if (n.at !== undefined) { n.x = S.cam.x + n.at + Math.sin(S.t / 46 + n.seed) * 12; n.y = 180; } },
    ev: [{ x: 0, cp: 9, async run() {
      const again = run().cp >= 1, roen = npc('roen', 150, { horse: true, still: !again, seed: 1 }), men = [0, 1, 2].map(i => npc('soldier', 20 + i * 34, { horse: true, still: !again, seed: i * 2 + 2 }));
      S.rideReady = true; S.ride = true; S.base = S.cam.x; S.sv = 0;
      if (!again) {
        cut(1); await UI.card('제3장', '천 기의 돌격');
        await say('roen', '총기사가 하나라도 남아 있었군. 변경백 로엔이다. 말 천 필과, 곧 무너질 다리를 갖고 있지.');
        await say('ren', '다리 끝에는 뭐가 있습니까?');
        await say('roen', '발로크의 하늘 전함. 그걸 떨어뜨리지 못하면 북쪽 용의 무덤은 꿈도 못 꾼다.');
        await say('ashka', '무덤이라. 천 년 만에 집에 가는군.');
        await say('roen', '전 기병, 앞으로! 해가 없으면 우리가 횃불이 된다. 돌격!'); Snd.sfx('card');
      }
      cut(0); men.forEach((n, i) => { n.still = false; n.at = -10 + i * 26; }); roen.still = false; roen.at = 34;
      for (let i = 1; i <= 30; i++) { S.sv = 3.2 * (i / 30); await wait(1); }
      const wave = async list => { const all = []; for (const [ty, side, d] of list) { await wait(d || 12); all.push(spawn(ty, S.cam.x + (side ? VW + 36 : -36), 180, { wake: true, seed: side ? 1.5 + rnd(0.4) : 0.5 + rnd(0.4), noAim: ty === 'block' })); } await cleared(all); await wait(50); };
      if (!again) {
        hint('달리면서 싸운다. 장애물은 스페이스로 뛰어넘고, Shift 로 앞질러라', '장애물은 “점프”로 넘고, “회피”로 앞질러 나간다', 300);
        await wave([['rider', 1], ['block', 1, 60], ['rider', 0, 50]]);
        await wave([['block', 1], ['block', 1, 55], ['rider', 1, 30], ['rider', 0, 30], ['block', 1, 70]]);
        await say2('roen', '좋아! 뒤처지지 마라, 총기사!');
        await wave([['rider', 0], ['rider', 1], ['block', 1, 70], ['rider', 1, 20], ['block', 1, 60], ['block', 1, 34]]);
        await wave([['block', 1], ['rider', 0, 10], ['rider', 1, 10], ['block', 1, 80], ['rider', 0, 10], ['rider', 1, 30]]);
        await say2('ashka', '바람이 좋군. 날개가 있던 시절 같아.');
        for (let i = 0; i < 6; i++) { lob(S.cam.x + VW + 20, 0, S.cam.x + 60 + i * 34, { T: 60, parry: true }); Snd.sfx('eshot'); await wait(26); }
        await wave([['block', 1], ['block', 1, 40], ['block', 1, 40], ['rider', 1, 10], ['rider', 1, 20]]);
        await say2('roen', '다리가 무너진다! 멈추지 마라!'); shake(8); Snd.sfx('boom');
        for (let i = 0; i < 10; i++) { zone({ kind: 'spike', x: S.cam.x + VW * 0.5 + 100 + (i % 3) * 60, w: 22, h: 44, warn: 34, live: 12, dmg: 12 }); shake(4); await wait(22); }
        await wave([['rider', 0], ['rider', 1], ['rider', 0, 30], ['block', 1, 50], ['rider', 1, 10], ['block', 1, 50], ['rider', 1, 10]]);
        award(1); P.hp = Math.min(P.max, P.hp + 50); P.flask = P.maxFlask; UI.toast('봉화를 밝혔다');
      }
      cut(1); Snd.sfx('roar', 0.5); shake(8); const e = mkAirship(); e.rx = VW + 170; await until(() => { e.rx = lerp(e.rx, VW * 0.64, 0.025); e.x = S.cam.x + e.rx; return e.rx < VW * 0.72; });
      await say('roen', '저기다. 하늘 전함! 포탄은 맞받아치면 놈들에게 돌아간다!');
      cut(0); Snd.play('boss'); await fallen(e);
      cut(1); Snd.play('sad'); for (let i = 0; i < 9; i++) { burst(S.cam.x + e.rx + rnd(-90, 90), 50 + rnd(-20, 40) + i * 5, 20, EMBERS, { v: 4, l: 50, s: 5 }); Snd.sfx('boom'); shake(10); await wait(12); }
      await fade(1, 40, '#ffd9a0'); nextLevel();
    } }],
  }),

  /* 3장: 잔해 */
  () => ({
    id: 3, theme: 'plain', song: null, len: 900, ground: [[-400, 1600, 180]], plats: [], props: [['swords', 120], ['wreck', 620], ['swords', 420], ['banner', 760]], foes: [], cps: [{ x: 150 }],
    ev: [{ x: 0, cp: 9, async run() {
      ring(120, 540); cut(1); S.fade.a = 1; S.fade.col = '#ffd9a0'; fade(0, 60); S.look = 330; const e = mkIan(420, 560, 170); e.think = () => {}; await wait(50);
      await say('ian', '…총기사. 아직 살아 있었나.'); await say('ren', '비켜. 북쪽으로 가야 해.'); await say('ian', '용의 무덤에? 거긴 답이 없다. 나도 이미 찾아봤어.');
      await say('ashka', '조심해라. 저 검은 네 검과 같은 데서 배웠다.');
      e.think = thinkIan; go(e, 'idle'); cut(0); Snd.play('duel'); hint('가면 기사가 자세를 잡고 빛날 때는 공격하지 마라. 되받아친다', '가면 기사가 자세를 잡고 빛날 때는 공격하지 마라. 되받아친다', 300);
      await until(() => e.broken); hitstop(12); flash(1); Snd.sfx('clang'); cut(1); Snd.play(null); go(e, 'rest'); S.look = (P.x + e.x) / 2; await wait(40);
      if (mem('face')) { await say('ren', '(가면에 금이 갔다. 그 틈으로 보이는 왼쪽 눈 밑에… 점이 하나.)'); await say('ren', '…이안?'); await say('ian', '그 이름은 눈 속에 묻혔다. 네가 돌아오지 않은 그날 밤에.'); setFlag('knew'); }
      else { await say('ren', '(가면에 금이 갔다. 그 틈으로 눈이 보인다. 저 눈은 왜 날 원망하는 것 같지?)'); await say('ian', '…날 보고도 모르는군. 하긴, 넌 원래 잊는 데 재주가 있었지.'); await say('ashka', '…'); }
      S.boss = null; UI.bossBar(null); burst(e.x, e.y - 14, 40, ['#4a1420', '#1a1520', '#b8282c'], { v: 3 }); e.dead = true; Snd.sfx('roll'); await wait(40);
      const r = npc('roen', P.x - 120, { to: P.x - 32, f: 1 }), cap = [0, 1, 2, 3].map(i => npc('soldier', P.x + 60 + i * 22, { pose: { cr: 1.5, wep: 'none', arm: -1.8 }, f: -1 })); P.f = 1; Snd.play('sad'); await wait(70);
      await say('roen', '전함에서 포로 열둘을 잡았다. 데려갈 식량은 없고, 놓아주면 다시 총을 들 거다. 네가 정해라, 총기사.');
      const c = await choose([{ t: '놓아준다. “사람을 먼저 보고.”', lock: !mem('lesson') }, { t: '로엔에게 맡긴다. 전쟁이니까.' }]);
      if (c === 0) { setFlag('mercy'); await say('ren', '집이 어디지? …거기로 가. 다시는 이쪽을 보지 말고.'); cap.forEach((n, i) => { n.pose = {}; n.to = P.x + 420 + i * 10; }); await wait(50); await say('roen', '후회할 거다. …아니, 안 할 얼굴이군.'); }
      else { if (!mem('lesson')) await say('ren', '(이럴 때 누군가 해 준 말이 있었던 것 같은데. 떠오르지 않는다.)'); await fade(1, 40); await UI.narr(['로엔은 고개를 끄덕였다.\n그날 밤, 렌은 다리 옆에서 새로 판 무덤 열둘을 보았다.']); }
      nextLevel();
    } }],
  }),

  /* 4장 */
  () => ({
    id: 4, theme: 'snow', song: 'snow', len: 3040,
    ground: [[-400, 380, 180], [430, 700, 172], [748, 1240, 180], [1240, 1330, 164], [1378, 1450, 172], [1500, 1980, 180], [2030, 2330, 168], [2376, 3600, 180]],
    plats: [[380, 140, 48], [560, 130, 56], [700, 138, 46], [1330, 128, 46], [1452, 134, 46], [1700, 138, 60], [1980, 134, 48], [2110, 126, 60], [2640, 134, 54], [2880, 134, 54]],
    props: [['bones', 120], ['grave', 280], ['bones', 600], ['swords', 860], ['bones', 1100], ['grave', 1280], ['bones', 1620], ['swords', 1760], ['bones', 2200], ['bones', 2460], ['grave', 2500]],
    foes: [['wolf', 330], ['wolf', 470], ['rifle', 590, 130], ['shield', 650], ['mage', 1290], ['rifle', 1420], ['bomber', 1560], ['brute', 2140], ['rifle', 2140, 126], ['shield', 2240], ['mage', 2300]],
    cps: [{ x: 50 }, { x: 800 }, { x: 1540 }, { x: 2420 }],
    tick() { S.wind = S.cut || S.boss ? 0 : -0.16 * Math.max(0, Math.sin(S.t / 150)); },
    start() { mirelFollows(); },
    ev: [
      { x: 0, cp: 1, async run() {
        cut(1); await UI.card('제4장', '용의 무덤'); await say('mirel', '저 하얀 산맥, 이름이 뭐예요?');
        await say('ashka', '산맥이 아니다. 저건 전부… 내 가족이야.'); cut(0); hint('바람이 불면 뒤로 밀린다. 멎을 때 건너라', '바람이 불면 뒤로 밀린다. 멎을 때 건너라', 260);
      } },
      { x: 960, cp: 2, async run() {
        await arena(850, 1230, [['soldier', 'mage', 'soldier'], ['brute', 'rifle']]); cut(1); Snd.combat = false;
        await say('ren', '아슈카. 해는 왜 식는 거야?');
        await say('ashka', '저 하늘의 불은 첫 번째 용의 심장이다. 용이 죽으면 그 불이 하늘로 돌아가 심장을 데웠지. 너희는 그 불을 총에 넣어 땅에다 쐈고.');
        await say('ren', '그럼, 네가 죽으면….'); await say('ashka', '한 번은 다시 타오르겠지. 천 년쯤.'); await say('ren', '왜 이제야 말해?'); await say('ashka', '네가 묻지 않았으니까. …그리고, 네가 묻지 않아서 좋았으니까.');
        cut(0);
      } },
      { x: 1740, cp: 3, async run() { await arena(1560, 1970, [['shield', 'mage', 'shield'], ['wolf', 'wolf', 'bomber', 'rifle'], ['brute', 'mage', 'crow', 'crow']]); } },
      { x: 2590, cp: 9, async run() {
        ring(2540, 2980); cut(1); Snd.play(null); const n = S.npcs.find(q => q.k === 'mirel'); if (n) { n.follow = 0; n.to = 2550; }
        S.look = 2760; Snd.sfx('roar', 0.6); shake(12); await wait(60); const e = mkDragon(3060); Snd.sfx('roar', 0.8); await wait(120);
        await say('ashka', '세리온…'); await say('ren', '아는 용이야?'); await say('ashka', '어머니다.');
        if (n) n.hide = true; cut(0); Snd.play('boss'); hint('머리가 땅에 박혔을 때가 기회다. 숨결은 굴러서 지나가라', '머리가 땅에 박혔을 때가 기회다. 숨결은 “회피”로 지나가라', 300);
        await until(() => e.broken); hitstop(10); cut(1); Snd.play('sad'); go(e, 'idle'); S.look = 2760; await wait(50);
        await say('ashka', '렌, 잠깐. 쏘지 마. 저건 화난 게 아니야. 천 년 동안… 알을 찾고 있는 거다.');
        const c = await choose([{ t: '어머니의 자장가를 부른다.', lock: !mem('song') }, { t: '방아쇠를 당긴다.' }]);
        if (c === 0) {
          Snd.play('camp'); e.calm = true; e.think = q => { const h = q.sp[0]; toward(h, P.x + (q.f < 0 ? 62 : -62), 128, 0.02); q.jaw = lerp(q.jaw, 0, 0.05); q.ha = lerp(q.ha, 0.1, 0.05); q.flap = 0.3; for (let i = 1; i < q.sp.length; i++) { const p = q.sp[i], o = q.sp[i - 1], a = p.x - o.x, b = p.y - o.y + 0.3, d = Math.hypot(a, b) || 1; p.x = o.x + (a / d) * 12; p.y = Math.min(172, o.y + (b / d) * 12); } };
          await UI.narr(['렌은 낮게 노래했다. 눈 오는 밤마다 어머니가 불러 주던 노래를.', '용이 멈췄다.\n거대한 머리가, 아주 천천히, 총 앞으로 내려왔다.']);
          await say('serion', '…아슈카. 거기, 있었구나.'); await say('ashka', '…응. 늦어서 미안해, 엄마.');
          setFlag('serion'); flash(1, '#cfefff'); burst(e.x, 110, 80, ['#fff', '#bfe4f2', '#8fe0ff'], { v: 3, l: 90, g: -0.03 }); e.dead = true; UI.bossBar(null); S.boss = null; Snd.sfx('heal'); await wait(70);
          await UI.item('세리온의 숨결', '눈처럼 가벼운 온기. 최대 체력이 20 늘었다.');
        } else {
          if (!mem('song')) await say('ren', '(불러야 할 노래가 있었던 것 같다. 첫 음이 기억나지 않는다.)');
          cut(0); Snd.play('boss'); e.floor = undefined; e.broken = false; await fallen(e); cut(1); Snd.play('sad'); burst(e.x, 120, 80, ['#fff', '#b9d2de', '#5fd8ff'], { v: 4, l: 70 }); await wait(80);
          setFlag('heart'); await UI.item('용심탄', '식지 않은 심장 조각. 총의 위력이 크게 올랐다.');
          await say('ren', '아슈카…'); await say('ashka', '잘 쐈다. …한동안 말 걸지 마라.');
        }
        nextLevel();
      } },
    ],
  }),

  /* 5장 */
  () => ({
    id: 5, theme: 'sun', song: 'sun', len: 2960,
    ground: [[-400, 560, 180], [604, 900, 170], [900, 1380, 180], [1426, 2000, 180], [2046, 3500, 180]],
    plats: [[380, 140, 60], [560, 136, 46], [1000, 138, 60], [1380, 140, 48], [2000, 142, 48], [2350, 134, 58], [2680, 134, 58]],
    props: [['banner', 130], ['swords', 260], ['banner', 480], ['torch', 700], ['gate', 1310], ['torch', 1200], ['grave', 1470], ['banner', 1540], ['banner', 1900], ['swords', 2110], ['torch', 2170], ['throne', 2860]],
    foes: [['shield', 330], ['rifle', 410, 140], ['soldier', 470], ['mage', 680], ['bomber', 780], ['brute', 850], ['shield', 1500], ['mage', 1540], ['rifle', 1410, 140], ['brute', 2060], ['mage', 2120], ['rifle', 2030, 142]],
    cps: [{ x: 50 }, { x: 930 }, { x: 1450 }, { x: 2090 }, { x: 2200, manual: true }],
    start(cp) { if (cp < 3) mirelFollows(); },
    ev: [
      { x: 0, cp: 1, async run() {
        cut(1); await UI.card('제5장', '검은 태양'); await say('ashka', '돌아왔군. 처음 만난 곳으로.');
        await say('ren', '넌 그때 내가 떨고 있다고 했지.'); await say('ashka', '지금도 떨고 있어. 다만 이제는… 총구가 안 흔들릴 뿐이지.');
        if (flag('village')) { await say('mirel', '들려요? 마을 사람들이 왕도까지 따라왔어요. 종루마다 한 명씩 숨어 있대요!'); UI.toast('종소리가 전투마다 힘이 된다'); }
        cut(0);
      } },
      { x: 1000, cp: 2, async run() {
        if (flag('mercy')) {
          cut(1); const a = npc('soldier', 1230, { to: 1100, f: -1, pose: { wep: 'none' } }); await wait(70);
          await say('soldier', '쏘지 마시오. 다리에서… 당신이 집에 가라고 했던 사람이오.'); await say('soldier', '집에 갔소. 딸이 있었소. 그래서 돌아왔소. 성문은 열어 뒀으니, 어서.');
          a.to = 1260; cut(0); UI.toast('살려 보낸 병사가 길을 열었다'); return;
        }
        await arena(910, 1370, [['soldier', 'shield', 'rifle', 'soldier'], ['mage', 'brute', 'crow', 'crow'], ['shield', 'bomber', 'mage', 'rifle']]);
      } },
      { x: 1640, cp: 3, async run() {
        ring(1560, 1980); cut(1); Snd.play(null); const n = S.npcs.find(q => q.k === 'mirel'); if (n) n.hide = true; S.look = 1780; const e = mkIan(1880, 860, 1); e.think = () => {}; await wait(50);
        if (mem('face')) { await say('ren', '이안. 이제 그만하자.'); await say('ian', '열 살이었어. 눈 속에서 사흘을 기다렸지. 네가 온다고 했으니까.'); await say('ian', '날 꺼내 준 건 발로크였다. 그러니 난 그의 밤을 지킨다.'); }
        else { await say('ian', '아직도 내가 누군지 모르나.'); await say('ren', '알아야 하나?'); await say('ian', '…아니. 그편이 쉽겠지. 너에게도, 나에게도.'); }
        e.think = thinkIan; go(e, 'idle'); cut(0); Snd.play('duel'); await until(() => e.broken); hitstop(14); flash(1); S.slow = 40; Snd.sfx('clang'); Snd.play(null); cut(1);
        e.dead = true; S.boss = null; UI.bossBar(null); const b = npc('ian', e.x, { f: P.x > e.x ? 1 : -1, pose: { cr: 1.6, lean: 0.7, wep: 'none', arm: 1.3 } }); S.look = e.x; await wait(60); Snd.play('sad');
        const c = await choose([{ t: '가면을 벗긴다. “집에 가자, 이안.”', lock: !mem('face') }, { t: '끝낸다.' }]);
        if (c === 0) {
          b.k = 'ianFace'; Snd.sfx('clang'); burst(b.x, b.y - 24, 14, ['#f2eee4', '#cfc8bc']); await wait(30);
          await say('ianFace', '…거짓말쟁이. 눈이 그칠 때까지 온다며.'); await say('ren', '늦었어. 미안해. 그래도, 왔어.'); await say('ianFace', '……'); await say('ianFace', '사과꽃, 아직도 피나.');
          await say('ren', mem('spring') ? '봄이 오면. 그 언덕에, 그대로.' : '…무슨 꽃이라고? 아니야. 네가 데려가 줘. 이번엔 내가 따라갈게.');
          setFlag('ian');
        } else {
          Snd.sfx('shot'); flash(1); b.pose = { cr: 1.9, lean: 1.4, arm: 1.5, wep: 'none' }; await wait(50);
          if (mem('face')) await UI.narr(['이안은 마지막에 웃었다.\n눈이 먼저 감겼다. 어릴 때 그대로.']);
          else { await say('ian', '…다행이다. 모르는 사람 손에 죽는 건… 별로 안 아프네.'); await say('ashka', '…렌. 방금 그 사람 이름, 알고 싶나?'); await say('ren', '아는 사람이었어?'); await say('ashka', '……아니. 아무도 아니다.'); }
        }
        saveMeta(); S.lock = null; cut(0); Snd.play('sun'); Snd.combat = false;
      } },
      { x: 2300, cp: 4, async run() {
        ring(2260, 2740); cut(1); Snd.play(null); S.look = 2520; const e = mkValok(2640); e.think = () => {}; await wait(40);
        await say('valok', '왕은 진실을 알고 숨겼다. 나는 진실을 알고 움직였다.'); await say('valok', '백만의 영혼이면 해 하나를 지필 수 있다. 계산은 단순해. 절반을 태워 절반을 살린다.');
        await say('ren', '사람은 장작이 아니야.'); await say('valok', '총기사가 할 말은 아니군. 네 손에 든 그건, 뭐로 만들었지?');
        await say('ashka', '…나는 내 입으로 말하겠다. 쏴라, 렌.');
        e.think = thinkValok; cut(0); Snd.play('boss'); await fallen(e);
        award(4); P.hp = P.max; P.flask = P.maxFlask; await godFight(true);
      } },
      { x: 2190, cp: 9, when: () => run().cp >= 4 && !S.god, async run() { await godFight(false); } },
    ],
  }),
];
/* 말풍선 없이 지나가는 한마디 */
async function say2(who, text) { UI.toast(`${UI.names[who]}: ${text}`); await wait(60); }

async function godFight(first) {
  S.god = true; ring(2260, 2740); cut(1); Snd.play(null); S.look = 2500;
  if (first) { await wait(40); await say('valok', '아직이다… 밤이여, 내게 무릎을 꿇어라.'); }
  else { S.npcs.length = 0; P.x = 2440; camera(true); }
  const e = mkGod(2500); e.y0 = 260; Snd.sfx('roar', 0.45); await until(() => { e.y0 = lerp(e.y0, 70, 0.025); shake(5); return e.y0 < 76; }); Snd.sfx('card');
  if (first) { await say('ashka', '크군.'); await say('ren', '무서워?'); await say('ashka', '용한테 할 질문이냐. …조금.'); }
  cut(0); Snd.play('boss'); await fallen(e);
  cut(1); Snd.play(null); await until(() => { e.y0 += 1.5; e.f1.y += 1.8; e.f2.y += 1.8; shake(5); if (S.t % 5 === 0) { burst(e.x + rnd(-60, 60), 120, 10, EMBERS, { v: 4 }); if (S.t % 15 === 0) Snd.sfx('boom'); } return e.y0 > 250; }); e.hide = true;
  await fade(1, 60); await finale();
}

/* ── 마지막 선택 ───────────────────────────── */
async function finale() {
  S.ents.length = 0; S.npcs.length = 0; S.boss = null; UI.bossBar(null); S.lock = null; P.x = 2470; P.y = 180; P.f = 1; P.hp = P.max; P.gunT = 1e9; P.ang = -0.9; S.look = 2500; camera(true); Snd.play('sad');
  if (flag('ian')) npc('ianFace', 2436, { f: 1 }); if (run().flags.village !== undefined) npc('mirel', 2412, { s: 0.82, f: 1 });
  await fade(0, 60);
  await say('valok', '그럼… 누가… 이 밤을 끝내지…'); await UI.narr(['발로크는 재가 되었다. 검은 해는 그대로였다.']);
  await say('ashka', '이제 우리 차례군. 해에는 심장이 필요하다. 네 손에 하나 있고.');
  const bells = flag('ian') && flag('serion') && flag('village'), left = memLeft();
  const c = await choose([
    { t: '천 개의 종을 울린다.', lock: !bells, why: '아직 함께할 사람이 모이지 않았다' },
    { t: '아슈카를 해를 향해 쏜다.' },
    { t: `남은 기억을 모두 태운다. (${left}개)`, lock: !left, why: '태울 기억이 남아 있지 않다' },
    { t: '발로크의 왕관을 쓴다.' },
  ]);
  await ENDINGS[c].play(); UI.ending(c);
}
function endScene(theme, song, x = 300) { L = { id: 9, theme, len: 5000, ground: [[-400, 5400, 180]], plats: [], props: [], foes: [], cps: [], ev: [] }; S.look = undefined; S.npcs.length = 0; P.x = x; P.y = 180; P.vx = 0; P.gunT = 0; S.pose = null; camera(true); Snd.play(song); }
const ENDINGS = [
  { name: '천 개의 종', sub: '모두가 조금씩 잃고, 아무도 전부를 잃지 않았다.', async play() {
    await say('mirel', '왕도엔 종이 천 개예요. 한 사람이 하나씩만 맡으면 돼요!'); await say('ianFace', '기억 하나로 하늘이 갈라진다면… 백만 명이 하나씩이면?'); await say('ashka', '…사람이 용보다 나은 생각을 할 때도 있군.');
    for (let i = 0; i < 6; i++) { Snd.sfx('bell', 1 + (i % 3) * 0.25); shake(2); await wait(26); }
    for (let i = 0; i < 90; i++) { for (let k = 0; k < 3; k++) part({ x: S.cam.x + rnd(VW), y: 190, vy: -rnd(1.5, 3.4), life: 110, size: 3, col: pick(['#ffe2a0', '#ffcf5a', '#fff']) }); if (i % 24 === 0) Snd.sfx('bell', 1.2 + rnd(0.6)); await wait(2); }
    await fade(1, 60, '#fff2c8'); endScene('dawn', 'dawn'); npc('ianFace', 262, { f: 1 }); npc('mirel', 338, { s: 0.82, f: -1 });
    showPic('end0', 1); await UI.narr(['빵 굽는 이는 첫 빵 냄새를, 늙은 병사는 전우의 농담을,\n아이는 어제 만든 눈사람을 내놓았다.', '작은 불빛 백만 개가 하늘로 올라갔다.', '천 년 만에, 해가 노랗게 떴다.']); S.pic = null;
    const sp = Array.from({ length: 19 }, (_, i) => ({ x: 640 + i * 12, y: 40 })), d = { sp, f: -1, jaw: 0, ha: 0.1, calm: true, flap: 1 };
    S.npcs.push({ x: 0, y: 0, draw: (g, n, t) => { const h = sp[0]; h.x = lerp(h.x, 380 + Math.sin(t / 70) * 60, 0.012); h.y = lerp(h.y, 60 + Math.sin(t / 33) * 16, 0.02); for (let i = 1; i < sp.length; i++) { const p = sp[i], q = sp[i - 1]; p.x += 0.8; p.y += Math.sin(t / 16 - i * 0.6) * 0.7 - (i < 5 ? 0.8 : 0); const a = p.x - q.x, b = p.y - q.y, l = Math.hypot(a, b) || 1; p.x = q.x + (a / l) * 12; p.y = q.y + (b / l) * 12; } drawDragon(g, d, t); } });
    Snd.sfx('roar', 1.3); await fade(0, 90, '#fff2c8');
    await UI.narr(['총은 더 이상 총이 아니었다.\n뼈가 맞춰지고, 날개가 펴졌다.']);
    await say('ashka', mem('spring') ? '타라, 렌. 네 고향의 봄, 지기 전에 봐야지.' : '타라, 렌. 네가 잊은 봄을 내가 기억한다. 사과나무 언덕이었지.');
    await say('ianFace', '이번엔 같이 가.'); await say('ren', '응. 이번엔 같이.'); } },
  { name: '용이 태양이 된 날', sub: '총성은 하나였다.', async play() {
    await say('ashka', '떨지 마. 처음 만났을 때도 떨더니.'); await say('ren', '다른 방법을 찾을 수 있어.'); await say('ashka', '천 년 동안 찾았다. …렌. 사람 손치고는, 따뜻했어.');
    S.beam = { t: 0, f: 1 }; Snd.sfx('memory'); await wait(60); await fade(1, 40, '#ffe2a0'); S.beam = null; endScene('dawn', 'dawn');
    if (flag('ian')) npc('ianFace', 268, { f: 1 }); showPic('end1', 1); await UI.narr(['하늘이 갈라지고, 금빛 날개가 해를 감쌌다.', '겨울이 끝났다.\n사람들은 그 봄을 ‘용의 봄’이라 불렀다.']); S.pic = null;
    S.pose = { cr: 1.5, wep: 'none', arm: 0.6 }; await fade(0, 90, '#ffe2a0'); await UI.narr(['렌은 그 뒤로 총을 들지 않았다.', '해가 좋은 날이면 언덕에 앉아,\n그날 있었던 일을 하늘에 대고 이야기했다.', '가끔, 해가 대답하듯 따뜻해졌다.']); } },
  { name: '이름 없는 기사', sub: '긴 이야기가 있어. 들을래?', async play() {
    await say('ashka', '그만둬. 전부 태우면 넌 아무것도 안 남아.'); await say('ren', '네가 남잖아. 네가 기억해 줘.');
    for (const m of MEMORIES) if (mem(m.id)) { run().mem[m.id] = false; UI.panel(); Snd.sfx('ember'); burst(P.x, P.y - 20, 24, EMBERS, { v: 2.5, vy: -2, g: -0.04, l: 60 }); await UI.narr([`${m.name}.\n${m.text}`]); }
    S.beam = { t: 0, f: 1 }; Snd.sfx('memory'); await wait(60); await fade(1, 40, '#ffffff'); S.beam = null; endScene('dawn', 'dawn'); S.pose = { cr: 1.6, arm: 0.7, wep: 'gun', wa: -0.3 };
    showPic('end2', 1); await UI.narr(['해가 떴다.', '기사는 눈을 떴다. 따뜻했다.\n왜 따뜻한지는 알 수 없었다.']); S.pic = null; await fade(0, 90, '#ffffff');
    await say('ashka', '…일어났나.'); await say('nameless', '총이… 말을 했다?'); await say('ashka', '총이 아니라 아슈카다. …긴 이야기가 있어. 들을래?'); await say('nameless', '응. 시간은 많은 것 같으니까.'); await say('ashka', '옛날에, 손을 떨던 기사가 하나 있었다.'); } },
  { name: '재의 왕관', sub: '밤에게는 이제 주인이 있었다.', async play() {
    await say('ashka', '렌. 그거 내려놔.'); await say('ren', '누군가는 다스려야 해. 이 밤을.'); await say('ashka', '……');
    Snd.sfx('card'); flash(1, '#ff3a24'); shake(12); await fade(1, 60); await UI.narr(['왕관은 차가웠다. 그리고 꼭 맞았다.', '아슈카는 다시는 말하지 않았다.']);
    endScene('sun', 'sun', 420); L.props.push(['throne', 420, 180]); S.noHero = true; npc('valok', 420, { k: 'ashen', f: -1, s: 1.2, pose: { arm: 0.8, wa: 1.3 } }); const y = npc('rifle', 180, { k: 'hero', to: 330, f: 1 });
    await fade(0, 80); showPic('end3'); await UI.narr(['백 년 뒤, 어느 젊은 기사가 성문을 지나 왕좌 앞에 섰다.', '손을 떨고 있었다.']); } },
];
FOE_LOOK.ashen = { ...FOE_LOOK.valok, hair: '#ece6da', skin: '#cbb7a8' };

/* ── 야영지 대화 ───────────────────────────── */
const CAMP_TALK = {
  1: async () => {
    await say('ashka', '묻고 싶은 게 많은 얼굴인데.');
    const c = await choose([{ t: '해를 되살릴 방법이 있어?' }, { t: '넌 왜 날 돕지?' }]);
    if (c === 0) { await say('ashka', '북쪽 끝, 용의 무덤. 답이 있다면 거기다. 답이 마음에 들지는 장담 못 하고.'); }
    else { await say('ashka', '돕는 게 아니야. 방아쇠는 네 쪽에 있잖아.'); await say('ashka', '…그래도 넌 쏘기 전에 숨을 참더라. 예의 있는 버릇이지.'); }
    await say('ren', '난 렌이야.'); await say('ashka', '알아. 단장이라는 사람이 그렇게 불렀지. 잊지 마라. 그것도 태울 수 있는 거니까.');
  },
  2: async () => {
    Snd.play('camp'); await say('mirel', '♪ 음, 음… 음, 음음….');
    if (mem('song')) { await say('ren', '그 노래, 어디서 배웠어?'); await say('mirel', '할아버지요. 종 치는 박자래요.'); await say('ren', '우리 어머니도 불러 주셨어. 눈 오는 밤이면.'); await say('ashka', '…그건 사람이 만든 노래가 아니야. 어미 용이 알을 품을 때 부르는 노래다.'); }
    else { await say('ren', '예쁜 노래네. 처음 들어.'); await say('mirel', '기사님… 울어요?'); await say('ren', '응? 아니. …왜 이러지.'); await say('ashka', '……'); }
    await say('mirel', '근데 기사님은 형제 있어요?');
    if (mem('face')) { await say('ren', '동생이 있었어. 이안. 웃을 때 눈이 먼저 감겼지. 눈사태가 난 겨울에… 내가 늦었어.'); }
    else { await say('ren', '있었던 것 같아. 얼굴이… 이상하네. 분명 있었는데.'); await say('mirel', '괜찮아요. 저도 할아버지 얼굴 가끔 흐릿해요.'); }
  },
  4: async () => {
    await say('mirel', flag('mercy') ? '그 아저씨들, 집에 잘 갔을까요?' : '다리 옆에 있던 돌들… 무덤이었죠?');
    await say('ren', flag('mercy') ? '그랬으면 좋겠다.' : '…그래.');
    if (flag('knew')) { await say('ashka', '가면 쓴 녀석. 네 동생이지.'); await say('ren', '죽은 줄 알았어. 십 년을.'); await say('ashka', '살아 있는 원망은 죽은 그리움보다 낫다. 만질 수는 있으니까.'); }
    else { await say('ashka', '그 가면 쓴 녀석 말인데.'); await say('ren', '왜, 아는 자야?'); await say('ashka', '…아니. 검이 좋더군.'); }
    await say('ren', mem('spring') ? '북쪽이 끝나면 고향에 들르고 싶어. 이맘때면 사과꽃이 질 텐데.' : '북쪽이 끝나면… 어디로 가지. 돌아갈 데가 있었던 것 같은데.');
  },
  5: async () => {
    if (flag('serion')) await say('ashka', '엄마가 노래를 고맙다고 하더라. 음정은 엉망이었다고도 했고.'); else { await say('ren', '아슈카. 미안해.'); await say('ashka', '……장작이나 넣어라. 추우니까.'); }
    if (flag('village')) await say('mirel', '마을 사람들이 왔어요! 등불을 들고, 저기 줄지어서요!'); else await say('mirel', '왕도의 종은… 저 혼자서는 다 못 칠 텐데.');
    await say('ren', '내일이면 끝나겠지.'); await say('ashka', '무엇이 끝날지는 네가 고르는 거다.');
    if (!mem('name')) { await say('mirel', '근데 기사님, 이름이 뭐였죠?'); await say('nameless', '……'); await say('ashka', '렌이다. 내가 기억하니까 걱정 마.'); }
  },
};
const CAMP_BEFORE = [1, 2, 4, 5];
