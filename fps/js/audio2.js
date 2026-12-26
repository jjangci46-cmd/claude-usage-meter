// 이야기의 소리: 대사, 음악, 새 효과음. 기존 Snd 의 오디오 문맥과 종류별 크기를 그대로 쓴다
//   const A = new Audio2(snd); await A.load();            처음 이야기를 시작할 때 한 번. 기다리지 않아도 된다
//   const l = A.line('c1_04'); await l.promise;           l.dur 초, l.stop()
//   A.music('mu_fight1', 1.5); A.music(null, 3);          겹쳐 넘기기
//   const h = A.loop('x_heli_in', 0.8); h.gain(0.4); h.rate(1.1); h.stop(1);
//   A.play('x_mortar_fire', 1, 1, { pos });               자리를 주면 기존 Snd 처럼 거리, 방향, 벽을 따진다
//   A.pause(); A.resume();                                대사와 음악은 멈춘 데서 이어진다
// 소리가 막혀 있어도(문맥이 없거나 멈춤, 파일을 못 받음) line().dur 과 promise 는 그대로라 이야기가 멈추지 않는다
import { LINES } from './script.js';
const now = () => performance.now() / 1000, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), KEEP = { vo: 10, mus: 2, fx2: 99 };
// 대사, 음악, 효과음의 기본 크기. 대사가 음악보다 늘 8dB 넘게 크도록 맞췄다
const BASE = { line: 1.1, music: 0.62, fx: 1 }, DUCK = { music: 0.45, loop: 0.62, amb: 0.6 };

// 무전으로 들리는 줄인가. 소리치는 줄도 하늘에 있는 사람들과 멀리 떨어진 몇 줄은 무전이다(art/lines.py 의 rd). 무전은 폭발에 귀가 먹어도 또렷하다
const RD = new Set(['c2_13', 'c3_07', 'c3_08', 'c5_08', 'c7_07', 'c9_10', 'c9_13']), isRadio = n => { const L = LINES[n]; return L ? L[3] === 1 || RD.has(n) || (L[3] === 2 && /kes|gos|nav/.test(L[0])) : /^b_(kes|owl|kee|gos|nav)_/.test(n); };
// 멈출 수 있는 시계: 초가 지나면 끝난다. 소리가 나든 말든 이야기의 시간은 이것이 센다
class Clock {
  constructor(sec, done) { this.left = sec; this.done = done; this.go(); }
  go() { this.t = now(); this.id = setTimeout(() => { this.id = 0; this.left = 0; const f = this.done; this.done = null; f?.(); }, Math.max(0, this.left) * 1000); }
  hold() { if (!this.id) return; clearTimeout(this.id); this.id = 0; this.left -= now() - this.t; }
  set(sec) { if (!this.done) return; const run = !!this.id; clearTimeout(this.id); this.id = 0; this.left = sec; if (run) this.go(); }
  end() { clearTimeout(this.id); this.id = 0; const f = this.done; this.done = null; f?.(); }
}

// 소리 하나. 멈췄다가 그 자리에서 이어 낼 수 있다
class Tone {
  constructor(A, buf, to, { g = 1, r = 1, info, at = 0, fade = 0, pan = 0 } = {}) {
    const x = A.x; Object.assign(this, { A, x, buf, r, off: 0, at }); this.L = info?.[3] ? info[2] : 0; this.lo = info?.[3] || 0; this.len = this.L || buf.duration;   // 고리는 표에 적힌 한 바퀴만큼만 돈다. 앞뒤에 고리가 이어 붙어 있어 이음매가 없다
    this.a = x.createGain(); this.f = x.createGain(); this.a.gain.value = g; let p = this.a.connect(this.f); if (pan && x.createStereoPanner) { this.pn = x.createStereoPanner(); this.pn.pan.value = pan; p = p.connect(this.pn); } p.connect(to);
    if (fade) { const n = 33, c = new Float32Array(n); for (let i = 0; i < n; i++) c[i] = Math.sin((i / (n - 1)) * Math.PI / 2); this.a2 = x.createGain(); this.a.disconnect(); this.a.connect(this.a2).connect(this.f); this.a2.gain.setValueAtTime(0, x.currentTime); this.a2.gain.setValueCurveAtTime(c, x.currentTime, fade); }
    if (!A.held) this.go();
  }
  go() {
    if (this.s || this.dead) return; const s = (this.s = this.x.createBufferSource()); s.buffer = this.buf; s.playbackRate.value = this.r; if (this.L) { s.loop = true; s.loopStart = this.lo; s.loopEnd = this.lo + this.L; } s.connect(this.a); this.t = this.x.currentTime + this.at; s.start(this.t, this.lo + this.off); this.at = 0;
    s.onended = () => { if (this.s === s) { this.s = null; this.kill(); } };
  }
  hold() { const s = this.s; if (!s) return; this.off += Math.max(0, this.x.currentTime - this.t) * this.r; if (this.L) this.off %= this.L; else if (this.off >= this.len) return this.kill(); this.s = null; s.onended = null; this.f.gain.setTargetAtTime(0, this.x.currentTime, 0.012); s.stop(this.x.currentTime + 0.06); this.quiet = 1; }
  back() { if (this.quiet) { this.quiet = 0; const g = this.f.gain, t = this.x.currentTime; g.cancelScheduledValues(t); g.setTargetAtTime(1, t, 0.02); } this.go(); }
  rate(r, z = 0.06) { r = clamp(r, 0.05, 8); if (this.s) { const t = this.x.currentTime; this.off += Math.max(0, t - this.t) * this.r; if (this.L) this.off %= this.L; this.t = Math.max(t, this.t); this.s.playbackRate.setTargetAtTime(r, t, z); } this.r = r; }
  gain(g, z = 0.08) { this.a.gain.setTargetAtTime(g, this.x.currentTime, z); }
  stop(fade = 0.05) { if (this.dead || this.leaving) return; this.leaving = 1; if (!this.s) return this.kill(); const t = this.x.currentTime; this.f.gain.cancelScheduledValues(t); this.f.gain.setTargetAtTime(0, t, Math.max(0.004, fade / 4)); try { this.s.stop(t + fade * 1.3 + 0.03); } catch { this.kill(); } }
  kill() { if (this.dead) return; this.dead = 1; const s = this.s; this.s = null; if (s) { s.onended = null; try { s.stop(); } catch {} } this.f.disconnect(); this.pn?.disconnect(); this.A.live.delete(this); this.end?.(); }
}

export class Audio2 {
  constructor(snd, base = 'data/') {
    this.snd = snd; this.base = base; this.tab = { vo: {}, mus: {}, fx2: {} }; this.raw = {}; this.buf = new Map(); this.live = new Set(); this.talk = new Set(); this.clocks = new Set(); this.held = false;
    // 표(작다)는 바로 받아 둔다. 그래야 소리를 받기 전에도 대사의 길이를 안다
    this.ready = Promise.all(Object.keys(this.tab).map(k => fetch(`${base}${k}.json`).then(r => (r.ok ? r.json() : {})).then(j => (this.tab[k] = j)).catch(() => {})));
  }
  get x() { return this.snd?.x || null; }
  get on() { const x = this.x; return !!x && x.state !== 'closed' && !!this.snd.cat; }
  // 소리 파일을 받는다. 효과음은 바로 풀고, 대사와 음악은 쓸 때 푼다(음악 한 곡이 풀면 30MB 라서). say(0~1) 로 얼마나 받았는지 알려 준다
  load(say) {
    return (this.loading ||= (async () => {
      await this.ready; let got = 0, all = 0; const part = {};
      await Promise.all(Object.keys(this.tab).map(async k => {
        try {
          const r = await fetch(`${this.base}${k}.mp3`); if (!r.ok) return; all += +r.headers.get('content-length') || 0; const rd = r.body?.getReader?.(); if (!rd) return void (this.raw[k] = await r.arrayBuffer()); const L = [];
          for (;;) { const { done, value } = await rd.read(); if (done) break; L.push(value); got += value.length; say?.(all ? Math.min(1, got / all) : 0); }
          const o = new Uint8Array(L.reduce((a, b) => a + b.length, 0)); let i = 0; for (const b of L) { o.set(b, i); i += b.length; } this.raw[k] = o.buffer; part[k] = 1;
        } catch {}
      }));
      this.done = 1; if (this.on) await this.warm(); say?.(1); return part;
    })());
  }
  // 효과음을 모두 풀어 기존 Snd 의 소리 상자에도 넣는다. 그러면 snd.play('x_rocket', 1, 1, 자리) 로도 낼 수 있다
  warm() { return (this.warming ||= Promise.all(Object.keys(this.tab.fx2).map(n => this.get(n).then(b => { if (b && this.snd.b) this.snd.b[n] = b; })))); }
  kind(n) { return n in this.tab.vo ? 'vo' : n in this.tab.mus ? 'mus' : n in this.tab.fx2 ? 'fx2' : null; }
  // 풀린 소리. 대사와 음악은 최근 것만 들고 있는다
  get(n) {
    const k = this.kind(n), q = k && this.tab[k][n]; if (!q || !this.raw[k] || !this.x) return Promise.resolve(null); let p = this.buf.get(n);
    if (!p) { p = this.x.decodeAudioData(this.raw[k].slice(q[0], q[0] + q[1])).catch(() => { this.buf.delete(n); return null; }); this.buf.set(n, p); const L = [...this.buf.keys()].filter(m => this.kind(m) === k); for (const m of L.slice(0, Math.max(0, L.length - KEEP[k]))) this.buf.delete(m); } else if (k !== 'fx2') { this.buf.delete(n); this.buf.set(n, p); } return p;
  }
  // 곧 쓸 것을 미리 풀어 둔다: A.prep('c1_05', 'mu_fight1')
  prep(...L) { return Promise.all(L.flat().map(n => this.get(n))); }
  bus(k) { const x = this.x, s = this.snd; if (!this.on) return null; if (!this.mb || this.bx !== x) { this.bx = x; this.mb = x.createGain(); this.mb.connect(s.cat.amb); this.lb = x.createGain(); this.lb.connect(s.cat.fx); this.ab = x.createGain(); this.ab.connect(s.cat.amb); } if (this.raw.fx2 && !this.warming) this.warm(); return { music: this.mb, fx: this.lb, amb: this.ab, voice: s.cat.voice, radio: s.radio, dry: s.cat.fx }[k]; }
  dur(n) { const q = this.tab.vo[n]; if (q) return q[2]; const t = LINES[n]?.[2]; return t ? 0.6 + t.length * 0.062 : 0; }
  // 대사. 앞의 대사가 아직이면 낮추고 새것을 낸다. 음악과 바탕은 그동안 눌린다
  line(n, o = {}) {
    const dur = this.dur(n) / (o.r || 1), me = { dur, name: n }; let done; me.promise = new Promise(r => (done = r)); for (const q of this.talk) q.low(); let v = null, over = false;
    me.low = () => { me.lowd = 1; v?.gain(BASE.line * (o.g ?? 1) * 0.3, 0.05); };
    const fin = () => { if (over) return; over = true; this.clocks.delete(ck); this.talk.delete(me); this.duck(); done(); }, ck = new Clock(dur, fin); this.clocks.add(ck); if (this.held) ck.hold(); this.talk.add(me); this.duck();
    me.stop = (f = 0.06) => { v?.stop(f); ck.end(); };
    if (this.on) this.get(n).then(b => { if (!b || over || !this.on) return; const far = o.radio ?? isRadio(n); v = new Tone(this, b, this.bus(far ? 'radio' : 'voice'), { g: BASE.line * (o.g ?? 1) * (me.lowd ? 0.3 : 1), r: o.r || 1, pan: o.pan || 0 }); this.live.add(v); ck.set(dur); });
    return me;
  }
  hush(f = 0.1) { for (const q of [...this.talk]) q.stop(f); }
  duck() { if (!this.on) return; const k = this.talk.size > 0, t = this.x.currentTime, z = k ? 0.09 : 0.35; this.bus('music'); this.mb.gain.setTargetAtTime(k ? DUCK.music : 1, t, z); this.ab.gain.setTargetAtTime(k ? DUCK.loop : 1, t, z); this.lb.gain.setTargetAtTime(k ? DUCK.loop : 1, t, z); this.snd.am0?.gain.setTargetAtTime(k ? DUCK.amb : 1, t, z); }
  // 음악. 같은 곡이면 그대로 두고, 다른 곡이면 겹쳐 넘긴다. null 이면 사라진다
  music(n, fade = 1.5, g = 1) {
    if (n === this.mn && (this.mt || this.wait)) return this.mt?.gain(BASE.music * g, 0.3); this.mn = n || null; const old = this.mt; this.mt = null; const my = (this.mk = (this.mk || 0) + 1); this.wait = !!n; clearTimeout(this.mr); if (!n) return void old?.stop(fade); if (this.kind(n) !== 'mus' && this.raw.mus) { this.wait = false; return void old?.stop(fade); }
    const go = async () => { if (my !== this.mk) return; await this.ready; if (!this.on || !this.raw.mus) { old?.stop(fade); if (!this.done || this.raw.mus) this.mr = setTimeout(go, 400); return; } const b = await this.get(n); if (my !== this.mk) return void old?.stop(fade); this.wait = false; old?.stop(fade); if (!b || !this.on) return; const v = (this.mt = new Tone(this, b, this.bus('music'), { g: BASE.music * g, info: this.tab.mus[n], fade: Math.max(0.03, fade) })); this.live.add(v); v.end = () => { if (this.mt === v) { this.mt = null; this.mn = null; } }; }; go();
  }
  // 끝없이 도는 소리(날개, 엔진, 기관총). 손잡이는 바로 돌려주고, 소리가 풀리면 그때의 크기와 빠르기로 시작한다
  loop(n, g = 1, o = {}) {
    let v = null, dead = false, G = g, R = o.r || 1; const to = o.bus || 'fx', h = { gain: (k, z) => { G = k; v?.gain(k * BASE.fx, z); }, rate: (r, z) => { R = r; v?.rate(r, z); }, stop: (f = 0.3) => { dead = true; v?.stop(f); }, get on() { return !dead; } };
    const go = async () => { if (dead) return; await this.ready; if (!this.on || !this.raw.fx2) return void ((this.done && !this.raw.fx2) || setTimeout(go, 400)); const b = await this.get(n); if (!b || dead || !this.on) return; v = new Tone(this, b, this.bus(to), { g: G * BASE.fx, r: R, info: this.tab.fx2[n], fade: o.fade ?? 0.05, pan: o.pan || 0 }); this.live.add(v); }; go(); return h;
  }
  // 한 번 나는 소리. o = {pos 자리, at 몇 초 뒤, pan 좌우, bus 'fx'|'amb'|'radio'}. 자리를 주면 기존 Snd 가 거리와 벽을 따진다(o 는 그대로 넘긴다)
  play(n, g = 1, r = 1, o = {}) {
    const h = { stop: f => { h.dead = 1; h.v?.stop(f); }, dur: (this.tab.fx2[n]?.[2] || 0) / r }; if (!this.on || this.held) return h; this.bus('fx'); if (o.pos && this.snd.b?.[n]) { this.snd.play(n, g, r, o.pos, { must: 1, ...o }); return h; } const t0 = this.x.currentTime;
    this.get(n).then(b => { const late = this.x ? this.x.currentTime - t0 : 9; if (!b || h.dead || !this.on || late > 0.5) return; h.v = new Tone(this, b, this.bus(o.bus === 'fx' || !o.bus ? 'dry' : o.bus), { g: g * BASE.fx, r, at: Math.max(0, (o.at || 0) - late), pan: o.pan || 0 }); this.live.add(h.v); }); return h;
  }
  pause() { if (this.held) return; this.held = true; for (const c of this.clocks) c.hold(); if (this.on) for (const v of [...this.live]) v.hold(); }
  resume() { if (!this.held) return; this.held = false; for (const c of this.clocks) c.go(); if (this.on) for (const v of [...this.live]) v.back(); }
  // 모두 끄고 처음으로: 이야기를 나갈 때
  stop(fade = 0.4) { this.hush(fade); this.music(null, fade); for (const v of [...this.live]) v.stop(fade); }
}
