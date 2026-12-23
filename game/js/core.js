'use strict';
/* 공용 도구: 수학, 그리기, 입력, 저장 */

const TAU = Math.PI * 2;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const lerp = (a, b, t) => a + (b - a) * t;
const rnd = (a = 1, b) => (b === undefined ? Math.random() * a : a + Math.random() * (b - a));
const pick = a => a[(Math.random() * a.length) | 0];
const ease = t => (t < 0.5 ? 2 * t * t : 1 - (2 - 2 * t) ** 2 / 2);
const mod = (a, n) => ((a % n) + n) % n;
const overlap = (a, b) => a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
function seeded(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/* 화면 크기. 세계 높이는 216으로 고정하고, 세로 화면에서는 하늘만 더 보여 준다. */
const GH = 216;
let VW = 384, VH = 216, RES = 3; // RES: 게임 단위 하나를 몇 화소로 그리는지
const CALM = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ── 그리기 ─────────────────────────────────── */
let FLASH = null; // 값이 있으면 모든 도형을 이 색으로 (피격, 실루엣)

function mkCanvas(w, h, k = 1) {
  const c = document.createElement('canvas');
  c.width = Math.round(w * k); c.height = Math.round(h * k);
  const g = c.getContext('2d');
  g.imageSmoothingQuality = 'high'; g.scale(k, k);
  return g;
}
function box(g, x, y, w, h, col) { g.fillStyle = FLASH || col; g.fillRect(x, y, w, h); }
function pill(g, x, y, w, h, col, r = h / 2) { g.fillStyle = FLASH || col; g.beginPath(); g.roundRect(x, y, Math.max(0.01, w), h, Math.min(r, Math.abs(w) / 2, h / 2)); g.fill(); }
function limb(g, x0, y0, x1, y1, w, col, w2 = w) {
  const d = Math.hypot(x1 - x0, y1 - y0); if (!(d < 3000)) return;
  const a = Math.atan2(y1 - y0, x1 - x0), r = w / 2, q = w2 / 2;
  g.fillStyle = FLASH || col; g.beginPath(); g.arc(x0, y0, r, a + Math.PI / 2, a - Math.PI / 2); g.arc(x1, y1, q, a - Math.PI / 2, a + Math.PI / 2); g.closePath(); g.fill();
}
function poly(g, p, col) { g.fillStyle = FLASH || col; g.beginPath(); g.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) g.lineTo(p[i], p[i + 1]); g.closePath(); g.fill(); }
/* 꼭짓점을 둥글게 이은 면. 천이나 불꽃에 쓴다 */
function soft(g, p, col) {
  const n = p.length, m = i => [(p[i % n] + p[(i + 2) % n]) / 2, (p[(i + 1) % n] + p[(i + 3) % n]) / 2];
  g.fillStyle = FLASH || col; g.beginPath(); g.moveTo(...m(0)); for (let i = 2; i <= n; i += 2) g.quadraticCurveTo(p[i % n], p[(i + 1) % n], ...m(i)); g.closePath(); g.fill();
}
function ell(g, cx, cy, rx, ry, col) { g.fillStyle = FLASH || col; g.beginPath(); g.ellipse(cx, cy, Math.max(0, rx), Math.max(0, ry), 0, 0, TAU); g.fill(); }
function crescent(g, x, y, r, a0, a1, th, col) {
  const p = [], n = 30;
  for (let i = 0; i <= n; i++) { const a = lerp(a0, a1, i / n); p.push(x + Math.cos(a) * r, y + Math.sin(a) * r); }
  for (let i = n; i >= 0; i--) {
    const a = lerp(a0, a1, i / n), rr = r - th * Math.sin((i / n) * Math.PI) ** 0.8;
    p.push(x + Math.cos(a) * rr, y + Math.sin(a) * rr);
  }
  poly(g, p, col);
}

const rgb = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
const mixCache = new Map();
function mix(a, b, t) {
  t = Math.round(clamp(t, 0, 1) * 16) / 16;
  const key = a + b + t;
  let v = mixCache.get(key);
  if (!v) {
    const p = rgb(a), q = rgb(b);
    v = '#' + p.map((n, i) => Math.round(lerp(n, q[i], t)).toString(16).padStart(2, '0')).join('');
    mixCache.set(key, v);
  }
  return v;
}

/* 빛 번짐 */
const glowCache = new Map();
function glow(g, x, y, r, col, a = 1) {
  let s = glowCache.get(col);
  if (!s) {
    const q = mkCanvas(128, 128), c = rgb(col), G = q.createRadialGradient(64, 64, 0, 64, 64, 64);
    for (const [p, v] of [[0, 0.62], [0.18, 0.4], [0.42, 0.16], [0.7, 0.045], [1, 0]]) G.addColorStop(p, `rgba(${c},${v})`);
    q.fillStyle = G; q.fillRect(0, 0, 128, 128); s = q.canvas; glowCache.set(col, s);
  }
  g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = clamp(a, 0, 1); g.drawImage(s, x - r, y - r, r * 2, r * 2); g.restore();
}

/* ── 입력 ─────────────────────────────────────── */
const KEYS = {
  ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right',
  ArrowDown: 'down', KeyS: 'down', ArrowUp: 'jump', KeyW: 'jump', Space: 'jump',
  KeyJ: 'sword', KeyZ: 'sword', KeyK: 'gun', KeyX: 'gun',
  KeyL: 'roll', ShiftLeft: 'roll', ShiftRight: 'roll', KeyC: 'roll',
  KeyF: 'memory', KeyI: 'memory', KeyQ: 'potion', KeyE: 'potion', KeyR: 'reload',
};
const held = {}, buf = {};
const mouse = { x: 0, y: 0, aim: false };
let inputKind = matchMedia('(pointer: coarse)').matches ? 'touch' : 'key';
const press = a => { if (!held[a]) { held[a] = true; buf[a] = 9; } };
const release = a => { held[a] = false; };
const take = a => { if (buf[a] > 0) { buf[a] = 0; return true; } return false; };
const clearInput = () => { for (const k in held) held[k] = false; for (const k in buf) buf[k] = 0; };

/* ── 저장 ─────────────────────────────────────── */
const SAVE_KEY = 'last-dragon-gun.v1';
const MEMORIES = [
  { id: 'song', name: '어머니의 자장가', text: '눈 오는 밤, 낮게 깔리던 콧노래.' },
  { id: 'spring', name: '고향의 봄', text: '사과꽃이 지던 언덕 마을, 리브.' },
  { id: 'lesson', name: '단장의 가르침', text: '“총은 마지막에 뽑아라. 사람을 먼저 보고.”' },
  { id: 'face', name: '동생 이안의 얼굴', text: '왼쪽 눈 밑의 점. 웃을 때 먼저 감기던 눈.' },
  { id: 'name', name: '나의 이름', text: '렌. 누군가 그렇게 불러 주었다.' },
];
const freshRun = () => ({
  ch: 0, cp: 0, camp: false, dust: 0, diff: 1, time: 0, deaths: 0,
  mem: { song: true, spring: true, lesson: true, face: true, name: true },
  up: { gun: 0, ammo: 0, sword: 0, armor: 0, flask: 0 },
  flags: {},
});
let META = { run: null, snaps: {}, ends: {}, vol: 0.8, shake: true };
function loadMeta() {
  try {
    const d = JSON.parse(localStorage.getItem(SAVE_KEY) || 'null');
    if (d && typeof d === 'object') META = { ...META, ...d };
  } catch { /* 저장소를 못 쓰면 이번 방문 동안만 기억한다 */ }
}
function saveMeta() {
  try { localStorage.setItem(SAVE_KEY, JSON.stringify(META)); } catch { /* 위와 같음 */ }
}
