// 소리: 거리와 방향, 벽 뒤의 먹먹함, 안과 밖의 울림, 귀 먹음까지
import * as T from 'three';
const seq = (k, n) => Array.from({ length: n }, (_, i) => k + i), KIND = ['rifle', 'battle', 'ak', 'smg', 'shotgun', 'sniper', 'pistol', 'pistol45', 'magnum', 'quiet'];
const N = [...KIND.flatMap(k => seq('g_' + k, 3)), 'tail_in', 'tail_inb', 'tail_out', 'tail_outb', ...seq('far', 4), ...seq('farb', 2), ...seq('farp', 2), ...seq('snap', 4), ...['con', 'met', 'wod'].flatMap(k => seq(k, 3)), ...seq('shell', 4), ...seq('step', 6), 'flesh', 'head', 'fall', 'drop', 'dry', 'magout', 'magin', 'bolt', 'cloth', 'hurt', 'pumpb', 'pumpf', 'boltb', 'boltf', 'shellin', 'cover', 'swap', 'pin', 'lever', 'bounce', 'boom', 'boomfar', 'bang', 'ring', 'hiss', 'swish', 'stab', 'nvg', 'tick', 'pick', 'beep', 'siren', 'amb', 'ambout', 'ambnight', 'rain', 'thunder', 'tense'], pick = (k, n) => k + Math.floor(Math.random() * n), BIG = { shotgun: 1, sniper: 1, magnum: 1 };
export class Snd {
  constructor() { this.b = {}; this.vol = 0.8; this.inside = true; this.raw = Promise.all(N.map(n => fetch(`data/snd/${n}.mp3`).then(r => r.arrayBuffer()).then(a => [n, a]).catch(() => null))); }
  async start() {
    if (this.x) return this.x.resume(); const x = (this.x = new (window.AudioContext || window.webkitAudioContext)()); this.out = x.createGain(); this.out.gain.value = this.vol; const c = x.createDynamicsCompressor(); c.threshold.value = -14; c.ratio.value = 5; c.attack.value = 0.002; c.release.value = 0.16; this.duck = x.createBiquadFilter(); this.duck.type = 'lowpass'; this.duck.frequency.value = 20000; this.bus = x.createGain(); this.dry = x.createGain(); this.dry.connect(c); this.bus.connect(this.duck).connect(c).connect(this.out).connect(x.destination);
    await Promise.all((await this.raw).filter(Boolean).map(async ([n, a]) => { try { this.b[n] = await x.decodeAudioData(a); } catch {} })); this.raw = null; this.am = { amb: this.loop('amb', 0), ambout: this.loop('ambout', 0), ambnight: this.loop('ambnight', 0) }; this.rf = x.createBiquadFilter(); this.rf.type = 'lowpass'; this.rf.frequency.value = 9000; this.rf.connect(this.bus); this.rn = this.loop('rain', 0, this.rf); this.ten = this.loop('tense', 0); this.sir = this.loop('siren', 0); this.place(this.inside, this.night, true);
  }
  volume(v) { this.vol = v; if (this.out) this.out.gain.setTargetAtTime(v, this.x.currentTime, 0.05); }
  loop(n, g, to) { if (!this.b[n]) return null; const s = this.x.createBufferSource(), a = this.x.createGain(); s.buffer = this.b[n]; s.loop = true; a.gain.value = g; s.connect(a).connect(to || this.bus); s.start(); return a; }
  set(a, v, t = 0.8) { a?.gain.setTargetAtTime(v, this.x.currentTime, t); }
  // 안과 밖, 낮과 밤의 바탕 소리
  place(inside, night, now, wet = this.wet) { if (!now && inside === this.inside && night === this.night && wet === this.wet) return; this.inside = inside; this.night = night; this.wet = wet; if (!this.x) return; if (this.rn) { this.set(this.rn, wet ? (inside ? 0.34 : 0.5) : 0); this.rf.frequency.setTargetAtTime(inside ? 850 : 9000, this.x.currentTime, 0.4); } const o = night ? 'ambnight' : 'ambout'; this.set(this.am.amb, inside ? 0.42 : 0.10); this.set(this.am.ambout, o === 'ambout' ? (inside ? 0.10 : 0.55) : 0); this.set(this.am.ambnight, o === 'ambnight' ? (inside ? 0.10 : 0.55) : 0); }
  tension(v) { if (this.ten) this.set(this.ten, v, 1.2); }
  siren(on) { if (this.sir) this.set(this.sir, on ? 0.16 : 0, 0.3); }
  muffle(v) { this.duck?.frequency.setTargetAtTime(v ? 900 : 20000, this.x.currentTime, 0.12); }
  // 섬광탄이나 폭발에 귀가 먹는다
  deaf(k) { const x = this.x; if (!x) return; const f = this.duck.frequency, t = x.currentTime; f.cancelScheduledValues(t); f.setValueAtTime(Math.max(260, 2200 * (1 - k)), t); f.exponentialRampToValueAtTime(20000, t + 1.5 + 4.5 * k); const s = x.createBufferSource(), a = x.createGain(); s.buffer = this.b.ring; a.gain.value = 0.55 * k; s.connect(a).connect(this.dry); s.start(); }
  listener(cam) { this.cam = cam; }
  play(n, g = 1, r = 1, pos, o = {}) {
    const x = this.x, b = this.b[n]; if (!x || !b || x.state !== 'running') return; const s = x.createBufferSource(), a = x.createGain(); s.buffer = b; s.playbackRate.value = r; let end = a; s.connect(a); let vol = g;
    if (pos && this.cam) { v.copy(pos).applyMatrix4(this.cam.matrixWorldInverse); const d = v.length(); vol *= Math.min(1, (o.near || 3) / Math.max(o.near || 3, d)) ** (o.roll || 1); if (vol < 0.004) return; const f = x.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = Math.max(700, (o.wall ? 1500 : 19000) * Math.exp(-d / 45)); const p = x.createStereoPanner(); p.pan.value = Math.max(-0.85, Math.min(0.85, v.x / Math.max(1.2, d))); a.connect(f).connect(p); end = p; if (d > 8) s.start(x.currentTime + d / 343); else s.start(); } else s.start(x.currentTime + (o.at || 0)); a.gain.value = vol; end.connect(this.bus); return s;
  }
  // 내 총. 울림은 안이냐 밖이냐에 따라 다르다
  shot(kind, quiet) { const k = quiet ? 'quiet' : kind, r = 0.97 + Math.random() * 0.06; this.play(pick('g_' + k, 3), quiet ? 0.62 : 0.95, r); if (!quiet) this.play((this.inside ? 'tail_in' : 'tail_out') + (BIG[k] ? 'b' : ''), this.inside ? 0.50 : 0.62, r); else this.play('tail_in', 0.05, 1.3); }
  far(p, wall, kind) { if (kind === 'quiet') return this.play(pick('g_quiet', 3), 0.8, 0.95 + Math.random() * 0.1, p, { near: 4, roll: 1.2, wall }); const b = BIG[kind], l = kind === 'smg' || kind === 'pistol'; this.play(b ? pick('farb', 2) : l ? pick('farp', 2) : pick('far', 4), b ? 1.3 : l ? 0.95 : 1.15, (kind === 'ak' ? 0.86 : 0.94) + Math.random() * 0.12, p, { near: b ? 9 : 7, roll: 0.7, wall }); }
  snap(p) { this.play(pick('snap', 4), 0.75, 0.92 + Math.random() * 0.16, p, { near: 2 }); }
  impact(p, m) { this.play(pick(/steel|iron|contain|shutter|pipe/.test(m) ? 'met' : /wood|card|rubber/.test(m) ? 'wod' : 'con', 3), 0.62, 0.9 + Math.random() * 0.25, p, { near: 2.5 }); }
  shell(p, b, big) { this.play(pick('shell', 4), 0.26 / (1 + b), (big ? 0.62 : 0.95) + Math.random() * 0.12, p, { near: 1.8 }); }
  step(g, p) { this.play(pick('step', 6), g, 0.92 + Math.random() * 0.16, p, { near: 2.4 }); }
}
const v = new T.Vector3();
