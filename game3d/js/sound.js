// 소리: 모든 음악과 효과음을 WebAudio로 즉석에서 만든다
import { rnd } from './math.js';

const NOTE = { C: 0, 'C#': 1, Db: 1, D: 2, 'D#': 3, Eb: 3, E: 4, F: 5, 'F#': 6, Gb: 6, G: 7, 'G#': 8, Ab: 8, A: 9, 'A#': 10, Bb: 10, B: 11 };
const midi = s => { const m = /^([A-G][#b]?)(\d)$/.exec(s); return NOTE[m[1]] + (+m[2] + 1) * 12; };
const hz = m => 440 * 2 ** ((m - 69) / 12);
const chord = s => { const m = /^([A-G][#b]?)(m?)$/.exec(s); return { root: NOTE[m[1]], minor: !!m[2] }; };

/* 멜로디는 8분음표 단위. '.'은 늘임, '-'은 쉼 */
const LULLABY = 'A4 . D5 . C5 . A4 . F4 . . . A4 . . . G4 . Bb4 . A4 . G4 . F4 . . . . . . . D4 . F4 . A4 . D5 . C5 . . . A4 . . . G4 . F4 . E4 . C4 . D4 . . . . . . .';
const LULLABY_MAJOR = 'A4 . D5 . C#5 . A4 . F#4 . . . A4 . . . G4 . B4 . A4 . G4 . F#4 . . . . . . . D4 . F#4 . A4 . D5 . E5 . . . A4 . . . G4 . F#4 . E4 . C#4 . D4 . . . . . . .';
const WAR = 'D5 . . . A4 . D5 . F5 . . . E5 . D5 . C5 . . . G4 . C5 . A4 . . . . . . . Bb4 . . . D5 . F5 . A5 . . . G5 . F5 . E5 . . . C#5 . E5 . D5 . . . . . . .';
const GALLOP = 'D5 . D5 E5 F5 . E5 D5 C5 . C5 D5 E5 . C5 . Bb4 . Bb4 C5 D5 . F5 . A5 . . . G5 . E5 . F5 . F5 E5 D5 . F5 . G5 . G5 F5 E5 . G5 . A5 . G5 F5 E5 . C#5 . D5 . . . . . . .';

const SONGS = {
  title: { bpm: 70, chords: 'Dm F Gm Dm Bb F C Dm', mel: LULLABY, voice: 'choir', pad: 1, harp: 1, drum: 'far' },
  siege: { bpm: 118, chords: 'Dm Dm Bb Bb Gm Gm A A', pad: 0.8, ost: 1, drum: 'war', mel: WAR, voice: 'brass', dyn: 1 },
  forest: { bpm: 84, chords: 'Dm Dm Gm Dm Bb Gm A A', pad: 1, harp: 0.7, mel: LULLABY, voice: 'bell', ost: 0.8, drum: 'war', dyn: 1 },
  ride: { bpm: 152, chords: 'Dm C Bb F Dm C A Dm', pad: 0.7, ost: 1, drum: 'gallop', mel: GALLOP, voice: 'brass' },
  snow: { bpm: 76, chords: 'Bb F C Dm Bb Gm A Dm', pad: 1.1, harp: 0.8, mel: LULLABY, voice: 'choir', ost: 0.8, drum: 'war', dyn: 1 },
  sun: { bpm: 128, chords: 'Dm Eb Dm Bb Gm Eb A A', pad: 1, ost: 1, drum: 'war', mel: WAR, voice: 'choir', dyn: 1 },
  boss: { bpm: 144, chords: 'Dm Dm Eb Dm Bb Gm A A', pad: 0.8, ost: 1.1, drum: 'boss', mel: WAR, voice: 'brass' },
  duel: { bpm: 136, chords: 'Dm F Gm Dm Bb F C Dm', pad: 0.8, ost: 1, drum: 'boss', mel: LULLABY, voice: 'brass' },
  camp: { bpm: 76, chords: 'Dm F Gm Dm Bb F C Dm', mel: LULLABY, voice: 'lute', harp: 0.5, pad: 0.4 },
  sad: { bpm: 60, chords: 'Dm F Gm Dm Bb F C Dm', mel: LULLABY, voice: 'bell', pad: 0.8 },
  dawn: { bpm: 80, chords: 'D A G D Bb F A D', mel: LULLABY_MAJOR, voice: 'choir', pad: 1.2, harp: 1, drum: 'far' },
};

export const Snd = {
  vol: 0.8, ctx: null, song: null, combat: false, step: 0, next: 0, mute: false,

  init() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    try {
      const c = (this.ctx = new AC());
      this.master = c.createGain();
      this.master.gain.value = this.vol;
      const comp = c.createDynamicsCompressor();
      comp.threshold.value = -14; comp.ratio.value = 12; comp.attack.value = 0.002;
      this.master.connect(comp).connect(c.destination);
      this.music = c.createGain(); this.music.gain.value = 0.62; this.music.connect(this.master);
      this.fx = c.createGain(); this.fx.gain.value = 0.5; this.fx.connect(this.master); this.pan = c.createStereoPanner(); this.pan.connect(this.fx);
      const len = c.sampleRate * 2.6, ir = c.createBuffer(2, len, c.sampleRate);
      for (let ch = 0; ch < 2; ch++) {
        const d = ir.getChannelData(ch);
        for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / len) ** 3;
      }
      this.rev = c.createConvolver(); this.rev.buffer = ir;
      const rg = c.createGain(); rg.gain.value = 0.5;
      this.rev.connect(rg).connect(this.master);
      const nb = (this.nbuf = c.createBuffer(1, c.sampleRate * 2, c.sampleRate)), nd = nb.getChannelData(0);
      for (let i = 0; i < nd.length; i++) nd[i] = Math.random() * 2 - 1;
      setInterval(() => this.pump(), 60);
    } catch { this.ctx = null; }
  },
  setVol(v) { this.vol = v; if (this.ctx) this.master.gain.setTargetAtTime(v, this.ctx.currentTime, 0.03); },
  pause(on) { if (this.ctx) on ? this.ctx.suspend() : this.ctx.resume(); },

  /* 한 음 */
  tone({ f, f2, at = 0, len = 0.2, type = 'sine', g = 0.2, a = 0.005, lp, lp2, rev = 0, out, det = 0 }) {
    const c = this.ctx; if (!c) return;
    const t = c.currentTime + at, o = c.createOscillator(), e = c.createGain();
    o.type = type; o.detune.value = det;
    o.frequency.setValueAtTime(f, t);
    if (f2) o.frequency.exponentialRampToValueAtTime(Math.max(12, f2), t + len);
    e.gain.setValueAtTime(0.0001, t);
    e.gain.linearRampToValueAtTime(g, t + a);
    e.gain.setTargetAtTime(0.0001, t + Math.max(a, len * 0.55), len * 0.22);
    let n = o;
    if (lp) {
      const q = c.createBiquadFilter(); q.type = 'lowpass'; q.frequency.setValueAtTime(lp, t);
      if (lp2) q.frequency.linearRampToValueAtTime(lp2, t + len * 0.5);
      o.connect(q); n = q;
    }
    n.connect(e); e.connect(out || this.fx);
    if (rev) { const r = c.createGain(); r.gain.value = rev; e.connect(r).connect(this.rev); }
    o.start(t); o.stop(t + len * 1.9 + a);
  },
  noise({ at = 0, len = 0.2, g = 0.3, type = 'bandpass', f = 1000, f2, q = 1, rev = 0, a = 0.003, out }) {
    const c = this.ctx; if (!c) return;
    const t = c.currentTime + at, s = c.createBufferSource(), b = c.createBiquadFilter(), e = c.createGain();
    s.buffer = this.nbuf; s.loop = true;
    b.type = type; b.Q.value = q; b.frequency.setValueAtTime(f, t);
    if (f2) b.frequency.exponentialRampToValueAtTime(Math.max(20, f2), t + len);
    e.gain.setValueAtTime(0.0001, t);
    e.gain.linearRampToValueAtTime(g, t + a);
    e.gain.exponentialRampToValueAtTime(0.0001, t + len + a);
    s.connect(b).connect(e); e.connect(out || this.fx);
    if (rev) { const r = c.createGain(); r.gain.value = rev; e.connect(r).connect(this.rev); }
    s.start(t, Math.random()); s.stop(t + len + a + 0.05);
  },

  /* ── 음악 ── */
  play(name) {
    if (this.songName === name) return;
    this.songName = name;
    this.song = null;
    if (!name) return;
    const s = SONGS[name]; if (!s) return;
    this.song = { ...s, ch: s.chords.split(' ').map(chord), notes: s.mel ? s.mel.split(' ') : null };
    this.step = 0;
    if (this.ctx) this.next = this.ctx.currentTime + 0.35;
  },
  pump() {
    const c = this.ctx, s = this.song;
    if (!c || !s || c.state !== 'running') return;
    const dt = 60 / s.bpm / 4;
    if (this.next < c.currentTime) this.next = c.currentTime + 0.05;
    while (this.next < c.currentTime + 0.22) { this.beat(s, this.step, this.next - c.currentTime, dt); this.step++; this.next += dt; }
  },
  beat(s, st, at, dt) {
    const out = this.music, bar = (st >> 4) % s.ch.length, i = st & 15, ch = s.ch[bar];
    const tri = [0, ch.minor ? 3 : 4, 7], hot = !s.dyn || this.combat;
    if (i === 0) {
      const L = dt * 16;
      if (s.pad) for (const n of [...tri, 12]) {
        const f = hz(48 + ch.root + n);
        for (const d of [-7, 6]) this.tone({ f, det: d, at, len: L, a: L * 0.22, type: 'sawtooth', g: 0.032 * s.pad, lp: hot ? 1100 : 620, rev: 0.5, out });
      }
      this.tone({ f: hz(36 + ch.root), at, len: L, a: 0.03, type: 'triangle', g: 0.16, out });
    }
    if (s.harp && i % 2 === 0 && !(hot && s.dyn)) {
      const seq = [0, 2, 3, 4, 5, 4, 3, 2][i >> 1], n = tri[seq % 3] + 12 * ((seq / 3) | 0);
      this.tone({ f: hz(60 + ch.root + n - (ch.root > 6 ? 12 : 0)), at, len: 0.7, type: 'triangle', g: 0.055 * s.harp, rev: 0.5, out });
    }
    if (s.ost && hot) {
      const n = [0, 0, 12, 0, 7, 0, 12, 0, 0, 0, 12, 0, 7, 7, tri[1] + 12, 7][i];
      this.tone({ f: hz(48 + ch.root + n), at, len: dt * 0.8, type: 'sawtooth', g: (i % 4 === 0 ? 0.1 : 0.06) * s.ost, lp: 1500, lp2: 500, out });
    }
    if (s.notes && i % 2 === 0) {
      const k = ((st >> 1) % s.notes.length), n = s.notes[k];
      if (n !== '.' && n !== '-') {
        let L = 1;
        while (s.notes[(k + L) % s.notes.length] === '.' && L < 12) L++;
        this.voice(s.voice, hz(midi(n)), at, L * dt * 2, out, s.dyn && !hot && s.voice === 'brass' ? 0.45 : 1);
      }
    }
    if (s.drum) this.drum(s.drum, i, bar, at, out, hot);
  },
  voice(v, f, at, len, out, k) {
    if (v === 'choir') {
      for (const d of [-9, 0, 8]) this.tone({ f, det: d, at, len, a: 0.12, type: 'sawtooth', g: 0.028 * k, lp: 1300, rev: 0.9, out });
      this.tone({ f: f / 2, at, len, a: 0.1, type: 'triangle', g: 0.05 * k, rev: 0.6, out });
    } else if (v === 'brass') {
      for (const d of [-6, 5]) this.tone({ f, det: d, at, len, a: 0.04, type: 'sawtooth', g: 0.05 * k, lp: 700, lp2: 2200, rev: 0.5, out });
      this.tone({ f: f / 2, at, len, a: 0.04, type: 'sawtooth', g: 0.045 * k, lp: 900, rev: 0.3, out });
    } else if (v === 'bell') {
      for (const [m, a] of [[1, 0.09], [2.01, 0.04], [2.76, 0.03], [5.4, 0.012]]) this.tone({ f: f * m, at, len: 1.6, g: a * k, rev: 0.8, out });
    } else {
      this.tone({ f, at, len: 0.9, type: 'triangle', g: 0.15 * k, rev: 0.4, out });
      this.tone({ f: f * 2, at, len: 0.4, type: 'sine', g: 0.05 * k, out });
    }
  },
  drum(p, i, bar, at, out, hot) {
    const taiko = g => { this.tone({ f: 130, f2: 42, at, len: 0.38, g: 0.55 * g, out, rev: 0.25 }); this.noise({ at, len: 0.08, g: 0.16 * g, type: 'lowpass', f: 900, out }); };
    const snare = g => this.noise({ at, len: 0.13, g: 0.16 * g, type: 'highpass', f: 1700, out, rev: 0.12 });
    if (p === 'far') { if (i === 0 && bar % 2 === 0) taiko(0.55); return; }
    if (!hot) { if (i === 0) taiko(0.4); return; }
    if (p === 'war') { if (i === 0 || i === 6 || i === 10) taiko(i ? 0.7 : 1); if (i === 4 || i === 12 || (bar % 2 && i > 12)) snare(i % 4 ? 0.6 : 1); }
    if (p === 'boss') { if ([0, 3, 6, 8, 11, 14].includes(i)) taiko(i % 8 ? 0.65 : 1); if (i === 4 || i === 12) snare(1.1); if (i % 2) snare(0.2); }
    if (p === 'gallop') { if (i % 4 === 0) taiko(i ? 0.6 : 1); if (i % 4 === 2 || i % 4 === 3) snare(0.45); if (i === 12) snare(1); }
  },

  // 소리 나는 곳: 카메라에서 멀면 작게, 옆이면 그쪽으로
  ear: null, last: {},
  at(n, p, o = 1, k = 1) { if (!this.ctx) return; const e = this.ear; if (!e || !p) return this.sfx(n, o, k); const d = [p[0] - e.p[0], p[1] - e.p[1], p[2] - e.p[2]], l = Math.hypot(...d); if (l > 70) return; this.sfx(n, o, (k * 7) / (7 + Math.max(0, l - 3)), Math.max(-0.8, Math.min(0.8, ((d[0] * e.r[0] + d[2] * e.r[2]) / (l + 2)) * 0.9))); },
  /* ── 효과음 ── */
  sfx(n, o = 1, k = 1, pan = 0) {
    if (!this.ctx || k < 0.03) return; const now = this.ctx.currentTime; if (now - (this.last[n] ?? -1) < 0.028) return; this.last[n] = now;
    let out = this.fx; if (k !== 1 || pan) { const c = this.ctx, g = c.createGain(), q = c.createStereoPanner(); g.gain.value = k; q.pan.value = pan; g.connect(q).connect(this.fx); out = g; setTimeout(() => { g.disconnect(); q.disconnect(); }, 4500); }
    const T = x => this.tone({ out, ...x }), Z = x => this.noise({ out, ...x });
    switch (n) {
      case 'slash': Z({ len: 0.13, g: 0.26, f: 900 + o * 500, f2: 4200, q: 1.4 }); break;
      case 'hit': T({ f: 210, f2: 60, len: 0.12, type: 'square', g: 0.16 }); Z({ len: 0.1, g: 0.32, type: 'lowpass', f: 2600 }); break;
      case 'shot': Z({ len: 0.22, g: 0.5, type: 'lowpass', f: 5200, f2: 300, rev: 0.25 }); T({ f: 190, f2: 38, len: 0.2, g: 0.5 }); break;
      case 'eshot': Z({ len: 0.16, g: 0.3, type: 'lowpass', f: 3200, f2: 300, rev: 0.2 }); T({ f: 150, f2: 50, len: 0.14, g: 0.25 }); break;
      case 'clang': for (const f of [1870, 2790, 4120]) T({ f, len: 0.35, g: 0.09, rev: 0.4 }); Z({ len: 0.05, g: 0.3, type: 'highpass', f: 3500 }); break;
      case 'block': for (const f of [620, 910]) T({ f, len: 0.14, type: 'square', g: 0.06 }); break;
      case 'hurt': T({ f: 330, f2: 80, len: 0.25, type: 'sawtooth', g: 0.2, lp: 1500 }); Z({ len: 0.15, g: 0.3, type: 'lowpass', f: 1200 }); break;
      case 'roll': Z({ len: 0.2, g: 0.16, f: 500, f2: 1300, q: 0.8 }); break;
      case 'jump': T({ f: 220, f2: 420, len: 0.1, type: 'triangle', g: 0.1 }); break;
      case 'step': Z({ len: 0.05, g: 0.05 * o, type: 'lowpass', f: 700 }); break;
      case 'click': T({ f: 1400, len: 0.03, type: 'square', g: 0.05 }); break;
      case 'reload': T({ f: 800, len: 0.04, type: 'square', g: 0.07 }); T({ f: 1300, at: 0.09, len: 0.04, type: 'square', g: 0.08 }); break;
      case 'boom': Z({ len: 0.9, g: 0.7, type: 'lowpass', f: 1500, f2: 60, rev: 0.4 }); T({ f: 95, f2: 24, len: 0.7, g: 0.7 }); break;
      case 'thud': T({ f: 82, f2: 28, len: 0.5, g: 0.7, rev: 0.3 }); Z({ len: 0.25, g: 0.3, type: 'lowpass', f: 500 }); break;
      case 'warn': T({ f: 880, len: 0.09, type: 'triangle', g: 0.1 }); break;
      case 'orb': T({ f: 420, f2: 760, len: 0.25, g: 0.12, rev: 0.4 }); break;
      case 'dust': T({ f: 1200 + rnd(400), len: 0.07, type: 'triangle', g: 0.05 }); break;
      case 'heal': [0, 4, 7, 12].forEach((k, i) => T({ f: hz(69 + k), at: i * 0.06, len: 0.35, type: 'triangle', g: 0.1, rev: 0.4 })); break;
      case 'bell': for (const [m, a] of [[1, 0.35], [2.02, 0.16], [2.76, 0.12], [4.1, 0.06]]) T({ f: 196 * m * o, len: 2.6, g: a, rev: 0.8 }); break;
      case 'roar': T({ f: 170 * o, f2: 48 * o, len: 1.5, a: 0.12, type: 'sawtooth', g: 0.4, lp: 900, lp2: 300, rev: 0.6 }); T({ f: 121 * o, f2: 40 * o, len: 1.6, a: 0.1, type: 'square', g: 0.2, lp: 600, rev: 0.5 }); Z({ len: 1.4, a: 0.1, g: 0.3, f: 600, f2: 160, q: 0.6, rev: 0.4 }); break;
      case 'memory': T({ f: 80, f2: 900, len: 0.7, a: 0.4, type: 'sawtooth', g: 0.18, lp: 2500, rev: 0.6 }); [62, 65, 69, 74].forEach(k => T({ f: hz(k), at: 0.6, len: 1.8, a: 0.05, type: 'sawtooth', g: 0.07, lp: 2400, rev: 1 })); Z({ at: 0.6, len: 1.6, g: 0.8, type: 'lowpass', f: 4000, f2: 80, rev: 0.6 }); T({ at: 0.6, f: 110, f2: 22, len: 1.3, g: 0.8 }); break;
      case 'talk': T({ f: 300 * o + rnd(40), len: 0.035, type: 'square', g: 0.022, lp: 1800 }); break;
      case 'ui': T({ f: 660, len: 0.06, type: 'triangle', g: 0.09 }); break;
      case 'ok': T({ f: 523, len: 0.09, type: 'triangle', g: 0.1 }); T({ f: 784, at: 0.07, len: 0.16, type: 'triangle', g: 0.1, rev: 0.3 }); break;
      case 'card': for (const k of [38, 45, 50, 53]) T({ f: hz(k), len: 2.4, a: 0.03, type: 'sawtooth', g: 0.09, lp: 1600, lp2: 400, rev: 0.7 }); T({ f: 90, f2: 30, len: 0.8, g: 0.8, rev: 0.4 }); break;
      case 'swing': Z({ len: 0.17, g: 0.30, f: 420 + o * 260, f2: 2600 + o * 900, q: 1.1 }); Z({ len: 0.10, at: 0.03, g: 0.10, type: 'highpass', f: 5200, f2: 9000 }); break;
      case 'heavy': Z({ len: 0.30, g: 0.42, f: 260, f2: 2100, q: 0.9 }); T({ f: 120, f2: 55, len: 0.25, g: 0.25 }); break;
      case 'cut': Z({ len: 0.07, g: 0.55, type: 'highpass', f: 2400 }); Z({ len: 0.16, g: 0.5, type: 'lowpass', f: 1600, f2: 200 }); T({ f: 160, f2: 48, len: 0.16, g: 0.5 }); for (const f of [2310, 3170]) T({ f: f * (0.94 + rnd(0.12)), len: 0.12, g: 0.05, rev: 0.2 }); break;
      case 'crush': Z({ len: 0.28, g: 0.7, type: 'lowpass', f: 2200, f2: 120, rev: 0.2 }); T({ f: 120, f2: 30, len: 0.34, g: 0.8 }); Z({ len: 0.05, g: 0.5, type: 'highpass', f: 3000 }); break;
      case 'parry': for (const [f, a] of [[1244, 0.16], [2093, 0.14], [3322, 0.11], [4978, 0.07], [6200, 0.04]]) T({ f, len: 0.9, g: a, rev: 0.7 }); Z({ len: 0.06, g: 0.7, type: 'highpass', f: 3800 }); T({ f: 190, f2: 60, len: 0.2, g: 0.5 }); break;
      case 'guard': for (const f of [540, 830, 1370]) T({ f: f * (0.95 + rnd(0.1)), len: 0.20, type: 'triangle', g: 0.13, rev: 0.2 }); Z({ len: 0.07, g: 0.4, type: 'bandpass', f: 2600 }); T({ f: 130, f2: 60, len: 0.12, g: 0.35 }); break;
      case 'break': T({ f: 90, f2: 30, len: 0.6, g: 0.8, rev: 0.4 }); for (const [f, i] of [[1760, 0], [1320, 1], [990, 2], [660, 3]]) T({ f, at: i * 0.045, len: 0.5, g: 0.10, rev: 0.7 }); Z({ len: 0.4, g: 0.45, type: 'highpass', f: 2600, f2: 700, rev: 0.4 }); break;
      case 'exec': Z({ len: 0.09, g: 0.8, type: 'highpass', f: 1800 }); Z({ len: 0.5, at: 0.02, g: 0.6, type: 'lowpass', f: 900, f2: 70 }); T({ f: 74, f2: 24, len: 0.9, g: 1.0, rev: 0.4 }); break;
      case 'slow': T({ f: 420, f2: 60, len: 1.1, a: 0.02, type: 'sine', g: 0.3, rev: 0.8 }); Z({ len: 0.9, g: 0.16, f: 3000, f2: 200, q: 2, rev: 0.6 }); break;
      case 'claw': T({ f: 190, f2: 880, len: 0.32, type: 'sawtooth', g: 0.16, lp: 2600, rev: 0.5 }); Z({ len: 0.4, g: 0.35, f: 500, f2: 3800, q: 0.8, rev: 0.3 }); T({ f: 62, f2: 130, len: 0.35, g: 0.5 }); break;
      case 'red': T({ f: 233, len: 0.5, type: 'sawtooth', g: 0.12, lp: 1500, rev: 0.6 }); T({ f: 247, len: 0.5, type: 'sawtooth', g: 0.12, lp: 1500, rev: 0.6 }); T({ f: 1480, len: 0.16, g: 0.09, rev: 0.5 }); break;
      case 'glint': T({ f: 2600, f2: 3300, len: 0.16, g: 0.06, rev: 0.6 }); break;
      case 'stomp': T({ f: 58, f2: 20, len: 0.9, g: 1.1, rev: 0.35 }); Z({ len: 0.5, g: 0.6, type: 'lowpass', f: 700, f2: 60, rev: 0.3 }); break;
      case 'stone': Z({ len: 0.7, g: 0.5, type: 'lowpass', f: 1400, f2: 200, rev: 0.3 }); for (let i = 0; i < 6; i++) Z({ at: rnd(0.5), len: 0.08, g: 0.25, f: 500 + rnd(1500), q: 2 }); break;
      case 'fire': Z({ len: 1.3, a: 0.15, g: 0.45, type: 'lowpass', f: 900, f2: 2400, rev: 0.2 }); T({ f: 70, f2: 110, len: 1.2, a: 0.1, type: 'sawtooth', g: 0.2, lp: 400 }); break;
      case 'heart': T({ f: 58, f2: 34, len: 0.2, g: 0.7 }); T({ f: 52, f2: 30, at: 0.22, len: 0.22, g: 0.5 }); break;
      case 'foot': Z({ len: 0.06, g: 0.13 * o, type: 'lowpass', f: 900 + rnd(400) }); T({ f: 95, f2: 50, len: 0.06, g: 0.10 * o }); break;
      case 'die': Z({ len: 0.35, at: 0.1, g: 0.25, type: 'lowpass', f: 700 }); for (let i = 0; i < 4; i++) T({ f: 700 + rnd(1400), at: 0.12 + i * 0.07, len: 0.09, type: 'triangle', g: 0.05 }); break;
      case 'ember': Z({ len: 0.5, g: 0.12, type: 'highpass', f: 2500, f2: 6000 }); break;
    }
  },
};
