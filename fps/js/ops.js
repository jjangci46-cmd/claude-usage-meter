// 새 작전 둘: 시간 안에 폭탄 셋 해체하기, 경호를 받는 표적 제거하고 빠져나오기
import * as T from 'three';
const R = Math.random, rnd = (a, b) => a + R() * (b - a), V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), $ = id => document.getElementById(id), by = (o, lv) => o[lv] ?? o.hard, clk = s => `${Math.floor(Math.max(0, s) / 60)}:${String(Math.floor(Math.max(0, s) % 60)).padStart(2, '0')}`;
// 서로 떨어진 자리 n 곳
const apart = (L, n, d, from, near) => { const Z = []; L = [...L].sort(() => R() - 0.5); for (const q of L) if (Z.length < n && Z.every(z => Math.hypot(z.p[0] - q.p[0], z.p[2] - q.p[2]) > d) && Math.hypot(q.p[0] - from.x, q.p[2] - from.z) > near) Z.push(q); for (const q of L) if (Z.length < n && !Z.includes(q)) Z.push(q); return Z; };
const rest = (G, M, q) => { const y0 = M.deep ? q.p[1] + 1 : 1.7, y = G.world.ray(V(q.p[0], y0, q.p[2]), V(0, -1, 0), 2, {}); return y ? y0 - y.d : q.p[1]; };
// 폭탄 모형: 테이프로 묶은 덩어리 넷, 시계 상자, 전선
function device() {
  const g = new T.Group(), std = (c, r, m = 0) => new T.MeshStandardMaterial({ color: c, roughness: r, metalness: m }), slab = (w, h, d, b, mt) => { const s = new T.Shape(), x = w / 2 - b, y = h / 2 - b; s.moveTo(-x, -y - 0); s.lineTo(x, -y); s.lineTo(x, y); s.lineTo(-x, y); s.closePath(); const e = new T.ExtrudeGeometry(s, { depth: d - b * 2, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: 3 }); e.translate(0, 0, -d / 2 + b); e.rotateX(-Math.PI / 2); e.computeVertexNormals(); const o = new T.Mesh(e, mt); o.castShadow = o.receiveShadow = true; return o; };
  const clay = std('#b9a67c', 0.82), tape = std('#17181a', 0.42), box = std('#202326', 0.5), pcb = std('#1f5a36', 0.45); for (let i = 0; i < 4; i++) { const b = slab(0.072, 0.19, 0.046, 0.006, clay); b.position.set(-0.117 + i * 0.078, 0.024, 0); b.rotation.y = (i - 1.5) * 0.02; g.add(b); } for (const z of [-0.055, 0.055]) { const t = slab(0.325, 0.024, 0.052, 0.003, tape); t.position.set(0, 0.025, z); g.add(t); }
  const c = slab(0.135, 0.085, 0.030, 0.004, box); c.position.set(-0.03, 0.066, 0); g.add(c); const p = slab(0.062, 0.05, 0.010, 0.001, pcb); p.position.set(0.085, 0.057, 0.008); g.add(p); for (let i = 0; i < 4; i++) { const k = new T.Mesh(new T.CylinderGeometry(0.0045, 0.0045, 0.012, 12), std(i % 2 ? '#2b3a55' : '#6a6d70', 0.35, i % 2 ? 0 : 0.8)); k.position.set(0.066 + i * 0.013, 0.067, 0.018 - (i % 2) * 0.016); g.add(k); }
  [['#a31515', -0.09, 0.05], ['#c9a21a', 0.0, 0.07], ['#1f4f9a', 0.10, 0.045]].forEach(([col, x, h], i) => { const w = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3([V(-0.06 + i * 0.03, 0.074, -0.04), V((x - 0.03) * 0.5, 0.075 + h, -0.075), V(x, 0.055 + h * 0.3, -0.092), V(x, 0.03, -0.080)]), 26, 0.0024, 7), std(col, 0.4)); w.castShadow = true; g.add(w); });
  const cv = new OffscreenCanvas(128, 48), x = cv.getContext('2d'), tx = new T.CanvasTexture(cv), s = new T.Mesh(new T.PlaneGeometry(0.088, 0.036), new T.MeshBasicMaterial({ map: tx, toneMapped: false })); tx.colorSpace = T.SRGBColorSpace; s.rotation.x = -Math.PI / 2; s.position.set(-0.03, 0.0822, 0.012); g.add(s); const led = new T.Mesh(new T.SphereGeometry(0.0045, 12, 8), new T.MeshBasicMaterial({ color: new T.Color(6, 0.2, 0.1) })); led.position.set(-0.078, 0.082, -0.026); g.add(led);
  g.show = t => { x.fillStyle = '#140302'; x.fillRect(0, 0, 128, 48); x.fillStyle = '#ff3b22'; x.font = '700 42px ui-monospace, Consolas, monospace'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(t, 64, 26); tx.needsUpdate = true; }; g.led = led; g.scr = s; return g;
}
export const ops = Base => ({
  bomb: class Bomb extends Base {
    start() {
      const G = this.G, M = this.M, cut = by({ easy: 0.5, normal: 0.66, hard: 0.85 }, G.lv) * (M.thin || 1); this.at = apart(M.intel, 3, 15, G.pl.pos, 14).map(q => { const o = device(); o.position.set(q.p[0], rest(G, M, q) + 0.002, q.p[2]); o.rotation.y = rnd(-0.6, 0.6); G.scene.add(o); return { n: q.n, o, p: o.position, k: 0 }; }); this.got = 0; this.time = by({ easy: 330, normal: 270, hard: 235 }, G.lv) + (M.deep ? 20 : 0); this.max = this.time; this.sec = -1;
      for (const p of this.away()) if (R() < cut) this.put(p); G.say('폭탄 셋이 돌아가고 있다. 가까이 가서 F 를 누르고 있어라', 5);
    }
    label() { return [`해체 ${this.got}/3`, clk(this.time)]; }
    alert() { if (!this.alarmed) { this.alarmed = true; this.stage = 1; this.more = this.t + rnd(30, 45); } }
    // F 를 누르고 있는 동안 일이 된다. 총은 내린다
    using() { const p = this.G.pl.pos; return this.at.find(b => !b.done && Math.hypot(b.p.x - p.x, b.p.z - p.z) < 1.55 && Math.abs(b.p.y - (this.G.pl.gy || 0)) < 1.9); }
    update(dt) {
      const G = this.G; this.t += dt; this.time -= dt; const s = Math.ceil(this.time); if (s !== this.sec) { this.sec = s; for (const b of this.at) if (!b.done) { b.o.show(clk(this.time)); b.o.led.visible = s % 2 === 0; } const near = this.at.filter(b => !b.done).sort((a, b) => a.p.distanceToSquared(G.pl.pos) - b.p.distanceToSquared(G.pl.pos))[0]; if (near && (s % 2 === 0 || s < 30)) G.snd.play('beep', 0.55, s < 30 ? 1.5 : 1.15, near.p, { near: 3, roll: 1.4 }); if (s === 60) G.say('일 분 남았다', 2.4); if (s === 20) G.say('이십 초 남았다', 2.4); }
      const b = this.using(); if (b && G.keys.KeyF && G.pl.hp > 0) { if (!this.on) { this.on = 1; G.snd.play('cover', 0.6, 1.3); } b.k += dt / (by({ easy: 3.4, normal: 4.4, hard: 5.2 }, G.lv) * (G.pk('hands') ? 0.8 : 1)); G.arms.raise = Math.max(G.arms.raise, 0.95); G.work(b.k, '해체하는 중'); if (Math.floor(b.k * 5) !== b.q) { b.q = Math.floor(b.k * 5); G.snd.play('tick', 0.6, 1 + b.k * 0.4); } if (b.k >= 1) this.off(b); } else { if (this.on) { this.on = 0; G.work(0); } if (b) { b.k = Math.max(0, b.k - dt * 0.35); if (!this.tip) { this.tip = 1; G.say('F 를 누르고 있으면 해체한다', 2); } } }
      if (this.more && this.t > this.more) { this.more = this.got < 3 ? this.t + rnd(45, 60) : 0; G.queue.push(...['rifle', 'smg', 'm4', 'shot'].slice(0, by({ easy: 2, normal: 3, hard: 4 }, G.lv))); G.say('증원이 온다', 2); }
      if (this.time <= 0 && !this.blown) { this.blown = 1; for (const q of this.at) if (!q.done) { G.nades.blast(q.p.clone().setY(q.p.y + 0.2), null, 1.6); } G.shake(1.4); G.lose('폭탄이 터졌다', '셋을 다 해체하기 전에 시간이 끝났다. 가까운 것부터 돌고, 적은 꼭 막아서는 것만 상대해라.'); }
    }
    off(b) { const G = this.G; b.done = 1; b.o.show('0FF'); b.o.led.visible = false; b.o.scr.material.color.set('#3a3a3a'); this.on = 0; G.work(0); this.got++; this.stage = Math.min(2, this.got); G.snd.play('beep', 0.7, 0.7); G.resupply(0.5); G.st.obj = this.got / 3; if (this.got >= 3) { G.say('셋 다 멈췄다', 2); return G.finish(true); } G.queue.push(...['rifle', 'm4', 'smg', 'shot', 'rifle'].slice(0, by({ easy: 2, normal: 3, hard: 4 }, G.lv) + this.got - 1), ...(this.got === 2 ? ['shield'] : [])); G.say(`하나 멈췄다. ${3 - this.got}개 남았다`, 2.6); }
    mark() { return this.at.filter(b => !b.done).map(b => ({ p: b.p, c: 'goal', n: b.n })); }
    end() { this.G.work(0); for (const b of this.at || []) this.G.scene.remove(b.o); }
    result() { return ['폭탄 셋을 모두 멈췄다', '당했다']; }
  },
  hunt: class Hunt extends Base {
    start() {
      const G = this.G, M = this.M, cut = by({ easy: 0.45, normal: 0.6, hard: 0.8 }, G.lv) * (M.thin || 1), Z = (this.Z = apart(M.zones || M.intel, 3, 16, G.pl.pos, 26).map(q => ({ n: q.n, p: V(q.p[0], 0, q.p[2]) })).sort((a, b) => b.p.distanceTo(G.pl.pos) - a.p.distanceTo(G.pl.pos))), way = Z.map(z => { const s = G.world.nav.dist(z.p.x, z.p.z) > 0.4 ? z.p : G.nearSpot(z.p, 1) || z.p; return [s.x, s.z]; });
      for (const p of this.away()) if (R() < cut) this.put(p); const at = way[0], ring = (i, r) => [at[0] + Math.cos(i * 2.1) * r, at[1] + Math.sin(i * 2.1) * r]; this.vip = this.put([...at, 0, 'vip', way]); this.guard = by({ easy: ['rifle', 'm4'], normal: ['rifle', 'm4', 'smg'], hard: ['heavy', 'rifle', 'm4', 'smg'] }, G.lv).map((k, i) => { const q = ring(i, 1.5); return this.put([...q, 0, k, way]); }); G.say('표적은 세 곳을 돌아다닌다. 찾아서 쓰러뜨려라', 5); this.spot = 0;
    }
    label() { const v = this.vip; return v.dead ? ['탈출', this.M.gate || '정문'] : this.run ? ['표적이 달아난다', `${Math.round(v.m.pos.distanceTo(this.G.pl.pos))}m`] : ['표적 찾기', this.spot > 0 ? `${Math.round(v.m.pos.distanceTo(this.G.pl.pos))}m` : '세 곳 중 하나']; }
    alert() { if (this.alarmed) return; this.alarmed = true; this.stage = 1; this.G.st.seen = 1; this.go = this.t + by({ easy: 40, normal: 30, hard: 22 }, this.G.lv); this.G.snd.siren(true); this.G.say('들켰다. 표적이 곧 달아난다', 3); }
    kill(f) { if (f !== this.vip) return; const G = this.G; G.st.obj = 1; this.stage = 2; this.run = 0; G.snd.siren(false); G.resupply(0.6); G.say(`표적을 쓰러뜨렸다. ${this.M.gate || '정문'}으로 빠져나가라`, 3.4); G.queue.push(...['rifle', 'smg', 'm4', 'shot', 'rifle'].slice(0, by({ easy: 2, normal: 4, hard: 5 }, G.lv))); }
    update(dt) {
      const G = this.G, v = this.vip, p = G.pl.pos; this.t += dt; if (v.dead) { if (Math.hypot(p.x - this.M.exit[0], p.z - this.M.exit[1]) < 3.2) G.finish(true); return; }
      this.spot -= dt; if ((this.lt = (this.lt || 0) - dt) <= 0) { this.lt = 0.3; const e = v.eye(V()), d = e.clone().sub(G.pl.eye), L = d.length(); d.multiplyScalar(1 / L); const f = V(0, 0, -1).transformDirection(G.view.cam.matrixWorld); if (L < 60 && f.dot(d) > 0.8 && !G.world.ray(G.pl.eye, d, L - 0.3, {})) { if (this.spot <= 0 && !this.told) { this.told = 1; G.say('표적을 찾았다', 2); } this.spot = 5; } }
      if (this.go && this.t > this.go && !this.run) { this.run = 1; const E = this.M.entry.map(([x, z]) => ({ x, z, d: Math.hypot(x - p.x, z - p.z), w: G.world.nav.path(v.m.pos.x, v.m.pos.z, x, z) })).filter(e => e.w && Math.hypot(e.x - v.m.pos.x, e.z - v.m.pos.z) > 34).sort((a, b) => b.d - a.d); this.out = E[Math.floor(R() * Math.min(3, E.length))] || { x: this.M.entry[0][0], z: this.M.entry[0][1] }; v.alert = true; G.say('표적이 달아난다. 막아라', 3); G.snd.play('radio', 0.6, 0.9); }
      if (this.run) { if ((v.st !== 'move' || v.next !== 'esc') && v.st !== 'stun') { v.free(); if (!v.goto(this.out.x, this.out.z, 'esc')) v.st = 'think'; } if (Math.hypot(v.m.pos.x - this.out.x, v.m.pos.z - this.out.z) < 1.4) { v.hp = 0; v.m.visible = false; G.lose('표적이 달아났다', '들키고 나면 표적은 곧 빠져나간다. 조용히 다가가거나, 달아날 길목을 먼저 막아라.'); } for (const g of this.guard) if (!g.dead && g.st !== 'move' && g.st !== 'peek' && R() < dt * 0.4) g.goto(v.m.pos.x, v.m.pos.z, 'think'); }
    }
    mark() { const v = this.vip; if (v.dead) return [{ p: V(this.M.exit[0], 0, this.M.exit[1]), c: 'goal', n: this.M.gate || '정문' }]; if (this.run) return [{ p: v.m.pos, c: 'foe' }, { p: V(this.out.x, 0, this.out.z), c: 'goal', n: '달아날 길' }]; return [...this.Z.map(z => ({ p: z.p, c: 'goal', n: z.n })), ...(this.spot > 0 ? [{ p: v.m.pos, c: 'foe' }] : [])]; }
    end() { this.G.snd.siren(false); }
    result() { return [this.G.st.seen ? '표적을 쓰러뜨리고 빠져나왔다' : '아무도 모르게 표적을 지웠다', '당했다']; }
  },
});
