// 소리: 구워 둔 음악(data/music)과 효과음 묶음(data/sfx.mp3)을 튼다. 싸움이 시작되면 북과 금관 층이 겹쳐진다
import { rnd, clamp, hypot, min, max } from './math.js'; import { bytes } from './assets.js';
let LEN = {}; // 곡마다 정확한 되풀이 길이(초)
const LAYER = new Set(['siege', 'forest', 'snow', 'sun', 'boss', 'duel', 'god']), FURY = new Set(['boss', 'duel', 'god']), PAD = 0.12, GAIN = { camp: 0.85, sad: 0.9, lullaby: 0.9, bells: 0.95, title: 1, boss: 1, god: 1, duel: 0.95 };
// 자주 겹치는 소리는 이만큼(초) 띄운다
const STEP = { foot: 1, snow: 1, grass: 1 }, GAP = { foot: 0.05, snow: 0.05, grass: 0.05, soul: 0.05, hoof: 0.05, cut: 0.03, guard: 0.05, stone: 0.12, hit: 0.03, swing: 0.03, orb: 0.06, stomp: 0.08, boom: 0.08, die: 0.05, ember: 0.08, heart: 0.9, vl: 0.055, vm: 0.05, vh: 0.05 };
export const Snd = {
  vol: 0.8, mus: 0.8, ctx: null, name: null, cur: null, combat: false, fury: false, ear: null, last: {}, live: 0, amb: null,
  init() {
    if (this.ctx) { if (this.ctx.state === 'suspended' && !this.held) this.ctx.resume(); return; } const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    try {
      const c = (this.ctx = new AC()), g = v => { const n = c.createGain(); n.gain.value = v; return n; }; this.master = g(this.vol); const k = c.createDynamicsCompressor(); k.threshold.value = -10; k.ratio.value = 8; k.attack.value = 0.003; k.release.value = 0.16; this.master.connect(k).connect(c.destination); this.music = g(this.mus * 0.62); this.music.connect(this.master); this.duck = g(1); this.duck.connect(this.music); this.fx = g(0.85); this.fx.connect(this.master);
      const len = c.sampleRate * 2, nb = (this.nbuf = c.createBuffer(1, len, c.sampleRate)), d = nb.getChannelData(0); let a = 0; for (let i = 0; i < len; i++) { a = a * 0.985 + (Math.random() * 2 - 1) * 0.15; d[i] = a; } this.load(); if (this.name) { const n = this.name; this.name = null; this.play(n); } if (this.air0) this.air(this.air0);
    } catch { this.ctx = null; }
  },
  async load() { try { const [I, b] = await Promise.all([fetch('data/sfx.json').then(r => r.json()), this.pre ?? bytes('data/sfx.mp3')]), B = await this.ctx.decodeAudioData(b.buffer.slice(0)), d = B.getChannelData(0); let k = 0; for (let i = 0; i < B.sampleRate * 0.3; i++) if (Math.abs(d[i]) > 0.25) { k = i / B.sampleRate - 0.1; break; } this.off = k; this.I = I; this.B = B; } catch (e) { console.warn('효과음을 읽지 못했다', e); } },
  setVol(v) { this.vol = v; if (this.ctx) this.master.gain.setTargetAtTime(v, this.ctx.currentTime, 0.03); }, setMus(v) { this.mus = v; if (this.ctx) this.music.gain.setTargetAtTime(v * 0.62, this.ctx.currentTime, 0.05); },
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
  air(k) { this.air0 = k; const c = this.ctx; if (!c) return; if (this.amb) { this.amb.g.gain.setTargetAtTime(0, c.currentTime, 0.4); this.amb.n.forEach(n => n.stop(c.currentTime + 2)); this.amb = null; } const A = { snow: [520, 0.9, 0.30], dust: [380, 0.6, 0.20], leaf: [260, 0.7, 0.13], ash: [180, 0.6, 0.14], sun: [130, 0.5, 0.17], petal: [420, 0.5, 0.10] }[k]; if (!A) return; const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), o = c.createOscillator(), m = c.createGain(), o2 = c.createOscillator(), m2 = c.createGain(); s.buffer = this.nbuf; s.loop = true; f.type = 'bandpass'; f.frequency.value = A[0]; f.Q.value = A[1]; g.gain.value = 0; g.gain.setTargetAtTime(A[2], c.currentTime, 1.2); o.frequency.value = 0.11; m.gain.value = A[0] * 0.45; o.connect(m).connect(f.frequency); o2.frequency.value = 0.07; m2.gain.value = A[2] * 0.45; o2.connect(m2).connect(g.gain); s.connect(f).connect(g).connect(this.fx); s.start(0, rnd(1)); o.start(); o2.start(); this.amb = { g, n: [s, o, o2] }; },
  // ── 효과음 ── k: 높낮이 (휘두르기는 몇 번째 소리인지, 발소리는 세기), g: 크기
  sfx(name, k = 1, g = 1, pan = 0, far = 0) {
    const c = this.ctx, L = this.I?.[name]; if (!c || !L || c.state !== 'running' || g < 0.02) return; const t = c.currentTime, w = GAP[name] ?? 0.02; if (t - (this.last[name] ?? -9) < w || (this.live > 26 && g < 0.6)) return; this.last[name] = t; let i = Math.floor(rnd(L.length)), r = rnd(0.95, 1.05); if (name === 'swing') i = Math.floor(k) % L.length; else if (STEP[name]) g *= clamp(k, 0.2, 1.3) * 0.8; else r *= k; if (name === 'bell' || name === 'horn') r = k; const [at, len] = L[i], s = c.createBufferSource(), e = c.createGain(); s.buffer = this.B; s.playbackRate.value = r; e.gain.value = min(1.6, g) * 0.8; let n = s; if (far > 0.15) { const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 15000 * (1 - far) ** 2 + 700; s.connect(f); n = f; } n.connect(e); if (pan) { const p = c.createStereoPanner(); p.pan.value = clamp(pan, -0.85, 0.85); e.connect(p).connect(this.fx); } else e.connect(this.fx); this.live++; s.onended = () => { this.live--; }; s.start(t, max(0, at + (this.off ?? 0)), len);
    if (g >= 1.3 && ['roar', 'boom', 'stomp', 'bell'].includes(name)) { const d = this.duck.gain; d.cancelScheduledValues(t); d.setTargetAtTime(0.5, t, 0.03); d.setTargetAtTime(1, t + 0.45, 0.4); }
  },
  at(name, p, k, g = 1) { const E = this.ear; if (!E || !p) return this.sfx(name, k, g); const x = p[0] - E.p[0], z = p[2] - E.p[2], d = hypot(x, z), a = 1 / (1 + max(0, d - 5) * 0.09), pan = d > 1 ? (x * E.r[0] + z * E.r[2]) / max(d, 4) : 0; if (d > 70) return; this.sfx(name, k, g * a, pan * 0.8, clamp((d - 12) / 60)); },
};
