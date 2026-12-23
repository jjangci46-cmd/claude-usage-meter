"""외전 「눈 오는 날의 문」 무대: 팔 년 전 겨울의 성문 거리와 석상 광장. 1장과 같은 골목이지만 불타지 않았다. 눈은 그릴 때 위를 보는 면에 덮는다(uSnow).
python level0.py 출력.json   (SKYD 폴더의 ch0.npy)"""
import os, sys, stage; from stage import *
R = stage.R


def build():
    s = Level(); CL = clips()
    s.floor(-6.2, 6.2, -9, 67, COB, hfn=lambda x, z: .10 * (1 - min(1, abs(x) / 5.5) ** 2) - .05)
    for e in (-1, 1):
        s.box((1.0, .24, 76), (e * 5.7, .08, 29), STONE, 0, .05); z = -7.0 + (2.0 if e > 0 else 0); i = 0
        while z < 62:
            w = R.uniform(6.2, 8.4)
            if z + w > 66: break
            s.house(e * 6.1, z + w / 2, -90 * e, w, R.uniform(6, 7.5), R.uniform(2.9, 3.4), R.uniform(2.7, 3.1), 3 if R.rand() < .45 else 2, 0.0, None, R.rand() < .68); z += w + (R.choice([0.05, 0.05, .9]) if i % 2 else .05); i += 1
        s.block(e * 7.4, 29, 2.4, 80)
        s.box((1.2, 5.2, 11), (e * 7.5, 2.6, 63.4), STONE, 0, .05); s.box((1.5, .24, 11.2), (e * 7.5, 5.3, 63.4), TRIMS, 0, .04)      # 골목과 광장 사이 빈틈을 막는 담
    s.wall((-6.6, -9.4), (6.6, -9.4), 6.5, 1.6); s.block(0, -8.6, 13, 2.4); s.tower(-8.4, -9.4, 2.4, 13); s.tower(8.4, -9.4, 2.4, 13)
    s.arch(0, 36.5, 0, 7.6, 5.6, 2.6, 8.6); [s.box((2.6, 8.6, 2.6), (e * 5.05, 4.3, 36.5), STONE) for e in (-1, 1)]; [s.block(e * 5.0, 36.5, 2.4, 2.6) for e in (-1, 1)]; [s.box((.5, .9, .9), (x, 9.0, 36.5 + q * 1.1), STONE, 0, .04) for x in np.arange(-6, 6.1, 1.7) for q in (-1, 1)]; s.banner(0, 8.3, 35.05, 180, 1.7, 2.6); s.banner(0, 8.3, 37.95, 0, 1.7, 2.6)
    s.cart(3.9, 27.5, 92, 0); s.cart(-3.9, 52.0, 88, 0); s.cart(11.5, 78.0, 40, 0)
    for x, z in ((-4.6, 8), (4.6, 20.5), (-4.6, 33), (4.6, 47), (-4.6, 62.6), (8.2, 72.4), (-8.2, 72.4), (12.4, 95), (-12.4, 95)): s.brazier(x, z)
    s.props['barrel'] += [(-4.5, 14.6, 0), (-3.9, 15.2, 40), (4.7, 31.5, 10), (4.1, 30.8, 80), (-4.7, 45.2, 0), (4.6, 56.4, 30), (3.9, 57.0, 0), (12.6, 76.2, 0)]; s.props['crate'] += [(-4.6, 16.4, 12), (4.6, 24.0, 30), (-4.4, 46.4, 70), (4.7, 44.6, 20), (13.4, 73.5, 20), (12.7, 74.6, 60), (-13.5, 98, 10), (3.4, 25.4, 15)]
    # 쓸어 모은 눈더미
    rs = np.random.RandomState(8)
    def mound(x, z, r, h): n = 9; k = 18; v = []; [v.append((x + cos(b) * r * (a / (n - 1)) * (1 + .12 * sin(b * 3 + x)), h * (1 - (a / (n - 1)) ** 2) ** 1.4 * (1 + .1 * sin(b * 5 + z)) - .02, z + sin(b) * r * .8 * (a / (n - 1)))) for a in range(n) for b in np.linspace(0, 2 * pi, k + 1)]; v = np.array(v); G = grid(n, k + 1); G = G if np.cross(v[G[60][1]] - v[G[60][0]], v[G[60][2]] - v[G[60][0]])[1] > 0 else G[:, ::-1]; s.m.add(v, G, SNOW, v[:, [0, 2]], smooth=True)
    for z in np.arange(-5, 64, 2.6):
        for e in (-1, 1): rs.rand() < .72 and mound(e * rs.uniform(4.9, 5.4), z + rs.uniform(-.8, .8), rs.uniform(.7, 1.5), rs.uniform(.22, .62))
    # ── 석상 광장 ──
    C = V(0, 0, 86); r_ = np.linspace(0, 20.6, 27); th = np.linspace(0, 2 * pi, 97); v = np.array([(sin(t) * r, .02 * sin(r * 2) * cos(t * 5), 86 + cos(t) * r) for r in r_ for t in th]); G = grid(27, 97); G = G if np.cross(v[G[200][1]] - v[G[200][0]], v[G[200][2]] - v[G[200][0]])[1] > 0 else G[:, ::-1]; ring = np.array([(1.0, .62, .55) if abs(r - 9.5) < .5 or abs(r - 15.5) < .5 else (.92, .9, .92) for r in r_ for t in th]) * (.88 + .2 * R.rand(len(v)))[:, None]; s.m.add(v, G, COB, v[:, [0, 2]], col=ring, smooth=True)
    for i in range(3): r = 3.6 - i * .55; v, f, u = lathe([(r, i * .32), (r, i * .32 + .30), (r - .06, i * .32 + .34), (.01, i * .32 + .34)], 8 if i == 2 else 28); s.add(v, f, STONE, u, tuple(C), crease=30)
    s.box((2.7, 2.6, 2.7), (0, 2.3, 86), TRIMS, 0, .10); s.box((3.1, .3, 3.1), (0, 3.65, 86), STONE, 0, .06); frozen(s, 'knight', CL['k_idle'], (0, 3.8, 86), 180, 4.6, 21000, M('#8a8690', .92, 0, 'rock', tile=.22), 0); s.solid.append((0, 86, 3.4, 3.4, 0)); s.solid.append((0, 86, 3.4, 3.4, 45))
    a = 24.0
    while a < 336:
        if abs(a - 180) < 24: a += 8; continue
        w = R.uniform(7.0, 8.6); da = np.degrees(w / 21.4); m = a + da / 2
        if abs(m - 180) < 22 or m > 337: a += 4; continue
        s.house(sin(radians(m)) * 20.4, 86 + cos(radians(m)) * 20.4, m + 180, w * .99, 6, R.uniform(3.0, 3.5), 3.0, 3 if R.rand() < .6 else 2, 0, None, R.rand() < .7); a += da
    for i in range(60): m = radians(i * 6); (abs((i * 6 + 180) % 360 - 180) > 16 and abs(i * 6 - 180) > 17) and s.block(sin(m) * 21.4, 86 + cos(m) * 21.4, 2.6, 2.2, i * 6)
    for i in range(30): m = radians(i * 12 + rs.uniform(-4, 4)); (abs((i * 12 + 180) % 360 - 180) > 20 and abs(i * 12 - 180) > 22) and mound(sin(m) * 18.8, 86 + cos(m) * 18.8, rs.uniform(1.0, 2.0), rs.uniform(.3, .8))
    # ── 성문: 광장 끝에 닫힌 큰 문. 렌이 사흘을 서 있던 자리 ──
    s.arch(0, 106.5, 0, 7.6, 7.4, 3.2, 11.5); [s.box((4.2, 11.5, 3.2), (e * 5.9, 5.75, 106.5), STONE) for e in (-1, 1)]; [s.tower(e * 9.4, 107.2, 2.7, 16) for e in (-1, 1)]; [s.box((3.7, 6.9, .34), (e * 1.86, 3.45, 106.9), WOOD, 0, .04) for e in (-1, 1)]; [s.box((3.7, .34, .44), (e * 1.86, y, 106.7), M('#3a3640', .45, .7), 0, .03) for e in (-1, 1) for y in (1.1, 3.4, 5.7)]; [s.box((.5, 1.0, 1.0), (x, 12.0, 106.5 + q * 1.3), STONE, 0, .04) for x in np.arange(-7.4, 7.5, 1.8) for q in (-1, 1)]; [s.banner(e * 6.0, 9.6, 104.85, 180, 1.6, 4.2) for e in (-1, 1)]; s.block(0, 106.4, 13, 3.0)
    return s


def walk(X, Z):
    r = np.hypot(X, Z - 86); return ((abs(X) < 5.6) & (Z > -7) & (Z < 68)) | (r < 19.6)


if __name__ == '__main__':
    hf = lambda X, Z: np.zeros_like(np.asarray(X, float)); s = build(); bake(s, sys.argv[1], (-28, 28, -10, 110), walk, (-.36, .34, .80), (7.4, 6.7, 5.9), hf, extra_eyes=[(x, y, z) for x in (-11, -5, 0, 5, 11) for y in (6, 10) for z in (78, 92)] + [(x, y, z) for x in (-3, 0, 3) for y in (4, 8) for z in (0, 12)], sky=os.environ['SKYD'] + '/ch0.npy', skyk=1.25)
