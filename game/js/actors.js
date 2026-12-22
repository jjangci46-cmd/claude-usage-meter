'use strict';
/* 인물과 괴물: 관절 좌표를 계산해 저해상도 도형으로 그린다 */

/* 사람형. o: x,y(발끝) f(방향) s(배율) ph(걸음) mv(이동 0~1) air cr(웅크림) lean arm(무기 팔 각도, 0=앞, 음수=위) wa(무기 각도) */
function human(g, o, k) {
  const s = o.s || 1, f = o.f || 1, X = d => o.x + d * f * s, Y = d => o.y - d * s, W = n => Math.max(1, n * s);
  const mv = o.mv || 0, ph = o.ph || 0, cr = o.cr || 0, ln = o.lean || 0, t = o.t || 0;
  const bob = mv > 0.1 ? Math.abs(Math.cos(ph)) * 1.4 : Math.sin(t / 24) * 0.5;
  const hip = 9.5 - cr * 4 + bob * 0.5, nk = 18.5 - cr * 6 + bob, lx = ln * 4;
  const leg = (sd, col, boot) => {
    const p = ph + (sd > 0 ? 0 : Math.PI);
    let fx, fy;
    if (o.air) { fx = sd > 0 ? 4 : -4; fy = sd > 0 ? 5 : 2; }
    else { fx = Math.sin(p) * 6.5 * mv + (1 - mv) * sd * 2.4; fy = Math.max(0, Math.cos(p)) * 4.5 * mv; }
    const kx = fx * 0.5 + 1.6, ky = (hip + fy) / 2 + 0.6;
    limb(g, X(0), Y(hip), X(kx), Y(ky), W(3), col); limb(g, X(kx), Y(ky), X(fx), Y(fy + 2), W(2.6), col);
    box(g, X(fx) - (f > 0 ? 1 : 3) * s, Y(fy + 2.6), W(4), W(2.6), boot);
  };
  const arm = (a, col, hand) => { const sx = lx * 0.9 + 0.4, sy = nk - 2.4, hx = sx + Math.cos(a) * 7, hy = sy - Math.sin(a) * 7; limb(g, X(sx), Y(sy), X(hx), Y(hy), W(2.8), col, W(2.2)); box(g, X(hx) - W(1), Y(hy) - W(1), W(2), W(2), hand); return [hx, hy]; };
  if (k.cape) {
    const sw = Math.sin(t / 9) * 1.2 + mv * 4;
    poly(g, [X(lx - 1), Y(nk + 1), X(lx - 4), Y(nk - 1), X(-6 - sw), Y(6 - cr * 2), X(-9 - sw * 1.4), Y(1.5 + mv * 2), X(-3 - sw * 0.6), Y(2 + mv), X(1), Y(hip)], k.cape);
  }
  if (!k.robe) leg(-1, k.leg2 || k.leg, k.boot);
  if (o.arm2 !== undefined) { const h = arm(o.arm2, k.body2, k.skin); if (k.off === 'shield') { box(g, X(h[0]) - W(2), Y(nk + 1), W(4), W(17), k.metal); box(g, X(h[0]) - W(2), Y(nk + 1), W(1), W(17), k.trim); box(g, X(h[0]) - W(1), Y(nk - 6), W(2), W(4), k.eye); } }
  if (!k.robe) leg(1, k.leg, k.boot);
  if (k.robe) poly(g, [X(lx - 3), Y(nk), X(lx + 3), Y(nk), X(5 + Math.sin(t / 11)), Y(3), X(2), Y(0.5), X(-1), Y(3), X(-4), Y(0), X(-6 + Math.sin(t / 9)), Y(4)], k.body);
  else {
    poly(g, [X(lx - 3.6), Y(nk), X(lx + 3.4), Y(nk), X(3), Y(hip - 0.8), X(-3), Y(hip - 0.8)], k.body);
    if (k.coat) { const sw = mv * 3 + Math.sin(t / 10) * 0.6; poly(g, [X(-3.4), Y(hip + 2), X(2.4), Y(hip + 2), X(1.8), Y(hip - 5), X(-2 - sw), Y(hip - 6 + mv), X(-5.4 - sw), Y(hip - 5 + mv * 2)], k.coat); }
    box(g, Math.min(X(-3), X(3)), Y(hip + 1.4), W(6), W(1), k.trim);
    limb(g, X(lx - 2.6), Y(nk - 1), X(2), Y(hip + 2), W(1), k.trim);
  }
  /* 머리 */
  const hx = lx * 1.25 + 0.4, hy = nk + 3.4;
  const H = (a, b, w, h, c) => box(g, f > 0 ? X(hx + a) : X(hx + a + w), Y(hy + b), W(w), W(h), c);
  if (k.head === 'hair') { H(-3, 3, 6, 6, k.skin); H(-4, 4.4, 7, 3, k.hair); H(-4.4, 3, 3, 5, k.hair); H(1.4, 3.4, 2, 1.4, k.hair); H(1.2, 0.8, 1, 1.4, '#1a1420'); }
  if (k.head === 'girl') { H(-3, 3, 6, 6, k.skin); H(-4, 4.6, 8, 3.4, k.hair); H(-5, 3, 3, 8, k.hair); H(1.2, 0.6, 1, 1.4, '#1a1420'); H(-2, 5.4, 4, 1, k.trim); }
  if (k.head === 'helm') { H(-3.4, 3.8, 7, 7, k.metal); H(-3.4, 3.8, 7, 1.4, k.trim); H(-1, 0.9, 4.6, 1.4, k.eye); poly(g, [X(hx - 1.4), Y(hy + 3.6), X(hx), Y(hy + 8), X(hx + 1.4), Y(hy + 3.6)], k.metal); }
  if (k.head === 'hat') { H(-3, 2.6, 6, 6, '#1a1218'); H(1, 0.8, 1.6, 1, k.eye); H(-6, 4, 12, 2, k.metal); H(-3, 6.4, 6, 3, k.metal); H(-3, 4.8, 6, 1, k.trim); }
  if (k.head === 'hood') { poly(g, [X(hx - 4.4), Y(hy - 3.4), X(hx - 3.6), Y(hy + 3), X(hx - 1), Y(hy + 6), X(hx + 3), Y(hy + 3.6), X(hx + 3.8), Y(hy - 2.6)], k.metal); H(-0.4, 2, 3.6, 4, '#0c0810'); H(1, 0.8, 1.6, 1.2, k.eye); }
  if (k.head === 'mask') { H(-3.6, 4, 7.4, 7.4, k.hair); H(-0.6, 3, 4, 6, '#f2eee4'); H(1.2, 1, 1.6, 1.2, k.eye); H(1.4, -1, 1, 2, '#b8282c'); }
  if (k.head === 'crown') { H(-3.2, 3, 6.6, 6.4, k.skin); H(-3.6, -0.6, 6.6, 4.4, k.hair); H(1, 1, 1.4, 1.2, k.eye); for (const [a, h] of [[-3, 5], [-1, 8], [1, 8], [3, 5]]) poly(g, [X(hx + a - 1), Y(hy + 2.6), X(hx + a), Y(hy + 3 + h), X(hx + a + 1.2), Y(hy + 2.6)], '#120a10'); H(-3.8, 3.6, 7.6, 1.8, '#1d1018'); }
  if (k.head === 'king') { H(-3, 3, 6, 6, k.skin); H(-3.4, 0, 6.6, 6, k.hair); H(1, 1.4, 1.2, 1, '#1a1420'); H(-3.2, 4.6, 6.6, 2, '#e8b84a'); for (const a of [-2.6, 0, 2.6]) H(a - 0.5, 6.4, 1.4, 2, '#e8b84a'); }
  /* 앞팔과 무기 */
  const a = o.arm ?? 0.9, wa = o.wa ?? a - 0.5, [px, py] = arm(a, k.body2, k.skin);
  const w = o.wep ?? k.wep, TX = L => X(px + Math.cos(wa) * L), TY = L => Y(py - Math.sin(wa) * L);
  if (w === 'sword') { limb(g, TX(-2), TY(-2), TX(17), TY(17), W(2), '#b9c6d4', W(1)); limb(g, TX(3), TY(3), TX(16), TY(16), 1, '#ffffff'); box(g, TX(2) - W(1.5), TY(2) - W(1.5), W(3), W(3), k.trim); }
  if (w === 'great') { limb(g, TX(-4), TY(-4), TX(26), TY(26), W(3.4), k.metal, W(2)); limb(g, TX(4), TY(4), TX(25), TY(25), 1, k.eye); box(g, TX(3) - W(2.5), TY(3) - W(2.5), W(5), W(5), k.trim); }
  if (w === 'gun') { limb(g, TX(-3), TY(-3), TX(12), TY(12), W(2.4), '#e9dfc4', W(1.8)); limb(g, TX(0), TY(0), TX(11), TY(11), 1, '#fffbea'); box(g, TX(3) - 1, TY(3) - 1, 3, 3, k.eye); }
  if (w === 'musket') { limb(g, TX(-7), TY(-7), TX(17), TY(17), W(2.2), '#4a3228', W(1.4)); limb(g, TX(4), TY(4), TX(18), TY(18), 1, '#a7a0a8'); }
  if (w === 'spear') { limb(g, TX(-12), TY(-12), TX(22), TY(22), W(1.4), '#5c4030'); limb(g, TX(20), TY(20), TX(27), TY(27), W(2.4), '#cfd6dc', 1); }
  if (w === 'staff') { limb(g, TX(-9), TY(-9), TX(15), TY(15), W(1.6), '#3a2a38'); ell(g, TX(17), TY(17), W(3), W(3), k.eye); }
  if (w === 'hammer') { limb(g, TX(-6), TY(-6), TX(17), TY(17), W(1.8), '#5c4030'); const n = [-Math.sin(wa), Math.cos(wa)]; limb(g, X(px + Math.cos(wa) * 18 + n[0] * 5), Y(py - Math.sin(wa) * 18 - n[1] * 5), X(px + Math.cos(wa) * 18 - n[0] * 5), Y(py - Math.sin(wa) * 18 + n[1] * 5), W(6), k.metal); }
  if (w === 'bomb') { ell(g, X(px + 1), Y(py + 2), W(3), W(3), '#2a2028'); box(g, X(px + 1), Y(py + 6), 1, 2, '#ffb040'); }
  return { neck: [X(lx - 1), Y(nk + 0.6)], hand: [X(px), Y(py)], tip: [TX(13), TY(13)], sh: [X(lx), Y(nk - 2.4)] };
}

/* 네발짐승: 늑대, 말, 사슴 */
function beast(g, o, k) {
  const s = o.s || 1, f = o.f || 1, X = d => o.x + d * f * s, Y = d => o.y - d * s, W = n => Math.max(1, n * s);
  const mv = o.mv ?? 1, ph = o.ph || 0, up = o.rear || 0, b = Math.sin(ph) * 1.3 * mv, L = k.leg || 9, t = o.t || 0;
  const fr = L + 1 + b + up * 9, bk = L + 1 - b * 0.6;
  const leg = (x, top, p, c, lift) => { const fx = x + Math.sin(p) * 5.5 * mv + (lift ? 4 : 0), fy = Math.max(0, Math.cos(p)) * 4 * mv + (lift ? up * 9 : 0); limb(g, X(x), Y(top), X((x + fx) / 2 + (x < 0 ? -1 : 1)), Y((top + fy) / 2), W(k.lw || 2.4), c); limb(g, X((x + fx) / 2 + (x < 0 ? -1 : 1)), Y((top + fy) / 2), X(fx), Y(fy + 0.6), W((k.lw || 2.4) * 0.75), c); };
  leg(-6, bk, ph + 3.6, k.dark); leg(6, fr, ph + 0.7, k.dark, up);
  limb(g, X(-8), Y(bk + 3), X(-13 - mv * 2), Y(bk + (k.tailUp || 0) + Math.sin(t / 7) * 1.5), W(k.tail || 2), k.mane, W(1));
  limb(g, X(-5.5), Y(bk + 2), X(6), Y(fr + 2.4), W(k.girth || 6.5), k.body, W((k.girth || 6.5) * 1.05));
  if (s > 2) { ell(g, X(5), Y(fr + 1.6), 4.6 * s, 4.8 * s, k.body); ell(g, X(-5.6), Y(bk + 1.8), 4 * s, 4.1 * s, k.body); for (let i = 0; i < 7; i++) limb(g, X(3 + i), Y(fr - 1), X(2.4 + i * 1.1), Y(fr - 4.6 - (i % 3)), W(0.8), k.mane, 1); }
  limb(g, X(-6), Y(bk + 4.4), X(5), Y(fr + 5), W(1), k.lit);
  leg(-6, bk, ph + 3, k.body); leg(6.4, fr, ph, k.body, up);
  const hd = o.head || 0, nx = 10 + (k.nx || 0), ny = fr + 7 + (k.ny || 0) - hd * 9;
  limb(g, X(6.5), Y(fr + 3), X(nx), Y(ny), W(k.neck || 4), k.body);
  limb(g, X(5), Y(fr + 6), X(nx - 1.6), Y(ny + 2), W(2), k.mane);
  limb(g, X(nx), Y(ny), X(nx + 5.4), Y(ny - 2.4 - hd * 2), W(k.hw || 3), k.body, W((k.hw || 3) * 0.7));
  poly(g, [X(nx - 1), Y(ny + 1), X(nx - 2), Y(ny + 5), X(nx + 1), Y(ny + 1.6)], k.dark);
  box(g, X(nx + 1.4), Y(ny + 0.8), W(1.1), W(1.1), k.eye);
  if (k.jaw) limb(g, X(nx + 1), Y(ny - 2.4), X(nx + 5), Y(ny - 4.4 - hd * 2), W(1), '#e8e0d0');
  if (k.antler) for (const q of [0, 1]) {
    const c = q ? k.antler : k.antler2, d = q * 2.4 - 1.6;
    limb(g, X(nx + d), Y(ny + 2), X(nx - 3 + d), Y(ny + 9), W(1.1), c); limb(g, X(nx - 3 + d), Y(ny + 9), X(nx - 1 + d * 2), Y(ny + 17), W(0.9), c, 1);
    for (const [u, v, a, e] of [[-2, 6, 4, 9], [-3, 9, -9, 13], [-2, 12, 5, 15], [-9, 13, -8, 18], [-1, 15, -5, 19]]) limb(g, X(nx + u + d), Y(ny + v), X(nx + a + d), Y(ny + e), W(0.7), c, 1);
  }
  return { back: [X(-0.5), Y(fr * 0.5 + bk * 0.5 + 4.6)], head: [X(nx + 3), Y(ny)] };
}

function crow(g, o) {
  const f = o.f, w = Math.sin(o.t * 0.35) * 8, { x, y } = o;
  poly(g, [x - 3 * f, y, x - 12 * f, y - w, x - 7 * f, y + 1], '#2c2632'); poly(g, [x + 2 * f, y, x - 4 * f, y - w * 1.3, x - 8 * f, y - w * 0.4], '#191420');
  ell(g, x, y, 5, 3, '#191420'); box(g, x + (f > 0 ? 3 : -6), y - 3, 4, 3, '#191420'); box(g, x + (f > 0 ? 7 : -9), y - 2, 3, 1, '#c89a4a'); box(g, x + 4 * f, y - 2, 1, 1, '#ff5a30');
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
  statue: { head: 'helm', metal: '#888', trim: '#888', eye: '#888', skin: '#888', body: '#888', body2: '#888', leg: '#888', boot: '#888', cape: '#888', wep: 'sword' },
  villager: { head: 'hair', hair: '#5a4030', skin: '#d8a888', body: '#7a6a50', body2: '#8a7a5c', coat: '#5f5240', leg: '#3a3430', boot: '#2a221e', trim: '#c8b080', wep: 'none' },
  wolf: { body: '#59606a', dark: '#363b45', lit: '#9aa3aa', mane: '#2b2f38', eye: '#ff5a2e', jaw: 1, girth: 6, neck: 5, ny: -4, nx: 1, tail: 3, tailUp: 4 },
  horse: { body: '#6a4634', dark: '#432b24', lit: '#a87650', mane: '#231618', eye: '#1a1010', leg: 11, girth: 7.5, neck: 4.4, ny: 2, tail: 3, hw: 3.4 },
  dhorse: { body: '#3a3240', dark: '#221d28', lit: '#6a5f70', mane: '#7d2430', eye: '#ff5a2e', leg: 11, girth: 7.5, neck: 4.4, ny: 2, tail: 3, hw: 3.4 },
  stag: { body: '#3c4448', dark: '#22282c', lit: '#8fa39c', mane: '#1c2226', eye: '#ff6a30', leg: 11, lw: 1.8, girth: 6.8, neck: 3.4, ny: 3, tail: 2, tailUp: 4, antler: '#d9cfae', antler2: '#8f8a78' },
};

/* 주인공의 붉은 목도리: 사슬처럼 이어진 점 */
function makeScarf(x, y) { return Array.from({ length: 8 }, (_, i) => ({ x: x - i * 3, y })); }
function moveScarf(s, x, y, f, wind, t) {
  s[0].x = x; s[0].y = y;
  for (let i = 1; i < s.length; i++) {
    const p = s[i], q = s[i - 1];
    p.x += -f * 0.55 - wind; p.y += 0.32 + Math.sin(t * 0.13 - i * 0.8) * 0.55;
    const dx = p.x - q.x, dy = p.y - q.y, d = Math.hypot(dx, dy) || 1, L = 3;
    if (d > L) { p.x = q.x + (dx / d) * L; p.y = q.y + (dy / d) * L; }
  }
}
function drawScarf(g, s) { for (let i = 1; i < s.length; i++) { limb(g, s[i - 1].x, s[i - 1].y, s[i].x, s[i].y, i < 5 ? 3 : 2, i % 3 ? '#d8352e' : '#a8242a'); } }

/* ── 거대 보스 ─────────────────────────────── */
function drawFist(g, x, y, r, c, open) {
  ell(g, x, y, r, r * 0.86, c.b); poly(g, [x - r, y - 2, x - r * 0.6, y - r * 0.8, x + r * 0.5, y - r * 0.86, x + r * 0.9, y - r * 0.3, x, y - r * 0.4], c.l);
  for (let i = 0; i < 4; i++) { const q = x - r * 0.8 + i * r * 0.52; box(g, q, y + r * (open ? 0.5 : 0.1), r * 0.42, r * (open ? 1 : 0.62), i % 2 ? c.b : c.m); box(g, q, y + r * (open ? 0.5 : 0.1), 1, r * 0.6, c.l); }
  box(g, x - r * 0.9, y + r * 0.1, r * 1.8, 1, c.d);
}
function drawArm(g, x0, y0, x1, y1, w, c, bend) {
  const mx = (x0 + x1) / 2 + bend, my = Math.min(y0, y1) + Math.abs(y1 - y0) * 0.3;
  limb(g, x0, y0, mx, my, w, c.b, w * 0.8); limb(g, mx, my, x1, y1, w * 0.8, c.m, w * 0.62); limb(g, x0 - w * 0.3, y0, mx - w * 0.3, my, 2, c.l); ell(g, mx, my, w * 0.52, w * 0.52, c.d); ell(g, mx, my, w * 0.3, w * 0.3, c.l);
}
const STONE = { b: '#4b3f50', m: '#3a3042', d: '#1e1828', l: '#9a6a5c' };
function drawGiant(g, e, t) {
  const x = e.x, y = 176, b = Math.sin(t / 30) * 2 + (e.sink || 0), c = STONE, hot = e.hot || 0;
  drawArm(g, x + 24, y - 104 + b, e.f2.x, e.f2.y - 6, 20, { ...c, b: c.m, m: c.d }, 26); drawFist(g, e.f2.x, e.f2.y, 16, { ...c, b: c.m });
  poly(g, [x - 40, y - 112 + b, x - 18, y - 128 + b, x + 30, y - 126 + b, x + 50, y - 108 + b, x + 42, y - 48 + b, x + 30, y + 30, x - 24, y + 30, x - 30, y - 50 + b], c.b);
  poly(g, [x - 40, y - 112 + b, x - 18, y - 128 + b, x + 30, y - 126 + b, x + 24, y - 118 + b, x - 14, y - 118 + b, x - 34, y - 100 + b], c.l);
  poly(g, [x + 10, y - 60 + b, x + 42, y - 48 + b, x + 30, y + 30, x + 2, y + 30], c.m);
  for (let i = 0; i < 5; i++) limb(g, x - 28 + i * 3, y - 44 + i * 13 + b, x + 34 - i * 2, y - 42 + i * 13 + b, 1, c.d);
  for (const [a, h] of [[-30, 14], [-18, 20], [22, 18], [36, 12]]) poly(g, [x + a - 5, y - 118 + b, x + a, y - 122 - h + b, x + a + 6, y - 116 + b], c.m);
  const fire = mix('#ff6a24', '#fff2c0', hot);
  ell(g, x - 6, y - 84 + b, 17, 17, c.d); ell(g, x - 6, y - 84 + b, 13, 13, '#7a2018'); ell(g, x - 6 + Math.sin(t / 8), y - 84 + b, 10, 10, fire); ell(g, x - 7, y - 85 + b, 5, 5, '#fff6d0');
  for (let i = -1; i < 2; i++) box(g, x - 6 + i * 8, y - 99 + b, 2, 30, c.d);
  const hy = y - 138 + b + (e.nod || 0);
  poly(g, [x - 18, hy + 14, x - 20, hy - 4, x - 10, hy - 16, x + 12, hy - 15, x + 20, hy, x + 17, hy + 15], c.b); poly(g, [x - 20, hy - 4, x - 10, hy - 16, x + 12, hy - 15, x + 6, hy - 10, x - 9, hy - 10, x - 16, hy], c.l);
  box(g, x - 15, hy - 2, 9, 4, fire); box(g, x + 1, hy - 2, 8, 4, fire); box(g, x - 12, hy + 7, 20, 3 + hot * 5, hot ? fire : c.d);
  drawArm(g, x - 34, y - 104 + b, e.f1.x, e.f1.y - 6, 22, c, -20); drawFist(g, e.f1.x, e.f1.y, 18, c);
}
function drawValokGiant(g, e, t) {
  const c = { b: '#2c1420', m: '#1e0d16', d: '#0c0509', l: '#c23a28' }, x = e.x, y = e.y0 + Math.sin(t / 34) * 3, h = e.hot || 0;
  poly(g, [x - 120, 230, x - 96, y + 70, x - 46, y + 44, x + 46, y + 44, x + 96, y + 70, x + 120, 230], c.m); limb(g, x - 96, y + 70, x - 46, y + 44, 2, c.l); limb(g, x + 46, y + 44, x + 96, y + 70, 2, c.l);
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) poly(g, [x + s * (58 + i * 16), y + 54 + i * 7, x + s * (68 + i * 17), y + 22 + i * 12, x + s * (72 + i * 16), y + 60 + i * 7], c.b);
  poly(g, [x - 30, y + 40, x - 38, y + 6, x - 26, y - 22, x + 26, y - 22, x + 38, y + 6, x + 30, y + 40, x + 14, y + 58, x - 14, y + 58], c.b); limb(g, x - 38, y + 6, x - 26, y - 22, 2, c.l); limb(g, x - 38, y + 6, x - 30, y + 40, 1, c.l);
  const eye = mix('#ff4a24', '#fff4d0', h);
  poly(g, [x - 27, y + 2, x - 7, y + 9, x - 9, y + 16, x - 24, y + 11], eye); poly(g, [x + 27, y + 2, x + 7, y + 9, x + 9, y + 16, x + 24, y + 11], eye); glow(g, x - 16, y + 9, 24, '#ff4a24', 0.8 + h); glow(g, x + 16, y + 9, 24, '#ff4a24', 0.8 + h);
  poly(g, [x - 5, y + 24, x, y + 14, x + 5, y + 24], c.d); for (let i = -3; i < 4; i++) box(g, x + i * 6 - 2, y + 34, 4, 9 + h * 6, i % 2 ? '#d8c4b0' : '#a8907e');
  for (const [a, k] of [[-30, 26], [-16, 44], [0, 58], [16, 44], [30, 26]]) { poly(g, [x + a - 8, y - 18, x + a * 1.25, y - 20 - k, x + a + 8, y - 18], c.d); limb(g, x + a - 7, y - 20, x + a * 1.25, y - 20 - k, 1, c.l); }
  box(g, x - 38, y - 24, 76, 8, c.d); box(g, x - 38, y - 24, 76, 1, c.l);
  const hc = { ...c, b: '#3a1a26' };
  for (const [F, s] of [[e.f1, -1], [e.f2, 1]]) { limb(g, x + s * 100, y + 96, F.x, F.y, 15, c.m, 13); drawFist(g, F.x, F.y, 21, hc, F.open); }
}
function drawDragon(g, e, t) {
  const B = '#d9e2df', D = '#8aa4b4', K = '#4a677e', S = e.sp, n = S.length;
  const wing = (sd, c1, c2) => { const p = S[4], fl = Math.sin(t / 13) * 26 * (e.flap ?? 1), f = e.f; const tx = p.x - f * 44, ty = p.y - 52 - fl * sd; const ex = p.x - f * 12, ey = p.y - 40 - fl * 0.5 * sd;
    for (let i = 0; i < 4; i++) { const a = i / 3, qx = lerp(tx - f * 40, p.x - f * 34, a), qy = lerp(ty + 26, p.y + 12, a); limb(g, ex, ey, qx, qy, 3, c1, 1); if (i) { const bx = lerp(tx - f * 40, p.x - f * 34, (i - 1) / 3), by = lerp(ty + 26, p.y + 12, (i - 1) / 3); poly(g, [ex, ey + 6, bx, by, (bx + qx) / 2 + f * 8, (by + qy) / 2 - 8, qx, qy], c2); } }
    limb(g, p.x, p.y, ex, ey, 5, c1, 3); limb(g, ex, ey, tx, ty, 4, c1, 1); };
  wing(-1, D, '#33526b');
  for (let i = n - 1; i > 0; i--) { const p = S[i], q = S[i - 1], w = i < 9 ? 9 - i * 0.25 : Math.max(2, 9 - (i - 5) * 0.6); limb(g, p.x, p.y, q.x, q.y, Math.max(1, w * 0.4), D); ell(g, p.x, p.y, w * 0.62, w * 0.62, i % 2 ? B : D); limb(g, p.x, p.y, p.x - e.f * 2, p.y - w * 1.1, 2, B, 1); if (i > 2 && i < 9) for (const s of [0, 1]) { const L = 20 - Math.abs(i - 5) * 3; limb(g, p.x, p.y + 2, p.x - e.f * (3 + s * 4), p.y + L * 0.6, 2, s ? D : B); limb(g, p.x - e.f * (3 + s * 4), p.y + L * 0.6, p.x + e.f * 2, p.y + L, 2, s ? D : B, 1); } }
  ell(g, S[5].x, S[5].y + 6, 6, 6, '#3f7fae'); glow(g, S[5].x, S[5].y + 6, 26, '#66d0ff', 0.7 + Math.sin(t / 10) * 0.2);
  wing(1, B, '#54788f');
  const h = S[0], a = e.ha || 0, f = e.f, R = (u, v) => { const x = u * Math.cos(a) - v * Math.sin(a), y = u * Math.sin(a) + v * Math.cos(a); return [h.x + x * f, h.y + y]; }, J = (e.jaw || 0) * 9;
  poly(g, [...R(-6, 3), ...R(4, 5 + J * 0.4), ...R(26, 5 + J), ...R(24, 8 + J), ...R(2, 11 + J * 0.4), ...R(-8, 8)], D);
  poly(g, [...R(-12, 4), ...R(-12, -6), ...R(0, -12), ...R(14, -8), ...R(30, -1), ...R(31, 4), ...R(16, 5), ...R(0, 6)], B); poly(g, [...R(-10, 3), ...R(8, 3), ...R(28, 3), ...R(16, 6), ...R(0, 7)], K);
  for (let i = 0; i < 5; i++) poly(g, [...R(8 + i * 4.4, 4), ...R(10 + i * 4.4, 9), ...R(12 + i * 4.4, 4)], '#ffffff');
  limb(g, ...R(-8, -7), ...R(-34, -18), 4, B, 1); limb(g, ...R(-10, -2), ...R(-32, -5), 3, D, 1); limb(g, ...R(0, -11), ...R(-14, -26), 3, B, 1);
  ell(g, ...R(4, -4), 4, 3, '#16324a'); const q = R(5, -4); box(g, q[0] - 1, q[1] - 1, 3, 3, e.calm ? '#ffe2a0' : '#7fe8ff'); glow(g, ...q, 14, e.calm ? '#ffcf70' : '#5fd8ff', 1);
}
function drawAirship(g, e, t) {
  const x = e.x, y = e.y + Math.sin(t / 26) * 3, c = '#3b1a2c', d = '#200d1b', l = '#d8683e', hurt = 1 - e.hp / e.max;
  ell(g, x, y, 104, 30, c); g.save(); g.globalAlpha = 1; for (let i = -4; i < 5; i++) { const w = Math.sqrt(1 - (i / 4.7) ** 2) * 30; limb(g, x + i * 22, y - w, x + i * 22 + (i < 0 ? -3 : 3), y + w, 1, d); } g.restore();
  for (let i = -90; i < 90; i++) { const h = Math.sqrt(1 - (i / 104) ** 2) * 30; box(g, x + i, y - h, 1, 2, l); if (i % 2) box(g, x + i, y + h * 0.4, 1, h * 0.6, d); }
  poly(g, [x + 88, y - 8, x + 128, y - 34, x + 122, y, x + 128, y + 30, x + 88, y + 8], d); limb(g, x + 88, y - 8, x + 128, y - 34, 2, l);
  ell(g, x - 30, y - 2, 15, 15, '#120610'); ell(g, x - 30, y - 2, 11, 11, l); ell(g, x - 30, y - 2, 9, 9, '#120610');
  poly(g, [x - 56, y + 32, x + 50, y + 32, x + 40, y + 50, x - 44, y + 50], d); box(g, x - 56, y + 32, 106, 2, l); for (let i = 0; i < 6; i++) box(g, x - 40 + i * 15, y + 38, 6, 4, '#ffc060');
  for (const k of [-40, -8, 24]) { box(g, x + k - 5, y + 49, 11, 6, '#5a4450'); box(g, x + k - 11, y + 52, 9, 3, '#8a7078'); }
  const p = Math.sin(t * 0.9) * 15; box(g, x + 58, y + 38, 8, 4, '#5a4450'); limb(g, x + 67, y + 40 - p, x + 67, y + 40 + p, 2, '#a89098');
  for (let i = 0; i < hurt * 6; i++) flame(g, x - 70 + i * 29, y - 12 + hash(i) * 26, 10 + hash(i + 3) * 8, t + i * 7);
}

/* ── 대화 초상 (56×56) ──────────────────────── */
const PORTRAIT = {
  ren(g) { bust(g, '#33507f', '#d8352e'); face(g, '#e2b490', '#b98264'); eyes(g, '#4a7fb0'); poly(g, [15, 24, 13, 10, 22, 4, 36, 4, 44, 12, 42, 24, 39, 16, 32, 12, 26, 18, 20, 14, 18, 24], '#ece6da'); poly(g, [13, 14, 10, 34, 15, 38, 17, 22], '#cfc8bc'); poly(g, [43, 14, 46, 32, 41, 36, 40, 20], '#cfc8bc'); limb(g, 34, 26, 38, 33, 1, '#a0523f'); },
  ashka(g, t) { box(g, 0, 0, 56, 56, '#1c0d12'); const o = 8 + Math.sin(t / 30) * 1.5; for (let i = 0; i < 26; i++) { const a = hash(i) * 56, b = hash(i + 50) * 56; if (Math.hypot(a - 28, b - 28) > 19) { poly(g, [a - 6, b, a, b - 4, a + 6, b, a, b + 5], i % 2 ? '#3a1a1c' : '#54261f'); } } poly(g, [3, 28, 16, 28 - o * 1.4, 34, 27 - o * 1.7, 53, 24, 38, 28 + o * 1.4, 18, 28 + o * 1.2], '#7a2a18'); poly(g, [7, 28, 18, 29 - o * 1.2, 34, 28 - o * 1.4, 49, 25, 37, 28 + o * 1.1, 19, 28 + o], '#ff9a34'); ell(g, 28, 28, o * 1.05, o * 1.05, '#ffcf5a'); poly(g, [28, 28 - o * 1.2, 31, 28, 28, 28 + o * 1.1, 25, 28], '#160608'); box(g, 23, 23, 3, 3, '#fff6d6'); limb(g, 2, 20, 30, 27 - o * 2, 3, '#e9dfc4'); limb(g, 30, 27 - o * 2, 54, 16, 3, '#e9dfc4', 1); },
  captain(g) { bust(g, '#33507f', '#8a2230'); face(g, '#cf9f80', '#a06f55'); eyes(g, '#5a4a40'); poly(g, [15, 22, 15, 10, 24, 5, 36, 6, 42, 13, 41, 22, 36, 13, 24, 12], '#8f8a86'); poly(g, [16, 33, 20, 44, 28, 48, 36, 44, 41, 33, 35, 36, 28, 34, 21, 36], '#7b7672'); limb(g, 17, 20, 25, 34, 1, '#8a4a3c'); },
  king(g) { bust(g, '#7a2433', '#5c1826'); face(g, '#d0a68a', '#a87a62'); eyes(g, '#8a94a0'); poly(g, [14, 32, 15, 46, 28, 56, 41, 46, 42, 32, 35, 36, 28, 34, 21, 36], '#e6e2da'); poly(g, [13, 18, 11, 36, 15, 36, 17, 20], '#e6e2da'); poly(g, [43, 18, 45, 36, 41, 36, 39, 20], '#e6e2da'); poly(g, [13, 16, 11, 3, 19, 9, 28, 1, 37, 9, 45, 3, 43, 16], '#e8b84a'); box(g, 13, 14, 31, 3, '#a87a24'); box(g, 26, 8, 4, 4, '#c03038'); },
  mirel(g) { bust(g, '#5f7f56', '#f0d27a'); poly(g, [10, 20, 8, 44, 18, 50, 38, 50, 48, 44, 46, 20], '#6f381f'); face(g, '#efc3a0', '#cf9674'); eyes(g, '#5c8a4c', 1); poly(g, [13, 27, 12, 12, 22, 5, 36, 5, 45, 13, 44, 27, 40, 17, 30, 14, 20, 18], '#8c4a2c'); box(g, 14, 12, 29, 2, '#f0d27a'); for (const [a, b] of [[20, 34], [22, 36], [35, 34], [37, 36]]) box(g, a, b, 1, 1, '#c8805c'); ell(g, 28, 53, 4, 3, '#e0b84a'); },
  roen(g) { bust(g, '#8a3a30', '#d8a040'); face(g, '#c08a68', '#935f45'); eyes(g, '#3a2a24'); poly(g, [13, 30, 12, 10, 24, 3, 38, 5, 45, 14, 44, 24, 38, 14, 26, 12, 18, 18, 17, 32], '#2c1c20'); poly(g, [40, 10, 50, 20, 49, 40, 44, 44, 43, 22], '#2c1c20'); poly(g, [32, 22, 40, 20, 41, 28, 33, 29], '#1a1014'); limb(g, 14, 16, 44, 24, 1, '#1a1014'); },
  ian(g) { box(g, 0, 0, 56, 56, '#1a1520'); bust(g, '#231f2c', '#4a1420'); poly(g, [12, 30, 11, 12, 22, 4, 36, 4, 45, 12, 44, 32, 40, 40, 28, 46, 16, 40], '#1c1822'); poly(g, [16, 18, 28, 14, 40, 18, 39, 34, 28, 45, 17, 34], '#f2eee4'); poly(g, [30, 14, 40, 18, 39, 34, 28, 45], '#cfc8bc'); poly(g, [18, 23, 26, 25, 25, 28, 19, 27], '#1a0a10'); poly(g, [38, 23, 30, 25, 31, 28, 37, 27], '#1a0a10'); box(g, 21, 25, 3, 2, '#ff4030'); box(g, 32, 25, 3, 2, '#ff4030'); limb(g, 22, 29, 21, 38, 2, '#b8282c', 1); },
  ianFace(g) { bust(g, '#231f2c', '#4a1420'); face(g, '#e2b490', '#b98264'); eyes(g, '#4a7fb0'); box(g, 21, 33, 2, 2, '#4a2a22'); poly(g, [14, 26, 13, 10, 24, 4, 38, 5, 44, 14, 42, 24, 36, 14, 27, 15, 19, 12, 17, 26], '#d8d0c4'); poly(g, [36, 18, 45, 14, 46, 36, 38, 42, 34, 30], '#f2eee4'); },
  valok(g) { box(g, 0, 0, 56, 56, '#1a080c'); bust(g, '#2c1a24', '#8a1c20'); face(g, '#a88878', '#75564c'); eyes(g, '#ff5a30'); poly(g, [14, 30, 17, 46, 28, 53, 39, 46, 42, 30, 36, 38, 28, 35, 20, 38], '#4a4048'); poly(g, [12, 18, 7, 0, 18, 9, 22, 0, 28, 8, 34, 0, 38, 9, 49, 0, 44, 18], '#0c0609'); limb(g, 12, 17, 44, 17, 2, '#d8472c'); },
  serion(g) { box(g, 0, 0, 56, 56, '#12304a'); poly(g, [4, 34, 8, 18, 24, 10, 44, 20, 54, 34, 50, 42, 26, 42, 10, 46], '#d9e2df'); poly(g, [8, 38, 50, 38, 44, 48, 18, 50], '#8aa4b4'); for (let i = 0; i < 6; i++) poly(g, [20 + i * 5, 38, 22 + i * 5, 46, 25 + i * 5, 38], '#fff'); ell(g, 22, 26, 6, 5, '#16324a'); ell(g, 23, 26, 3, 3, '#7fe8ff'); limb(g, 10, 18, 0, 4, 4, '#d9e2df', 1); },
  soldier(g) { bust(g, '#3b3340', '#7d2430'); poly(g, [14, 40, 13, 16, 28, 5, 43, 16, 42, 40, 28, 48], '#5a5566'); poly(g, [28, 5, 43, 16, 42, 40, 28, 48], '#48434f'); box(g, 17, 24, 23, 4, '#120e14'); box(g, 20, 25, 5, 2, '#d8a888'); box(g, 32, 25, 5, 2, '#d8a888'); limb(g, 28, 28, 28, 44, 1, '#2a2630'); },
};
function bust(g, c, s) { poly(g, [4, 56, 8, 46, 20, 40, 36, 40, 48, 46, 52, 56], c); poly(g, [16, 42, 28, 47, 40, 42, 42, 49, 28, 54, 14, 49], s); }
function face(g, c, d) { box(g, 23, 38, 10, 7, d); poly(g, [16, 14, 41, 14, 42, 30, 37, 39, 30, 44, 26, 44, 19, 39, 15, 30], c); poly(g, [36, 14, 41, 14, 42, 30, 37, 39, 30, 44, 34, 34, 37, 26], d); box(g, 28, 30, 1, 3, d); box(g, 25, 38, 7, 1, d); }
function eyes(g, c, big) { for (const x of [19, 32]) { box(g, x, 25, 6, big ? 4 : 3, '#fff'); box(g, x + 2, 25, 3, big ? 4 : 3, c); box(g, x + 3, 25, 1, 2, '#120c14'); box(g, x - 1, 24, 7, 1, '#3a2420'); } }
