// 길잡이: 목표의 이름과 거리를 화면 속 그 자리에 띄우고, Tab 을 누르면 가장 가까운 목표까지 바닥에 길을 깐다
import * as T from 'three';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), DN = V(0, -1, 0), a = V(), m = new T.Matrix4(), q = new T.Quaternion(), UP = V(0, 1, 0), ONE = V(1, 1, 1);
// 물건을 둘 자리: 적어 둔 곳 둘레에서 손이 닿는 탁자나 상자 위를 찾고, 없으면 바닥에 둔다. w 는 물건의 반폭
export function perch(G, M, p, w = 0.14) {
  const W = G.world, N = W.nav, y0 = M.deep ? p[1] + 1 : 1.7, top = (x, z) => { const h = W.ray(a.set(x, y0, z), DN, 2.2, {}); return h ? y0 - h.d : null; }, g = N.ground(p[0], p[2]);
  for (let r = 0; r < 2.6; r += 0.2) for (let i = 0, n = r ? Math.ceil(r * 14) : 1; i < n; i++) {
    const t = (i / n) * 6.283, x = p[0] + Math.cos(t) * r, z = p[2] + Math.sin(t) * r, y = top(x, z); if (y === null || y - g < 0.38 || y - g > 1.12) continue; if (![[w, w], [-w, w], [w, -w], [-w, -w]].every(([u, v]) => Math.abs((top(x + u, z + v) ?? -9) - y) < 0.02)) continue;
    for (let j = 0; j < 12; j++) { const c = (j / 12) * 6.283, sx = x + Math.cos(c) * 0.95, sz = z + Math.sin(c) * 0.95; if (N.dist(sx, sz) < 0.3 || !N.path(p[0], p[2], sx, sz)) continue; const e = V(sx, N.ground(sx, sz) + 1.6, sz), d = V(x, y + 0.05, z).sub(e), L = d.length(); if (!W.ray(e, d.multiplyScalar(1 / L), L - 0.04, {})) return V(x, y, z); }
  }
  return V(p[0], top(p[0], p[2]) ?? g, p[2]);
}
// 다 쓴 물건은 화면에서 빼고 그림 메모리에서도 지운다
export function scrap(G, o) { G.scene.remove(o); o.traverse(m => { m.geometry?.dispose(); for (const x of [].concat(m.material || [])) { if (x.map?.isCanvasTexture) x.map.dispose(); x.dispose(); } }); }
export class Way {
  constructor(G) {
    this.G = G; this.E = Array.from({ length: 12 }, () => { const e = document.createElement('div'); e.hidden = true; e.append(...['i', 'b', 'span'].map(t => document.createElement(t))); document.getElementById('way').append(e); return e; });
    const s = new T.Shape(); s.moveTo(0, 0.26); s.lineTo(0.22, -0.02); s.lineTo(0.22, -0.16); s.lineTo(0, 0.10); s.lineTo(-0.22, -0.16); s.lineTo(-0.22, -0.02); s.closePath(); const g = new T.ShapeGeometry(s); g.rotateX(-Math.PI / 2);
    this.o = new T.InstancedMesh(g, new T.MeshBasicMaterial({ color: '#ffc45a', transparent: true, opacity: 0, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }), 70); this.o.count = 0; this.o.frustumCulled = false; this.o.renderOrder = 1.5; G.scene.add(this.o); this.t = 99;
  }
  // 목표 곁에서 설 수 있는 가장 가까운 자리까지의 길
  route(p) { const N = this.G.world.nav, u = this.G.pl.pos; for (let r = 0; r < 3; r += 0.3) for (let i = 0, n = r ? 12 : 1; i < n; i++) { const t = (i / n) * 6.283, x = p.x + Math.cos(t) * r, z = p.z + Math.sin(t) * r; if (N.dist(x, z) < 0.3) continue; const w = N.path(u.x, u.z, x, z); if (w) { let L = 0; for (let k = 1; k < w.length; k++) L += Math.hypot(w[k][0] - w[k - 1][0], w[k][1] - w[k - 1][1]); return { w, L }; } } return null; }
  show() {
    const G = this.G; let b = null; for (const k of G.mission.mark?.() || []) { const r = this.route(k.p); if (r && (!b || r.L < b.L)) b = { ...r, k }; } if (!b) return G.say('지금은 표시된 곳이 없다', 1.4);
    const N = G.world.nav; let n = 0, d = 1.3, go = 0; for (let i = 1; i < b.w.length && n < 70; i++) { const [x0, z0] = b.w[i - 1], [x1, z1] = b.w[i], l = Math.hypot(x1 - x0, z1 - z0); if (l < 1e-4) continue; while (d <= go + l && n < 70) { const u = (d - go) / l, x = x0 + (x1 - x0) * u, z = z0 + (z1 - z0) * u; q.setFromAxisAngle(UP, Math.atan2(-(x1 - x0), -(z1 - z0))); this.o.setMatrixAt(n++, m.compose(a.set(x, N.ground(x, z) + 0.035, z), q, ONE)); d += 1.0; } go += l; }
    this.n = n; this.t = 0; this.o.instanceMatrix.needsUpdate = true; G.snd.play('tick', 0.5, 1.2); G.say(`${b.k.n || '적'}까지 걸어서 ${Math.round(b.L)}m`, 2);
  }
  hide() { for (const e of this.E) e.hidden = true; this.t = 99; this.o.count = 0; }
  update(dt) {
    const G = this.G; this.t += dt; if (this.t < 9) { this.o.count = Math.min(this.n, Math.floor(this.t * 60) + 1); this.o.material.opacity = 0.85 * clamp((9 - this.t) / 1.5, 0, 1) * (G.night ? 0.6 : 1); } else this.o.count = 0;
    const L = G.mode === 'play' ? [...(G.rew?.marks() || []), ...(G.crew?.marks() || []), ...(G.mission.mark?.() || []), ...(G.crew?.pals() || [])] : [], cam = G.view.cam, W = innerWidth, H = innerHeight, rx = W * 0.5 - 70, ry = H * 0.5 - 90, dim = 1 - 0.65 * G.arms.aim, put = [], pals = [], foes = []; if (G.mode === 'play') for (const f of G.foes) if (!f.dead && f.m.visible) { a.copy(f.m.P[1]).applyMatrix4(cam.matrixWorldInverse); if (a.z > -0.5) continue; const h = (1.1 * H) / (2 * Math.tan((cam.fov * Math.PI) / 360) * -a.z); a.applyMatrix4(cam.projectionMatrix); foes.push([a.x * W * 0.5, -a.y * H * 0.5, h]); } let nr = -1, nd = 1e9; L.forEach((k, i) => { if (k.c === 'pal' || k.c === 'mate') return; const l = Math.hypot(k.p.x - G.pl.pos.x, k.p.z - G.pl.pos.z); if (l < nd) { nd = l; nr = i; } }); // 이름은 가장 가까운 목표에만 붙인다. 나머지는 바라볼 때만 보인다
    this.E.forEach((e, i) => {
      const k = L[i]; if (!k) { if (!e.hidden) e.hidden = true; return; } const l = Math.hypot(k.p.x - G.pl.pos.x, k.p.z - G.pl.pos.z); a.set(k.p.x, (k.p.y || G.world.nav.ground(k.p.x, k.p.z) || 0) + (k.c === 'foe' ? 2.05 : k.c === 'pal' ? 1.98 : 1.0), k.p.z).applyMatrix4(cam.matrixWorldInverse); const back = a.z > -0.1, vx = a.x, vy = a.y; a.applyMatrix4(cam.projectionMatrix); let x = a.x * W * 0.5, y = -a.y * H * 0.5, off = back || Math.abs(x) > rx || Math.abs(y) > ry; if (off && k.c === 'pal') { e.hidden = true; return; } if (back) { x = vx * 1000; y = Math.max(200, Math.abs(vy) * 1000); }
      if (off) { const s = 1 / Math.max(Math.abs(x) / rx, Math.abs(y) / ry, 1e-6); x *= s; y *= s; } if (x > W / 2 - 280 && y > H / 2 - 205) y = H / 2 - 205; if (x < -W / 2 + 290 && y > H / 2 - 130) y = H / 2 - 130; if (k.c !== 'pal') { const dn = y < -H * 0.25 ? 1 : -1; for (let j = 0; j < 6 && put.some(([u, v]) => Math.abs(u - x) < 124 && Math.abs(v - y) < 62); j++) y += 63 * dn; put.push([x, y]); } if (k.c === 'pal') { for (let j = 0; j < 5 && (pals.some(([u, v]) => Math.abs(u - x) < 66 && Math.abs(v - y) < 18) || put.some(([u, v]) => Math.abs(u - x) < 84 && y > v - 26 && y < v + 48)); j++) y -= 19; pals.push([x, y]); } const far = Math.hypot(x, y), gun = !off && x > 20 && y > H * 0.12 ? 0.45 : 1; e.hidden = l < (k.r || 1.2); e.className = (k.c === 'foe' ? 'foe' : k.c === 'mate' ? 'mate' : k.c === 'pal' ? (k.e ? 'pal me' : 'pal') : '') + (off ? ' off' : ''); e.style.transform = `translate(${(W / 2 + x).toFixed(1)}px, ${(H / 2 + y).toFixed(1)}px)`; e.style.opacity = ((far < 70 && k.c !== 'foe' ? 0.55 : 0.98) * gun * (k.c === 'pal' ? Math.max(dim, 0.62) : Math.max(dim, 0.68))).toFixed(2); const tr = off ? `rotate(${(Math.atan2(x, -y) * 57.3).toFixed(0)}deg)` : ''; if (e.r !== tr) e.firstChild.style.transform = e.r = tr;
      const goal = !k.c || !/foe|pal|mate/.test(k.c), on = goal && !off && foes.some(([u, v, h]) => Math.abs(u - x) < 64 + h * 0.35 && v - y > -h - 20 && v - y < h + 58), near = !off && ((G.arms.aim > 0.5 && far < 100) || on || (goal && G.hot && far < Math.min(W, H) * 0.30)); if (on || (near && goal && G.hot)) e.style.opacity = on ? 0.28 : 0.45; const n = near ? '' : i === nr || k.c === 'pal' || k.c === 'mate' || (!off && far < 130) ? k.n || '' : '', d = near ? '' : `${Math.round(l)}m`; if (e.n !== n) e.children[1].textContent = e.n = n; if (e.d !== d) e.children[2].textContent = e.d = d;
    });
  }
}
