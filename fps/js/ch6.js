// 6장 「벌집」: 드론으로 훑고, 조용히 들어가, 배신을 알게 된다
import { Drone } from './sets.js';
const PI = Math.PI, SUP = { optic: 'micro', muzzle: 'supp', right: 'light' };
export const C6 = {
  name: '벌집', place: '해원 부두, 폐창고', when: '오전 7시 30분', about: '파수꾼의 머리가 있는 창고. 작은 드론을 먼저 들여보내 적을 찾고, 벽 너머로 보면서 들어간다.', map: 'warehouse', time: 'day', brief: ['c6_01'], kit: ['mp5', 'g17', SUP, { muzzle: 'supp' }], music: 1,
  parts: [
    { name: '드론', at: [0.6, -1.4, 0], with: ['mag', 'cra'], async run(t, G) {
      await t.black(1, 0); t.music('mu_sneak', 1); const F = t.spawn(BEES.map(b => [...b])); t.warp(t.mag, -1.4, -1.6, PI); t.warp(t.cra, 2.4, -1.6, PI); t.pose(t.cra, { yaw: PI, ready: 0.1, crouch: 0.9 }); const S = await t.play(Drone, { at: [0.6, 1.5, -3.2], F, sec: 80, max: 5.6, box: [-12.2, -45.4, 12.2, -1.6] }); await t.black(0, 1); t.card(); t.go(() => t.say('c6_02')); t.goal('드론으로 창고 안의 적을 찾아라'); await t.until(() => F.every(f => f.mk || f.dead) || S.bat <= 0); if (F.every(f => f.mk)) await t.say('c6_03'); else { t.toast('드론 전지가 다 됐다'); await t.wait(0.6); } t.S.seen = F.filter(f => f.mk); await t.black(1, 0.4); t.stop(); await t.black(0, 0.5);
    } },
    { name: '창고 안으로', at: [0.6, -1.4, 0], with: ['mag', 'cra'], async run(t, G) {
      let F = G.foes.filter(f => !f.dead); if (F.length < 4) { t.clear(); F = t.spawn(BEES.map(b => [...b])); t.S.seen = F; } t.free(t.mag, t.cra); G.ghost = false; const seen = t.S.seen || []; let loud = 0; t.alert(() => { if (loud) return; loud = 1; t.music('mu_fight1', 0.8); }); t.heat(1); t.go(() => t.say('c6_04')); const T = [11.2, 0.9, -23.4]; t.goal('사무실의 단말기까지 가라', { p: T, n: '단말기' }); t.go(async () => { while (1) { t.marks([{ p: T, n: '단말기' }, ...seen.filter(f => !f.dead).map(f => ({ p: f.m.pos, c: 'foe' }))]); await t.wait(0.4); if (t.S.p !== 1) return; } });
      await t.reach([10.4, 0, -24.0], 3.4); await t.dead(F, 1, 30); t.go(() => t.say('c6_05')); await t.use([10.4, 0, -23.6], '자료 내려받기', 0.8, { r: 2.6 }); let k = 0; t.music('mu_fight2', 1); t.hold([4.4, -26]); t.goal('내려받는 동안 지켜라', { p: T, n: '단말기' }, '0%'); t.S.seen = seen.length = 0; const L = []; t.go(async () => { const E = [[-9.4, -43], [0.2, -43], [10.6, -43.4]]; for (const K of [['rifle', 'smg', 'm4'], ['shot', 'rifle', 'm4', 'smg'], ['shield', 'rifle', 'shot', 'heavy'], ['smg', 'rifle', 'm4']]) { L.push(...await t.from(E, K, 0.8)); await t.dead(L, 1, 13); t.supply(0.3); } });
      while (k < 100) { await t.wait(0.5); k += 0.92; t.count(`${Math.min(100, Math.floor(k))}%`); } await t.dead(L, 0, 30); t.music('mu_tense', 2);
    } },
    { name: '배신', at: [8.8, -24.4, -PI / 2], with: ['mag', 'cra'], async run(t, G) {
      t.alert(null); t.hold(null); t.goal(''); t.cine(true); t.warp(t.cra, 10.7, -23.7, 1.2); t.warp(t.mag, 9.2, -24.8, 1.0); t.pose(t.cra, { yaw: 1.3, ready: 0.05 }); t.pose(t.mag, { aim: t.cra, ready: 0.05 }); t.go(() => t.say('c6_06', 0.4, 'c6_07', 0.6, 'c6_08', 0.2, 'c6_09')); await t.cam([{ p: [8.7, 1.62, -22.9], l: [10.4, 1.5, -23.9], f: 42 }, { p: [9.0, 1.60, -22.8], l: [10.1, 1.5, -24.2], t: 7, f: 36 }]); await t.cam([{ p: [10.9, 1.7, -25.2], l: [9.3, 1.62, -24.8], f: 34 }, { p: [10.8, 1.68, -25.3], l: [9.2, 1.62, -24.8], t: 6.5, f: 28 }]); t.cine(false); t.free(t.mag, t.cra); t.music('mu_fight2', 0.3); G.snd.siren(true); t.go(() => t.say('c6_10', 'c6_11'));
      let T = 34; t.goal('폭탄이 터지기 전에 나가라', { p: [0.6, 1, -1.8], n: '나가는 문' }, `${T}초`); t.move(t.mag, [1.8, -2.4], { run: 1, max: 40 }); t.move(t.cra, [-0.6, -2.4], { run: 1, max: 40 }); t.heat(1); t.from([[0.6, -15], [-8, -20]], ['rifle', 'smg'], 1.5).catch(() => {}); t.go(async () => { const P = [[-8, -42], [7, -40], [0, -36], [-9, -31], [8, -31], [2, -28], [-6, -25], [-9, -18], [5, -17], [-3, -12]]; for (const [x, z] of P) { await t.wait(2.4); G.nades.blast(t.V(x, 1.2, z), null, 1.35); G.shake(0.5); } }); t.go(async () => { while (T > 0) { await t.wait(1); T--; t.count(`${T}초`); if (T <= 0) t.fail('창고와 함께 묻혔다', '뒤를 보지 말고 뛰어라. Shift 로 달린다.'); } });
      await t.reach([0.6, 0, -2.6], 2.4); T = 1e9; G.snd.siren(false); t.slow(2.2); G.nades.blast(t.V(0.6, 1.6, -8.5), null, 2.4); G.shake(1.4); await t.wait(0.5); await t.black(1, 0.5); t.sfx('x_cine1', 1); await t.wait(1.2);
    } },
  ],
};
// 드론이 찾을 적: 자리와 순찰길
const BEES = [['rifle', 3.6, -20.4, 0, { patrol: [[3.6, -20.4], [-1.6, -21.6]] }], ['smg', -7.9, -25.4, 0.4, { patrol: [[-7.9, -25.4], [-7.9, -17.6]] }], ['rifle', -1.2, -30.2, 0], ['m4', 10.2, -24.6, -1.2], ['shot', -9.6, -40.2, 0.2], ['rifle', 8.6, -38.4, 0, { patrol: [[8.6, -38.4], [2.2, -39.4]] }], ['smg', 0.4, -12.4, 0.2]];
