// 지원 요청: 다섯 명마다 정찰 무인기(14초 동안 적 위치가 보인다), 여덟 명마다 박격포(바라보는 곳에 여섯 발, 하늘이 트인 곳만)
import * as T from 'three';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = Math.random, $ = id => document.getElementById(id), a = V(), D = V(0, -1, 0);
export class Support {
  constructor(G) {
    this.G = G; this.N = 40; const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(this.N * 3), 3).setUsage(T.DynamicDrawUsage)); this.g = g; this.u = { uC: { value: V(1, 0.1, 0.05) }, uK: { value: 0 }, uH: { value: 1080 } };
    this.m = new T.Points(g, new T.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, uniforms: this.u, vertexShader: 'uniform float uH; void main(){ vec4 c = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * c; gl_PointSize = uH * clamp(.030 - length(c.xyz) * .00022, .013, .026); }', fragmentShader: 'uniform vec3 uC; uniform float uK; void main(){ vec2 p = gl_PointCoord * 2. - 1.; float d = abs(p.x) + abs(p.y); float k = smoothstep(.98, .86, d) * (smoothstep(.52, .64, d) + smoothstep(.24, .12, d)); if (k < .02) discard; gl_FragColor = vec4(uC, k * uK); }' })); this.m.frustumCulled = false; this.m.renderOrder = 9; this.m.visible = false; this.reset();
  }
  reset() { this.n = 0; this.scan = 0; this.mort = 0; this.t = 0; this.Q = []; this.m.visible = false; this.hud(); }
  gift(n) { if (!n) return; this.scan = n; this.mort = this.sky ? n : 0; this.hud(); }
  get sky() { return !!this.G.world?.open && !this.G.world.under; }
  kill() { if (this.G.mis.mode === 'range' || this.G.story) return; this.n++; let s = ''; if (this.n % 5 === 0) { this.scan++; s = '정찰 무인기를 부를 수 있다 (4 키)'; } if (this.sky && this.n % 8 === 0) { this.mort++; s = '박격포를 부를 수 있다 (5 키)'; } if (s) { this.G.say(s, 2.4); this.G.snd.play('radio', 0.5); } this.hud(); }
  hud() { for (const [k, n] of [['u_scan', this.scan], ['u_mort', this.mort]]) { const e = $(k); if (!e) continue; e.hidden = !n; e.lastElementChild.textContent = n; } }
  callScan() { if (!this.scan) return this.G.say('정찰은 다섯 명을 쓰러뜨릴 때마다 한 번 온다', 1.8); this.scan--; this.t = 14; this.G.snd.play('radio', 0.7); this.G.say('무인기가 적을 비춘다', 1.6); this.hud(); }
  callMort() {
    const G = this.G; if (!this.sky) return G.say('지붕이 있어 포격을 부를 수 없다', 1.8); if (!this.mort) return G.say('박격포는 여덟 명을 쓰러뜨릴 때마다 한 번 온다', 1.8); const c = G.view.cam, o = c.getWorldPosition(V()), d = V(0, 0, -1).transformDirection(c.matrixWorld), h = G.world.ray(o, d, 140, {}); if (!h) return G.say('땅이나 벽을 보고 불러라', 1.6); const p = o.addScaledVector(d, h.d - 0.1), top = this.top(p.x, p.z); if (top > p.y + 1.2) return G.say('지붕 밑이다. 트인 곳을 봐라', 1.6); if (p.distanceTo(G.pl.pos) < 9) return G.say('너무 가깝다', 1.4);
    this.mort--; G.snd.play('radio', 0.8); G.say('포격 온다. 가까이 가지 마라', 2.4); for (let i = 0; i < 6; i++) { const t = R() * 6.28, r = Math.sqrt(R()) * 6.5 * (i ? 1 : 0.2), x = p.x + Math.cos(t) * r, z = p.z + Math.sin(t) * r; this.Q.push({ t: 2.4 + i * 0.55 + R() * 0.25, p: V(x, Math.max(0, this.top(x, z)) + 0.15, z) }); } this.hud(); for (const f of G.foes) if (!f.dead && f.m.pos.distanceTo(p) < 8 && R() < 0.4) f.flee?.(p);
  }
  top(x, z) { const h = this.G.world.ray(a.set(x, 30, z), D, 31, {}); return h ? 30 - h.d : 0; }
  update(dt) {
    const G = this.G; for (const q of [...this.Q]) { q.t -= dt; if (!q.w && q.t < 1.05) { q.w = 1; G.snd.play('whistle', 0.9, 0.95 + R() * 0.1, q.p, { near: 16, roll: 0.7 }); } if (q.t <= 0) { this.Q.splice(this.Q.indexOf(q), 1); G.rew.tool = 1; G.nades.blast(q.p, null, 1.3); G.rew.tool = 0; } }
    const kn = G.rew?.loop?.known; if (this.t > 0 || kn?.size) { const all = this.t > 0; this.t = Math.max(0, this.t - dt); const P = this.g.attributes.position; let n = 0; for (const f of G.foes) if (!f.dead && n < this.N && (all || (f.again && kn.has(f)))) { const p = f.m.pos; P.setXYZ(n++, p.x, p.y + 2.05, p.z); } this.g.setDrawRange(0, n); P.needsUpdate = true; const e = G.view.lens.u.uEx.value; this.u.uC.value.set(1.6, 0.10, 0.05).multiplyScalar(1 / Math.max(0.01, e)); this.u.uK.value = (all ? Math.min(1, this.t, (14 - this.t) * 3) : 0.8) * (0.75 + 0.25 * Math.sin(this.t * 7)); this.u.uH.value = G.view.r.domElement.height; this.m.visible = n > 0; } else this.m.visible = false;
  }
}
