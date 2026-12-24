// 사진 모드: 멈춘 장면 속을 카메라로 날아다닌다. 화면 저장은 컴퓨터의 캡처 기능으로 한다
import { G } from './game.js'; import { In } from './input.js'; import { sin, cos, clamp, hypot, max, min, damp } from './math.js';
const LOOK = [['그대로', null], ['흑백', [1, 0, 0.35, 0.8], [1, 1, 1]], ['옛 사진', [1.05, 0.45, 0.1, 0.62], [1.12, 1.0, 0.82]], ['서늘하게', [0.95, 0.85, 0.3, 0.8], [0.86, 0.98, 1.16]], ['불타는 빛깔', [1.05, 1.35, 0.3, 0.7], [1.12, 0.98, 0.9]]];
let P = null, back = null;
export const on = () => !!P;
export function start(done) {
  const R = G.R, c = G.cam; back = done; P = { eye: [...R.eye], yaw: c.yaw, pitch: c.pitch, f: c.f ?? 1, k: 0, blur: 0, grade: R.grade, tint: R.tint, dof: R.dof, near: R.near, see: R.see }; const v = [c.look[0] - R.eye[0], c.look[1] - R.eye[1], c.look[2] - R.eye[2]]; P.yaw = Math.atan2(v[0], v[2]); P.pitch = Math.atan2(v[1], hypot(v[0], v[2])); document.body.classList.add('photo'); const e = G.ui.el('div', ''); e.id = 'photo'; document.body.append(e); label(); In.clear(); In.wheel = 0;
}
const label = () => { const e = document.querySelector('#photo'); if (e) e.replaceChildren(...[['W A S D', '이동'], ['Q E', '내리고 올리기'], ['Shift', '빠르게'], ['휠', '당기고 밀기'], ['F', `색: ${LOOK[P.k][0]}`], ['R', P.blur ? '배경: 흐릿하게' : '배경: 또렷하게'], ['H', '이 글 숨기기'], ['Esc', '돌아간다']].flatMap(([a, b]) => [G.ui.el('kbd', '', a), G.ui.el('span', '', b)])); };
export function stop() { if (!P) return; const R = G.R; R.grade = P.grade; R.tint = P.tint; R.dof = P.dof; R.near = P.near; R.see = P.see; P = null; document.body.classList.remove('photo'); document.querySelector('#photo')?.remove(); In.clear(); back?.(); }
export function key(c) { if (!P) return false; if (c === 'KeyF') { P.k = (P.k + 1) % LOOK.length; label(); } else if (c === 'KeyR') { P.blur = P.blur ? 0 : 1; label(); } else if (c === 'KeyH') document.querySelector('#photo')?.classList.toggle('off'); return true; }
export function tick(dt) {
  const R = G.R, h = G.hero, [mx, my] = In.look(), [sx, sz] = In.move(), k = 0.0019 * (G.set.sens ?? 1), v = (In.held.run ? 7 : 2.4) * dt; P.yaw -= mx * k; P.pitch = clamp(P.pitch - my * k * (G.set.inv ? -1 : 1), -1.45, 1.45); if (In.wheel) { P.f = clamp(P.f + In.wheel * 0.06, 0.22, 1.5); In.wheel = 0; }
  const c = cos(P.pitch), d = [sin(P.yaw) * c, sin(P.pitch), cos(P.yaw) * c], r = [cos(P.yaw), 0, -sin(P.yaw)], e = P.eye, n = [0, 1, 2].map(i => e[i] + (d[i] * sz + r[i] * sx) * v + (i === 1 ? ((In.held.claw ? 1 : 0) - (In.held.guard ? 1 : 0)) * v : 0)), q = [n[0] - h.p[0], n[1] - h.p[1], n[2] - h.p[2]], L = hypot(q[0], q[2]), m = 16; if (L > m) { n[0] = h.p[0] + (q[0] * m) / L; n[2] = h.p[2] + (q[2] * m) / L; } n[1] = clamp(n[1], G.W.y(n[0], n[2]) + 0.12, h.p[1] + 14); P.eye = n;
  const g = LOOK[P.k]; R.grade = g[1] ? [P.grade[0] * g[1][0], P.k === 1 ? 0 : P.grade[1] * g[1][1], P.grade[2] + g[1][2], min(P.grade[3], g[1][3])] : P.grade; R.tint = g[2] ? P.tint.map((t, i) => t * g[2][i]) : P.tint; const z = max(0.4, hypot(n[0] - h.p[0], n[1] - h.p[1] - 1.3, n[2] - h.p[2])); P.b = damp(P.b ?? 0, P.blur ? 34 : 0, 8, dt); R.dof = [P.b, z]; R.near = 0; R.see = [0, 0, 0, 0]; R.camera(n, [n[0] + d[0] * 10, n[1] + d[1] * 10, n[2] + d[2] * 10], P.f, 0);
}
