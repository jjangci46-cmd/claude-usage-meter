// 2장 「높은 곳」: 사막 마을 낮. 옥상에서 저격 소총으로 까치 조의 하늘을 지킨다
import { Perch, Truck, bullet, Rocket } from './sets.js'; import { perch } from './ch1.js';
const PI = Math.PI, BOX = [-13.2, -25.2, -4.8, -16.0], up = (G, x, z, y = 0.02) => [x, G.sup.top(x, z) + y, z];
export const C2 = {
  name: '높은 곳', place: '카르단, 모래벽 마을', when: '오전 10시 40분, 맑음', about: '장치를 만든 윤 박사의 신호가 사막 마을에서 잡혔다. 까치가 걸어 들어가는 동안, 옥상에서 저격 소총으로 그 앞길을 연다.', map: 'village', time: 'day', brief: ['c2_01', 'c2_02'], kit: ['m24', 'm4', { optic: 'x6', under: 'bipod', muzzle: 'supp' }, { optic: 'holo', under: 'stub' }], music: 1, guns: ['ak', 'm4', 'mp5', 'm870', 'm24', 'm249'],
  parts: [
    { name: '옥상', at: [-6.6, -23.4, -0.25], with: ['mag', 'cra', 'kin'], async run(t, G) {
      await t.black(1, 0); t.cine(true); G.world.sky = 1; t.music('mu_tense', 2); t.warp(t.mag, 0.4, -3.0, PI); t.warp(t.kin, 1.9, -2.2, PI); t.warp(t.cra, -8.1, -23.2, PI); t.pose(t.cra, { yaw: PI - 0.2, ready: 0.5, crouch: 0.9 }); t.move(t.mag, [0.2, -9.5], { max: 9 }); t.move(t.kin, [1.6, -8.2], { max: 9 }); t.black(0, 1.4);
      await t.cam([{ p: [30, 26, 8], l: [4, 2, -30], f: 48 }, { p: [16, 15, -2], l: [-4, 3, -34], t: 6.5, f: 44 }]); await t.cam([{ p: [4.0, 1.25, -9.6], l: [0.9, 1.3, -3.6], f: 38 }, { p: [4.2, 1.4, -12.8], l: [0.6, 1.3, -7.4], t: 4, f: 36 }]);
      t.cine(false); G.world.sky = 0; t.card(); await t.play(Perch, { box: BOX }); t.go(() => t.say('c2_03')); t.goal('까치 조의 앞길을 지켜라'); t.tip('오른쪽 단추 조준   Shift 숨 참기', 7); t.heat(1);
      const one = perch(t, 'rifle', up(G, 8.2, -60.2)); one.act = { yaw: 0.35, ready: 0.25 }; t.S.acts.push(one); const two = t.spawn([['m4', 1.6, -33.6, 0, { still: 1 }], ['rifle', 3.0, -33.2, 0, { still: 1 }]]), four = t.spawn([['rifle', -2.4, -40.6, 0.6, { still: 1 }], ['m4', 2.8, -41.8, -0.4, { still: 1 }], ['smg', 5.4, -45.4, 1.2, { patrol: [[5.4, -45.4], [-1.2, -47.4]] }], ['rifle', -5.6, -46.0, 0.2, { still: 1 }]]);
      let bad = 0; t.alert(f => { if (bad) return; bad = 1; t.music('mu_fight1', 1); }); await t.wait(3.6); t.go(() => t.say('c2_04')); await t.wait(2.4); t.foes([one]); t.go(() => t.say('c2_05')); await t.dead([one]); t.go(() => t.say('c2_06')); t.move(t.mag, [0.0, -17.4]); await t.wait(1.6);
      two.forEach((f, i) => { f.act = { to: t.V(i ? 2.6 : 1.2, 0, -27.5), ready: 0.3, keep: 1 }; }); t.foes(two); t.go(() => t.say('c2_07')); await t.dead(two); t.move(t.mag, [-2.6, -29.2]); t.move(t.kin, [-1.4, -26.8]); await t.wait(2.2); t.foes(four); await t.say('c2_08', 'c2_09'); await t.dead(four); t.marks([]); await t.say('c2_10');
    } },
    { name: '기관총 트럭', at: [-6.6, -23.4, -0.1], with: ['mag', 'cra', 'kin'], async run(t, G) {
      if (!t.S.set) await t.play(Perch, { box: BOX }); t.pose(t.cra, { yaw: PI - 0.2, ready: 0.6, crouch: 0.9 }); t.music('mu_fight1', 1); t.goal('까치 조를 지켜라'); t.move(t.mag, [-3.0, -38.4], { run: 1, max: 12 }); t.move(t.kin, [3.2, -38.0], { run: 1, max: 12 }); await t.wait(2.5);
      const tr = await Truck.make(t, [[0.8, -78.6], [1.2, -70], [1.4, -62], [0.4, -55.5]], { speed: 9, hp: 700 }); t.go(() => t.say('c2_11', 'c2_12')); t.goal('트럭을 멈춰라', { p: tr.g.position, n: '운전수', c: 'foe' }); t.free(t.mag, t.kin); t.hold([-3.4, -37.6]); G.crew.L.forEach(f => { f.st = 'think'; });
      const L = []; t.go(async () => { L.push(...await t.from([[6, -66], [-2, -68]], ['rifle', 'm4'], 1.2, { to: [[4, -52], [-4, -54]] })); }); await t.until(() => tr.drv.dead || tr.gun.dead || tr.dead || tr.brk, 20); t.go(() => t.say('c2_13')); let T = 0; await t.until(dt => { T += dt || 0.016; if (!tr.gun.dead && !tr.dead && T > 26) { t.fail('까치 조가 당했다', '트럭은 사수부터 떼어라. 머리와 가슴이 방탄판 위로 나온다.'); T = 0; } return tr.gun.dead || tr.dead; });
      await t.wait(0.6); t.go(() => t.say('c2_14')); t.goal('남은 적을 처리해라'); L.push(...await t.from([[14, -40], [-14, -42], [8, -57]], ['rifle', 'smg', 'm4', 'rifle'], 1.4, { to: [[6, -44], [-6, -45]] })); t.foes(L); await t.dead(L, 0, 60); t.marks([]); t.music('mu_tense', 2); t.hold([-14.6, -44.8]); await t.say('c2_15');
    } },
    { name: '맞은편 저격수', at: [-6.6, -23.4, 0], with: ['mag', 'cra', 'kin'], async run(t, G) {
      if (!t.S.set) await t.play(Perch, { box: BOX }); const [x, y, z] = up(G, -6, -65.6), sn = perch(t, 'sniper', [x, y, z]); sn.alert = true; sn.st = 'think'; sn.act = { force: 1, crouch: 0.7, ready: 1, aim: G.pl }; t.S.acts.push(sn); t.go(() => t.say('c2_16', 'c2_17')); t.goal('맞은편 옥상의 저격수를 쏴라', { p: sn.m.pos, n: '반짝임', c: 'foe' }); let k = 0, hit = 0;
      const h0 = sn.hurt.bind(sn); sn.hurt = (D, part, bone, dir, at, how, by) => { if (hit || how !== 'gun' || by) return; hit = 1; sn.act = { force: 1, crouch: 0.7, ready: 1, yaw: sn.m.aimYaw }; const a = G.pl.eye.clone(); bullet(G, t, a, at.clone(), () => { sn.hurt = h0; h0(900, part, bone, dir, at, how, by); G.snd.play('headm', 1, 0.8); t.sfx('x_cine2', 0.9); }); };
      await t.until(dt => { if (hit) return true; k += dt || 0.016; sn.glint = Math.min(1, k / 1.4); if (k > 3.4) { k = 0; const o = sn.eye(t.V()), e = G.pl.eye.clone(), d = e.clone().sub(o), l = d.length(), cov = G.world.ray(o, d.multiplyScalar(1 / l), l - 0.35, {}); const hide = cov || G.pl.crouch > 0.7 && Math.random() < 0.55; G.snd.play('g_sniper', 0.9, 0.92, o, { near: 40, roll: 0.4 }); G.fx.tracer(o, hide ? e.clone().add(t.V(0.3, -0.2, 0.4)) : e); if (hide) { G.shake(0.3); G.snd.play('snap0', 0.9, 1); } else G.hurt(62, o, 'sniper', sn); sn.shotT = 0; } return sn.dead; });
      await t.until(() => sn.dead && !G.camo, 12); t.marks([]); await t.wait(0.5); await t.say('c2_18');
    } },
    { name: '여관까지', at: [-6.6, -22.8, -0.7], with: ['cra'], async run(t, G) {
      t.stop(); t.music('mu_fight2', 1); t.heat(1); if (!t.mag || !G.crew.L.includes(t.mag)) t.join('mag', [-16.6, -45.6, 0]); t.free(t.cra); t.hold(null); t.pose(t.mag, { yaw: 0.8, ready: 0.8, crouch: 0.8 }); G.arms.i === 0 && G.swap(1); t.goal('계단으로 내려가 여관까지 뛰어라', { p: [-19.6, 1, -46.0], n: '여관' }); t.go(async () => { await t.wait(1.2); new Rocket(G, t.V(12, 4, -48), t.V(-7, 3.8, -20.4), { t: 1.6, sway: 1, hit: p => { G.nades.blast(p, null, 1.1); } }); await t.wait(3); await t.say('c2_19'); });
      const A = await t.from([[2.6, -34], [4, -30]], ['smg', 'rifle'], 0.6, { to: [[-1, -24], [-2, -28]] }); t.go(async () => { await t.until(() => G.pl.gy < 1.2, 30); await t.from([[-24, -38.6], [-13, -40], [2, -42]], ['rifle', 'shot', 'm4', 'smg'], 1.6); await t.wait(5); await t.from([[4, -52], [-14, -42]], ['rifle', 'm4', 'shot'], 1.4); });
      await t.reach([-19.4, 0, -45.8], 3.6); t.go(async () => { t.free(t.mag); }); await t.black(1, 1.2);
    } },
  ],
};
