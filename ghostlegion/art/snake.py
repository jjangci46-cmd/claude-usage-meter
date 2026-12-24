"""폐선의 쇠뱀: 버려진 열차를 삼켜 그 쇠를 제 비늘로 두른 괴물. 옆구리 창문 자국에 붉은 불이 남아 있다. dragon.py 와 같은 뼈 30개(날개와 발 뼈는 비워 둔다). python snake.py 출력폴더"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game3d/art'))
from dragon import *
C = dict(top='#1c1b20', mid='#2e2a2e', stripe='#4a3230', belly='#26262c', horn='#6a6e78', lamp='#ff5a3a', win='#ff3a1e')


def build(out):
    rs = np.random.RandomState(3); m = Mesh(); piv = np.zeros((30, 3)); piv[1] = (0, -.16, -.35); piv[N0:N0 + 20, 2] = [spine_z(i) for i in range(20)]; piv[22:, 2] = spine_z(6)
    W = lambda v, *bw: (np.repeat(np.array([[b for b, _ in bw] + [0] * (4 - len(bw))]), len(v), 0), np.repeat(np.array([[w for _, w in bw] + [0.] * (4 - len(bw))]), len(v), 0))
    def body(v): t = np.clip(-np.asarray(v)[:, 2] / SEG - .55, -1, 19); a = np.floor(t).astype(int); f = t - a; j = np.zeros((len(v), 4), int); w = np.zeros((len(v), 4)); j[:, 0] = np.where(a < 0, 0, a + N0); j[:, 1] = np.minimum(a + 1, 19) + N0; f = f * f * (3 - 2 * f); w[:, 0] = 1 - f; w[:, 1] = f; return j, w
    hd = lambda v: W(v, (0, 1.)); jw = lambda v: W(v, (1, 1.)); rd = lambda i: np.interp(i, [0, .6, 1.4, 3, 6, 10, 14, 18, 20, 21.4], [.70, .78, .98, 1.08, 1.16, 1.16, .96, .62, .34, .03]); IR = M('#ffffff', .30, .7, 'metal', tile=.8)
    sq = lambda a: (np.sign(sin(a)) * abs(sin(a)) ** .62, np.sign(cos(a)) * abs(cos(a)) ** .62)         # 네모에 가까운 단면: 객차처럼
    # 몸: 겹쳐 끼운 쇠 마디 스물둘
    for k in range(22):
        z0, z1 = .15 - k * SEG * .965, .15 - (k + 1) * SEG * .965 - .20; nz_, nr = 6, 28; Z = np.linspace(z0, z1, nz_); th = np.linspace(0, 2 * pi, nr, endpoint=False); vv, col, uv = [], [], []
        for q, z in enumerate(Z):
            i = np.clip(-z / SEG, 0, 21.4); r = float(rd(i)) * (1.05 - .10 * q / (nz_ - 1))
            for a in th:
                x, y = sq(a); vv.append((x * r * .94, y * r * .98, z)); c = rgb(C['top']) if y > .72 else rgb(C['stripe']) if .02 < y < .60 and True else rgb(C['mid']) if y > -.62 else rgb(C['belly']); col.append(c * (.62 if q in (0, nz_ - 1) else 1) * rs.uniform(.90, 1.06)); uv.append((a * r, z))
        vv = np.array(vv); f = np.array([t for i in range(nz_ - 1) for j in range(nr) for t in ((i * nr + j, (i + 1) * nr + j, i * nr + (j + 1) % nr), (i * nr + (j + 1) % nr, (i + 1) * nr + j, (i + 1) * nr + (j + 1) % nr))]); c0 = vv[f[0]]; f = f if np.cross(c0[1] - c0[0], c0[2] - c0[0]) @ (c0.mean(0) * V(1, 1, 0)) > 0 else f[:, ::-1]; m.add(vv, f, IR, np.array(uv), smooth=True, col=np.clip(np.array(col), 0, 1.3), skin=body(vv))
        zc = (z0 + z1 + .2) / 2; r = float(rd(np.clip(-zc / SEG, 0, 21)))
        if 0 < k < 19:                                                                              # 옆구리 창문
            for e in (-1, 1):
                v, f = box((.05, r * .42, .72 * min(1, r)), (e * r * .925, r * .30, zc), .02); on = rs.rand() < .55; m.add(v, f, M(C['win'], .3, 0, glow=.95) if on else M('#1a1c24', .2), None, crease=30, skin=body(v)); v, f, u = tube([(e * r * .955, r * .30 + p * r * .25, zc + q_ * .40 * min(1, r)) for p, q_ in ((1, 1), (1, -1), (-1, -1), (-1, 1), (1, 1))], .028, 5); m.add(v, f, M(C['horn'], .3, 1, 'metal', tile=2), u, skin=body(v))
        for e in (-1, 1): v, f = box((.10, r * .16, .8), (e * r * .30, r * 1.0, zc), .02); m.add(v, f, M(C['horn'], .35, 1, 'metal', tile=2), None, crease=30, skin=body(v))
        if k in (3, 7, 11):                                                                         # 등의 집전 장치 가시
            for e in (-1, 1): v, f, u = tube([(e * .30, r, zc + .3), (e * .46, r + .55, zc), (e * .20, r + 1.05, zc - .35)], [.06, .05, .03], 7); m.add(v, f, M('#3a3e48', .35, 1, 'metal', tile=2), u, crease=50, skin=body(v))
            v, f, u = tube([(-.75, r + 1.06, zc - .35), (.75, r + 1.06, zc - .35)], .05, 7); m.add(v, f, M('#3a3e48', .35, 1, 'metal', tile=2), u, skin=body(v))
    # 머리: 앞이 뭉툭한 기관차
    def ring(L_, k=26): return loft([[(sq(2 * pi * j / k)[0] * w, c + sq(2 * pi * j / k)[1] * (h if sq(2 * pi * j / k)[1] > 0 else h * fl), z) for j in range(k)] for z, w, h, c, fl in L_])
    v, f = ring([(-1.0, .60, .60, .06, 1), (-.7, .96, .80, .12, .7), (0, 1.08, .88, .14, .40), (.8, 1.04, .84, .12, .34), (1.5, .94, .72, .06, .32), (1.95, .80, .56, .02, .34), (2.15, .56, .36, .0, .5), (2.2, .05, .05, .0, 1)]); col = np.array([rgb(C['top']) if y > .72 else rgb(C['stripe']) if .22 < y < .56 else rgb(C['mid']) for x, y, z in v]); m.add(v, f, IR, v[:, [2, 1]], col=col, crease=50, skin=hd(v)); v, f = box((1.26, .36, .10), (0, .56, 1.60), .04); m.add(move(v, rx(-28), (0, -.62, .56)) if False else v, f, M('#141a26', .10, .2, 'plain', tile=1), None, crease=30, skin=hd(v))
    v, f = ring([(-.55, .74, .12, -.20, 2.6), (.3, .98, .10, -.20, 3.2), (1.2, .90, .09, -.22, 3.2), (1.9, .74, .08, -.24, 3.0), (2.2, .50, .05, -.24, 2.4), (2.28, .04, .02, -.26, 1)]); m.add(v, f, M('#3a3e48', .35, .9, 'metal', tile=1), None, crease=50, skin=jw(v)); v, f, u = ball((.56, .06, 1.0), (0, -.14, .9), 12); m.add(v, f, M('#ff3a1a', .4, 0, glow=.9), u, skin=jw(v))
    fg = M('#c8ccd4', .20, 1, 'metal', tile=2)
    for e in (-1, 1):
        for i in range(8): z = .35 + i * .22; w = np.interp(z, [.3, 1.2, 1.7, 2.1], [.92, .86, .76, .58]); v, f, u = lathe([(.075, 0), (.05, -.16), (.002, -.36)], 4); m.add(v + V(e * w, -.08, z), f, fg, u, crease=20, skin=hd(v)); v, f, u = lathe([(.002, .28), (.045, .12), (.065, 0)], 4); m.add(v + V(e * (w - .12), -.26, z - .08), f, fg, u, crease=20, skin=jw(v))
        for i in range(2): v, f, u = lathe([(.075, 0), (.05, -.16), (.002, -.36)], 4); m.add(v + V(e * (.16 + .22 * i), -.06, 2.08), f, fg, u, crease=20, skin=hd(v))
        v, f, u = lathe([(.26, -.06), (.27, .04), (.22, .08), (.001, .05)], 22); m.add(move(v, rx(82), (e * .58, .20, 1.98)), f, M(C['horn'], .3, 1, 'metal', tile=2), u, crease=40, skin=hd(v)); v, f, u = ball((.20, .20, .07), (e * .58, .20, 2.04), 16); m.add(v, f, M(C['lamp'], .1, 0, glow=1.0), u, skin=hd(v)); v, f, u = tube([(e * .92, .66, 1.30), (e * .98, .70, .6), (e * .98, .60, -.2)], [.05, .10, .03], 7); m.add(v, f, M(C['mid'], .3, .7, 'metal', tile=1), u, crease=60, skin=hd(v))
        v, f, u = tube([(e * .40, .86, .2), (e * .44, 1.18, .12), (e * .62, 1.28, .40)], [.09, .08, .11], 10); m.add(v, f, M('#3a3e48', .3, 1, 'metal', tile=2), u, crease=50, skin=hd(v))                 # 뿔이 된 경적
        for j in range(4): v, f, u = tube([(e * (.10 + .20 * j), -.52, 1.9 - .06 * j), (e * (.12 + .24 * j), -.78, 2.42 - .16 * j)], [.05, .035], 5); m.add(v, f, M('#8a8e98', .3, 1, 'metal', tile=2), u, crease=40, skin=jw(v))         # 턱 밑의 쇠 이빨
    d = cast.clean(m.join()); d['ao'] = cast.shade(d, far=2.2); q, a = forge.encode(d); meta = dict(mesh=q, rest=piv.round(5).tolist(), seg=SEG); e = forge.simplify(d, 5200); e['n'] = cast.renormal(e); q2, b2 = forge.encode(e); meta['lo'] = q2; a.update({'lo_' + k: v for k, v in b2.items()}); print('serpent', q['tris'], forge.save(f'{out}/serpent.json', meta, a) // 1024, 'KB')


def daggers(out):
    """단검 넷. 손잡이 가운데가 원점, 칼날이 +x"""
    from cast import Mesh, sword; lea = M('#1c1a22', .7, 0, 'leather', tile=6); st = M('#a8adb8', .26, 1, 'metal', tile=2); dk = M('#2a2c38', .28, .8, 'metal', tile=2); go = M('#c8a050', .30, 1, 'metal', tile=3); O = {}
    def grip(m, g=.062, c=lea, pom=dk, r=.0145): v, f, uv = tube([(x, 0, 0) for x in np.linspace(-g, g, 11)], [r + .0014 * (i % 2) for i in range(11)], 10, flat=(1, 1.3)); m.add(v, f, c, uv); v, f, uv = ball((.018, .024, .018), (-g - .012, 0, 0), 10); m.add(v, f, pom, uv); return m
    def blade(m, L, w, mat, curve=0., x0=.075, edge=None, teeth=0, tip=.80):
        R_ = []; n = 23
        for i in range(n): t = i / (n - 1); x = x0 + L * t; c = curve * t * t; k = w * (1 - .15 * t) * (1 if t < tip else max(.02, 1 - ((t - tip) / (1 - tip)) ** 1.5)); q = k * (1 - .28 * teeth * (i % 3 == 1) * (.15 < t < .7)); R_.append([(x, c + k, 0), (x, c + k * .3, .0065), (x, c - k * .5, .0045), (x, c - q, 0), (x, c - k * .5, -.0045), (x, c + k * .3, -.0065)])
        v, f = loft(R_); m.add(v, f, mat, crease=24); edge and m.add(*(lambda q: (q[0], q[1], edge, q[2]))(tube([(r[3][0], r[3][1] + .002, 0) for r in R_], .0030, 5))); return R_
    m = Mesh(); blade(m, .30, .021, st, 0); v, f = box((.018, .085, .022), (.070, 0, 0), .004); m.add(v, f, M('#5a5c66', .4, 1, 'metal'), crease=30); O['dg_steel'] = grip(m)
    # 쇠뱀의 이빨: 넓적하고 톱니가 있다
    m = Mesh(); blade(m, .38, .034, M('#26262c', .26, .9, 'metal', tile=2), -.03, edge=M('#ff4a2a', .4, 0, glow=.9), teeth=1.2, tip=.66); v, f = box((.030, .10, .040), (.072, 0, 0), .006); m.add(v, f, M('#8a8e98', .34, 1, 'metal', tile=2), crease=30); O['dg_fang'] = grip(m, .062, M('#3a1418', .8, 0, 'cloth', tile=6), M('#8a8e98', .3, 1, 'metal'))
    # 목 없는 기사의 대검을 둘로 나눈 것
    m = Mesh(); blade(m, .44, .026, M('#4a4e58', .2, 1, 'metal', tile=2), 0, edge=M('#d8f0ff', .3, 0, glow=1.0), tip=.80); v, f = box((.024, .150, .030), (.074, 0, 0), .006); m.add(v, f, M('#1e2026', .26, 1, 'metal', tile=2), crease=30); O['dg_knight'] = grip(m, .066, M('#141418', .6, 0, 'leather', tile=6), M('#8e949e', .3, 1, 'metal'))
    # 도깨비불을 가둔 뼈칼
    m = Mesh(); blade(m, .48, .024, M('#e4dcc8', .3, 0, 'rock', tile=4), -.045, edge=M('#ff2a4a', .2, 0, glow=1.0), tip=.5); v, f, uv = ball((.024, .024, .024), (.076, 0, 0), 14); m.add(v, f, M('#ff2a4a', .1, 0, glow=1.0), uv)
    for e in (-1, 1): v, f, uv = tube([(.058, e * .012, 0), (.076, e * .050, 0), (.104, e * .044, 0)], [.010, .010, .002], 7); m.add(v, f, M('#c79a45', .3, 1, 'metal', tile=3), uv)
    O['dg_oni'] = grip(m, .064, M('#2a1014', .5, 0, 'leather', tile=6), M('#e4dcc8', .4, 0, 'rock'))
    # 베어 낸 십 년: 유리날 속에서 금빛 모래가 흐른다
    m = Mesh(); blade(m, .46, .028, M('#bfe0ea', .06, .2, 'plain', tile=1), .02, edge=M('#ffd27a', .2, 0, glow=1.0), tip=.62); v, f, uv = tube([(.10, .006, 0), (.30, .010, 0), (.50, .022, 0)], [.006, .008, .001], 6); m.add(v, f, M('#ffc04a', .2, 0, glow=1.0), uv)
    for x in (.070, .098): v, f, uv = tube([(x, sin(a) * .040, cos(a) * .018) for a in np.linspace(0, 2 * pi, 17)], .006, 6, False); m.add(v, f, go, uv)
    O['dg_year'] = grip(m, .064, M('#203a44', .6, 0, 'leather', tile=6), go)
    # 심해의 이빨: 푸른 산호가 엉긴 넓은 칼
    m = Mesh(); blade(m, .50, .036, M('#1c4a52', .22, .8, 'metal', tile=2), .04, edge=M('#4affd8', .3, 0, glow=1.0), teeth=.5, tip=.6)
    for i in range(5): x = .12 + .07 * i; v, f, uv = tube([(x, -.030, 0), (x + .02, -.052 - .008 * (i % 2), .006), (x + .035, -.066, -.004)], [.008, .006, .001], 6); m.add(v, f, M('#e0705a', .6, 0, 'rock', tile=4), uv)
    O['dg_tide'] = grip(m, .066, M('#12262a', .6, 0, 'leather', tile=6), M('#c8a050', .4, 1, 'metal'))
    meta, A = {}, {}
    for k, q in O.items(): d = cast.clean(q.join()); d['ao'] = cast.shade(d, far=.12); meta[k], a = forge.encode(d); A.update({f'{k}_{x}': y for x, y in a.items()})
    print('단검', list(meta), forge.save(f'{out}/blades.json', meta, A) // 1024, 'KB')


if __name__ == '__main__': build(sys.argv[1]); daggers(sys.argv[1])
