// 소리: 거리와 방향, 벽 뒤의 먹먹함까지
import * as T from 'three';
const N = ['shot0', 'shot1', 'shot2', 'shot3', 'far0', 'far1', 'far2', 'far3', 'snap0', 'snap1', 'snap2', 'snap3', ...['con', 'met', 'wod'].flatMap(k => [0, 1, 2].map(i => k + i)), 'shell0', 'shell1', 'shell2', 'shell3', 'step0', 'step1', 'step2', 'step3', 'step4', 'step5', 'flesh', 'head', 'fall', 'drop', 'dry', 'magout', 'magin', 'bolt', 'cloth', 'hurt', 'amb', 'tense'], pick = (k, n) => k + Math.floor(Math.random() * n);
export class Snd {
  constructor() { this.b = {}; this.vol = 0.8; this.raw = Promise.all(N.map(n => fetch(`data/snd/${n}.mp3`).then(r => r.arrayBuffer()).then(a => [n, a]).catch(() => null))); }
  async start() { if (this.x) return this.x.resume(); const x = (this.x = new (window.AudioContext || window.webkitAudioContext)()); this.out = x.createGain(); this.out.gain.value = this.vol; const c = x.createDynamicsCompressor(); c.threshold.value = -14; c.ratio.value = 5; c.attack.value = 0.002; c.release.value = 0.16; this.duck = x.createBiquadFilter(); this.duck.type = 'lowpass'; this.duck.frequency.value = 20000; this.bus = x.createGain(); this.bus.connect(this.duck).connect(c).connect(this.out).connect(x.destination); await Promise.all((await this.raw).filter(Boolean).map(async ([n, a]) => { try { this.b[n] = await x.decodeAudioData(a); } catch {} })); this.loop('amb', 0.42); this.ten = this.loop('tense', 0); }
  volume(v) { this.vol = v; if (this.out) this.out.gain.setTargetAtTime(v, this.x.currentTime, 0.05); }
  loop(n, g) { if (!this.b[n]) return null; const s = this.x.createBufferSource(), a = this.x.createGain(); s.buffer = this.b[n]; s.loop = true; a.gain.value = g; s.connect(a).connect(this.bus); s.start(); return a; }
  tension(v) { this.ten?.gain.setTargetAtTime(v, this.x.currentTime, 1.2); }
  muffle(v) { this.duck?.frequency.setTargetAtTime(v ? 900 : 20000, this.x.currentTime, 0.12); }
  listener(cam) { this.cam = cam; }
  play(n, g = 1, r = 1, pos, o = {}) {
    const x = this.x, b = this.b[n]; if (!x || !b || x.state !== 'running') return; const s = x.createBufferSource(), a = x.createGain(); s.buffer = b; s.playbackRate.value = r; let end = a; s.connect(a); let vol = g;
    if (pos && this.cam) { v.copy(pos).applyMatrix4(this.cam.matrixWorldInverse); const d = v.length(); vol *= Math.min(1, (o.near || 3) / Math.max(o.near || 3, d)) ** (o.roll || 1); if (vol < 0.004) return; const f = x.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = Math.max(700, (o.wall ? 1500 : 19000) * Math.exp(-d / 45)); const p = x.createStereoPanner(); p.pan.value = Math.max(-0.85, Math.min(0.85, v.x / Math.max(1.2, d))); a.connect(f).connect(p); end = p; if (d > 8) s.start(x.currentTime + d / 343); else s.start(); } else s.start(); a.gain.value = vol; end.connect(this.bus);
  }
  shot() { this.play(pick('shot', 4), 0.95, 0.97 + Math.random() * 0.06); }
  far(p, wall) { this.play(pick('far', 4), 1.15, 0.94 + Math.random() * 0.12, p, { near: 7, roll: 0.7, wall }); }
  snap(p) { this.play(pick('snap', 4), 0.75, 0.92 + Math.random() * 0.16, p, { near: 2 }); }
  impact(p, m) { this.play(pick(/steel|iron|contain|shutter|pipe/.test(m) ? 'met' : /wood|card|rubber/.test(m) ? 'wod' : 'con', 3), 0.62, 0.9 + Math.random() * 0.25, p, { near: 2.5 }); }
  shell(p, b) { this.play(pick('shell', 4), 0.26 / (1 + b), 0.95 + Math.random() * 0.12, p, { near: 1.8 }); }
  step(g, p) { this.play(pick('step', 6), g, 0.92 + Math.random() * 0.16, p, { near: 2.4 }); }
}
const v = new T.Vector3();
