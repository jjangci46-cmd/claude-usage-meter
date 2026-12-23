'use strict';
/* 배경: 장마다 먼 풍경, 가운데 띠, 가까운 띠를 시차로 겹친다 */

/* 배경 그림은 art/stage.py가 만든다. 먼 풍경은 640x330, 띠는 720x300, 땅은 192x84 크기로 겹친다. */
/* ── 장별 배경 ─────────────────────────────── */
const THEMES = {
  siege: {
    sky: ['#0b0a1c', '#1a1233', '#3b1838', '#7a2836', '#c94f2f', '#f29a48'], ground: ['#2d2435', '#150f1e', '#8a5a52', '#5a3c44'], amb: 'ember', haze: '#ff6a2a',
    bands: [['mid', 0.2], ['army', 0.42, 1], ['near', 0.6]],
    sky2: (g, cx, t) => { for (let i = 0; i < 3; i++) { const p = (t * 0.0042 + i * 0.37) % 1, d = i % 2 ? -1 : 1, x = lerp(-20, VW + 40, i % 2 ? 1 - p : p), y = 140 - Math.sin(p * Math.PI) * (110 + i * 16); for (let k = 9; k >= 0; k--) glow(g, x - d * k * 4, y + Math.cos(p * Math.PI) * k * 3, 9 - k * 0.6, '#ff8a3a', 0.8 - k * 0.07); ell(g, x, y, 1.6, 1.6, '#fff2c8'); } },
  },
  forest: {
    sky: ['#24383f', '#3a575a', '#64837f', '#9db3a2', '#d3d7b4', '#e9e3c0'], ground: ['#2a3a35', '#0f1a1a', '#93a596', '#5d7468'], amb: 'ash', haze: '#cfd8b8', veil: '#c2cfb8',
    bands: [['mid', 0.24], ['near', 0.58]],
    sky2: (g, cx, t) => { const p = (t % 2600) / 700; if (p < 1) { FLASH = '#5d7772'; beast(g, { x: lerp(-60, VW + 80, p), y: 176, f: 1, s: 2.4, ph: t * 0.09, mv: 1 }, FOE_LOOK.stag); FLASH = null; } },
  },
  plain: {
    sky: ['#1f0f2e', '#4a1639', '#9c2c3b', '#dd5a3a', '#f79c4c', '#ffdc8c'], ground: ['#4a2634', '#1c0d1c', '#f0a068', '#a4524c'], amb: 'dust', haze: '#ffb05a',
    bands: [['mid', 0.16], ['riders', 0.45, 1], ['near', 0.86]],
  },
  snow: { sky: ['#0b1530', '#173054', '#2f5a80', '#6b9ab4', '#b5d3da', '#eaf1ea'], ground: ['#6f8fa9', '#2b4462', '#f2f8f8', '#b9d2de'], amb: 'snow', haze: '#dcecf2', veil: '#c4dcea', bands: [['mid', 0.2], ['near', 0.52]] },
  sun: { sky: ['#040206', '#12050d', '#2c0813', '#62101a', '#a8261f', '#e0562f'], ground: ['#241019', '#0a0409', '#b0392c', '#5e1a20'], amb: 'ember', haze: '#ff3a24', bands: [['mid', 0.22], ['army', 0.38, -1], ['near', 0.6]] },
  camp: { sky: ['#050816', '#0b132b', '#15233f', '#243a57', '#3b5670', '#56707e'], ground: ['#1b2430', '#090d16', '#3d4d52', '#28363e'], amb: 'spark', haze: '#ff9a4a', bands: [['mid', 0.1]] },
  dawn: { sky: ['#4577ab', '#7fb0d0', '#bcd9dc', '#f6e3b4', '#ffd391', '#ffc27a'], ground: ['#6a7f42', '#33502f', '#b6cf6a', '#8aa84f'], amb: 'petal', haze: '#ffe9b0', bands: [['mid', 0.18]] },
};
const getTheme = id => THEMES[id];
function drawBack(g, id, cam, t) {
  const T = THEMES[id], oy = VH - GH, far = ART[id + '_far'];
  if (far) {
    const w = Math.max(664, VW + 40), h = (w * 330) / 640, p = L.len > 1e6 ? 0.5 + 0.5 * Math.sin(cam.x / 26000) : clamp(cam.x / Math.max(1, L.len - VW), 0, 1);
    g.drawImage(far, -p * (w - VW), oy - 108 - cam.y * 0.3, w, h);
  } else { const G = g.createLinearGradient(0, 0, 0, VH); T.sky.forEach((c, i) => G.addColorStop(i / (T.sky.length - 1), c)); g.fillStyle = G; g.fillRect(-9, -9, VW + 18, VH + 18); }
  g.save(); g.translate(0, oy - cam.y * 0.4); if (T.sky2) T.sky2(g, cam.x * 0.1, t); g.restore();
  T.bands.forEach(([n, sp, mv], i) => {
    if (i === T.bands.length - 1 && T.veil) { const G = g.createLinearGradient(0, 0, 0, VH); G.addColorStop(0, T.veil + '30'); G.addColorStop(0.55, T.veil + '78'); G.addColorStop(1, T.veil + 'b0'); g.fillStyle = G; g.fillRect(-9, -9, VW + 18, VH + 18); }
    const dy = oy - cam.y * (0.3 + 0.7 * sp);
    if (n === 'army' || n === 'riders') { g.save(); g.translate(0, dy); march(g, n, cam.x * sp, t, mv, T); g.restore(); return; }
    const im = ART[`${id}_${n}`]; if (!im) return;
    for (let x = -mod(cam.x * sp, 720); x < VW; x += 720) g.drawImage(im, x, dy - 84, 720.4, 300);
  });
}
/* 배경 속 군대와 기병: 미리 그린 그림자를 줄지어 움직인다 */
const strips = new Map();
function strip(kind, T) {
  const key = kind + T.haze; let c = strips.get(key); if (c || !ART.horse || !ART.soldier) return c;
  const q = mkCanvas(1536, 192), R = kind === 'riders', k = 192 / (R ? 40 : 30), old = FLASH; FLASH = mix(T.ground[1], T.haze, R ? 0.62 : 0.34);
  for (let i = 0; i < 8; i++) {
    q.save(); q.beginPath(); q.rect(i * 192, 0, 192, 192); q.clip(); q.translate(i * 192 + 96, 192 * 0.92); q.scale(k, k); const ph = (i / 8) * TAU, w = ['spear', 'musket', 'spear', 'sword'][i % 4];
    if (R) { const b = beast(q, { x: 0, y: 0, f: 1, s: 0.92, ph, mv: 1, t: i * 5 }, FOE_LOOK.horse); human(q, { x: b.back[0], y: b.back[1] + 6.5, f: 1, s: 0.8, arm: 0.1, wa: -0.55 - (i % 3) * 0.1, wep: 'spear', t: i * 4 }, FOE_LOOK.soldier); }
    else human(q, { x: 0, y: 0, f: 1, s: 0.8, ph, mv: 0.7, arm: 0.5, wa: w === 'sword' ? -1.2 : -1.35, wep: w, t: i * 5 }, FOE_LOOK[i % 3 ? 'soldier' : 'rifle']);
    q.restore();
  }
  FLASH = old; strips.set(key, q.canvas); return q.canvas;
}
function march(g, kind, cx, t, dir, T) {
  const im = strip(kind, T); if (!im) return; const R = kind === 'riders', n = R ? 22 : 40, gap = R ? 23 : 12, span = Math.max(VW + 90, n * gap), v = R ? 1.75 : 0.25 * dir;
  for (let row = 0; row < 2; row++) for (let i = row; i < n; i += 2) {
    const h = hash(i * 3 + 1), x = mod(i * gap + h * 11 + t * v - cx, span) - 45, fr = R ? Math.floor(mod(t * 0.13 + i * 1.7, 8)) : i % 8, y = 171 + row * 6 + h * 3 - (R ? 0 : Math.abs(Math.sin(t * 0.1 + i)) * 0.9), s = (R ? 40 : 30) * (0.9 + row * 0.14);
    g.save(); g.translate(x, y); if (dir < 0) g.scale(-1, 1); g.drawImage(im, fr * 192, 0, 192, 192, -s / 2, -s * 0.92, s, s); g.restore();
  }
}
function drawGround(g, id, segs, plats, cam) {
  const T = THEMES[id], [body, dark, top, top2] = T.ground, im = ART[id + '_ground'];
  const strip = (x0, x1, y, h) => { for (let x = x0; x < x1;) { const o = mod(x, 192), w = Math.min(192 - o, x1 - x), k = im.width / 192; g.drawImage(im, o * k, 0, w * k, h * k, x, y - 6, w + 0.15, h); x += w; } };
  /* 구덩이는 아래로 갈수록 어두워진다 */
  for (let i = 1; i < segs.length; i++) {
    const a = segs[i - 1][1], b = segs[i][0]; if (b <= a || b < cam.x - 20 || a > cam.x + VW + 20) continue;
    const y = Math.max(segs[i - 1][2], segs[i][2]), G = g.createLinearGradient(0, y - 6, 0, y + 34); G.addColorStop(0, mix(dark, '#000000', 0.35) + '00'); G.addColorStop(1, mix(dark, '#000000', 0.35)); g.fillStyle = G; g.fillRect(a - 1, y - 6, b - a + 2, 260);
  }
  for (const [x0, x1, y] of segs) {
    if (x1 < cam.x || x0 > cam.x + VW) continue;
    const a = Math.max(x0, cam.x - 10), b = Math.min(x1, cam.x + VW + 10); box(g, a, y + 1, b - a, 140, dark);
    if (im) strip(a, b, y, 84); else { box(g, a, y, b - a, 130, body); box(g, a, y, b - a, 3, top); }
    for (const [e, d] of [[x0, 1], [x1, -1]]) if (e > cam.x - 20 && e < cam.x + VW + 20) { const G = g.createLinearGradient(e, 0, e + d * 12, 0); G.addColorStop(0, dark); G.addColorStop(1, dark + '00'); g.fillStyle = G; g.fillRect(Math.min(e, e + d * 12), y + 4, 12, 130); }
  }
  for (const [x, y, w] of plats) {
    if (x + w < cam.x || x > cam.x + VW) continue;
    g.save(); g.beginPath(); g.moveTo(x - 1, y - 6); g.lineTo(x + w + 1, y - 6); g.lineTo(x + w + 1, y + 3); g.quadraticCurveTo(x + w - 3, y + 11, x + w * 0.62, y + 14); g.quadraticCurveTo(x + w * 0.3, y + 13, x + 5, y + 9); g.quadraticCurveTo(x - 1, y + 6, x - 1, y); g.closePath(); g.clip();
    if (im) strip(x - 1, x + w + 1, y, 40); else box(g, x, y, w, 16, body); const G = g.createLinearGradient(0, y + 2, 0, y + 15); G.addColorStop(0, dark + '00'); G.addColorStop(1, dark); g.fillStyle = G; g.fillRect(x - 1, y + 2, w + 2, 14); g.restore();
  }
}

/* ── 소품 ───────────────────────────────────── */
function drawProp(g, p, t, theme) {
  const [k, x, y = 180] = p, put = (n, dx = 0, dy = 0, s, sw) => thing(g, n, x + dx, y - dy, theme, s, sw);
  switch (k) {
    case 'torch': put('torch'); flame(g, x, y - 31, 8, t + x); break;
    case 'banner': put('banner', 14, 0, 1, Math.sin(t * 0.05 + x) * 0.035); break;
    case 'statue': put('plinth'); human(g, { x, y: y - 14.5, f: 1, s: 2.5, arm: -1.3, wa: -1.5 }, FOE_LOOK.statue); break;
    case 'bell': put('bellframe'); bit(g, 'props', PROP_AT.bell, 149, 182, x, y - 87, Math.sin(t * 0.12) * (p.swing || 0) * 0.6, 1, 1, theme); break;
    case 'gate': put('gate', 30); break;
    case 'house': put(p.lit ? 'houselit' : 'house'); if (p.lit) for (const d of [-12.5, 0]) glow(g, x + d, y - 18, 20, '#ffb040', 0.7); break;
    case 'bones': put('bones', 14); break;
    case 'wreck': put('wreck', 0, 0, 1); flame(g, x - 40, y - 30, 16, t); flame(g, x + 40, y - 26, 20, t + 9); break;
    case 'fire': put('logs'); flame(g, x, y - 5, p.on === false ? 0 : 16, t); break;
    case 'beacon': put('beacon'); if (p.on) flame(g, x, y - 23, 15, t); else glow(g, x, y - 24, 9, '#ff7a3a', 0.6); break;
    default: put(k);
  }
}
/* 불꽃: 위로 오르며 식는 불덩이들과 흔들리는 혀 */
function flame(g, x, y, h, t) {
  if (!h) return;
  if (FLASH) { soft(g, [x - h * 0.35, y, x, y - h * 1.2, x + h * 0.35, y], FLASH); return; }
  const big = h >= 8; if (big) glow(g, x, y - h * 0.5, h * 3.2, '#ff7a26', 0.6 + Math.sin(t * 0.3) * 0.08);
  g.save(); g.globalCompositeOperation = 'lighter';
  for (let i = big ? 0 : 6; i < 9; i++) {
    const s = hash(i * 5 + 1), q = mod(t * (0.018 + s * 0.012) + i / 9, 1), w = h * (0.36 - q * 0.26), X = x + (hash(i * 3) - 0.5) * h * 0.5 * (1 - q * 0.6) + Math.sin(t * 0.13 + i * 2 + q * 4) * h * 0.1 * q, Y = y - h * 0.1 - q * h * 1.05;
    glow(g, X, Y, w * 2.1, q < 0.35 ? '#ffd070' : q < 0.68 ? '#ff8a2a' : '#d83a12', (1 - q) * 0.85);
  }
  for (const [k, w, a] of [[1, 0.27, 0.75], [0.72, 0.19, 0.9], [0.46, 0.12, 1]]) {
    const H = h * k * (1.05 + 0.18 * Math.sin(t * 0.19 + k * 9)), W = h * w, sw = Math.sin(t * 0.15 + k * 6) * h * 0.13, s2 = Math.sin(t * 0.21 + k * 3) * h * 0.07, G = g.createLinearGradient(0, y, 0, y - H);
    G.addColorStop(0, k > 0.9 ? '#c84a12' : k > 0.6 ? '#ff9a34' : '#fff0c0'); G.addColorStop(0.55, k > 0.9 ? '#b8380c' : k > 0.6 ? '#e06a18' : '#ffc860'); G.addColorStop(1, '#a8200400'); g.globalAlpha = a; g.fillStyle = G;
    g.beginPath(); g.moveTo(x - W * 0.6, y); g.bezierCurveTo(x - W * 1.7, y - H * 0.3, x - W * 0.5 + s2, y - H * 0.55, x + sw, y - H); g.bezierCurveTo(x + W * 0.9 + s2, y - H * 0.6, x + W * 1.6, y - H * 0.28, x + W * 0.6, y); g.quadraticCurveTo(x, y + W * 0.5, x - W * 0.6, y); g.fill();
  }
  g.restore();
}
