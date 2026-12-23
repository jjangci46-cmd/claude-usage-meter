'use strict';
/* 블렌더로 그린 그림을 불러오고 부품을 붙이는 도구 */

const ART = {}, artTint = new Map();
const PEOPLE = ['hero', 'soldier', 'rifle', 'shield', 'bomber', 'mage', 'brute', 'captain', 'king', 'mirel', 'roen', 'ian', 'ianFace', 'valok', 'ashen', 'villager', 'horse', 'dhorse', 'wolf', 'stag', 'arms'];
const STAGES = ['siege', 'forest', 'plain', 'snow', 'sun', 'camp', 'dawn'];
const ARM_ROW = { sword: 0, great: 1, gun: 2, musket: 3, spear: 4, staff: 5, hammer: 6, bomb: 7 };

function loadArt(names, step) {
  let n = 0;
  return Promise.all(names.map(k => new Promise(ok => {
    const im = new Image(), end = good => { if (good) ART[k] = im; step?.(++n / names.length); ok(good); };
    im.onload = () => (im.decode ? im.decode().then(() => end(true), () => end(true)) : end(true)); im.onerror = () => end(false); im.src = `img/${k}.webp`;
  })));
}
/* 색을 입힌 사본: '#rrggbb'는 한 가지 색으로 채우고, 이름이 있으면 정해 둔 색조를 곱한다 */
const GRADES = { siege: ['#d8b4b0'], forest: ['#c6d4c4'], plain: ['#ffd6b0'], snow: ['#cfe2f4'], sun: ['#c48e8c'], camp: ['#8c9cc0'], dawn: ['#fff2dc'], dark: ['#8a86a4'], stone: ['#b4aca4', true, 0.5], bone: ['#cfe0e4', true] };
function artOf(name, how) {
  const im = ART[name]; if (!im || !how) return im;
  const key = name + how; let c = artTint.get(key);
  if (!c) {
    const g = mkCanvas(im.width, im.height), w = im.width, h = im.height; g.drawImage(im, 0, 0);
    if (how[0] === '#') { g.globalCompositeOperation = 'source-in'; g.fillStyle = how; g.fillRect(0, 0, w, h); }
    else { const [col, gray, lift] = GRADES[how]; if (lift) { g.globalCompositeOperation = 'color-dodge'; g.fillStyle = `rgba(255,255,255,${lift})`; g.fillRect(0, 0, w, h); } if (gray) { g.globalCompositeOperation = 'saturation'; g.fillStyle = '#808080'; g.fillRect(0, 0, w, h); } g.globalCompositeOperation = 'multiply'; g.fillStyle = col; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'destination-in'; g.drawImage(im, 0, 0); }
    c = g.canvas; if (artTint.size > 60) artTint.clear(); artTint.set(key, c);
  }
  return c;
}
/* 부품판의 i번째 칸을 관절 위치에 붙인다. 칸 가운데가 관절이고 oy만큼 아래로 옮길 수 있다 */
function piece(g, id, i, x, y, ang, f, s, o = {}) {
  const im = artOf(o.sheet || LOOK_SHEET[id] || id, FLASH || LOOK_GRADE[id] || o.grade); if (!im) return;
  const c = o.cell || 24, w = im.width / 4;
  g.save(); g.translate(x, y); g.scale(f * s, s); g.rotate(ang); g.scale(o.sx || 1, o.sy || 1);
  g.drawImage(im, (i % 4) * w, (i >> 2) * w, w, w, -c / 2, -c / 2 - (o.oy || 0), c, c); g.restore();
}
const LOOK_SHEET = { statue: 'soldier' }, LOOK_GRADE = { statue: 'stone' };
function weapon(g, row, x, y, ang, f, s, how) {
  const im = artOf('arms', FLASH || how); if (!im) return; const h = im.height / 8;
  g.save(); g.translate(x, y); g.scale(f * s, s); g.rotate(ang); g.drawImage(im, 0, row * h, im.width, h, -22, -8, 72, 16); g.restore();
}

/* 큰 그림판에서 r=[왼쪽, 위, 폭, 높이] 조각을 떼어 관절 (px, py)이 (x, y)에 오도록 붙인다. 단위는 게임 단위 */
const SHEET_W = { props: 512, giant: 408, god: 352, serion: 364, airship: 260 };
function bit(g, id, r, px, py, x, y, ang = 0, sx = 1, sy = 1, how) {
  const im = artOf(id, FLASH || how); if (!im) return; const k = im.width / SHEET_W[id];
  g.save(); g.translate(x, y); if (sx < 0) { g.scale(-1, 1); sx = -sx; } g.rotate(ang); g.scale(sx, sy);
  g.drawImage(im, r[0] * k, r[1] * k, r[2] * k, r[3] * k, r[0] - px, r[1] - py, r[2], r[3]); g.restore();
}
/* 두 점을 잇는 팔다리 조각. len은 조각의 원래 길이 */
function bone(g, id, r, px, py, len, x0, y0, x1, y1, w = 1, how) { const dx = x1 - x0, dy = y1 - y0; bit(g, id, r, px, py, x0, y0, Math.atan2(-dx, dy), w, Math.hypot(dx, dy) / len, how); }

/* 소품판: art/things.py의 PROPS와 같은 표 */
const PROP_AT = { gate: [0, 0, 64, 176], bellframe: [264, 0, 100, 140], throne: [364, 0, 52, 118], banner: [416, 0, 34, 66], wreck: [64, 0, 200, 80], house: [0, 176, 64, 56], houselit: [64, 176, 64, 56], bell: [128, 176, 42, 50], bones: [170, 176, 56, 24], swords: [226, 176, 36, 30], block: [262, 176, 34, 26], barrel: [296, 176, 20, 20], stump: [316, 176, 38, 20], logs: [354, 176, 30, 14], beacon: [384, 176, 26, 30], plinth: [410, 176, 40, 18], grave: [450, 176, 24, 26], potion: [474, 176, 12, 14], torch: [486, 176, 16, 38] };
function thing(g, n, x, y, how, s = 1, sway = 0) { const r = PROP_AT[n], im = artOf('props', FLASH || how); if (!im) return; const k = im.width / 512; g.save(); g.translate(x, y); if (sway) g.transform(1, sway, 0, 1, 0, 0); g.drawImage(im, r[0] * k, r[1] * k, r[2] * k, r[3] * k, (-r[2] / 2) * s, (1 - r[3]) * s, r[2] * s, r[3] * s); g.restore(); }

/* 대화 초상: 한 변 S인 네모에 배경 빛과 얼굴을 그린다 */
const FACE_AT = { ren: 0, captain: 1, king: 2, mirel: 3, roen: 4, ian: 5, ianFace: 6, valok: 7, ashka: 8, serion: 9, soldier: 10 };
const FACE_BG = { ashka: ['#6a2412', '#170708'], valok: ['#5a1418', '#12060a'], serion: ['#2f6a94', '#0c2236'], ian: ['#4a3a50', '#120e18'] };
function portrait(g, who, S, t, sky) {
  const [a, b] = FACE_BG[who] || [mix(sky[2] || sky[0], '#ffffff', 0.08), mix(sky[0], '#000000', 0.3)], G = g.createRadialGradient(S * 0.62, S * 0.4, 0, S * 0.5, S * 0.5, S * 0.75);
  G.addColorStop(0, a); G.addColorStop(1, b); g.fillStyle = G; g.fillRect(0, 0, S, S);
  const im = ART.faces, i = FACE_AT[who], c = im ? im.width / 4 : 0; if (who === 'ashka') glow(g, S * 0.6, S * 0.62, S * 0.62, '#ff7a24', 0.75 + Math.sin(t / 14) * 0.2);
  if (im) g.drawImage(im, (i % 4) * c, (i >> 2) * c, c, c, 0, Math.sin(t / 46) * S * 0.006, S, S * 1.006);
  if (who === 'ashka') glow(g, S * 0.76, S * 0.66, S * 0.26, '#ffb050', 0.7 + Math.sin(t / 9) * 0.2); if (who === 'serion') glow(g, S * 0.55, S * 0.55, S * 0.2, '#66d8ff', 0.8 + Math.sin(t / 20) * 0.2); if (who === 'ian' || who === 'valok') glow(g, S * 0.56, S * 0.42, S * 0.3, '#ff3a20', 0.35);
}
/* 장면 그림: 화면을 가득 채우고 아주 천천히 움직인다. focus는 세로 화면에서도 보여야 할 가로 위치 */
const PIC_FOCUS = { title: 0.62, ch1: 0.56, ch2: 0.45, ch3: 0.5, ch4: 0.6, ch5: 0.5, end0: 0.5, end1: 0.5, end2: 0.5, end3: 0.5 };
function drawPic(g, id, t, W, H, a = 1) {
  const im = ART[id]; if (!im) return false; const q = 1.03 + 0.05 * (1 - Math.exp(-t / 420)), k = Math.max(W / im.width, H / im.height) * q, w = im.width * k, h = im.height * k, fx = PIC_FOCUS[id] ?? 0.5, sl = Math.sin(t / 700) * 0.012;
  g.save(); g.globalAlpha = a; g.drawImage(im, clamp(W * (0.5 + sl) - w * fx, W - w, 0), (H - h) * (id === 'title' ? 0.5 : 0.8), w, h); g.restore(); return true;
}
