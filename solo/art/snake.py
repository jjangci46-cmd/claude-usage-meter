"""푸른 독니 카사카: 거대한 뱀. dragon.py 와 같은 뼈 30개(날개와 발 뼈는 비워 둔다). python snake.py 출력폴더"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game3d/art'))
from dragon import *
C = dict(top='#16324a', mid='#2f7190', spot='#8ad8e8', belly='#d8dcc0', horn='#1c2a38', eye='#ffe24a', fang='#eaf6d8')


def build(out):
    rs = np.random.RandomState(3); m = Mesh(); piv = np.zeros((30, 3)); piv[1] = (0, -.16, -.35); piv[N0:N0 + 20, 2] = [spine_z(i) for i in range(20)]; piv[22:, 2] = spine_z(6)
    W = lambda v, *bw: (np.repeat(np.array([[b for b, _ in bw] + [0] * (4 - len(bw))]), len(v), 0), np.repeat(np.array([[w for _, w in bw] + [0.] * (4 - len(bw))]), len(v), 0))
    def body(v): t = np.clip(-np.asarray(v)[:, 2] / SEG - .55, -1, 19); a = np.floor(t).astype(int); f = t - a; j = np.zeros((len(v), 4), int); w = np.zeros((len(v), 4)); j[:, 0] = np.where(a < 0, 0, a + N0); j[:, 1] = np.minimum(a + 1, 19) + N0; f = f * f * (3 - 2 * f); w[:, 0] = 1 - f; w[:, 1] = f; return j, w
    hd = lambda v: W(v, (0, 1.)); jw = lambda v: W(v, (1, 1.)); rd = lambda i: np.interp(i, [0, .6, 1.4, 3, 6, 10, 14, 18, 20, 21.4], [.60, .62, .86, .98, 1.14, 1.16, .92, .52, .22, .02])
    nz_, nr = 130, 22; Z = np.linspace(.10, -21.4 * SEG, nz_); th = np.linspace(0, 2 * pi, nr, endpoint=False); vv, col, uv = [], [], []
    for z in Z:
        i = -z / SEG; r = float(rd(np.clip(i, 0, 21.4)))
        for a in th:
            x, y = sin(a), cos(a); fl = .94 if y < -.4 else 1.02; vv.append((x * r * 1.06, y * r * fl, z)); s_ = np.clip((-y - .42) * 3.2, 0, 1); d = abs(((i * 1.05) % 1) - .5) * 2 + abs(sin(a / 2)) * 1.5; c = rgb(C['top']) if d > .95 else rgb(C['spot']) if d > .80 else rgb(C['mid']); k = np.clip(abs(x) * 1.2 - .4, 0, 1); c = c * (1 - .35 * k) + rgb(C['mid']) * .35 * k; c = c * (1 - s_) + rgb(C['belly']) * s_; col.append(c * (.82 + .18 * abs(sin(i * pi * 6 + a * 7)))); uv.append((a * r, z))
    vv = np.array(vv); f = np.array([t for i in range(nz_ - 1) for j in range(nr) for t in ((i * nr + j, (i + 1) * nr + j, i * nr + (j + 1) % nr), (i * nr + (j + 1) % nr, (i + 1) * nr + j, (i + 1) * nr + (j + 1) % nr))]); c0 = vv[f[0]]; f = f if np.cross(c0[1] - c0[0], c0[2] - c0[0]) @ (c0.mean(0) * V(1, 1, 0)) > 0 else f[:, ::-1]; m.add(vv, f, M('#ffffff', .26, .1, 'leather', tile=1.1), np.array(uv), smooth=True, col=np.clip(np.array(col), 0, 1.3), skin=body(vv))
    for i in range(46): z = -.6 - i * .66; r = float(rd(-z / SEG)); v, f = loft([[(sin(a) * r * 1.03, -cos(a) * r * .985, z + q) for a in np.linspace(-.80, .80, 7)] for q in (.24, -.40)], False, (False, False)); v = v - V(0, .03, 0); m.add(v, np.vstack([f, f[:, ::-1]]), M(C['belly'], .4, 0, 'plain', tile=1), None, crease=60, skin=body(v))
    for i in range(30):                                                                              # 등 비늘 가시
        z = -.5 - i * .95; r = float(rd(-z / SEG)); h = .30 * r + .10; q = [(-.10 * r, r * .98, z + .30), (.10 * r, r * .98, z + .30), (0, r * .98, z - .40), (0, r + h, z - .50)]; m.add(q, [(0, 1, 3), (1, 2, 3), (2, 0, 3)], M(C['horn'], .4), None, crease=20, skin=body(np.array(q)))
    # 목의 볏: 코브라처럼 넓게 펼친 막
    for e in (-1, 1):
        n, q = 13, 7; v = []
        for i in range(n):
            t = i / (n - 1); z = -.6 - 4.6 * t; r = float(rd(-z / SEG)); w = 1.35 * sin(pi * min(1, t * 1.05 + .02)) ** .7
            for j in range(q): u = j / (q - 1); v.append((e * (r * .75 + w * u), .25 - .30 * u + .10 * sin(t * 14) * u, z - .45 * u))
        v = np.array(v); F = grid(n, q); cc = np.tile(np.linspace(0, 1, q), n)[:, None]; cc = rgb(C['mid']) * (1 - cc) + rgb(C['spot']) * cc
        for g, fc in ((.03, F), (-.03, F[:, ::-1])): m.add(v + V(0, g, 0), fc, M('#ffffff', .4, 0, 'leather', tile=1), None, crease=80, col=cc, skin=body(v))
    # 머리: 넓고 납작한 세모꼴
    def ring(L_, k=18): return loft([[(cos(2 * pi * j / k) * w, c + sin(2 * pi * j / k) * (h if sin(2 * pi * j / k) > 0 else h * fl), z) for j in range(k)] for z, w, h, c, fl in L_])
    v, f = ring([(-1.1, .52, .50, .04, 1), (-.7, .92, .62, .08, .7), (-.1, 1.10, .66, .12, .45), (.5, .98, .56, .10, .35), (1.1, .74, .42, .04, .3), (1.7, .56, .33, -.01, .3), (2.2, .42, .26, -.04, .3), (2.5, .24, .16, -.05, .3), (2.6, .06, .05, -.05, .5)]); t = np.clip((v[:, 1] - .05) / .5, 0, 1)[:, None]; m.add(v, f, M('#ffffff', .24, .1, 'leather', tile=1.4), None, col=rgb(C['mid']) * (1 - t) + rgb(C['top']) * t, crease=60, skin=hd(v))
    v, f = ring([(-.55, .70, .10, -.22, 2.4), (.2, .88, .08, -.22, 2.4), (.9, .66, .07, -.24, 2.2), (1.6, .48, .06, -.25, 2.0), (2.15, .32, .05, -.25, 1.8), (2.4, .08, .03, -.24, 1.5)]); m.add(v, f, M(C['belly'], .35, 0, 'leather', tile=1.4), None, crease=60, skin=jw(v)); v, f, u = ball((.44, .05, 1.0), (0, -.17, .9), 12); m.add(v, f, M('#7a1a3a', .3), u, skin=jw(v))
    fg = M(C['fang'], .16, 0, 'plain', tile=1); vn = M('#6affd0', .2, 0, glow=.75)
    for e in (-1, 1):
        v, f, u = tube([(e * .34, -.04, 1.86), (e * .37, -.40, 1.98), (e * .36, -.86, 1.84), (e * .34, -1.12, 1.62)], [.10, .085, .045, .003], 9); m.add(v, f, fg, u, crease=80, skin=hd(v)); v, f, u = ball((.035, .06, .035), (e * .34, -1.10, 1.63), 8); m.add(v, f, vn, u, skin=hd(v))
        for i in range(8): z = .35 + i * .22; w = np.interp(z, [.3, 1.1, 1.7, 2.2], [.84, .66, .50, .36]); v, f, u = lathe([(.035, 0), (.02, -.12), (.002, -.22)], 6); m.add(v + V(e * w, -.10, z), f, fg, u, skin=hd(v)); v, f, u = lathe([(.002, .15), (.022, .07), (.03, 0)], 6); m.add(v + V(e * (w - .14), -.22, z - .06), f, fg, u, skin=jw(v))
        v, f, u = ball((.10, .15, .20), (e * .82, .34, .55), 14); m.add(v, f, M(C['eye'], .15, 0, glow=.95), u, skin=hd(v)); v, f, u = ball((.025, .13, .035), (e * .915, .34, .58), 8); m.add(v, f, M('#080a0c', .3), u, skin=hd(v)); v, f, u = tube([(e * .52, .50, 1.15), (e * .82, .58, .70), (e * .98, .52, .10), (e * .98, .40, -.55)], [.04, .13, .15, .02], 8); m.add(v, f, M(C['top'], .3, .1, 'leather', tile=1.4), u, crease=80, skin=hd(v)); v, f, u = ball((.05, .035, .08), (e * .20, .13, 2.32), 8); m.add(v, f, M('#080a0c', .5), u, skin=hd(v))
        for p, r in (([(.62, .52, -.40), (.92, .84, -1.1), (1.0, .92, -1.9)], [.17, .10, .004]), ([(.86, .20, -.60), (1.25, .30, -1.2), (1.42, .26, -1.8)], [.14, .08, .003])): v, f, u = tube([(e * x, y, z) for x, y, z in p], r, 8); m.add(v, f, M(C['horn'], .35), u, crease=70, skin=hd(v))
    for e in (-1, 1): v, f, u = tube([(0, -.20, 1.9), (0, -.24, 2.7), (e * .05, -.26, 3.1), (e * .20, -.20, 3.5)], [.05, .035, .025, .003], 6, flat=(1.2, .5)); m.add(v, f, M('#c02848', .3), u, skin=jw(v))
    d = cast.clean(m.join()); d['ao'] = cast.shade(d, far=2.2); q, a = forge.encode(d); meta = dict(mesh=q, rest=piv.round(5).tolist(), seg=SEG); e = forge.simplify(d, 4200); e['n'] = cast.renormal(e); q2, b2 = forge.encode(e); meta['lo'] = q2; a.update({'lo_' + k: v for k, v in b2.items()}); print('kasaka', q['tris'], forge.save(f'{out}/kasaka.json', meta, a) // 1024, 'KB')


def daggers(out):
    """단검 다섯. 손잡이 가운데가 원점, 칼날이 +x"""
    from cast import Mesh, sword; lea = M('#1c1a22', .7, 0, 'leather', tile=6); st = M('#a8adb8', .26, 1, 'metal', tile=2); dk = M('#2a2c38', .28, .8, 'metal', tile=2); go = M('#c8a050', .30, 1, 'metal', tile=3); O = {}
    def grip(m, g=.062, c=lea, pom=dk, r=.0145): v, f, uv = tube([(x, 0, 0) for x in np.linspace(-g, g, 11)], [r + .0014 * (i % 2) for i in range(11)], 10, flat=(1, 1.3)); m.add(v, f, c, uv); v, f, uv = ball((.018, .024, .018), (-g - .012, 0, 0), 10); m.add(v, f, pom, uv); return m
    def blade(m, L, w, mat, curve=0., x0=.075, edge=None, teeth=0, tip=.80):
        R_ = []; n = 23
        for i in range(n): t = i / (n - 1); x = x0 + L * t; c = curve * t * t; k = w * (1 - .15 * t) * (1 if t < tip else max(.02, 1 - ((t - tip) / (1 - tip)) ** 1.5)); q = k * (1 - .28 * teeth * (i % 3 == 1) * (.15 < t < .7)); R_.append([(x, c + k, 0), (x, c + k * .3, .0065), (x, c - k * .5, .0045), (x, c - q, 0), (x, c - k * .5, -.0045), (x, c + k * .3, -.0065)])
        v, f = loft(R_); m.add(v, f, mat, crease=24); edge and m.add(*(lambda q: (q[0], q[1], edge, q[2]))(tube([(r[3][0], r[3][1] + .002, 0) for r in R_], .0030, 5))); return R_
    m = Mesh(); blade(m, .30, .021, st, 0); v, f = box((.018, .085, .022), (.070, 0, 0), .004); m.add(v, f, M('#5a5c66', .4, 1, 'metal'), crease=30); O['dg_steel'] = grip(m)
    m = Mesh(); blade(m, .40, .026, M('#e8eed8', .22, 0, 'rock', tile=5), -.050, edge=M('#6affd0', .3, 0, glow=.8), tip=.45); v, f, uv = tube([(.074, .045, 0), (.082, 0, 0), (.074, -.045, 0)], [.010, .016, .010], 8); m.add(v, f, M('#1a3a4a', .3, .6, 'metal'), uv); O['dg_kasaka'] = grip(m, .062, M('#1f4a5a', .6, 0, 'leather', tile=6), M('#8ad8e8', .2, .2))
    m = Mesh(); blade(m, .42, .032, dk, -.012, edge=M('#ff4a3a', .4, 0, glow=.8), teeth=1); v, f = box((.026, .12, .026), (.072, 0, 0), .006); m.add(v, f, go, crease=30); [m.add(*(lambda q: (q[0], q[1], go, q[2]))(tube([(.072, e * .055, 0), (.095, e * .085, 0), (.13, e * .088, 0)], [.011, .008, .002], 7))) for e in (-1, 1)]; O['dg_killer'] = grip(m, .064, M('#4a1218', .6, 0, 'leather', tile=6), go)
    m = Mesh(); blade(m, .46, .028, M('#1a1626', .16, .5, 'metal', tile=2), -.03, edge=M('#8a5aff', .3, 0, glow=1.0), tip=.6)
    for i in range(3): v, f, uv = tube([(.10 + i * .07, .026, 0), (.09 + i * .07, .052 - .006 * i, 0)], [.008, .001], 6); m.add(v, f, M('#1a1626', .2, .5, 'metal'), uv)
    v, f, uv = ball((.016, .016, .016), (.074, 0, 0), 12); m.add(v, f, M('#a07aff', .2, 0, glow=1.0), uv); v, f, uv = tube([(.066, .060, 0), (.078, .02, 0), (.078, -.02, 0), (.066, -.060, 0)], [.003, .012, .012, .003], 8); m.add(v, f, dk, uv); O['dg_shadow'] = grip(m, .064, M('#120e1c', .5, 0, 'leather', tile=6), dk)
    meta, A = {}, {}
    for k, q in O.items(): d = cast.clean(q.join()); d['ao'] = cast.shade(d, far=.12); meta[k], a = forge.encode(d); A.update({f'{k}_{x}': y for x, y in a.items()})
    print('단검', list(meta), forge.save(f'{out}/blades.json', meta, A) // 1024, 'KB')


if __name__ == '__main__': build(sys.argv[1]); daggers(sys.argv[1])
