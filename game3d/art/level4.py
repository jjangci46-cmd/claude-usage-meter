"""4장 무대: 용의 무덤. 갈비뼈가 늘어선 눈 협곡(0~84) → 얼어붙은 호수(104) → 뼈다리(130~172) → 세리온의 둥지(218)"""
import stage; from stage import *
R = stage.R; SN = M('#ffffff', .8, 0, 'plain', tile=.5); ROCKB = M('#5a6884', .92, 0, 'rock', tile=.35)
P1 = lambda z: 7 * np.sin(2 * pi * np.asarray(z, float) / 84)


def dist(X, Z):
    X, Z = np.asarray(X, float), np.asarray(Z, float); a = np.where((Z > -5) & (Z < 90), 6.2 + 1.0 * np.sin(Z * .22) - np.abs(X - P1(Z)), -99.); c = np.where((Z > 122) & (Z < 180), 3.7 - np.abs(X), -99.); return np.maximum.reduce([a, c, 20.5 - np.hypot(X, Z - 104), 9 - np.hypot(X, Z - 181), 29 - np.hypot(X, Z - 218)])


walk = lambda X, Z: dist(X, Z) > 0
GAPS = [(139.5, 146.5), (155, 163)]
def hf(X, Z):
    X, Z = np.asarray(X, float), np.asarray(Z, float); d = dist(X, Z); up = np.clip(-d - .2, 0, 30); wall_ = 9.5 * (1 - np.exp(-up / 3.4)) + up * .42; wall_ = wall_ * (1 + .30 * fbm2(X, Z, .055, 3, 4)); ch = np.clip((Z - 124) / 3, 0, 1) * np.clip((176 - Z) / 3, 0, 1); lake = np.hypot(X, Z - 104) < 19; y = np.where(lake & (d > 1.5), .02, .30 * fbm2(X, Z, .05, 3, 5)) + wall_ * (1 - ch); deep = np.where((np.abs(X) > 3.9), -26 * np.clip((np.abs(X) - 3.9) / 2.0, 0, 1) + np.clip(np.abs(X) - 24, 0, 40) * 1.5, 0); return np.where(ch > 0, y * (1 - ch) + (1.6 * np.sin(pi * np.clip((Z - 126) / 48, 0, 1)) + deep) * ch, y)


def ground(X, Z):
    d = dist(X, Z); r = np.hypot(X, Z - 104); n = fbm2(X, Z, .14, 3, 3); s_ = np.repeat(np.array([[.86, .92, 1.0]]), len(X), 0) * (1 + .06 * n[:, None]); ice = np.clip((17.5 - r + n * 1.5) / 2.0, 0, 1)[:, None]; crack = (np.abs(np.sin(X * .9 + 2 * fbm2(X, Z, .1, 2, 8)) * np.sin(Z * .7 + 2 * fbm2(X, Z, .1, 2, 9))) < .05)[:, None]; I = np.where(crack, rgb('#d8f0ff'), rgb('#5a94c0')); c = s_ * (1 - ice) + I * ice; steep = np.clip((-d - 2.5) / 3, 0, 1) * np.clip(.5 + fbm2(X, Z, .12, 3, 11), 0, 1); return c * (1 - .72 * steep[:, None]) + rgb('#4a5876') * .72 * steep[:, None]


def flame(s, x, z, h=1.5, y=None):
    """푸른 용의 불이 타는 돌 제단"""
    y = float(hf(x, z)) if y is None else y; v, f, u = lathe([(.52, 0), (.42, .25), (.30, .7), (.34, 1.05), (.55, 1.25), (.58, 1.42), (.42, 1.36), (.001, 1.25)], 10); s.add(v, f, M('#7a8aa6', .85, 0, 'rock', tile=.7), u, (x, y, z), crease=35); s.fire(x, y + 1.32, z, .55, 1.0); s.fires[-1] = (*s.fires[-1], 1); return s.block(x, z, .9, .9, 0, True)


def icicle(s, x, y, z, h, r): v, f, u = lathe([(r, 0), (r * .7, -h * .35), (.002, -h)], 7); return s.add(v, f[:, ::-1] if False else f, ICE, u, (x, y, z), crease=30)


def build():
    s = Level(); CL = clips(); hm = lambda X, Z: hf(X, Z) - np.where((Z > 124.5) & (Z < 176.5) & (np.abs(X) < 5.2), 9.0, 0); terrain(s, -58, 58, -16, 272, hm, SN, 1.35, ground); rs = np.random.RandomState(7); D = lambda x, z: float(dist(x, z))
    # 협곡을 가로지르는 용의 갈비뼈
    for i in range(9): z = 6 + i * 8.6; x = float(P1(z)); rib(s, x, z, np.degrees(np.arctan2(float(P1(z + 1) - P1(z - 1)), 2)), 8.6 + rs.uniform(-.5, .8), 11 + rs.uniform(-1.5, 2.5), .52, None, i, y=-.4)
    spine(s, [(float(P1(z)) + .5 * sin(z), 11.6 + 1.2 * sin(z * .2), z) for z in np.linspace(2, 80, 14)], 1.0, 30); skull(s, float(P1(-1)) + 0, -7.5, 0, 2.2, 1.0, None, -6, 30); s.block(0, -8, 9, 7)
    for i in range(46):
        x, z = rs.uniform(-26, 26), rs.uniform(-4, 250); d = D(x, z)
        if -5 < d < -.4 and not 122 < z < 178: rockpile(s, x, z, rs.uniform(.6, 2.4), float(hf(x, z)) - .1, ROCKB, i, rs.randint(1, 4), snow=True)
    for i in range(38):
        x, z = rs.uniform(-22, 22), rs.uniform(0, 248); d = D(x, z)
        if -3.4 < d < .3 and not 122 < z < 178: crystal(s, x, z, rs.uniform(.8, 2.6), float(hf(x, z)), M('#7ad0ff', .15, .1, 'plain', glow=.16), rs.randint(4, 8), i)
    for z, e in ((9, 1), (26, -1), (43, 1), (60, -1), (77, 1)): x = float(P1(z)) + e * 5.0; flame(s, x, z)
    for i in range(30): x, z = rs.uniform(-14, 14), rs.uniform(4, 82); d = D(x, z); (.4 < d < 2.2) and [s.add(*(lambda w: (w[0], w[1], BONE, w[2]))(tube([V(x, float(hf(x, z)) + .05, z), V(x + rs.uniform(-.7, .7), float(hf(x, z)) + .10, z + rs.uniform(-.7, .7))], [.07, .05], 6)))]
    # 호수
    for i in range(14):
        a = 360 * i / 14 + 6
        if min(abs(a - 180), abs(a), abs(a - 360)) < 22: continue
        x, z = sin(radians(a)) * 20.8, 104 + cos(radians(a)) * 20.8; crystal(s, x, z, rs.uniform(2.4, 4.6), float(hf(x, z)), M('#8adcff', .12, .1, 'plain', glow=.12), 8, i + 50)
    for a in (55, 125, 235, 305): x, z = sin(radians(a)) * 16.6, 104 + cos(radians(a)) * 16.6; flame(s, x, z)
    skull(s, -16.5, 116, 130, 1.7, .2, None, 0, 14); s.block(-16, 116, 6, 6, 40); rib(s, 16, 92, 60, 5, 7, .4, None, 31); s.block(16, 92, 4, 8, 60, True)
    # 뼈다리: 등뼈 위에 돌판
    hb = lambda z: 1.6 * sin(pi * np.clip((z - 126) / 48, 0, 1)); st = M('#8e9cb8', .85, 0, 'ashlar', tile=.42); s.marks['gaps'] = GAPS
    z = 123.0
    while z < 179:
        if not any(a - .9 < z < b - .4 for a, b in GAPS): s.box((7.6, .55, 1.72), (rs.normal() * .05, hb(z) - .27, z), st, rs.normal() * .8, .06); [s.box((.5, .8, 1.6), (e * 3.95, hb(z) + .30, z), st, rs.normal() * 2, .06) for e in (-1, 1) if rs.rand() < .8]
        z += 1.75
    spine(s, [(0, hb(z) - 5.0 - .6 * sin(z * .15), z) for z in np.linspace(120, 182, 12)], 1.9, 22)
    for z in (124, 134, 150, 168, 178): rib(s, 0, z, 180, 6.6, 12, .55, None, int(z), y=-7); [s.box((6, 30, 3), (0, -18, z), ROCKB) if z in (134, 150, 168) else None]
    for z in (126, 149, 167): [flame(s, e * 3.2, z, y=hb(z)) for e in (-1, 1)]
    # 둥지
    for i in range(13):
        a = 360 * i / 13 + 13
        if min(abs(a - 180), abs(a - 180 + 360)) < 18: continue
        x, z = sin(radians(a)) * 30.5, 218 + cos(radians(a)) * 30.5; P = [V(x * 1.02, -1, 218 + (z - 218) * 1.02), V(x * 1.10, 9, 218 + (z - 218) * 1.10), V(x * .98, 17, 218 + (z - 218) * .98), V(x * .70, 23, 218 + (z - 218) * .70), V(x * .45, 25.5, 218 + (z - 218) * .45)]; v, f, u = tube(P, [1.5, 1.35, 1.0, .6, .12], 10); s.add(v, f, BONE, u, crease=70); s.block(x, z, 2.6, 2.6)
    for a in (40, 80, 120, 240, 280, 320): x, z = sin(radians(a)) * 24.5, 218 + cos(radians(a)) * 24.5; flame(s, x, z)
    skull(s, -3, 247, 118, 3.4, .2, None, 0, 18); s.block(0, 247, 24, 9)
    for i in range(9): a = rs.uniform(0, 6.28); r = rs.uniform(18, 27); x, z = sin(a) * r, 218 + cos(a) * r; v, f, u = ball((.55, .75, .55), (x, float(hf(x, z)) + .45, z), 14); s.add(v, f, M('#c8e4f0', .4, 0, 'rock', tile=1.5), u); s.block(x, z, 1, 1, 0, True)
    for x, z, y, n, q in ((5.5, 16, 40, 'soldier', 'slain'), (-3.8, 58, 200, 'mage', 'die'), (9, 98, 130, 'spear', 'slain'), (-8.5, 109, 20, 'soldier', 'die')): frozen(s, n, CL[q], (x, float(hf(x, z)) + .05, z), y)
    for x, z in ((7.8, 21), (-8.4, 66), (5.6, 34)): s.props['crate'].append((x, z, 20)); s.props['barrel'].append((x + .9, z + .6, 0))
    return s


if __name__ == '__main__':
    s = build(); cw = lambda X, Z: walk(X, Z) | ((np.abs(X) < 14) & (Z > 126) & (Z < 176)); nw = lambda X, Z: walk(X, Z) & ~((np.abs(X) < 9) & (((Z > GAPS[0][0]) & (Z < GAPS[0][1])) | ((Z > GAPS[1][0]) & (Z < GAPS[1][1]))))
    bake(s, sys.argv[1], (-46, 46, -8, 252), nw, (-.55, .38, .74), (6.4, 7.6, 9.6), hf, eyes_y=(.6, 1.8, 3.6), extra_eyes=[(x, 3.4, z) for x in (-8, -3, 3, 8) for z in range(126, 178, 4)], camwalk=cw, sky=os.environ['SKYD'] + '/ch4.npy', skyk=1.05, chunk=16, rays=150, xs=(-10, 10), meta=dict(gaps=GAPS))
