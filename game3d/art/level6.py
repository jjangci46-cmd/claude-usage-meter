"""야영지와 결말의 봄 언덕. python level6.py 출력.json camp|dawn"""
import stage; from stage import *
R = stage.R; from level2 import lantern


def camp(out):
    s = Level(); rs = np.random.RandomState(5); W = lambda X, Z: 9.0 - np.hypot(X, Z); hf = lambda X, Z: .18 * fbm2(X, Z, .07, 3, 5) * np.clip(np.hypot(X, Z) / 6, 0, 1) + np.where(np.asarray(Z) > 8, -np.clip(np.asarray(Z) - 9.5, 0, 30) * 1.1, 0) + np.clip(-W(X, Z) - 2, 0, 20) * .14 * (np.asarray(Z) < 8)
    col = lambda X, Z: rgb('#4a5a48') + (rgb('#6a5a48') - rgb('#4a5a48')) * np.clip((5 - np.hypot(X, Z)) / 3, 0, 1)[..., None]; terrain(s, -34, 34, -34, 26, hf, M('#ffffff', .95, 0, 'dirt', tile=.35), 1.1, col); grass(s, 3000, (-22, 22, -22, 10), '#5a8a62', .34, 3, lambda X, Z: np.hypot(X, Z) > 3.4, hf)
    for i in range(9): a = 2 * pi * i / 9; rockpile(s, sin(a) * .85, cos(a) * .85, .24, float(hf(0, 0)), ROCK, i, 1, block=False)
    for i in range(5): a = 2 * pi * i / 5; v, f, u = tube([(sin(a) * .55, .08, cos(a) * .55), (sin(a) * .08, .55, cos(a) * .08)], .07, 6); s.add(v, f, DWOOD, u)
    v, f, u = ball((.42, .12, .42), (0, .12, 0), 10); s.add(v, f, EMB, u); s.fire(0, .16, 0, .62, 2.2); s.block(0, 0, 1.6, 1.6, 0, True)
    for x, z, y in ((-2.6, -.6, 80), (1.6, -2.4, -30)): v, f, u = tube([ry(y) @ V(-1.1, 0, 0) + V(x, .30, z), ry(y) @ V(1.1, 0, 0) + V(x, .32, z)], .30, 10); s.add(v, f, M('#6a4a34', .9, 0, 'rock', tile=.8), u); s.block(x, z, 2.2, .7, y, True)
    T = lambda v: move(np.array(v, float), ry(35), (-5.6, float(hf(-5.6, -5)), -5.0)); A, B_ = 1.9, 2.9; cl = M('#b8a07a', .9, 0, 'cloth', tile=1.2)
    for e in (-1, 1): v = [(e * A * (1 - t), 2.5 * t - .10 * sin(t * pi), -B_ + 2 * B_ * u) for t in np.linspace(0, 1, 7) for u in np.linspace(0, 1, 9)]; f = grid(7, 9); sheet(s, T(v), f, cl, [(a[2], a[1]) for a in v])
    s.m.add(T([(-A, 0, -B_), (A, 0, -B_), (0, 2.5, -B_)]), [(0, 1, 2), (0, 2, 1)], cl); [s.m.add(T(v), f, DWOOD, u) for v, f, u in (tube([(e * .15, 0, B_), (0, 2.75, B_)], .05, 6) for e in (-1, 1))]; s.block(-5.6, -5, 3.4, 5.6, 35)
    s.cart(6.2, -3.4, -50, 0); lantern_ = lambda x, z, h: (s.box((.12, h, .12), (x, float(hf(x, z)) + h / 2, z), DWOOD), s.box((.24, .32, .24), (x, float(hf(x, z)) + h, z), M('#ffc878', .5, 0, glow=.9), 0, .02), s.fire(x, float(hf(x, z)) + h - .15, z, .10, 1.3), s.fires.__setitem__(-1, (*s.fires[-1], 5))); lantern_(-3.4, -6.6, 1.9); lantern_(4.4, -4.6, 1.7)
    for x, z, h in ((-10.5, -8, 13), (-13, -2, 14), (9.5, -9.5, 12), (12.5, -5, 15), (-4, -12.5, 13), (3.5, -13, 14), (14, 2, 11), (-14, 5, 12), (-18, -9, 14), (18, -10, 14)): tree(s, x, z, h, .42, '#33604e', 170, 1.1, int(x), float(hf(x, z)), size=1.4)
    for i in range(12): a = rs.uniform(1.9, 4.4); rockpile(s, sin(a) * 10.5, cos(a) * 10.5, rs.uniform(.5, 1.3), float(hf(sin(a) * 10.5, cos(a) * 10.5)), None, i, 2)
    s.props['crate'] += [(4.6, -2.6, 20), (5.2, -5.2, 50)]; s.props['barrel'] += [(4.0, -3.6, 0)]
    bake(s, out, (-12, 12, -12, 12), lambda X, Z: W(X, Z) > 0, (-.6, .32, .55), (2.0, 2.4, 4.2), hf, eyes_y=(.6, 1.8, 3.4), sky=os.environ['SKYD'] + '/camp.npy', skyk=1.3, rays=220, xs=(-6, 6))


def dawn(out):
    s = Level(); rs = np.random.RandomState(6); hf = lambda X, Z: 2.2 - .020 * (np.asarray(X, float) ** 2 + (np.asarray(Z, float) - 2) ** 2) * np.clip(1 - np.hypot(X, Z) / 90, .25, 1) + .25 * fbm2(X, Z, .05, 3, 5); hf2 = lambda X, Z: np.maximum(hf(X, Z), -7 + 1.5 * fbm2(X, Z, .03, 3, 7))
    terrain(s, -60, 60, -40, 80, hf2, M('#ffffff', .95, 0, 'dirt', tile=.35), 1.4, lambda X, Z: rgb('#6aa850') * (1 + .18 * fbm2(X, Z, .07, 3, 3))[..., None]); grass(s, 8000, (-26, 26, -20, 34), '#7ac25a', .36, 3, lambda X, Z: np.hypot(X, Z) > .8, hf2, .03, 1.0, 1.35)
    for i in range(420):
        x, z = rs.uniform(-20, 20), rs.uniform(-14, 26); y = float(hf2(x, z)); c = ('#ffffff', '#ffd84a', '#ff9ab8', '#a8c8ff')[rs.randint(4)]; h = rs.uniform(.22, .42); v, f, u = tube([(x, y, z), (x + .02, y + h, z)], .008, 4, False); s.add(v, f, M('#4a8a3a', .9), u); v, f, u = lathe([(.075, .02), (.03, 0), (.001, .02)], 6); s.add(np.vstack([v]), np.vstack([f, f[:, ::-1]]), M(c, .8), u, (x + .02, y + h, z))
    for x, z, h, k in ((4.6, 4.5, 8.5, 0), (-8.5, 9, 7.5, 1), (10.5, 13, 8, 2), (-13, -2, 7.5, 3), (13.5, -3, 8, 4), (-3, 19, 7, 5), (17, 22, 8, 6), (-18, 20, 8, 7), (-22, 4, 8, 8), (24, 8, 8, 9)): tree(s, x, z, h, .34, '#ffc4d4' if k % 4 != 3 else '#fff0f4', 420 if k < 6 else 200, 1.35, k, float(hf2(x, z)), size=.62, bark=M('#6a4c40', .9, 0, 'rock', tile=.8), limbs=7)
    s.box((2.2, .10, .55), (3.0, float(hf2(3.0, 1.0)) + .48, 1.0), WOOD, 25, .02); [s.box((.10, .48, .45), tuple(ry(25) @ V(e * .9, 0, 0) + V(3.0, float(hf2(3, 1)) + .22, 1.0)), DWOOD, 25) for e in (-1, 1)]; s.block(3.0, 1.0, 2.2, .7, 25, True)
    for i in range(14): x = -24 + i * 3.6; z = -9 + 1.5 * sin(i * .7); y = float(hf2(x, z)); s.box((.12, 1.1, .12), (x, y + .5, z), WOOD); [s.box((3.6, .08, .06), (x + 1.8, (y + float(hf2(x + 3.6, -9 + 1.5 * sin((i + 1) * .7)))) / 2 + q, z + .1), WOOD, 0) for q in (.45, .85)]
    bake(s, out, (-26, 26, -22, 36), lambda X, Z: np.hypot(X, np.asarray(Z) - 4) < 22, (-.42, .40, .82), (9.0, 8.0, 6.2), hf2, eyes_y=(.6, 1.8, 4), sky=os.environ['SKYD'] + '/dawn.npy', skyk=1.0, rays=200, xs=(-9, 9))


if __name__ == '__main__': dict(camp=camp, dawn=dawn)[sys.argv[2]](sys.argv[1])
