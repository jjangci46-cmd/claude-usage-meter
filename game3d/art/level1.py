"""1장 무대: 불타는 성문 거리(z -8~66) → 석상 광장(66~106) → 끊긴 다리(106~142) → 성문 앞 마당(142~192).
python level1.py 출력.json   (SKY=하늘.npy)"""
import stage; from stage import *
R = stage.R


def build():
    s = Level(); CL = clips()
    # ── 거리 ──
    s.floor(-6.2, 6.2, -9, 67, COB, hfn=lambda x, z: .10 * (1 - min(1, abs(x) / 5.5) ** 2) - .05)
    for e in (-1, 1): s.box((1.0, .24, 76), (e * 5.7, .08, 29), STONE, 0, .05)                       # 갓돌
    zs, k = -6.0, 0
    for e in (-1, 1):
        z = -7.0 + (2.0 if e > 0 else 0); i = 0
        while z < 62:
            w = R.uniform(6.2, 8.4); 
            if z + w > 66: break
            s.house(e * 6.1, z + w / 2, -90 * e, w, R.uniform(6, 7.5), R.uniform(2.9, 3.4), R.uniform(2.7, 3.1), 3 if R.rand() < .45 else 2, 1.0 if (i + (e > 0)) % 3 == 1 else 0.0, None, R.rand() < .68); z += w + (R.choice([0.05, 0.05, .9]) if i % 2 else .05); i += 1
        s.block(e * 7.4, 29, 2.4, 80)
        s.box((1.2, 5.2, 11), (e * 7.5, 2.6, 63.4), STONE, 0, .05); s.box((1.5, .24, 11.2), (e * 7.5, 5.3, 63.4), TRIMS, 0, .04)      # 골목과 광장 사이 빈틈을 막는 담
    s.wall((-6.6, -9.4), (6.6, -9.4), 6.5, 1.6); s.rubble(0, -7.2, 3.4, 40, 0, 2.4, True); s.block(0, -8.4, 13, 3.4); s.tower(-8.4, -9.4, 2.4, 13)
    s.arch(0, 36.5, 0, 7.6, 5.6, 2.6, 8.6); [s.box((2.6, 8.6, 2.6), (e * 5.05, 4.3, 36.5), STONE) for e in (-1, 1)]; [s.block(e * 5.0, 36.5, 2.4, 2.6) for e in (-1, 1)]; [s.box((.5, .9, .9), (x, 9.0, 36.5 + q * 1.1), STONE, 0, .04) for x in np.arange(-6, 6.1, 1.7) for q in (-1, 1)]; s.banner(0, 8.3, 35.05, 180, 1.7, 2.6); s.banner(0, 8.3, 37.95, 0, 1.7, 2.6)                          # 거리를 가로지르는 문루
    s.cart(-3.2, 12.5, 24, 0); s.cart(3.6, 27.5, -62, 26); s.cart(3.0, 53.0, 100, 0); s.cart(-.6, 54.2, 82, -20)
    for x, z in ((-4.6, 6), (4.6, 19.5), (-4.6, 32.6), (4.6, 40.6), (-4.6, 50), (4.6, 62.6), (-4.7, 63)): s.brazier(x, z)
    s.rubble(4.4, 9.5, 1.5, 14, 0, .8); s.rubble(-4.5, 23.5, 1.7, 16, 0, 1.0, True); s.rubble(4.6, 47, 1.6, 14, 0, .8); s.rubble(-4.8, 57.5, 1.4, 12, 0, .7)
    for x, z, y, n, q in ((2.2, 5.2, 40, 'soldier', 'slain'), (-1.8, 17.0, 200, 'soldier', 'die'), (3.2, 22.4, 130, 'rifle', 'die'), (-3.0, 41.2, 80, 'soldier', 'slain'), (1.5, 48.8, 300, 'soldier', 'die'), (-9.8, 74, 30, 'rifle', 'slain'), (10.5, 92, 160, 'soldier', 'die'), (7.4, 78, 250, 'soldier', 'slain'), (-14, 158, 60, 'soldier', 'die'), (12.5, 151, 210, 'soldier', 'slain'), (17, 166, 100, 'rifle', 'die')): frozen(s, n, CL[q], (x, .02, z), y)
    s.props['barrel'] += [(-4.5, 14.6, 0), (-3.9, 15.2, 40), (4.7, 31.5, 10), (4.1, 30.8, 80), (-4.7, 45.2, 0), (4.6, 56.4, 30), (3.9, 57.0, 0), (-4.8, 28.4, 0)]; s.props['crate'] += [(-4.6, 16.4, 12), (4.6, 24.0, 30), (-4.4, 46.4, 70), (4.7, 44.6, 20), (-4.6, 35 - 6, 50), (13.4, 73.5, 20), (12.7, 74.6, 60), (-13.5, 98, 10)]
    # ── 석상 광장 ──
    C = V(0, 0, 86); n = 26
    for i, r0 in enumerate(np.arange(0, 20.2, .8)): pass
    rs = np.linspace(0, 20.6, 27); th = np.linspace(0, 2 * pi, 97); v = np.array([(sin(t) * r, .02 * sin(r * 2) * cos(t * 5), 86 + cos(t) * r) for r in rs for t in th]); G = grid(27, 97); G = G if np.cross(v[G[200][1]] - v[G[200][0]], v[G[200][2]] - v[G[200][0]])[1] > 0 else G[:, ::-1]; ring = np.array([(1.0, .62, .55) if abs(r - 9.5) < .5 or abs(r - 15.5) < .5 else (.92, .9, .92) for r in rs for t in th]) * (.88 + .2 * R.rand(len(v)))[:, None]; s.m.add(v, G, COB, v[:, [0, 2]], col=ring, smooth=True)
    for i in range(3): r = 3.6 - i * .55; v, f, u = lathe([(r, i * .32), (r, i * .32 + .30), (r - .06, i * .32 + .34), (.01, i * .32 + .34)], 8 if i == 2 else 28); s.add(v, f, STONE, u, tuple(C), crease=30)
    s.box((2.7, 2.6, 2.7), (0, 2.3, 86), TRIMS, 0, .10); s.box((3.1, .3, 3.1), (0, 3.65, 86), STONE, 0, .06); frozen(s, 'knight', CL['k_idle'], (0, 3.8, 86), 180, 4.6, 21000, M('#8a8690', .92, 0, 'rock', tile=.22), 0); s.solid.append((0, 86, 3.4, 3.4, 0)); s.solid.append((0, 86, 3.4, 3.4, 45))
    gaps = [(180, 19), (0, 17)]; N = 40                                                             # 광장을 두른 집들 (입구 두 곳은 비운다)
    a = 24.0
    while a < 336:
        if abs(a - 180) < 24: a += 8; continue
        w = R.uniform(7.0, 8.6); da = np.degrees(w / 21.4); m = a + da / 2
        if abs(m - 180) < 22 or m > 337: a += 4; continue
        s.house(sin(radians(m)) * 20.4, 86 + cos(radians(m)) * 20.4, m + 180, w * .99, 6, R.uniform(3.0, 3.5), 3.0, 3 if R.rand() < .6 else 2, 1.0 if R.rand() < .3 else 0, None, R.rand() < .7); a += da
    for i in range(60): m = radians(i * 6); (abs((i * 6 + 180) % 360 - 180) > 16 and abs(i * 6 - 180) > 17) and s.block(sin(m) * 21.4, 86 + cos(m) * 21.4, 2.6, 2.2, i * 6)
    for q in (45, 135, 225, 315): m = radians(q); s.brazier(sin(m) * 12.5, 86 + cos(m) * 12.5)
    for q, h in ((80, 5), (100, 5), (262, 5), (280, 5)): m = radians(q); x, z = sin(m) * 17.4, 86 + cos(m) * 17.4; v, f, u = tube([(x, 0, z), (x, h, z)], .06, 6); s.add(v, f, DWOOD, u); s.banner(x, h, z, q + 180, 1.2, 3.0); s.low.append((x, z, .15, .15, 0))
    s.rubble(-10.8, 81.5, 2.0, 18, 0, 1.0, True); s.rubble(12.4, 90.5, 1.7, 15, 0, .9); s.cart(9.5, 98.5, 35, 0); s.cart(-10.5, 95.0, -20, 24)
    for e in (-1, 1): s.wall((e * 6.6, 65.4), (e * 9.4, 68.4), 7.5, 1.4); s.wall((e * 5.6, 105.4), (e * 8.2, 104.2), 8.5, 1.6); s.tower(e * 7.2, 107.4, 2.5, 13, True)
    # ── 끊긴 다리 ──
    hb = lambda x, z: 1.5 * sin(pi * np.clip((z - 106) / 36, 0, 1))
    G0, G1 = 118.5, 130.0; s.marks['gap'] = (G0, G1)
    for z0, z1 in ((104.5, G0), (G1, 143.5)):
        s.floor(-4.2, 4.2, z0, z1, COB, 0, .8, hb); zz = np.arange(z0, z1 - .1, 2.0)
        for e in (-1, 1):
            for a, b in zip(zz, np.append(zz[1:], z1)): m = (a + b) / 2; s.box((.55, .95, b - a + .02), (e * 4.4, hb(0, m) + .42, m), STONE, 0, .04, tilt=rx(-np.degrees(np.arctan2(hb(0, b) - hb(0, a), b - a)))); s.box((.75, .16, b - a + .02), (e * 4.4, hb(0, m) + .95, m), TRIMS, 0, .03, tilt=rx(-np.degrees(np.arctan2(hb(0, b) - hb(0, a), b - a))))
            s.block(e * 4.6, (z0 + z1) / 2, .9, z1 - z0)
        s.box((9.4, 5, z1 - z0), (0, -2.9 + hb(0, (z0 + z1) / 2) * .55, (z0 + z1) / 2), STONE2)
    for z, d in ((G0, 1), (G1, -1)):                                                               # 부서진 단면
        for i in range(26): k = R.uniform(.3, .85); v, f = box((k * 1.5, k, k * 1.2), (0, 0, 0), k * .08); s.add(move(v + R.normal(size=v.shape) * k * .05, ry(R.uniform(0, 360)) @ rx(R.uniform(-20, 20))), f, STONE, None, (R.uniform(-4.4, 4.4), hb(0, z) - .35 - R.rand() * 2.4, z + d * R.uniform(-.2, .7)), crease=30)
    for z in (110, 138): s.box((7.4, 26, 5.5), (0, -14.6, z), STONE2)
    for z in (112.5, 136.5): [s.brazier(e * 3.6, z, hb(0, z)) for e in (-1, 1)]
    # 해자: 불타는 골짜기
    X, Z = np.meshgrid(np.linspace(-60, 60, 61), np.linspace(108.8, 141.2, 18), indexing='ij'); v = np.stack([X.ravel(), -13 + 3.2 * sin(X.ravel() * .35) * cos(Z.ravel() * .4) + R.normal(size=X.size) * .5 + 9 * np.clip(np.abs(Z.ravel() - 125) - 9, 0, 9) / 7, Z.ravel()], 1); G = grid(61, 18); G = G if np.cross(v[G[0][1]] - v[G[0][0]], v[G[0][2]] - v[G[0][0]])[1] > 0 else G[:, ::-1]; s.m.add(v, G, ROCK, v[:, [0, 2]], crease=50)
    X, Z = np.meshgrid(np.linspace(-60, 60, 31), np.linspace(116, 134, 6), indexing='ij'); v = np.stack([X.ravel(), np.full(X.size, -12.2), Z.ravel()], 1); s.m.add(v, G2 if (G2 := grid(31, 6)) is not None and np.cross(v[G2[0][1]] - v[G2[0][0]], v[G2[0][2]] - v[G2[0][0]])[1] > 0 else G2[:, ::-1], EMB.but(tile=.18, glow=.8), v[:, [0, 2]])
    for i in range(12): s.fire(R.uniform(-34, 34), -11.6, R.uniform(118, 132), R.uniform(2.2, 4.0), 1.6, True)
    for z, d in ((108.9, -1), (141.1, 1)):
        for e in (-1, 1): s.wall((e * 9.2, z + d * 1.0), (e * 46, z + d * 1.0), 5.5, 1.8, solid=False); s.box((37, 16, 1.4), (e * 27.6, -8, z), STONE2)
    # ── 성문 마당 ──
    s.floor(-27, 27, 141.5, 196, COB, 0, 1.1)
    for e in (-1, 1):
        s.wall((e * 8.0, 143.2), (e * 27.5, 143.2), 6.0, 1.6); s.tower(e * 6.4, 143.4, 2.3, 10.5, False); s.wall((e * 27.2, 143), (e * 27.2, 191), 10.5, 2.4)
        for z in (152, 164, 176): s.box((2.2, 12, 2.6), (e * 26.2, 6, z), STONE, 0, .06); s.banner(e * 24.95, 10.4, z + 6, -90 * e, 1.8, 5.0); s.torch(e * 25.0, 3.0, z, -90 * e)
        s.tower(e * 27.5, 192.5, 4.6, 24); s.wall((e * 13.0, 192.5), (e * 24, 192.5), 15.5, 4.2); s.tower(e * 11.0, 190.5, 3.8, 27)
        for i in range(6): s.box((R.uniform(.9, 1.6), R.uniform(.7, 1.4), R.uniform(.9, 1.5)), (e * R.uniform(8, 22), .4, R.uniform(183, 188)), STONE, R.uniform(0, 90), .08, tilt=rx(R.uniform(-20, 20)))
    s.box((15, 5.0, 4.2), (0, 23.6, 192.8), STONE); [s.box((.9, 1.3, .9), (x, 26.7, 191.2 + q * 3.2), STONE, 0, .05) for x in np.arange(-6.6, 6.7, 1.9) for q in (0, 1)]; s.arch(0, 192.8, 0, 14.4, 19.6, 4.2, 21.3)                                                                      # 큰 성문
    for e in (-1, 1): T = ry(180 - e * 62); [s.box((1.28, 12 - .5 * abs(i - 2) - (3 if i == 0 else 0), .34), tuple(V(e * 7.0, 6.0 - .25 * abs(i - 2) - (1.5 if i == 0 else 0), 189.8) + T @ V(-e * 0 + (i + .5) * 1.3 * -e * -1, 0, 0)), DWOOD, 0, .03, tilt=T) for i in range(5)]; [s.box((6.4, .42, .46), tuple(V(e * 7.0, y, 189.8) + T @ V(3.3 * e, 0, 0)), IRON, 0, .04, tilt=T) for y in (2.2, 5.6, 9.2)]                  # 부서져 열린 문짝
    s.block(0, 190.5, 60, 9)
    for x, z in ((-16, 156), (16, 156), (-19, 172), (19, 172)): s.brazier(x, z)
    s.rubble(-20.5, 181, 3.2, 26, 0, 1.6, True); s.rubble(20.5, 182, 3.4, 28, 0, 1.8, True); s.rubble(-22.5, 160, 2.2, 18, 0, 1.0); s.rubble(22, 148.5, 2.0, 15, 0, .9); s.cart(-21.5, 149.5, 60, 0)
    # 성벽 너머 지붕들
    for i in range(22): e = 1 if i % 2 else -1; s.house(e * R.uniform(30.5, 36), 146 + i * 2.2, -90 * e, 8, 6, 9.5, 3.0, 2, 1.0 if i % 4 == 0 else 0, None, R.rand() < .6, block=False)
    return s


def walk(X, Z):
    r = np.hypot(X, Z - 86); return ((abs(X) < 5.6) & (Z > -7) & (Z < 68)) | (r < 19.6) | ((abs(X) < 4.1) & (Z > 100) & (Z < 118.2)) | ((abs(X) < 4.1) & (Z > 130.4) & (Z < 146)) | ((abs(X) < 25.6) & (Z > 144.4) & (Z < 186))




if __name__ == '__main__':
    hf = lambda X, Z: np.where((Z > 105) & (Z < 143), 1.5 * np.sin(pi * np.clip((Z - 106) / 36, 0, 1)), 0); s = build(); bake(s, sys.argv[1], (-28, 28, -10, 194), walk, (-.36, .5, .86), (9.5, 5.2, 2.5), hf, extra_eyes=[(x, y, z) for x in (-2.4, -1.2, 0) for y in (4.5, 9, 13.5) for z in (-9, -7.6)] + [(x, y, z) for x in (-11, -5, 0, 5, 11) for y in (7, 12, 17, 21) for z in (160, 168, 176)] + [(0, 1.8, z) for z in range(118, 132, 2)], camwalk=lambda X, Z: walk(X, Z) | (abs(Z - 124.5) < 7) & (abs(X) < 12), meta=dict(gap=[118.5, 130.0]))
