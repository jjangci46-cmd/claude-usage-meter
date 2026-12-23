'use strict';
/* 인물과 괴물: 관절 좌표를 계산해 블렌더로 그린 부품을 맞춰 붙인다 */

/* 천: 위에서 아래로 어두워지고 주름이 진다 */
function cloth(g, p, col) {
  if (FLASH) { soft(g, p, col); return; }
  let y0 = 1e9, y1 = -1e9; for (let i = 1; i < p.length; i += 2) { y0 = Math.min(y0, p[i]); y1 = Math.max(y1, p[i]); }
  const G = g.createLinearGradient(p[0], y0, p[0], y1); G.addColorStop(0, mix(col, '#ffffff', 0.12)); G.addColorStop(0.5, col); G.addColorStop(1, mix(col, '#06030a', 0.5)); soft(g, p, G);
}
/* 두 마디 팔다리의 가운데 관절. 좌표는 앞(+x), 위(+y) */
function joint(ax, ay, bx, by, l1, l2, side) {
  const dx = bx - ax, dy = by - ay, d = clamp(Math.hypot(dx, dy), 0.1, l1 + l2 - 0.01), a = Math.atan2(dy, dx) + side * Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1));
  return [ax + Math.cos(a) * l1, ay + Math.sin(a) * l1];
}

/* 사람형. o: x,y(발끝) f(방향) s(배율) ph(걸음) mv(이동 0~1) air cr(웅크림) lean arm(무기 팔 각도, 0=앞, 음수=위) wa(무기 각도) */
function human(g, o, k) {
  const s = o.s || 1, f = o.f || 1, X = d => o.x + d * f * s, Y = d => o.y - d * s;
  const mv = o.mv || 0, ph = o.ph || 0, cr = o.cr || 0, ln = o.lean || 0, t = o.t || 0, id = k.id;
  const bob = mv > 0.1 ? Math.abs(Math.cos(ph)) * 1.4 : Math.sin(t / 24) * 0.35;
  const hip = 9.5 - cr * 4 + bob * 0.5, nk = 18.5 - cr * 6 + bob, lx = ln * 4;
  const put = (i, a, b, ang, o2) => piece(g, id, i, X(a), Y(b), ang, f, s, o2);
  const seg = (i, ax, ay, bx, by, L, o2) => put(i, ax, ay, Math.atan2(-(bx - ax), ay - by), { ...o2, sy: clamp(Math.hypot(bx - ax, by - ay) / L, 0.7, 1.25) });
  const leg = (sd, o2) => {
    const p = ph + (sd > 0 ? 0 : Math.PI); let fx, fy;
    if (o.air) { fx = sd > 0 ? 4 : -4; fy = sd > 0 ? 5 : 2; } else { fx = Math.sin(p) * 6.5 * mv + (1 - mv) * sd * 2.2; fy = Math.max(0, Math.cos(p)) * 4.5 * mv; }
    const [kx, ky] = joint(0, hip, fx, fy + 1.1, 4.5, 4.3, 1); seg(6, sd * 0.4, hip, kx, ky, 4.4, o2); seg(7, kx, ky, fx, fy + 1.1, 4.3, o2);
  };
  const sx = lx * 0.9 + 0.4, sy = nk - 2.2;
  const arm = (a, near, o2, hold) => { const hx = sx + Math.cos(a) * 7, hy = sy - Math.sin(a) * 7, bx = sx + (near ? -1 : 1), [ex, ey] = joint(bx, sy, hx, hy, 3.9, 4.2, -1); seg(2, bx, sy, ex, ey, 3.9, o2); if (hold) hold(hx, hy); seg(3, ex, ey, hx, hy, 4.1, o2); return [hx, hy]; };
  if (k.cape) {
    const sw = Math.sin(t / 9) * 1.2 + mv * 4;
    cloth(g, [X(lx + 0.6), Y(nk + 0.8), X(lx - 3.4), Y(nk + 0.4), X(-5.6 - sw), Y(11 - cr * 2), X(-7.4 - sw * 1.2), Y(5 - cr), X(-10 - sw * 1.5), Y(1.2 + mv * 2), X(-5 - sw), Y(2.2 + mv), X(-2 - sw * 0.5), Y(1.6 + mv), X(0.6), Y(hip)], k.cape);
  }
  const back = { grade: 'dark' };
  if (!k.robe) leg(-1, back);
  if (o.arm2 !== undefined) arm(o.arm2, false, back); else if (!k.off) arm(1.25 + Math.sin(ph) * mv * 0.8, false, back);
  if (!k.robe) leg(1);
  put(0, 0, hip, Math.atan2(lx, nk - hip), { sy: (nk - hip) / 9 });
  put(1, lx * 1.05 + 0.2, nk - 0.7, ln * 0.18 + (o.look || 0), { oy: 4 });
  if (k.off === 'shield') { const a = o.arm2 ?? 0.4; put(4, sx + Math.cos(a) * 6.4, sy - 3 - Math.sin(a) * 4, 0); }
  const a = o.arm ?? 0.9, wa = o.wa ?? a - 0.5, w = o.wep ?? k.wep, W = ARM_ROW[w];
  const [px, py] = arm(a, true, undefined, (hx, hy) => { if (W !== undefined) weapon(g, W, X(hx), Y(hy), wa, f, s, LOOK_GRADE[id]); });
  const TX = L => X(px + Math.cos(wa) * L), TY = L => Y(py - Math.sin(wa) * L);
  if (!FLASH) { if (w === 'gun') glow(g, TX(10.5), TY(10.5), 9 * s, '#ff8a30', 0.5 + Math.sin(t / 14) * 0.12); if (w === 'staff') glow(g, TX(17), TY(17), 15 * s, '#7fe8ff', 0.6); if (w === 'great') glow(g, TX(14), TY(14), 17 * s, '#ff4a24', 0.3); if (w === 'bomb' && t % 6 < 3) glow(g, X(px + 2.8), Y(py + 6), 8, '#ffb040', 1); }
  return { neck: [X(lx - 1), Y(nk + 0.4)], hand: [X(px), Y(py)], tip: [TX(13), TY(13)], sh: [X(lx), Y(nk - 2.4)] };
}

/* 네발짐승: 늑대, 말, 사슴 */
function beast(g, o, k) {
  const s = o.s || 1, f = o.f || 1, X = d => o.x + d * f * s, Y = d => o.y - d * s, id = k.id, wolf = id === 'wolf', cell = id === 'stag' ? 44 : 24;
  const mv = o.mv ?? 1, ph = o.ph || 0, up = o.rear || 0, b = Math.sin(ph) * 1.3 * mv, L = k.leg || 9, t = o.t || 0;
  const fr = L + 1 + b + up * 9, bk = L + 1 - b * 0.6, l1 = wolf ? 4.4 : 5.9, l2 = wolf ? 5.1 : 6.2;
  const put = (i, a, c, ang, o2) => piece(g, id, i, X(a), Y(c), ang, f, s, { cell, ...o2 });
  const seg = (i, ax, ay, bx, by, l, o2) => put(i, ax, ay, Math.atan2(-(bx - ax), ay - by), { ...o2, sy: clamp(Math.hypot(bx - ax, by - ay) / l, 0.75, 1.3) });
  const leg = (x, top, p, front, o2) => { const fx = x + Math.sin(p) * 5.5 * mv + (front && up ? 4 : 0), fy = Math.max(0, Math.cos(p)) * 4 * mv + (front ? up * 9 : 0), [kx, ky] = joint(x, top, fx, fy, l1, l2, front ? 1 : -1); seg(front ? 5 : 7, kx, ky, fx, fy, l2, o2); seg(front ? 4 : 6, x, top, kx, ky, l1, o2); };
  const back = { grade: 'dark' };
  leg(-5.6, bk, ph + 3.6, false, back); leg(6.2, fr, ph + 0.7, true, back);
  put(3, -7.4, bk + 3.2, Math.atan2((k.tailUp || 0) - 3 + Math.sin(t / 7) * 1.5, 5 + mv * 3));
  const hd = o.head || 0, nx = 10 + (k.nx || 0), ny = fr + 7 + (k.ny || 0) - hd * 9, bx = wolf ? 5.4 : 5.6, by = fr + (wolf ? 2.6 : 3.4), nl = wolf ? 4.2 : 6.6;
  put(1, bx, by, -Math.atan2(ny - by, nx - bx), { sx: clamp(Math.hypot(nx - bx, ny - by) / nl, 0.7, 1.3) });
  put(0, 0.2, (bk + fr) / 2 + 2.2, -Math.atan2(fr - bk + 0.4, 11.5));
  leg(-6, bk, ph + 3, false); leg(6.4, fr, ph, true);
  put(2, nx - 0.2, ny + 0.4, Math.atan2(2.4 + hd * 2, 5.4) - 0.2, { oy: id === 'stag' ? 8 : 0 });
  return { back: [X(-0.5), Y(fr * 0.5 + bk * 0.5 + 4.6)], head: [X(nx + 3), Y(ny)] };
}

function crow(g, o) {
  const f = o.f, w = Math.sin(o.t * 0.35) * 9, { x, y } = o, q = (...p) => p.map((v, i) => (i % 2 ? y + v : x + v * f));
  soft(g, q(0, -1, -8, -w * 0.9 - 2, -17, -w, -13, 1 - w * 0.4, -5, 2), '#322b3a'); soft(g, q(-6, -1, -13, -1, -15, 2, -7, 2), '#120e18');
  ell(g, x, y, 5.4, 2.9, '#1d1824'); ell(g, x + 5 * f, y - 1.8, 2.4, 2.1, '#1d1824'); poly(g, q(6.6, -2.6, 10.6, -1, 6.6, -0.6), '#c89a4a');
  soft(g, q(3, -1, -3, -w * 1.3 - 2, -11, -w * 1.5, -9, -w * 0.5, -4, 1), '#17121d'); ell(g, x + 5.6 * f, y - 2.2, 0.6, 0.6, '#ff5a30'); if (!FLASH) glow(g, x + 5.6 * f, y - 2.2, 4, '#ff5a30', 0.8);
}

const FOE_LOOK = {
  hero: { head: 'hair', hair: '#ece6da', skin: '#e2b490', body: '#33507f', body2: '#3f6196', coat: '#2a4069', leg: '#2a2b3c', leg2: '#1d1e2c', boot: '#5a3b2a', trim: '#d9a94c', eye: '#ff8a3c', wep: 'sword' },
  soldier: { head: 'helm', metal: '#5a5566', trim: '#9a8f9c', eye: '#ff5a2e', skin: '#5a5566', body: '#3b3340', body2: '#5a5566', leg: '#2a2430', boot: '#1c1820', cape: '#7d2430', wep: 'sword' },
  rifle: { head: 'hat', metal: '#4a2a30', trim: '#c8963e', eye: '#ff5a2e', skin: '#7a6a62', body: '#6a2a30', body2: '#82343a', coat: '#541f27', leg: '#2a2430', boot: '#1c1820', wep: 'musket' },
  shield: { head: 'helm', metal: '#75808c', trim: '#c5ccd2', eye: '#ff5a2e', skin: '#5a5566', body: '#3d4450', body2: '#66707c', leg: '#2a2f3a', boot: '#1c1820', wep: 'spear', off: 'shield' },
  bomber: { head: 'hood', metal: '#7a5a2c', trim: '#c8963e', eye: '#ffd040', skin: '#7a6a62', body: '#5a4426', body2: '#7a5a2c', leg: '#33291f', boot: '#1c1820', wep: 'bomb' },
  mage: { head: 'hood', metal: '#4a2f5c', trim: '#c8963e', eye: '#7fe0ff', skin: '#8a7a92', body: '#3a2450', body2: '#4a2f5c', robe: 1, wep: 'staff' },
  brute: { head: 'helm', metal: '#4c4650', trim: '#c86a3a', eye: '#ffb040', skin: '#7a5a50', body: '#5a3a34', body2: '#7a5a50', leg: '#33262c', boot: '#1c1820', cape: '#3a2028', wep: 'hammer' },
  captain: { head: 'hair', hair: '#8f8a86', skin: '#cf9f80', body: '#33507f', body2: '#3f6196', coat: '#2a4069', leg: '#2a2b3c', boot: '#5a3b2a', trim: '#d9a94c', eye: '#fff', wep: 'sword', cape: '#8a2230' },
  king: { head: 'king', hair: '#e6e2da', skin: '#d0a68a', body: '#7a2433', body2: '#8f2f3e', coat: '#5c1826', leg: '#33262c', boot: '#3a2a22', trim: '#e8b84a', cape: '#5c1826', wep: 'none' },
  mirel: { head: 'girl', hair: '#8c4a2c', skin: '#efc3a0', body: '#5f7f56', body2: '#7a9a6c', coat: '#4c6a48', leg: '#4a3a34', boot: '#6a4630', trim: '#f0d27a', wep: 'none' },
  roen: { head: 'hair', hair: '#2c1c20', skin: '#c08a68', body: '#8a3a30', body2: '#a84a3a', coat: '#6a2a28', leg: '#2e2430', boot: '#241a1c', trim: '#f0c060', cape: '#d8a040', wep: 'spear' },
  ian: { head: 'mask', hair: '#1c1822', metal: '#2a2430', skin: '#3a3440', body: '#231f2c', body2: '#35303f', coat: '#1a1722', leg: '#1d1a26', boot: '#121018', trim: '#b8282c', eye: '#ff4030', cape: '#4a1420', wep: 'sword' },
  ianFace: { head: 'hair', hair: '#d8d0c4', skin: '#e2b490', body: '#231f2c', body2: '#35303f', coat: '#1a1722', leg: '#1d1a26', boot: '#121018', trim: '#b8282c', eye: '#ff4030', cape: '#4a1420', wep: 'none' },
  valok: { head: 'crown', hair: '#4a4048', metal: '#3a2c38', skin: '#a88878', body: '#2c1a24', body2: '#46303c', coat: '#1c1018', leg: '#1d1420', boot: '#120c14', trim: '#d8472c', eye: '#ff5a30', cape: '#8a1c20', wep: 'great' },
  statue: { cape: '#8d8780', wep: 'sword' },
  villager: { head: 'hair', hair: '#5a4030', skin: '#d8a888', body: '#7a6a50', body2: '#8a7a5c', coat: '#5f5240', leg: '#3a3430', boot: '#2a221e', trim: '#c8b080', wep: 'none' },
  wolf: { body: '#59606a', dark: '#363b45', lit: '#9aa3aa', mane: '#2b2f38', eye: '#ff5a2e', jaw: 1, girth: 6, neck: 5, ny: -4, nx: 1, tail: 3, tailUp: 4 },
  horse: { body: '#6a4634', dark: '#432b24', lit: '#a87650', mane: '#231618', eye: '#1a1010', leg: 11, girth: 7.5, neck: 4.4, ny: 2, tail: 3, hw: 3.4 },
  dhorse: { body: '#3a3240', dark: '#221d28', lit: '#6a5f70', mane: '#7d2430', eye: '#ff5a2e', leg: 11, girth: 7.5, neck: 4.4, ny: 2, tail: 3, hw: 3.4 },
  stag: { body: '#3c4448', dark: '#22282c', lit: '#8fa39c', mane: '#1c2226', eye: '#ff6a30', leg: 11, lw: 1.8, girth: 6.8, neck: 3.4, ny: 3, tail: 2, tailUp: 4, antler: '#d9cfae', antler2: '#8f8a78' },
};

for (const n in FOE_LOOK) FOE_LOOK[n].id = n; // 부품판 이름

/* 주인공의 붉은 목도리: 사슬처럼 이어진 점 */
function makeScarf(x, y) { return Array.from({ length: 8 }, (_, i) => ({ x: x - i * 3, y })); }
function moveScarf(s, x, y, f, wind, t) {
  if (Math.hypot(s[0].x - x, s[0].y - y) > 40) s.forEach((p, i) => { p.x = x - f * i * 3; p.y = y + i; }); // 순간이동하면 함께 옮긴다
  s[0].x = x; s[0].y = y;
  for (let i = 1; i < s.length; i++) {
    const p = s[i], q = s[i - 1];
    p.x += -f * 0.55 - wind; p.y += 0.32 + Math.sin(t * 0.13 - i * 0.8) * 0.55;
    const dx = p.x - q.x, dy = p.y - q.y, d = Math.hypot(dx, dy) || 1, L = 3;
    if (d > L) { p.x = q.x + (dx / d) * L; p.y = q.y + (dy / d) * L; }
  }
}
function drawScarf(g, s) {
  const line = (w, col, dy) => { g.strokeStyle = FLASH || col; g.lineCap = g.lineJoin = 'round'; for (let i = 1; i < s.length; i++) { g.lineWidth = w * (1 - i * 0.045); g.beginPath(); g.moveTo(s[i - 1].x, s[i - 1].y + dy); g.lineTo(s[i].x, s[i].y + dy); g.stroke(); } };
  line(3.6, '#8f1a22', 0.3); line(2.6, '#d42c2e', 0); line(0.8, '#ff6a56', -0.7);
}

/* ── 거대 보스 ─────────────────────────────── */
function giantArm(g, x0, y0, x1, y1, bend, how) {
  const mx = (x0 + x1) / 2 + bend, my = Math.min(y0, y1) + Math.abs(y1 - y0) * 0.3 + 10;
  bone(g, 'giant', [184, 0, 48, 80], 208, 20, 40, x0, y0, mx, my, 1.15, how); bone(g, 'giant', [232, 0, 48, 80], 256, 20, 38, mx, my, x1, y1, 1.15, how);
}
function drawGiant(g, e, t) {
  const x = e.x, y = 176, b = Math.sin(t / 30) * 2 + (e.sink || 0), hot = e.hot || 0, nod = e.nod || 0;
  giantArm(g, x + 30, y - 106 + b, e.f2.x, e.f2.y - 10, 26, 'dark'); bit(g, 'giant', [280, 0, 64, 64], 312, 32, e.f2.x, e.f2.y, 0, 0.98, 0.98, 'dark');
  bit(g, 'giant', [0, 0, 120, 200], 56, 160, x, y + b); bit(g, 'giant', [120, 0, 64, 64], 152, 52, x - 2, y - 122 + b + nod, Math.sin(t / 60) * 0.03);
  if (!FLASH) { glow(g, x - 6, y - 84 + b, 34 + hot * 34 + Math.sin(t / 8) * 3, '#ff7a2a', 0.75 + hot * 0.25); for (const q of [-11, 4]) glow(g, x + q, y - 136 + b + nod, 13 + hot * 9, '#ff6a20', 0.7 + hot * 0.3); if (hot > 0.05) glow(g, x - 4, y - 125 + b + nod, 30 * hot, '#ffb050', hot); }
  giantArm(g, x - 36, y - 108 + b, e.f1.x, e.f1.y - 10, -20); bit(g, 'giant', [280, 0, 64, 64], 312, 32, e.f1.x, e.f1.y, 0, 1.12, 1.12);
}
function drawValokGiant(g, e, t) {
  const x = e.x, y = e.y0 + Math.sin(t / 34) * 3, h = e.hot || 0;
  bit(g, 'god', [0, 0, 280, 280], 140, 90, x, y);
  if (!FLASH) { for (const s of [-1, 1]) glow(g, x + s * 15, y + 7, 20 + h * 26, '#ff4a1c', 0.8 + h * 0.2); glow(g, x, y + 104, 34 + Math.sin(t / 12) * 4, '#ff4a1c', 0.8); if (h > 0.05) glow(g, x, y + 32, 40 * h, '#ff7a30', h); }
  for (const [F, s] of [[e.f1, -1], [e.f2, 1]]) {
    const sx = x + s * 88, sy = y + 66, wx = F.x, wy = F.y - 25, ex = (sx + wx) / 2 + s * 24, ey = Math.min(sy, wy) - 26, R = [288, 160, 56, 110];
    bone(g, 'god', R, 316, 180, 58, sx, sy, ex, ey, 1.15, 'dark'); bone(g, 'god', R, 316, 180, 60, ex, ey, wx, wy, 1.05);
    bit(g, 'god', F.open ? [280, 72, 72, 80] : [280, 0, 72, 72], 316, F.open ? 112 : 36, F.x, F.y, 0, s * 1.02, 1.02);
  }
}
function drawDragon(g, e, t) {
  const S = e.sp, n = S.length, f = e.f, a = e.ha || 0, h = S[0], R = (u, v) => [h.x + (u * Math.cos(a) - v * Math.sin(a)) * f, h.y + u * Math.sin(a) + v * Math.cos(a)];
  const wing = (sd, how) => { const p = S[4], fl = Math.sin(t / 13 - (sd < 0 ? 0.35 : 0)) * 30 * (e.flap ?? 1); bit(g, 'serion', [248, 0, 116, 96], 352, 74, p.x + (sd < 0 ? f * 7 : 0), p.y - 2, -0.1 + fl * 0.006, f * 1.12, Math.max(0.3, (56 + fl) / 56) * (sd < 0 ? 0.92 : 1.08), how); };
  wing(-1, 'dark');
  for (let i = n - 1; i > 0; i--) {
    const p = S[i], q = S[i - 1], w = i < 9 ? 1.02 - i * 0.02 : Math.max(0.26, 0.96 - (i - 8) * 0.075), an = Math.atan2(q.y - p.y, (q.x - p.x) * f || 0.001);
    if (i > 2 && i < 9) bit(g, 'serion', [212, 0, 36, 40], 232, 6, p.x, p.y + 1, an * 0.6, f, 1.08 - Math.abs(i - 5) * 0.13);
    bit(g, 'serion', [180, 0, 32, 36], 196, 22, p.x, p.y, an, f * w * 1.08, w);
  }
  if (!FLASH) glow(g, S[5].x, S[5].y + 9, 26, '#58c8ff', 0.8 + Math.sin(t / 10) * 0.2);
  wing(1);
  const J = e.jaw || 0, q = R(-11, 6); bit(g, 'serion', [96, 0, 84, 56], 132, 38, q[0], q[1], (a + J * 0.42), f, 1); const k = R(-1, 8); bit(g, 'serion', [0, 0, 96, 56], 52, 40, k[0], k[1], a - J * 0.06, f, 1);
  if (!FLASH) { const c = e.calm ? '#ffcf70' : '#5fd8ff', E = R(5, -4); glow(g, ...E, 13, c, 1); ell(g, ...E, 1.1, 1.1, '#ffffff'); if (J > 0.3 && !e.calm) glow(g, ...R(20, 6), 30 * J, '#8fe8ff', J * 0.9); }
}
function drawAirship(g, e, t) {
  const x = e.x, y = e.y + Math.sin(t / 26) * 3, hurt = 1 - e.hp / e.max;
  bit(g, 'airship', [0, 0, 260, 112], 118, 44, x, y, Math.sin(t / 40) * 0.008);
  if (!FLASH) { for (let i = 0; i < 6; i++) glow(g, x - 37 + i * 15, y + 39, 11, '#ffb050', 0.6); g.save(); g.globalAlpha = 0.5; ell(g, x + 68, y + 39, 1.6, 15, '#c8b4b8'); g.restore(); const p = Math.sin(t * 0.9) * 15; limb(g, x + 68, y + 39 - p, x + 68, y + 39 + p, 1.6, '#e8d8d4'); }
  for (let i = 0; i < hurt * 6; i++) flame(g, x - 70 + i * 29, y - 12 + hash(i) * 26, 10 + hash(i + 3) * 8, t + i * 7);
}
