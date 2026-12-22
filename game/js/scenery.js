'use strict';
/* 배경: 장마다 하늘, 원경, 중경, 근경을 미리 그려 두고 시차로 겹친다 */

const LH = 376, LY = 120; // 레이어 캔버스 높이, 세계 y=0의 위치
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

function skyCanvas(cols) {
  const w = 512, h = LH, g = mkCanvas(w, h), im = g.createImageData(w, h), c = cols.map(rgb);
  for (let y = 0; y < h; y++) {
    const t = clamp((y - 86) / 215, 0, 1) * (c.length - 1), i = Math.min(c.length - 2, t | 0), fr = t - i;
    for (let x = 0; x < w; x++) {
      const p = c[(BAYER[(y & 3) * 4 + (x & 3)] + 0.5) / 16 < fr ? i + 1 : i], o = (y * w + x) * 4;
      im.data[o] = p[0]; im.data[o + 1] = p[1]; im.data[o + 2] = p[2]; im.data[o + 3] = 255;
    }
  }
  g.putImageData(im, 0, 0);
  return g.canvas;
}
function layer(w, fn) { const g = mkCanvas(w, LH); g.translate(0, LY); fn(g, w); return g.canvas; }
/* 이어 붙여도 끊기지 않도록 가장자리에 걸친 것은 두 번 그린다 */
function tileAt(w, x, r, fn) { fn(x); if (x - r < 0) fn(x + w); if (x + r > w) fn(x - w); }

function ridge(w, base, amp, seed, sharp) {
  const r = seeded(seed), ks = [1, 2, 3, 5, 9, 14, 23].map((n, i) => ({ n, p: r() * TAU, a: 1 / (i + 1.1) }));
  const v = [];
  for (let x = 0; x < w; x++) v.push(ks.reduce((s, k) => s + k.a * (sharp ? 1 - 2 * Math.abs(Math.sin((Math.PI * k.n * x) / w + k.p)) : Math.sin((TAU * k.n * x) / w + k.p)), 0));
  const lo = Math.min(...v), hi = Math.max(...v);
  return v.map(n => Math.round(base - (amp * (n - lo)) / (hi - lo)));
}
function fillRidge(g, hs, col, lit, cap = 2) {
  const w = hs.length;
  hs.forEach((y, x) => {
    box(g, x, y, 1, 260 - y, col);
    if (lit && hs[(x + 2) % w] < y + 1) box(g, x, y, 1, cap + (hash(x + y) * cap | 0), lit);
  });
}
function fog(g, w, y0, y1, col) {
  g.fillStyle = col;
  for (let y = y0; y < y1; y++) for (let x = 0; x < w; x++) if ((BAYER[(y & 3) * 4 + (x & 3)] + 0.5) / 16 < (y - y0) / (y1 - y0)) g.fillRect(x, y, 1, 1);
}
function tower(g, x, y, w, base, col, lit, o = {}) {
  box(g, x, y, w, base - y, col);
  box(g, x, y, 1, base - y, lit);
  if (o.roof) { poly(g, [x - 3, y, x + w / 2, y - o.roof, x + w + 3, y], col); limb(g, x - 3, y - 1, x + w / 2, y - o.roof, 1, lit); }
  else for (let i = -2; i < w + 2; i += 5) { box(g, x + i, y - 4, 3, 5, col); }
  if (!o.roof) box(g, x - 2, y, w + 4, 3, col);
  if (o.win) for (let yy = y + 9; yy < base - 8; yy += 13) if (hash(x + yy) < 0.6) box(g, x + w / 2 - 1, yy, 2, 4, o.win);
  if (o.flag) { box(g, x + w / 2, y - (o.roof || 0) - 13, 1, 13, col); poly(g, [x + w / 2 + 1, y - (o.roof || 0) - 13, x + w / 2 + 11, y - (o.roof || 0) - 10, x + w / 2 + 1, y - (o.roof || 0) - 7], o.flag); }
}
function deadTree(g, x, base, h, w, col, lit, r) {
  limb(g, x, base, x + (r() - 0.5) * h * 0.1, base - h, w, col, Math.max(1, w * 0.35));
  if (lit) limb(g, x - w / 2 + 1, base, x - w * 0.15, base - h, 1, lit);
  for (let i = 0; i < 9; i++) {
    const y = base - h * (0.35 + i * 0.07), s = i % 2 ? 1 : -1, L = h * (0.1 + r() * 0.16), dy = L * (0.4 + r() * 0.5);
    limb(g, x, y, x + s * L, y - dy, Math.max(1, w * 0.28), col, 1);
    limb(g, x + s * L * 0.55, y - dy * 0.55, x + s * L * 0.7, y - dy * 0.55 - L * 0.5, 1, col);
    limb(g, x + s * L, y - dy, x + s * L * 1.35, y - dy * 0.9, 1, col);
  }
}
function rib(g, x, base, h, dir, w, col, lit) {
  let px = x, py = base;
  for (let i = 1; i <= 18; i++) {
    const t = i / 18, nx = x + dir * Math.sin(t * 2.3) * h * 0.42 - dir * h * 0.1 * t, ny = base - h * Math.sin(t * 1.65);
    limb(g, px, py, nx, ny, lerp(w, 2, t), col);
    limb(g, px - w * 0.25, py, nx - w * 0.25 * (1 - t), ny, 1, lit);
    px = nx; py = ny;
  }
}
function groundTile(body, dark, top, top2, seed, kind) {
  const w = 96, h = 130, g = mkCanvas(w, h), r = seeded(seed);
  box(g, 0, 0, w, h, body);
  if (kind === 'brick') {
    for (let y = 5; y < h; y += 9) for (let x = (y / 9 | 0) % 2 ? -8 : 0; x < w; x += 16) {
      box(g, x, y, 15, 8, mix(body, dark, r() * 0.6)); box(g, x, y, 15, 1, mix(body, top2, 0.3));
      box(g, x, y + 8, 16, 1, dark); box(g, x + 15, y, 1, 9, dark);
    }
  } else {
    for (let i = 0; i < 110; i++) { const s = 2 + r() * 7, y = 6 + r() * h; box(g, r() * w - 4, y, s * 1.7, s * 0.6, mix(body, dark, 0.3 + r() * 0.7)); }
    for (let i = 0; i < 22; i++) box(g, r() * w, 5 + r() * 40, 2, 1, mix(body, top2, 0.5));
  }
  fog(g, w, 24, 74, dark); box(g, 0, 74, w, h, dark);
  box(g, 0, 0, w, 3, top); box(g, 0, 3, w, 1, top2);
  for (let x = 0; x < w; x += 2 + r() * 5) box(g, x, 3, 1 + r() * 3, 1 + r() * 3, top2);
  return g.canvas;
}

/* 배경 속 군대: 창을 든 작은 그림자들 */
function army(g, cx, sp, y, n, col, tip, t, v, gap = 9) {
  const span = VW + 60;
  for (let i = 0; i < n; i++) {
    const h = hash(i), x = mod(i * gap + h * 7 + t * v - cx * sp, span) - 30, yy = y + (h * 5 | 0) - Math.abs(Math.sin(t * 0.14 + i)) * 1.5;
    box(g, x, yy - 7, 3, 7, col); box(g, x, yy - 9, 2, 2, col);
    if (i % 3) { limb(g, x + 3, yy - 2, x + 4 + v * 4, yy - 15 - h * 4, 1, col); box(g, x + 4 + v * 4, yy - 16 - h * 4, 1, 2, tip); }
    if (i % 13 === 0) { box(g, x, yy - 24, 1, 20, col); poly(g, [x + 1, yy - 24, x + 10 + Math.sin(t * 0.12 + i) * 2, yy - 21, x + 1, yy - 17], tip); }
  }
}
function cavalry(g, cx, sp, y, n, col, tip, t, v) {
  const span = VW + 80;
  for (let i = 0; i < n; i++) {
    const h = hash(i * 3 + 1), x = mod(i * 23 + h * 14 + t * v - cx * sp, span) - 40, b = Math.sin(t * 0.32 + i * 2), yy = y + h * 7 - Math.abs(b) * 2;
    box(g, x - 6, yy - 9, 12, 5, col); limb(g, x + 5, yy - 8, x + 9, yy - 13, 3, col); box(g, x + 9, yy - 14, 4, 2, col);
    for (const k of [-5, -3, 4, 6]) limb(g, x + k, yy - 5, x + k + Math.sin(t * 0.32 + i * 2 + k) * 4, yy, 1, col);
    box(g, x - 2, yy - 16, 4, 7, col); box(g, x - 1, yy - 18, 2, 2, col);
    limb(g, x + 2, yy - 12, x + 13, yy - 20, 1, col); box(g, x + 13, yy - 21, 2, 2, tip);
    if (i % 4 === 0) { box(g, x - 3, yy - 32, 1, 20, col); poly(g, [x - 3, yy - 32, x - 14, yy - 30 + b * 2, x - 3, yy - 25], tip); }
  }
}
function blackSun(g, x, y, r, t, hot = '#ff5a36', rim = '#ffe9c9') {
  glow(g, x, y, r * 3.4, hot, 0.5 + Math.sin(t / 40) * 0.08); glow(g, x, y, r * 1.9, hot, 0.8);
  for (let i = 0; i < 34; i++) {
    const a = (i / 34) * TAU + t * 0.0012, L = r * (1.12 + hash(i) * 0.36 + Math.sin(t * 0.03 + i * 1.7) * 0.07);
    limb(g, x + Math.cos(a) * r * 0.95, y + Math.sin(a) * r * 0.95, x + Math.cos(a) * L, y + Math.sin(a) * L, 3, mix(hot, rim, hash(i + 9) * 0.6), 1);
  }
  ell(g, x, y, r + 2, r + 2, rim); ell(g, x, y, r, r, '#070205');
}

/* ── 장별 배경 ─────────────────────────────── */
const THEMES = {
  siege: {
    sky: ['#0b0a1c', '#1a1233', '#3b1838', '#7a2836', '#c94f2f', '#f29a48'], ground: ['#2d2435', '#150f1e', '#8a5a52', '#5a3c44', 11, 'brick'], amb: 'ember', haze: '#ff6a2a',
    build: () => [
      { sp: 0.05, w: 640, cv: layer(640, (g, w) => {
        const r = seeded(4);
        fillRidge(g, ridge(w, 150, 34, 3, 1), '#6b2636');
        for (let i = 0; i < 15; i++) tileAt(w, r() * w, 20, x => tower(g, x, 92 + hash(i) * 42, 7 + hash(i + 5) * 9, 200, '#521d35', '#a5423a', { roof: i % 2 ? 12 + hash(i) * 12 : 0, win: '#ffb35a' }));
        fog(g, w, 128, 200, '#b8482f');
      }) },
      { sp: 0.14, fn: (g, cx, t) => {
        for (let i = 0; i < 4; i++) { const x = mod(i * 157 + 40 - cx, VW + 160) - 80; glow(g, x, 150, 60, '#ff7a2a', 0.55 + Math.sin(t * 0.09 + i * 2) * 0.15); for (let k = 0; k < 9; k++) ell(g, x + Math.sin(k + i + t * 0.006) * 6 + k * 5, 138 - k * 17, 8 + k * 3, 7 + k * 2, mix('#5a1f30', '#20122c', k / 8)); }
        for (let i = 0; i < 3; i++) { const p = ((t * 0.0042 + i * 0.37) % 1), x = lerp(-20, VW + 40, i % 2 ? 1 - p : p), y = 140 - Math.sin(p * Math.PI) * (110 + i * 16); glow(g, x, y, 14, '#ff8a3a', 1); for (let k = 0; k < 7; k++) box(g, x - (i % 2 ? -1 : 1) * k * 4, y + Math.cos(p * Math.PI) * k * 3 * 1, 3 - k / 3, 3 - k / 3, k < 3 ? '#ffe2a0' : '#e0562c'); }
      } },
      { sp: 0.22, w: 720, cv: layer(720, (g, w) => {
        const r = seeded(9), c = '#30152f', l = '#7d3238';
        box(g, 0, 140, w, 120, c); for (let x = 0; x < w; x += 12) box(g, x, 134, 7, 7, c); box(g, 0, 140, w, 1, l);
        for (let i = 0; i < 8; i++) tileAt(w, 30 + i * 90 + r() * 30, 40, x => tower(g, x, 52 + hash(i + 2) * 50, 20 + hash(i) * 16, 220, c, l, { roof: i % 3 === 0 ? 30 : 0, win: '#ff9a45', flag: i % 2 ? '#a8302f' : 0 }));
        fog(g, w, 150, 214, '#6b2733');
      }) },
      { sp: 0.4, fn: (g, cx, t) => { army(g, cx, 1, 172, 44, '#1d0e22', '#ff8a3a', t, 0.25); army(g, cx, 1, 178, 40, '#150a1a', '#d94a2c', t, -0.3); } },
      { sp: 0.58, w: 560, cv: layer(560, (g, w) => {
        const r = seeded(21), c = '#190c20', l = '#4a2030';
        for (let i = 0; i < 7; i++) { const h = 14 + r() * 40, x = i * 80 + r() * 30; tileAt(w, x, 60, q => { box(g, q, 182 - h, 26 + hash(i) * 26, 90, c); box(g, q, 182 - h, 26 + hash(i) * 26, 1, l); box(g, q + 6, 176 - h, 7, 8, c); if (i % 2) { box(g, q + 20, 150 - h, 2, 40, c); poly(g, [q + 22, 150 - h, q + 40, 155 - h, q + 34, 163 - h, q + 40, 172 - h, q + 22, 168 - h], '#7a2130'); } }); }
      }) },
    ],
  },
  forest: {
    sky: ['#24383f', '#3a575a', '#64837f', '#9db3a2', '#d3d7b4', '#e9e3c0'], ground: ['#2a3a35', '#0f1a1a', '#93a596', '#5d7468', 5, 'soil'], amb: 'ash', haze: '#cfd8b8',
    build: () => {
      const wood = (w, n, seed, h0, h1, tw, col, lit, fy, fc) => layer(w, g => {
        const r = seeded(seed);
        for (let i = 0; i < n; i++) { const x = (i / n) * w + r() * 30, h = h0 + r() * (h1 - h0), W = tw * (0.7 + r() * 0.8), s = r() * 1e6; tileAt(w, x, 60, q => deadTree(g, q, 230, h, W, col, lit, seeded(s))); }
        if (fc) fog(g, w, fy, 215, fc);
      });
      return [
        { sp: 0.02, fn: (g, cx) => { const x = VW * 0.68 - cx; glow(g, x, 62, 90, '#fff2c0', 0.7); ell(g, x, 62, 17, 17, '#f4efcf'); ell(g, x, 62, 13, 13, '#5f7472'); } },
        { sp: 0.05, w: 640, cv: layer(640, (g, w) => { fillRidge(g, ridge(w, 160, 46, 8, 1), '#86a093'); fog(g, w, 130, 180, '#c9d3b4'); }) },
        { sp: 0.13, w: 600, cv: wood(600, 17, 31, 190, 260, 9, '#6d8a81', '#94ab9a', 120, '#b8c7ae') },
        { sp: 0.2, fn: (g, cx, t) => { const p = (t % 2600) / 700; if (p < 1) { FLASH = '#4b6764'; beast(g, { x: lerp(-60, VW + 80, p), y: 182, f: 1, s: 2.7, ph: t * 0.09, mv: 1 }, FOE_LOOK.stag); FLASH = null; } } },
        { sp: 0.3, w: 640, cv: wood(640, 11, 57, 210, 290, 15, '#3f5a57', '#6d8a81', 140, '#7d968a') },
        { sp: 0.56, w: 760, cv: wood(760, 7, 77, 230, 300, 24, '#1c2e2f', '#3a5452', 188, '#2b403d') },
        { sp: 0.1, fn: (g, cx, t) => { for (let i = 0; i < 4; i++) { const x = mod(i * 140 - cx, VW + 200) - 60; g.save(); g.globalAlpha = 0.07 + 0.03 * Math.sin(t / 60 + i); poly(g, [x + 84, -124, x + 118, -124, x + 22, 190, x - 40, 190], '#fff6cc'); g.restore(); } } },
      ];
    },
  },
  plain: {
    sky: ['#1f0f2e', '#4a1639', '#9c2c3b', '#dd5a3a', '#f79c4c', '#ffdc8c'], ground: ['#4a2634', '#1c0d1c', '#f0a068', '#a4524c', 3, 'brick'], amb: 'dust', haze: '#ffb05a',
    build: () => [
      { sp: 0.01, fn: (g, cx, t) => blackSun(g, VW * 0.7 - (cx % 4000) * 0.2, 84, 26, t, '#ff8a3c', '#fff1cf') },
      { sp: 0.02, w: 640, cv: layer(640, (g, w) => { fillRidge(g, ridge(w, 148, 62, 13, 1), '#a33f42', '#e07a4c', 3); fog(g, w, 112, 160, '#f0905a'); }) },
      { sp: 0.045, w: 700, cv: layer(700, (g, w) => { fillRidge(g, ridge(w, 158, 30, 29, 1), '#7a2c3e', '#c25a48'); [90, 330, 560].forEach((x, i) => { for (let k = 0; k < 5; k++) tower(g, x + k * 11, 104 + hash(k + i) * 24, 7, 170, '#6a2439', '#b54f45', { roof: k % 2 ? 14 : 0, win: '#ffd58a' }); }); fog(g, w, 146, 166, '#d9693f'); }) },
      { sp: 0.1, fn: (g, cx, t) => { box(g, 0, 158, VW, 110, '#8c3340'); for (let i = 0; i < 90; i++) { const y = 159 + (i % 30) * 1.6, x = mod(hash(i) * 900 - cx * (0.5 + i % 30 * 0.12), VW + 30) - 15; box(g, x, y, 3 + hash(i + t / 14 | 0) * 9, 1, i % 4 ? '#c65848' : '#ffcf86'); } } },
      { sp: 0.42, w: 420, cv: layer(420, g => { for (const x of [40, 250]) { box(g, x, 66, 18, 160, '#46182f'); box(g, x, 66, 2, 160, '#a8493f'); poly(g, [x - 4, 66, x + 9, 44, x + 22, 66], '#46182f'); box(g, x + 5, 92, 8, 26, '#d8653f'); box(g, x - 6, 148, 30, 5, '#46182f'); poly(g, [x + 18, 80, x + 32, 86, x + 27, 96, x + 32, 108, x + 18, 104], '#8a2434'); } }) },
      { sp: 0.5, fn: (g, cx, t) => cavalry(g, cx, 1, 172, 22, '#331226', '#ffb45e', t, 1.75) },
      { sp: 0.86, fn: (g, cx) => { for (let i = 0; i < 9; i++) { const x = mod(i * 58 - cx, 522) - 30; box(g, x, 168, 8, 16, '#2c1126'); box(g, x, 168, 8, 1, '#c86a4c'); } box(g, 0, 172, VW, 3, '#2c1126'); } },
    ],
  },
  snow: {
    sky: ['#0b1530', '#173054', '#2f5a80', '#6b9ab4', '#b5d3da', '#eaf1ea'], ground: ['#6f8fa9', '#2b4462', '#f2f8f8', '#b9d2de', 8, 'soil'], amb: 'snow', haze: '#dcecf2',
    build: () => [
      { sp: 0.01, fn: (g, cx, t) => {
        for (let i = 0; i < 70; i++) if (hash(i + 3) > 0.2) box(g, hash(i) * 520, hash(i + 40) * 160 - 124, 1, 1, Math.sin(t / 30 + i) > 0.6 ? '#ffffff' : '#7fa6c4');
        for (let b = 0; b < 2; b++) for (let x = 0; x < VW; x += 3) { const y = 8 + b * 20 + Math.sin(x * 0.018 + t * 0.006 + b * 2) * 14; g.globalAlpha = 0.13 + 0.09 * Math.sin(x * 0.05 + t * 0.02); box(g, x, y, 3, 34 + Math.sin(x * 0.09) * 10, b ? '#7fe3c8' : '#8fb8ff'); }
        g.globalAlpha = 1; blackSun(g, VW * 0.24 - cx, 52, 13, t, '#b8d4ff', '#ffffff');
      } },
      { sp: 0.04, w: 720, cv: layer(720, (g, w) => { fillRidge(g, ridge(w, 160, 104, 17, 1), '#5d86a6', '#eef6f6', 9); fog(g, w, 116, 176, '#b9d3de'); }) },
      { sp: 0.1, w: 900, cv: layer(900, (g, w) => {
        /* 산맥처럼 누운 용의 두개골과 등뼈 */
        const c = '#7f9fb2', l = '#dbe8e6', x = 330;
        poly(g, [x, 176, x - 8, 128, x + 14, 92, x + 60, 76, x + 118, 92, x + 176, 128, x + 190, 150, x + 150, 158, x + 96, 162, x + 70, 178], c);
        poly(g, [x + 14, 92, x + 60, 76, x + 118, 92, x + 176, 128, x + 150, 122, x + 104, 98, x + 60, 86], l);
        ell(g, x + 66, 118, 14, 10, '#34546f'); poly(g, [x + 160, 130, x + 176, 134, x + 166, 142], '#34546f');
        for (let i = 0; i < 9; i++) poly(g, [x + 88 + i * 10, 158, x + 93 + i * 10, 174 - (i % 2) * 5, x + 97 + i * 10, 157], l);
        limb(g, x + 30, 88, x - 46, 40, 9, c, 2); limb(g, x + 10, 98, x - 70, 74, 8, c, 2); limb(g, x + 28, 85, x - 46, 38, 2, l, 1);
        for (let i = 0; i < 13; i++) { const q = mod(x - 40 - i * 34, w), y = 150 - Math.sin(i * 0.5) * 18; tileAt(w, q, 24, k => { box(g, k - 11, y, 22, 60, c); poly(g, [k - 7, y, k - 2, y - 24, k + 7, y], c); limb(g, k - 6, y, k - 2, y - 22, 1, l); box(g, k - 11, y, 22, 2, l); }); }
        fog(g, w, 146, 196, '#a9c6d4');
      }) },
      { sp: 0.24, w: 620, cv: layer(620, (g, w) => { for (let i = 0; i < 9; i++) tileAt(w, i * 69 + 20, 90, x => rib(g, x, 214, 124 + hash(i) * 40, 1, 11, '#4f7690', '#b4cfd8')); fog(g, w, 156, 210, '#8fb1c4'); }) },
      { sp: 0.5, w: 780, cv: layer(780, (g, w) => { for (let i = 0; i < 5; i++) tileAt(w, i * 156 + 40, 130, x => rib(g, x, 224, 180 + hash(i + 3) * 40, i % 2 ? -1 : 1, 18, '#2c4d69', '#86abc0')); }) },
    ],
  },
  sun: {
    sky: ['#040206', '#12050d', '#2c0813', '#62101a', '#a8261f', '#e0562f'], ground: ['#241019', '#0a0409', '#b0392c', '#5e1a20', 15, 'brick'], amb: 'ember', haze: '#ff3a24',
    build: () => [
      { sp: 0.012, fn: (g, cx, t) => blackSun(g, VW * 0.5 - cx * 0.4 + 14, 58, 50, t) },
      { sp: 0.06, w: 640, cv: layer(640, (g, w) => { const r = seeded(44); for (let i = 0; i < 24; i++) tileAt(w, r() * w, 20, x => tower(g, x, 84 + hash(i) * 60, 8 + hash(i + 2) * 12, 210, '#3f0d18', '#b03324', { roof: i % 2 ? 16 + hash(i) * 22 : 0 })); fog(g, w, 134, 200, '#7a1c1e'); }) },
      { sp: 0.16, fn: (g, cx, t) => { for (let i = 0; i < 9; i++) { const x = mod(i * 77 - cx, VW + 90) - 45, y = 58 + hash(i) * 80 + Math.sin(t * 0.013 + i) * 6, s = 5 + hash(i + 7) * 12; poly(g, [x - s, y, x - s * 0.5, y - s * 0.5, x + s * 0.8, y - s * 0.4, x + s, y + 2, x + s * 0.2, y + s * 1.2, x - s * 0.4, y + s * 0.7], '#1d0810'); limb(g, x - s * 0.5, y - s * 0.5, x + s * 0.8, y - s * 0.4, 1, '#d8472c'); } } },
      { sp: 0.26, w: 700, cv: layer(700, (g, w) => { const c = '#1f0811', l = '#8e2620'; for (let i = 0; i < 9; i++) tileAt(w, i * 78 + 20, 40, x => tower(g, x, 62 + hash(i + 6) * 66, 18 + hash(i) * 18, 220, c, l, { roof: i % 3 ? 0 : 34, win: i % 2 ? '#ff5a30' : 0 })); box(g, 0, 156, w, 90, c); fog(g, w, 164, 214, '#4a1017'); }) },
      { sp: 0.38, fn: (g, cx, t) => army(g, cx, 1, 178, 46, '#120509', '#ff5a30', t, -0.18) },
      { sp: 0.6, w: 600, cv: layer(600, (g, w) => { const c = '#0e0408', l = '#5a1518'; for (let i = 0; i < 5; i++) tileAt(w, i * 120 + 30, 50, x => { box(g, x, 60 + hash(i) * 60, 16, 170, c); box(g, x, 60 + hash(i) * 60, 1, 170, l); box(g, x - 4, 56 + hash(i) * 60, 24, 7, c); if (i % 2) poly(g, [x + 16, 80, x + 62, 66, x + 64, 74, x + 16, 92], c); }); }) },
    ],
  },
  camp: {
    sky: ['#050816', '#0b132b', '#15233f', '#243a57', '#3b5670', '#56707e'], ground: ['#1b2430', '#090d16', '#3d4d52', '#28363e', 7, 'soil'], amb: 'spark', haze: '#ff9a4a',
    build: () => [
      { sp: 0, fn: (g, cx, t) => { for (let i = 0; i < 130; i++) box(g, hash(i) * 520, hash(i + 90) * 254 - 124, 1, 1, Math.sin(t / 26 + i * 3) > 0.5 ? '#ffffff' : '#7d93b5'); } },
      { sp: 0.05, w: 640, cv: layer(640, (g, w) => { fillRidge(g, ridge(w, 158, 58, 19, 1), '#1b2c45', '#35506b'); fog(g, w, 130, 176, '#2c435a'); }) },
      { sp: 0.1, w: 600, cv: layer(600, (g, w) => { const r = seeded(12); for (let i = 0; i < 40; i++) { const h = 26 + r() * 44; tileAt(w, r() * w, 14, x => { for (let k = 0; k < 4; k++) poly(g, [x - 12 + k * 2, 186 - k * h * 0.2, x, 186 - h * 0.45 - k * h * 0.2, x + 12 - k * 2, 186 - k * h * 0.2], '#0f1a2a'); }); } box(g, 0, 180, w, 60, '#0f1a2a'); }) },
    ],
  },
  dawn: {
    sky: ['#4577ab', '#7fb0d0', '#bcd9dc', '#f6e3b4', '#ffd391', '#ffc27a'], ground: ['#6a7f42', '#33502f', '#b6cf6a', '#8aa84f', 9, 'soil'], amb: 'petal', haze: '#ffe9b0',
    build: () => [
      { sp: 0.01, fn: (g, cx, t) => { const x = VW * 0.6 - cx; glow(g, x, 84, 150, '#ffdc80', 0.9); for (let i = 0; i < 20; i++) { const a = (i / 20) * TAU + t * 0.002; limb(g, x + Math.cos(a) * 30, 84 + Math.sin(a) * 30, x + Math.cos(a) * (38 + (i % 2) * 8), 84 + Math.sin(a) * (38 + (i % 2) * 8), 2, '#fff3c4', 1); } ell(g, x, 84, 25, 25, '#fff6d6'); ell(g, x, 84, 22, 22, '#ffd75e'); } },
      { sp: 0.03, w: 640, cv: layer(640, (g, w) => { fillRidge(g, ridge(w, 156, 50, 23, 1), '#8fb0b4', '#fff0c8', 4); fog(g, w, 128, 170, '#e2dcae'); }) },
      { sp: 0.08, w: 700, cv: layer(700, (g, w) => { fillRidge(g, ridge(w, 172, 26, 6, 0), '#8fae66', '#dbe38c'); for (let k = 0; k < 6; k++) tower(g, 440 + k * 13, 118 + hash(k) * 22, 8, 180, '#b9b08c', '#fff2c8', { roof: k % 2 ? 14 : 0, win: '#7a6a58' }); }) },
      { sp: 0.2, w: 640, cv: layer(640, (g, w) => { fillRidge(g, ridge(w, 186, 18, 14, 0), '#6f9250', '#b9cf70'); const r = seeded(3); for (let i = 0; i < 12; i++) tileAt(w, r() * w, 24, x => { const y = 178; limb(g, x, y, x + 2, y - 16, 3, '#5c4a3c'); for (let k = 0; k < 6; k++) ell(g, x + Math.cos(k * 1.1) * 10, y - 22 + Math.sin(k * 1.7) * 6, 8, 6, k % 2 ? '#fbe3e4' : '#f3c3cb'); ell(g, x - 3, y - 26, 6, 4, '#fffafa'); }); }) },
    ],
  },
};
const themeReady = {};
function getTheme(id) {
  if (!themeReady[id]) { const T = THEMES[id]; themeReady[id] = { ...T, skyCv: skyCanvas(T.sky), layers: T.build(), tile: groundTile(...T.ground) }; }
  return themeReady[id];
}
function drawBack(g, id, cam, t) {
  const T = getTheme(id), oy = VH - GH;
  g.drawImage(T.skyCv, 0, oy - LY - cam.y * 0.3);
  if (VW > 512) g.drawImage(T.skyCv, 512, oy - LY - cam.y * 0.3);
  for (const L of T.layers) {
    const dy = Math.round(oy - cam.y * (0.3 + 0.7 * L.sp));
    if (L.cv) { let x = -Math.round(mod(cam.x * L.sp, L.w)); for (; x < VW; x += L.w) g.drawImage(L.cv, x, dy - LY); }
    else { g.save(); g.translate(0, dy); L.fn(g, cam.x * L.sp, t); g.restore(); }
  }
}
function drawGround(g, id, segs, plats, cam) {
  const T = getTheme(id), [body, dark, top, top2] = T.ground;
  for (const [x0, x1, y] of segs) {
    if (x1 < cam.x || x0 > cam.x + VW) continue;
    const a = Math.max(x0, Math.floor(cam.x)), b = Math.min(x1, Math.ceil(cam.x + VW) + 1);
    for (let x = a; x < b;) { const o = mod(x, 96), w = Math.min(96 - o, b - x); g.drawImage(T.tile, o, 0, w, 130, x, y, w, 130); x += w; }
    if (x0 >= cam.x) { box(g, x0, y, 2, 130, top2); box(g, x0 + 2, y + 3, 3, 130, dark); }
    if (x1 <= cam.x + VW) box(g, x1 - 3, y + 3, 3, 130, dark);
  }
  for (const [x, y, w] of plats) {
    if (x + w < cam.x || x > cam.x + VW) continue;
    poly(g, [x, y, x + w, y, x + w - 7, y + 9, x + w * 0.6, y + 14, x + w * 0.3, y + 10, x + 6, y + 8], body);
    box(g, x + 3, y + 6, w - 8, 2, dark); box(g, x, y, w, 3, top); box(g, x + 1, y + 3, w - 2, 1, top2);
  }
}

/* ── 소품 ───────────────────────────────────── */
function drawProp(g, p, t, theme) {
  const [k, x, y = 180] = p, dk = THEMES[theme].ground[1], md = THEMES[theme].ground[0], tp = THEMES[theme].ground[2];
  switch (k) {
    case 'torch': limb(g, x, y, x, y - 26, 2, dk); box(g, x - 3, y - 29, 7, 4, md); flame(g, x, y - 29, 8, t + x); break;
    case 'banner': box(g, x, y - 58, 2, 58, dk); { const s = Math.sin(t * 0.05 + x) * 2; poly(g, [x + 2, y - 57, x + 24, y - 55 + s, x + 21, y - 40, x + 24, y - 22 + s, x + 13, y - 28, x + 2, y - 20], '#8a2230'); ell(g, x + 12, y - 42, 5, 5, '#1a0a10'); } break;
    case 'grave': box(g, x - 5, y - 15, 11, 15, md); box(g, x - 4, y - 17, 9, 2, md); box(g, x - 5, y - 15, 1, 15, tp); box(g, x, y - 12, 1, 7, dk); box(g, x - 2, y - 10, 5, 1, dk); break;
    case 'swords': for (const d of [-8, 0, 9]) { limb(g, x + d, y, x + d + d * 0.3, y - 20, 1, '#a9b4bd'); limb(g, x + d - 3 + d * 0.25, y - 16, x + d + 4 + d * 0.25, y - 16, 1, dk); } break;
    case 'barrel': box(g, x - 6, y - 15, 13, 15, '#5a3a28'); box(g, x - 6, y - 12, 13, 2, '#2c1c18'); box(g, x - 6, y - 5, 13, 2, '#2c1c18'); box(g, x - 6, y - 15, 2, 15, '#8a5c3c'); break;
    case 'statue': box(g, x - 17, y - 12, 34, 12, md); box(g, x - 17, y - 12, 34, 2, tp); FLASH = mix(md, tp, 0.25); human(g, { x, y: y - 12, f: 1, s: 2.5, arm: -1.3 }, FOE_LOOK.statue); FLASH = null; break;
    case 'bell': { const s = p.swing || 0; box(g, x - 34, y - 104, 8, 104, dk); box(g, x + 26, y - 104, 8, 104, dk); poly(g, [x - 44, y - 104, x, y - 134, x + 44, y - 104], dk); box(g, x - 34, y - 92, 68, 5, dk); const a = Math.sin(t * 0.12) * s * 0.6, q = (u, v) => [x + u * Math.cos(a) - v * Math.sin(a), y - 88 + u * Math.sin(a) + v * Math.cos(a)]; poly(g, [...q(-6, 0), ...q(6, 0), ...q(12, 22), ...q(17, 30), ...q(-17, 30), ...q(-12, 22)], '#8a6a34'); poly(g, [...q(-4, 2), ...q(0, 2), ...q(-3, 28), ...q(-12, 28)], '#e0b866'); ell(g, ...q(0, 33), 4, 4, '#4a3718'); break; }
    case 'gate': box(g, x, y - 170, 60, 170, '#1d1226'); box(g, x, y - 170, 2, 170, '#8a4a44'); for (let i = 0; i < 6; i++) box(g, x + 8 + i * 8, y - 74, 3, 74, '#0c0712'); poly(g, [x + 5, y - 74, x + 30, y - 104, x + 55, y - 74], '#0c0712'); break;
    case 'house': box(g, x - 22, y - 26, 44, 26, dk); poly(g, [x - 28, y - 26, x, y - 48, x + 28, y - 26], md); box(g, x - 12, y - 17, 7, 8, p.lit ? '#ffcf70' : '#0c1414'); if (p.lit) glow(g, x - 8, y - 13, 22, '#ffb040', 0.8); break;
    case 'bones': for (let i = 0; i < 5; i++) limb(g, x + i * 7, y, x + i * 7 + 5, y - 13 + Math.abs(i - 2) * 2, 2, '#d8ddd2'); ell(g, x + 40, y - 4, 5, 4, '#e6e8dc'); box(g, x + 41, y - 5, 2, 2, '#2b4462'); break;
    case 'stump': box(g, x - 8, y - 11, 17, 11, dk); box(g, x - 9, y - 12, 19, 2, tp); limb(g, x - 7, y - 2, x - 14, y, 3, dk); break;
    case 'throne': box(g, x - 16, y - 70, 32, 70, dk); poly(g, [x - 20, y - 66, x - 14, y - 100, x - 6, y - 74, x, y - 112, x + 6, y - 74, x + 14, y - 100, x + 20, y - 66], dk); box(g, x - 20, y - 26, 40, 5, md); box(g, x - 16, y - 70, 1, 70, tp); break;
    case 'wreck': poly(g, [x - 90, y, x - 70, y - 42, x - 10, y - 62, x + 60, y - 40, x + 96, y - 8, x + 96, y], '#2a1020'); for (let i = 0; i < 6; i++) limb(g, x - 74 + i * 28, y, x - 66 + i * 26, y - 40 - (i % 3) * 10, 2, '#7a3038'); flame(g, x - 40, y - 34, 16, t); flame(g, x + 40, y - 30, 20, t + 9); break;
    case 'fire': limb(g, x - 9, y - 1, x + 9, y - 5, 3, '#3a2418'); limb(g, x - 9, y - 5, x + 9, y - 1, 3, '#4c3020'); flame(g, x, y - 4, p.on === false ? 0 : 15, t); break;
    case 'beacon': { const on = p.on; box(g, x - 8, y - 6, 17, 6, md); box(g, x - 8, y - 6, 17, 1, tp); limb(g, x - 5, y - 6, x - 2, y - 19, 2, dk); limb(g, x + 5, y - 6, x + 2, y - 19, 2, dk); box(g, x - 8, y - 24, 17, 6, md); box(g, x - 8, y - 24, 17, 1, tp); if (on) { flame(g, x, y - 23, 14, t); } else box(g, x - 1, y - 26, 3, 2, '#d8683a'); break; }
  }
}
function flame(g, x, y, h, t) {
  if (!h) return;
  glow(g, x, y - h / 2, h * 3.2, '#ff8a36', 0.65 + Math.sin(t * 0.3) * 0.1);
  for (let i = 0; i < 5; i++) {
    const k = i / 4, w = h * 0.42 * (1 - k * 0.75), o = Math.sin(t * 0.21 + i * 1.3) * (1 + i * 0.6), hh = h * (0.75 + 0.25 * Math.sin(t * 0.17 + i));
    ell(g, x + o, y - hh * k, w, h * 0.24, i < 1 ? '#ffe9a8' : i < 2 ? '#ffc04e' : i < 4 ? '#f57a2c' : '#b8361f');
  }
  ell(g, x, y - h * 0.12, h * 0.2, h * 0.16, '#fff8dc');
}
