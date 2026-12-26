// 작전: 어디에 누가 있고, 무엇을 하면 끝나는가
import * as T from 'three'; import { ops } from './ops.js'; import { perch, scrap } from './way.js'; import { course } from './course.js';
const R = Math.random, rnd = (a, b) => a + R() * (b - a), V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), pick = L => L[Math.floor(R() * L.length)], $ = id => document.getElementById(id);
export const MAPS = {
  warehouse: { name: '폐창고', note: '좁고 가깝다. 한 판에 오 분쯤 걸린다.', start: [0.6, -1.6, 0], modes: ['clear', 'take', 'sneak', 'bomb', 'twin', 'hold', 'course', 'range'], exit: [0.6, -1.4], gate: '들어온 곳',
    zones: [{ n: '들머리 통로', p: [0.4, 0, -13.6] }, { n: '사무실 앞', p: [3.4, 0, -28.4] }, { n: '뒤쪽 셔터 앞', p: [0.2, 0, -42.0] }],
    intel: [{ n: '들머리 책상', p: [-10.6, 0.8, -4.4] }, { n: '사무실 책상', p: [11.4, 0.8, -22.4] }, { n: '왼쪽 컨테이너 앞', p: [-9.6, 0.3, -31.2] }, { n: '오른쪽 컨테이너 뒤', p: [8.4, 0.3, -36.4] }, { n: '선반 뒤', p: [-11.7, 0.3, -24.4] }, { n: '프레스 옆', p: [11.6, 0.3, -36.9] }],
    entry: [[11.6, -29.0], [-11.9, -43.9], [11.8, -42.2], [0.8, -45.0], [-9.4, -31.0], [9.8, -22.8], [6.0, -44.6], [-5.2, -44.4], [-12.0, -31.0]],
    posts: [[3.6, -20.4, 0, 'rifle', [[3.6, -20.4], [-1.6, -21.6]]], [-7.9, -25.4, 0.4, 'smg', [[-7.9, -25.4], [-7.9, -17.6]]], [-1.2, -30.2, 0, 'rifle'], [5.9, -24.2, -0.5, 'm4'], [-9.6, -40.2, 0.2, 'shot'], [8.6, -38.4, 0, 'rifle', [[8.6, -38.4], [2.2, -39.4]]]] },
  yard: { name: '산업단지', note: '창고, 사무동, 컨테이너 야적장, 차고가 이어진 넓은 곳. 들어가는 길을 골라라.', start: [1.8, -3.0, 0], modes: ['clear', 'take', 'sneak', 'bomb', 'twin', 'hunt', 'hold', 'course'],
    zones: [{ n: '창고 가운데', p: [-28, 0, -42] }, { n: '사무동 로비', p: [28, 0, -25] }, { n: '컨테이너 마당', p: [20, 0, -54] }, { n: '차고 앞', p: [0, 0, -76] }, { n: '연료 탱크 앞', p: [-26, 0, -74] }, { n: '도로 가운데', p: [0, 0, -44] }],
    entry: [[-41.9, -66.4], [42.6, -67], [-20.6, -92.4], [28, -94], [42.4, -8], [-42.4, -8], [-42.6, -62.6], [42.2, -93], [41.8, -38], [-15, -94], [-42, -30], [2.2, -89.4]],
    posts: [
      [0, -30, 0, 'rifle', [[-3, -30], [3.4, -46], [-3.6, -56]]], [-10, -36, 0.5, 'm4', [[-10.8, -30.2], [-10.5, -56]]], [9.4, -30, -0.4, 'rifle', [[10.6, -32], [11, -40], [9.4, -24]]],
      [-22.8, -29, 0.6, 'shot'], [-28, -26, 0, 'rifle', [[-28, -24], [-26, -40], [-29, -53]]], [-35, -48, 1.2, 'smg'], [-21.5, -45, 0.4, 'rifle'], [-37, -31, 1.4, 'm4'],
      [20, -24, 1.57, 'rifle', [[18, -24], [38, -24], [28, -18]]], [20.4, -18.6, 0.3, 'shot'], [36.6, -29.6, -0.5, 'smg'], [27.8, -30.4, 0, 'rifle'],
      [19.4, -52, 0.2, 'rifle', [[11.6, -48], [12, -60], [27, -62]]], [36.6, -47.6, 0.5, 'smg', [[36.6, -47.4], [36.2, -58.6]]], [28.4, -47, -0.4, 'm4'],
      [-1.4, -70.4, 0, 'sniper'], [0.4, -82, 0, 'heavy'], [-9.4, -78.2, 0.3, 'rifle', [[-9.4, -78.2], [9.6, -78.4]]], [8.6, -87, -0.4, 'shot'],
      [-23.6, -78, 0.7, 'rifle', [[-23.6, -76], [-24.1, -91.2]]], [-40, -66, 0.9, 'm4', [[-41, -66], [-16, -67.4]]], [33, -73, -0.6, 'rifle', [[36, -70], [20, -71], [33, -82]]], [24, -84.6, -0.4, 'smg']],
    intel: [{ n: '창고 안쪽 사무실', p: [-37.4, 0.8, -54.0] }, { n: '사무동 북쪽 방', p: [24.2, 0.8, -32.0] }, { n: '사무동 남쪽 방', p: [31.6, 0.8, -20.6] }, { n: '차고 작업대', p: [-0.6, 0.8, -91.0] }, { n: '경비실', p: [8.0, 0.8, -3.4] }, { n: '컨테이너 안', p: [14.0, 0.3, -44.6] }, { n: '연료 탱크 옆', p: [-26.6, 0.3, -82.0] }], exit: [1.8, -2.6] },
  metro: { name: '지하철역', note: '문 닫힌 역. 전부 실내다. 대합실, 승강장, 멈춰 선 전동차, 선로 뒤의 관리 통로가 여러 갈래로 이어진다.', start: [21, -3.6, 0], deep: 1, far: 20, thin: 0.64, tight: 2, modes: ['clear', 'take', 'sneak', 'bomb', 'twin', 'hunt', 'hold', 'course'], times: ['day', 'night'], tn: { day: '전등 켜짐', night: '정전' },
    entry: [[-21, -2.6], [-43.0, -37.4], [43.4, -38.2], [36.8, -51.0], [-39.2, -50.4], [43.0, -22.6], [-38.0, -5.4], [32.2, -13.4], [-35.0, -20.2], [-34.6, -44.9], [40.4, -45.4], [0.4, -5.2], [-27.6, -42.03]],
    zones: [{ n: '개찰구 안쪽', p: [2.6, 0, -18.2] }, { n: '대합실 서쪽', p: [-16, 0, -18.4] }, { n: '역무실', p: [-30, 0, -19] }, { n: '승강장 가운데', p: [0, 0, -37] }, { n: '승강장 서쪽', p: [-25, 0, -36.8] }, { n: '승강장 동쪽', p: [20.6, 0, -36.0] }, { n: '건너편 선로', p: [3, 0, -46.7] }, { n: '공조실', p: [38.9, 0, -15.4] }],
    posts: [
      [3.2, -19.2, -2.4, 'rifle', [[3.2, -19.2], [-6.4, -20.2], [-6.6, -23.8]]], [-10.4, -12.2, -1.2, 'm4', [[-9.8, -12.2], [-18.6, -12.2]]], [-17.4, -21.6, -1.6, 'rifle'], [13.0, -21.4, -2.6, 'shot'], [-21.8, -17.2, -1.6, 'rifle', [[-21.8, -16.4], [-21.4, -23.6]]],
      [-28.4, -18.2, -1.6, 'smg'], [-32.6, -24.4, -1.2, 'm4'], [-26.0, -12.6, -1.6, 'shot'], [-37.6, -14, 0, 'rifle', [[-37.6, -7], [-37.6, -22.6]]], [-6.2, -3.6, -1.6, 'smg'], [30.2, -18.2, 1.2, 'shot'], [29.2, -23.8, 1.4, 'smg'], [38.2, -15.0, 1.2, 'rifle', [[38.8, -12.2], [38.8, -23.4]]],
      [-29.6, -36.0, -1.5, 'rifle', [[-32, -36.0], [-23, -35.8]]], [-15.8, -38.8, -1.5, 'smg'], [-2.2, -36.0, 3.0, 'm4', [[-2.2, -36.0], [-10, -35.6]]], [8.0, -39.0, 2.6, 'rifle', [[8, -39], [18.6, -39]]], [20.6, -36.0, 1.4, 'm4'], [33.4, -38.4, 1.5, 'rifle'], [9.4, -30.0, 2.9, 'shot'],
      [-27, -42.03, -1.57, 'smg', [[-33, -42.03], [-20, -42.03]]], [3.4, -42.03, -1.57, 'shield'], [27, -42.03, 1.57, 'smg', [[20, -42.03], [33, -42.03]]],
      [-30, -46.7, -1.57, 'heavy'], [8, -46.8, -1.57, 'm4'], [30, -45.8, 1.57, 'rifle', [[36, -45.6], [22, -45.4]]], [-10, -50.6, -1.57, 'shot', [[-22, -50.5], [0, -50.5]]], [16, -50.5, 1.57, 'smg'], [-41.6, -37.8, -1.5, 'rifle'], [34, -51, 1.4, 'smg']],
    intel: [{ n: '역무실 책상', p: [-29.4, 5.2, -21.3] }, { n: '기계실 배전반 뒤', p: [-29.4, 4.7, -14.6] }, { n: '빵집 계산대', p: [-8.6, 5.3, -3.6] }, { n: '남자 화장실', p: [27.0, 5.3, -15.6] }, { n: '공조실', p: [38.4, 4.7, -13.3] }, { n: '고객 대기실', p: [8.2, 1.9, -31.1] }, { n: '전기실', p: [-33.4, 0.5, -52.6] }, { n: '펌프실', p: [38.4, 0.5, -50.4] }, { n: '선로 끝 작업 칸', p: [-44.4, 0.9, -36.8] }], exit: [21, -3.2], gate: '2번 나가는 곳' },
  village: { name: '사막 마을', note: '좁은 골목과 시장 광장, 드나드는 집 열한 채. 옥상 세 곳은 바깥 계단으로 오른다.', start: [0.6, -2.0, 0], thin: 0.82, modes: ['clear', 'take', 'sneak', 'bomb', 'twin', 'hunt', 'hold', 'course'], times: ['day', 'night'],
    entry: [[1.0, -78.4], [38.6, -39.0], [-38.6, -42.0], [-37.4, -2.0], [37.6, -2.0], [-37.0, -78.0], [35.8, -78.3], [38.4, -60.0], [-38.4, -23.0], [16.2, -1.8], [-16, -78.2], [30.4, -78.0]],
    posts: [
      [0.8, -27.0, 0, 'rifle', [[0.6, -27], [-0.6, -17.6], [3.6, -33.0]]], [-12.2, -14.3, 0.8, 'smg'], [-7.2, -8.0, -0.9, 'shot'], [16.0, -9.0, -0.3, 'rifle', [[16.0, -7.8], [16.2, -25]]],
      [-9.8, -20.4, 0, 'sniper'], [22.6, -24.6, 0, 'm4', [[25.4, -20.4], [25.6, -25]]], [-26.4, -69.0, 0, 'sniper'],
      [-3.4, -37.0, 0, 'rifle', [[-3.4, -37], [2.4, -48.6], [-4.0, -52.6]]], [3.2, -47.4, -0.2, 'm4', [[3, -47], [11.4, -47.4]]], [0.6, -46.0, 0, 'heavy'], [-15.6, -32.6, 1.2, 'shot'], [-12.4, -40.4, 0.8, 'rifle', [[-12.0, -41.4], [-29.8, -40.6]]],
      [-26.8, -51.6, 0.6, 'rifle', [[-27, -51.4], [-24.4, -56.2]]], [-18.4, -54.6, 0.7, 'smg'], [-32.0, -28.0, 1.1, 'smg'], [-28.8, -8.6, 1.3, 'rifle', [[-28.6, -9], [-27.6, -18.6], [-20.4, -17.6]]],
      [7.6, -20.4, -0.4, 'm4'], [11.6, -24.6, -0.2, 'smg'], [35.0, -21.0, -1.0, 'shot'], [28.4, -49.4, -0.6, 'rifle', [[28.4, -49.4], [28.4, -54.8]]], [23.8, -42.4, -0.7, 'rifle', [[20, -41.6], [32, -41.8]]],
      [-8.6, -58.8, 0.2, 'm4'], [1.0, -65.0, 0, 'rifle', [[1, -62], [0.2, -76.6]]], [9.6, -61.8, -0.2, 'shot'], [21.6, -13.0, -0.8, 'smg'], [35.4, -69.0, -0.5, 'rifle', [[35.6, -66], [35.6, -73.8]]], [-15.8, -70.4, 0.5, 'smg', [[-15.8, -67], [-9.4, -77]]], [16.0, -75.6, -0.3, 'rifle', [[14, -77], [27.4, -75.8]]]],
    intel: [{ n: '남쪽 가게 안방', p: [-11.6, 0.8, -6.4] }, { n: '안뜰 집', p: [-20.2, 0.8, -10.8] }, { n: '찻집 부엌', p: [-21.4, 0.8, -30.2] }, { n: '짐꾼 여관', p: [-31.2, 0.8, -50.4] }, { n: '모퉁이 집', p: [6.2, 0.8, -20.4] }, { n: '동쪽 집', p: [36.4, 0.8, -29.4] }, { n: '빵집 뒷방', p: [8.8, 0.8, -65.8] }, { n: '부잣집', p: [33.0, 0.8, -55.4] }, { n: '북쪽 집', p: [-10.6, 0.8, -65.0] }], exit: [0.6, -2.4] },
};
export const MODES = { course: { name: '사격 코스', note: '정해진 길을 달리며 튀어나오는 과녁을 쏜다. 걸린 시간을 겨루고, 인질 과녁을 쏘면 5초, 놓친 과녁마다 3초를 더한다. 머리는 0.3초를 빼 준다.' }, clear: { name: '소탕', note: '안에 있는 적을 전부 쓰러뜨린다.' }, hold: { name: '생존', note: '끝없이 몰려온다. 몇 차례나 버티는지 겨룬다.' }, sneak: { name: '침투', note: '문서 세 개를 찾아 정문으로 빠져나온다. 들키면 증원이 온다.' }, take: { name: '점령', note: '표시된 곳 셋을 차례로 차지한다. 그 안에 서 있어야 하고, 적이 들어오면 멈춘다.' }, bomb: { name: '폭탄 해체', note: '시간 안에 폭탄 셋을 찾아 멈춘다. 곁에서 F 를 누르고 있어야 하고, 그동안은 못 쏜다.' }, twin: { name: '동시 해체', note: '짝지어진 폭탄을 몇 초 안에 함께 끈다. 하나를 끄고 되감으면, 지난 내가 그 일을 되풀이하는 동안 나는 짝에게 갈 수 있다.' }, hunt: { name: '표적 제거', note: '경호를 받는 표적을 찾아 쓰러뜨리고 빠져나온다. 들키면 표적이 달아난다.' }, range: { name: '사격 연습장', note: '적이 없다. 총과 부품을 마음껏 시험한다.' } };
export const TIMES = { day: { name: '낮' }, night: { name: '밤' }, rain: { name: '비 오는 밤' } };
const by = (o, lv) => o[lv] ?? o.hard; // 지옥은 어려움과 같은 머릿수로 시작한다

export class Base {
  constructor(G, M) { this.G = G; this.M = M; this.t = 0; this.stage = 0; this.alarmed = false; }
  kinds() { return ['ak', 'm4', 'mp5', 'm870', 'm24', 'm249']; }
  put(P, o = {}) { const G = this.G, [x, z, y, k, w] = P, q = G.world.nav.dist(x, z) > 0.34 ? { x, z } : G.nearSpot(V(x, 0, z), 0) || { x, z }; return G.add(q.x, q.z, y ?? 0, { kind: k, patrol: w, ...o }); }
  away(r = this.M.far || 16) { const [x, z] = this.M.start; return this.M.posts.filter(p => this.M.posts.length < 13 || Math.hypot(p[0] - x, p[1] - z) > r); }
  tokens(L) { return L[Math.min(L.length - 1, this.stage)]; }
  left() { return this.G.foes.filter(f => !f.dead).length + (this.G.queue?.length || 0); }
  mark() { return []; } alert() {} kill() {} label() { return ['남은 적', this.left()]; } update() {} end() {} keep() { return 9; }
}
// 소탕
class Clear extends Base {
  start() { const G = this.G, big = this.M.posts.length > 12, P = this.away(), cut = (by({ easy: 0.66, normal: 0.8, hard: 0.95 }, G.lv) + G.size * 0.06) * (this.M.thin || 1); this.big = big; if (big) for (const p of P) { if (p[3] !== 'heavy' && p[3] !== 'sniper' && R() > cut) continue; this.put(p); } else for (const p of P.slice(0, 4)) this.put(p); this.waves = big ? [] : [['rifle', 'smg', 'm4', 'shot', 'rifle', ...['m4', 'smg'].slice(0, Math.ceil(G.size / 2))], ['shield', 'rifle', 'm4', 'shot', 'smg', 'heavy', 'rifle', ...['rifle', 'm4', 'smg'].slice(0, G.size)]]; this.qrf = big ? 2 : 0; this.total = this.left() + this.waves.reduce((a, w) => a + w.length, 0); G.say(big ? '조용히 들어가면 유리하다' : '들키기 전에 먼저 쏴라', 3); }
  label() { return ['남은 적', Math.max(0, this.left() + this.waves.reduce((a, w) => a + w.length, 0))]; }
  alert() { if (!this.big || this.alarmed) return; this.alarmed = true; this.stage = 1; this.at = this.t + rnd(16, 26); this.G.say('들켰다. 곧 증원이 온다', 2.6); }
  last() { return !this.G.queue.length && !this.waves.length && !(this.at && this.qrf) && !this.G.foes.some(f => !f.dead); }
  update(dt) {
    const G = this.G; this.t += dt; const alive = G.foes.filter(f => !f.dead); if (this.big) { if (this.at && this.t > this.at && this.qrf > 0) { this.qrf--; this.stage = Math.min(2, this.stage + 1); const L = this.qrf ? ['rifle', 'smg', 'rifle', 'shot'] : ['shield', 'm4', 'smg', 'heavy', 'rifle']; G.queue.push(...L.slice(0, by({ easy: 3, normal: 4, hard: 5 }, G.lv)), ...['rifle', 'm4', 'smg'].slice(0, G.size)); G.say('증원이 들어온다', 2.6); this.at = this.qrf ? this.t + rnd(50, 75) : 0; } if (!alive.length && !G.queue.length && !(this.at && this.qrf && this.alarmed && this.t < this.at && false)) { this.wt = (this.wt || 0) + dt; if (this.wt > 1.6) { G.finish(true); } } else this.wt = 0; return; }
    if (G.queue.length || alive.length > (this.stage === 0 ? 0 : 1)) { this.wt = 0; return; } this.wt = (this.wt || 0) + dt; if (this.waves.length) { if (this.wt > (this.stage === 0 ? 4 : 2.5)) { this.stage++; this.wt = 0; G.queue.push(...this.waves.shift()); G.resupply(1); G.say(this.waves.length ? '증원이 들어온다' : '마지막이다. 전부 몰려온다', 3); } } else if (!alive.length && this.wt > 1.6) G.finish(true);
  }
  mark() { const L = this.G.foes.filter(f => !f.dead); return this.big && L.length + this.G.queue.length <= 4 && this.t > 40 ? L.map(f => ({ p: f.m.pos, c: 'foe' })) : []; }
  result() { return ['다 쓰러뜨렸다', '당했다']; }
}
// 생존
class Hold extends Base {
  start() { this.n = 0; this.rest = 6; this.G.say('곧 몰려온다. 숨을 곳부터 찾아라', 3.5); }
  roster(n) { const c = Math.round(((by({ easy: 3, normal: 4, hard: 5 }, this.G.lv)) + n * 1.35) * (1 + this.G.size * 0.22)), L = []; for (let i = 0; i < c; i++) { const r = R(); L.push(n >= 4 && i === 0 ? 'heavy' : n >= 3 && n % 2 && i === 2 ? 'shield' : n >= 7 && i === 3 ? 'shield' : n >= 3 && i === 1 && this.G.world.open && !this.G.world.under ? 'sniper' : r < 0.42 ? 'rifle' : r < 0.62 ? 'm4' : r < 0.82 || n < 2 ? 'smg' : 'shot'); } if (n >= 8) L.push('heavy'); return L; }
  label() { return this.rest > 0 ? ['다음 물결까지', Math.ceil(this.rest)] : [this.G.run ? `물결 ${this.n}/${this.G.run.waves}` : `${this.n}번째 물결`, this.left()]; }
  update(dt) { const G = this.G; this.t += dt; if (this.rest > 0) { this.rest -= dt; if (this.rest <= 0) { this.n++; this.stage = Math.min(2, Math.floor(this.n / 3)); G.queue.push(...this.roster(this.n)); const boss = G.run ? this.n === G.run.waves : this.n % 10 === 0; if (boss) { G.queue.splice(2, 0, 'boss', 'shield'); G.snd.play('radio', 0.7, 0.7); } G.say(boss ? '대장이 직접 내려온다' : `${this.n}번째 물결`, boss ? 3.4 : 2.4); G.st.wave = this.n; } return; } if (!G.queue.length && !G.foes.some(f => !f.dead)) { this.rest = 11; G.resupply(1); G.st.held = this.n; if (G.run && this.n >= G.run.waves) return G.finish(true); G.crew.back(G.size); G.pl.band = Math.min(G.bands, G.pl.band + 1); G.say('막아 냈다. 탄약과 붕대를 채웠다', 3); } }
  mark() { const L = this.G.foes.filter(f => !f.dead); return L.length + this.G.queue.length <= 3 && this.rest <= 0 ? L.map(f => ({ p: f.m.pos, c: 'foe' })) : L.filter(f => f.kind === 'boss').map(f => ({ p: f.m.pos, c: 'foe' })); }
  last() { return !!this.G.run && this.n >= this.G.run.waves && !this.G.queue.length && !this.G.foes.some(f => !f.dead); }
  result() { return ['막아 냈다', `${this.n}번째 물결에서 쓰러졌다`]; }
}
// 침투
class Sneak extends Base {
  start() {
    const G = this.G, P = this.away(), cut = by({ easy: 0.6, normal: 0.78, hard: 1 }, G.lv); for (const p of P) if (p[3] !== 'heavy' && R() < cut) this.put(p); const L = [...this.M.intel].sort(() => R() - 0.5).slice(0, 3); this.docs = L.map(q => { const o = doc(); o.position.copy(perch(G, this.M, q.p)); o.position.y += 0.012; o.rotation.y = R() * 6.28; G.scene.add(o); return { o, n: q.n, got: false }; }); this.got = 0; G.keen = by({ easy: 0.7, normal: 1, hard: 1.4 }, G.lv); G.say('문서 세 개를 찾아라. Tab 을 누르면 가까운 문서까지 바닥에 길이 보인다', 6);
  }
  label() { return this.got < 3 ? ['찾은 문서', `${this.got}/3`] : ['탈출', this.gate]; }
  get gate() { return this.M.gate || '정문'; }
  alert() { if (this.alarmed) return; this.alarmed = true; this.stage = 1; this.at = this.t + rnd(14, 22); this.G.snd.siren(true); this.G.say('들켰다. 경보가 울린다', 3); this.G.st.seen = 1; }
  update(dt) {
    const G = this.G, p = G.pl; this.t += dt; for (const d of this.docs) if (!d.got) { d.o.userData.g.material.uniforms.o.value = (0.48 + 0.26 * Math.sin(this.t * 4)) * (1 - 0.88 * (G.nv || 0)); const l = Math.hypot(d.o.position.x - p.pos.x, d.o.position.z - p.pos.z); if (l < 10 && (d.bt = (d.bt || 0) - dt) <= 0) { d.bt = 0.5 + l * 0.14; G.snd.play('beep', 0.6, 1.7, d.o.position, { near: 2.5 }); } if (l < 1.7 && Math.abs(d.o.position.y - (p.gy || 0)) < 1.7) { d.got = true; scrap(G, d.o); this.got++; G.snd.play('pick', 0.8); G.snd.play('beep', 0.4); G.say(this.got < 3 ? `문서를 챙겼다. ${3 - this.got}개 남았다` : `다 찾았다. ${this.gate}으로 빠져나가라`, 3); if (this.got === 3) this.stage = Math.max(1, this.stage); } }
    if (this.alarmed) { if (this.at && this.t > this.at) { G.queue.push(...['rifle', 'smg', 'shot', 'm4', 'rifle'].slice(0, by({ easy: 2, normal: 4, hard: 5 }, G.lv))); this.at = this.t + rnd(45, 60); this.stage = 2; this.nq = (this.nq || 0) + 1; if (this.nq >= 3) this.at = 0; } if (this.t > 0 && !this.quiet && !G.foes.some(f => !f.dead && f.alert)) { this.quiet = 1; G.snd.siren(false); } }
    if (this.got === 3 && Math.hypot(p.pos.x - this.M.exit[0], p.pos.z - this.M.exit[1]) < 3.2) G.finish(true);
  }
  mark() { return this.got < 3 ? this.docs.filter(d => !d.got).map(d => ({ p: d.o.position, c: 'goal', n: d.n })) : [{ p: V(this.M.exit[0], 0, this.M.exit[1]), c: 'goal', n: this.gate }]; }
  end() { this.G.snd.siren(false); for (const d of this.docs || []) scrap(this.G, d.o); }
  result() { return [this.G.st.seen ? '문서를 들고 빠져나왔다' : '아무도 모르게 빠져나왔다', '당했다']; }
}
// 점령: 세 곳을 차례로 차지하고 버틴다
class Take extends Base {
  start() {
    const G = this.G, L = [...(this.M.zones || this.M.intel)].sort(() => R() - 0.5), Z = []; for (const q of L) if (Z.length < 3 && Z.every(z => Math.hypot(z.p[0] - q.p[0], z.p[2] - q.p[2]) > 17) && Math.hypot(q.p[0] - G.pl.pos.x, q.p[2] - G.pl.pos.z) > 14) Z.push(q); for (const q of L) if (Z.length < 3 && !Z.includes(q)) Z.push(q); Z.sort((a, b) => Math.hypot(a.p[0] - G.pl.pos.x, a.p[2] - G.pl.pos.z) - Math.hypot(b.p[0] - G.pl.pos.x, b.p[2] - G.pl.pos.z));
    this.Z = Z.map(q => ({ n: q.n, x: q.p[0], z: q.p[2] })); this.i = 0; this.k = 0; this.r = 6; this.up = 0; const g = (this.g = ringline(this.r)); G.scene.add(g); this.go(); G.say('표시된 곳을 차지하고 버텨라', 3.5);
  }
  go() { const G = this.G, z = this.Z[this.i]; this.g.lay(G.world.nav, z.x, z.z); this.k = 0; this.up = 0; this.stage = Math.min(2, this.i); const n = by({ easy: 3, normal: 4, hard: 6 }, G.lv) + G.size + this.i - (this.M.tight || 0), P = [...this.M.posts].filter(p => p[3] !== 'sniper' && Math.hypot(p[0] - G.pl.pos.x, p[1] - G.pl.pos.z) > 12).sort((a, b) => Math.hypot(a[0] - z.x, a[1] - z.z) - Math.hypot(b[0] - z.x, b[1] - z.z)); for (const p of P.slice(0, n)) this.put(p); }
  label() { return [`점령 ${Math.min(3, this.i + 1)}/3`, `${Math.floor(this.k * 100)}%`]; }
  update(dt) {
    const G = this.G; this.t += dt; const z = this.Z[this.i]; if (!z) return; const d = (p, r) => Math.hypot(p.x - z.x, p.z - z.z) < r, me = d(G.pl.pos, this.r), foe = G.foes.some(f => !f.dead && d(f.m.pos, this.r)), help = G.mates.filter(f => !f.dead && d(f.m.pos, this.r + 1)).length, c = this.g.material.uniforms.c.value; if (me && !foe) this.k += (dt / by({ easy: 14, normal: 18, hard: 22 }, G.lv)) * (1 + 0.2 * help); else if (!me) this.k = Math.max(0, this.k - dt / 45); c.set(foe && me ? '#ff5a3c' : me ? '#7fe0a8' : '#ffd27a'); this.g.material.uniforms.o.value = (0.62 + 0.14 * Math.sin(this.t * 3)) * (G.night ? 0.30 * (1 - 0.8 * (G.nv || 0)) : 1); if (foe && me && !this.ct) { this.ct = 6; G.say('안에 적이 있다', 1.4); } this.ct = Math.max(0, (this.ct || 0) - dt);
    const w = n => { const L = []; for (let i = 0; i < n; i++) L.push(pick(['rifle', 'm4', 'smg', 'shot', 'rifle'])); if (this.i === 2 && this.up === 2) L.push('heavy'); if (this.i === 1 && this.up === 2) L.push('shield'); G.queue.push(...L); G.say('적이 되찾으러 온다', 2); }, n = by({ easy: 2, normal: 3, hard: 4 }, G.lv) + Math.ceil(G.size / 2) - (this.M.tight ? 1 : 0); if (me && this.up === 0 && this.k > 0.06) { this.up = 1; w(n + this.i); } if (this.up === 1 && this.k > 0.5) { this.up = 2; w(n + this.i); }
    if (this.k >= 1) { this.i++; G.snd.play('beep', 0.7); G.snd.play('radio', 0.4); if (this.i >= 3) { this.k = 1; G.finish(true); return; } G.resupply(0.7); G.pl.band = Math.min(G.bands, G.pl.band + 1); G.say(`차지했다. 다음은 ${this.Z[this.i].n}`, 3); this.go(); }
  }
  mark() { const z = this.Z[this.i]; return z ? [{ p: V(z.x, 0, z.z), c: 'goal', n: z.n, r: this.r - 0.5 }] : []; }
  end() { if (this.g) { this.G.scene.remove(this.g); this.g.geometry.dispose(); this.g.material.dispose(); this.g = null; } }
  result() { return ['세 곳을 모두 차지했다', '당했다']; }
}
// 바닥에만 그리는 점령 선: 땅 높이를 따라간다. 몸이나 벽을 물들이지 않는다
function ringline(r) {
  const n = 160, W = [r - 0.42, r - 0.10, r - 0.10, r], A = [0, 0.16, 1, 1], P = new Float32Array((n + 1) * 12), E = new Float32Array((n + 1) * 8), I = []; for (let i = 0; i <= n; i++) for (let k = 0; k < 4; k++) { E[(i * 4 + k) * 2] = A[k]; E[(i * 4 + k) * 2 + 1] = i / n; } for (let i = 0; i < n; i++) for (const k of [0, 2]) { const a = i * 4 + k; I.push(a, a + 1, a + 4, a + 1, a + 5, a + 4); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('e', new T.BufferAttribute(E, 2)); g.setIndex(I); const o = new T.Mesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -12, uniforms: { c: { value: new T.Color('#ffd27a') }, o: { value: 0.6 } }, vertexShader: 'attribute vec2 e; varying vec2 v; void main(){ v = e; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'uniform vec3 c; uniform float o; varying vec2 v; void main(){ float d = abs(fract(v.y * 40.) - .5) * 2., a = v.x > .9 ? smoothstep(.84, .78, d) : v.x; gl_FragColor = vec4(c * 1.15, a * o); }' })); o.renderOrder = 1.5; o.frustumCulled = false;
  o.lay = (nav, x, z) => { const y0 = nav.ground?.(x, z) || 0; for (let i = 0; i <= n; i++) { const t = (i / n) * 6.28319; for (let k = 0; k < 4; k++) { const u = x + Math.cos(t) * W[k], w = z + Math.sin(t) * W[k], y = nav.ground?.(u, w) || 0; P.set([u, (Math.abs(y - y0) < 1.6 ? y : y0) + 0.018, w], (i * 4 + k) * 3); } } g.attributes.position.needsUpdate = true; }; return o;
}
function doc() { const g = new T.Group(), M = (c, r = 0.85) => new T.MeshStandardMaterial({ color: c, roughness: r }), m = new T.Mesh(new T.BoxGeometry(0.25, 0.020, 0.33), M('#c99a4a')), p = new T.Mesh(new T.BoxGeometry(0.22, 0.008, 0.30), M('#f4f1e8')), t = new T.Mesh(new T.BoxGeometry(0.25, 0.0215, 0.05), M('#b3261e')); p.position.set(0.007, 0.012, 0.009); t.position.z = -0.10; m.add(p, t); const h = new T.Mesh(new T.CylinderGeometry(0.13, 0.22, 1.5, 24, 1, true), new T.ShaderMaterial({ transparent: true, blending: T.AdditiveBlending, depthWrite: false, uniforms: { o: { value: 0.5 } }, vertexShader: 'varying float f, y; void main(){ y = uv.y; vec4 v = modelViewMatrix * vec4(position, 1.); f = abs(dot(normalize(normalMatrix * normal), normalize(-v.xyz))); gl_Position = projectionMatrix * v; }', fragmentShader: 'uniform float o; varying float f, y; void main(){ float k = pow(f, 2.2) * pow(1. - y, 1.3) * o; gl_FragColor = vec4(vec3(1., .74, .34) * k * 1.5, k); }' })); h.position.y = 0.76; g.add(m, h); g.userData.g = h; return g; }
// 사격 연습장: 서 있는 과녁과 좌우로 움직이는 과녁
class Range extends Base {
  start() {
    const G = this.G, tx = target(), mk = (x, z, mv) => { const g = new T.Group(), m = new T.Mesh(new T.BoxGeometry(0.46, 0.92, 0.02), [0, 1, 2, 3, 4, 5].map(i => new T.MeshStandardMaterial(i === 4 ? { map: tx, roughness: 0.85, side: T.DoubleSide } : { color: '#8a7350', roughness: 0.9 }))), p = new T.Mesh(new T.BoxGeometry(0.05, 1.0, 0.05), new T.MeshStandardMaterial({ color: '#3a3f39', roughness: 0.7, metalness: 0.4 })); m.position.y = 1.24; p.position.y = 0.4; m.castShadow = p.castShadow = true; g.add(m, p); g.position.set(x, 0, z); G.scene.add(g); return { g, m, x, z, mv, t: 0, down: 0 }; };
    this.L = [[-3.0, -8], [3.0, -9.5], [0.2, -14], [-4.2, -17], [4.0, -20.5], [-1.4, -26, 1], [2.4, -33, 1], [-3.4, -38], [3.4, -43.6], [0, -44.4]].map(a => mk(...a)); this.dmg = 0; this.hits = []; G.say(`탄약이 줄지 않는다. 2번과 1번으로 총을 바꾼다${G.lab ? '. ESC 를 누르면 작업대로 돌아간다' : ''}`, 4);
  }
  label() { const h = this.hits.filter(x => this.t - x[0] < 3); return ['초당 피해', h.length > 1 ? Math.round(h.reduce((a, x) => a + x[1], 0) / Math.max(0.5, this.t - h[0][0])) : 0]; }
  ray(o, d, max) { let best = null; for (const q of this.L) { if (q.down > 0.3) continue; const z = q.g.position.z + 0.01, t = (z - o.z) / (d.z || 1e-9); if (t <= 0 || t > max || (best && t > best.d)) continue; const x = o.x + d.x * t - q.g.position.x, y = o.y + d.y * t; if (Math.abs(x) < 0.23 && y > 0.78 && y < 1.70) best = { d: t, q, part: Math.hypot(x, (y - 1.52) * 0.9) < 0.10 ? 'head' : Math.hypot(x * 1.1, y - 1.16) < 0.24 ? 'chest' : 'arm', x, y }; } return best; }
  shot(h, dmg) { this.hits.push([this.t, dmg]); if (this.hits.length > 200) this.hits.shift(); h.q.hp = (h.q.hp ?? 100) - dmg; const w = Math.hypot(h.q.g.position.x - this.G.pl.pos.x, h.q.g.position.z - this.G.pl.pos.z); $('say').textContent = `${Math.round(dmg)} · ${h.part === 'head' ? '머리' : h.part === 'chest' ? '몸통' : '바깥'} · ${w.toFixed(0)}m`; $('say').classList.add('on'); this.sy = 1.2; if (h.q.hp <= 0) { h.q.down = 1; h.q.hp = 100; h.q.t = this.t; this.G.mark(true); } }
  update(dt) { this.t += dt; if (this.sy > 0 && (this.sy -= dt) <= 0) $('say').classList.remove('on'); for (const q of this.L) { if (q.mv) q.g.position.x = q.x + Math.sin(this.t * 0.7 + q.z) * 2.4; q.down = q.down && this.t - q.t > 1.6 ? Math.max(0, q.down - dt * 2) : q.down; q.g.rotation.x = -Math.min(1, q.down > 0 ? Math.min((this.t - q.t) * 6, q.down * 1.2) : 0) * 1.45; } }
  end() { for (const q of this.L || []) scrap(this.G, q.g); }
  result() { return ['', '']; }
}
let TG; function target() { if (TG) return TG; const c = new OffscreenCanvas(256, 512), x = c.getContext('2d'); x.fillStyle = '#d9d2bd'; x.fillRect(0, 0, 256, 512); x.fillStyle = '#26282a'; x.beginPath(); x.ellipse(128, 100, 48, 62, 0, 0, 7); x.fill(); x.beginPath(); x.moveTo(24, 512); x.lineTo(24, 250); x.quadraticCurveTo(30, 186, 100, 176); x.lineTo(156, 176); x.quadraticCurveTo(226, 186, 232, 250); x.lineTo(232, 512); x.fill(); x.strokeStyle = '#d9d2bd'; for (const r of [34, 66, 98]) { x.lineWidth = 3; x.beginPath(); x.arc(128, 300, r, 0, 7); x.stroke(); } x.beginPath(); x.arc(128, 96, 24, 0, 7); x.stroke(); TG = new T.CanvasTexture(c); TG.colorSpace = T.SRGBColorSpace; TG.anisotropy = 8; return TG; }
const OPS = ops(Base), Course = course(Base, target);
export const make = (G, map, mode) => new { clear: Clear, hold: Hold, sneak: Sneak, take: Take, range: Range, course: Course, ...OPS }[mode](G, MAPS[map]);
