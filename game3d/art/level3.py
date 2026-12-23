"""3장 무대: 하늘 높이 걸린 돌다리(되풀이해 달리는 한 구간 120m), 하늘 전함의 갑판, 전함이 떨어진 벌판.
구역: 다리 x=0, z 0~240 (0~120과 120~240이 똑같다) / 갑판 x=200, z 0~62 / 벌판 x=-200, z 30"""
import stage; from stage import *
R = stage.R; L0 = 120.0; DX, FX = 200.0, -200.0
SAND = M('#b09a86', .8, 0, 'ashlar', tile=.38); SAND2 = M('#8d7a70', .85, 0, 'ashlar', tile=.38); HULL = M('#4a3630', .7, 0, 'planks', tile=.7); BRASS = M('#c08a3a', .34, 1, 'metal', tile=1)


def walk(X, Z): return ((np.abs(X) < 5.6) & (Z > -4) & (Z < 364)) | deck(X, Z) | (np.hypot(X - FX, Z - 30) < 27)
def deck(X, Z): z = np.clip(Z / 62, 0, 1); w = 7.6 * (1 - np.clip((z - .72) / .28, 0, 1) ** 2.2 * .86) * (1 - np.clip((.08 - z) / .08, 0, 1) * .15); return (np.abs(X - DX) < w - .5) & (Z > 1.2) & (Z < 60)
def hf(X, Z):
    X = np.asarray(X, float); r = np.hypot(X - FX, Z - 30); f = np.where(X < -120, .35 * fbm2(X, Z, .045, 3, 8) + np.clip(r - 26, 0, 40) ** 1.35 * .10 * (1 + .4 * fbm2(X, Z, .06, 2, 3)), 0); return f


def bridge(s, z0):
    """다리 한 구간 (120m). 양 끝이 이어진다"""
    rs = np.random.RandomState(5); nx, nz_ = 17, 151; X, Z = np.meshgrid(np.linspace(-6.4, 6.4, nx), np.linspace(0, L0, nz_), indexing='ij'); X, Z = X.ravel(), Z.ravel(); Y = .02 * np.sin(Z * 2 * pi / 6) * np.cos(X * 1.1); G_ = grid(nx, nz_)[:, ::-1]; P = np.stack([X, Y, Z + z0], 1); G_ = G_ if np.cross(P[G_[0][1]] - P[G_[0][0]], P[G_[0][2]] - P[G_[0][0]])[1] > 0 else G_[:, ::-1]; t = .86 + .22 * np.random.RandomState(3).rand(nx, nz_); t[:, -1] = t[:, 0]; tr = np.where(np.abs(X) < 1.1, .82, 1.0); s.m.add(P, G_, SAND, np.stack([X, Z], 1), smooth=True, col=np.repeat((t.ravel() * tr)[:, None], 3, 1))
    s.box((14.4, 2.2, L0), (0, -1.15, z0 + L0 / 2), SAND2)
    for e in (-1, 1):
        for i in range(20): z = z0 + 3 + i * 6; s.box((.9, 1.15, 5.2), (e * 6.7, .5, z), SAND, 0, .05); s.box((1.15, .20, 5.3), (e * 6.7, 1.15, z), TRIMS, 0, .04); s.box((1.25, 1.7, .85), (e * 6.7, .75, z + 3), SAND2, 0, .06); s.box((1.45, .22, 1.05), (e * 6.7, 1.68, z + 3), TRIMS, 0, .04)
        for i in range(4):
            z = z0 + 15 + i * 30; s.box((2.6, 9, 2.8), (e * 8.1, 3.4, z), SAND2, 0, .10); s.box((3.0, .5, 3.2), (e * 8.1, 7.9, z), TRIMS, 0, .06); v, f, u = lathe([(1.35, 8.1), (1.1, 9.4), (.5, 11.4), (.02, 13.4)], 4); s.add(v, f, SLATE, u, (e * 8.1, 0, z), 45, crease=20); s.banner(e * 6.75, 7.2, z, -90 * e, 1.5, 4.0); s.fire(e * 6.5, 2.0, z + 3.0 * (1 if i % 2 else -1), .35, .7); s.brazier(e * 6.0, z + 3.0 * (1 if i % 2 else -1))
        s.block(e * 6.9, z0 + L0 / 2, 1.8, L0)
    for i in range(4):
        z = z0 + i * 30; z = z + .0001
        for e in (-1, 1): s.box((3.0, 80, 5.4), (e * 5.2, -42, z), SAND2)
        s.box((13.4, 5, 5.4), (0, -4.6, z), SAND2)
        n = 13; v = []; [v.append((x, -2.0 - 11 * (1 - sin(pi * (j + .0) / (n - 1))) ** 1.0, z + 2.7 + 24.6 * j / (n - 1))) for x in (-6.4, 6.4) for j in range(n)]; f = [t for j in range(n - 1) for t in ((j, n + j + 1, n + j), (j, j + 1, n + j + 1))]; s.m.add(np.array(v), f + [t[::-1] for t in f], SAND2, [(a[0], a[2]) for a in v], crease=60)
        for e in (-1, 1): p = [(e * 6.4, -2.0 - 11 * (1 - sin(pi * j / (n - 1))), z + 2.7 + 24.6 * j / (n - 1)) for j in range(n)]; q = [(e * 6.4, -1.6, a[2]) for a in p]; vv = np.array(p + q); ff = [t for j in range(n - 1) for t in ((j, j + 1, n + j + 1), (j, n + j + 1, n + j))]; s.m.add(vv, ff + [t[::-1] for t in ff], SAND, [(a[2], a[1]) for a in vv], crease=60)
    return s


def ship(s):
    """전함 갑판: 앞(z+)이 뾰족하다"""
    n = 41; Z = np.linspace(0, 62, n); W = np.array([7.6 * (1 - np.clip((z / 62 - .72) / .28, 0, 1) ** 2.2 * .86) * (1 - np.clip((.08 - z / 62) / .08, 0, 1) * .15) for z in Z]); v, uv = [], []
    for i in range(n): [(v.append((DX + W[i] * u, .10 * (1 - u * u), Z[i])), uv.append((W[i] * u, Z[i]))) for u in np.linspace(-1, 1, 9)]
    v = np.array(v); f = grid(n, 9); f = f if np.cross(v[f[0][1]] - v[f[0][0]], v[f[0][2]] - v[f[0][0]])[1] > 0 else f[:, ::-1]; s.m.add(v, f, M('#7a5a46', .7, 0, 'planks', tile=.55), np.array(uv), col=np.repeat((.85 + .3 * np.random.RandomState(2).rand(len(v)))[:, None], 3, 1))
    for e in (-1, 1):
        R_ = [[(DX + e * w * k, y, z) for k, y in ((1.0, 1.0), (1.03, .2), (1.08, -2), (.95, -6), (.55, -10), (.05, -12.5))] for w, z in zip(W, Z)]; v, f = loft(R_, False, (False, False)); s.m.add(v, np.vstack([f, f[:, ::-1]]), HULL, [(p[2], p[1]) for p in v], crease=50)
        for i in range(n - 1): a, b = V(DX + e * W[i], 1.05, Z[i]), V(DX + e * W[i + 1], 1.05, Z[i + 1]); q, f, u = tube([a, b], .11, 6); s.add(q, f, BRASS, u); (i % 2 == 0) and s.box((.16, 1.0, .16), (DX + e * W[i], .5, Z[i]), HULL)
        for i in range(6): z = 9 + i * 7; s.box((1.5, .7, .9), (DX + e * (W[int(z / 62 * 40)] - 1.0), .35, z), HULL, 0, .04); q, f, u = lathe([(.001, 0), (.30, .02), (.27, .5), (.21, 1.3), (.25, 1.65), (.16, 1.66), (.001, 1.2)], 14); s.add(move(q, frame(V(0, 0, 1), V(e, .06, 0)).T @ np.eye(3) if False else np.stack([V(0, 0, 1), V(e, .10, 0), np.cross(V(0, 0, 1), V(e, .10, 0))], 1), (DX + e * (W[int(z / 62 * 40)] - 1.6), .85, z)), f, IRON, u, crease=50); s.block(DX + e * (W[int(z / 62 * 40)] - .9), z, 1.8, 1.2, 0, True)
    for z, h in ((16, 17), (38, 15)):
        q, f, u = tube([(DX, 0, z), (DX, h, z)], [.42, .24], 10); s.add(q, f, DWOOD, u); s.block(DX, z, .9, .9, 0, True)
        for y, w in ((h * .66, 6.6), (h * .97, 5.2)):
            q, f, u = tube([(DX - w, y, z), (DX + w, y, z)], [.14, .14], 6); s.add(q, f, DWOOD, u); nu, nv = 13, 7; sv = []; [sv.append((DX + (-1 + 2 * i / (nu - 1)) * w * .95 * (1 - .10 * j / (nv - 1)), y - h * .27 * j / (nv - 1), z + 1.4 * sin(pi * j / (nv - 1)) * (1 - (2 * i / (nu - 1) - 1) ** 2 * .5))) for i in range(nu) for j in range(nv)]; f = grid(nu, nv); st = np.array([[1, 1, 1.] if 4 <= i <= 8 else [.62, .55, .62] for i in range(nu) for j in range(nv)]); sheet(s, sv, f, M('#8a2430', .9, 0, 'cloth', tile=.6), [(a[0], a[1]) for a in sv], .06, st)
    for i, (z, r) in enumerate(((10, 8.6), (31, 10.0), (52, 8.0))): q, f, u = ball((r * .95, r * .62, 13), (DX, 27, z), 22); s.m.add(q, f, M('#6a2a30' if i % 2 else '#4a3a4a', .8, 0, 'cloth', tile=.25), u); [s.add(*(lambda w: (w[0], w[1], BRASS, w[2]))(tube([(DX + sin(a) * r * .97, 27 + cos(a) * r * .635, z + q_) for a in np.linspace(0, 2 * pi, 25)], .10, 5, False))) for q_ in (-6, 0, 6)]
    for x in (-6, 6):
        for z in np.arange(6, 58, 8): s.add(*(lambda w: (w[0], w[1], IRON, w[2]))(tube([(DX + x * .9, 1, z), (DX + x * .8, 24, z)], .045, 4, False)))
    s.box((9.5, 3.4, 5.5), (DX, 1.7, 3.0), HULL, 0, .06); s.box((10.4, .3, 6.3), (DX, 3.5, 3.0), BRASS, 0, .05); [s.box((1.0, 1.0, .1), (DX + x, 1.9, 5.8), GLOW) for x in (-3, 3)]; s.block(DX, 2.6, 9.6, 6)
    for z in (8, 24, 46): [s.brazier(DX + e * 3.4, z) for e in (-1, 1)]
    s.props['barrel'] += [(DX - 4.8, 20.5, 0), (DX - 4.2, 21.4, 30), (DX + 5.0, 29.0, 0), (DX + 4.4, 13.0, 50)]; s.props['crate'] += [(DX + 4.6, 20.2, 20), (DX - 4.8, 34, 40), (DX + 5.0, 42.2, 10)]; return s


def field_(s):
    """불시착한 전함과 부러진 창의 벌판"""
    rs = np.random.RandomState(8); terrain(s, FX - 60, FX + 60, -30, 90, hf, M('#ffffff', .95, 0, 'dirt', tile=.35), 1.6, lambda X, Z: rgb('#7a5a48') + (rgb('#8a7a4a') - rgb('#7a5a48')) * np.clip(fbm2(X, Z, .08, 3, 6) + .4, 0, 1)[..., None]); grass(s, 4200, (FX - 40, FX + 40, -10, 72), '#b0925a', .46, 5, lambda X, Z: fbm2(X, Z, .08, 3, 6) > -.15, hf, .026)
    for i in range(9):
        t = i / 8; w = 7.5 * sin(pi * (t * .8 + .15)); z = 46 + i * 3.6
        for e in (-1, 1): p = [(FX + e * w * sin(a) * .95 + 5, 1.5 + w * (1 - cos(a)) * .85 - 2, z + rs.normal() * .2) for a in np.linspace(.15, 1.9 + rs.uniform(-.5, .3), 8)]; v, f, u = tube(p, [.36] * 7 + [.12], 6); s.add(v, f, HULL, u)
    for i in range(26): a, r = rs.uniform(0, 6.28), rs.uniform(0, 15); x, z = FX + 5 + sin(a) * r, 60 + cos(a) * r; s.box((rs.uniform(1.5, 4.5), .16, rs.uniform(.4, .9)), (x, float(hf(x, z)) + rs.uniform(0, 2.2), z), HULL, rs.uniform(0, 360), .01, tilt=ry(rs.uniform(0, 360)) @ rx(rs.uniform(-50, 50)))
    v, f, u = ball((9, 5, 14), (FX - 14, 4.5, 58), 20); v[:, 1] = np.where(v[:, 1] > 5, 5 + (v[:, 1] - 5) * .45 + .8 * np.sin(v[:, 0] * .9 + v[:, 2] * .5), v[:, 1]); s.m.add(v, f, M('#6a2a30', .85, 0, 'cloth', tile=.25), u)
    for x, z, k in ((FX + 4, 50, 1.6), (FX - 6, 56, 2.2), (FX + 13, 58, 1.8), (FX + 22, 44, 1.0), (FX - 21, 41, 1.1)): s.fire(x, float(hf(x, z)) + .2, z, k, 1.6, k > 1.7)
    for i in range(44):
        a, r = rs.uniform(0, 6.28), rs.uniform(14, 34); x, z = FX + sin(a) * r, 30 + cos(a) * r; y = float(hf(x, z)); v, f, u = tube([(0, -.3, 0), (0, rs.uniform(1.5, 2.6), 0)], .028, 5); s.add(move(v, ry(rs.uniform(0, 360)) @ rx(rs.uniform(-26, 26)), (x, y, z)), f, DWOOD, u)
        if i % 6 == 0: s.banner(x, y + 3.0, z, rs.uniform(0, 360), .9, 1.8); v, f, u = tube([(x, y - .2, z), (x, y + 3.1, z)], .04, 5); s.add(v, f, DWOOD, u)
    CL = clips()
    for x, z, y, n, q in ((-9, 18, 40, 'soldier', 'slain'), (13, 24, 200, 'rifle', 'die'), (-16, 34, 130, 'shield', 'slain'), (8, 44, 20, 'soldier', 'die'), (17, 12, 250, 'spear', 'slain')): x += FX; frozen(s, n, CL[q], (x, float(hf(x, z)) + .03, z), y)
    for i in range(18): a, r = rs.uniform(0, 6.28), rs.uniform(27, 44); x, z = FX + sin(a) * r, 30 + cos(a) * r; rockpile(s, x, z, rs.uniform(1, 3.2), float(hf(x, z)), M('#8a6a5a', .92, 0, 'rock', tile=.4), i, 3)
    return s


def build():
    s = Level(); [bridge(s, L0 * i) for i in range(3)]; [s.fires.pop() for _ in range(0)]; ship(s); field_(s); return s


if __name__ == '__main__':
    s = build(); eyes = [(x, y, z) for x in (-4, 0, 4) for y in (1, 2.4, 5) for z in range(-20, 390, 6)] + [(x * 1.0, y, z) for x in (-22, 22) for y in (3, 12) for z in range(0, 364, 20)] + [(DX + x, y, z) for x in (-5, 0, 5) for y in (1, 2.5, 6) for z in range(3, 60, 5)]
    bake(s, sys.argv[1], (-232, 214, -10, 370), walk, (0, .235, .955), (9.5, 5.6, 3.6), hf, eyes_y=(.6, 1.8, 3.4), extra_eyes=eyes, sky=os.environ['SKYD'] + '/ch3.npy', skyk=1.15, chunk=24, rays=150, cut=2.8, xs=(-120, 100, 1e6), meta=dict(loop=L0, deck=DX, field=FX))
