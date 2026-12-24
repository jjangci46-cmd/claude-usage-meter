// 지하철역의 숨: 끊어진 전선에서 튀는 불꽃(전등이 켜졌을 때만), 천장에서 떨어지는 물방울
import * as T from 'three';
const R = Math.random, rn = a => (R() - 0.5) * 2 * a, p = new T.Vector3(), v = new T.Vector3();
const WIRES = [[11.6, 6.25, -17.4], [-13.2, 6.2, -11.9], [-2.4, 6.3, -23.0], [20.2, 6.2, -12.4], [-24.4, 3.35, -37.1], [9.7, 3.3, -37.1], [30.6, 3.35, -36.5]], DRIPS = [[10.2, 7.3, -18.8], [12.0, 7.3, -17.2], [-13.9, 7.3, -11.2], [8.9, 4.0, -37.4], [-6.2, 5.2, -45.2], [14.4, 5.2, -47.9], [-29.6, 5.2, -45.4], [26.4, 6.9, -21.6]];
export class Air {
  constructor(G) { this.G = G; this.t = 2; this.D = DRIPS.map(() => R() * 2); this.n = 0; }
  update(dt) {
    const G = this.G, e = G.pl.eye; if (!G.night && (this.t -= dt) <= 0) {
      if (this.n <= 0) { this.n = 2 + Math.floor(R() * 4); this.w = WIRES[Math.floor(R() * WIRES.length)]; } this.n--; this.t = this.n > 0 ? 0.05 + R() * 0.16 : 2.5 + R() * 5; const w = this.w; p.set(...w); if (p.distanceTo(e) < 30) { for (let i = 0; i < 9; i++) G.fx.part(p, v.set(rn(1.6), rn(0.9), rn(1.6)), { s: 0.004, k: 0, c: [20, 24, 34], d: 0.25 + R() * 0.5, drag: 0.7 }); G.fx.flash(p.clone(), 0.32); G.snd.play('tick', 0.35, 1.7 + R() * 0.6, p, { near: 1.6 }); }
    }
    DRIPS.forEach((d, i) => { if ((this.D[i] -= dt) > 0) return; this.D[i] = 0.5 + R() * 2.4; p.set(d[0] + rn(0.05), d[1], d[2] + rn(0.05)); if (p.distanceTo(e) < 16) G.fx.part(p, v.set(0, -0.1, 0), { s: 0.0045, k: 1, c: [0.10, 0.12, 0.13].map(x => x * (G.night ? 0.05 : 1)), d: 0.9, floor: 1, drag: 0.02 }); });
  }
}
