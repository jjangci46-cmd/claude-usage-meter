// 소리: 진짜 총 녹음, 방마다 다른 울림(컨볼버), 머리 전달 방향감, 벽 뒤의 먹먹함, 총을 쏘면 눌리는 바탕 소리, 병사의 고함
import * as T from 'three';
const R = Math.random, rn = (a, b) => a + R() * (b - a), pick = (k, n) => k + Math.floor(R() * n), V = () => new T.Vector3(), v = V(), v2 = V(), DN = new T.Vector3(0, -1, 0), HT = {}, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
// 총 id 마다 다른 소리(같은 계열이라도), 쏜 뒤 벌판의 메아리, 적이 들었을 때 쓰는 먼 소리
const OWN = { p90: 'pdw', m249: 'lmg', m1014: 'auto12', deagle: 'fifty', bull: 'bullpup', uzi: 'uzi', dbl: 'double', lever: 'lever' }, TAIL = { rifle: 'tail_out', lmg: 'tail_out', ak: 'tail_ak', shotgun: 'tail_outg', auto12: 'tail_outg', double: 'tail_outg', bullpup: 'tail_out', uzi: 'tail_outs', smg: 'tail_outs', pdw: 'tail_outs', pistol: 'tail_outs', pistol45: 'tail_outs' }, FAR = { pistol: 'smg', pistol45: 'smg', magnum: 'dmr', fifty: 'dmr', heavy: 'sniper', lmg: 'rifle', auto12: 'shotgun', launch: 'shotgun' };
const LOUD = { lever: 1.12, double: 1.5, bullpup: 0.94, uzi: 0.82, pistol: 0.72, pistol45: 0.82, smg: 0.78, pdw: 0.76, rifle: 0.90, ak: 0.96, lmg: 0.95, battle: 1.08, dmr: 1.15, magnum: 1.05, fifty: 1.18, auto12: 1.2, shotgun: 1.35, sniper: 1.45, heavy: 1.7, launch: 0.9 };
// 자잘한 소리는 한꺼번에 몇 개까지만: 탄피, 발소리, 탄착
const CAP = { s: 6, t: 11, i: 10 }, KIND = n => (n.startsWith('shell') && n.length === 6 ? 's' : /^(st_|gear)/.test(n) ? 't' : /^(con|met|wod)\d/.test(n) ? 'i' : '');
// 손에 든 총의 무게만큼 쇳소리의 높이가 다르다
const HEFT = { bull: 1.02, uzi: 0.94, dbl: 0.84, lever: 0.92, m82: 0.70, m870: 0.92, ak: 0.88, scar: 0.92, svd: 0.86, m249: 0.76, m24: 0.90, mp5: 1.07, p90: 1.12, g17: 1.20, m1911: 1.12, deagle: 1.02, python: 1.08, m1014: 0.95, mgl: 0.80 }, HAND = /^(magout|magin|bolt|boltb|boltf|pumpb|pumpf|shellin|cover|dry|swap)$/;
// 총을 만지는 소리는 총소리보다 10dB 쯤 아래에 둔다 (재 보니 탄창 빼는 소리가 권총 소리만 했다)
const LOW = /^(magout|magin|bolt|boltb|boltf|pumpb|pumpf|shellin|cover|pin)$/;
const KICK = { bullpup: 0.8, uzi: 0.65, pistol: 0.6, smg: 0.6, pdw: 0.55, pistol45: 0.75, rifle: 0.8, ak: 0.9, lmg: 0.85 };
// 울림: [응답, 젖는 정도, 바깥인가]
const ROOM = { hall: ['ir_hall', 0.42, 0], mid: ['ir_mid', 0.46, 0], room: ['ir_room', 0.40, 0], metro: ['ir_metro', 0.52, 0], alley: ['ir_alley', 0.36, 1], yard: ['ir_yard', 0.30, 1] };
const roomOf = (map, z) => (map === 'warehouse' ? 'hall' : map === 'metro' ? (/shop|office|wc$|lock|machine|exit|wcor/.test(z) ? 'mid' : 'metro') : z === 'out' ? (map === 'village' ? 'alley' : 'yard') : z === 'hall' ? 'hall' : z === 'garage' ? 'mid' : 'room');
// 바닥 → 발소리
const FLOOR = m => (/wood|card|timber|door|reed/.test(m) ? 'wod' : /steel|iron|contain|pipe|shutter|dsteel|esc|duct|trim|tankw/.test(m) ? 'met' : /sand|mud|ground|ball|clay|adobe/.test(m) ? 'snd' : /terr|gran|mosa|tact|tile|lino|wtile/.test(m) ? 'til' : /cloth|rug|rubber/.test(m) ? 'rug' : 'con');
export class Snd {
  constructor() { this.b = {}; this.n = {}; this.vol = 0.8; this.inside = true; this.nv = 0; this.nh = 0; this.nc = { s: 0, t: 0, i: 0 }; this.vk = {}; this.vt = 0; this.wet0 = 0.4; this.raw = Promise.all([fetch('data/snd.json').then(r => r.json()), fetch('data/snd.mp3').then(r => r.arrayBuffer())]).then(([J, A]) => Object.entries(J).map(([n, [o, l]]) => [n, A.slice(o, o + l)])).catch(() => []); }
  // 세상을 알려 주면 바닥 재질, 벽에 가렸는지, 어느 방인지를 스스로 안다
  bind(G) { this.G = G; return this; }
  async start(ctx) {
    if (this.x) return this.x.resume(); const x = (this.x = ctx || new (window.AudioContext || window.webkitAudioContext)()); this.off = !!ctx; const G = g => { const a = x.createGain(); a.gain.value = g; return a; }, F = (t, f, q) => { const a = x.createBiquadFilter(); a.type = t; a.frequency.value = f; if (q) a.Q.value = q; return a; };
    // 마지막: 살짝 눌러 붙이고 → 부드럽게 깎아 1을 넘지 않게 → 소리 크기
    this.out = G(this.vol); const c = x.createDynamicsCompressor(); c.threshold.value = -5; c.knee.value = 6; c.ratio.value = 3; c.attack.value = 0.006; c.release.value = 0.10; const w = x.createWaveShaper(), n = 4096, C = new Float32Array(n); for (let i = 0; i < n; i++) { const u = ((i / (n - 1)) * 2 - 1) * 2.5, a = Math.abs(u); C[i] = Math.sign(u) * (a < 0.6 ? a : 0.6 + 0.37 * Math.tanh((a - 0.6) / 0.37)); } w.curve = C; w.oversample = '2x'; const pre = G(1 / 2.5); this.mix = c; c.connect(pre).connect(w).connect(this.out).connect(x.destination);
    this.duck = F('lowpass', 20000); this.duck.connect(F('highpass', 28)).connect(c); this.bus = G(1); this.gun = G(1); this.am0 = G(1); this.dry = G(1); this.cat = {}; for (const k of ['gun', 'fx', 'voice', 'amb']) { this.cat[k] = G(this.lv?.[k] ?? 1); this.cat[k].connect(this.duck); } this.voi = G(1); this.voi.connect(this.cat.voice); this.radio = G(this.lv?.voice ?? 1); this.radio.connect(c); this.bus.connect(this.cat.fx); const lo = F('lowshelf', 90), hi = F('highshelf', 1800); lo.gain.value = -2; hi.gain.value = 2.8; this.gun.connect(lo).connect(hi).connect(this.cat.gun); this.am0.connect(this.cat.amb); this.dry.connect(c);
    // 울림 두 벌을 번갈아 쓰며 방이 바뀔 때 스르륵 넘어간다
    this.ret = G(1); this.ret.connect(this.duck); this.send = G(1); this.cv = [0, 1].map(() => { const k = x.createConvolver(), g = G(0), s = G(1); k.normalize = false; this.send.connect(s).connect(k).connect(g).connect(this.ret); return { k, g, s }; }); this.ci = 0;
    await Promise.all((await this.raw).filter(Boolean).map(async ([m, a]) => { try { const b = (this.b[m] = await x.decodeAudioData(a)); if (m.startsWith('ir_')) { let e = 0; const C = [0, 1].map(i => b.getChannelData(i % b.numberOfChannels)); for (const d of C) for (const q of d) e += q * q; e = 1 / Math.sqrt(e / 2); for (const d of new Set(C)) for (let i = 0; i < d.length; i++) d[i] *= e; } } catch {} })); this.raw = null; for (const k in this.b) { const g = k.replace(/\d+$/, ''); if (g !== k) this.n[g] = Math.max(this.n[g] || 0, +k.slice(g.length) + 1); }
    this.am = {}; for (const k of ['amb', 'ambout', 'ambdes', 'ambnight', 'ambmetro']) this.am[k] = this.loop(k, 0); this.rf = F('lowpass', 9000); this.rf.connect(this.am0); this.rn = this.loop('rain', 0, this.rf); this.ten = this.loop('tense', 0); this.sir = this.loop('siren', 0); this.hrt = this.loop('heart', 0, this.dry); this.hk = 0; this.zk = null; this.place(this.inside, this.night, true);
  }
  // 종류별 크기: gun 내 총, fx 적과 주변, voice 목소리, amb 바탕
  level(n, k) { (this.lv ||= {})[n] = k; if (this.cat) for (const g of n === 'voice' ? [this.cat.voice, this.radio] : [this.cat[n]]) g.gain.setTargetAtTime(k, this.x.currentTime, 0.05); }
  volume(k) { this.vol = k; if (this.out) this.out.gain.setTargetAtTime(k, this.x.currentTime, 0.05); }
  loop(n, g, to) { if (!this.b[n]) return null; const s = this.x.createBufferSource(), a = this.x.createGain(); s.buffer = this.b[n]; s.loop = true; a.gain.value = g; s.connect(a).connect(to || this.am0); s.start(); return a; }
  set(a, k, t = 0.8) { a?.gain.setTargetAtTime(k, this.x.currentTime, t); }
  // 방의 울림을 바꾼다
  room(k) { const r = ROOM[k]; if (!r || k === this.rk || !this.b[r[0]]) return; this.rk = k; this.outd = r[2]; this.wet0 = r[1]; const a = this.cv[this.ci], b = this.cv[(this.ci ^= 1)], t = this.x.currentTime; b.k.buffer = this.b[r[0]]; for (const q of [a, b]) { q.g.gain.cancelScheduledValues(t); q.s.gain.cancelScheduledValues(t); } b.g.gain.setTargetAtTime(1, t, 0.12); b.s.gain.setTargetAtTime(1, t, 0.02); a.s.gain.setTargetAtTime(0, t, 0.06); a.g.gain.setTargetAtTime(0, t + 0.5, 0.35); }
  // 안과 밖, 낮과 밤의 바탕 소리
  place(inside, night, now, wet = this.wet) {
    if (this.on && !this.off && this.G?.world?.map === 'village' && this.x.currentTime > (this.fz ??= this.x.currentTime + rn(6, 20))) { this.fz = this.x.currentTime + rn(18, 50); for (let i = 0, k = 1 + Math.floor(R() * 3); i < k; i++) this.play('boomfar', rn(0.05, 0.12) * (inside ? 0.6 : 1), rn(0.62, 0.95), null, { to: this.am0, wet: 0.5, at: i * rn(0.5, 1.6) }); } // 멀리서 들리는 포성
    if (this.hrt && this.G?.pl) { const h = this.G.pl.hp, k = this.G.mode === 'play' && h > 0 && h < 38 ? 0.12 + 0.4 * (1 - h / 38) : 0; if (Math.abs(k - this.hk) > 0.04 || (!k && this.hk)) { this.hk = k; this.set(this.hrt, k, 0.25); } } // 피가 적으면 심장 소리
    const W = this.G?.world, map = W?.map || 'warehouse', zk = W ? map + W.zone : ''; if (!now && inside === this.inside && night === this.night && wet === this.wet && zk === this.zk) return; this.inside = inside; this.night = night; this.wet = wet; if (!this.x || !this.am) return; this.zk = zk; this.room(roomOf(map, W?.zones?.[W.zone]?.n || (inside ? 'hall' : 'out')));
    if (this.rn) { this.set(this.rn, wet ? (inside ? 0.34 : 0.5) : 0); this.rf.frequency.setTargetAtTime(inside ? 850 : 9000, this.x.currentTime, 0.4); } const o = map === 'metro' ? null : night ? 'ambnight' : map === 'village' ? 'ambdes' : 'ambout', big = roomOf(map, W?.zones?.[W.zone]?.n || 'hall') !== 'room'; for (const k in this.am) this.set(this.am[k], k === 'ambmetro' ? (map === 'metro' ? 0.24 : 0) : k === 'amb' ? (map === 'metro' ? 0 : inside ? (big ? 0.20 : 0.08) : 0.03) : k === o ? (inside ? 0.07 : 0.34) : 0);
  }
  tension(k) { if (this.ten) this.set(this.ten, k, 1.2); }
  siren(on) { if (this.sir) this.set(this.sir, on ? 0.16 : 0, 0.3); }
  muffle(k) { this.duck?.frequency.setTargetAtTime(k ? 900 : 20000, this.x.currentTime, 0.12); }
  // 섬광탄이나 폭발에 귀가 먹는다
  deaf(k) { const x = this.x; if (!x) return; const f = this.duck.frequency, t = x.currentTime; f.cancelScheduledValues(t); f.setValueAtTime(Math.max(260, 2200 * (1 - k)), t); f.exponentialRampToValueAtTime(20000, t + 1.5 + 4.5 * k); const s = x.createBufferSource(), a = x.createGain(); s.buffer = this.b.ring; a.gain.value = 0.55 * k; s.connect(a).connect(this.dry); s.start(); }
  // 큰 소리가 나면 나머지가 순간 눌렸다가 돌아온다
  dip(k, hold = 0.07, blast) { const t = this.x.currentTime; for (const [n, d, r] of [[this.am0, 0.78, 0.30], blast ? [this.gun, 0.55, 0.16] : [this.bus, 0.34, 0.13], [this.voi, 0.28, 0.13]]) { n.gain.cancelScheduledValues(t); n.gain.setTargetAtTime(1 - d * k, t, 0.004); n.gain.setTargetAtTime(1, t + hold, r); } }
  listener(cam) { this.cam = cam; }
  get on() { return this.x && (this.off || this.x.state === 'running'); }
  // 귀에서 그 자리까지 벽이 가렸나
  hid(pos) { const W = this.G?.world; if (!W || !this.cam) return false; this.cam.getWorldPosition(v2); const d = V().copy(pos).sub(v2), L = d.length(); if (L < 1.2 || L > 90) return false; return !!W.ray(v2, d.multiplyScalar(1 / L), L - 0.45, HT); }
  play(n, g = 1, r = 1, pos, o = {}) {
    if (n === 'boom') g *= 1.35; if (!pos && LOW.test(n)) g *= 0.5; if (!pos && HAND.test(n)) r *= (HEFT[this.G?.arms?.w?.gid] || 1) * rn(0.97, 1.03); if (!this.b[n]) { const k = n === 'head' ? 'helm' : n; if (this.n[k]) n = pick(k, this.n[k]); } const x = this.x, b = this.b[n]; if (!b || !this.on) return; const kd = KIND(n); if (!o.must && (kd ? this.nc[kd] >= CAP[kd] : this.nv - this.nc.s - this.nc.t - this.nc.i > 46)) return; const t = x.currentTime, s = x.createBufferSource(), a = x.createGain(); s.buffer = b; s.playbackRate.value = r; s.connect(a); let vol = g, wet = g * (o.wet ?? (pos ? 0.55 : 0.10)), at = t + (o.at || 0); const to = o.to || (pos ? this.bus : this.gun);
    if (pos && this.cam) {
      v.copy(pos).applyMatrix4(this.cam.matrixWorldInverse); const d = v.length(), N = o.near || 3, ro = o.roll || 1, k = Math.min(1, N / Math.max(N, d)); vol *= k ** ro; wet *= k ** (ro * 0.55); if (vol < 0.003 && wet < 0.004) return; const wall = o.wall ?? (o.occ ? this.hid(pos) : 0), f = x.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = Math.max(500, (wall ? 1300 : 20000) * Math.exp(-d / (wall ? 70 : 55))); if (wall) { vol *= 0.62; wet *= 0.9; } let p;
      if (o.hr && this.nh < 16) { this.nh++; s.hr = 1; p = x.createPanner(); p.panningModel = 'HRTF'; p.distanceModel = 'linear'; p.rolloffFactor = 0; const l = 1 / Math.max(0.001, d); p.positionX.value = v.x * l; p.positionY.value = v.y * l; p.positionZ.value = v.z * l; vol *= 1.25; } else { p = x.createStereoPanner(); p.pan.value = clamp(v.x / Math.max(1.2, d), -0.85, 0.85); if (v.z > 0.5) f.frequency.value = Math.min(f.frequency.value, 7000); }
      a.connect(f).connect(p).connect(to); const w = x.createGain(); w.gain.value = (wet / Math.max(1e-4, vol)) * this.wet0; p.connect(w).connect(this.send); if (d > 8) at += Math.min(0.35, d / 343);
    } else { a.connect(to); if (wet > 0) { const w = x.createGain(); w.gain.value = wet * this.wet0; s.connect(w).connect(this.send); } }
    if (n === 'boom' || n === 'bang') this.dip(clamp(vol * 1.4), 0.22, 1); a.gain.value = vol; s.start(at); s.a = a; s.t0 = at; s.vol = vol; this.nv++; if (kd) this.nc[kd]++; s.onended = () => { this.nv--; if (kd) this.nc[kd]--; if (s.hr) this.nh--; a.disconnect(); }; return s;
  }
  // 내 총. 연발에서는 앞 발의 꼬리를 눌러 한 발 한 발이 또렷하다. 울림은 방마다, 바깥에서는 진짜 메아리 녹음을 얹는다
  shot(kind, quiet, id) {
    if (!this.on) return; const k = quiet ? 'quiet' : OWN[id] || kind, t = this.x.currentTime, gap = t - (this.st || -9), fast = gap < 0.17; this.st = t; const r = 0.975 + R() * 0.05; const cut = (s, q, z) => { if (s && t - s.t0 < s.buffer.duration) { s.a.gain.cancelScheduledValues(t); s.a.gain.setTargetAtTime(q * s.vol, t, z); } }; cut(this.ls, 0, 0.028); this.ls = this.play(pick('g_' + k, 3), quiet ? 0.7 : LOUD[k] || 1, r, null, { must: 1, wet: quiet ? 0.32 : fast ? 0.55 : 0.85 }); if (fast) { const q = this.ret.gain; q.cancelScheduledValues(t); q.setTargetAtTime(0.42, t, 0.012); q.setTargetAtTime(1, t + 0.10, 0.10); } if (fast && this.ls) this.ls.a.gain.setTargetAtTime(this.ls.vol * 0.36, t + 0.026, 0.020); if (quiet) return;
    if (this.outd) { cut(this.lt, 0.25, 0.10); this.lt = this.play(TAIL[k] || 'tail_outb', fast ? 0.30 : 0.44, r, null, { must: 1, wet: 0 }); } this.dip(KICK[k] || 1);
  }
  far(p, wall, kind) { if (kind === 'quiet') return this.play(pick('g_quiet', 3), 0.8, rn(0.95, 1.05), p, { near: 4, roll: 1.2, hr: 1, occ: 1 }); const k = FAR[kind] || kind, big = /sniper|dmr|shotgun|battle/.test(k), hid = this.hid(p), d = this.cam ? p.distanceTo(this.cam.getWorldPosition(v2)) : 9, r = rn(0.96, 1.04), n = this.b['far_' + k + '0'] ? k : 'rifle'; if (d < 16) this.play(pick('g_' + (this.b['g_' + kind + '0'] ? kind : 'rifle'), 3), 0.38 * (1 - d / 17), r, p, { near: 4, roll: 0.9, wall: hid, hr: 1, wet: 0.3 }); return this.play(pick('far_' + n, 3), big ? 1.05 : 0.78, r, p, { near: big ? 11 : 8, roll: 0.95, wall: hid, hr: 1, wet: 0.7 }); }
  // 되감는 소리: 테이프가 거꾸로 감기며 음이 올라간다
  rewind(d) {
    const x = this.x; if (!x || !this.on) return; const t = x.currentTime, n = Math.floor(x.sampleRate * d), B = x.createBuffer(1, n, x.sampleRate), D = B.getChannelData(0); let q = 0, ph = 0; for (let i = 0; i < n; i++) { const u = i / n, w = 1 + 0.06 * Math.sin(i * 0.0021) + 0.03 * Math.sin(i * 0.0137), f = (90 + 620 * u * u) * w; ph += f / x.sampleRate; q += (R() * 2 - 1 - q) * (0.10 + 0.55 * u); const s = ((ph % 1) * 2 - 1) * 0.16 + Math.sin(ph * 6.283 * 3.01) * 0.10; D[i] = (q * 0.55 + s) * Math.min(1, u * 14) * Math.min(1, (1 - u) * 18) * (0.45 + 0.55 * u); }
    const s = x.createBufferSource(), a = x.createGain(), f = x.createBiquadFilter(); s.buffer = B; f.type = 'bandpass'; f.Q.value = 0.55; f.frequency.setValueAtTime(420, t); f.frequency.exponentialRampToValueAtTime(3400, t + d); a.gain.value = 0.55; s.connect(f).connect(a).connect(this.dry); s.start(t); s.onended = () => a.disconnect(); for (const g of [this.am0, this.bus]) if (g) { g.gain.cancelScheduledValues(t); g.gain.setTargetAtTime(0.12, t, 0.05); g.gain.setTargetAtTime(1, t + d, 0.15); }
  }
  // 총소리를 거꾸로
  back(n, g = 0.5) { const x = this.x; if (!x || !this.on) return; const k = this.b[n + '0'] ? n + '0' : 'g_rifle0', R0 = (this.rb ||= {}); if (!R0[k]) { const b = this.b[k], c = x.createBuffer(b.numberOfChannels, b.length, b.sampleRate); for (let i = 0; i < b.numberOfChannels; i++) { const s = b.getChannelData(i), d = c.getChannelData(i), L = s.length; for (let j = 0; j < L; j++) d[j] = s[L - 1 - j]; } R0[k] = c; } const s = x.createBufferSource(), a = x.createGain(), L = R0[k].duration; s.buffer = R0[k]; s.playbackRate.value = 1.5; a.gain.value = g; s.connect(a).connect(this.dry); s.start(x.currentTime, Math.max(0, L - 0.55)); s.onended = () => a.disconnect(); }
  snap(p) { this.play(pick('snap', 4), 1.1, rn(0.92, 1.08), p, { near: 2, hr: 1, wet: 0.25 }); }
  glass(p) { if ((this.gt || 0) > this.x?.currentTime - 0.05) return; this.gt = this.x?.currentTime || 0; this.play(pick('glass', 4), 1.0, rn(0.9, 1.12), p, { near: 5 }); }
  impact(p, m) { this.play(pick(/steel|iron|contain|shutter|pipe/.test(m) ? 'met' : /wood|card|rubber/.test(m) ? 'wod' : 'con', 3), 0.9, rn(0.9, 1.15), p, { near: 3.2 }); }
  // 몸에 맞은 소리: 철모, 방탄판, 맨살
  body(f, part, p) { const a = part === 'head' ? 'helm' : f?.K?.armor && /chest|belly/.test(part) ? 'plate' : 'flesh'; this.play(pick(a, this.n[a] || 1), 0.55, rn(0.92, 1.1), p, { near: 9, roll: 0.9, wet: 0.35 }); }
  // 화면에 붙은 알림: 명중, 머리, 처치. 총소리의 첫 충격이 지난 30ms 뒤에 낸다
  hit(part, kill) { if (!this.on) return; const t = this.x.currentTime, h = part === 'head', q = { to: this.dry, wet: 0, must: 1 }; if (kill) { this.play('killm', 0.70, rn(0.98, 1.02), null, { ...q, at: 0.035 }); if (h) this.play('headm', 0.55, 1, null, { ...q, at: 0.028 }); } else if (t - (this.ht || 0) > 0.045) { this.ht = t; this.play(h ? 'headm' : 'hitm', h ? 0.60 : part === 'shield' ? 0.30 : part === 'plate' ? 0.62 : 0.80, rn(0.96, 1.04) * (part === 'plate' ? 0.8 : 1), null, { ...q, at: 0.028 }); } }
  shell(p, b, big) { this.play(pick('shell', 4), 0.26 / (1 + b), (big ? 0.62 : 0.95) + R() * 0.12, p, { near: 1.8, wet: 0.4 }); }
  // 발밑의 재질
  floor(p) { const W = this.G?.world; if (!W) return 'con'; const o = v2.copy(p); o.y += 0.45; const h = W.ray(o, DN, 1.6, HT); if (!h) return W.map === 'village' ? 'snd' : 'con'; let m = h.mat; if (h.s.kind === 'arch') for (const [k, n] of W.triMat) if (h.s.t.tri >= k) m = n; if (W.map === 'metro' && /^(floor|block)$/.test(m)) return 'til'; return FLOOR(m); }
  // 발소리. 자리를 주면 남의 발소리: 벽 뒤에서도 어느 쪽인지 들린다
  step(g, p, mat, heavy) {
    if (!this.on) return; const P = this.G?.pl, w = p || (P && v.set(P.pos.x, (P.gy || 0) + (P.y || 0), P.pos.z)), k = mat || (w ? this.floor(w) : 'con'), rug = k === 'rug', run = g > 0.45, n = pick('st_' + (rug ? 'con' : k), 5), r = rn(0.94, 1.06) * (heavy ? 0.84 : 1) * (run ? 1.04 : 0.97);
    if (p) { this.play(n, g * 1.5 * (rug ? 0.4 : 1), r, p, { near: 2.6, roll: 1.05, hr: 1, occ: 1, wet: 0.45 }); if (run && R() < 0.6 && this.cam && p.distanceTo(this.cam.getWorldPosition(v2)) < 11) this.play(pick('gear', 3), g * 0.5, rn(0.9, 1.1) * (heavy ? 0.8 : 1), p, { near: 2.2, roll: 1.2, wall: 0, wet: 0.2 }); } else { this.play(n, g * (rug ? 0.45 : 1.05), r, null, { to: this.bus, wet: 0.35 }); if (run) this.play(pick('gear', 3), g * 0.32, rn(0.92, 1.1), null, { to: this.bus, wet: 0.1 }); }
  }
  // 병사의 목소리. 적은 셋의 목소리를 높낮이만 달리해 나누고, 한꺼번에 떠들지 않는다
  voice(f, key, o = {}) {
    if (!this.on || !f?.m) return; const t = this.x.currentTime, S = f.side, grunt = key === 'pain' || key === 'die'; if (S) key = grunt ? 'pain' : 'm' + key; f.vo ||= { w: S ? (f.slot === 1 ? 'n' : 'm') : 'abc'[Math.floor(R() * 3)], r: rn(0.94, 1.06) * (/heavy|boss|keeper/.test(f.kind) ? 0.86 : f.kind === 'smg' ? 1.04 : 1) }; const base = 'v' + f.vo.w + '_' + key, n = this.n[base]; if (!n) return;
    if (grunt) { if (t < (f.gt || 0) || (key === 'pain' && t < (this.gt || 0))) return; f.gt = t + 0.55; this.gt = t + 0.12; f.vs?.a?.gain.setTargetAtTime(0, t, 0.02); } else { const side = S ? 'm' : 'f', kk = side + key; if (t < (this.vk[side] || 0) || t < (this.vk[kk] || 0) || t < (f.gt || 0)) return; if (R() > (o.p ?? 1)) return; }
    const i = Math.floor(R() * n), b = this.b[base + i]; if (!b) return; const at = o.at || 0, d = b.duration / f.vo.r; if (!grunt) { this.vk[S ? 'm' : 'f'] = t + at + d + rn(0.5, 1.4); this.vk[(S ? 'm' : 'f') + key] = t + at + rn(4, 7); }
    if (S) return (f.vs = this.play(base + i, 0.42, f.vo.r, null, { to: this.radio, wet: 0, at })); const low = /hear|lost|srch/.test(key); return (f.vs = this.play(base + i, grunt ? 0.34 : low ? 0.26 : 0.40, f.vo.r, f.m.P?.[f.m.S?.B.head] || f.m.pos, { to: this.voi, near: low ? 3 : 5, roll: 0.85, hr: 1, occ: 1, wet: 0.7, at, must: 1 }));
  }
}
