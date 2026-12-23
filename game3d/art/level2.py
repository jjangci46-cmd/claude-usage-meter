"""2장 무대: 종이 울리지 않는 숲. 굽은 숲길(0~72) → 묘지(88) → 종탑 마을(146) → 사슴의 공터(222)"""
import stage; from stage import *
R = stage.R; TEAL = '#2f6a5c'
P1 = lambda z: 6 * np.sin(2 * pi * np.asarray(z, float) / 70); P2 = lambda z: 5 * np.sin(pi * (np.asarray(z, float) - 104) / 22); P3 = lambda z: -6.5 * np.sin(pi * (np.asarray(z, float) - 166) / 32)


def dist(X, Z):
    """길 가장자리까지의 여유 (안쪽 +)"""
    X, Z = np.asarray(X, float), np.asarray(Z, float); a = np.where((Z > -5) & (Z < 76), 5.6 + .8 * np.sin(Z * .3) - np.abs(X - P1(Z)), -99.); b = np.where((Z > 100) & (Z < 128), 4.8 - np.abs(X - P2(Z)), -99.); c = np.where((Z > 163) & (Z < 200), 5.0 - np.abs(X - P3(Z)), -99.)
    return np.maximum.reduce([a, b, c, 17.5 - np.hypot(X, Z - 88), 23 - np.hypot(X, Z - 146), 26 - np.hypot(X, Z - 222)])


walk = lambda X, Z: dist(X, Z) > 0
def hf(X, Z): d = dist(X, Z); up = np.clip(-d, 0, 14); return .28 * fbm2(X, Z, .05, 3, 5) * np.clip(1 - d * .05, .35, 1) + (up * .10 + up ** 1.6 * .035) * (1 + .3 * fbm2(X, Z, .07, 2, 9))


def ground(X, Z):
    d = dist(X, Z); n = fbm2(X, Z, .16, 3, 3); path = np.clip((d - 1.8 + n * 1.2) / 1.6, 0, 1) * (np.abs(np.hypot(X, Z - 88) - 99) > 0); dirt, moss, dark = rgb('#5a5048'), rgb('#3c5a48'), rgb('#22362f'); plaza = np.clip((13 - np.hypot(X, Z - 146) + n) / 2, 0, 1); glade = np.clip((24 - np.hypot(X, Z - 222) + 2 * n) / 5, 0, 1)
    c = moss * (1 - path[..., None]) + dirt * path[..., None]; c = c * (1 - .75 * glade[..., None]) + rgb('#4a7260') * .75 * glade[..., None]; k = np.clip(-d / 9, 0, 1)[..., None]; return (c * (1 - k) + dark * k) * (1 + .12 * n[..., None])


def lantern(s, x, z, h=2.9, yaw=0):
    y = float(hf(x, z)); w = DWOOD; s.box((.14, h, .14), (x, y + h / 2, z), w); d = ry(yaw) @ V(.55, 0, 0); s.box((.75, .10, .10), (x + d[0] * .55, y + h - .1, z + d[2] * .55), w, yaw); c = V(x, y + h - .55, z) + d; s.box((.26, .34, .26), tuple(c), M('#ffc878', .5, 0, glow=.9), yaw, .02); [s.box((.32, .05, .32), tuple(c + V(0, q, 0)), IRON, yaw, .01) for q in (-.19, .19)]; s.fire(c[0], c[1] - .2, c[2], .10, 1.5); s.fires[-1] = (*s.fires[-1], 5); return s.block(x, z, .3, .3, 0, True)


def shroom(s, x, z, k=1.0, seed=0):
    rs = np.random.RandomState(seed + int(x * 7 + z * 13) % 999); y = float(hf(x, z))
    for i in range(rs.randint(3, 6)): a = rs.uniform(0, 6.28); q = k * rs.uniform(.5, 1.2) * .34; px, pz = x + cos(a) * k * .4 * (i > 0), z + sin(a) * k * .4 * (i > 0); v, f, u = tube([(px, y - .05, pz), (px + .03, y + q * 1.3, pz)], [q * .22, q * .15], 6, False); s.add(v, f, M('#c8d8cc', .8), u); v, f, u = lathe([(q * .95, q * 1.1), (q * .80, q * 1.45), (q * .4, q * 1.72), (.001, q * 1.80)], 11); s.add(v, f, M('#4ae8c0', .5, 0, glow=.38), u, (px, y, pz)); s.add(v * V(.9, .4, .9) + V(0, q * .66, 0), f[:, ::-1], M('#1f5a4c', .8), u, (px, y, pz))
    s.fire(x, y + .1, z, .06, .55); s.fires[-1] = (*s.fires[-1], 4); return s


def grave(s, x, z, yaw=0, kind=0):
    y = float(hf(x, z)); rs = np.random.RandomState(int(x * 31 + z * 17) % 9999); t = ry(yaw + rs.uniform(-12, 12)) @ rx(rs.uniform(-9, 9)) @ rz(rs.uniform(-8, 8)); st = M('#7d8684', .9, 0, 'rock', tile=.8)
    if kind == 0: v, f = loft([[(q * w, h, .11 * e) for q, w, h in ((-1, .42, -.2), (-1, .42, .75), (-.75, .42, 1.05), (0, .42, 1.18), (.75, .42, 1.05), (1, .42, .75), (1, .42, -.2))] for e in (-1, 1)]); s.add(move(v, t), f, st, None, (x, y, z), crease=30)
    if kind == 1: [s.add(move(box(sz, at, .03)[0], t), box(sz, at, .03)[1], st, None, (x, y, z), crease=30) for sz, at in (((.20, 1.7, .18), (0, .75, 0)), ((.85, .20, .18), (0, 1.15, 0)))]; v, f, u = tube([(cos(a) * .30, 1.15 + sin(a) * .30, 0) for a in np.linspace(0, 6.28, 17)], .045, 6, False); s.add(move(v, t), f, st, u, (x, y, z))
    if kind == 2: s.add(move(box((.95, .30, 1.9), (0, .15, 0), .05)[0], t), box((.95, .30, 1.9), (0, .15, 0), .05)[1], st, None, (x, y, z), crease=30)
    return s.block(x, z, .7, .5, yaw, True)


def belltower(s, x, z):
    st = M('#8b9490', .85, 0, 'ashlar', tile=.42); w, h = 5.2, 15.5; s.box((w + .9, 1.2, w + .9), (x, .6, z), STONE, 0, .08); s.box((w, h, w), (x, h / 2, z), st); [s.box((w + .4, .4, w + .4), (x, q, z), TRIMS, 0, .05) for q in (5, 10, h)]
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): s.box((.7, h, .7), (x + a * w / 2, h / 2, z + b * w / 2), TRIMS, 0, .05); s.box((.62, 4.4, .62), (x + a * (w / 2 - .35), h + 2.4, z + b * (w / 2 - .35)), TRIMS, 0, .05)
    s.box((w + .5, .5, w + .5), (x, h + 4.7, z), TRIMS, 0, .06); v, f, u = lathe([(w * .82, h + 4.9), (w * .62, h + 6.4), (w * .30, h + 9.2), (.03, h + 13)], 8); s.add(v, f, M('#3d5a5e', .6, 0, 'roof', tile=.5), u, (x, 0, z), 45, crease=30); s.box((.16, 2.2, .16), (x, h + 13.4, z), IRON); s.box((w - 1, .24, .24), (x, h + 4.1, z), DWOOD)
    v, f, u = lathe([(1.28, 0), (1.22, .10), (1.02, .55), (.88, 1.25), (.62, 1.75), (.25, 1.98), (.001, 2.02)], 26); s.add(v, f, M('#b8863a', .32, 1, 'metal', tile=1), u, (x, h + 1.75, z), crease=50); s.add(v * V(.92, .97, .92), f[:, ::-1], M('#4a3420', .6, .8), u, (x, h + 1.75, z)); v, f, u = tube([(x, h + 3.2, z), (x, h + 1.6, z)], [.05, .16], 8); s.add(v, f, IRON, u)
    s.arch(x, z - w / 2 - .12, 180, 1.9, 3.0, .5, 4.2, TRIMS, False); s.box((1.8, 2.9, .2), (x, 1.45, z - w / 2 - .05), DWOOD)
    for i in range(3): [s.box((.35, 1.5, .1), (x + e * 0, 3.6 + i * 4.2, z - w / 2 - .06 * 1), M('#141a1c', .9)) for e in (0,)]
    return s.block(x, z, w + .9, w + .9)


def standing(s, x, z, yaw, h=3.6):
    rs = np.random.RandomState(int(x * 13 + z * 5) % 999); v, f, u = lathe([(.62, -.3), (.66, .5), (.58, h * .6), (.44, h * .92), (.001, h)], 9); v += rs.normal(size=v.shape) * .06; s.add(move(v, ry(yaw) @ rz(rs.uniform(-6, 6))) * V(1, 1, .7), f, M('#74827e', .9, 0, 'rock', tile=.6), u, (x, float(hf(x, z)), z), crease=35)
    for i in range(3): s.box((.22, .05, .05), (x - sin(radians(yaw)) * .40, float(hf(x, z)) + 1.2 + i * .42, z - cos(radians(yaw)) * .40), M('#5affd0', .4, 0, glow=.7), yaw, tilt=ry(yaw) @ rz((-40, 0, 40)[i]))
    return s.block(x, z, 1.3, 1.1, yaw)


def build():
    s = Level(); CL = clips(); terrain(s, -40, 40, -14, 262, hf, M('#ffffff', .95, 0, 'dirt', tile=.35), 1.25, ground); rs = np.random.RandomState(12); D = lambda x, z: float(dist(x, z)); C = ['#2c6a5c', '#2a5e66', '#3c7058', '#244f58', '#4a7a5a']; pts = []
    for _ in range(9000):
        x, z = rs.uniform(-36, 36), rs.uniform(-12, 258); d = D(x, z)
        if -14 < d < -1.0 and not (17 < np.hypot(x, z - 146) < 32 and abs(x) > 6) and all((x - a) ** 2 + (z - b) ** 2 > (2.4 if d > -5 else 4.0) ** 2 for a, b in pts): pts.append((x, z))
        if len(pts) > 330: break
    for i, (x, z) in enumerate(pts):
        d = D(x, z); near = d > -5; h = rs.uniform(9, 15) if near else rs.uniform(11, 18); bare = rs.rand() < (.34 if z < 105 else .22); tree(s, x, z, h, rs.uniform(.30, .62) * (1 if near else 1.2), C[rs.randint(5)], 300 if near else 120, rs.uniform(.9, 1.2), i, float(hf(x, z)), rs.uniform(-.06, .06), bare, rs.uniform(.52, .66) if near else rs.uniform(.85, 1.1), M(('#4c4448', '#3e4446', '#564a44')[i % 3], .92, 0, 'rock', tile=.7), True, 5 if near else 4)
    grass(s, 12000, (-34, 34, -8, 254), '#3f7a5e', .40, 2, lambda X, Z: (dist(X, Z) < 1.6 + 1.4 * rs.rand(len(X))) & (dist(X, Z) > -5), hf, .032); grass(s, 1500, (-26, 26, 196, 248), '#6ab08a', .30, 3, lambda X, Z: (dist(X, Z) > .5) & (fbm2(X, Z, .1, 2, 4) > .1), hf, .026)
    for i in range(60):
        x, z = rs.uniform(-20, 20), rs.uniform(-4, 246); d = D(x, z)
        if -3 < d < 1.0: shroom(s, x, z, rs.uniform(.7, 1.5), i)
    for i in range(46):
        x, z = rs.uniform(-28, 28), rs.uniform(-4, 250); d = D(x, z)
        if -4 < d < -.2: rockpile(s, x, z, rs.uniform(.5, 1.5), float(hf(x, z)), M('#66736e', .92, 0, 'rock', tile=.5), i, rs.randint(1, 4))
    for x, z, y in ((-4.2, 4, 0), (9.6, 19, 180), (1.4, 33, 0), (-9.0, 51, 0), (4.6, 68, 180), (8.6, 112, 180), (-7.6, 126, 0), (-9.5, 182, 0), (-2.0, 197, 0)): lantern(s, x, z, 2.9, y)
    # 묘지
    for i in range(34):
        a, r = rs.uniform(0, 2 * pi), rs.uniform(9.5, 16); x, z = sin(a) * r, 88 + cos(a) * r
        if abs(x) > 3.6 or r < 12: grave(s, x, z, np.degrees(a) + 180, rs.randint(0, 3))
    for a in range(0, 360, 12):
        if min(abs(a - 180), abs(a), abs(a - 360)) < 24: continue
        x, z = sin(radians(a)) * 17.2, 88 + cos(radians(a)) * 17.2; y = float(hf(x, z)); s.box((3.4, 1.0, .5), (x, y + .4, z), M('#6d7674', .9, 0, 'ashlar', tile=.5), a, .05); [s.box((.08, 1.1, .08), tuple(ry(a) @ V(q, 0, 0) + V(x, y + 1.35, z)), IRON, a) for q in np.arange(-1.5, 1.6, .5)]; s.box((3.3, .07, .07), (x, y + 1.7, z), IRON, a)
    s.box((3.2, 4.2, 3.6), (-11.5, 2.0, 95), M('#7d8684', .9, 0, 'ashlar', tile=.45), 130); s.add([(-2.0, 4.1, 2.0), (2.0, 4.1, 2.0), (0, 5.6, 2.0), (-2.0, 4.1, -2.0), (2.0, 4.1, -2.0), (0, 5.6, -2.0)], [(0, 1, 2), (3, 5, 4), (1, 4, 5), (1, 5, 2), (0, 2, 5), (0, 5, 3)], M('#4a5a5c', .7, 0, 'roof', tile=.5), None, (-11.5, 0, 95), 130); s.block(-11.5, 95, 4, 4, 130); lantern(s, -8.2, 90.5, 2.6, 30); lantern(s, 8.8, 84.5, 2.6, 200); lantern(s, 6.5, 97.5, 2.6, 160)
    # 마을
    belltower(s, 0, 158.5); hs = []
    for a, w, fl in ((62, 7.5, 2), (92, 7.0, 2), (122, 7.4, 1), (238, 7.4, 2), (268, 7.0, 1), (298, 7.5, 2), (148, 6.6, 1), (212, 6.6, 2)): x, z = sin(radians(a)) * 22.3, 146 + cos(radians(a)) * 22.3; s.house(x, z, a + 180, w, 6, 3.1, 2.8, fl, -1.0, None, a % 4 < 3); hs.append((x, z, a + 180))
    s.marks['homes'] = hs; v, f, u = lathe([(1.25, 0), (1.25, .85), (1.05, .85), (1.05, .1)], 18); s.add(v, f, STONE, u, (-6.5, 0, 140), crease=30); [s.box((.14, 2.6, .14), (-6.5 + q * 1.15, 1.3, 140), DWOOD) for q in (-1, 1)]; s.box((2.9, .12, 1.5), (-6.5, 2.7, 140), M('#4a4438', .8, 0, 'roof', tile=.6), 0, 0, rx(16)); s.block(-6.5, 140, 2.6, 2.6, 0, True)
    for x, z, y in ((8.5, 138, 200), (-9.5, 150, 20), (9.6, 151, 160), (3.8, 128, 180)): lantern(s, x, z, 3.0, y)
    for x, z, y in ((7.2, 141.5, 30), (-10.4, 145.5, 80)): s.cart(x, z, y)
    s.props['barrel'] += [(9.8, 146.5, 0), (10.4, 147.4, 30), (-9.6, 137.5, 0), (5.6, 131, 10), (-4.8, 21, 0), (8.2, 13, 0), (-7.4, 116, 0)]; s.props['crate'] += [(10.5, 143.0, 20), (-11.6, 148.8, 40), (-8.8, 136.2, 10), (6.9, 9.4, 0)]
    for x, z, y, n, q in ((3.6, 14.5, 40, 'soldier', 'slain'), (-7.8, 47, 200, 'spear', 'die'), (5.4, 82, 130, 'soldier', 'die'), (-5.6, 173, 20, 'shield', 'slain')): frozen(s, n, CL[q], (x, float(hf(x, z)) + .03, z), y)
    # 사슴의 공터
    for i in range(12):
        a = 360 * i / 12 + 15
        if abs(a - 180) > 16: standing(s, sin(radians(a)) * 21.5, 222 + cos(radians(a)) * 21.5, a, 3.0 + 1.4 * (i % 3))
    tree(s, 0, 251, 34, 3.6, '#4a9a84', 2600, 1.5, 77, 0, 0, False, .62, M('#584c50', .92, 0, 'rock', tile=.35), True, 9)
    for i in range(9): a = radians(-70 + 17.5 * i); v, f, u = tube([V(sin(a) * 3, 3.2, 250 - cos(a) * 2), V(sin(a) * 9, 1.6 + rs.uniform(0, 1), 249 - cos(a) * 8), V(sin(a) * 15, .5, 250 - cos(a) * 14), V(sin(a) * 19, -.6, 250 - cos(a) * 18)], [1.0, .8, .5, .15], 9); s.add(v, f, M('#584c50', .92, 0, 'rock', tile=.35), u, crease=70)
    for i in range(16): a = rs.uniform(-1.2, 1.2); r = rs.uniform(6, 17); x, z = sin(a) * r, 250 - cos(a) * r * .9; shroom(s, x, z, 1.8, 400 + i) if D(x, z) > -6 else None
    s.fire(0, 6, 243, .4, 3.0); s.fires[-1] = (*s.fires[-1], 4); s.block(0, 250, 12, 8); return s


if __name__ == '__main__':
    s = build(); bake(s, sys.argv[1], (-34, 34, -8, 252), walk, (.42, .42, .80), (3.0, 5.0, 5.4), hf, eyes_y=(.6, 1.8, 3.6), extra_eyes=[(x, y, z) for x in (-9, -5, 4) for y in (8, 12) for z in (140, 147, 153)], sky=os.environ['SKYD'] + '/ch2.npy', skyk=1.5, chunk=16, rays=160, xs=(-9, 9), meta=dict(homes=[[round(float(q), 2) for q in h] for h in s.marks['homes']]))
