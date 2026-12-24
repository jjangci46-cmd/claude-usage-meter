"""「고스트 레기온」 무대. python levels.py city|subway|crypt 출력.json   (SK2: 하늘 npy 폴더)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game3d/art'))
import stage; from stage import *
from PIL import Image, ImageDraw, ImageFont
stage.FC.update({6: (.25, .72, 1.0), 7: (1.0, .26, .66), 8: (.42, .30, 1.0), 9: (.92, .95, 1.0), 10: (.34, 1.0, .55), 11: (1.0, .86, .62)})
R = stage.R; SK2 = os.environ['SK2']
G_ = lambda c, k=.9: M(c, .4, 0, glow=k)
ASPH = M('#2b2c33', .38, 0, 'dirt', tile=.5); WALK = M('#6a6c76', .60, 0, 'ashlar', tile=.55); CURB = M('#8a8c94', .7, 0, 'plain', tile=1); CONC = M('#5c5e68', .8, 0, 'plain', tile=.5); CONC2 = M('#3e4049', .8, 0, 'plain', tile=.5); GLASS = M('#10131c', .08, .2, 'plain', tile=1); STEELM = M('#6c707c', .35, 1, 'metal', tile=1); TILEW = M('#b9bdc4', .28, 0, 'ashlar', tile=.8); TILEF = M('#5d6068', .25, 0, 'ashlar', tile=.7); RUB = M('#15161a', .8, 0, 'plain', tile=2)


def lamp(s, x, y, z, k, l, c): s.fire(x, y, z, k, l); s.fires[-1] = (*s.fires[-1], c); return s


def runs(text, px=18, bold=True):
    """글자를 굵은 점으로 찍어 가로로 이은 막대들로 바꾼다: [(x0, x1, y)]"""
    f = ImageFont.truetype(os.environ['KFONT'], px); w = int(f.getlength(text)) + 4; im = Image.new('L', (w, px + 8), 0); ImageDraw.Draw(im).text((2, 1), text, font=f, fill=255); a = np.asarray(im) > 110; ys, xs = np.nonzero(a); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; out = []
    for y in range(a.shape[0]):
        x = 0
        while x < a.shape[1]:
            if a[y, x]:
                x0 = x
                while x < a.shape[1] and a[y, x]: x += 1
                out.append((x0, x, a.shape[0] - 1 - y))
            else: x += 1
    return out, a.shape[1], a.shape[0]


def sign(s, text, at, yaw, h, col, back='#101218', vertical=False, glow=1.0, box=True, light=None, px=18):
    """빛나는 간판"""
    T = ry(yaw); at = V(*at); g = G_(col, glow); n = len(text)
    def word(t, c, hh):
        r, w, H = runs(t, px); q = hh / H; vs, fs = [], []
        for x0, x1, y in r: a = np.array([((x0 - w / 2) * q, (y - H / 2) * q, .0), ((x1 - w / 2) * q, (y - H / 2) * q, 0), ((x1 - w / 2) * q, (y + 1.02 - H / 2) * q, 0), ((x0 - w / 2) * q, (y + 1.02 - H / 2) * q, 0)]); k = len(vs) * 4; vs.append(a); fs += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
        s.m.add(move(np.concatenate(vs) + c + V(0, 0, .10), T, at), np.array(fs), g, None); return w * q
    if vertical: [word(ch, V(0, (n - 1) / 2 * h * 1.12 - i * h * 1.12, 0), h) for i, ch in enumerate(text)]; W, Hh = h * 1.35, n * h * 1.12 + h * .35
    else: W, Hh = word(text, V(0, 0, 0), h) + h * .8, h * 1.55
    if box: s.box((W, Hh, .16), tuple(at), M(back, .5, .2, 'plain', tile=1), yaw, .02); v, f, u = tube([T @ V(a * W / 2, b * Hh / 2, .09) + at for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], .022, 5, False); s.add(v, f, g, u)
    if light is not None: p = T @ V(0, -.2, .8) + at; lamp(s, *p, .16, light[1], light[0])
    return s


def car(s, x, z, yaw, col='#8a8d96', tilt=None, y=0, on=False, block=True, kind='car'):
    T = ry(yaw) if tilt is None else ry(yaw) @ tilt; at = (x, y, z); B_ = M(col, .22, .35, 'plain', tile=1); add = lambda v, f, m, u=None, c=35: s.m.add(move(np.asarray(v, float), T, at), f, m, u, crease=c); bx = lambda sz, p, m, b=.02: add(*box(sz, p, b), m)
    if kind == 'bus': bx((2.5, 2.7, 10.5), (0, 1.75, 0), B_, .12); [bx((.06, 1.0, 9.6), (e * 1.24, 2.15, 0), GLASS) for e in (-1, 1)]; bx((2.2, 1.3, .06), (0, 2.0, 5.24), GLASS); W = [(e * 1.1, .48, q) for e in (-1, 1) for q in (-3.4, 3.4)]; Lz = 5.25; r = .48; hw = 1.0
    else:
        P = [(-2.15, .58, .42, .80), (-2.05, .86, .34, .92), (-1.2, .92, .30, 1.00), (.9, .92, .30, .98), (1.75, .90, .32, .88), (2.15, .80, .40, .72)]; rg = [[(-w, lo, zz), (-w * 1.02, (lo + hi) / 2, zz), (-w * .94, hi, zz), (w * .94, hi, zz), (w * 1.02, (lo + hi) / 2, zz), (w, lo, zz)] for zz, w, lo, hi in P]; v, f = loft(rg); add(v, f, B_)
        C = [(-1.55, .70, .92, .98), (-.95, .66, .92, 1.42), (.25, .66, .92, 1.45), (1.05, .72, .92, .98)]; rg = [[(-w * 1.18, lo, zz), (-w, hi, zz), (w, hi, zz), (w * 1.18, lo, zz)] for zz, w, lo, hi in C]; v, f = loft(rg); add(v, f, GLASS); bx((1.24, .05, 1.15), (0, 1.44, -.35), B_); W = [(e * .82, .34, q) for e in (-1, 1) for q in (-1.32, 1.36)]; Lz = 2.13; r = .34; hw = .62
    for a, b, c in W: v, f, u = lathe([(.001, -.11), (r * .55, -.12), (r, -.10), (r, .10), (r * .55, .12), (.001, .11)], 16); add(move(v, rz(90), (a, b, c)), f, RUB); v, f, u = lathe([(.001, -.13), (r * .5, -.13), (r * .5, .13), (.001, .13)], 10); add(move(v, rz(90), (a, b, c)), f, STEELM)
    for e in (-1, 1): bx((.30, .13, .05), (e * hw, .70 if kind == 'car' else .9, Lz), G_('#fff2d8', 1.0) if on else M('#c8ccd4', .2)); bx((.30, .12, .05), (e * hw, .74 if kind == 'car' else .9, -Lz), G_('#ff2a2a', .9) if on else M('#6a1a1c', .3))
    if on: p = T @ V(0, .8, Lz + 1.2) + V(*at); lamp(s, *p, .15, .8, 11)
    if block: s.block(x, z, 2.0 if kind == 'car' else 2.8, 4.5 if kind == 'car' else 10.8, yaw, kind == 'car')
    return s


def tower_(s, x, z, yaw, w, d, floors, wall, lit=.4, shop=None, rs=None, warm=.6):
    """상가 건물. 앞면 가운데가 (x,z), yaw 쪽을 본다"""
    rs = rs or R; T = ry(yaw); B_ = lambda sz, p, m, bv=0.0: s.m.add(move(box(sz, (0, 0, 0), bv)[0], T, tuple(T @ V(*p) + V(x, 0, z))), box(sz, (0, 0, 0), bv)[1], m, crease=30); fh = 3.3; g0 = 4.0; H = g0 + floors * fh; W_ = M(wall, .75, 0, 'plain' if rs.rand() < .6 else 'ashlar', tile=.35)
    B_((w, H, d), (0, H / 2, -d / 2 - .25), W_); B_((w + .3, .5, d + .3), (0, H + .1, -d / 2 - .2), CONC2); B_((w + .1, .35, .5), (0, g0, -.05), CONC2); n = max(2, int(w / 2.3)); cw = w / n
    for f in range(floors):
        y = g0 + f * fh + 1.75; B_((w, .22, .16), (0, g0 + f * fh + .35, -.16), CONC2) if f else None; strip = rs.rand() < .25
        for i in range(n):
            on = rs.rand() < lit; c = '#ffd9a0' if rs.rand() < warm else '#cfe2ff'; B_((cw * (.96 if strip else .72), 1.75, .12), (-w / 2 + cw * (i + .5), y, -.22), G_(c, float(rs.uniform(.22, .55))) if on else GLASS); (not strip) and B_((.07, 1.75, .16), (-w / 2 + cw * (i + .5), y, -.18), CONC2)
            if rs.rand() < .22: B_((.75, .55, .42), (-w / 2 + cw * (i + .5) + .2, y - 1.25, .08), M('#8d9098', .6, .3, 'plain'))
    if shop:                                                                                         # 1층 가게
        c, k = shop; m = 3 if w > 9 else 2; [B_((w / m - .5, 2.7, .10), (-w / 2 + w / m * (i + .5), 1.62, -.20), G_(c, k)) for i in range(m)]; [B_((.18, 3.0, .2), (-w / 2 + w / m * i, 1.6, -.12), STEELM) for i in range(m + 1)]; B_((w, .28, .2), (0, .16, -.12), CONC2); B_((w - .2, .16, 1.2), (0, 3.25, .40), M('#22242c', .6, .3, 'plain'))
        p = T @ V(0, 1.9, 1.0) + V(x, 0, z); lamp(s, *p, .22, 1.7 * k + .3, 11 if c in ('#ffe2b0', '#ffd9a0', '#ffcf90') else 9)
    else: B_((w * .5, 3.0, .12), (0, 1.6, -.18), M('#30333c', .5, .6, 'metal', tile=1)); [B_((w * .5, .05, .14), (0, .3 + .28 * i, -.14), M('#4a4e58', .5, .6, 'metal', tile=1)) for i in range(10)]
    if rs.rand() < .7: B_((3, 2.2, 3), (rs.uniform(-w / 4, w / 4), H + 1.2, -d * .5), CONC2)
    q = T @ V(0, 0, -d / 2 - .25) + V(x, 0, z); s.block(q[0], q[2], w, d, yaw); return H


def city():
    s = Level(); rs = np.random.RandomState(12); hf = lambda X, Z: np.where(((np.abs(X) > 7.2) & (np.abs(X) < 12) & ((Z < 92.6) | (Z > 117.4))) , .16, 0.0)
    s.floor(-8, 8, -16, 160, ASPH, 0, 1.0, bump=.012); s.floor(-30, 30, 92, 118, ASPH, 0.004, 1.0, bump=.012)
    for e in (-1, 1):
        for z0, z1 in ((-16, 92.4), (117.6, 160)): s.box((4.9, .30, z1 - z0), (e * 9.7, .01, (z0 + z1) / 2), WALK, 0, 0); s.box((.24, .34, z1 - z0), (e * 7.2, .01, (z0 + z1) / 2), CURB, 0, .03)
    ln = lambda w, l, x, z, c='#e8e8ea', yw=0: s.box((w, .012, l), (x, .012, z), M(c, .55, 0, 'plain', tile=1), yw)
    for z in np.arange(-14, 90, 5.0): [ln(.13, 2.6, e * 3.5, z) for e in (-1, 1)]
    for z in np.arange(120, 158, 5.0): [ln(.13, 2.6, e * 3.5, z) for e in (-1, 1)]
    for z0, z1 in ((-16, 88), (122, 160)): [ln(.12, z1 - z0, e * .16, (z0 + z1) / 2, '#e8b83a') for e in (-1, 1)]
    for z in (90.4, 119.8): [ln(.62, 2.8, x, z) for x in np.arange(-6.6, 7, 1.2)]
    for x in (-10.5, 10.5): [ln(2.8, .62, x, z) for z in np.arange(94, 117, 1.25)]
    # 건물
    L = [('편의점', '#3affa0', 10, ('#eaf4ff', .75), 10), ('노래방', '#ff4aa8', 7, None, 10), ('PC방', '#4ab8ff', 6, None, 9), ('치킨', '#ffb02a', 11, ('#ffe2b0', .6), 8), ('약국', '#4aff8a', 10, ('#f0fff4', .7), 8), ('분식', '#ff5a3a', 11, ('#ffd9a0', .6), 8), ('카페', '#ffd9a0', 11, ('#ffcf90', .5), 9), ('장비점', '#7a9aff', 8, ('#d8e2ff', .6), 11), ('당구장', '#4affc8', 10, None, 9), ('국밥', '#ff8a2a', 11, ('#ffe2b0', .6), 8), ('모텔', '#ff3a6a', 7, None, 9), ('24시', '#ffe24a', 11, ('#fff4d8', .6), 8), ('학원', '#5ad0ff', 6, None, 10), ('꽃집', '#ff8ad0', 7, ('#ffe8f4', .5), 8)]
    walls = ['#3d3f4c', '#4a4550', '#35404a', '#544a48', '#2f3440', '#4c4c58', '#5a4c44']; i = 0
    for e in (-1, 1):
        z = -14.0
        while z < 158:
            n, c, lc, shop, w = L[i % len(L)]; w = w + rs.uniform(-.5, 1.2)
            if 82 < z + w and z < 118: z = 118.2; continue
            zc = z + w / 2; H = tower_(s, e * 12.1, zc, -90 * e, w, 9, int(rs.randint(3, 8)), walls[(i * 3) % 7], rs.uniform(.25, .55), shop, rs); yw = -90 * e; sign(s, n, (e * 11.75, 4.5, zc), yw, 1.02, c, glow=.95, light=(lc, 1.1))
            if i % 2: sign(s, L[(i + 5) % len(L)][0][:4].replace(' ', ''), (e * 11.0, 8.6, z + w - .5), 180, .82, L[(i + 5) % len(L)][1], vertical=True, glow=.9, light=(L[(i + 5) % len(L)][2], .6))
            z += w + .12; i += 1
    # 네거리 모퉁이의 큰 건물과 멀리 이어지는 거리
    for e in (-1, 1):
        for zz, yw in ((92, 0), (118, 180)): tower_(s, e * 21.6, zz + (-.0 if yw == 0 else 0), yw, 18.6, 10, int(rs.randint(6, 10)), walls[(i := i + 1) % 7], .42, ('#eaf4ff', .55), rs); sign(s, ['수색대', '백화점', '영화관', '은행'][i % 4], (e * 21.6, 5.0, zz + (.36 if yw == 0 else -.36)), yw, 1.5, ['#6ac8ff', '#ffd24a', '#ff5a8a', '#4aff9a'][i % 4], glow=.95, light=([6, 11, 7, 10][i % 4], 1.6))
        tower_(s, e * 31, 105, -90 * e, 26, 10, 9, walls[(i + 2) % 7], .5, ('#ffe2b0', .5), rs)
    tower_(s, 0, 161, 180, 26, 10, 11, '#33384a', .5, ('#eaf4ff', .6), rs)
    # 가로등, 신호등
    for e in (-1, 1):
        for z in (-8, 10, 28, 46, 64, 82, 126, 144):
            z = z + (4 if e > 0 else 0); v, f, u = tube([(e * 7.9, 0, z), (e * 7.9, 5.6, z), (e * 7.4, 6.4, z), (e * 5.6, 6.6, z)], [.09, .07, .06, .05], 8); s.add(v, f, STEELM, u); s.box((.9, .10, .30), (e * 5.4, 6.56, z), M('#2a2c34', .5, .6), 0, .02); s.box((.76, .03, .22), (e * 5.4, 6.50, z), G_('#fff0d0', 1.0)); lamp(s, e * 5.2, 6.0, z, .30, 2.4, 11); s.block(e * 7.9, z, .5, .5, 0, True)
        for z, yw in ((91.4, 0), (118.6, 180)): v, f, u = tube([(e * 7.8, 0, z), (e * 7.8, 5.8, z), (e * 3.2, 6.0, z)], [.11, .09, .06], 8); s.add(v, f, STEELM, u); s.box((1.5, .46, .26), (e * 3.4, 5.9, z), M('#15161c', .5), 0, .05); [s.box((.28, .28, .05), (e * 3.4 + (q - 1) * .44, 5.9, z + (.14 if yw else -.14)), G_(c, k)) for q, (c, k) in enumerate((('#ff2a2a', 1.0), ('#ffb02a', .12), ('#2aff7a', .10)))]; s.block(e * 7.8, z, .5, .5, 0, True)
    # 버려진 차들
    C = ['#8a8d96', '#e8e8ec', '#20222a', '#5a1a1e', '#2a4a7a', '#c8b04a']
    for k, (x, z, y, t, on) in enumerate(((4.6, 4, 8, None, True), (-4.9, 18, 186, None, False), (3.2, 33, 40, None, True), (-3.6, 43, 150, rz(180), False), (5.4, 58, -20, None, False), (-5.2, 70, 200, None, True), (5.0, 78, 64, None, False), (-16, 97.5, 95, None, True), (17.5, 112, 84, None, False), (-5.2, 130, 175, None, False), (4.8, 138, 12, rz(180), False))): car(s, x, z, y, C[k % 6], t, 1.5 if t is not None else 0, on)
    car(s, 20.5, 98.5, 78, '#3a7ac8', None, 0, False, kind='bus')
    for x, z, r in ((-6.4, 30, 1.2), (6.2, 47, 1.3), (-2.2, 60, 1.0), (13, 101, 1.6), (-12.5, 111, 1.7), (-6, 124.5, 1.5), (6.4, 123, 1.4)): s.rubble(x, z, r, 14, 0, .7)
    for x, z, k in ((-3.6, 44.5, .8), (4.8, 139, 1.0), (13, 101, .9), (-12.5, 111, 1.0)): s.fire(x, .55, z, k, 1.2)
    # 출입 통제선, 자판기, 가로수
    for x in (-5.4, -2.7, 2.7, 5.4): s.box((2.3, .30, .06), (x, .92, 87.6), M('#e8e8ec', .5), 0, .01); [s.box((.26, .305, .065), (x - .9 + .6 * q, .92, 87.6), M('#d83a2a', .5), 0, 0) for q in range(4)]; [s.box((.07, .95, .5), (x + q, .47, 87.6), STEELM, 0, 0) for q in (-.95, .95)]; s.block(x, 87.6, 2.3, .4, 0, True)
    for e, z in ((1, 15), (-1, 52), (1, 71)): s.box((.8, 1.85, .95), (e * 11.2, 1.08, z), M('#b02a30' if e > 0 else '#2a5ab0', .4, .1), 0, .04); s.box((.05, 1.05, .72), (e * 10.79, 1.35, z), G_('#eaf4ff', .7)); lamp(s, e * 10.3, 1.3, z, .10, .7, 9); s.block(e * 11.2, z, .9, 1.0)
    for e in (-1, 1):
        for z in (0, 19, 37, 55, 73): tree(s, e * 8.2, z + (6 if e < 0 else 0), 5.2, .12, '#2f5a48', 70, .9, int(z), .16, size=.42, limbs=5); s.box((1.1, .10, 1.1), (e * 8.2, .16, z + (6 if e < 0 else 0)), M('#2c2620', .9, 0, 'dirt', tile=1))
    s.props['crate'] += [(-9.6, 24, 10), (9.9, 49, 30), (-23, 113, 0), (-22, 114, 40)]; s.props['barrel'] += [(9.4, 40, 0), (-9.8, 80, 0), (24, 115.5, 0), (-9.4, 147, 0)]; return s, hf


CITY = lambda X, Z: ((np.abs(X) < 10.9) & (Z > -9) & (Z < 152)) | ((np.abs(X) < 26) & (Z > 92.8) & (Z < 117.2))


# ── 지하철역 던전 ── 대합실(0~42) → 계단(42~54) → 승강장(54~112) → 무너진 터널(112~160) → 푸른 동굴(중심 z=196)
D1, D2 = -5.0, -8.0
def hsub(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); return np.clip((Z - 42) / 12, 0, 1) * D1 + np.clip((Z - 113) / 40, 0, 1) * (D2 - D1) + np.where(Z > 124, .18 * fbm2(X, Z, .12, 3, 5) * np.clip((Z - 124) / 10, 0, 1), 0)
def dsub(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); b = lambda x, z0, z1, c=0: np.minimum(np.minimum(x - np.abs(X - c), Z - z0), z1 - Z); return np.maximum.reduce([b(11.2, -4, 42.4), b(3.6, 41, 56), b(5.6, 54, 114), b(4.6, 112, 176), 25.5 - np.hypot(X, Z - 196)])


def subway():
    s = Level(); rs = np.random.RandomState(5); CR = M('#2a6ae8', .2, .1, 'plain', glow=.34); CV = M('#747c92', .85, 0, 'rock', tile=.35); CL = clips()
    # 대합실
    s.floor(-12, 12, -6, 43, TILEF, 0, 1.0, bump=0); s.box((25, .4, 50), (0, 4.5, 18), CONC2)
    for e in (-1, 1): s.box((.5, 4.6, 50), (e * 12, 2.2, 18), TILEW); s.box((.12, .5, 50), (e * 11.72, 2.6, 18), M('#2fb06a', .35, 0, 'plain'), 0, 0); s.block(e * 12, 18, .8, 52)
    s.box((25, 4.6, .5), (0, 2.2, -5.6), TILEW); s.block(0, -5.6, 25, .8)
    for e in (-1, 1): s.box((8.2, 4.8, .5), (e * 7.9, 2.2, 42.8), TILEW); s.block(e * 7.9, 42.8, 8.3, .8)
    for x in (-6, 6):
        for z in (4, 13, 22, 36): s.box((1.0, 4.4, 1.0), (x, 2.2, z), TILEW, 0, .06); s.box((1.08, .7, 1.08), (x, .35, z), M('#2fb06a', .4, 0, 'plain'), 0, .04); s.block(x, z, 1.1, 1.1)
    for z in np.arange(-2, 42, 5.5):
        for x in (-8.5, 0, 8.5):
            on = rs.rand() < .62; s.box((.34, .10, 2.6), (x, 4.26, z), G_('#e8f2ff', .85) if on else M('#6a6e78', .5), 0, .02); on and lamp(s, x, 3.9, z, .22, 1.3, 9)
    for x in np.arange(-7.4, 7.5, 1.85): s.box((.34, 1.05, 1.5), (x, .52, 29.5), STEELM, 0, .05); s.box((.18, .03, .5), (x, 1.07, 29.5), G_('#3affa0' if rs.rand() < .5 else '#ff3a3a', .9)); s.block(x, 29.5, .4, 1.6, 0, True)
    for e in (-1, 1): s.box((3.6, 1.05, .16), (e * 9.6, .52, 29.5), GLASS, 0, 0); s.block(e * 9.6, 29.5, 3.6, .3, 0, True)
    sign(s, '타는 곳', (0, 3.72, 41.6), 180, .52, '#ffd24a', glow=.9, light=(11, .6)); sign(s, '달맞이', (-11.6, 2.62, 10), 90, .62, '#f4f8ff', '#1c5a3a', glow=.7); sign(s, '달맞이', (11.6, 2.62, 22), -90, .62, '#f4f8ff', '#1c5a3a', glow=.7); sign(s, '나가는 곳', (0, 3.72, 1.2), 0, .46, '#ffd24a', glow=.8)
    for e, z, c in ((-1, 18, '#ffcf90'), (1, 10, '#b8e0ff'), (-1, 34, '#ffb0d0'), (1, 35, '#c8ffd8')): s.box((.10, 1.7, 2.6), (e * 11.68, 1.85, z), G_(c, .42), 0, 0); lamp(s, e * 10.6, 1.8, z, .14, .7, 9)
    for x, z, c in ((10.4, 3.5, '#b02a30'), (10.4, 5.0, '#2a5ab0'), (-10.4, 26, '#2a5ab0')): s.box((1.0, 1.9, .95), (x, .95, z), M(c, .4, .1), 0, .04); s.box((.05, 1.0, .7), (x - (.52 if x > 0 else -.52), 1.25, z), G_('#eaf4ff', .7)); s.block(x, z, 1.1, 1.1)
    for x, z in ((-3, 8), (4, 17), (-9, 20)): s.box((2.6, .10, .5), (x, .46, z), M('#7a5a3a', .6, 0, 'planks', tile=1), 90 * (x > 0), .02); [s.box((.10, .45, .4), (x + (q if x < 0 else 0), .22, z + (0 if x < 0 else q)), STEELM) for q in (-1, 1)]; s.block(x, z, 2.7 if x < 0 else .7, .7 if x < 0 else 2.7, 0, True)
    for x, z, r in ((8.5, 14.5, 1.6), (-8.8, 38, 1.5), (3.4, 24.5, 1.0)): s.rubble(x, z, r, 14, 0, .8)
    for x, z, h in ((8.9, 15.6, 1.8), (-9.6, 37.2, 1.6)): crystal(s, x, z, h, 0, CR, 6, int(z)); lamp(s, x, .8, z, .14, 1.4, 6)
    # 계단
    n = 24
    for i in range(n): s.box((7.4, .26 + .3, .52), (0, D1 * (i + 1) / n - .28 + .02, 42.25 + i * .5), TILEF, 0, .01)
    for e in (-1, 1): s.box((.5, 11, 14), (e * 4.0, -1.5, 48.8), TILEW); s.block(e * 4.0, 48.8, .7, 14.5); v, f, u = tube([(e * 3.5, 1.0, 42.4), (e * 3.5, D1 + 1.0, 54.4)], .035, 7); s.add(v, f, STEELM, u); [s.box((.05, 1.0, .05), (e * 3.5, D1 * q / 6 + .5, 42.4 + 2 * q), STEELM) for q in range(7)]
    s.box((8, .4, 16), (0, .4, 50), CONC2, 0, 0, tilt=rx(22)); [lamp(s, 0, D1 * q + 2.6, 42 + 12 * q, .16, 1.0, 9) for q in (.3, .8)]
    # 승강장: 양쪽에 선로
    s.floor(-6, 6, 53.5, 114.5, TILEF, D1, 1.0, bump=0); s.box((25, .4, 62), (0, D1 + 4.6, 84), CONC2)
    for e in (-1, 1):
        s.box((.42, .06, 60), (e * 5.0, D1 + .02, 84), M('#e8c03a', .6, 0, 'plain'), 0, 0); s.box((.3, 1.4, 61), (e * 6.05, D1 - .7, 84), CONC); s.box((7, .2, 61), (e * 9.4, D1 - 1.4, 84), M('#2c2a2c', .95, 0, 'dirt', tile=.5)); [s.box((.10, .16, 61), (e * (8.6 + q), D1 - 1.18, 84), STEELM) for q in (-.72, .72)]; [s.box((2.3, .10, .24), (e * 8.6, D1 - 1.27, z), DWOOD) for z in np.arange(55, 114, 1.1)]; s.box((.5, 7, 61), (e * 12.2, D1 + 1.4, 84), TILEW); s.block(e * 9.2, 84, 6.6, 61)
        for z in np.arange(60, 112, 9): s.box((.9, 4.5, .9), (e * 3.4, D1 + 2.2, z), TILEW, 0, .06); s.box((.98, .6, .98), (e * 3.4, D1 + .3, z), M('#2fb06a', .4, 0, 'plain'), 0, .04); s.block(e * 3.4, z, 1.0, 1.0)
        for z in np.arange(57, 112, 6): on = rs.rand() < .55; s.box((.34, .10, 2.8), (e * 4.6, D1 + 4.36, z), G_('#e8f2ff', .85) if on else M('#6a6e78', .5), 0, .02); on and lamp(s, e * 4.6, D1 + 4.0, z, .22, 1.35, 9)
    # 멈춰 선 전동차
    for z0 in (58, 78.5): s.box((3.0, 2.7, 19.6), (8.6, D1 + .75, z0 + 9.8), M('#a8acb4', .3, .7, 'metal', tile=.6), 0, .16); s.box((.05, .34, 19.6), (7.07, D1 + .15, z0 + 9.8), M('#2fb06a', .4, 0, 'plain')); [s.box((.06, .95, 1.5), (7.06, D1 + 1.25, z0 + 1.6 + 3.3 * q), G_('#fff2d0', .6) if rs.rand() < .7 else GLASS) for q in range(6)]; [s.box((.06, 2.0, 1.25), (7.05, D1 + .85, z0 + 3.2 + 3.3 * q), GLASS) for q in range(5)]; [lamp(s, 6.3, D1 + 1.4, z0 + q, .16, .8, 11) for q in (4, 10, 16)]
    sign(s, '달맞이', (-11.9, D1 + 2.2, 72), 90, .8, '#f4f8ff', '#1c5a3a', glow=.7, light=(10, .8)); sign(s, '달맞이', (-11.9, D1 + 2.2, 98), 90, .8, '#f4f8ff', '#1c5a3a', glow=.7, light=(10, .8))
    for z in (67, 92): s.box((1.1, .10, 3.2), (0, D1 + .46, z), M('#7a5a3a', .6, 0, 'planks', tile=1), 0, .02); [s.box((.8, .45, .10), (0, D1 + .22, z + q), STEELM) for q in (-1.3, 1.3)]; s.block(0, z, 1.2, 3.3, 0, True)
    for x, z, r in ((-2.6, 80, 1.3), (3.0, 104, 1.5), (-3.4, 108, 1.4)): s.rubble(x, z, r, 14, D1, .8)
    for x, z, h in ((2.6, 105.4, 2.2), (-4.3, 109.5, 2.6), (-3.4, 81, 1.6), (4.6, 70.6, 1.4)): crystal(s, x, z, h, D1, CR, 7, int(z)); lamp(s, x, D1 + .9, z, .16, 1.6, 6)
    # 터널과 동굴
    e_ = dsub; terrain(s, -32, 32, 112, 226, lambda X, Z: hsub(X, Z) + np.clip(-dsub(X, Z), 0, 6) ** 1.6 * .9, CV, 1.15, None)
    for k in range(12):                                                                              # 터널 천장: 콘크리트에서 바위로
        z = 114 + k * 4.4; t = k / 11; p = [(5.6 * cos(a) * (1 + .10 * rs.normal() * t), float(hsub(0, z)) + 1.0 + 4.0 * sin(a) + t * .5 * rs.normal(), z) for a in np.linspace(-.25, pi + .25, 17)]
        if k: v = np.array([*q0, *p]); f = grid(2, 17); sheet(s, v, f, CONC2 if t < .4 else CV, [(a[0] + a[1], a[2]) for a in v], .1)
        q0 = p
        if t < .5: v, f, u = tube(p, .16, 6, False); s.add(v, f, STEELM, u)
    [s.box((.10, .16, 34), (q, float(hsub(0, 128)) + .16, 128), STEELM, 0, 0, tilt=rx(np.degrees(np.arctan2(D1 - D2, 40)))) for q in (-.72, .72)]
    m, w = 13, 49; v = []
    for i in range(m):
        b = i / (m - 1) * 1.5
        for j in range(w): a = 2 * pi * j / (w - 1); r = 28.5 * cos(b) * (1 + .05 * sin(a * 7 + b * 4)); y = D2 - 1 + 16.5 * sin(b) + .9 * sin(a * 9 + b * 6); v.append((sin(a) * r, y, 196 + cos(a) * r))
    v = np.array(v); f = grid(m, w); keep = ~((v[f][:, :, 2].mean(1) < 172.5) & (np.abs(v[f][:, :, 0].mean(1)) < 6.2) & (v[f][:, :, 1].mean(1) < D2 + 5.2)); sheet(s, v, f[keep], CV, [(a[0] + a[1] * .5, a[2] + a[1] * .5) for a in v], .1)
    for x, z, h in ((-20, 184, 5.5), (21, 190, 6.5), (-22, 204, 7.5), (17, 212, 5.0), (-10, 218.5, 5.5), (8, 219, 4.4), (20.5, 203, 3.4), (-14, 176.5, 3.6), (13.5, 177, 3.0), (-4.0, 140, 2.0), (4.0, 150, 2.4), (-4.2, 160, 2.8)): y = float(hsub(x, z)); crystal(s, x, z, h, y, CR, 9, int(z)); lamp(s, x, y + 1.2, z, .22 + .05 * h, 1.2 + .28 * h, 6)
    for x, z in ((0, 196), (-13, 186), (13, 186), (-13, 206), (13, 206)): lamp(s, x, D2 + 8.5, z, .10, 5.2, 6)                    # 천장 이끼의 푸른빛
    for z in (120, 132, 144, 156, 168): lamp(s, 0, float(hsub(0, z)) + 3.6, z, .10, 1.7, 6 if z > 140 else 9)
    for i in range(26): a = rs.uniform(0, 2 * pi); r = rs.uniform(9, 26); x, z = sin(a) * r, 196 + cos(a) * r; L = rs.uniform(1.4, 4.2); y = D2 + 15.2 * np.sqrt(max(.05, 1 - (r / 29) ** 2)); v, f, u = tube([(x, y + 1, z), (x, y - L, z)], [.55 * L / 3, .02], 7); s.add(v, f, CV, u, crease=60)
    for x, z, r in ((-17.5, 194, 1.6), (15.8, 184, 1.4), (19, 214, 1.8), (-7, 175, 1.1)): rockpile(s, x, z, r, float(hsub(x, z)), CV, int(z), 2)
    rib(s, 9, 214, 20, 2.6, 4.6, .20, BONE, 3, y=D2); rib(s, 10.6, 211, 20, 2.4, 4.0, .18, BONE, 4, y=D2); skull(s, -13.5, 211, 130, .55, D2)
    for n_, x, z, y, q in (('soldier', -5, 4.5, 40, 'die'), ('elite', 2.4, 62, 200, 'slain')): pass
    s.props['crate'] += [(9.6, 25, 10), (-9.8, 12.5, 30), (4.4, 88, 0)]; s.props['barrel'] += [(-10.2, 31.5, 0), (-4.7, 62, 0), (4.7, 99, 0)]; return s, hsub


# ── 망자의 납골당 ── 갱도(0~40) → 쇠문(44) → 관이 늘어선 큰 방(46~116), 맨 끝에 이름이 새겨진 검은 비석
def dcry(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); b = lambda x, z0, z1: np.minimum(np.minimum(x - np.abs(X), Z - z0), z1 - Z); wv = 1.2 * np.sin(Z * .16); return np.maximum.reduce([np.minimum(np.minimum(3.4 - np.abs(X - wv * np.clip((40 - Z) / 12, 0, 1)), Z + 4), 47 - Z), b(3.4, 38, 49), b(19, 47.5, 114)])


def coffin(s, x, z, yaw, col, k=1.0, open_=False, stand=False, y=0):
    """여섯 모난 관. stand 면 벽에 기대 세운다"""
    P = [(-.28, -1.0), (-.42, .42), (-.24, 1.0), (.24, 1.0), (.42, .42), (.28, -1.0)]; T = ry(yaw) @ (rx(-82) if stand else np.eye(3)); at = (x, y + (1.08 * k if stand else 0), z)
    def slab(q, y0, y1, m, off=V(0, 0, 0), R_=np.eye(3)): n = 6; a = np.array([(u * q * k, y0 * k, w * q * k) for u, w in P]); b = np.array([(u * q * k * .97, y1 * k, w * q * k * .97) for u, w in P]); v = np.vstack([a, b, [(0, y0 * k, 0)], [(0, y1 * k, 0)]]); f = [t for i in range(n) for t in ((i, i + n, (i + 1) % n), ((i + 1) % n, i + n, (i + 1) % n + n))] + [(12, i, (i + 1) % n) for i in range(n)] + [(13, (i + 1) % n + n, i + n) for i in range(n)]; f = np.array(f); c = v[f[0]]; f = f if np.cross(c[1] - c[0], c[2] - c[0]) @ (c.mean(0) * V(1, 0, 1)) > 0 else f[:, ::-1]; s.m.add(move(v @ R_.T + off * k, T, at), f, m, None, crease=20)
    m = M(col, .7, 0, 'rock', tile=.8); slab(1.0, 0, .46, m); slab(1.08, .46, .56, m, *((V(.34, -.02, .1), rz(-16)) if open_ else (V(0, 0, 0), np.eye(3)))); slab(.62, .56, .60, M('#1a1418', .5, 0, 'rock', tile=1), *((V(.34, -.02, .1), rz(-16)) if open_ else (V(0, 0, 0), np.eye(3))))


def candles(s, x, z, y=0, n=6, seed=0, lit=1.0):
    r = np.random.RandomState(seed + 7)
    for i in range(n): a, q = r.uniform(0, 2 * pi), r.uniform(.05, .42); h = r.uniform(.10, .34); v, f, u = lathe([(.045, 0), (.038, h), (.020, h - .008), (.001, h - .012)], 9); s.add(v, f, M('#b8a68a', .6, 0, 'plain', tile=2), u, (x + sin(a) * q, y, z + cos(a) * q), crease=40); i % 2 == 0 and s.fire(x + sin(a) * q, y + h + .02, z + cos(a) * q, .10, .9 * lit)


def crypt():
    s = Level(); rs = np.random.RandomState(8); CL = clips(); CV = M('#3c3a40', .9, 0, 'rock', tile=.35); ST = M('#6a6670', .62, 0, 'ashlar', tile=.24); ST2 = M('#47444d', .75, 0, 'ashlar', tile=.24); FL = M('#55525c', .26, 0, 'ashlar', tile=.22); BR = M('#3a3c44', .36, 1, 'metal', tile=1); BST = M('#121116', .14, .1, 'rock', tile=.5); RD = M('#5a1218', .9, 0, 'plain', tile=1); STAT = M('#8a8690', .75, 0, 'rock', tile=1.2)
    hf = lambda X, Z: np.where(np.asarray(Z) < 40, .10 * fbm2(X, Z, .15, 3, 5), 0)
    terrain(s, -12, 12, -10, 45, lambda X, Z: .10 * fbm2(X, Z, .15, 3, 5) + np.clip(-dcry(X, Z), 0, 5) ** 1.5 * 1.1, CV, .9); wv = lambda z: 1.2 * np.sin(z * .16) * np.clip((40 - z) / 12, 0, 1)
    for k in range(13):
        z = -8 + k * 4.1; c = wv(z); p = [(c + 5.0 * cos(a) * (1 + .09 * rs.normal()), .8 + 3.7 * sin(a) + .35 * rs.normal(), z) for a in np.linspace(-.3, pi + .3, 17)]
        if k: v = np.array([*q0, *p]); f = grid(2, 17); sheet(s, v, f, CV, [(a[0] + a[1], a[2]) for a in v], .1)
        q0 = p
    for i, z in enumerate((3, 11, 19, 27, 35)): e = 1 if i % 2 else -1; candles(s, wv(z) + e * 2.7, z, .05, 7, i, 1.5); skull(s, wv(z) + e * 2.2, z + .7, e * -90 + 20, .16, .05)
    for i in range(16): z = rs.uniform(0, 40); e = rs.choice([-1, 1]); skull(s, wv(z) + e * rs.uniform(1.6, 3.0), z, rs.uniform(0, 360), .13, .04)
    [s.box((14, 22, 2.4), (e * 10.6, 11, 44.5), ST2) for e in (-1, 1)]; s.box((8, 12, 2.4), (0, 11.4, 44.5), ST2); [s.block(e * 12.0, 44.5, 17.0, 3.0) for e in (-1, 1)]
    for e in (-1, 1): s.box((3.4, 5.2, .30), (e * 4.6, 2.6, 46.9), BR, e * -76, .05); [s.box((3.2, .22, .40), (e * 4.6, y, 46.9), M('#6a4636', .5, .7, 'metal', tile=1), e * -76, .03) for y in (.8, 2.6, 4.4)]
    s.floor(-22, 22, 45.6, 120, FL, 0, 1.0, bump=.004); s.box((4.2, .016, 64), (0, .010, 80), RD)                          # 바랜 붉은 깔개
    for e in (-1, 1): s.box((2.0, 26, 78), (e * 21.6, 13, 84), ST2); s.block(e * 21.6, 84, 3, 80)
    s.box((46, 26, 2), (0, 13, 118.6), ST2); s.block(0, 117.0, 46, 4.4); s.box((46, .8, 80), (0, 26, 84), CV)
    for z in np.arange(50, 118, 11):
        v, f, u = tube([(20.4 * cos(a), 15 + 9.6 * sin(a) ** .8, z) for a in np.linspace(0, pi, 25)], .62, 6, False, flat=(1, 1.4)); s.add(v, f, ST, u)
    for e in (-1, 1):
        for i, z in enumerate((55.5, 66.5, 77.5, 88.5, 99.5, 110.5)):
            column(s, e * 17.6, z, 15, 1.05, ST, BR, block=False); s.block(e * 17.6, z, 2.3, 2.3); candles(s, e * 16.1, z, 0, 9, i + 20 * (e > 0), 1.7)
        for i, z in enumerate((61, 72, 83, 94, 105)):                                                  # 벽감마다 세운 관, 앞에는 눕힌 관
            s.box((1.0, 4.6, 3.6), (e * 20.3, 2.5, z), M('#26242a', .8, 0, 'ashlar', tile=.3)); [coffin(s, e * 19.5, z + q, -90 * e, '#5c5864', 1.35, stand=True) for q in (-1.1, 1.1)]; coffin(s, e * 14.2, z, 90 + rs.uniform(-7, 7), '#6a6672', 1.35, open_=(i + (e > 0)) % 3 == 0); s.block(e * 14.2, z, 3.0, 1.4, 0, True); skull(s, e * 12.4, z + .9, rs.uniform(0, 360), .15, 0)
            v, f, u = tube([(e * 13.6, 24, z), (e * 13.7, 17, z + .1), (e * 13.6, 11.4, z)], .05, 5); s.add(v, f, BR, u)
            for a in range(5): v, f, u = tube([(e * 13.6 + .8 * cos(a * 1.257), 11.0, z + .8 * sin(a * 1.257)), (e * 13.6, 11.5, z)], .035, 5); s.add(v, f, BR, u)
            lamp(s, e * 13.6, 10.4, z, .24, 6.5, 0)
    for z in (54, 66, 78, 90, 102):                                                                 # 한가운데 매달린 쇠 등불
        v, f, u = tube([(0, 25.6, z), (0, 9.6, z)], .05, 5); s.add(v, f, BR, u); v, f, u = tube([(sin(a) * 1.7, 9.4, z + cos(a) * 1.7) for a in np.linspace(0, 2 * pi, 25)], .08, 6, False); s.add(v, f, BR, u)
        for i in range(6): a = pi / 3 * i; s.fire(sin(a) * 1.7, 9.62, z + cos(a) * 1.7, .16, .6); v, f, u = tube([(0, 10.3, z), (sin(a) * 1.7, 9.4, z + cos(a) * 1.7)], .03, 4); s.add(v, f, BR, u)
        lamp(s, 0, 8.6, z, .05, 7.5, 0)
    # 검은 비석: 글씨가 붉게 타고 있다
    for i in range(4): s.box((13 - i * 1.5, .32, 5 - i * .7), (0, .16 + i * .32, 114.4 + i * .3), ST, 0, .05)
    c = V(0, 1.28, 116.0); P = [(-3.6, 0), (-3.7, 9.0), (-3.0, 11.4), (-1.6, 12.8), (.4, 13.2), (2.2, 12.4), (3.3, 10.6), (3.6, 8.2), (3.5, 0)]; n = len(P); fr = np.array([(x, y, -.62) for x, y in P]); bk = np.array([(x * 1.04, y * 1.01, .62) for x, y in P]); v = np.vstack([fr, bk, [(0, 5.5, -.66)]]) + c; f = np.array([(2 * n, (i + 1) % n, i) for i in range(n)] + [t for i in range(n) for t in ((i, (i + 1) % n, i + n), ((i + 1) % n, (i + 1) % n + n, i + n))]); a = v[f[0]]; f[:n] = f[:n] if np.cross(a[1] - a[0], a[2] - a[0])[2] < 0 else f[:n, ::-1]; s.m.add(v, f, BST, None, crease=20); s.block(0, 115.4, 10, 3.4)
    r2 = np.random.RandomState(2)                                                                       # 읽을 수 없는 옛 글씨: 짧은 획들
    for row in range(17):
        x = -2.9
        while x < 2.7:
            w = r2.uniform(.18, .34); y0 = 1.0 + row * .62; m_ = G_('#ff3a2a', .95 if r2.rand() < .8 else .35)
            for q in range(r2.randint(2, 5)): u0, w0 = r2.uniform(0, w), r2.uniform(0, .36); h_ = r2.rand() < .5; s.m.add(np.array([(x + u0, y0 + w0, -.70), (x + u0 + (.03 if h_ else r2.uniform(.08, .2)), y0 + w0, -.70), (x + u0 + (.03 if h_ else r2.uniform(.08, .2)), y0 + w0 + (r2.uniform(.10, .24) if h_ else .03), -.70), (x + u0, y0 + w0 + (r2.uniform(.10, .24) if h_ else .03), -.70)]) + c, np.array([(0, 2, 1), (0, 3, 2)]), m_, None)
            x += w + .16
    s.fire(0, 7, 113.4, .5, 5.0); s.fires[-1] = (*s.fires[-1][:3], .01, 5.5, 0, 2); [candles(s, x, 112.6, 0, 14, int(x * 3) + 90, 1.6) for x in (-6.5, -4.6, 4.6, 6.5)]
    for x, z, y in ((-4.2, 111.4, 20), (4.2, 111.4, -20), (-7.6, 109.5, 35), (7.6, 109.5, -35)): frozen(s, 'soldier', CL['sit'] if False else CL['stand'], (x, 0, z), float(y), 1.0, 1500, STAT, 0); s.block(x, z, .8, .8, 0, True)                  # 비석을 지키는 돌이 된 병사
    for x, z, r in ((-16.5, 50, 1.0), (15.8, 112, 1.1), (9.5, 50.5, .8)): s.rubble(x, z, r, 10, 0, .6)
    s.props['barrel'] += [(2.8, 12, 0)]; return s, hf


if __name__ == '__main__':
    n, out = sys.argv[1:3]; os.makedirs(os.path.dirname(out), exist_ok=True); q = int(os.environ.get('RAYS', 0))
    if n == 'city': s, hf = city(); bake(s, out, (-28, 28, -10, 154), CITY, (.42, .66, .62), (1.2, 1.5, 2.6), hf, eyes_y=(.7, 1.9, 4.0), extra_eyes=[(x, y, z) for x in (-6, 0, 6) for y in (6, 12) for z in (-8, 20, 60, 105, 140)], sky=SK2 + '/seoul.npy', skyk=1.1, rays=q or 110, chunk=16, xs=(-9, 9), cut=2.6)
    if n == 'subway': s, hf = subway(); bake(s, out, (-30, 30, -6, 226), lambda X, Z: dsub(X, Z) > 0, (0, 1, .1), (0, 0, 0), hf, eyes_y=(.7, 1.9, 3.4), extra_eyes=[(x, D2 + y, z) for x in (-12, 0, 12) for y in (6, 9) for z in (186, 196, 208)], sky=SK2 + '/dark.npy', skyk=.6, rays=q or 110, chunk=16, xs=(-9, 9), cut=2.4)
    if n == 'crypt': s, hf = crypt(); bake(s, out, (-22, 22, -6, 118), lambda X, Z: dcry(X, Z) > 0, (0, 1, .1), (0, 0, 0), hf, eyes_y=(.7, 1.9, 3.6), extra_eyes=[(x, y, z) for x in (-10, 0, 10) for y in (6, 12, 18) for z in (52, 70, 90, 105)], sky=SK2 + '/dark.npy', skyk=.7, rays=q or 120, chunk=16, xs=(-9, 9), cut=2.4)
