// 소리: 구워 둔 음악(data/music)과 효과음 묶음(data/sfx.mp3)을 튼다. 싸움이 시작되면 북과 금관 층이 겹쳐진다
import { rnd, clamp, hypot, min, max, abs } from './math.js'; import { bytes } from './assets.js';
let LEN = {}; // 곡마다 정확한 되풀이 길이(초)
const LAYER = new Set(['metro', 'street', 'siege', 'forest', 'snow', 'sun', 'boss', 'duel', 'god']), FURY = new Set(['boss', 'duel', 'god']), PAD = 0.12, GAIN = { camp: 0.85, sad: 0.9, lullaby: 0.9, bells: 0.95, title: 1, boss: 1, god: 1, duel: 0.95 };
// 자주 겹치는 소리는 이만큼(초) 띄운다
const STEP = { foot: 1, snow: 1, grass: 1 }, GAP = { foot: 0.05, snow: 0.05, grass: 0.05, soul: 0.05, hoof: 0.05, cut: 0.03, guard: 0.05, stone: 0.12, hit: 0.03, swing: 0.03, orb: 0.06, stomp: 0.08, boom: 0.08, die: 0.05, ember: 0.08, heart: 0.9, vl: 0.055, vm: 0.05, vh: 0.05 };
export const Snd = {
  vol: 0.8, mus: 0.8, ctx: null, name: null, cur: null, combat: false, fury: false, ear: null, last: {}, live: 0, amb: null,
  init() {
    if (this.ctx) { if (this.ctx.state === 'suspended' && !this.held) this.ctx.resume(); return; } const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    try {
      const c = (this.ctx = new AC()), g = v => { const n = c.createGain(); n.gain.value = v; return n; }; this.master = g(this.vol); const k = c.createDynamicsCompressor(); k.threshold.value = -10; k.ratio.value = 8; k.attack.value = 0.003; k.release.value = 0.16; this.master.connect(k).connect(c.destination); this.music = g(this.mus * 0.78); this.music.connect(this.master); this.duck = g(1); this.duck.connect(this.music); this.fx = g(0.85); this.fx.connect(this.master);
      const len = c.sampleRate * 2, nb = (this.nbuf = c.createBuffer(1, len, c.sampleRate)), d = nb.getChannelData(0); let a = 0; for (let i = 0; i < len; i++) { a = a * 0.985 + (Math.random() * 2 - 1) * 0.15; d[i] = a; } this.load(); if (this.name) { const n = this.name; this.name = null; this.play(n); } if (this.air0) this.air(this.air0);
    } catch { this.ctx = null; }
  },
  async load() { try { const [I, b] = await Promise.all([fetch('data/sfx.json').then(r => r.json()), this.pre ?? bytes('data/sfx.mp3')]), B = await this.ctx.decodeAudioData(b.buffer.slice(0)), d = B.getChannelData(0); let k = 0; for (let i = 0; i < B.sampleRate * 0.3; i++) if (Math.abs(d[i]) > 0.25) { k = i / B.sampleRate - 0.1; break; } this.off = k; this.I = I; this.B = B; } catch (e) { console.warn('효과음을 읽지 못했다', e); } },
  setVol(v) { this.vol = v; if (this.ctx) this.master.gain.setTargetAtTime(v, this.ctx.currentTime, 0.03); }, setMus(v) { this.mus = v; if (this.ctx) this.music.gain.setTargetAtTime(v * 0.78, this.ctx.currentTime, 0.05); },
  pause(on) { this.held = on; if (this.ctx) on ? this.ctx.suspend() : this.ctx.resume(); },
  // ── 음악 ──
  async play(name) {
    if (this.name === name) return; this.name = name; const c = this.ctx; if (!c) return; this.fade(this.cur, name ? 1.1 : 1.6); this.cur = null; if (!name) return; const q = (this.want = {}), get = async f => c.decodeAudioData((await bytes(`data/music/${f}.mp3`)).buffer);
    try { if (!LEN[name]) LEN = await fetch('data/music/len.json').then(r => r.json()); const L = await Promise.all([get(name), ...(LAYER.has(name) ? [get(name + '_b')] : [])]); if (this.want !== q || this.name !== name) return; const t = c.currentTime + 0.06, g = c.createGain(); g.gain.value = 0.0001; g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(GAIN[name] ?? 1, t + 0.7); g.connect(this.duck); const S = L.map((b, i) => { const s = c.createBufferSource(), e = c.createGain(); s.buffer = b; s.loop = true; s.loopStart = PAD; s.loopEnd = PAD + (LEN[name] ?? b.duration - PAD * 2); e.gain.value = i ? 0.0001 : 1; s.connect(e).connect(g); s.start(t, PAD); return { s, e }; }); this.cur = { g, S, hot: 0, t0: t, name }; } catch (e) { console.warn('음악을 읽지 못했다', name, e); }
  },
  // 지금 울리는 자리(초). 아직 시작하지 않았으면 null
  now(name) { const q = this.cur; return q && q.name === name ? this.ctx.currentTime - q.t0 : null; },
  fade(q, s) { if (!q) return; const t = this.ctx.currentTime; q.g.gain.cancelScheduledValues(t); q.g.gain.setTargetAtTime(0.0001, t, s / 3); for (const { s: n } of q.S) n.stop(t + s + 0.3); },
  // 매 순간: 싸움이면 전투 층을 올린다
  tick() { const q = this.cur; if (!q || !this.ctx) return; const hot = (FURY.has(this.name) ? this.fury : this.combat) ? 1 : 0; if (q.S[1] && hot !== q.hot) { q.hot = hot; const t = this.ctx.currentTime; q.S[1].e.gain.setTargetAtTime(hot ? 0.95 : 0.0001, t + (hot ? 0 : 1.4), hot ? 0.35 : 1.1); q.S[0].e.gain.setTargetAtTime(hot ? (FURY.has(this.name) ? 0.72 : 0.8) : 1, t, 0.6); } },
  // 바람 같은 바탕 소리
  air(k) { this.air0 = k; const c = this.ctx; if (!c) return; if (this.amb) { this.amb.g.gain.setTargetAtTime(0, c.currentTime, 0.4); this.amb.n.forEach(n => n.stop(c.currentTime + 2)); this.amb = null; } const A = { snow: [520, 0.9, 0.050], dust: [380, 0.6, 0.042], leaf: [260, 0.7, 0.028], ash: [180, 0.6, 0.034], sun: [130, 0.5, 0.040], petal: [420, 0.5, 0.024] }[k]; if (!A) return; const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), o = c.createOscillator(), m = c.createGain(), o2 = c.createOscillator(), m2 = c.createGain(); s.buffer = this.nbuf; s.loop = true; f.type = 'bandpass'; f.frequency.value = A[0]; f.Q.value = A[1]; g.gain.value = 0; g.gain.setTargetAtTime(A[2], c.currentTime, 1.2); o.frequency.value = 0.11; m.gain.value = A[0] * 0.45; o.connect(m).connect(f.frequency); o2.frequency.value = 0.07; m2.gain.value = A[2] * 0.45; o2.connect(m2).connect(g.gain); s.connect(f).connect(g).connect(this.fx); s.start(0, rnd(1)); o.start(); o2.start(); this.amb = { g, n: [s, o, o2] }; },
  // 타닥거리는 불: 가까운 불이 클수록 크게 (near 0~1). 소리는 그때그때 만든다
  crackle() {
    const c = this.ctx, R = c.sampleRate, N = Math.floor(R * 5), M = Math.floor(R * 0.3), b = c.createBuffer(1, N, R), d = b.getChannelData(0), e = new Float32Array(N + M); let a = 0, q = 0; for (let i = 0; i < N + M; i++) { a = a * 0.992 + (Math.random() * 2 - 1) * 0.10; q = q * 0.9995 + (Math.random() * 2 - 1) * 0.03; e[i] = a * (0.30 + 0.22 * clamp(q, -1, 1)); }
    for (let i = 0; i < N; i++) d[i] = i < M ? e[i] * (i / M) + e[N + i] * (1 - i / M) : e[i];
    for (let n = 0; n < 95; n++) { const at = Math.floor(rnd(0.02, 4.85) * R), big = Math.random() < 0.12, g = big ? rnd(0.5, 0.95) : rnd(0.05, 0.4) * Math.random(), L = Math.floor(R * (big ? rnd(0.010, 0.030) : rnd(0.002, 0.009))), w = rnd(0.10, 0.45); let y = 0; for (let i = 0; i < L * 4 && at + i < N; i++) { y += ((Math.random() * 2 - 1) - y) * (big ? w * 0.7 : w + 0.3); d[at + i] += y * g * Math.exp(-i / L) * min(1, i / 12); } }
    const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.loop = true; g.gain.value = 0; s.connect(g).connect(this.fx); s.start(); this.crk = { g, v: 0 };
  },
  fire(near) { const c = this.ctx; if (!c || c.state !== 'running') return; if (!this.crk) { if (near < 0.02) return; this.crackle(); } const v = clamp(near, 0, 1) * 0.34; if (abs(v - this.crk.v) < 0.004) return; this.crk.v = v; this.crk.g.gain.setTargetAtTime(v, c.currentTime, 0.18); },
  // 밤 숲: 풀벌레와 먼 부엉이
  night(dt) {
    const c = this.ctx; if (!c || c.state !== 'running' || this.air0 !== 'leaf') return; this.bug = (this.bug ?? 1) - dt; this.owl = (this.owl ?? 7) - dt; const t = c.currentTime + 0.02;
    if (this.bug <= 0) { this.bug = rnd(0.7, 2.6); const o = c.createOscillator(), g = c.createGain(), p = c.createStereoPanner(), n = Math.floor(rnd(3, 8)), v = rnd(0.004, 0.011); o.frequency.value = rnd(3900, 5200); g.gain.value = 0; for (let i = 0; i < n; i++) { const a = t + i * 0.055; g.gain.setValueAtTime(0, a); g.gain.linearRampToValueAtTime(v, a + 0.012); g.gain.linearRampToValueAtTime(0, a + 0.036); } p.pan.value = rnd(-0.9, 0.9); o.connect(g).connect(p).connect(this.fx); o.start(t); o.stop(t + n * 0.055 + 0.1); }
    if (this.owl <= 0) { this.owl = rnd(14, 30); const p = c.createStereoPanner(), f = rnd(310, 370); p.pan.value = rnd(-0.8, 0.8); p.connect(this.fx); for (const [d0, l, k] of [[0, 0.20, 1], [0.42, 0.50, 0.94]]) { const o = c.createOscillator(), g = c.createGain(), a = t + d0; o.type = 'triangle'; o.frequency.setValueAtTime(f * k * 0.94, a); o.frequency.linearRampToValueAtTime(f * k, a + 0.06); o.frequency.linearRampToValueAtTime(f * k * 0.90, a + l); g.gain.setValueAtTime(0, a); g.gain.linearRampToValueAtTime(0.022, a + 0.05); g.gain.setTargetAtTime(0, a + l * 0.6, l * 0.16); o.connect(g).connect(p); o.start(a); o.stop(a + l + 0.4); } }
  },
  // ── 효과음 ── k: 높낮이 (휘두르기는 몇 번째 소리인지, 발소리는 세기), g: 크기
  sfx(name, k = 1, g = 1, pan = 0, far = 0) {
    const c = this.ctx, L = this.I?.[name]; if (!c || !L || c.state !== 'running' || g < 0.02) return; const t = c.currentTime, w = GAP[name] ?? 0.02; if (t - (this.last[name] ?? -9) < w || (this.live > 26 && g < 0.6)) return; this.last[name] = t; let i = Math.floor(rnd(L.length)), r = rnd(0.95, 1.05); if (name === 'swing') i = Math.floor(k) % L.length; else if (STEP[name]) g *= clamp(k, 0.2, 1.3) * 0.8; else r *= k; if (name === 'bell' || name === 'horn') r = k; const [at, len] = L[i], s = c.createBufferSource(), e = c.createGain(); s.buffer = this.B; s.playbackRate.value = r; e.gain.value = min(1.6, g) * 0.8; let n = s; if (far > 0.15) { const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 15000 * (1 - far) ** 2 + 700; s.connect(f); n = f; } n.connect(e); if (pan) { const p = c.createStereoPanner(); p.pan.value = clamp(pan, -0.85, 0.85); e.connect(p).connect(this.fx); } else e.connect(this.fx); this.live++; s.onended = () => { this.live--; }; s.start(t, max(0, at + (this.off ?? 0)), len);
    if (g >= 1.3 && ['roar', 'boom', 'stomp', 'bell'].includes(name)) { const d = this.duck.gain; d.cancelScheduledValues(t); d.setTargetAtTime(0.5, t, 0.03); d.setTargetAtTime(1, t + 0.45, 0.4); }
  },
  at(name, p, k, g = 1) { const E = this.ear; if (!E || !p) return this.sfx(name, k, g); const x = p[0] - E.p[0], z = p[2] - E.p[2], d = hypot(x, z), a = 1 / (1 + max(0, d - 5) * 0.09), pan = d > 1 ? (x * E.r[0] + z * E.r[2]) / max(d, 4) : 0; if (d > 70) return; this.sfx(name, k, g * a, pan * 0.8, clamp((d - 12) / 60)); },
};
