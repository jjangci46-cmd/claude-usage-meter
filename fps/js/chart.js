// 작전 지도: 싸우는 중에 M 을 누르면 펼쳐진다. 메인 화면에서는 고른 곳의 지도를 오른쪽에 보여 준다. 그림은 art/plan.py 가 그린다
import { MAPS, MODES } from './missions.js';
const $ = id => document.getElementById(id), PLAN = { warehouse: [181, 20, 437, 760, -13.5, 0.5, 16.1702], yard: [851, 20, 697, 760, -44.5, 0.5, 7.8351], village: [20, 820, 760, 760, -40.5, 0.5, 9.3827], metro: [820, 970, 760, 459, -45.5, 0.5, 8.3516] }, FONT = '"IBM Plex Sans KR", sans-serif';
let IM; const pic = () => (IM ||= new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = 'data/plans.webp'; }));
export class Chart {
  constructor(G) { this.G = G; this.on = false; this.t = 0; this.c = $('mapc'); this.x = this.c.getContext('2d'); }
  toggle() { this.on = !this.on; $('map').hidden = !this.on; if (!this.on) return; this.G.snd.play('cloth', 0.35, 1.3); this.t = 0; const m = this.G.mis; $('mapt').textContent = `${MAPS[m.map].name}, ${MODES[m.mode].name}`; pic().then(i => (this.im = i)); }
  off() { if (this.on) this.toggle(); }
  // 맵 자리 → 그림 자리
  fit(cv, map, pad = 14) { const [ox, oy, w, h, x0, z0, s] = PLAN[map], k = Math.min((cv.width - pad * 2) / w, (cv.height - pad * 2) / h), X = (cv.width - w * k) / 2, Y = (cv.height - h * k) / 2; return { k, X, Y, w, h, ox, oy, s: s * k, at: (x, z) => [X + (x - x0) * s * k, Y + h * k - (z0 - z) * s * k] }; }
  base(x, cv, map, im) { const f = this.fit(cv, map); x.clearRect(0, 0, cv.width, cv.height); if (im) x.drawImage(im, f.ox, f.oy, f.w, f.h, f.X, f.Y, f.w * f.k, f.h * f.k); return f; }
  text(x, s, u, v, px, col = '#f1efe9', al = 'center') { x.font = `600 ${px}px ${FONT}`; x.textAlign = al; x.lineWidth = px * 0.28; x.strokeStyle = 'rgba(8, 10, 7, .85)'; x.lineJoin = 'round'; x.strokeText(s, u, v); x.fillStyle = col; x.fillText(s, u, v); }
  gem(x, u, v, r, col) { x.fillStyle = col; x.strokeStyle = 'rgba(8, 10, 7, .8)'; x.lineWidth = 3; x.beginPath(); x.moveTo(u, v - r); x.lineTo(u + r, v); x.lineTo(u, v + r); x.lineTo(u - r, v); x.closePath(); x.stroke(); x.fill(); }
  dot(x, u, v, r, col) { x.fillStyle = col; x.strokeStyle = 'rgba(8, 10, 7, .8)'; x.lineWidth = 3; x.beginPath(); x.arc(u, v, r, 0, 7); x.stroke(); x.fill(); }
  arrow(x, u, v, a, r, col) { x.save(); x.translate(u, v); x.rotate(a); x.fillStyle = col; x.strokeStyle = 'rgba(8, 10, 7, .85)'; x.lineWidth = 3.5; x.beginPath(); x.moveTo(0, -r * 1.25); x.lineTo(r * 0.85, r); x.lineTo(0, r * 0.5); x.lineTo(-r * 0.85, r); x.closePath(); x.stroke(); x.fill(); x.restore(); }
  bar(x, cv, f) { const L = f.s * 10, u = cv.width - 18 - L, v = cv.height - 14; x.strokeStyle = 'rgba(241, 239, 233, .7)'; x.lineWidth = 2; x.beginPath(); x.moveTo(u, v - 6); x.lineTo(u, v); x.lineTo(u + L, v); x.lineTo(u + L, v - 6); x.stroke(); this.text(x, '10m', u + L / 2, v - 9, cv.width < 900 ? 24 : 18); this.text(x, '북', 26, 42, cv.width < 900 ? 25 : 20, '#ffd27a'); x.fillStyle = '#ffd27a'; x.beginPath(); x.moveTo(24, 6); x.lineTo(30, 15); x.lineTo(18, 15); x.fill(); }
  update(dt) {
    if (!this.on) return; const G = this.G; if (G.mode !== 'play' || G.lmb || G.rmb) return this.off(); if ((this.t -= dt) > 0) return; this.t = 0.07; const cv = this.c, x = this.x, map = G.mis.map, f = this.base(x, cv, map, this.im), p = G.pl; const mk = G.mission.mark?.() || []; if (!G.dry) for (const q of MAPS[map].zones || []) { if (mk.some(m => Math.hypot(m.p.x - q.p[0], m.p.z - q.p[2]) < 7)) continue; const [u, v] = f.at(q.p[0], q.p[2]); this.text(x, q.n, u, v, 17, 'rgba(241, 239, 233, .55)'); }
    // 알아낸 적: 서로 보고 있거나, 무인기가 비추거나, 되감기 전에 본 적
    const kn = G.rew.loop?.known; if (G.rule !== 'bare') for (const e of G.foes) if (!e.dead && (G.sup.t > 0 || (e.alert && e.see) || (e.again && kn?.has(e)))) { const [u, v] = f.at(e.m.pos.x, e.m.pos.z); this.dot(x, u, v, 6.5, '#ff4330'); }
    for (const e of G.mates) if (!e.dead) { const [u, v] = f.at(e.m.pos.x, e.m.pos.z), col = e.echo ? '#7cc4ff' : '#6fd6a0'; this.arrow(x, u, v, Math.PI - e.m.yaw, 9, col); this.text(x, e.K.name, u, v + 27, 15, col); }
    for (const m of mk) { const [u, v] = f.at(m.p.x, m.p.z); this.gem(x, u, v, 11, m.c === 'foe' ? '#ff4330' : '#ffc45a'); if (m.n) this.text(x, m.n, u, v - 18, 17, m.c === 'foe' ? '#ff8a7c' : '#ffd27a'); }
    const [u, v] = f.at(p.pos.x, p.pos.z), a = -p.yaw; x.save(); x.translate(u, v); x.rotate(a); const g = x.createRadialGradient(0, 0, 8, 0, 0, 120); g.addColorStop(0, 'rgba(255, 255, 255, .34)'); g.addColorStop(1, 'rgba(255, 255, 255, 0)'); x.fillStyle = g; x.beginPath(); x.moveTo(0, 0); x.arc(0, 0, 120, -Math.PI / 2 - 0.62, -Math.PI / 2 + 0.62); x.fill(); x.restore(); this.arrow(x, u, v, a, 14, '#ffffff'); this.bar(x, cv, f);
  }
  // 메인 화면: 들어가는 곳, 자리 이름, 적이 지키는 곳
  menu(m, best) {
    const cv = $('planc'), x = cv.getContext('2d'), key = m.map + m.mode; $('plant').textContent = `${MAPS[m.map].name} 작전 지도`; $('plann').textContent = best; if (this.k === key) return; this.k = key;
    pic().then(im => { if (this.k !== key) return; const f = this.base(x, cv, m.map, im), dry = /range|course/.test(m.mode); if (!dry) { x.save(); x.globalCompositeOperation = 'lighter'; for (const [px, pz] of MAPS[m.map].posts || []) { const [u, v] = f.at(px, pz), g = x.createRadialGradient(u, v, 0, u, v, 26); g.addColorStop(0, 'rgba(214, 52, 34, .55)'); g.addColorStop(1, 'rgba(214, 52, 34, 0)'); x.fillStyle = g; x.fillRect(u - 26, v - 26, 52, 52); } x.restore(); } for (const q of (m.mode === 'sneak' ? MAPS[m.map].intel : MAPS[m.map].zones) || []) { const [u, v] = f.at(q.p[0], q.p[2]); if (m.mode === 'take' || m.mode === 'sneak') this.gem(x, u, v, 11, '#ffc45a'); this.text(x, q.n, u, v - (m.mode === 'take' || m.mode === 'sneak' ? 19 : 0), 25); } const [sx, sz, sy] = MAPS[m.map].start, [u, v] = f.at(sx, sz); this.arrow(x, u, v, -sy, 17, '#6fd6a0'); this.text(x, '들어가는 곳', u + 26, v + 8, 25, '#8fe0b6', 'left'); this.bar(x, cv, f); });
  }
}
