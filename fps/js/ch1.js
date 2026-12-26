// 1장 「10초」: 비 오는 밤 산업단지에 숨어들어 장치를 찾고, 함정에 걸려 처음으로 죽고, 처음으로 되감는다
import { Heli, Truck } from './sets.js'; import { crate, wristBox, ride, apron } from './props.js';
const PI = Math.PI, SUP = { optic: 'holo', muzzle: 'supp', right: 'light', under: 'stub' }, TOWER = [47.2, 17.2, -45.6];
// 급수탑 위의 저격수: 걷는 자리가 아니라 정해 둔 높이에 선다
export const perch = (t, kind, [x, y, z], o = {}) => { const [f] = t.spawn([[kind, 40, -45, 0, o]]); f.pin = q => { q.m.pos.set(x, y, z); q.m.vel.set(0, 0, 0); }; f.m.pos.set(x, y, z); return f; };
export const C1 = {
  name: '10초', place: '해원 외곽, 가람돌 중공업 단지', when: '새벽 2시 14분, 비', about: '용병 회사 밸러스트가 숨겨 둔 상자를 찾아 비 오는 산업단지에 들어간다. 상자 안의 것은 무기가 아니라 시계였다.', map: 'yard', time: 'rain', brief: ['c1_01', 'c1_02'], kit: ['m4', 'g17', SUP, { muzzle: 'supp' }], norew: 1, music: 1,
  parts: [
    { name: '빗속으로', at: [-7.4, -2.6, -0.5], with: ['mag', 'cra'], async run(t, G) {
      await t.black(1, 0); t.cine(true); t.music('mu_sneak', 2); G.world.sky = 1; const ap = apron(t);
      const h = await Heli.make(t, [{ p: [34, 52, 96], h: PI + 0.3 }, { p: [20, 34, 62], t: 5.5, h: PI + 0.3 }, { p: [6, 17, 32], t: 5.5, h: PI + 0.1 }, { p: [0.5, 0.35, 13], t: 5.5, h: PI }]); ride(t, h, [t.mag, t.cra]);
      t.black(0, 1.6); t.go(async () => { await t.wait(1); await t.say('c1_03'); });
      await t.cam([{ p: [46, 55, 114], l: [33, 52, 92], f: 50 }, { p: [33, 38, 82], l: [17, 32, 54], t: 5.8, f: 47 }]);
      await h.inside(t, 'cabin', 6.2, () => t.say('c1_04', 0.2, 'c1_05'));
      await t.cam([{ p: [-7, 0.7, 6.5], l: [1, 3.6, 14], f: 58 }, { p: [-5.2, 1.1, 4.4], l: [0.5, 2.0, 13], t: 3.4, f: 54 }]);
      await t.black(1, 0.5); ride(t, null, [t.mag, t.cra]); t.warp(t.mag, -9.0, -3.4, PI); t.warp(t.cra, -5.6, -3.4, PI); G.world.sky = 0; t.take(ap); h.fly([{ p: [0.5, 6, 13], h: PI }, { p: [2, 22, 30], t: 5, h: PI * 0.5 }, { p: [40, 48, 90], t: 9, h: 0.4 }]);
      t.cine(false); t.nvg(false); await t.black(0, 1.0); t.card(); t.go(() => t.say('c1_06'));
      const F = t.spawn([['rifle', 9.6, -9.4, 0.4, { still: 1 }], ['m4', 6.4, -10.8, -2.2, { still: 1 }]]); t.free(t.mag, t.cra); t.hold([-7.6, -5.2]);
      t.tip('W A S D 이동   마우스 보기   Shift 달리기   C 앉기', 4.4); await t.wait(4.6); t.go(() => t.say('c1_07')); t.goal('경비실의 두 명을 조용히 처리해라'); t.foes(F); t.tip('N 야간투시경   오른쪽 단추 조준', 7); t.pose(t.mag, { aim: F[1], crouch: 0.9 }); t.pose(t.cra, { aim: F[0], crouch: 0.9 });
      const s0 = G.st.shots; await t.until(() => G.st.shots > s0 || F.some(f => f.dead || f.alert)); await t.wait(0.12); const l = F.find(f => !f.dead); if (l && F.some(f => f.dead)) { t.mag.m.gun && G.snd.play('g_quiet', 0.8, 1, t.mag.m.pos); G.fx.tracer(t.mag.m.P[8]?.clone() || t.mag.m.pos.clone().setY(1.5), l.m.P[2].clone()); l.hurt(400, 'head', 5, t.V(0.6, 0, -0.8), l.m.P[2].clone(), 'mate', t.mag); }
      await t.wait(0.7); if (F.every(f => f.dead) && !F.some(f => f.alert)) await t.say('c1_08'); else { t.go(() => t.say('c1_09')); await t.dead(F); } t.free(t.mag, t.cra); t.hold(null);
    } },
    { name: '컨테이너 마당', at: [0.6, -14, 0], with: ['mag', 'cra'], async run(t, G) {
      const F = t.spawn([['rifle', 0, -31, 0, { patrol: [[-3, -30], [3.4, -44], [-3.6, -52]] }], ['m4', 12, -48, 0.4, { patrol: [[11.6, -46], [12, -60]] }], ['rifle', 19.4, -52, 0.2, { patrol: [[19.4, -52], [27, -62], [12, -61]] }], ['smg', 9.4, -31, -0.4, { patrol: [[10.6, -32], [11, -40]] }], ['rifle', -9.4, -66, 0.3, { patrol: [[-9.4, -66], [9.6, -67]] }], ['m4', 4.6, -69.5, 0, { torch: true }]]);
      t.goal('들키지 않고 차고까지 가라', { p: [-3.2, 1, -72.4], n: '차고' }); t.tip('C 를 누르면 앉는다. 앉아서 가면 발소리가 거의 안 난다', 6); let loud = 0; t.alert(() => { if (loud) return; loud = 1; t.music('mu_fight1', 1); t.heat(1); t.go(() => t.say('c1_09')); });
      await t.until(() => G.pl.pos.z < -27 || loud); if (!loud) await t.say('c1_10'); await t.until(() => (loud ? !F.some(f => !f.dead && f.alert) : true) && G.pl.pos.z < -60); t.go(() => t.say('c1_11')); await t.reach([-3.2, 0, -71.8], 3.4);
      if (loud) { await t.dead(F, 1, 25); t.music('mu_sneak', 3); }
    } },
    { name: '상자', at: [-3.4, -70.6, 0], with: ['mag', 'cra'], async run(t, G) {
      G.snd.siren?.(false); t.alert(null); const F = t.spawn([['rifle', -9.2, -80.5, -0.5, { still: 1 }], ['shot', 7.6, -82.4, 2.2, { still: 1 }]]), box = t.put(await crate(G, [0.4, 0, -86.6], 0)), sn = perch(t, 'sniper', TOWER); sn.act = { yaw: -PI / 2, ready: 0.2, crouch: 1 }; t.S.acts.push(sn);
      t.goal('차고 안쪽의 상자를 찾아라', { p: [0.4, 0.8, -86.6], n: '상자' }); t.music('mu_tense', 3); await t.reach([0.4, 0, -84.6], 3); await t.dead(F); t.hold([-2.4, -83.6]); t.go(() => t.say('c1_12')); await t.use([0.4, 0.7, -86.2], '상자 열기', 1.6, { w: '상자를 여는 중', r: 2.1 });
      t.cine(true); t.warp(t.mag, -1.7, -85.6, 2.2); t.warp(t.cra, 2.3, -85.0, -2.4); t.pose(t.mag, { aim: t.V(0.4, 0.7, -86.6), ready: 0.1 }); t.pose(t.cra, { aim: t.V(0.4, 0.7, -86.6), ready: 0.1 }); box.open(); t.sfx('x_rew_click', 0.8); const w = await wristBox(t, box); for (const o of [box, w]) for (const m of o.mats || []) if (m.userData.u?.uK) m.userData.u.uK.value = 2.1; t.go(async () => { while (w.parent) { G.fx.light(t.V(1.05, 1.30, -86.05), 1, 2.6); await t.wait(0.02); } }); /* 두루미의 손전등 */
      await t.cam([{ p: [0.98, 1.5, -85.5], l: [0.4, 0.70, -86.6], f: 46 }, { p: [0.62, 1.0, -86.24], l: [0.4, 0.64, -86.6], t: 3.0, f: 36 }]); t.go(() => t.say('c1_13', 0.3, 'c1_14')); await t.cam([{ p: [0.62, 1.0, -86.24], l: [0.4, 0.64, -86.6], f: 36 }, { p: [0.47, 0.90, -86.40], l: [0.4, 0.635, -86.6], t: 5.0, f: 27 }]);
      t.sfx('x_rew_wind', 0.9); await t.black(1, 0.35); t.take(w); G.rew.worn = 1; await t.wait(0.6); G.pl.pos.set(0.4, 0, -85.2); G.pl.yaw = PI; G.pl.pitch = 0; t.free(t.mag, t.cra); t.hold(null); t.cine(false); await t.black(0, 0.5);
    } },
    { name: '함정', at: [0.4, -85.2, PI], with: ['mag', 'cra'], rew: 0, async run(t, G) {
      let sn = G.foes.find(f => f.kind === 'sniper' && f.pin && !f.dead); if (!sn) { sn = perch(t, 'sniper', TOWER); sn.act = { yaw: -PI / 2, ready: 0.2, crouch: 1 }; } sn.hp = sn.max = 60; G.arms.wdOff = 0; G.rew.max = 1; G.rew.n = 0; G.rew.hud(); await t.wait(0.8); t.go(async () => { await t.say('c1_15', 'c1_16', 'c1_17'); }); G.snd.siren(true); G.flood = 1; t.music('mu_fight1', 0.8);
      const F = await t.from([[-9, -66], [9.6, -66], [3, -62]], ['rifle', 'm4', 'rifle', 'smg'], 0.5); t.heat(1); t.goal('차고에서 빠져나가라', { p: [-3.2, 1, -69], n: '나가는 문' }); await t.until(() => G.pl.pos.z > -78, 14); t.go(async () => { await t.from([[-14, -64], [14, -66]], ['m4', 'shot'], 2); });
      let w = 0; await t.until(dt => { const p = G.pl; w += dt || 0.016; const o = sn.eye(t.V()), d = p.eye.clone().sub(o), l = d.length(); d.multiplyScalar(1 / l); const see = !G.world.ray(o, d, l - 0.4, {}); if (see && p.pos.z > -74.5) sn.glint = Math.min(1, (sn.glint || 0) + 0.05); return see && p.pos.z > -73.4 && w > 7; });
      G.rew.n = 1; const o = sn.m.pos.clone().setY(sn.m.pos.y + 1.5); G.fx.tracer(o, G.pl.eye.clone()); G.snd.play('g_sniper', 1, 0.9, o, { near: 40, roll: 0.4 }); sn.shotT = 0; G.hurt(999, o, 'sniper', sn); t.S.cap(1, 'mag', '제비! 제비가 맞았다! 안 돼!'); t.S.A?.line?.('c1_18');
      await t.until(() => G.rew.loop); t.S.cap(''); t.tip('시계가 세상을 10초 전으로 돌렸다. 저기 푸른빛을 두른 사람이 방금 전의 너다', 7); t.goal('급수탑의 저격수가 쏘기 전에 막아라', { p: sn.m.pos, n: '급수탑', c: 'foe' }); t.go(() => t.say('c1_19', 'c1_20')); await t.until(() => sn.dead || !G.rew.loop, 12); if (sn.dead) { t.toast('방금 전의 나를 살렸다'); t.sfx('x_cine1', 0.8); } await t.until(() => sn.dead, 12); G.rew.max = 3; G.rew.n = 3; G.rew.hud(); t.go(async () => { await t.say('c1_21'); t.tip('Z 를 누르고 있으면 언제든 되감을 수 있다. 쓰러져도 저절로 되감긴다', 7); });
      t.goal('도로 가운데로 나가라', { p: [0, 1, -46], n: '도로' }); await t.reach([0, 0, -48], 7);
    } },
    { name: '도로', at: [0, -47, 0], with: ['mag', 'cra'], rew: 3, async run(t, G) {
      G.snd.siren(true); t.music('mu_fight2', 1.5); t.supply(1); t.go(() => t.say('c1_22', 0.5, 'c1_23')); t.hold([0.4, -34]); t.heat(1); let T = 105, done = 0; t.goal('착륙할 자리를 지켜라', { p: [0.4, 1, -32], n: '착륙 자리' }, '1:45');
      t.go(async () => { while (T > 0) { await t.wait(1); T--; if (!done) t.count(`${Math.floor(Math.max(0, T) / 60)}:${String(Math.max(0, T) % 60).padStart(2, '0')}`); } });
      const W = [['rifle', 'm4', 'smg'], ['shot', 'rifle', 'm4'], ['smg', 'rifle', 'rifle', 'm4'], ['shield', 'rifle', 'smg'], ['m4', 'shot', 'rifle', 'heavy']], E = [[[0, -72], [-9, -66], [11, -66]], [[-13, -46], [-12, -60]], [[13, -40], [14, -62], [11, -66]], [[0, -72], [-9, -66]], [[-13, -40], [12, -44], [0, -72]]]; let L = [], tr = null;
      for (let i = 0; i < W.length && T > 4; i++) { L = L.concat(await t.from(E[i], W[i], 0.9)); if (i === 2) { tr = await Truck.make(t, [[34, -67], [18, -66], [4, -63], [0.5, -54]], { speed: 8 }); t.go(() => t.say('c1_23')); } if (i > 1) t.heat(2); await t.until(() => T <= 0 || L.filter(f => !f.dead).length <= 2, 22); }
      await t.until(() => T <= 14); G.world.sky = 1; const h = await Heli.make(t, [{ p: [30, 60, 60], h: PI + 0.5 }, { p: [14, 34, 10], t: 5, h: PI + 0.4 }, { p: [2, 13, -24], t: 5, h: PI }, { p: [0.4, 0.25, -31.5], t: 5, h: PI }]); t.go(() => t.say('c1_24')); await t.until(() => h.done); done = 1; t.go(() => t.say('c1_25')); t.goal('헬기에 타라', { p: [0.4, 1, -31.5], n: '헬기' }); t.move(t.cra, [2.4, -31.5], { run: 1 }); t.move(t.mag, [-1.8, -31.5], { run: 1 }); await t.reach([0.4, 0, -31.5], 3.6);
      await t.black(1, 0.5); G.snd.siren(false); t.clear(); t.cine(true); G.ghost = true; ride(t, h, [t.mag, t.cra]); t.music('mu_sad', 2); apron(t); h.fly([{ p: [0.4, 0.3, -31.5], h: PI }, { p: [2, 16, -20], t: 5, h: PI * 0.7 }, { p: [20, 40, 20], t: 8, h: 0.6 }, { p: [60, 60, 90], t: 9, h: 0.5 }]); t.black(0, 1); await t.cam([{ p: [-10, 1.2, -40], l: [0.4, 3, -31.5], f: 52 }, { p: [-11, 2.4, -38], l: [3, 20, -16], t: 6, f: 48 }]); await h.inside(t, 'cabin', 7.5, () => t.say('c1_26', 0.7, 'c1_27')); await t.black(1, 1.4); t.cine(false);
    } },
  ],
};
