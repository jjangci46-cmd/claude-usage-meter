"""5장 무대: 검은 태양의 왕성. 무너진 성문 계단(0~40) → 안뜰(66) → 기둥 회랑(92~140) → 둥근 결투의 방(164) → 옥좌로 오르는 계단(188~208) → 하늘 옥좌(238)"""
import stage; from stage import *
R = stage.R; BLK = M('#4a4256', .55, 0, 'ashlar', tile=.36); BLK2 = M('#352e40', .6, 0, 'ashlar', tile=.36); FLR = M('#6a6074', .30, 0, 'ashlar', tile=.30); GLD = M('#c89a4a', .32, 1, 'metal', tile=1); CARP = M('#8c1220', .9, 0, 'plain', tile=1); RCR = M('#ff2a44', .2, .1, 'plain', glow=.32)
T1 = lambda z: np.clip((z - 14) / 22, 0, 1) * 4.4; T2 = lambda z: np.clip((z - 187) / 19, 0, 1) * 6.0
def hf(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); return T1(Z) + T2(Z)


def dist(X, Z):
    X, Z = np.asarray(X, float), np.asarray(Z, float); B_ = lambda x, z0, z1: np.minimum(np.minimum(x - np.abs(X), Z - z0), z1 - Z)
    return np.maximum.reduce([B_(6.8, -5, 48), B_(19, 45, 88), B_(7.6, 86, 146), 18.5 - np.hypot(X, Z - 163), B_(5.4, 178, 212), 25 - np.hypot(X, Z - 236)])


walk = lambda X, Z: dist(X, Z) > 0


def sun_window(s, x, y, z, yaw, w=2.0, h=6.0):
    """붉은 빛이 드는 긴 창"""
    T = ry(yaw); r = w / 2; pts = [(-r, 0), (-r, h - r)] + [(-r * cos(pi * i / 9), h - r + r * sin(pi * i / 9)) for i in range(1, 9)] + [(r, h - r), (r, 0)]; v = [(a, b, 0) for a, b in pts] + [(0, h * .4, 0)]; n = len(pts); s.add(np.array(v), [(n, i, (i + 1) % n) for i in range(n)] + [(n, (i + 1) % n, i) for i in range(n)], M('#ff3a4a', .5, 0, glow=.40), None, (x, y, z), yaw); q, f, u = tube([(a, b, .05) for a, b in pts], .14, 6); s.add(q, f, GLD, u, (x, y, z), yaw); [s.box((.09, h - .4, .10), tuple(T @ V(a, h / 2, .05) + V(x, y, z)), BLK2, yaw) for a in (0,)]; [s.box((w, .09, .10), tuple(T @ V(0, b, .05) + V(x, y, z)), BLK2, yaw) for b in np.arange(1.2, h - .8, 1.2)]; return s


def chand(s, x, y, z, r=1.6):
    p = [(x + sin(a) * r, y, z + cos(a) * r) for a in np.linspace(0, 2 * pi, 25)]; v, f, u = tube(p, .07, 6, False); s.add(v, f, GLD, u); v, f, u = tube([(x, y, z), (x, y + 5, z)], .04, 5); s.add(v, f, IRON, u)
    for i in range(8): a = 2 * pi * i / 8; q = (x + sin(a) * r, y, z + cos(a) * r); v, f, u = lathe([(.05, 0), (.05, .22), (.001, .24)], 7); s.add(v, f, M('#ffd890', .6, 0, glow=.8), u, q); v, f, u = tube([q, (x, y + 1.4, z)], .02, 4, False); s.add(v, f, IRON, u)
    s.fire(x, y + .1, z, .20, 1.1); s.fires[-1] = (*s.fires[-1], 5); return s


def torchR(s, x, y, z, yaw): d = ry(yaw) @ V(0, 0, 1); v, f, u = tube([V(x, y, z), V(x, y + .1, z) + d * .25, V(x, y + .7, z) + d * .36], [.03, .03, .07], 6); s.add(v, f, GLD, u); s.fire(*(V(x, y + .7, z) + d * .36), .34, .8); s.fires[-1] = (*s.fires[-1], 2); return s


def build():
    s = Level(); CL = clips(); rs = np.random.RandomState(9); C1 = 4.4; C2 = 10.4
    # ── 성문 계단 ──
    s.floor(-8, 8, -8, 14.2, FLR, 0, 1.0, bump=0); n = 22
    for i in range(n): s.box((14.6, 4.4 / n + .6, 1.02), (0, C1 * (i + 1) / n - .3 - 4.4 / n / 2, 14.5 + i), FLR, 0, .02)
    s.floor(-8, 8, 36, 47, FLR, C1, 1.0, bump=0)
    for e in (-1, 1):
        s.box((3.0, 9, 56), (e * 8.6, 2.0, 20), BLK); s.box((3.4, .5, 56), (e * 8.6, 6.6, 20), TRIMS, 0, .05); s.block(e * 8.6, 20, 3.2, 60)
        for z in (2, 14, 26, 38): s.box((1.8, 1.6, 1.8), (e * 8.6, 7.4, z), BLK2, 0, .08); s.brazier(e * 8.6, z, 8.1); s.fires[-1] = (*s.fires[-1][:3], .9, 1.6, 0, 2); s.low.pop(); s.banner(e * 7.0, 6.2, z + 6, -90 * e, 1.8, 4.6)
    for e in (-1, 1): s.tower(e * 13.5, 44, 4.4, 26, y=-4); s.box((8, 14, 3), (e * 11.5, 11, 45.4), BLK); s.block(e * 11.5, 45.4, 8.6, 3)
    s.arch(0, 45.4, 0, 9.0, 10.5, 3.0, 13.5, BLK); s.m.v[-1] = s.m.v[-1]; s.rubble(-4.8, 6.5, 1.6, 14, 0, .8); s.rubble(4.9, 11.5, 1.4, 12, 0, .7)
    # 아치를 바닥 높이만큼 올린다
    for q in range(len(s.m.v)):
        v = s.m.v[q]
        if len(v) and v[:, 2].min() > 43.0 and v[:, 2].max() < 47.8 and abs(v[:, 0]).max() < 6 and v[:, 1].max() < 14.2 and v[:, 1].min() > -.2: s.m.v[q] = v + V(0, C1, 0)
    # ── 안뜰 ──
    s.floor(-20.5, 20.5, 46.5, 89, FLR, C1, 1.0, bump=0)
    for e in (-1, 1):
        s.box((2.4, 13, 44), (e * 20.8, C1 + 6.5, 67), BLK); s.box((2.9, .6, 44), (e * 20.8, C1 + 13, 67), TRIMS, 0, .05); s.block(e * 20.8, 67, 3, 46); [sun_window(s, e * 19.5, C1 + 2.6, z, -90 * e, 2.0, 7.4) for z in (52, 60, 68, 76, 84)]; [column(s, e * 17.8, z, 10.5, .55, BLK, GLD, y=C1) for z in (56, 64, 72, 80)]
        s.box((13.5, 14, 2.6), (e * 14.4, C1 + 7, 89), BLK); s.block(e * 14.4, 89, 13.8, 3); s.box((12.5, 13, 2.6), (e * 14.5, C1 + 6.5, 47), BLK); s.block(e * 14.5, 47, 12.6, 2.8)
    s.arch(0, 89, 0, 9.5, 11.5, 2.8, 14.5, BLK); [s.m.v.__setitem__(q, s.m.v[q] + V(0, C1, 0)) for q in range(len(s.m.v)) if len(s.m.v[q]) and s.m.v[q][:, 2].min() > 87.2 and s.m.v[q][:, 2].max() < 90.9 and abs(s.m.v[q][:, 0]).max() < 6.2 and s.m.v[q][:, 1].min() > -.2 and s.m.v[q][:, 1].max() < 15]
    v, f, u = lathe([(4.2, 0), (4.2, .7), (3.8, .75), (3.8, .3), (.01, .3)], 28); s.add(v, f, TRIMS, u, (0, C1, 67), crease=30); crystal(s, 0, 67, 7.5, C1 + .3, RCR, 13, 3, False, .55); s.block(0, 67, 6.4, 6.4).block(0, 67, 6.4, 6.4, 45); s.fire(0, C1 + 2.5, 67, .5, 2.4); s.fires[-1] = (*s.fires[-1], 2)
    for x, z, h in ((-13, 55, 2.6), (12.5, 60, 3.2), (-14.5, 78, 3.4), (14, 81, 2.4), (-7, 84.5, 1.8), (8, 50.5, 1.6)): crystal(s, x, z, h, C1, RCR, 7, int(z)); s.fire(x, C1 + .6, z, .12, .8); s.fires[-1] = (*s.fires[-1], 2)
    for x, z in ((-9.5, 60), (9.5, 73), (-9, 74), (10, 61)): s.box((1.9, 1.2, 1.9), (x, C1 + .6, z), TRIMS, 0, .08); s.block(x, z, 2.1, 2.1); frozen(s, 'knight', CL['k_idle'], (x, C1 + 1.2, z), 180 if z > 67 else 0, 1.7, 5000, M('#6a6274', .9, 0, 'rock', tile=.6), 0)
    # ── 회랑 ──
    s.floor(-8.6, 8.6, 88, 146.5, FLR, C1, 1.0, bump=0); s.box((3.4, .05, 58), (0, C1 + .035, 117), CARP); [s.box((.14, .06, 58), (e * 1.62, C1 + .045, 117), GLD) for e in (-1, 1)]
    for e in (-1, 1):
        s.box((2.0, 17, 58), (e * 9.8, C1 + 8.5, 117), BLK); s.block(e * 9.8, 117, 2.6, 60)
        for i in range(8): z = 92 + i * 7; column(s, e * 6.6, z, 11.5, .62, BLK, GLD, y=C1); (i < 7) and sun_window(s, e * 8.75, C1 + 3.0, z + 3.5, -90 * e, 1.9, 7.0); (i % 2 == 0) and torchR(s, e * 5.9, C1 + 3.0, z, -90 * e)
        for i in range(7): z = 95.5 + i * 7; (i % 3 == 1) and s.banner(e * 5.7, C1 + 10.6, z, -90 * e, 1.7, 5.4)
    for i in range(8):
        z = 92 + i * 7; p = [(6.6 * cos(a), C1 + 11.8 + 5.0 * sin(a) ** .8, z) for a in np.linspace(0, pi, 15)]; v, f, u = tube(p, .42, 8, False); s.add(v, f, BLK2, u, crease=60)
    m = 13; v = [(8.6 * cos(a), C1 + 12.4 + 5.2 * sin(a) ** .8, z) for z in np.linspace(88, 146, 12) for a in np.linspace(0, pi, m)]; f = grid(12, m); sheet(s, v, f, BLK2, [(a[0], a[2]) for a in v], .1); [chand(s, 0, C1 + 9.2, z) for z in (99, 113, 127, 141)]
    # ── 결투의 방 ──
    rr = np.linspace(0, 20, 17); th = np.linspace(0, 2 * pi, 73); v = np.array([(sin(t) * r, C1, 163 + cos(t) * r) for r in rr for t in th]); G_ = grid(17, 73); G_ = G_ if np.cross(v[G_[200][1]] - v[G_[200][0]], v[G_[200][2]] - v[G_[200][0]])[1] > 0 else G_[:, ::-1]; ring = np.array([(1.5, 1.05, .45) if abs(r - 8.75) < .7 or abs(r - 15) < .7 else (.30, .08, .12) if r < 3 else (.95, .92, 1.0) for r in rr for t in th]) * (.9 + .15 * rs.rand(len(v)))[:, None]; s.m.add(v, G_, FLR, v[:, [0, 2]], col=np.clip(ring, 0, 1.6), smooth=True)
    for i in range(24):
        a = 360 * i / 24
        if min(abs(a - 180), abs(a), abs(a - 360)) < 14: continue
        x, z = sin(radians(a)) * 20.2, 163 + cos(radians(a)) * 20.2; s.box((5.5, 17, 1.4), (x, C1 + 8.5, z), BLK, a); s.block(x, z, 5.6, 1.6, a); (i % 2 == 0) and column(s, sin(radians(a)) * 18.6, 163 + cos(radians(a)) * 18.6, 13, .55, BLK, GLD, y=C1, block=False); (i % 2 == 1) and sun_window(s, sin(radians(a)) * 19.4, C1 + 3, 163 + cos(radians(a)) * 19.4, a + 180, 2.4, 9)
    n_ = 9; v = [(20.6 * cos(b) * sin(a), C1 + 15 + 11 * sin(b), 163 + 20.6 * cos(b) * cos(a)) for b in np.linspace(0, 1.12, n_) for a in np.linspace(0, 2 * pi, 37)]; f = grid(n_, 37); sheet(s, v, f, BLK2, [(a[0], a[2]) for a in v], .1); s.fire(0, C1 + 9, 163, .5, 3.0); s.fires[-1] = (*s.fires[-1], 2)
    for a in (45, 135, 225, 315): torchR(s, sin(radians(a)) * 17.6, C1 + 3.2, 163 + cos(radians(a)) * 17.6, a + 180)
    # ── 옥좌 계단 ──
    s.floor(-6, 6, 178, 187.2, FLR, C1, 1.0, bump=0); n = 19
    for i in range(n): s.box((11.6, 6.0 / n + .6, 1.02), (0, C1 + 6.0 * (i + 1) / n - .3 - 3.0 / n, 187.5 + i), FLR, 0, .02)
    s.box((3.4, .05, 9), (0, C1 + .035, 183), CARP); s.floor(-6, 6, 206, 212.5, FLR, C2, 1.0, bump=0)
    for e in (-1, 1): s.box((2.4, 16, 32), (e * 7.0, C1 + 2, 197), BLK); s.box((2.8, .5, 32), (e * 7.0, C1 + 10.1, 197), GLD, 0, .05); s.block(e * 7.0, 197, 2.8, 34); [torchR(s, e * 5.7, C1 + 4 + (z - 184) * .3, z, -90 * e) for z in (184, 194, 204)]
    # ── 하늘 옥좌 ──
    rr = np.linspace(0, 27, 21); v = np.array([(sin(t) * r, C2 + (0 if r < 26.5 else -.4), 236 + cos(t) * r) for r in rr for t in th]); G_ = grid(21, 73); G_ = G_ if np.cross(v[G_[200][1]] - v[G_[200][0]], v[G_[200][2]] - v[G_[200][0]])[1] > 0 else G_[:, ::-1]; ring = np.array([(1.5, 1.05, .45) if abs(r - 20.25) < .7 or abs(r - 10.8) < .7 else (.95, .92, 1.0) for r in rr for t in th]) * (.88 + .18 * rs.rand(len(v)))[:, None]; s.m.add(v, G_, FLR, v[:, [0, 2]], col=np.clip(ring, 0, 1.6), smooth=True)
    v, f, u = lathe([(27.2, C2 - 26), (24, C2 - 14), (26, C2 - 3), (27.2, C2 - .4)], 40); s.add(v, f, BLK2, u, (0, 0, 236), crease=30)
    for i in range(28):
        a = 360 * i / 28
        if abs(a - 180) < 16 or min(a, 360 - a) < 40: continue
        x, z = sin(radians(a)) * 26.0, 236 + cos(radians(a)) * 26.0; s.box((5.9, 1.1, .8), (x, C2 + .5, z), BLK, a, .05); (i % 3 == 0) and column(s, x, z, 9 if i % 2 else 5.5, .75, BLK, GLD, broken=0 if i % 2 else 4.6, y=C2)
    for a in (55, 100, 260, 305): x, z = sin(radians(a)) * 22.5, 236 + cos(radians(a)) * 22.5; crystal(s, x, z, 3.6, C2, RCR, 8, a); s.fire(x, C2 + .8, z, .25, 1.4); s.fires[-1] = (*s.fires[-1], 2)
    z0 = 257.0
    for i in range(4): s.box((9 - i * 1.4, .35, 5.5 - i * .8), (0, C2 + .17 + i * .35, z0), TRIMS, 0, .04)
    y = C2 + 1.4; s.box((2.4, .5, 1.6), (0, y + .6, z0), BLK2, 0, .05); s.box((2.6, 4.4, .45), (0, y + 2.4, z0 + .8), BLK2, 0, .08); [s.box((.4, 1.1, 1.6), (e * 1.15, y + 1.0, z0), GLD, 0, .05) for e in (-1, 1)]
    for i in range(9): a = radians(-68 + 17 * i); v, f, u = tube([V(sin(a) * 1.0, y + 3.8 + cos(a) * .6, z0 + .8), V(sin(a) * (2.6 + (i % 2) * .7), y + 3.8 + cos(a) * (2.6 + (i % 2) * .7), z0 + .9)], [.20, .02], 6); s.add(v, f, GLD, u)
    s.block(0, 257.5, 9, 6); s.fire(0, C2 + 5, 255, .4, 2.0); s.fires[-1] = (*s.fires[-1], 2)
    for x, z, y, n, q in ((3.6, 7, 40, 'elite', 'slain'), (-4.4, 40, 200, 'soldier', 'die'), (11, 68, 130, 'spear', 'slain'), (-12, 66, 20, 'elite', 'die'), (3.5, 108, 260, 'soldier', 'slain')): frozen(s, n, CL[q], (x, float(hf(x, z)) + .03, z), y)
    s.props['barrel'] += [(-15.5, 50, 0), (-14.6, 50.8, 30), (15.6, 86, 0), (15.8, 52, 10)]; s.props['crate'] += [(15.0, 50.2, 20), (-15.8, 85.6, 40), (-5.2, 9.5, 10)]; return s


if __name__ == '__main__':
    s = build(); bake(s, sys.argv[1], (-30, 30, -8, 268), walk, (0, .435, .90), (9.5, 3.4, 2.6), hf, eyes_y=(.6, 1.8, 3.6), extra_eyes=[(x, y, z) for x in (-20, -8, 0, 8, 20) for y in (12, 17) for z in (222, 236, 250)], sky=os.environ['SKYD'] + '/ch5.npy', skyk=1.35, chunk=16, rays=150, xs=(-9, 9))
