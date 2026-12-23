'use strict';
/* 세계: 물리, 주인공, 적, 보스, 탄환, 위험 지대 */

let L = null; // 현재 구간 (story.js의 LEVELS 항목)
let S = null; // 현재 장면 상태
let P = null; // 주인공
const BLANK = freshRun();
const run = () => META.run || BLANK;
const DMG_IN = [0.45, 1, 1.5]; // 난이도별 받는 피해

function newScene(mode) {
  return {
    mode, t: 0, cam: { x: 0, y: 0 }, lock: null, ents: [], shots: [], zones: [], parts: [], npcs: [], waits: [],
    ctl: true, cut: false, stop: 0, slow: 0, shake: 0, flash: 0, flashCol: '#fff', boss: null, gun: true, done: new Set(),
    letter: 0, sv: 0, base: 0, fade: { a: 0, to: 0, spd: 0.04, col: '#000' }, beam: null, wind: 0, dark: 0, arena: 0,
  };
}
function newPlayer(x) {
  const r = run(), max = 100 + r.up.armor * 20 + (r.flags.serion ? 20 : 0), ammo = 6 + r.up.ammo * 2, flask = 3 + r.up.flask;
  return { x, y: 170, w: 10, h: 24, vx: 0, vy: 0, f: 1, hp: max, max, ammo, maxAmmo: ammo, flask, maxFlask: flask, on: true, coyote: 0, atk: null, roll: 0, rollCd: 0, inv: 0, hurt: 0, gunT: 0, gunCd: 0, reload: 0, ang: 0, ph: 0, mv: 0, dead: 0, auto: 0, safe: x, scarf: makeScarf(x, 150), heal: 0, combo: 0 };
}

/* ── 물리 ─────────────────────────────────── */
const groundY = x => { for (const s of L.ground) if (x >= s[0] && x < s[1]) return s[2]; return 1e9; };
function surfaceY(x, y, drop) {
  let b = 1e9;
  for (const s of L.ground) if (x >= s[0] && x < s[1] && s[2] >= y - 8) b = Math.min(b, s[2]);
  if (!drop) for (const p of L.plats) if (x >= p[0] - 3 && x < p[0] + p[2] + 3 && p[1] >= y - 1) b = Math.min(b, p[1]);
  return b;
}
function physics(e, grav = 0.25) {
  e.vy = Math.min(e.vy + grav, 7.5);
  const nx = e.x + e.vx, side = nx + Math.sign(e.vx) * e.w * 0.5;
  if (e.vx && groundY(side) < e.y - 8) e.vx = 0; else e.x = nx;
  const s = surfaceY(e.x, e.y, e.drop > 0);
  e.y += e.vy;
  if (e.vy >= 0 && e.y >= s) { e.y = s; e.vy = 0; e.on = true; } else e.on = false;
  if (e.drop > 0) e.drop--;
}
const bodyBox = e => ({ x: e.x - e.w / 2, y: e.y - e.h, w: e.w, h: e.h });

/* ── 효과 ─────────────────────────────────── */
function part(o) { if (S.parts.length < 420) S.parts.push({ vx: 0, vy: 0, life: 30, size: 2, g: 0, drag: 1, col: '#fff', ...o, max: o.life || 30 }); }
function burst(x, y, n, col, o = {}) { for (let i = 0; i < n; i++) { const a = rnd(TAU), v = rnd(o.v0 || 0.5, o.v || 2.6); part({ x, y, vx: Math.cos(a) * v + (o.vx || 0), vy: Math.sin(a) * v + (o.vy || 0), life: rnd(o.l0 || 12, o.l || 30), size: rnd(1, o.s || 3), g: o.g ?? 0.08, drag: 0.96, col: Array.isArray(col) ? pick(col) : col }); } }
const EMBERS = ['#ffe2a0', '#ff9a3c', '#e0562c', '#b8361f'];
function shake(n) { if (META.shake && !CALM) S.shake = Math.max(S.shake, n); }
function flash(n, col = '#ffffff') { if (!CALM) { S.flash = n; S.flashCol = col; } }
function hitstop(n) { S.stop = Math.max(S.stop, n); }

/* ── 주인공 ───────────────────────────────── */
const SWING = [{ d: 15, a: 3, b: 8, r: 29, p: 10 }, { d: 15, a: 3, b: 8, r: 29, p: 10 }, { d: 23, a: 7, b: 13, r: 37, p: 19 }];
const shoulder = () => ({ x: P.x + P.f, y: P.y - 16 - (S.ride ? 15 : 0) });

function aimPoint(e) { return e.aim ? e.aim(e) : { x: e.x, y: e.y - e.h * 0.55 }; }
function autoTarget(dir) {
  const o = shoulder(); let best = null, bd = 1e9;
  for (const e of S.ents) {
    if (e.dead || e.spawn > 0 || e.noAim) continue;
    const q = aimPoint(e); if (q.x < S.cam.x - 24 || q.x > S.cam.x + VW + 24) continue;
    const dx = q.x - o.x, dy = q.y - o.y, d = Math.hypot(dx, dy * 1.3);
    if (dir && Math.sign(dx) !== dir) continue;
    if (Math.abs(dy) > Math.abs(dx) * 3.2 + 30 || d > 330) continue;
    if (d < bd) { bd = d; best = q; }
  }
  return best;
}
function fire() {
  const o = shoulder(), mx = (held.right ? 1 : 0) - (held.left ? 1 : 0);
  if (mouse.aim) { const tx = mouse.x + S.cam.x, ty = mouse.y + S.cam.y - (VH - GH); P.f = tx >= P.x ? 1 : -1; P.ang = Math.atan2(ty - o.y, (tx - o.x) * P.f); }
  else {
    let q = autoTarget(P.f);
    if (!q && !mx) { q = autoTarget(-P.f); if (q) P.f = -P.f; }
    P.ang = q ? Math.atan2(q.y - o.y, (q.x - o.x) * P.f) : 0;
  }
  const c = Math.cos(P.ang) * P.f, s = Math.sin(P.ang), d = 7 * (1 + run().up.gun * 0.28) * (run().flags.heart ? 1.35 : 1);
  S.shots.push({ x: o.x + c * 17, y: o.y + s * 17, vx: c * 7.6, vy: s * 7.6, r: 2, dmg: d, own: 'p', kind: 'lead', life: 60 });
  P.ammo--; P.gunCd = 11; P.gunT = 26; P.vx -= c * 0.7;
  Snd.sfx('shot'); shake(2);
  burst(o.x + c * 19, o.y + s * 19, 6, EMBERS, { vx: c * 2 + S.sv, vy: s * 2, v: 1.4, l: 14 });
  S.muzzle = { x: o.x + c * 20, y: o.y + s * 20, t: 4 };
  if (P.ammo <= 0) P.reload = 52;
}
function updPlayer() {
  const ctl = S.ctl && !P.dead && !S.cut, mx = ctl ? (held.right ? 1 : 0) - (held.left ? 1 : 0) : P.auto;
  for (const k of ['inv', 'hurt', 'gunT', 'gunCd', 'rollCd', 'heal']) if (P[k] > 0) P[k]--;
  if (P.dead) { P.dead++; P.vx *= 0.92; physics(P); return; }
  if (P.reload > 0 && --P.reload === 0) { P.ammo = P.maxAmmo; Snd.sfx('reload'); }

  const spd = S.ride ? 2.3 : S.cut ? 1.1 : 1.75;
  if (P.roll > 0) { P.roll--; P.vx = P.rf * (S.ride ? 4.4 : 3.5) * (P.roll < 5 ? 0.6 : 1); if (P.roll % 4 === 0) part({ x: P.x, y: P.y - 3, vx: -P.rf * 0.4, vy: -0.3, life: 16, size: 3, col: THEMES[L.theme].ground[2] }); }
  else if (P.hurt > 6) P.vx *= 0.93;
  else {
    const slow = P.atk && P.on ? 0.3 : 1;
    P.vx = lerp(P.vx, mx * spd * slow, P.on ? 0.34 : 0.16);
    if (mx && !P.atk && !(P.gunT > 0 && mouse.aim)) P.f = S.ride ? (S.ride && P.gunT > 0 ? P.f : 1) : mx;
  }
  if (ctl) {
    if (P.on) P.coyote = 7; else if (P.coyote > 0) P.coyote--;
    if (held.down && buf.jump > 0 && P.on && P.y < groundY(P.x) - 4) { take('jump'); P.drop = 8; P.y += 2; }
    else if (P.coyote > 0 && P.roll < 6 && take('jump')) { P.vy = -5.05; P.coyote = 0; P.roll = 0; P.on = false; Snd.sfx('jump'); }
    if (!held.jump && P.vy < -1.8) P.vy *= 0.82;
    if (P.rollCd <= 0 && P.hurt < 8 && take('roll')) { P.roll = 19; P.rollCd = 32; P.rf = mx || P.f; if (!S.ride) P.f = P.rf; P.atk = null; P.inv = Math.max(P.inv, 16); Snd.sfx('roll'); }
    if (P.roll <= 0 && P.hurt < 8) {
      if (!P.atk || (P.atk.t > SWING[P.atk.n].d * 0.6)) if (take('sword')) {
        const n = P.atk ? (P.atk.n + 1) % 3 : P.combo > 0 && P.comboT > S.t ? P.combo : 0;
        const q = autoTarget(P.f), back = !mx && !q && autoTarget(-P.f);
        if (mx && !S.ride) P.f = mx; else if (back && Math.abs(back.x - P.x) < 50) P.f = -P.f;
        P.atk = { n, t: 0, hit: new Set() }; if (P.on && !S.ride) P.vx = P.f * (n === 2 ? 2.6 : 1.7); Snd.sfx('slash', n);
      }
      if (S.gun && P.gunCd <= 0 && P.ammo > 0 && !P.reload && (held.gun || buf.gun > 0)) { take('gun'); fire(); }
      if (S.gun && P.ammo < P.maxAmmo && !P.reload && take('reload')) P.reload = 40;
    }
    if (P.flask > 0 && P.hp < P.max && take('potion')) { P.flask--; P.hp = Math.min(P.max, P.hp + 45); P.heal = 30; Snd.sfx('heal'); burst(P.x, P.y - 12, 14, ['#ffd0d0', '#ff7a7a', '#fff'], { g: -0.05, v: 1.4 }); }
    if (S.gun && !S.beam && take('memory')) UI.openMemory();
  }
  if (P.atk) {
    const a = P.atk, w = SWING[a.n]; a.t++;
    if (a.t >= w.a && a.t <= w.b) swingHit(a, w);
    if (a.t >= w.d) { P.combo = (a.n + 1) % 3; P.comboT = S.t + 16; P.atk = null; }
  }
  P.vx += S.wind;
  physics(P);
  P.vx -= S.wind;
  if (S.ride) { P.x += S.sv; P.x = clamp(P.x, S.cam.x + 26, S.cam.x + VW - 34); }
  else {
    const lo = S.lock ? S.lock[0] + 8 : 8, hi = S.lock ? S.lock[1] - 8 : L.len - 8;
    if (!S.cut || P.x < lo) P.x = clamp(P.x, lo, S.cut ? 1e9 : hi);
  }
  const v = Math.abs(P.vx); P.mv = lerp(P.mv, P.on ? clamp(v / 1.6, 0, 1) : 0, 0.3);
  const o = P.ph; P.ph += v * 0.17; if (P.on && v > 0.5 && Math.floor(o / Math.PI) !== Math.floor(P.ph / Math.PI)) Snd.sfx('step');
  if (P.on && groundY(P.x) < 900 && groundY(P.x - 14) < 900 && groundY(P.x + 14) < 900) P.safe = P.x;
  if (P.y > 262) { P.x = P.safe; P.y = groundY(P.safe) - 30; P.vy = 0; P.vx = 0; P.inv = 0; hurtPlayer(14, P.x); P.inv = 70; P.vx = 0; }
}
function swingHit(a, w) {
  const top = S.ride ? 42 : 28, b = { x: P.f > 0 ? P.x - 4 : P.x + 4 - w.r, y: P.y - top, w: w.r, h: top + 3 };
  for (const e of S.ents) {
    if (e.dead || e.spawn > 0 || a.hit.has(e)) continue;
    for (const h of hurtBoxes(e)) if (overlap(b, h)) {
      a.hit.add(e);
      const ok = hurtFoe(e, w.p * (1 + run().up.sword * 0.28) * (h.k ?? 1), { dir: P.f, heavy: a.n === 2, melee: true, x: clamp(P.x + P.f * w.r * 0.8, h.x, h.x + h.w), y: clamp(P.y - 14, h.y, h.y + h.h) });
      hitstop(a.n === 2 ? 6 : 3); shake(a.n === 2 ? 4 : 2);
      if (ok && S.gun && P.ammo < P.maxAmmo && !P.reload) P.ammo++;
      break;
    }
  }
  const bb = { x: b.x - 4, y: b.y - 6, w: b.w + 8, h: b.h + 8 };
  for (const s of S.shots) if (s.own === 'e' && s.parry && overlap(bb, { x: s.x - s.r, y: s.y - s.r, w: s.r * 2, h: s.r * 2 })) {
    const q = autoTarget(P.f), v = Math.max(6, Math.hypot(s.vx, s.vy) * 1.6), an = q ? Math.atan2(q.y - s.y, q.x - s.x) : P.f > 0 ? 0 : Math.PI;
    Object.assign(s, { own: 'p', vx: Math.cos(an) * v, vy: Math.sin(an) * v, dmg: 24, home: 0, grav: 0, life: 70, back: true, fall: null });
    Snd.sfx('clang'); hitstop(5); shake(3); burst(s.x, s.y, 12, ['#fff', '#ffe2a0', '#9fe0ff'], { v: 3 });
  }
}
function hurtPlayer(d, sx, o = {}) {
  if (P.inv > 0 || P.dead || S.cut || S.beam) return false;
  P.hp -= Math.max(1, Math.round(d * DMG_IN[run().diff])); P.inv = 52; P.hurt = 18; P.atk = null; P.roll = 0;
  P.vx = (P.x >= sx ? 1 : -1) * (S.ride ? 1 : 2.6); if (!S.ride) P.vy = Math.min(P.vy, -1.8);
  Snd.sfx('hurt'); shake(6); hitstop(5); flash(0.35, '#d8261e'); burst(P.x, P.y - 14, 12, ['#ff5a4a', '#a81f1f', '#ffd0b0']);
  if (P.hp <= 0) { P.hp = 0; P.dead = 1; P.vy = -3; S.slow = 70; run().deaths++; Snd.play(null); Snd.sfx('boom'); setTimeout(() => UI.death(S), 1500); }
  return true;
}

/* 기억탄 */
function burnMemory(id) {
  run().mem[id] = false; saveMeta(); UI.panel();
  S.beam = { t: 0, f: P.f, id }; P.inv = 120; P.reload = 0; P.ammo = P.maxAmmo; P.atk = null; P.roll = 0; P.vx = 0;
  Snd.sfx('memory');
}
function updBeam() {
  const b = S.beam; b.t++; P.vx = 0; P.ang = 0; P.gunT = 20; P.f = b.f;
  if (b.t < 40) { const a = rnd(TAU), r = rnd(30, 70), o = shoulder(); part({ x: o.x + Math.cos(a) * r, y: o.y + Math.sin(a) * r, vx: -Math.cos(a) * r / 16, vy: -Math.sin(a) * r / 16, life: 16, col: pick(EMBERS), size: 3 }); }
  if (b.t === 40) {
    flash(1, '#fff2c8'); shake(16); S.shots = S.shots.filter(s => s.own === 'p'); S.zones.length = 0;
    for (const e of [...S.ents]) if (!e.dead && e.x > S.cam.x - 60 && e.x < S.cam.x + VW + 60) { hurtFoe(e, e.boss ? 170 : 999, { dir: b.f, heavy: true, pure: true, x: aimPoint(e).x, y: aimPoint(e).y }); }
  }
  if (b.t > 40 && b.t < 96) { shake(5); const o = shoulder(); for (let i = 0; i < 4; i++) part({ x: o.x + b.f * rnd(VW), y: o.y + rnd(-26, 26), vx: b.f * rnd(2, 6), vy: rnd(-1, 1), life: rnd(16, 34), size: rnd(1, 4), col: pick(EMBERS) }); }
  if (b.t > 120) S.beam = null;
}

/* ── 적 공통 ──────────────────────────────── */
const go = (e, st) => { e.st = st; e.t = 0; };
const FOE = {
  soldier: { hp: 32, w: 12, h: 24, dust: 5 }, rifle: { hp: 22, w: 11, h: 24, dust: 6 }, shield: { hp: 46, w: 13, h: 25, dust: 9 },
  bomber: { hp: 20, w: 11, h: 24, dust: 6 }, mage: { hp: 40, w: 12, h: 26, dust: 10, fly: 1 }, brute: { hp: 120, w: 22, h: 40, dust: 20 },
  wolf: { hp: 20, w: 20, h: 14, dust: 4 }, crow: { hp: 8, w: 12, h: 9, dust: 2, fly: 1 },
  rider: { hp: 28, w: 24, h: 36, dust: 7 }, block: { hp: 1, w: 18, h: 18, dust: 0 },
};
function spawn(type, x, y, o = {}) {
  const d = FOE[type], e = { type, x, y: y ?? Math.min(groundY(x), 300), vx: 0, vy: 0, f: -1, st: 'idle', t: rnd(20) | 0, hp: d.hp, max: d.hp, w: d.w, h: d.h, fly: d.fly, dust: d.dust, hit: 0, spawn: 0, ph: rnd(6), mv: 0, seed: rnd(1000), on: true, cd: rnd(30, 80), ...o };
  S.ents.push(e); return e;
}
const hurtBoxes = e => (e.boxes ? e.boxes(e) : [bodyBox(e)]);
function hurtFoe(e, d, o) {
  if (e.dead) return false;
  if (!o.pure && e.guard && e.guard(e, o)) { Snd.sfx('block'); burst(o.x, o.y, 5, ['#fff', '#c5ccd2'], { v: 2 }); return false; }
  e.hp -= d; e.hit = 5; e.wake = true;
  Snd.sfx('hit'); burst(o.x, o.y, o.heavy ? 12 : 6, e.boss ? EMBERS : ['#e0562c', '#5a5566', '#ffb05a'], { vx: o.dir * 1.4 });
  if (!e.boss && !e.heavy) { e.vx = o.dir * (o.heavy ? 3.2 : 1.3); if (o.heavy && !e.fly) e.vy = -2; if (e.type !== 'brute' && (o.melee || e.st !== 'hit') && e.type !== 'rider' && e.type !== 'block') { if (e.st === 'wind' || e.st === 'aim' || o.heavy) go(e, 'stun'); } }
  if (e.floor !== undefined && e.hp <= e.floor) { e.hp = Math.max(1, e.floor); e.broken = true; return true; }
  if (e.hp <= 0) killFoe(e, o);
  return true;
}
function killFoe(e, o = {}) {
  e.dead = true; e.hp = 0;
  if (e.boss) { S.slow = 90; flash(1); shake(14); hitstop(10); Snd.sfx('boom'); S.shots = S.shots.filter(s => s.own === 'p'); S.zones.length = 0; S.ents.forEach(q => { if (q !== e && !q.dead) killFoe(q); }); return; }
  Snd.sfx('boom', 0.5); shake(3);
  burst(e.x, e.y - e.h / 2, 20, ['#2a2430', '#5a5566', '#e0562c', '#ffb05a'], { v: 3, vy: -1, l: 40, s: 4 });
  for (let i = 0; i < Math.ceil(e.dust / 2); i++) S.shots.push({ kind: 'dust', own: 'n', x: e.x + rnd(-6, 6), y: e.y - e.h / 2, vx: rnd(-1.6, 1.6), vy: rnd(-3, -1), r: 2, life: 600, v: 2, grav: 0.15 });
  if (rnd() < 0.08 && P.flask < P.maxFlask) S.shots.push({ kind: 'potion', own: 'n', x: e.x, y: e.y - 10, vx: 0, vy: -2, r: 4, life: 700, grav: 0.15 });
}
const attackers = () => S.ents.filter(e => !e.dead && !e.boss && ['wind', 'hit', 'aim', 'leap'].includes(e.st)).length;
const strike = (e, x0, x1, h, d, y = 0) => { const a = Math.min(e.x + x0 * e.f, e.x + x1 * e.f), b = { x: a, y: e.y - h - y, w: Math.abs(x1 - x0), h }; if (overlap(b, bodyBox(P))) return hurtPlayer(d, e.x); };
function shoot(e, x, y, a, v, o = {}) { S.shots.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, r: 3, dmg: 11, own: 'e', kind: 'ball', life: 200, parry: true, ...o }); }
function lob(x, y, tx, o = {}) { const T = o.T || 46, gr = 0.16; S.shots.push({ x, y, vx: (tx - x) / T, vy: (178 - y) / T - 0.5 * gr * T, r: 4, dmg: 14, own: 'e', kind: 'bomb', grav: gr, life: 300, parry: true, fall: 'blast', ...o }); }
function zone(o) { S.zones.push({ y: 180, w: 20, h: 40, warn: 30, live: 12, dmg: 14, kind: 'spike', t: 0, vx: 0, ...o }); }
const waves = (x, d = 13, v = 2.7) => { for (const s of [-1, 1]) zone({ kind: 'wave', x: x + s * 10, w: 14, h: 15, warn: 0, live: 80, vx: s * v, dmg: d }); };

const AI = {
  soldier(e, dx, ad) {
    if (e.st === 'idle') { e.f = Math.sign(dx) || 1; const want = ad > 24 ? 0.85 + (e.seed % 5) * 0.06 : 0; walk(e, want * e.f); if (ad < 30 && Math.abs(P.y - e.y) < 34 && --e.cd < 0 && attackers() < 2) go(e, 'wind'); else if (ad < 30) e.cd -= 0.5; }
    else if (e.st === 'wind') { walk(e, 0); if (e.t === 8) Snd.sfx('warn'); if (e.t > 25) { go(e, 'hit'); e.vx = e.f * 2.6; Snd.sfx('slash'); } }
    else if (e.st === 'hit') { e.vx *= 0.88; if (e.t < 7) strike(e, 0, 28, 26, 13); if (e.t > 12) { go(e, 'rest'); e.cd = rnd(26, 60); } }
    else if (e.t > 26) go(e, 'idle'); else e.vx *= 0.86;
  },
  rifle(e, dx, ad) {
    if (e.st === 'idle') { e.f = Math.sign(dx) || 1; walk(e, ad < 74 ? -e.f * 0.95 : ad > 190 ? e.f * 0.8 : 0); if (--e.cd < 0 && ad < 230 && attackers() < 3) go(e, 'aim'); }
    else if (e.st === 'aim') { walk(e, 0); if (e.t < 32) { e.f = Math.sign(dx) || 1; e.an = Math.atan2(P.y - 14 - (e.y - 16), dx); } if (e.t === 32) Snd.sfx('warn'); if (e.t > 46) { shoot(e, e.x + Math.cos(e.an) * 16, e.y - 16 + Math.sin(e.an) * 16, e.an, 3.7); Snd.sfx('eshot'); burst(e.x + e.f * 18, e.y - 16, 5, EMBERS); go(e, 'rest'); e.cd = rnd(50, 110); } }
    else { e.vx *= 0.86; if (e.t > 30) go(e, 'idle'); }
  },
  bomber(e, dx, ad) {
    if (e.st === 'idle') { e.f = Math.sign(dx) || 1; walk(e, ad < 80 ? -e.f : ad > 160 ? e.f * 0.9 : 0); if (--e.cd < 0 && ad < 210) go(e, 'aim'); }
    else if (e.st === 'aim') { walk(e, 0); if (e.t > 28) { lob(e.x, e.y - 24, P.x + P.vx * 14); Snd.sfx('roll'); go(e, 'rest'); e.cd = rnd(60, 110); } }
    else { e.vx *= 0.86; if (e.t > 24) go(e, 'idle'); }
  },
  shield(e, dx, ad) {
    if (e.st === 'idle') { if (e.t % 24 === 0 || !e.f) e.f = Math.sign(dx) || 1; walk(e, ad > 30 ? e.f * 0.6 : 0); if (ad < 38 && --e.cd < 0 && attackers() < 2) go(e, 'wind'); }
    else if (e.st === 'wind') { walk(e, 0); if (e.t === 10) Snd.sfx('warn'); if (e.t > 28) { go(e, 'hit'); e.vx = e.f * 3.2; Snd.sfx('slash'); } }
    else if (e.st === 'hit') { e.vx *= 0.9; if (e.t < 8) strike(e, 0, 38, 20, 15); if (e.t > 14) { go(e, 'rest'); e.cd = 50; } }
    else { e.vx *= 0.86; if (e.t > (e.st === 'stun' ? 55 : 40)) go(e, 'idle'); }
  },
  wolf(e, dx, ad) {
    if (e.st === 'idle') { const side = e.seed % 2 > 1 ? 1 : -1, far = P.x + side * 74; e.f = Math.sign(dx) || 1; const g = far - e.x; walk(e, ad > 100 ? e.f * 2.1 : Math.abs(g) > 10 ? Math.sign(g) * 1.5 : 0); if (--e.cd < 0 && ad < 100 && attackers() < 3) go(e, 'wind'); }
    else if (e.st === 'wind') { walk(e, 0); e.f = Math.sign(dx) || 1; if (e.t === 4) Snd.sfx('warn'); if (e.t > 22) { go(e, 'leap'); e.vx = e.f * clamp(ad / 20, 2.4, 4.4); e.vy = -3; } }
    else if (e.st === 'leap') { strike(e, -8, 14, 14, 11); if (e.on && e.t > 6) { go(e, 'rest'); e.cd = rnd(30, 80); } }
    else { e.vx *= 0.88; if (e.t > 28) go(e, 'idle'); }
  },
  crow(e, dx, ad) {
    if (e.st === 'idle') { e.f = Math.sign(dx) || 1; e.vx = lerp(e.vx, clamp(dx + Math.sin(e.t / 30 + e.seed) * 70, -60, 60) / 34, 0.05); e.vy = lerp(e.vy, (P.y - 78 + Math.sin(e.t / 17) * 12 - e.y) / 24, 0.08); if (--e.cd < 0 && ad < 110) go(e, 'aim'); }
    else if (e.st === 'aim') { e.vx *= 0.9; e.vy = -0.5; if (e.t === 2) Snd.sfx('warn'); if (e.t > 20) { const a = Math.atan2(P.y - 14 - e.y, dx); e.vx = Math.cos(a) * 4; e.vy = Math.sin(a) * 4; go(e, 'leap'); } }
    else if (e.st === 'leap') { if (overlap(bodyBox(e), bodyBox(P))) hurtPlayer(9, e.x); if (e.t > 26) { go(e, 'idle'); e.cd = rnd(60, 130); } }
    else if (e.t > 16) go(e, 'idle');
  },
  mage(e, dx, ad) {
    e.vy = Math.sin(S.t / 22 + e.seed) * 0.3 + (groundY(e.x) < 900 ? (groundY(e.x) - 12 - e.y) * 0.03 : 0); e.vx *= 0.9; e.f = Math.sign(dx) || 1;
    if (e.st === 'idle') { if (--e.cd < 0) go(e, ad < 60 || rnd() < 0.3 ? 'blink' : 'aim'); }
    else if (e.st === 'blink') { if (e.t === 1) { Snd.sfx('orb'); burst(e.x, e.y - 14, 16, ['#7fe0ff', '#4a2f5c']); } if (e.t === 16) { let x = P.x + (rnd() < 0.5 ? -1 : 1) * rnd(90, 140); if (S.lock) x = clamp(x, S.lock[0] + 14, S.lock[1] - 14); if (groundY(x) < 900) { e.x = x; e.y = groundY(x) - 12; } burst(e.x, e.y - 14, 16, ['#7fe0ff', '#fff']); go(e, 'aim'); } }
    else if (e.st === 'aim') { if (e.t === 6) Snd.sfx('warn'); if (e.t >= 34 && e.t % 9 === 7) { shoot(e, e.x + e.f * 14, e.y - 24, -Math.PI / 2 + rnd(-0.9, 0.9), 2, { kind: 'orb', home: 0.075, life: 190, dmg: 10, r: 4 }); Snd.sfx('orb'); } if (e.t > 60) { go(e, 'idle'); e.cd = rnd(70, 120); } }
    else if (e.t > 24) go(e, 'blink');
  },
  brute(e, dx, ad) {
    if (e.st === 'idle') { e.f = Math.sign(dx) || 1; walk(e, ad > 44 ? e.f * 0.62 : 0); if (--e.cd < 0 && ad < 64) go(e, 'wind'); }
    else if (e.st === 'wind') { walk(e, 0); if (e.t === 14) Snd.sfx('warn'); if (e.t > 40) { go(e, 'hit'); Snd.sfx('thud'); shake(8); waves(e.x + e.f * 34, 12); burst(e.x + e.f * 34, e.y - 3, 16, [THEMES[L.theme].ground[2], '#fff'], { vy: -1.6 }); } }
    else if (e.st === 'hit') { if (e.t < 5) strike(e, 0, 48, 44, 22); if (e.t > 46) { go(e, 'idle'); e.cd = rnd(40, 80); } }
    else if (e.t > 20) go(e, 'idle');
  },
  rider(e, dx, ad) {
    e.f = Math.sign(dx) || 1; e.x += S.sv;
    const side = e.seed % 2 > 1 ? 1 : -1;
    if (e.st === 'idle') { e.vx = lerp(e.vx, clamp((P.x + side * (58 + (e.seed % 40)) - e.x) / 26, -2.4, 2.4), 0.07); if (--e.cd < 0 && ad < 110 && attackers() < 2) go(e, 'wind'); }
    else if (e.st === 'wind') { e.vx *= 0.9; if (e.t === 6) Snd.sfx('warn'); if (e.t > 28) { go(e, 'hit'); e.vx = e.f * 4.6; Snd.sfx('slash'); } }
    else if (e.st === 'hit') { e.vx *= 0.96; if (e.t < 18) strike(e, 0, 34, 34, 13, 4); if (e.t > 24) { go(e, 'idle'); e.cd = rnd(60, 130); } }
    else if (e.t > 16) go(e, 'idle');
  },
  block(e) { if (overlap(bodyBox(e), { x: P.x - 9, y: P.y - 20, w: 18, h: 20 })) { hurtPlayer(12, e.x + 20); killFoe(e); } if (e.x < S.cam.x - 30) e.gone = true; },
};
function walk(e, v) {
  if (v && e.on && !S.ride && groundY(e.x + Math.sign(v) * 14) > 900) v = 0;
  e.vx = lerp(e.vx, v, 0.16);
}
const shieldGuard = (e, o) => { if (o.heavy) { go(e, 'stun'); return false; } return e.st === 'idle' && o.dir === -e.f; };

function updFoe(e) {
  e.t++; if (e.hit > 0) e.hit--;
  if (e.spawn > 0) { e.spawn--; if (e.spawn % 3 === 0) part({ x: e.x + rnd(-8, 8), y: e.y, vy: -rnd(0.5, 1.8), life: 22, col: pick(['#2a2430', '#ff7a36', '#5a5566']), size: 3 }); return; }
  if (e.boss) { e.think(e); return; }
  const dx = P.x - e.x, ad = Math.abs(dx);
  if (!e.wake) { if (ad < 215 && !S.cut && !(S.lock && (e.x < S.lock[0] || e.x > S.lock[1]))) e.wake = true; else return; }
  if (S.cut || P.dead) { if (!e.fly) { e.vx *= 0.8; physics(e); } if (e.type === 'rider') e.x += S.sv; return; }
  AI[e.type](e, dx, ad);
  if (e.type === 'shield') e.guard = shieldGuard;
  if (e.fly) { e.x += e.vx; e.y += e.vy; } else physics(e);
  if (S.lock) e.x = clamp(e.x, S.lock[0] + 6, S.lock[1] - 6);
  if (e.y > 280) { e.dead = true; }
  e.mv = lerp(e.mv, clamp(Math.abs(e.vx) / 1.2, 0, 1), 0.2); e.ph += Math.abs(e.vx) * 0.17 + (e.type === 'rider' ? 0.3 : 0);
}

/* ── 보스 ─────────────────────────────────── */
function boss(name, hp, o) { const e = { boss: true, name, hp, max: hp, vx: 0, vy: 0, f: -1, st: 'idle', t: 0, hit: 0, w: 20, h: 30, mv: 0, ph: 0, spawn: 0, wake: true, n: 0, ...o }; S.ents.push(e); S.boss = e; UI.bossBar(e); return e; }
const toward = (o, x, y, k) => { o.x = lerp(o.x, x, k); o.y = lerp(o.y, y, k); };
const next = (e, list) => { e.n++; const c = list.filter(q => q !== e.last); e.last = pick(c); go(e, e.last); };
const low = (e, k = 0.5) => e.hp < e.max * k;
const minions = () => S.ents.filter(q => !q.dead && !q.boss).length;

function fistSlam(e, F, home, r, d) {
  const t = e.t;
  if (t < 34) toward(F, clamp(P.x, S.lock[0] + 24, S.lock[1] - 20), 46, 0.15);
  else if (t === 34) Snd.sfx('warn');
  else if (t > 46 && !e.down) { F.y += 15; if (Math.abs(F.x - P.x) < r + 4 && P.y - 24 < F.y + r && P.y > F.y - r) hurtPlayer(d, F.x); if (F.y >= 180 - r * 0.9) { F.y = 180 - r * 0.9; e.down = t; Snd.sfx('thud'); Snd.sfx('boom'); shake(11); waves(F.x, 12); burst(F.x, 178, 26, ['#fff', THEMES[L.theme].ground[2], '#ff9a3c'], { vy: -2, v: 3.6 }); } }
  else if (e.down && t > e.down + (low(e) ? 40 : 54)) { e.down = 0; return true; }
  return false;
}
function thinkGiant(e) {
  const H1 = { x: e.x - 74, y: 128 }, H2 = { x: e.x + 58, y: 146 };
  e.hot = lerp(e.hot || 0, e.st === 'fire' ? 1 : 0, 0.05); if (e.st !== 'slam' && e.st !== 'sweep') toward(e.f1, H1.x, H1.y + Math.sin(S.t / 22) * 5, 0.08); toward(e.f2, H2.x, H2.y, 0.08);
  if (S.cut) return;
  if (e.st === 'idle' && e.t > (low(e) ? 26 : 48)) { next(e, ['slam', 'slam2', 'sweep', 'fire']); if (e.st === 'slam2') go(e, 'slam'); if (low(e, 0.6) && minions() < 1 && e.n % 3 === 0) for (const k of [30, 70]) spawn(low(e, 0.3) ? 'rifle' : 'soldier', S.lock[0] + k, 180, { spawn: 34, wake: true }); }
  if (e.st === 'slam' && fistSlam(e, e.f1, H1, 18, 20)) go(e, 'idle');
  if (e.st === 'sweep') {
    if (e.t < 40) toward(e.f1, e.x - 48, 162, 0.13); else { if (e.t === 41) Snd.sfx('roll'); e.f1.x -= 5.4; e.f1.y = 163; if (e.t % 2) burst(e.f1.x + 14, 178, 2, EMBERS, { vy: -1 }); if (Math.abs(e.f1.x - P.x) < 21 && P.y > 150) hurtPlayer(16, e.f1.x + 20); if (e.f1.x < S.lock[0] - 40) go(e, 'idle'); } if (e.t === 26) Snd.sfx('warn');
  }
  if (e.st === 'fire') { if (e.t === 6) Snd.sfx('roar', 0.7); if (e.t > 38 && e.t % 9 === 0) { lob(e.x - 14, 46, clamp(P.x + rnd(-80, 80), S.lock[0] + 10, e.x - 60), { kind: 'fire', fall: 'burn', T: 52, dmg: 12 }); Snd.sfx('eshot'); } if (e.t > (low(e) ? 110 : 84)) go(e, 'idle'); }
}
function thinkStag(e) {
  const dx = P.x - e.x, ad = Math.abs(dx); e.head = lerp(e.head || 0, ['paw', 'charge'].includes(e.st) ? 1 : 0, 0.12); e.rear = lerp(e.rear || 0, e.st === 'rear' ? 1 : 0, 0.16);
  if (S.cut) { e.vx = 0; e.mv *= 0.9; return; }
  if (e.st === 'idle') { e.f = Math.sign(dx) || 1; e.vx = lerp(e.vx, ad > 120 ? e.f * 1.1 : -e.f * 0.5, 0.06); if (e.t > (low(e) ? 34 : 58)) next(e, ['paw', 'rear', 'orbs', 'jump']); }
  if (e.st === 'paw') { e.vx = -e.f * 0.25; if (e.t === 4) Snd.sfx('roar', 1.3); if (e.t % 9 === 0) burst(e.x + e.f * 24, 178, 5, ['#93a596', '#d9cfae'], { vx: -e.f * 1.5, vy: -1 }); if (e.t > 42) go(e, 'charge'); }
  if (e.st === 'charge') { e.vx = e.f * 5.8; shake(2); if (e.t % 2) burst(e.x - e.f * 20, 178, 2, ['#93a596', '#5d7468'], { vy: -1 }); strike(e, -30, 54, 60, 19); const edge = e.f > 0 ? S.lock[1] - 46 : S.lock[0] + 46; if ((edge - e.x) * e.f <= 0) { e.vx = 0; Snd.sfx('thud'); shake(9); if (low(e) && !e.again) { e.again = 1; e.f = -e.f; go(e, 'paw'); e.t = 20; } else { e.again = 0; go(e, 'rest'); } } }
  if (e.st === 'rear') { e.vx *= 0.8; if (e.t === 6) Snd.sfx('warn'); if (e.t === 32) { Snd.sfx('thud'); shake(8); for (let i = 0; i < 7; i++) zone({ x: e.x + e.f * (44 + i * 30), w: 20, h: 40, warn: 18 + i * 6, live: 16, dmg: 14 }); if (low(e)) for (let i = 0; i < 3; i++) zone({ x: P.x + (i - 1) * 44, w: 20, h: 46, warn: 70, live: 16, dmg: 14 }); go(e, 'rest'); } }
  if (e.st === 'orbs') { e.vx *= 0.85; if (e.t > 20 && e.t % 9 === 0 && e.t < 78) { shoot(e, e.x + e.f * 34 + rnd(-14, 14), e.y - 116, -Math.PI / 2 + rnd(-1, 1), 2.2, { kind: 'orb', home: 0.06, life: 220, dmg: 10, r: 4 }); Snd.sfx('orb'); } if (e.t > 100) go(e, 'rest'); }
  if (e.st === 'jump') { if (e.t === 1) { e.vy = -9; Snd.sfx('jump'); } e.vx = 0; if (e.t < 70) { e.y -= 7; e.hide = e.y < -40; if (e.t > 20) e.x = lerp(e.x, P.x, 0.09); } else if (e.t === 70) { e.y = -60; e.hide = false; Snd.sfx('warn'); } else { e.y += 11; if (e.y >= 180) { e.y = 180; strike(e, -30, 34, 60, 20); waves(e.x, 13, 3); Snd.sfx('boom'); shake(13); burst(e.x, 176, 30, ['#93a596', '#d9cfae', '#fff'], { vy: -2, v: 4 }); go(e, 'rest'); } } }
  if (e.st === 'rest') { e.vx *= 0.8; if (e.t > (low(e) ? 40 : 56)) go(e, 'idle'); }
  if (e.st !== 'jump') { e.y = 180; e.x = clamp(e.x + e.vx, S.lock[0] + 40, S.lock[1] - 40); }
  e.mv = lerp(e.mv, clamp(Math.abs(e.vx) / 2, 0, 1), 0.2); e.ph += Math.abs(e.vx) * 0.07;
}
function thinkAirship(e) {
  if (S.cut) { e.x += S.sv; return; }
  const sx = e.st === 'bombs' ? P.x + Math.sin(e.t / 26) * 50 - S.cam.x : VW * 0.62 + Math.sin(S.t / 70) * VW * 0.14;
  e.rx = lerp(e.rx ?? VW + 160, sx, 0.03); e.x = S.cam.x + e.rx; e.y = 50 + Math.sin(S.t / 44) * 6;
  if (e.st === 'idle' && e.t > (low(e) ? 40 : 70)) next(e, ['bombs', 'volley', 'riders', 'blocks']);
  if (e.st === 'bombs') { if (e.t > 40 && e.t % (low(e) ? 15 : 21) === 0) { S.shots.push({ x: e.x - 8 + rnd(-30, 30), y: e.y + 56, vx: 0, vy: 1, r: 5, dmg: 15, own: 'e', kind: 'bomb', grav: 0.09, life: 200, parry: true, fall: 'blast' }); Snd.sfx('roll'); } if (e.t > 170) go(e, 'idle'); }
  if (e.st === 'volley') { if (e.t === 8) Snd.sfx('warn'); for (const [k, w] of [[-40, 34], [-8, 44], [24, 54], [-40, 84], [-8, 94], [24, 104]]) if (e.t === w && (w < 60 || low(e, 0.7))) { const x = e.x + k - 10, y = e.y + 54, a = Math.atan2(P.y - 26 - y, P.x - x); shoot(e, x, y, a, 3.1, { r: 4, dmg: 13 }); Snd.sfx('eshot'); burst(x, y, 7, EMBERS, { vx: S.sv }); } if (e.t > 124) go(e, 'idle'); }
  if (e.st === 'riders') { if (e.t === 2 && minions() < 2) for (const s of [0, 1]) spawn('rider', S.cam.x + (s ? VW + 30 : -30), 180, { seed: s ? 1.5 : 0.5, wake: true }); go(e, 'idle'); e.t = -30; }
  if (e.st === 'blocks') { if (e.t % 46 === 6) spawn('block', S.cam.x + VW + 40, 180, { wake: true, noAim: true }); if (e.t > 150) go(e, 'idle'); }
}
function thinkDragon(e) {
  const h = e.sp[0], c = (S.lock[0] + S.lock[1]) / 2, W = (S.lock[1] - S.lock[0]) / 2; let tx = h.x, ty = h.y, k = 0.05; e.flap = 1;
  if (S.cut || e.st === 'idle') { tx = c + Math.sin(S.t / 58) * W * 0.62; ty = 66 + Math.sin(S.t / 29) * 24; e.jaw = lerp(e.jaw || 0, S.cut ? 0.1 : 0.2, 0.1); if (!S.cut && e.t > (low(e, 0.6) ? 56 : 90)) next(e, ['breath', 'dive', 'ice', 'dive2']); if (e.st === 'dive2') go(e, 'dive'); }
  if (e.st === 'breath' && !S.cut) {
    if (e.t === 0) { e.side = P.x > c ? -1 : 1; Snd.sfx('roar', 0.8); }
    if (e.t < 56) { tx = c - e.side * W * 0.92; ty = 78; k = 0.07; e.jaw = e.t / 56; if (e.t > 34) part({ x: h.x + rnd(-20, 20), y: h.y + rnd(-14, 20), vx: 0, vy: 0, life: 12, col: '#bff0ff' }); }
    else { h.x += e.side * 3.1; tx = h.x; ty = 78; k = 0.1; e.jaw = 1; const by = 180; for (let i = 0; i < 5; i++) { const q = i / 5; part({ x: h.x + e.side * 10 + rnd(-4, 4) - q * e.side * 8, y: lerp(h.y + 10, by, q), vx: rnd(-0.6, 0.6), vy: 3, life: 12, size: 4 + q * 3, col: pick(['#eaffff', '#8fe0ff', '#4fa8e0']) }); } if (e.t % 4 === 0) { zone({ kind: 'frost', x: h.x + e.side * 2, w: 18, h: 12, warn: 0, live: 46, dmg: 11 }); Snd.sfx('ember'); } if (Math.abs(P.x - h.x) < 14 && P.y > h.y) hurtPlayer(16, h.x); if ((h.x - c) * e.side > W * 0.95) go(e, 'idle'); }
  }
  if (e.st === 'dive' && !S.cut) {
    if (e.t < 40) { tx = P.x + (h.x > P.x ? 1 : -1) * 90; ty = 34; k = 0.08; if (e.t === 24) Snd.sfx('warn'); e.jaw = 0.8; } else if (e.t === 40) { const a = Math.atan2(172 - h.y, P.x - h.x); e.dv = { x: Math.cos(a) * 7.4, y: Math.sin(a) * 7.4 }; Snd.sfx('roar', 1.4); } else if (!e.down) { h.x += e.dv.x; h.y += e.dv.y; tx = h.x; ty = h.y; if (Math.hypot(h.x - P.x, h.y - P.y + 12) < 24) hurtPlayer(18, h.x); if (h.y > 164) { h.y = 164; e.down = e.t; Snd.sfx('thud'); shake(10); burst(h.x, 176, 26, ['#fff', '#b9d2de'], { vy: -2, v: 3.5 }); if (low(e, 0.6)) waves(h.x, 12); } } else { tx = h.x; ty = 164; e.flap = 0.4; e.jaw = 0.3; if (e.t > e.down + 62) { e.down = 0; go(e, 'idle'); } }
  }
  if (e.st === 'ice' && !S.cut) { tx = c; ty = 50; e.jaw = 1; if (e.t === 10) { Snd.sfx('roar', 1); shake(6); } if (e.t > 26 && e.t % 10 === 0 && e.t < 100) { const x = e.t % 20 ? P.x + P.vx * 20 : rnd(S.lock[0] + 10, S.lock[1] - 10); zone({ kind: 'icicle', x, w: 14, h: 200, warn: 34, live: 5, dmg: 14 }); } if (e.t > 118) go(e, 'idle'); }
  const ox = h.x; toward(h, tx, ty, k); const dx = h.x - ox; if (Math.abs(dx) > 0.25 && !e.down) e.f = Math.sign(dx) || e.f; if (e.st === 'dive' && e.t < 40) e.f = P.x > h.x ? 1 : -1;
  e.ha = lerp(e.ha || 0, e.st === 'breath' && e.t > 40 ? 1 : e.st === 'dive' && e.t > 20 ? (e.down ? 0.1 : 0.8) : 0.15, 0.12);
  for (let i = 1; i < e.sp.length; i++) { const p = e.sp[i], q = e.sp[i - 1]; p.x -= e.f * 0.8; p.y += Math.sin(S.t / 16 - i * 0.6) * 0.7 + (i < 5 ? -0.8 : 0.1); const a = p.x - q.x, b = p.y - q.y, d = Math.hypot(a, b) || 1; p.x = q.x + (a / d) * 12; p.y = Math.min(172, q.y + (b / d) * 12); }
  e.x = h.x; e.y = h.y;
}
function thinkIan(e) {
  const dx = P.x - e.x, ad = Math.abs(dx), hot = low(e), sp = hot ? 0.8 : 1; e.ghost = hot;
  if (S.cut) { e.vx *= 0.8; physics(e); e.mv *= 0.8; return; }
  if (e.st === 'idle') { e.f = Math.sign(dx) || 1; walk(e, ad > 70 ? e.f * 1.5 : ad < 40 ? -e.f * 1.1 : 0); if (e.t > 36 * sp) next(e, ad > 90 ? ['dash', 'volley', 'plunge'] : ['combo', 'dash', 'parry', 'volley']); }
  if (e.st === 'dash') { if (e.t < 24 * sp) { e.vx *= 0.7; e.f = Math.sign(dx) || 1; if (e.t === 3) Snd.sfx('warn'); } else if (e.t < 24 * sp + 17) { e.vx = e.f * 7.4; strike(e, -8, 26, 26, 17); part({ x: e.x, y: e.y - 14, life: 12, size: 5, col: '#b8282c' }); } else { e.vx *= 0.7; if (e.t > 24 * sp + 40) go(e, 'idle'); else if (hot && e.t > 24 * sp + 24 && !e.again) { e.again = 1; go(e, 'dash'); e.t = 8; } if (e.t > 24 * sp + 38) e.again = 0; } }
  if (e.st === 'combo') { const c = e.t % 26; if (c < 14) { e.vx *= 0.8; e.f = Math.sign(dx) || 1; if (c === 2) Snd.sfx('warn'); } else { if (c === 14) { e.vx = e.f * 4; Snd.sfx('slash', 1); } e.vx *= 0.9; if (c < 20) strike(e, 0, 32, 28, 13); } if (e.t > (hot ? 104 : 78)) go(e, 'rest'); }
  if (e.st === 'volley') { if (e.t === 1) { e.vx = -e.f * 4; e.vy = -2.6; } e.vx *= 0.95; if ([24, 34, 44].includes(e.t) || (hot && [54, 64].includes(e.t))) { e.f = Math.sign(dx) || 1; const a = Math.atan2(P.y - 14 - (e.y - 17), dx); shoot(e, e.x + e.f * 14, e.y - 17, a, 4.2, { dmg: 11 }); Snd.sfx('eshot'); burst(e.x + e.f * 16, e.y - 17, 5, EMBERS); } if (e.t === 12) Snd.sfx('warn'); if (e.t > 78) go(e, 'idle'); }
  if (e.st === 'parry') { e.vx *= 0.7; e.f = Math.sign(dx) || 1; if (e.t > 46) go(e, 'idle'); }
  if (e.st === 'counter') { if (e.t === 5) { e.vx = e.f * 6; Snd.sfx('slash', 2); } if (e.t > 4 && e.t < 14) strike(e, -6, 34, 28, 16); e.vx *= 0.92; if (e.t > 30) go(e, 'rest'); }
  if (e.st === 'plunge') { if (e.t === 1) { e.vy = -7; Snd.sfx('jump'); } if (e.t < 26) e.vx = clamp(dx / 14, -5, 5); else if (e.t === 26) { e.vx = 0; Snd.sfx('warn'); } if (e.t > 26 && e.t < 38) { e.vy = 0; } if (e.t >= 38 && !e.on) e.vy = 7.5; if (e.t > 38 && e.on) { strike(e, -20, 20, 26, 18); waves(e.x, 12, 3.2); Snd.sfx('thud'); shake(7); go(e, 'rest'); } }
  if (e.st === 'rest') { e.vx *= 0.8; if (e.t > (hot ? 26 : 40)) go(e, 'idle'); }
  physics(e); e.x = clamp(e.x, S.lock[0] + 10, S.lock[1] - 10); e.mv = lerp(e.mv, e.on ? clamp(Math.abs(e.vx) / 1.6, 0, 1) : 0, 0.25); e.ph += Math.abs(e.vx) * 0.15;
}
const ianGuard = (e, o) => { if (e.st !== 'parry') return false; if (o.melee) { go(e, 'counter'); Snd.sfx('clang'); } return true; };
function thinkValok(e) {
  const dx = P.x - e.x, ad = Math.abs(dx), hot = low(e);
  if (S.cut) { e.vx *= 0.8; physics(e); e.mv *= 0.8; return; }
  if (e.st === 'idle') { e.f = Math.sign(dx) || 1; walk(e, ad > 56 ? e.f * 1.15 : 0); if (e.t > (hot ? 24 : 40)) next(e, ad > 110 ? ['pillars', 'orbs', 'charge'] : ['cleave', 'cleave2', 'pillars', 'charge']); if (e.st === 'cleave2') go(e, 'cleave'); }
  if (e.st === 'cleave') { const c = e.t % 48; if (c < 28) { e.vx *= 0.8; e.f = Math.sign(dx) || 1; if (c === 4) Snd.sfx('warn'); } else { if (c === 28) { e.vx = e.f * 4.4; Snd.sfx('slash', 0); } if (c === 33) { Snd.sfx('thud'); shake(6); zone({ kind: 'wave', x: e.x + e.f * 40, w: 14, h: 18, warn: 0, live: 80, vx: e.f * 3.3, dmg: 13 }); } if (c < 37) strike(e, -4, 46, 38, 19); e.vx *= 0.88; } if (e.t > (hot ? 95 : 47)) go(e, 'rest'); }
  if (e.st === 'charge') { if (e.t < 30) { e.vx *= 0.8; e.f = Math.sign(dx) || 1; if (e.t === 5) Snd.sfx('warn'); } else { e.vx = e.f * 5.4; strike(e, 0, 36, 34, 18); if (e.t > 58) go(e, 'rest'); } }
  if (e.st === 'pillars') { e.vx *= 0.8; if (e.t % 17 === 6 && e.t < (hot ? 120 : 86)) { zone({ kind: 'pillar', x: P.x + P.vx * 12, w: 22, h: 190, warn: 32, live: 14, dmg: 16 }); Snd.sfx('ember'); } if (e.t > (hot ? 140 : 110)) go(e, 'idle'); }
  if (e.st === 'orbs') { e.vx *= 0.8; if (e.t > 16 && e.t % 8 === 0 && e.t < 66) { shoot(e, e.x, e.y - 48, -Math.PI / 2 + rnd(-1.2, 1.2), 2.4, { kind: 'orb', home: 0.07, life: 200, dmg: 11, r: 4 }); Snd.sfx('orb'); } if (e.t > 90) go(e, 'idle'); }
  if (e.st === 'rest') { e.vx *= 0.8; if (e.t > (hot ? 30 : 46)) go(e, 'idle'); }
  physics(e); e.x = clamp(e.x, S.lock[0] + 12, S.lock[1] - 12); e.mv = lerp(e.mv, clamp(Math.abs(e.vx) / 1.4, 0, 1), 0.2); e.ph += Math.abs(e.vx) * 0.12;
}
function thinkGod(e) {
  const H = s => ({ x: e.x + s * 118, y: 126 + Math.sin(S.t / 25 + s) * 7 }), a = e.pick === 2 ? e.f2 : e.f1; e.hot = lerp(e.hot || 0, ['eyes', 'suns'].includes(e.st) ? 1 : 0, 0.06);
  for (const [F, s, n] of [[e.f1, -1, 1], [e.f2, 1, 2]]) if (!(e.st === 'slam' && e.pick === n) && e.st !== 'clap') toward(F, H(s).x, H(s).y, 0.08);
  if (S.cut) return;
  if (e.st === 'idle' && e.t > (low(e) ? 22 : 42)) { next(e, ['slam', 'clap', 'eyes', 'suns', 'slam3']); if (e.st === 'slam3') go(e, 'slam'); e.pick = P.x < e.x ? 1 : 2; e.down = 0; e.reps = low(e) ? 2 : 1; }
  if (e.st === 'slam' && fistSlam(e, a, 0, 21, 21)) { if (--e.reps > 0) { e.t = 4; } else go(e, 'idle'); }
  if (e.st === 'clap') { const q = 159; if (e.t < 46) { toward(e.f1, S.lock[0] + 14, q, 0.12); toward(e.f2, S.lock[1] - 14, q, 0.12); if (e.t === 30) Snd.sfx('warn'); } else { const v = 3.6; e.f1.x += v; e.f2.x -= v; for (const F of [e.f1, e.f2]) if (Math.abs(F.x - P.x) < 23 && P.y > 142) hurtPlayer(18, F.x); if (e.f1.x > e.f2.x - 40) { Snd.sfx('boom'); shake(12); burst((e.f1.x + e.f2.x) / 2, 160, 30, EMBERS, { v: 4 }); go(e, 'rest'); } } }
  if (e.st === 'eyes') { if (e.t === 4) Snd.sfx('roar', 0.55); const d = e.n % 2, N = 9, W = S.lock[1] - S.lock[0]; if (e.t > 30 && e.t % 8 === 0 && e.t <= 30 + N * 8) { const i = ((e.t - 30) / 8) | 0; zone({ kind: 'pillar', x: S.lock[0] + ((d ? N - i + 0.5 : i - 0.5) / N) * W, w: 24, h: 190, warn: 34, live: 12, dmg: 17 }); Snd.sfx('ember'); } if (e.t > 158) go(e, 'idle'); }
  if (e.st === 'suns') { if (e.t % 13 === 8 && e.t > 20 && e.t < 104) { lob(e.x + rnd(-50, 50), 8, clamp(P.x + rnd(-70, 70), S.lock[0] + 8, S.lock[1] - 8), { kind: 'sun', fall: 'burn', T: 62, dmg: 14, r: 6 }); Snd.sfx('orb'); } if (e.t > 128) go(e, 'idle'); }
  if (e.st === 'rest' && e.t > 46) go(e, 'idle');
}

/* ── 탄환과 위험 지대 ─────────────────────── */
function updShots() {
  for (const s of S.shots) {
    s.life--; if (s.grav) s.vy += s.grav;
    if (s.home && s.life > 30) { const a = Math.atan2(P.y - 14 - s.y, P.x - s.x); s.vx = lerp(s.vx, Math.cos(a) * 2.5, s.home); s.vy = lerp(s.vy, Math.sin(a) * 2.5, s.home); }
    s.x += s.vx + (s.own === 'n' ? S.sv * 0.9 : S.sv); s.y += s.vy;
    const g = groundY(s.x), b = { x: s.x - s.r, y: s.y - s.r, w: s.r * 2, h: s.r * 2 };
    if (s.own === 'n') {
      const d = Math.hypot(P.x - s.x, P.y - 12 - s.y); if (s.y > g - 3) { s.y = g - 3; s.vy = 0; s.vx *= 0.8; }
      if (s.life < 570 && d < 70) { s.x += (P.x - s.x) * 0.16; s.y += (P.y - 12 - s.y) * 0.16; if (d < 10) { s.life = 0; if (s.kind === 'dust') { run().dust += s.v; Snd.sfx('dust'); } else { P.flask = Math.min(P.maxFlask, P.flask + 1); Snd.sfx('ok'); } } }
      continue;
    }
    if (s.own === 'p') {
      for (const e of S.ents) { if (e.dead || e.spawn > 0) continue; let hit = false; for (const h of hurtBoxes(e)) if (overlap(b, h)) { hit = true; hurtFoe(e, s.dmg * (h.k ?? 1), { dir: Math.sign(s.vx) || 1, x: s.x, y: s.y, heavy: s.back }); break; } if (hit) { s.life = 0; break; } }
      if (s.life % 2 === 0) part({ x: s.x, y: s.y, life: 9, col: s.back ? '#9fe0ff' : '#ff9a3c', size: 2 });
    } else if (overlap(b, { x: P.x - 4, y: P.y - (S.ride ? 38 : 22), w: 8, h: S.ride ? 36 : 20 }) && P.roll <= 4 && hurtPlayer(s.dmg, s.x - s.vx * 4)) s.life = s.fall ? 1 : 0;
    if (s.y >= g || (s.life <= 1 && s.fall)) {
      if (s.fall === 'blast') { zone({ kind: 'blast', x: s.x, y: Math.min(s.y + 14, g), w: 46, h: 40, warn: 0, live: 7, dmg: s.dmg }); Snd.sfx('boom'); shake(6); burst(s.x, s.y, 20, EMBERS, { v: 3.4 }); }
      if (s.fall === 'burn') { zone({ kind: 'burn', x: s.x, y: g, w: 22, h: 15, warn: 0, live: 80, dmg: 9 }); Snd.sfx('ember'); burst(s.x, g, 8, EMBERS, { vy: -1 }); }
      if (s.own !== 'n') burst(s.x, Math.min(s.y, g), 3, '#c8b8a0'); s.life = 0;
    }
    if (s.x < S.cam.x - 90 || s.x > S.cam.x + VW + 90 || s.y < -170) s.life = Math.min(s.life, s.own === 'p' ? 0 : s.life);
  }
  S.shots = S.shots.filter(s => s.life > 0);
  for (const z of S.zones) {
    z.t++; z.x += z.vx; if (z.kind === 'wave' && groundY(z.x) > 900) z.t = 1e9;
    if (z.t === z.warn + 1) { if (z.kind === 'spike') Snd.sfx('hit'); if (z.kind === 'pillar') { Snd.sfx('eshot'); shake(3); } if (z.kind === 'icicle') { Snd.sfx('clang'); burst(z.x, 176, 9, ['#fff', '#b9e8ff'], { vy: -1 }); } }
    if (z.t > z.warn && z.t <= z.warn + z.live && overlap({ x: z.x - z.w / 2, y: z.y - z.h, w: z.w, h: z.h }, { x: P.x - 4, y: P.y - 22, w: 8, h: 22 })) hurtPlayer(z.dmg, z.x - z.vx * 4);
  }
  S.zones = S.zones.filter(z => z.t <= z.warn + z.live + 6);
}

/* ── 한 프레임 ─────────────────────────────── */
function tickWorld() {
  S.t++;
  if (S.ride) S.base += S.sv;
  if (S.beam) updBeam();
  if (L.tick) L.tick();
  if (S.beam && S.beam.t < 42) { updParts(); camera(); return; }
  updPlayer();
  for (const e of S.ents) if (!e.dead) updFoe(e);
  S.ents = S.ents.filter(e => !e.gone && (!e.dead || (e.boss && e.keep)));
  updShots(); updParts();
  for (const n of S.npcs) {
    const goal = n.follow ? P.x - P.f * n.follow : n.to; n.t = (n.t || 0) + 1;
    if (goal !== undefined && Math.abs(goal - n.x) > (n.follow ? 14 : 2)) { const v = Math.sign(goal - n.x) * Math.min(n.follow ? 1.8 : 1.15, Math.abs(goal - n.x)); n.x += v; n.f = Math.sign(v); n.ph = (n.ph || 0) + 0.2; n.mv = lerp(n.mv || 0, 1, 0.2); } else n.mv = lerp(n.mv || 0, 0, 0.2);
    if (n.follow) { const g = groundY(n.x); n.y = lerp(n.y, g < 900 ? g : P.y, 0.2); if (Math.abs(n.x - P.x) > VW * 0.7) n.x = P.x - P.f * 40; }
  }
  if (!P.dead) { const r = shoulder(); moveScarf(P.scarf, P.neck ? P.neck[0] : r.x, P.neck ? P.neck[1] : r.y, P.f, Math.abs(S.wind) * 3 + (S.ride ? 1.4 : 0.15), S.t); }
  if (S.ride) for (const p of P.scarf) p.x += S.sv * 0.72;
  camera();
}
function updParts() {
  for (const p of S.parts) { p.x += p.vx; p.y += p.vy; p.vy += p.g; p.vx *= p.drag; p.vy *= p.drag; p.life--; }
  S.parts = S.parts.filter(p => p.life > 0);
}
function camera(snap) {
  if (S.ride) { S.cam.x = S.base; }
  else if (!S.free) {
    let tx = P.x - VW / 2 + P.f * 22; if (S.boss && !S.boss.dead && S.lock) tx = lerp(P.x, S.boss.camX ?? S.boss.x, 0.34) - VW / 2;
    if (S.look !== undefined) tx = S.look - VW / 2;
    let lo = 0, hi = L.len - VW; if (S.lock && S.look === undefined) { lo = S.lock[0]; hi = S.lock[1] - VW; if (hi < lo) lo = hi = (S.lock[0] + S.lock[1] - VW) / 2; }
    tx = clamp(tx, lo, Math.max(lo, hi)); S.cam.x = snap ? tx : lerp(S.cam.x, tx, 0.08);
  }
  const cy = UI.tall ? 0 : S.cut && UI.talking ? 40 : S.mode === 'play' && inputKind === 'touch' ? 30 : 0; S.cam.y = lerp(S.cam.y, cy, 0.1);
  /* 대화와 야영지에서는 인물 쪽으로 천천히 당긴다 */
  let z = 1, mid = VW / 2;
  if (!S.ride && !S.boss && (S.mode === 'camp' || (S.mode === 'play' && S.cut && (UI.talking || S.zT > 1.02)))) {
    const xs = [...(S.noHero ? [] : [P.x]), ...S.npcs.filter(n => !n.hide && !n.draw && n.k).map(n => n.x), ...S.ents.filter(e => !e.dead && !e.hide).map(e => e.x)].map(x => x - S.cam.x).filter(x => x > -4 && x < VW + 4);
    if (xs.length) { const a = Math.min(...xs), b = Math.max(...xs); mid = (a + b) / 2; z = clamp((VW * (S.mode === 'camp' && !UI.tall ? 0.46 : 0.8)) / (b - a + 44), 1, S.mode === 'camp' ? 1.9 : 1.6); }
  }
  S.zT = z; S.z = snap && z === 1 ? 1 : lerp(S.z || 1, z, 0.045); if (z > 1) S.zm = lerp(S.zm ?? mid, mid, 0.06); if (S.z < 1.002) { S.z = 1; S.zm = undefined; }
}
/* 당겨진 카메라의 변환: [배율, x 이동, y 이동]. 땅의 화면 높이는 그대로 둔다 */
function lens() {
  const Z = S.z || 1; if (Z === 1) return [1, 0, 0]; const m = S.zm ?? VW / 2, k = clamp((Z - 1) / 0.3, 0, 1), at = S.mode === 'camp' && !UI.tall ? VW * 0.74 : VW / 2;
  const c = clamp(lerp(m, at, k), VW - (VW - m) * Z, m * Z), yg = VH - GH - S.cam.y + 180; return [Z, c - m * Z, yg * (1 - Z)];
}

/* ── 그리기 ───────────────────────────────── */
let actG = null, tintG = null;
function drawFoe(g, e) {
  const t = S.t;
  if (e.hide) return;
  if (e.hit > 2 && !(e.boss && S.t % 2)) FLASH = '#ffffff';
  if (e.boss) e.draw(g, e, t);
  else if (e.spawn > 0) { FLASH = '#1a1218'; g.save(); g.beginPath(); g.rect(e.x - 40, e.y - 60 * (1 - e.spawn / 34), 80, 90); g.clip(); drawFoeBody(g, e, t); g.restore(); }
  else drawFoeBody(g, e, t);
  FLASH = null;
  if (!e.boss && e.hp < e.max && e.spawn <= 0) { const w = Math.min(30, e.w + 8); pill(g, e.x - w / 2 - 0.6, e.y - e.h - 11.6, w + 1.2, 3.2, '#120a12'); pill(g, e.x - w / 2, e.y - e.h - 11, w * (e.hp / e.max), 2, '#ff6a3c'); }
}
function drawFoeBody(g, e, t) {
  if (e.type === 'wolf') { beast(g, { x: e.x, y: e.y, f: e.f, ph: e.ph, mv: e.st === 'leap' ? 1 : e.mv, t, head: e.st === 'wind' ? 0.5 : 0, s: 1.05 }, FOE_LOOK.wolf); return; }
  if (e.type === 'crow') { crow(g, { x: e.x, y: e.y - 4, f: e.f, t: e.st === 'leap' ? 9 : t + e.seed }); return; }
  if (e.type === 'block') { thing(g, 'block', e.x, e.y); return; }
  if (e.type === 'rider') { const b = beast(g, { x: e.x, y: e.y, f: 1, s: 1.15, ph: e.ph, mv: 1, t }, FOE_LOOK.dhorse), w = e.st === 'wind', h = e.st === 'hit'; human(g, { x: b.back[0], y: b.back[1] + 8, f: e.f, t, arm: w ? -0.6 : h ? 0.1 : 0.2, wa: w ? 0.3 : h ? 0.05 : -0.9 }, { ...FOE_LOOK.soldier, wep: 'spear' }); return; }
  const w = e.st === 'wind', h = e.st === 'hit', a = e.st === 'aim', o = { x: e.x, y: e.y, f: e.f, t: t + e.seed, ph: e.ph, mv: e.mv, air: !e.on && !e.fly, arm: 0.7, wa: -0.35 };
  if (e.st === 'stun') { o.lean = -0.5; o.arm = -1; o.wa = -1.6; }
  if (e.type === 'soldier' || e.type === 'shield') { if (w) { o.arm = -2.1; o.wa = -2.5; o.lean = -0.4; } if (h) { o.arm = 0.3; o.wa = 0.35; o.lean = 0.6; } }
  if (e.type === 'shield') { o.arm2 = 0.15; if (w) { o.arm = 0.3; o.wa = 0; o.lean = -0.5; } if (h) { o.arm = 0; o.wa = 0; } else if (!w) o.wa = -0.8; }
  if (e.type === 'rifle') { o.arm = 0.3; o.wa = 0.6; o.arm2 = 0.5; if (a) { const q = Math.atan2(Math.sin(e.an ?? 0), Math.abs(Math.cos(e.an ?? 0))); o.arm = q; o.wa = q; o.arm2 = q + 0.2; } }
  if (e.type === 'bomber') { o.arm = a ? -2.3 : 0.5; }
  if (e.type === 'mage') { o.arm = a ? -0.9 : 0.4; o.wa = a ? -1.2 : -1.4; }
  if (e.type === 'brute') { o.s = 1.7; o.arm = w ? -2 : h ? 0.7 : -0.4; o.wa = w ? -2.4 : h ? 0.7 : -1.2; o.lean = w ? -0.5 : h ? 0.8 : 0.1; }
  human(g, o, FOE_LOOK[e.type]);
  if (e.type === 'rifle' && a) { const c = Math.cos(e.an), q = Math.sin(e.an), lock = e.t >= 32, x0 = e.x + c * 26, y0 = e.y - 16 + q * 26; g.save(); g.globalAlpha = lock ? 0.95 : 0.5; g.strokeStyle = lock ? '#ff5a30' : '#d83a2c'; g.lineWidth = lock ? 1.3 : 0.6; if (!lock) { g.setLineDash([5, 4]); g.lineDashOffset = -t * 0.5; } g.beginPath(); g.moveTo(x0, y0); g.lineTo(e.x + c * 320, e.y - 16 + q * 320); g.stroke(); g.restore(); if (lock) glow(g, x0, y0, 14, '#ff5a30', 1); }
}
function drawPlayer(g) {
  if (P.dead > 40) { human(g, { x: P.x, y: P.y + 4, f: P.f, cr: 1.9, lean: 1.4, arm: 1.4, wa: 1.2, wep: S.gun ? 'gun' : 'sword' }, FOE_LOOK.hero); return; }
  if (P.inv > 0 && P.roll <= 0 && !S.beam && (S.t >> 2) % 2 && !S.cut) return;
  let { x, y } = P; const t = S.t, o = { x, y, f: P.f, t, ph: P.ph, mv: P.mv, air: !P.on, arm: 0.75, wa: -0.25, wep: 'sword' };
  if (S.ride) { const b = beast(g, { x, y, f: 1, s: 1.15, ph: t * 0.34, mv: 1, t, rear: P.on ? 0 : 0.35 }, FOE_LOOK.horse); o.x = b.back[0]; o.y = b.back[1] + 8; o.mv = 0; o.air = false; }
  if (P.roll > 0 && !S.ride) { const q = ((19 - P.roll) / 19) * TAU; g.save(); g.translate(x, y - 9); g.scale(P.rf, 1); g.rotate(q); const r = human(g, { x: 0, y: 8.5, f: 1, cr: 1.35, lean: 0.75, arm: 0.9, arm2: 1.1, wep: 'none' }, FOE_LOOK.hero); g.restore(); P.neck = [x - P.rf * 4, y - 13]; drawScarf(g, P.scarf); return r; }
  let arc = null;
  if (P.atk) {
    const a = P.atk, w = SWING[a.n], q = clamp((a.t - w.a + 2) / (w.b - w.a + 1), 0, 1), pr = a.t < w.a;
    if (a.n === 0) { o.arm = pr ? -2.2 : lerp(-2, 0.9, q); o.wa = pr ? -2.6 : lerp(-2.4, 1.1, q); arc = [-2, 0.8]; }
    if (a.n === 1) { o.arm = pr ? 1.4 : lerp(1.3, -1.4, q); o.wa = pr ? 1.7 : lerp(1.6, -1.9, q); arc = [1.1, -1.5]; }
    if (a.n === 2) { o.arm = pr ? -2.8 : lerp(-2.7, 1.2, q); o.wa = pr ? -3.1 : lerp(-3, 1.4, q); o.lean = pr ? -0.6 : 0.9; arc = [-2.6, 1.2]; }
    o.lean = o.lean ?? 0.4;
    if (a.t >= w.a && a.t < w.b + 5) { const k = clamp((a.t - w.a) / 4, 0, 1), fade = clamp((a.t - w.b) / 5, 0, 1); arc = [lerp(arc[0], arc[1], fade), lerp(arc[0], arc[1], k)]; } else arc = null;
  } else if (P.gunT > 0) { o.wep = 'gun'; o.arm = P.ang; o.wa = P.ang; o.arm2 = P.ang + 0.25; }
  else if (P.hurt > 6) { o.lean = -0.8; o.arm = -1; }
  if (S.pose) Object.assign(o, S.pose);
  if (P.heal > 0) o.arm2 = -0.9;
  const r = human(g, o, FOE_LOOK.hero); P.neck = r.neck; drawScarf(g, P.scarf);
  if (arc) { const cy = o.y - 15, R = P.atk.n === 2 ? 36 : 29, m = a => (P.f > 0 ? a : Math.PI - a); crescent(g, o.x, cy, R, m(arc[0]), m(arc[1]), P.atk.n === 2 ? 11 : 8, S.gun ? '#ffb45e' : '#c8dcf0'); crescent(g, o.x, cy, R, m(lerp(arc[0], arc[1], 0.35)), m(arc[1]), P.atk.n === 2 ? 7 : 5, '#ffffff'); }
}
function drawShot(g, s) {
  const { x, y } = s;
  if (s.kind === 'lead') { limb(g, x - s.vx * 3, y - s.vy * 3, x, y, 0.3, '#ff7a24', 1.8); limb(g, x - s.vx, y - s.vy, x, y, 0.4, '#fff2cc', 1.6); }
  else if (s.kind === 'ball') { ell(g, x, y, 3.8, 3.8, s.own === 'p' ? '#4fc0ff' : '#ff4a2a'); ell(g, x, y, 2, 2, '#fff2d8'); }
  else if (s.kind === 'orb') { ell(g, x, y, 5, 5, '#2f7fae'); ell(g, x, y, 3.4, 3.4, '#8fe8ff'); ell(g, x - 1, y - 1, 1.3, 1.3, '#ffffff'); }
  else if (s.kind === 'bomb') weapon(g, ARM_ROW.bomb, x - 1.2, y + 1.6, 0, 1, 1.5);
  else if (s.kind === 'fire') flame(g, x, y + 4, 10, S.t);
  else if (s.kind === 'sun') { ell(g, x, y, 8, 8, '#ff5a30'); ell(g, x, y, 7, 7, '#ffb060'); ell(g, x, y, 6.2, 6.2, '#080205'); }
  else if (s.kind === 'dust') { glow(g, x, y, 6, '#ffb45e', 0.7); poly(g, [x, y - 2.2, x + 1.5, y, x, y + 2.2, x - 1.5, y], '#fff2d0'); }
  else if (s.kind === 'potion') { glow(g, x, y - 4, 13, '#ff4a4a', 0.5); thing(g, 'potion', x, y + 4, undefined, 0.95); }
}
/* 가운데가 밝고 가장자리로 사라지는 세로 빛기둥 */
function shaft(g, x, w, y0, y1, a, stops) { const G = g.createLinearGradient(x - w / 2, 0, x + w / 2, 0); stops.forEach(([p, c]) => { G.addColorStop(p, c); G.addColorStop(1 - p, c); }); g.save(); g.globalAlpha = a; g.globalCompositeOperation = 'lighter'; g.fillStyle = G; g.fillRect(x - w / 2, y0, w, y1 - y0); g.restore(); }
/* 땅에서 솟는 뾰족한 조각: 밝은 면과 어두운 면이 있다 */
function shard(g, x, y, tx, ty, w, lit, dark) { poly(g, [x - w, y + 1, tx, ty, x + w * 0.25, y + 1], lit); poly(g, [x + w * 0.2, y + 1, tx, ty, x + w, y + 1], dark); }
function drawZone(g, z) {
  const on = z.t > z.warn, q = on ? clamp((z.t - z.warn) / 4, 0, 1) * clamp((z.warn + z.live + 6 - z.t) / 6, 0, 1) : 0, p = z.t / z.warn, { x, y, w } = z;
  const mark = c => { g.save(); g.globalAlpha = 0.85; ell(g, x, y, (w / 2) * Math.max(0.1, p), 1.4, c); g.restore(); glow(g, x, y, w * 0.8, c, 0.35 + p * 0.5); };
  if (z.kind === 'spike') { if (!on) mark('#ff6a30'); else for (let i = 0; i < 4; i++) { const a = x - w / 2 + (i + 0.5) * w / 4, h = z.h * q * (0.7 + 0.4 * hash(i + x)); shard(g, a, y, a + (i - 1.5) * 3, y - h, 5, '#8f8f84', '#3a3c3e'); } }
  if (z.kind === 'wave') { const d = Math.sign(z.vx), c = THEMES[L.theme].ground[2]; for (let i = 3; i >= 0; i--) { const h = z.h * (1 - i * 0.2) * (0.8 + 0.2 * Math.sin(z.t + i)), b = x - d * i * 6; soft(g, [b - d * 7, y, b - d * 2, y - h * 0.5, b + d * 5, y - h * 1.15, b + d * 6, y - h * 0.4, b + d * 6, y + 1], i ? c : '#fff2d8'); } glow(g, x, y - z.h * 0.4, z.h * 1.3, c, 0.6); }
  if (z.kind === 'pillar') { if (!on) { mark('#ff4a24'); shaft(g, x, Math.max(2, w * p), -130, y, 0.4, [[0, '#ff3a2400'], [0.5, '#ff3a24']]); } else { shaft(g, x, w * 1.7 * q, -130, y, 1, [[0, '#ff3a1000'], [0.2, '#a82a0c'], [0.36, '#ff7a2c'], [0.5, '#ffffff']]); glow(g, x, y - 6, w * 2.2, '#ff7a30', q); } }
  if (z.kind === 'icicle') { if (!on) { mark('#9fe0ff'); shaft(g, x, 3, -130, y, 0.5, [[0, '#9fe0ff00'], [0.5, '#bfeaff']]); } const yy = on ? y : lerp(-60, y, clamp((p - 0.7) / 0.3, 0, 1)); if (p > 0.7) { poly(g, [x - 6, yy - 36, x, yy - 38, x, yy], '#f2fcff'); poly(g, [x, yy - 38, x + 6, yy - 35, x, yy], '#7fb8d8'); glow(g, x, yy - 14, 22, '#8fdcff', 0.5); } }
  if (z.kind === 'burn') flame(g, x, y, 15 * clamp((z.live - z.t) / 14, 0.2, 1), z.t + x);
  if (z.kind === 'frost') { const h = 13 * clamp((z.live - z.t) / 14, 0.1, 1); for (const a of [-6, 6, 0]) shard(g, x + a, y, x + a * 1.2, y - h * (a ? 0.75 : 1), 3, '#e8fbff', '#7fc0de'); glow(g, x, y - 4, 14, '#8fe0ff', 0.4); }
  if (z.kind === 'blast') { const k = z.t / z.live, r = k * 28; glow(g, x, y - 14, 70, '#ff8a3a', 1 - k * 0.6); g.save(); g.globalAlpha = 1 - k * k; for (const [m, c] of [[1, '#c8421a'], [0.78, '#ff8a30'], [0.52, '#ffd98a'], [0.28, '#ffffff']]) { const v = []; for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU, R = r * m * (0.86 + 0.28 * hash(i * 3 + Math.floor(x))); v.push(x + Math.cos(a) * R, y - 14 + Math.sin(a) * R * 0.9); } soft(g, v, c); } g.restore(); }
}
const mote = (g, x, y, r, c, a = 1) => { g.globalAlpha = a; g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); };
const AMB = {
  ember: { n: 34, f: (g, i, t) => { const y = mod(hash(i) * 370 - t * (0.4 + hash(i + 1) * 0.7), 370) - 124, x = mod(hash(i + 7) * 700 + Math.sin(t / 40 + i) * 14 - S.cam.x * (0.5 + hash(i + 3)), VW + 20) - 10; const r = 0.4 + hash(i + 5) * 0.8, k = 0.6 + 0.4 * Math.sin(t / 7 + i * 3); if (i % 4 === 0) glow(g, x, y, r * 7, '#ff8a3a', 0.7 * k); mote(g, x, y, r, i % 2 ? '#ffb45e' : '#ff7a34', k); } },
  ash: { n: 40, f: (g, i, t) => { const y = mod(hash(i) * 370 + t * (0.25 + hash(i + 1) * 0.3), 370) - 124, x = mod(hash(i + 7) * 700 + Math.sin(t / 50 + i) * 22 - S.cam.x * (0.5 + hash(i + 3)), VW + 20) - 10; mote(g, x, y, 0.4 + hash(i + 5) * 0.8, i % 3 ? '#eef0dc' : '#5d6f6a', 0.7); } },
  dust: { n: 30, f: (g, i, t) => { const y = mod(hash(i) * 200 + Math.sin(t / 30 + i) * 8, 200), x = mod(hash(i + 7) * 900 - t * 3 * (0.6 + hash(i)) - S.cam.x * 0.4, VW + 20) - 10; g.globalAlpha = 0.45; limb(g, x, y, x + 8 + hash(i) * 14, y, 0.2, i % 2 ? '#ffe0a8' : '#f0a068', 1); } },
  snow: { n: 90, f: (g, i, t) => { const k = 0.5 + hash(i + 2), y = mod(hash(i) * 370 + t * k * 0.9, 370) - 124, x = mod(hash(i + 7) * 900 - t * k * (0.8 - S.wind * 22) - S.cam.x * k, VW + 20) - 10; mote(g, x, y, k > 1.35 ? 1.9 : 0.35 + k * 0.6, '#ffffff', k > 1.35 ? 0.35 : 0.85); } },
  spark: { n: 14, f: (g, i, t) => { const q = mod(hash(i) + t * 0.006 * (0.6 + hash(i + 1)), 1), [Z, zx] = lens(), x = ((S.fireX ?? VW / 2) - S.cam.x) * Z + zx + Math.sin(q * 7 + i) * 18 * q, y = 170 - S.cam.y - q * 130; if (q < 0.9) mote(g, x, y, 0.8 * (1 - q * 0.6), q < 0.4 ? '#ffe2a0' : '#ff8a3c', 1 - q); } },
  petal: { n: 34, f: (g, i, t) => { const y = mod(hash(i) * 370 + t * 0.35, 370) - 124, x = mod(hash(i + 7) * 700 - t * 0.6 + Math.sin(t / 26 + i) * 16 - S.cam.x * 0.5, VW + 20) - 10; g.globalAlpha = 0.9; g.fillStyle = i % 2 ? '#fff4f4' : '#f7b8c8'; g.beginPath(); g.ellipse(x, y, 1.7, 0.4 + 0.9 * Math.abs(Math.sin(t / 15 + i)), t / 30 + i, 0, TAU); g.fill(); } },
};
function drawWorld(g) {
  const oy = VH - GH, cam = S.cam, t = S.t, th = L.theme, T = getTheme(th);
  const sx = S.shake > 0.3 ? rnd(-S.shake, S.shake) * 0.6 : 0, sy = S.shake > 0.3 ? rnd(-S.shake, S.shake) * 0.5 : 0;
  g.save(); g.translate(sx, sy);
  const [Z, zx, zy] = lens(); g.save(); g.translate(zx, zy); g.scale(Z, Z);
  drawBack(g, th, cam, t);
  g.save(); g.translate(-cam.x, oy - cam.y);
  for (const e of S.ents) if (e.boss && e.behind && !e.hide) { if (e.hit > 2 && t % 2) FLASH = '#fff'; e.draw(g, e, t); FLASH = null; }
  for (const p of L.props) if (p[1] > cam.x - 100 && p[1] < cam.x + VW + 100) { if (p[2] === undefined) p[2] = Math.min(groundY(p[1]), 180); drawProp(g, p, t, th); }
  drawGround(g, th, L.ground, L.plats, cam);
  g.restore(); g.restore();

  /* 인물은 따로 그려 장면의 빛을 입히고, 배경에서 떠 보이게 옅은 그림자를 두른다 */
  if (!actG || actG.canvas.width !== Math.round(VW * RES) || actG.canvas.height !== Math.round(VH * RES)) { actG = mkCanvas(VW, VH, RES); tintG = mkCanvas(VW, VH, 0.75); }
  const a = actG; a.setTransform(RES, 0, 0, RES, 0, 0); a.clearRect(0, 0, VW, VH); a.translate(zx, zy); a.scale(Z, Z); a.translate(-cam.x, oy - cam.y);
  for (const n of S.npcs) if (!n.hide) { if (n.draw) n.draw(a, n, t); else { let { x, y } = n; if (n.horse) { const b = beast(a, { x, y, f: 1, s: 1.15, ph: t * 0.33 + x * 0.02, mv: n.still ? 0 : 1, t }, FOE_LOOK.horse); x = b.back[0]; y = b.back[1] + 8; } if (n.sil) FLASH = n.sil; human(a, { arm: 0.7, wa: -0.3, ...n.pose, x, y, f: n.f || 1, ph: n.ph || 0, mv: n.horse ? 0 : n.mv || 0, t: t + (n.seed || 0), s: n.s || 1 }, FOE_LOOK[n.k]); FLASH = null; } }
  for (const e of S.ents) if (!e.dead && !(e.boss && e.behind)) drawFoe(a, e);
  if (!S.noHero) drawPlayer(a);
  a.setTransform(RES, 0, 0, RES, 0, 0); a.globalCompositeOperation = 'source-atop'; const L2 = a.createLinearGradient(0, 0, 0, VH); L2.addColorStop(0, T.haze + '26'); L2.addColorStop(0.7, T.haze + '10'); L2.addColorStop(1, T.ground[1] + '66'); a.fillStyle = L2; a.fillRect(0, 0, VW, VH); a.globalCompositeOperation = 'source-over';
  tintG.globalCompositeOperation = 'source-over'; tintG.clearRect(0, 0, VW, VH); tintG.drawImage(a.canvas, 0, 0, VW, VH); tintG.globalCompositeOperation = 'source-in'; tintG.fillStyle = mix(T.ground[1], '#000000', 0.4); tintG.fillRect(0, 0, VW, VH);
  g.save(); g.globalAlpha *= 0.42; for (const [x, y] of [[1.1, 0.4], [-1.1, 0.4], [0, 1.4], [0, -0.9]]) g.drawImage(tintG.canvas, x, y, VW, VH); g.restore();
  g.drawImage(a.canvas, 0, 0, VW, VH);

  g.save(); g.translate(zx, zy); g.scale(Z, Z); g.translate(-cam.x, oy - cam.y);
  for (const z of S.zones) drawZone(g, z);
  for (const s of S.shots) drawShot(g, s);
  for (const p of S.parts) { const k = p.life / p.max; const r = Math.max(0.35, p.size * k * 0.55); ell(g, p.x, p.y, r, r, p.col); }
  for (const s of S.shots) if (s.kind !== 'dust') glow(g, s.x, s.y, 16, s.kind === 'orb' || s.back ? '#5fd0ff' : '#ff7a36', 0.8);
  if (S.muzzle && S.muzzle.t-- > 0) glow(g, S.muzzle.x, S.muzzle.y, 46, '#ffb45e', 1);
  if (S.beam) drawBeam(g);
  g.restore();

  const A = AMB[T.amb]; g.save(); g.translate(0, oy); for (let i = 0; i < A.n; i++) A.f(g, i, t); g.restore();
  if (S.dark) { g.save(); g.globalAlpha = S.dark; box(g, -9, -9, VW + 18, VH + 18, '#05030a'); g.restore(); }
  g.restore();
}
function drawBeam(g) {
  const b = S.beam, o = shoulder(), f = b.f;
  if (b.t < 40) { g.save(); g.globalAlpha = Math.min(0.72, b.t / 26); box(g, S.cam.x - 20, -120, VW + 40, 400, '#0a0408'); g.restore(); glow(g, o.x + f * 16, o.y, 20 + b.t, '#ffb45e', 1); ell(g, o.x + f * 18, o.y, b.t / 5, b.t / 5, '#fff6d6'); drawPlayer(g); return; }
  const k = b.t < 100 ? 1 : 1 - (b.t - 100) / 20, x0 = o.x + f * 16, reach = Math.min(VW + 60, (b.t - 40) * 26);
  for (const [w, c] of [[30, '#b8300e'], [22, '#ff7a24'], [13, '#ffcf70'], [6, '#ffffff']]) { const h = w * k, top = [], bot = []; for (let i = 0; i <= reach; i += 7) { const m = Math.min(1, 0.3 + i / 70), wob = Math.sin(i * 0.05 - b.t * 0.6) * 4 * Math.min(1, i / 60), r = 1 + 0.13 * Math.sin(i * 0.17 - b.t * 0.9 + w); top.push(x0 + f * i, o.y - h * m * r + wob); bot.unshift(o.y + h * m * r + wob, x0 + f * i); } poly(g, [...top, ...bot.map((_, i) => bot[i + (i % 2 ? -1 : 1)])], c); }
  /* 불길 끝의 용머리 */
  const hx = x0 + f * reach, hy = o.y, q = (u, v) => [hx + u * f * k, hy + v * k];
  poly(g, [...q(-10, -26), ...q(-50, -50), ...q(-26, -18)], '#ff7a24'); poly(g, [...q(0, -26), ...q(-26, -52), ...q(-12, -22)], '#ff9a3c'); soft(g, [...q(-34, -28), ...q(-4, -32), ...q(20, -20), ...q(40, -10), ...q(38, 0), ...q(8, 0), ...q(32, 12), ...q(20, 22), ...q(-8, 26), ...q(-34, 22)], '#ff9a3c'); soft(g, [...q(-34, -16), ...q(0, -22), ...q(28, -10), ...q(0, -2), ...q(16, 12), ...q(-34, 14)], '#ffe2a0'); ell(g, ...q(7, -13), 4, 2.6, '#7a1a10'); glow(g, ...q(0, 0), 70, '#ffb050', k);
  glow(g, o.x + f * 90, o.y, 150, '#ff9a3c', k);
}
