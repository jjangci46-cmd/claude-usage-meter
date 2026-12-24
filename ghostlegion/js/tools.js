// 이야기 연출 도구: 기다리기, 대사, 등장인물, 저장, 전투 구역
import { G, slowmo } from './game.js'; import { In } from './input.js'; import { Snd } from './sound.js'; import { Fighter } from './fighter.js'; import { Foe } from './foes.js'; import { give } from './items.js';
import { add, scl, fwd, rnd, PI, TAU, d2, yawTo, damp, turn, sin, cos, abs, clamp, min, max, mix3, hypot, wrap } from './math.js';
export const R = { run: 0, jobs: [] }; export class Stop extends Error {}
// 기다림은 모두 게임 시간에 묶는다. 다시 시작하면 앞 이야기는 조용히 끊긴다
export function tickJobs(dt) { for (const j of [...R.jobs]) { if (j.run !== R.run) { R.jobs.splice(R.jobs.indexOf(j), 1); j.no(new Stop()); continue; } j.t += dt; if (j.f ? j.f(dt, j.t) : j.t >= j.s) { R.jobs.splice(R.jobs.indexOf(j), 1); j.ok(); } } }
export const wait = s => new Promise((ok, no) => R.jobs.push({ run: R.run, s, t: 0, ok, no })), until = f => new Promise((ok, no) => R.jobs.push({ run: R.run, f, t: 0, ok, no }));
export const T = { skip: false }; export const skip = () => { T.skip = true; };
export const FACE = { calm: [0, 0, 0], sad: [0, 0.9, 0], cry: [0.15, 1, 0], angry: [1, 0, 0], hard: [0.6, 0, 0], smile: [0, 0, 0.42], joy: [0, 0, 1], soft: [0, 0.4, 0.28], fear: [0.2, 0.75, 0], wry: [0.3, 0, 0.3] };
export const NAME = { dowun: '차도운', yuna: '서유나', mata: '마태식', voice: '명부', kallen: '칼렌', jeok: '적귀', old: '노인', lost: '버려진 짐꾼', burden: '서른일곱', gubaek: '구백진', agent: '길드 요원', news: '뉴스', silvaen: '실바엔', scribe: '필경사', rhoden: '로덴', kal: '칼렌', maya: '마야', aug: '오귀스트', saseo: '사서', boy: '아이', seo: '윤서', ailen: '에일렌', kain: '카인', oh: '오태산', hunter: '헌터', first: '책의 첫 주인', mangeun: '만근', smith: '외눈 대장장이', oni: '도깨비 장사꾼', irae: '한이레', chief: '협회장' };
export class Npc extends Fighter {
  constructor(kind, p, yaw, clip, o = {}) { super(kind, p, yaw, o); this.npc = true; this.who = o.who ?? kind; this.rim = 1.3; this.rest = clip; this.play(clip); this.animate(0.01); }
  update(dt) {
    const f = this.follow; if (f && !this.to) { const h = G.hero, d = d2(this.p, h.p); if (d > f + 1.5) this.go2 = true; if (d < f) this.go2 = false; if (d > 26) { const b = add(h.p, fwd(G.cam.yaw), -5); if (G.W.free(b[0], b[2], 0.5)) this.p = [b[0], G.W.y(b[0], b[2]), b[2]]; } if (this.go2) { const s = d > 6 ? 6.4 : 3.4; this.yaw = turn(this.yaw, yawTo(this.p, h.p), 8, dt); this.step(s, dt); G.W.push(this.p, 0.4); } else this.play(this.rest, { fade: 0.25 }); }
    if (this.to) { const d = d2(this.p, this.to); if (d < 0.2) { this.to = null; this.play(this.rest ?? 'talk', { fade: 0.3 }); } else { this.yaw = turn(this.yaw, yawTo(this.p, this.to), 7, dt); this.step(this.sv ?? 1.6, dt); } } else if (this.watch && !this.go2) this.yaw = turn(this.yaw, yawTo(this.p, G.hero.p), 3, dt); this.animate(dt); if (!this.still) this.p[1] = G.W.y(this.p[0], this.p[2]);
  }
  step(s, dt) { const f = fwd(this.yaw); this.play(s > 3 ? 'run' : 'walk', { fade: 0.25 }); this.sp = s / (this.clip.v * this.k); this.p = add(this.p, f, s * dt); this.feet(dt, s, 0.6); }
}
const speaker = who => who === 'dowun' ? G.hero : G.npcs.find(n => n.who === who && !n.hide) ?? G.foes.find(n => n.who === who);
export async function say(who, t, mood = 'calm', mine) { if (T.skip) return; G.ui.say(NAME[who], t, false, who); if (who === 'voice') Snd.sfx('memory', 0.5, 0.35); In.buf.atk = In.buf.dodge = In.buf.ok = 0; const L = 1.1 + t.length * 0.085, s = speaker(who); if (s) s.md = FACE[mood]; if (mine) G.hero.md = FACE[mine]; await until((dt, q) => { if (s) s.talk = q < L * 0.8 ? abs(sin(q * 11)) * 0.55 * (0.6 + 0.4 * sin(q * 5)) : 0; return q > L || T.skip || (q > 0.2 && (In.take('atk') || In.take('dodge') || In.take('ok')) && !(G.ui.typing && (G.ui.typeAll(), true))); }); if (s) s.talk = 0; G.ui.unsay(); await wait(0.1); }
// 싸우는 중에 지나가는 한마디
export const bark = (who, t) => { (async () => { G.ui.say(NAME[who], t, true, who); await wait(1.4 + t.length * 0.085); G.ui.unsay(); })().catch(() => {}); };
export const cut = on => { G.cut = on; T.skip = false; G.ui.bars_(on); document.querySelector('#skip').classList.toggle('on', on); if (on) { G.hero.calm?.(); for (const s of G.shots) s.dead = true; } else { G.hero.act = false; G.hero.md = null; In.clear(); } };
export const npc = (k, p, y, c, o) => { const n = new Npc(k, p, y, c, o); n.p[1] = G.W.y(p[0], p[2]); G.npcs.push(n); return n; };
export const foe = (k, x, z, o = {}) => { const f = new (o.cls ?? Foe)(k, [o.x0 ?? x, 0, o.z0 ?? z], o.yaw ?? (o.x0 !== undefined ? yawTo([o.x0, 0, o.z0], [x, 0, z]) : PI), o); f.p[1] = G.W.y(f.p[0], f.p[2]) + (o.up ?? 0); if (o.x0 !== undefined) { f.dest = [x, 0, z]; f.go('enter'); } G.foes.push(f); return f; };
// 여러 마리를 한 번에: [[종류, x, z], ...]
export const pack = (name, L, o = {}) => L.map(([k, x, z, e = {}]) => foe(k, x, z, { pack: name, awake: false, see: 11, ...o, ...e }));
export const alive = p => G.foes.filter(f => !f.dead && f.pack === p).length, clear = () => until(() => !G.foes.some(f => !f.dead && !f.giant && !f.boss)), cleared = p => until(() => !alive(p));
export const face = async (yaw, t = 0.5) => { G.hero.faceTo = yaw; await wait(t); }, walk = async (x, z, v = 1.8) => { const h = G.hero, W = G.W, D = hypot(h.p[0] - x, h.p[2] - z); if (D > 9 || !W.clear(h.p, [x, 0, z])) { for (let a = 0; a < 12; a++) { const b = PI + (a % 2 ? 1 : -1) * a * 0.26, X = x + sin(b) * 4.6, Z = z + cos(b) * 4.6; if (W.free(X, Z, 0.5) && W.clear([X, 0, Z], [x, 0, z])) { h.p = [X, W.y(X, Z), Z]; break; } } } h.walk = [x, 0, z]; h.walkV = v; let t = 0; const most = min(D, 9) / v + 2.5; await until(d => (t += d) > most || !h.walk || T.skip); if (T.skip || h.walk) { G.hero.walk = null; G.hero.p[0] = x; G.hero.p[2] = z; } };
export const pose = (n, o) => { G.hero.cutPose = n; G.hero.play(n, o ?? { fade: 0.25 }); };
export const save = (n, heal = 0.4) => { G.cp = n; G.saveGame(); if (n) G.ui.toast('저장했다'); const h = G.hero; h.flask = max(h.flask, h.S.flask); h.hp = min(h.max, h.hp + h.max * heal); };
export const wall = (f, a, b, c) => { const w = { on: true, f, a, b, c }; G.W.walls.push(w); return w; };
// 발톱으로 건너는 자리. 못 건넜으면 언제든 다시 켜진다
// 건너면 뒤에 남은 적은 따라오지 못한다
export const hop = (z, zl, o = {}) => { const y = G.W.y(0, zl), k = { on: true, p: [0, y + 2.8, z], r: 30, pri: 6, arc: 3.3, land: [0, y, zl], go: q => { q.p[1] = G.W.y(q.p[0], q.p[2]); q.slamming = true; q.landed(); for (const f of G.foes) if (!f.dead && !f.boss && f.p[2] < z - 0.5 && f.p[2] > z - 40) { f.dead = true; f.hide = true; } o.done?.(); } }; G.hooks.push(k); G.things.push({ update() { const h = G.hero; k.on = !G.cut && (h.st === 'claw' || h.st === 'fly' || h.p[2] < z - 1); } }); return k; };
// 이야기 중에 새로 켜지는 등불 (다시 시작하면 사라진다)
export const lamps = (x, y, z, k = 1) => { const L = { p: [x, y, z], c: [1, 0.62, 0.3], r: 7, k: 0, pri: 0, lv: 1, b: 9 * k }; G.fx.fire.push({ x, y, z, k: 0.16 * k, sd: rnd(1), C: [null, [0.34, 0.18, 0.06], null], lamp: true, tmp: true, L }); G.R.lights.push(L); };
// 원 모양 전투 구역
export const ring = (x, z, r, c) => { const L = []; const n = 14; L.push({ on: true, f: (a, b) => r - hypot(a - x, b - z), a: [x, z], b: [x, z], ring: 1 }); G.W.walls.push(L[0]); const o = { dead: false, off: false, update() {}, draw() { if (this.off) return; const N = Math.ceil(r * 5); for (let i = 0; i < N; i++) { const a = (i / N) * TAU + 0.02 * sin(G.time + i), px = x + sin(a) * (r + 0.4), pz = z + cos(a) * (r + 0.4); if (!G.W.free(px, pz, -0.6)) continue; const y = G.W.y(px, pz), tk = G.thin?.(px, pz) ?? 1, q = (c ?? [2.6, 2.3, 2.0]).map(v => v * tk); G.R.put(3, px, y + 1.16, pz, 0.66, ...q, 0.3 * tk, 0, 1.24, 0, 0, 0, (i * 0.37) % 1); } } }; G.things.push(o); return { end() { L[0].on = false; o.dead = true; } }; };
export const until2 = (s, k = 0) => until((d, t) => t > s || (T.skip && t > k)); // 연출 중 기다림 (건너뛰기 가능)
export const narr = async L => { for (const t of L) { G.ui.narr(t); await until((d, s) => s > 1.8 + t.length * 0.07 || (s > 0.5 && (T.skip || In.take('atk') || In.take('dodge') || In.take('ok')))); G.ui.narr(''); await wait(0.45); } };
export const choose = async L => { T.skip = false; const me = R.run, i = await G.ui.choose(L); if (me !== R.run) throw new Stop(); In.clear(); return i; };
export const mem = id => !!G.run.mem[id], flag = id => G.run.flags[id], setFlag = (id, v = true) => { G.run.flags[id] = v; G.saveGame(); };
export const gift = (k, id) => { const o = give(k, id); if (o) { G.ui.item(k, o); G.hero.refresh(); G.saveGame(); } return o; };
export const shot = L => G.cam.shot(L), hold = (e, a, f) => G.cam.hold(e, a, f), back = (y, t = 0.7) => { G.cam.snap(y); G.cam.free0(t); };
export const talkCam = (a, b, side = 1, d = 1.5, h = 1.55) => { const m = mix3(a.p, b.p, 0.5), y = yawTo(a.p, b.p), e = add(add(a.p, fwd(y), -d * 0.55), [cos(y) * side * 0.75, 0, -sin(y) * side * 0.75]); hold([e[0], a.p[1] + h, e[2]], [b.p[0], b.p[1] + 1.42 * b.k, b.p[2]], 0.62); };
