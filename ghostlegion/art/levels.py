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


# ── 4장: 버려진 지하 주차장(0~58) → 내리막(58~84) → 헌터 짐이 산처럼 쌓인 구덩이(중심 z=112) ──
DY = -7.0
def hdump(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); return np.clip((Z - 58) / 24, 0, 1) * DY + np.where(Z > 84, .16 * fbm2(X, Z, .12, 3, 9) * np.clip((Z - 84) / 8, 0, 1), 0)
def ddump(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); b = lambda x, z0, z1: np.minimum(np.minimum(x - np.abs(X), Z - z0), z1 - Z); return np.maximum.reduce([b(15.4, -4, 58.6), b(4.6, 56, 94), 23.5 - np.hypot(X, Z - 112)])


def bag(s, x, y, z, yaw, col, k=1.0, tilt=0):
    """짐꾼의 배낭"""
    T = ry(yaw) @ rx(tilt); at = (x, y, z); m = M(col, .92, 0, 'cloth', tile=3); q = lambda sz, p, mm, b=.05: s.m.add(*(lambda g: (move(g[0], T, at), g[1]))(box(tuple(v * k for v in sz), tuple(v * k for v in p), b * k)), mm, None, crease=30); q((.42, .56, .26), (0, .28, 0), m, .08); q((.30, .20, .10), (0, .20, .16), m, .04); v, f, u = tube([(-.24 * k, .62 * k, 0), (.24 * k, .62 * k, 0)], .085 * k, 9); s.m.add(move(v, T, at), f, M('#6a5a42', .95, 0, 'cloth', tile=3), u); return s


def pile(s, x, z, r, h, n, y=0, seed=0):
    """배낭과 부서진 갑옷, 뼈가 쌓인 산"""
    rs = np.random.RandomState(seed); C = ['#4c4e3c', '#5a4632', '#3a4250', '#6a5a44', '#4a3438', '#3c4a40', '#5c5c60']; v = np.array([(x + sin(a) * r * q * 1.0, y - .25 + h * .86 * max(0, 1 - q) ** .85, z + cos(a) * r * q * 1.0) for q in np.linspace(0, 1.05, 7) for a in np.linspace(0, 2 * pi, 25)]); g = grid(7, 25); g = g if np.cross(v[g[60][1]] - v[g[60][0]], v[g[60][2]] - v[g[60][0]])[1] > 0 else g[:, ::-1]; s.m.add(v, g, M('#2e2a26', .95, 0, 'dirt', tile=.6), v[:, [0, 2]], smooth=True); s.block(x, z, r * 1.5, r * 1.5)
    for i in range(n):
        a, q = rs.uniform(0, 2 * pi), r * rs.uniform(.05, 1.05) ** .7; t = 1 - q / (r * 1.1); yy = y + h * max(0, t) ** .85 * rs.uniform(.80, 1.02); X, Z = x + sin(a) * q, z + cos(a) * q; c = i % 9
        if c < 6: bag(s, X, yy, Z, rs.uniform(0, 360), C[rs.randint(len(C))], rs.uniform(1.0, 1.55), rs.uniform(-60, 40))
        elif c == 6: skull(s, X, Z, rs.uniform(0, 360), .10, yy + .1)
        elif c == 7: v, f, u = lathe([(.12, 0), (.15, .08), (.13, .18), (.06, .24), (.001, .25)], 14); s.add(move(v, rx(rs.uniform(0, 70)) @ rz(rs.uniform(-40, 40))), f, M('#5a5e68', .4, 1, 'metal', tile=2), u, (X, yy + .1, Z), rs.uniform(0, 360))
        else: v, f, u = tube([(0, 0, 0), (rs.uniform(-.2, .2), rs.uniform(.6, 1.1), rs.uniform(-.3, .3))], .022, 5); s.add(v, f, STEELM, u, (X, yy, Z))
    return s


def dump():
    s = Level(); rs = np.random.RandomState(4); CL = clips(); CO = M('#6a6c72', .8, 0, 'plain', tile=.4); CO2 = M('#46484f', .85, 0, 'plain', tile=.4); FL = M('#4a4c52', .30, 0, 'dirt', tile=.4); YE = M('#c8a02a', .6, 0, 'plain', tile=1); DI = M('#5a5048', .92, 0, 'dirt', tile=.35)
    s.floor(-16.5, 16.5, -6, 59, FL, 0, 1.0, bump=.006); s.box((34, .5, 66), (0, 3.75, 26), CO2)
    for e in (-1, 1): s.box((.6, 4.2, 66), (e * 16.4, 1.8, 26), CO); s.block(e * 16.4, 26, 1.0, 66); s.box((.10, .8, 64), (e * 16.05, 1.1, 26), M('#8a2a22', .6, 0, 'plain'), 0, 0)
    s.box((34, 4.2, .6), (0, 1.8, -5.6), CO); s.block(0, -5.6, 34, 1); [s.box((11.6, 4.2, .6), (e * 10.4, 1.8, 59.2), CO) for e in (-1, 1)]; [s.block(e * 10.4, 59.2, 11.8, 1.0) for e in (-1, 1)]
    for z in np.arange(2, 58, 8):
        for x in (-10.5, -3.6, 3.6, 10.5): s.box((.85, 3.8, .85), (x, 1.9, z), CO, 0, .05); s.box((.89, .9, .89), (x, .75, z), YE if (int(z) + int(x)) % 3 else M('#22242a', .6), 0, .03); s.block(x, z, .95, .95)
        for x in (-14.4, -7.0, 7.0, 14.4): s.box((.10, .014, 4.6), (x, .012, z + 4), M('#b8bac0', .6), 0, 0)
        for x in (-7, 0, 7):
            on = rs.rand() < .55; s.box((.24, .08, 2.2), (x, 3.42, z + 4), G_('#dfe8ff', .9) if on else M('#5a5e68', .5), 0, .02); on and lamp(s, x, 3.0, z + 4, .20, 3.4, 9)
    for z in np.arange(0, 58, 14): v, f, u = tube([(-13, 3.35, z), (13, 3.35, z + 1.2)], .11, 7); s.add(v, f, M('#7a3a2a', .6, .4, 'metal', tile=2), u)
    for k, (x, z, y, c) in enumerate(((-12.6, 8, 90, '#5a5e6a'), (12.6, 14, -88, '#3a2a2a'), (-12.4, 30, 94, '#8a8c90'), (12.8, 38, -92, '#2a3a4a'), (-6.8, 46, 176, '#6a5a3a'), (12.6, 52, -86, '#54565c'))): car(s, x, z, y, c, None, 0, k == 3)
    for x, z, r in ((-13, 20, 1.4), (6.8, 28, 1.1), (13, 46, 1.2), (-6.4, 14, .9)): s.rubble(x, z, r, 12, 0, .6)
    [bag(s, x, 0, z, y, c, 1.0, t) for x, z, y, c, t in ((-5.2, 24, 30, '#4c4e3c', 0), (5.0, 41, 200, '#5a4632', -80), (-1.8, 52, 80, '#3a4250', 0), (2.4, 55, 10, '#6a5a44', -70), (.4, 57, 120, '#4a3438', 0))]; sign(s, '출입 금지', (0, 3.0, 57.6), 180, .55, '#ff4a3a', glow=.9, light=(2, 1.0))
    # 내리막
    terrain(s, -30, 30, 57, 140, lambda X, Z: hdump(X, Z) + np.clip(-ddump(X, Z), 0, 6) ** 1.6 * 1.1, DI, 1.15); q0 = None
    for k in range(9):
        z = 58 + k * 4.2; p = [(6.2 * cos(a) * (1 + .09 * rs.normal()), float(hdump(0, z)) + .6 + 4.0 * sin(a) + .3 * rs.normal(), z) for a in np.linspace(-.25, pi + .25, 17)]
        if q0 is not None: v = np.array([*q0, *p]); sheet(s, v, grid(2, 17), CO2 if k < 4 else DI, [(a[0] + a[1], a[2]) for a in v], .1)
        q0 = p
    for i, z in enumerate((64, 72, 80)): bag(s, (-1) ** i * 3.6, float(hdump(0, z)) + .05, z, 40 * i, '#4c4e3c'); lamp(s, (-1) ** i * -2.6, float(hdump(0, z)) + 2.6, z, .16, 1.4, 0)
    # 구덩이: 천장에 달빛이 새는 구멍
    m, w = 12, 49; v = []
    for i in range(m):
        b = i / (m - 1) * 1.30
        for j in range(w): a = 2 * pi * j / (w - 1); r = 26.5 * cos(b) * (1 + .05 * sin(a * 7 + b * 4)); v.append((sin(a) * r, DY - 1 + 17 * sin(b) + .8 * sin(a * 9 + b * 6), 112 + cos(a) * r))
    v = np.array(v); f = grid(m, w); keep = ~((v[f][:, :, 2].mean(1) < 91) & (np.abs(v[f][:, :, 0].mean(1)) < 6.6) & (v[f][:, :, 1].mean(1) < DY + 5.0)); sheet(s, v, f[keep], DI, [(a[0] + a[1] * .5, a[2] + a[1] * .5) for a in v], .1)
    lamp(s, 0, DY + 7.5, 112, .05, 34, 1); [lamp(s, x, DY + 6, z, .05, 18.0, 1) for x, z in ((-12, 104), (12, 104), (-12, 122), (12, 122))]
    for i, (x, z, r, h) in enumerate(((-17.5, 106, 4.2, 3.6), (17.8, 109, 4.0, 3.2), (-14.5, 125, 4.6, 4.2), (13.5, 127, 4.4, 3.8), (0, 132.5, 5.2, 5.0), (-19, 116, 3.0, 2.4), (19.2, 119, 3.0, 2.2))): pile(s, x, z, r, h, 92 if r > 4 else 48, float(hdump(x, z)), i)
    for i in range(37):                                                                               # 서른일곱 개의 이름표
        a = 2 * pi * i / 37; r = 13.2 + (i % 3) * .5; x, z = sin(a) * r, 112 + cos(a) * r
        if abs(x) < 3.2 and z < 112: continue
        y = float(hdump(x, z)); v, f, u = tube([(0, 0, 0), (.02, .8, .02)], .022, 5); s.add(v, f, DWOOD, u, (x, y, z)); s.box((.30, .16, .02), (x, y + .74, z), M('#d8ccb0', .7, 0, 'plain'), np.degrees(a) + 180 + rs.uniform(-14, 14), 0)
    s.props['crate'] += [(-9, 40, 20), (9, 22, 70)]; s.props['barrel'] += [(14.6, 28, 0), (-14.4, 40, 0)]; return s, hdump


def ring_(s, c, r, w, m, n=48, z=0.0, front=-1):
    """벽에 붙은 둥근 테 (앞은 -z)"""
    v = [(c[0] + sin(a) * q, c[1] + cos(a) * q, c[2] + front * d) for q, d in ((r - w, z), (r - w * .5, z + w * .45), (r, z)) for a in np.linspace(0, 2 * pi, n + 1)]; v = np.array(v); f = grid(3, n + 1); f = f if np.cross(v[f[0][1]] - v[f[0][0]], v[f[0][2]] - v[f[0][0]])[2] * front > 0 else f[:, ::-1]; s.m.add(v, f, m, None, crease=60)


# ── 5장: 길드 본부 ── 로비(0~34) → 유리 사무실 복도(34~66) → 지하 사육장(66~104) → 투기장(중심 z=126)
def dguild(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); b = lambda x, z0, z1: np.minimum(np.minimum(x - np.abs(X), Z - z0), z1 - Z); return np.maximum.reduce([b(12.4, -4, 34.4), b(3.6, 32, 68), b(9.4, 66, 104.4), b(3.4, 102, 112), 17.5 - np.hypot(X, Z - 126)])


def bars(s, x, z, w, h, yaw, n=9, y=0):
    st = M('#3a3c44', .4, 1, 'metal', tile=2); T = ry(yaw)
    for i in range(n): p = T @ V(-w / 2 + w * i / (n - 1), 0, 0); v, f, u = tube([(p[0], y, p[2]), (p[0], y + h, p[2])], .035, 5); s.add(v, f, st, u, (x, 0, z))
    for q in (.1, h * .5, h): s.box((w, .09, .09), (x, y + q, z), st, yaw, .02)
    return s


def guild():
    s = Level(); rs = np.random.RandomState(6); MB = M('#17171c', .10, 0, 'rock', tile=.18); MW = M('#8e8a86', .28, 0, 'ashlar', tile=.22); DK = M('#26262e', .45, 0, 'plain', tile=.4); GO = M('#b98a3a', .26, 1, 'metal', tile=1); CO = M('#5a5c64', .8, 0, 'plain', tile=.4); RDL = '#ff3a2a'; SA = M('#8a7450', .95, 0, 'dirt', tile=.35); GL = M('#16222e', .06, .1, 'plain', tile=1)
    # 로비
    s.floor(-13, 13, -6, 35, MB, 0, 1.0, bump=0); s.box((27, .5, 42), (0, 9.2, 14), DK); s.box((2.6, .016, 34), (0, .010, 14), M('#5a1218', .85, 0, 'plain'))
    for e in (-1, 1):
        s.box((.6, 9.4, 42), (e * 13.0, 4.5, 14), MW); s.block(e * 13.0, 14, 1.2, 42); s.box((.7, .4, 42), (e * 12.9, .2, 14), GO, 0, .03)
        for z in (2, 10, 18, 26): s.box((.9, 9.0, .9), (e * 9.6, 4.5, z), MB, 0, .08); s.box((1.0, .22, 1.0), (e * 9.6, .11, z), GO, 0, .04); s.box((.14, 5.2, .14), (e * 9.08, 4.4, z), G_('#ffe2b0', .9), 0, .02); s.block(e * 9.6, z, 1.1, 1.1); lamp(s, e * 8.4, 3.6, z, .18, 2.6, 11)
        s.box((2.6, .5, 1.0), (e * 11.2, .30, 14), M('#4a1a1e', .5, 0, 'leather', tile=2), 90, .10); s.block(e * 11.2, 14, 1.1, 2.7, 0, True)
    s.box((27, 9.4, .6), (0, 4.5, -5.6), GL); s.block(0, -5.6, 27, 1); [s.box((.16, 9.2, .3), (x, 4.5, -5.3), GO) for x in np.arange(-12, 13, 3)]; [s.box((9.4, 9.4, .7), (e * 8.6, 4.5, 34.8), MW) for e in (-1, 1)]; s.box((8, 5.4, .7), (0, 6.6, 34.8), MW); [s.block(e * 8.6, 34.8, 9.8, 1.0) for e in (-1, 1)]
    ring_(s, V(0, 6.4, 34.4), 1.8, .28, GO, 48); v, f, u = lathe([(.001, .05), (1.5, .04), (1.52, 0)], 40); s.add(move(v, rx(-90)), f, MB, u, (0, 6.4, 34.42)); sign(s, '천금 길드', (0, 6.4, 34.3), 180, .62, '#ffd27a', box=False, glow=.95, light=(11, 2.2)); s.box((6.0, 1.15, 1.2), (0, .58, 28.6), MB, 0, .06); s.box((6.1, .08, 1.3), (0, 1.18, 28.6), GO, 0, .02); s.block(0, 28.6, 6.2, 1.5)
    for z in (6, 20): v, f, u = tube([(0, 9, z), (0, 7.0, z)], .03, 5); s.add(v, f, GO, u); [s.add(*(lambda g: (g[0], g[1], G_('#ffe2b0', 1.0), g[2]))(tube([(sin(a) * R, 6.9 - q, z + cos(a) * R) for a in np.linspace(0, 2 * pi, 33)], .045, 6, False))) for R, q in ((1.8, 0), (1.2, .4))]; lamp(s, 0, 6.2, z, .16, 5.4, 11)
    # 유리 사무실 복도
    s.floor(-9, 9, 34, 67, M('#2a2c34', .22, 0, 'ashlar', tile=.4), 0, 1.0, bump=0); s.box((20, .4, 34), (0, 3.7, 50.5), DK)
    for e in (-1, 1):
        s.block(e * 6.6, 50.5, 5.4, 33); s.box((.5, 3.8, 33), (e * 9.2, 1.8, 50.5), DK)
        for i, z in enumerate(np.arange(36.4, 66, 4.1)): s.box((.10, 3.5, .14), (e * 3.95, 1.75, z - 2.0), GO); s.box((.04, 3.3, 3.9), (e * 3.95, 1.75, z), M('#8ab0c8', .05, 0, 'plain', tile=1, glow=.05) if i % 3 else GL); s.box((1.8, .08, .9), (e * 6.6, .76, z), DK, 90, .02); s.box((.7, .46, .05), (e * 6.4, 1.10, z), G_('#9ad0ff' if rs.rand() < .7 else '#ff5a4a', .8), e * -90, .01); rs.rand() < .55 and lamp(s, e * 5.4, 1.6, z, .10, .9, 9)
    for z in (40, 48, 56, 64): s.box((.5, .06, 1.8), (0, 3.45, z), G_('#e8f0ff', .9)); lamp(s, 0, 3.1, z, .16, 1.9, 9)
    # 사육장
    s.floor(-14, 14, 66.5, 105, CO, 0, 1.0, bump=.01); s.box((30, .5, 40), (0, 6.2, 85.5), CO); [s.box((5.9, 6.4, .7), (e * 6.8, 3, 67.0), CO) for e in (-1, 1)]; [s.block(e * 6.8, 67.0, 6.0, 1.0) for e in (-1, 1)]; s.box((8, 2.8, .7), (0, 4.8, 67.0), CO)
    for e in (-1, 1):
        s.block(e * 11.8, 85.5, 4.6, 39); s.box((.6, 6.4, 40), (e * 14.0, 3, 85.5), CO)
        for i, z in enumerate((71, 77, 83, 89, 95, 101)): bars(s, e * 9.8, z, 5.4, 3.4, 90, 12); s.box((4.0, 6, .35), (e * 11.8, 3, z + 3), CO); s.box((.10, .10, 1.6), (e * 9.7, 3.75, z), G_(RDL, 1.0)); lamp(s, e * 8.8, 3.3, z, .10, 2.3, 2); i % 2 == 0 and skull(s, e * 11.6, z, rs.uniform(0, 360), .14, 0)
    for x, z in ((-6.5, 74), (6.8, 92), (-7, 98)): s.box((1.6, .9, 1.0), (x, .45, z), M('#5a5e68', .4, .8, 'metal', tile=1), rs.uniform(-20, 20), .04); s.block(x, z, 1.7, 1.2, 0, True)
    [s.box((7.0, 6.4, .7), (e * 7.2, 3, 104.8), CO) for e in (-1, 1)]; [s.block(e * 7.2, 104.8, 7.4, 1.0) for e in (-1, 1)]; [s.box((.6, 5, 8), (e * 4.0, 2.4, 108.4), CO) for e in (-1, 1)]; [s.block(e * 4.2, 108.4, 1.0, 8) for e in (-1, 1)]; s.box((8.6, .4, 8.4), (0, 4.8, 108.4), CO)
    # 투기장: 모래 바닥, 둥근 담, 위층 관람석의 유리
    rr = np.linspace(0, 19, 11); th = np.linspace(0, 2 * pi, 57); hh = lambda x, z: .05 * float(fbm2(x, z, .5, 3, 2)); v = np.array([(sin(t) * r, hh(sin(t) * r, cos(t) * r), 126 + cos(t) * r) for r in rr for t in th]); g = grid(11, 57); g = g if np.cross(v[g[70][1]] - v[g[70][0]], v[g[70][2]] - v[g[70][0]])[1] > 0 else g[:, ::-1]; s.m.add(v, g, SA, v[:, [0, 2]] * 1.0, smooth=True)
    for r0, y0, y1, m_ in ((18.6, -.2, 4.6, CO), (18.45, 4.4, 5.0, GO), (19.2, 5.0, 8.6, GL), (18.9, 8.6, 9.6, CO)):
        A = np.linspace(-pi + .22, pi - .22, 61) if y0 < 4 else np.linspace(-pi, pi, 65); v = np.array([(sin(a) * r0, y, 126 + cos(a) * r0) for y in (y0, y1) for a in A]); n = len(A); f = grid(2, n); f = f if np.cross(v[f[0][1]] - v[f[0][0]], v[f[0][2]] - v[f[0][0]]) @ (V(0, 0, 126) - v[f[0][0]]) > 0 else f[:, ::-1]; s.m.add(v, f, m_, np.array([(a * r0, y) for y in (y0, y1) for a in A]), smooth=True)
    for i in range(20): a = -pi + 2 * pi * (i + .5) / 20; p = V(sin(a) * 18.9, 6.8, 126 + cos(a) * 18.9); s.box((.12, 3.6, .3), tuple(p), GO, np.degrees(a)); i % 2 == 0 and (s.box((1.6, .16, .12), (sin(a) * 18.2, 8.9, 126 + cos(a) * 18.2), G_('#fff0d0', 1.0), np.degrees(a)), lamp(s, sin(a) * 15.5, 8.2, 126 + cos(a) * 15.5, .14, 4.2, 9))
    v, f, u = lathe([(19.4, 9.4), (12, 10.6), (.001, 11.2)], 40); s.add(v, f[:, ::-1], CO, u, (0, 0, 126)); lamp(s, 0, 9.6, 126, .10, 8, 9); [s.box((.5, .04, 1.2), (rs.uniform(-9, 9), .05, 126 + rs.uniform(-9, 9)), M('#4a1214', .8), rs.uniform(0, 180)) for _ in range(9)]
    return s, None


# ── 6장: 하룻밤 숲 ── 아파트 단지를 삼킨 숲. 단지 입구(0~40) → 동 사이 길(40~104) → 놀이터가 있던 빈터(중심 z=134)
def hfor(X, Z): return .34 * fbm2(X, Z, .055, 4, 21) + .10 * fbm2(X, Z, .22, 3, 4)
def dfor(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); wv = 4.0 * np.sin(Z * .052) * np.clip((112 - Z) / 20, 0, 1); return np.maximum(np.minimum(np.minimum(8.2 - np.abs(X - wv), Z + 6), 122 - Z), 18.5 - np.hypot(X, Z - 134))


def giant_tree(s, x, z, h, r, seed, y=0, roots=7, glow=None):
    """아름드리 나무: 갈라진 줄기와 땅을 움켜쥔 뿌리"""
    rs = np.random.RandomState(seed); bk = M('#3c342c', .95, 0, 'planks', tile=.35); P = [(x + rs.uniform(-.3, .3) * i, y + h * i / 6 - .6, z + rs.uniform(-.3, .3) * i) for i in range(7)]; v, f, u = tube(P, [r * (1.25, .98, .84, .74, .62, .48, .30)[i] for i in range(7)], 13); s.add(v, f, bk, u, crease=80); s.block(x, z, r * 1.9, r * 1.9, rs.uniform(0, 90))
    for i in range(roots): a = 2 * pi * i / roots + rs.uniform(-.3, .3); L = r * rs.uniform(2.0, 3.6); p = [(x + sin(a) * r * .5, y + r * 1.3, z + cos(a) * r * .5), (x + sin(a) * r * 1.2, y + r * .55, z + cos(a) * r * 1.2), (x + sin(a + .2) * L * .7, y + r * .22, z + cos(a + .2) * L * .7), (x + sin(a + .3) * L, y - .15, z + cos(a + .3) * L)]; v, f, u = tube(p, [r * .42, r * .34, r * .20, r * .06], 7); s.add(v, f, bk, u, crease=80)
    for i in range(6): a = rs.uniform(0, 2 * pi); y0 = y + h * rs.uniform(.45, .85); L = h * rs.uniform(.22, .38); q = [(x, y0, z), (x + sin(a) * L * .5, y0 + L * .28, z + cos(a) * L * .5), (x + sin(a) * L, y0 + L * .34, z + cos(a) * L)]; v, f, u = tube(q, [r * .32, r * .2, r * .05], 6); s.add(v, f, bk, u, crease=80); leaf(rs, np.array(q[2]), L * .62, 26, 1.5, '#2a4a40', s, M('#ffffff', .9, 0, 'leaf' if False else 'plain', tile=1), .1)
    if glow: [(lambda a, k: (s.add(*(lambda g: (g[0], g[1], G_(glow, .95), g[2]))(lathe([(.001, .10), (.10, .08), (.14, .02), (.03, .0), (.02, -.12)], 10)), (x + sin(a) * r * 1.02, y + k, z + cos(a) * r * 1.02))))(rs.uniform(0, 2 * pi), rs.uniform(.5, 3.2)) for _ in range(7)]; lamp(s, x + sin(1.0) * r * 1.8, y + 1.8, z + cos(1.0) * r * 1.8, .10, 5.0, 10 if glow == '#7affb0' else 6)
    return s


def forest():
    s = Level(); rs = np.random.RandomState(17); GD = M('#3a4034', .95, 0, 'dirt', tile=.35); CO = '#6a6e74'
    terrain(s, -40, 40, -14, 160, lambda X, Z: hfor(X, Z) + np.clip(-dfor(X, Z) - 1.5, 0, 7) ** 1.3 * .24, GD, 1.35, lambda X, Z: np.where((np.abs(np.asarray(X)) < 3.0)[..., None] & (fbm2(X, Z, .2, 2, 3) > -.1)[..., None], np.array([.62, .62, .66]), np.array([.62, .74, .56])))
    # 숲에 먹힌 아파트 동. 창문 몇 곳에 아직 불이 켜져 있다
    for k, (x, z, yw, w, fl) in enumerate(((-21, 18, 90, 26, 9), (21, 30, -90, 26, 11), (-22, 56, 90, 28, 12), (22, 72, -90, 30, 10), (-23, 98, 90, 26, 11), (24, 112, -90, 24, 9), (0, 158, 180, 34, 13))):
        T = ry(yw); fh = 2.9; H = fl * fh; B_ = lambda sz, p, m: s.m.add(move(box(sz, (0, 0, 0))[0], T, tuple(T @ V(*p) + V(x, -.6, z))), box(sz, (0, 0, 0))[1], m, crease=30); B_((w, H, 9), (0, H / 2, -4.7), M(CO, .85, 0, 'plain', tile=.3)); s.block(*(T @ V(0, 0, -4.7) + V(x, 0, z))[[0, 2]], w, 9.6, yw)
        for f in range(fl):
            B_((w, .16, 1.0), (0, f * fh + .1, .1), M('#82868c', .8, 0, 'plain', tile=.5)); n = int(w / 3.2)
            for i in range(n): q = rs.rand(); m_ = G_('#ffcf8a', float(rs.uniform(.35, .8))) if q < .09 else M('#0c1014', .1, .1); B_((2.2, 1.7, .10), (-w / 2 + w / n * (i + .5), f * fh + 1.55, -.16), m_)
        sign(s, f'{101 + k}동', tuple(T @ V(w / 2 - 3, 0, .05) + V(x, H * .72, z)), yw, 1.5, '#8a9098', box=False, glow=.12)
        for i in range(5): px = rs.uniform(-w / 2 + 1, w / 2 - 1); P = [tuple(T @ V(px + rs.uniform(-1, 1) * j * .5, H * (1 - j / 6.0) - .4, .55 + .2 * sin(j)) + V(x, 0, z)) for j in range(6)]; v, f, u = tube(P, [.10, .14, .17, .20, .24, .32], 6); s.add(v, f, M('#33402c', .95, 0, 'planks', tile=1), u); [leaf(rs, np.array(P[j]), 1.5, 14, .9, '#34584a', s, M('#ffffff', .9, 0, 'plain', tile=1), .3) for j in (1, 3)]
    # 나무들
    for k, (x, z, h, r) in enumerate(((-9.6, 6, 20, 1.1), (10.6, 12, 22, 1.3), (-11.5, 30, 24, 1.5), (13.6, 40, 21, 1.2), (-6.6, 46, 23, 1.4), (11.4, 58, 24, 1.6), (-12.4, 70, 22, 1.3), (4.0, 78, 25, 1.7), (-10.8, 86, 21, 1.2), (10.2, 94, 23, 1.4), (-13.8, 114, 24, 1.6), (14.6, 122, 22, 1.4), (-17.8, 134, 23, 1.5), (18.4, 142, 24, 1.6), (-10, 151, 22, 1.4), (11, 152, 23, 1.5), (4.4, 24, 19, .9), (-3.6, 100, 20, 1.0))): giant_tree(s, x, z, h, r, k + 5, float(hfor(x, z)), 7, ('#7affb0' if k % 3 == 0 else '#8ad0ff' if k % 3 == 1 else None))
    giant_tree(s, 0, 147, 34, 3.2, 99, float(hfor(0, 147)), 11, '#7affb0'); s.block(0, 147, 6.6, 6.6)
    for i in range(44):
        a = rs.uniform(0, 1); z = rs.uniform(-4, 150); x = rs.uniform(-15, 15); d = float(dfor(x, z)); y = float(hfor(x, z))
        if d < .6 or (d > 6 and z > 112): continue
        if i % 3 == 0: v, f, u = tube([(x, y - .2, z), (x + rs.uniform(-1, 1), y + .30, z + 1.4), (x + rs.uniform(-1.6, 1.6), y - .1, z + 3.0)], [.12, .16, .06], 6); s.add(v, f, M('#3c342c', .95, 0, 'planks', tile=.6), u)
        elif i % 3 == 1: [s.add(*(lambda g: (g[0], g[1], G_('#7affb0' if i % 2 else '#8ad0ff', .9), g[2]))(lathe([(.001, .20 * q), (.10 * q, .17 * q), (.15 * q, .08 * q), (.03, .07 * q), (.025, -.05)], 10)), (x + rs.uniform(-.5, .5), y + .06, z + rs.uniform(-.5, .5))) for q in rs.uniform(.7, 1.7, 5)]; lamp(s, x, y + .6, z, .08, 3.2, 10 if i % 2 else 6)
        else: rockpile(s, x, z, rs.uniform(.4, .8), y, M('#4a5048', .95, 0, 'rock', tile=.6), i, 2, .7, False)
    grass(s, 2600, (-17, 17, -6, 152), '#3e6a52', .42, 3, lambda X, Z: dfor(X, Z) > -2, hfor, .034, 1.0, 1.5)
    # 단지의 흔적: 놀이터, 주차된 차, 가로등
    for x, z, y, c in ((-6.6, 14, 20, '#8a8c90'), (7.4, 34, 170, '#3a4a5a'), (-8.4, 62, 12, '#6a2a2a')): car(s, x, z, y, c, None, float(hfor(x, z)), False)
    for x, z in ((-7.4, 24), (8.8, 48), (-8.6, 80)): y = float(hfor(x, z)); v, f, u = tube([(x, y, z), (x, y + 4.6, z), (x - np.sign(x) * 1.0, y + 5.0, z)], [.08, .06, .04], 7); s.add(v, f, STEELM, u); s.box((.7, .1, .24), (x - np.sign(x) * 1.3, y + 4.96, z), G_('#ffe8c0', .9), 0, .02); lamp(s, x - np.sign(x) * 1.4, y + 4.3, z, .20, 2.2, 11); s.block(x, z, .4, .4, 0, True)
    y0 = float(hfor(-9, 128)); [s.add(*(lambda g: (g[0], g[1], M(c, .4, .3, 'metal', tile=1), g[2]))(tube(p, .05, 7))) for c, p in (('#c23a2a', [(-11, y0, 126), (-10.4, y0 + 2.2, 128), (-9.8, y0, 130)]), ('#c23a2a', [(-7, y0, 126), (-7.6, y0 + 2.2, 128), (-8.2, y0, 130)]), ('#e0b030', [(-10.4, y0 + 2.2, 128), (-7.6, y0 + 2.2, 128)]))]; [s.box((.5, .05, .2), (x, y0 + .55, 128.2), M('#2a5ab0', .5), 0, .02) for x in (-9.6, -8.4)]; s.box((1.0, .08, 3.0), (9.4, float(hfor(9.4, 128)) + 1.0, 128), M('#e0b030', .3, .2, 'metal', tile=1), 0, .03, tilt=rx(32)); s.block(9.4, 128, 1.2, 3.0, 0, True); s.block(-9, 128, 4.4, .6, 0, True)
    s.props['crate'] += [(5.8, 18, 10)]; return s, hfor


# ── 8장: 한밤의 다리 ── 폭 18m, 길이 190m. 양쪽에 철제 아치, 아래는 검은 강
def hbri(X, Z): return np.asarray(X, float) * 0.0
def dbri(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); return np.minimum(np.minimum(8.6 - np.abs(X), Z + 8), 178 - Z)


def bridge():
    s = Level(); rs = np.random.RandomState(31); ST = M('#3c5a78', .42, .7, 'metal', tile=.8); ST2 = M('#54606e', .5, .6, 'metal', tile=1); WT = M('#05080e', .03, .3, 'plain', tile=1); ln = lambda w, l, x, z, c='#e8e8ea': s.box((w, .012, l), (x, .012, z), M(c, .55, 0, 'plain', tile=1), 0)
    s.floor(-9.4, 9.4, -14, 184, ASPH, 0, 1.0, bump=.010); s.box((21, 1.2, 200), (0, -.75, 85), CONC); v, f = box((400, .1, 420), (0, -14, 85)); s.add(v, f, WT)
    for z in np.arange(-12, 182, 5.5): [ln(.14, 2.8, e * 4.6, z) for e in (-1, 1)]
    for z0, z1 in ((-14, 184),): [ln(.12, z1 - z0, e * .16, (z0 + z1) / 2, '#e8b83a') for e in (-1, 1)]
    for e in (-1, 1):
        s.box((.5, .9, 198), (e * 9.6, .45, 85), CONC, 0, .05); [s.box((.10, 1.2, .10), (e * 9.6, 1.3, z), ST2) for z in np.arange(-12, 184, 3.0)]; s.box((.10, .10, 198), (e * 9.6, 1.95, 85), ST2); s.box((.08, .08, 198), (e * 9.6, 1.45, 85), ST2)
        for k in range(4):                                                                          # 아치 넷
            z0 = -10 + 47 * k; P = [(e * 10.6, 1 + 11.5 * sin(pi * t), z0 + 47 * t) for t in np.linspace(0, 1, 25)]; v, f, u = tube(P, .42, 4, False, flat=(1, 1.2)); s.add(v, f, ST, u, crease=30); P2 = [(x, y * .74 + .3, z) for x, y, z in P]; v, f, u = tube(P2, .22, 4, False); s.add(v, f, ST, u, crease=30)
            for i in range(2, 23, 2): p, q = P[i], P2[i]; v, f, u = tube([p, (p[0], .6, p[2])], .07, 5); s.add(v, f, ST2, u); v, f, u = tube([P[i], P2[min(24, i + 1)]], .08, 4); s.add(v, f, ST, u)
        for z in np.arange(-4, 180, 19): z = z + (9 if e > 0 else 0); v, f, u = tube([(e * 9.2, .8, z), (e * 9.2, 6.4, z), (e * 8.2, 7.2, z), (e * 6.6, 7.3, z)], [.10, .08, .07, .05], 7); s.add(v, f, ST2, u); s.box((1.0, .10, .32), (e * 6.4, 7.24, z), M('#2a2c34', .5), 0, .02); s.box((.86, .03, .24), (e * 6.4, 7.18, z), G_('#ffd8a0', 1.0)); lamp(s, e * 6.2, 6.6, z, .30, 4.2, 11)
    for k in range(5): z = -10 + 47 * k; s.box((20.6, .5, .6), (0, 9.4, z + 23.5) if False else (0, 12.2, z + 23.5), ST, 0, .04) if k < 4 else None; [s.box((2.6, 14, 4), (e * 7, -8, z), CONC, 0, .2) for e in (-1, 1)]
    C = ['#8a8d96', '#e8e8ec', '#20222a', '#5a1a1e', '#2a4a7a', '#c8b04a']
    for k, (x, z, y, t, on) in enumerate(((3.2, 10, 4, None, True), (-3.4, 20, 184, None, True), (6.4, 30, -6, None, True), (-6.6, 42, 176, None, False), (2.8, 52, 40, None, True), (-3.0, 66, 150, rz(180), False), (6.2, 74, 12, None, True), (-6.4, 84, 190, None, True), (3.4, 96, -30, None, False), (6.8, 152, 8, None, True), (-5.8, 160, 170, None, False))): car(s, x, z, y, C[k % 6], t, 1.5 if t is not None else 0, on)
    car(s, -6.2, 104, 172, '#c23a2a', None, 0, True, kind='bus'); [s.rubble(x, z, r, 10, 0, .5) for x, z, r in ((-3.0, 63, 1.0), (4.6, 98, 1.1), (-7.4, 128, 1.2), (7.2, 140, 1.0))]; [s.fire(x, .55, z, k, 1.6) for x, z, k in ((-3.0, 66.6, .9), (3.4, 97, .7))]; sign(s, '달맞이대교', (0, 8.3, 2), 180, 1.0, '#e8f0ff', '#1a4a7a', glow=.8, light=(9, 1.5)); v, f, u = tube([(-9.4, 8.3, 2.3), (9.4, 8.3, 2.3)], .14, 6); s.add(v, f, ST2, u)
    return s, hbri


# ── 9장: 도깨비 시장 ── 굽은 밤거리(0~78)에 등불과 좌판, 끝에 큰 저울이 선 둥근 마당(중심 z=96)
MW9 = lambda Z: 2.4 * np.sin(np.asarray(Z, float) * .075) * np.clip(np.asarray(Z, float) / 12, 0, 1) * np.clip((74 - np.asarray(Z, float)) / 12, 0, 1)
def dmkt(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); return np.maximum(np.minimum(np.minimum(4.5 - np.abs(X - MW9(Z)), Z + 7), 88 - Z), 17.5 - np.hypot(X, Z - 96))


def lantern(s, x, y, z, r=.22, col='#ff8a3a', h=1.25):
    v, f, u = lathe([(.001, -r * h), (r * .5, -r * h), (r * .92, -r * h * .55), (r, 0), (r * .92, r * h * .55), (r * .5, r * h), (.001, r * h)], 12); s.add(v, f, G_(col, .85), u, (x, y, z)); [s.add(*(lambda g: (g[0], g[1], M('#2a1a14', .7), g[2]))(lathe([(.001, q - .02), (r * .54, q - .02), (r * .54, q + .02), (.001, q + .02)], 10)), (x, y, z)) for q in (-r * h, r * h)]; return s


def roof_(s, x, y, z, w, d, yaw, h=1.6, mat=None, eave=.8):
    """기와지붕: 처마 끝이 들린 맞배"""
    mat = mat or M('#23262e', .7, 0, 'roof', tile=.8); T = ry(yaw); n = 9; P = []
    for t in np.linspace(0, 1, 7):
        k = 1 - t; zz = (d / 2 + eave) * k; yy = h * (t ** 1.35); P.append([(xx * (w / 2 + eave * (.6 + .4 * k)), yy + .35 * k * abs(xx) ** 3, zz) for xx in np.linspace(-1, 1, n)])
    for q in (1, -1): v = np.array([(a * q, b, c * q) for r_ in P for a, b, c in r_]); f = grid(7, n); g = f[8]; f = f if np.cross(v[g[1]] - v[g[0]], v[g[2]] - v[g[0]])[1] > 0 else f[:, ::-1]; s.m.add(move(np.vstack([v, v - V(0, .14, 0)]), T, (x, y, z)), np.vstack([f, f[:, ::-1] + len(v)]), mat, None, crease=40)
    v, f, u = tube([(-(w / 2 + eave * .6), h + .06, 0), (0, h - .02, 0), (w / 2 + eave * .6, h + .06, 0)], .16, 6); s.m.add(move(v, T, (x, y, z)), f, mat, u); return s


def shelf_jars(s, rs, T, at, w, rows, y0=.5, dy=.62, n=9):
    """목숨 병이 늘어선 선반"""
    B_ = lambda sz, p, m: s.m.add(move(box(sz, (0, 0, 0))[0], T, tuple(T @ V(*p) + V(*at))), box(sz, (0, 0, 0))[1], m, crease=30); wd = M('#33241a', .85, 0, 'planks', tile=1); [B_((.14, rows * dy + y0 + .3, .5), (e * w / 2, (rows * dy + y0) / 2, 0), wd) for e in (-1, 1)]
    for r in range(rows):
        B_((w, .06, .5), (0, y0 + r * dy - .04, 0), wd)
        for i in range(n):
            if rs.rand() < .16: continue
            k = rs.uniform(.75, 1.25); c = rs.choice(['#ffb45a', '#ff8a3a', '#ffd89a', '#8ad8ff', '#b07aff'], p=[.42, .24, .20, .09, .05]); p = T @ V(-w / 2 + w / n * (i + .5) + rs.uniform(-.04, .04), y0 + r * dy, rs.uniform(-.08, .08)) + V(*at); v, f, u = lathe([(.001, 0), (.10 * k, .02), (.115 * k, .15), (.055 * k, .25), (.001, .27)], 7); s.add(v, f, G_(c, float(rs.uniform(.45, .95))), u, tuple(p)); v, f, u = lathe([(.06 * k, .25), (.06 * k, .32), (.001, .33)], 6); s.add(v, f, wd, u, tuple(p))


def market():
    s = Level(); rs = np.random.RandomState(9); WD = M('#3a281c', .85, 0, 'planks', tile=.8); WD2 = M('#241a16', .9, 0, 'planks', tile=.7); ST = M('#4c4a54', .55, 0, 'cobble', tile=.45); ST2 = M('#5a5862', .6, 0, 'ashlar', tile=.35); GO = M('#b98a3a', .28, 1, 'metal', tile=1); IRN = M('#33333c', .4, .8, 'metal', tile=1); mx = lambda z: float(MW9(z)); C = ['#7a1f24', '#1f4a4a', '#5a3a7a', '#8a5a1c', '#2a3a6a', '#4a5a24']
    s.floor(-9, 9, -12, 84, ST, 0, 1.0, bump=.045); v, f, u = lathe([(19.6, .02), (.001, .02)], 56); s.add(v, f if np.cross(v[f[0][1]] - v[f[0][0]], v[f[0][2]] - v[f[0][0]])[1] > 0 else f[:, ::-1], ST2, v[:, [0, 2]], (0, 0, 96))
    for rr in (6.0, 12.0, 17.2): v, f, u = tube([(sin(a) * rr, .03, 96 + cos(a) * rr) for a in np.linspace(0, 2 * pi, 65)], .07, 5, False, flat=(1, .4)); s.add(v, f, GO, u)
    # 들머리 문: 붉은 기둥 둘과 지붕
    for e in (-1, 1): v, f, u = lathe([(.34, 0), (.30, .3), (.27, 5.6)], 14); s.add(v, f, M('#7a1c1c', .6, 0, 'planks', tile=1), u, (e * 3.9, 0, 3)); s.block(e * 3.9, 3, .7, .7); lantern(s, e * 3.1, 3.7, 2.7, .30, '#ff5a2a'); lamp(s, e * 3.0, 3.5, 2.2, .18, 3.0, 0)
    s.box((9.4, .5, .5), (0, 5.3, 3), M('#7a1c1c', .6, 0, 'planks', tile=1)); s.box((8.6, .3, .4), (0, 4.6, 3), M('#1f4a3a', .6, 0, 'planks', tile=1)); roof_(s, 0, 5.6, 3, 9.6, 1.6, 0, 1.3); sign(s, '도깨비 시장', (0, 4.95, 2.6), 180, .62, '#ffd27a', '#1a1014', glow=1.0, light=(11, 2.2))
    words = ['남은 날', '젊음', '첫사랑', '목소리', '어제', '하룻밤 꿈', '웃음', '이름', '십 년', '어린 날', '용기', '잠', '눈물', '마지막 말', '행운', '기억', '겨울', '약속', '그리움', '한 시간']
    # 좌판
    for k in range(20):
        e = 1 if k % 2 else -1; z = 8.6 + 3.45 * k + rs.uniform(-.3, .3); x = mx(z) + e * 5.9; yw = -90 * e; T = ry(yw); at = V(x, 0, z); w = 4.6; col = C[k % 6]; B_ = lambda sz, p, m, y=0: s.box(sz, tuple(T @ V(*p) + at), m, yw + y, .02)
        B_((w, .9, 1.1), (0, .45, -.1), WD); B_((w + .2, .08, 1.3), (0, .94, -.1), WD2); s.block(x, z, w + .2, 1.5, yw, True); [B_((.12, 3.0, .12), (q * w / 2, 1.5, r_), WD2) for q in (-1, 1) for r_ in (-.7, .7)]
        n = 9; vv = np.array([tuple(T @ V(a * (w / 2 + .3), 3.05 - .55 * t + .10 * cos(a * 9) * t - .12 * sin(pi * t), -1.0 + 2.4 * t) + at) for t in np.linspace(0, 1, 5) for a in np.linspace(-1, 1, n)]); g = grid(5, n); cl = M(col, .9, 0, 'cloth', tile=1); s.m.add(np.vstack([vv, vv - V(0, .02, 0)]), np.vstack([g, g[:, ::-1] + len(vv)]), cl, None, crease=70)
        for i in range(7):                                                                          # 물건: 병, 두루마리, 가면
            p = T @ V(-w / 2 + .5 + i * .62, .98, rs.uniform(-.35, .25)) + at; q = rs.rand()
            if q < .62: kk = rs.uniform(.9, 1.6); v, f, u = lathe([(.001, 0), (.10 * kk, .02), (.115 * kk, .15 * kk), (.055 * kk, .25 * kk), (.001, .27 * kk)], 9); s.add(v, f, G_(rs.choice(['#ffb45a', '#ff8a3a', '#8ad8ff', '#b07aff', '#7affb0']), .9), u, tuple(p))
            elif q < .82: v, f, u = tube([p + V(-.2, .06, 0), p + V(.2, .06, .1)], .06, 8); s.add(v, f, M('#c8b890', .8, 0, 'plain'), u)
            else: v, f, u = ball((.14, .18, .06), (0, 0, 0), 12); s.add(move(v, rx(-20)), f, M(rs.choice(['#e8e0d0', '#a02a2a', '#2a2a30']), .4), u, tuple(p + V(0, .18, 0)), yw)
        sign(s, words[k], tuple(T @ V(0, 2.72, 1.42) + at), yw, .30, ['#ffd27a', '#ff8a5a', '#8ad8ff', '#d0a0ff'][k % 4], '#1a1216', glow=.9); lantern(s, *(T @ V(-w / 2 + .3, 2.2, .9) + at), .17, '#ffa04a'); lantern(s, *(T @ V(w / 2 - .3, 2.2, .9) + at), .17, '#ff6a3a'); lamp(s, *(T @ V(0, 2.0, 1.1) + at), .10, 2.6, [0, 11, 3, 0, 2, 11][k % 6])
        # 뒤편의 겹집
        fl = 2 + int(rs.randint(0, 3)); hx = x + e * 3.6; ww = rs.uniform(3.6, 4.4); s.block(hx, z, 4.2, 3.6)
        for q in range(fl): a = rs.uniform(-3, 3); s.box((3.8 - .3 * q, 2.7, ww - .3 * q), (hx + e * .2 * q, 1.35 + 2.9 * q, z), M(['#4a3a30', '#3c302c', '#54483c'][q % 3], .9, 0, 'planks', tile=.7), a); [s.box((.06, 1.1, .8), (hx - e * (1.92 - .15 * q) + e * .2 * q, 1.5 + 2.9 * q, z + b), G_(rs.choice(['#ffb45a', '#ff8a4a', '#ffd89a']), float(rs.uniform(.35, .9))) if rs.rand() < .7 else M('#120e10', .3), a) for b in (-.9, .9)]; (q == fl - 1 or rs.rand() < .5) and roof_(s, hx + e * .2 * q, 2.7 + 2.9 * q, z, ww - .3 * q, 3.8 - .3 * q, 90 + a, 1.1, None, .6)
    # 머리 위 등불 줄
    for i, z in enumerate(np.arange(6, 80, 3.6)):
        a, b = V(mx(z) - 5.4, 5.6 + .5 * sin(i), z + rs.uniform(-1, 1)), V(mx(z) + 5.4, 5.4 + .5 * cos(i), z + rs.uniform(-1, 1)); P = [a + (b - a) * t - V(0, 1.0 * 4 * t * (1 - t), 0) for t in np.linspace(0, 1, 9)]; v, f, u = tube(P, .014, 4); s.add(v, f, M('#1a1412', .8), u)
        for j in (1, 2, 3, 4, 5, 6, 7): lantern(s, P[j][0], P[j][1] - .3, P[j][2], rs.uniform(.15, .24), rs.choice(['#ff7a2a', '#ff4a22', '#ffb04a', '#ffd89a']), rs.uniform(1.0, 1.5))
        i % 2 == 0 and lamp(s, mx(z), 4.1, z, .10, 4.4, 0 if i % 4 else 2)
    # 마당: 병 선반이 둘러서고, 뒤에 큰 저울
    for i in range(22):
        a = -pi + .42 + (2 * pi - .84) * i / 21; r0 = 18.6; p = V(sin(a) * r0, 0, 96 + cos(a) * r0)
        if abs(a) > pi - .30: continue
        shelf_jars(s, rs, ry(np.degrees(a) + 180), p, 4.9, 7, .45, .82, 9); q = V(sin(a) * 16.6, 3.4, 96 + cos(a) * 16.6); i % 2 == 0 and lamp(s, *q, .08, 5.0, 11 if i % 4 else 0)
    T0 = 14; v, f, u = lathe([(2.6, 0), (2.4, .5), (1.5, .9), (.8, 1.2), (.42, 2.0), (.34, 11.6), (.60, 12.0), (.30, 12.6), (.001, 13.4)], 24); s.add(v, f, GO, u, (0, 0, 110.5)); s.block(0, 110.5, 4.4, 4.0); an = radians(T0); dx, dy = 8.4 * cos(an), 8.4 * sin(an); O = V(0, 12.0, 110.5); L_, R_ = O + V(-dx, -dy, 0), O + V(dx, dy, 0); v, f, u = tube([L_, O + V(-4, -1.6 * sin(an) * 2 + .5, 0), O + V(0, .3, 0), O + V(4, 1.6 * sin(an) * 2 + .5, 0), R_], [.10, .22, .34, .22, .10], 9); s.add(v, f, GO, u)
    for c, full in ((L_, True), (R_, False)):
        b = c - V(0, 6.0, 0); [s.add(*(lambda g: (g[0], g[1], IRN, g[2]))(tube([c, b + V(sin(a) * 2.6, 0, cos(a) * 2.6)], .05, 5))) for a in np.linspace(0, 2 * pi, 7)[:-1]]; v, f, u = lathe([(.001, -.7), (1.4, -.6), (2.4, -.2), (2.7, .1), (2.6, .12), (2.2, -.08), (.001, -.35)], 28); s.add(v, f, GO, u, tuple(b))
        if full:
            for i in range(90): a, q = rs.uniform(0, 2 * pi), 2.1 * rs.rand() ** .5; k = rs.uniform(1.1, 2.0); y = -.1 + .22 * (2.2 - q) * rs.rand() * 1.6; v, f, u = lathe([(.001, 0), (.10 * k, .02), (.115 * k, .15 * k), (.055 * k, .25 * k), (.001, .27 * k)], 7); s.add(v, f, G_(rs.choice(['#ffb45a', '#ff8a3a', '#ffd89a']), .95), u, tuple(b + V(sin(a) * q, y, cos(a) * q)))
            lamp(s, *(b + V(0, 1.4, -2.4)), .12, 8, 11)
        else: v, f, u = lathe([(.001, 0), (.8, 0), (.86, .15), (.86, .9), (.5, 1.4), (.3, 1.6), (.001, 1.6)], 20); s.add(v, f, IRN, u, tuple(b - V(0, .3, 0)))
    for a in (-.9, -.45, .45, .9): lantern(s, sin(a) * 15.4, 5.6, 96 + cos(a) * 15.4, .55, '#ff6a2a', 1.3); v, f, u = tube([(sin(a) * 15.4, 6.3, 96 + cos(a) * 15.4), (sin(a) * 15.4, 12, 96 + cos(a) * 15.4)], .02, 4); s.add(v, f, IRN, u)
    for i in range(7): a = -1.2 + .4 * i; candles(s, sin(a) * 14.2, 96 + cos(a) * 14.2, 0, 5, i)
    return s, None


# ── 10장: 가라앉은 항구 ── 바다가 벽이 되어 갈라졌다. 해변(-6~22) → 컨테이너 부두 바닥(22~84) → 해저 골짜기(중심 z=106)
def hprt(X, Z): return .30 * fbm2(X, Z, .07, 3, 5) + .07 * fbm2(X, Z, .4, 2, 3)
def dprt(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); b = lambda x, z0, z1: np.minimum(np.minimum(x - np.abs(X), Z - z0), z1 - Z); return np.maximum(b(12.5, -7, 88), b(23.5, 82, 128))


def cont(s, x, y, z, yaw, col, tilt=None, block=True, L=6.06):
    """컨테이너: 골이 진 옆면"""
    T = ry(yaw) if tilt is None else ry(yaw) @ tilt; B_ = M(col, .62, .3, 'metal', tile=.4); DK = M('#2a2422', .8, .3, 'metal', tile=.6); add = lambda sz, p, m: s.m.add(move(box(sz, p)[0], T, (x, y, z)), box(sz, p)[1], m, crease=30); add((2.36, 2.56, L - .06), (0, 1.3, 0), B_)
    for e in (-1, 1):
        for i in range(int(L / .46)): add((.07, 2.3, .22), (e * 1.20, 1.3, -L / 2 + .3 + i * .46), B_)
        for q in (-1, 1): add((.14, 2.6, .14), (e * 1.17, 1.3, q * (L / 2 - .05)), DK); add((.06, 2.4, .05), (e * .45, 1.3, q * (L / 2 + .02)), DK)
        add((.14, .14, L), (e * 1.17, .07, 0), DK); add((.14, .14, L), (e * 1.17, 2.55, 0), DK)
    if block: s.block(x, z, 2.6, L + .2, yaw)
    return s


def wreck(s, x, y, z, yaw, L=34, W=5.0, Hh=8.5, roll=14, col='#5a2a24', top='#2a343a', name=None):
    """가라앉은 배"""
    T = ry(yaw) @ rz(roll); R_ = []; n = 19
    for t in np.linspace(0, 1, n): w = W * min(1, (.55 + 1.8 * t)) * (1 - max(0, (t - .72) / .28) ** 1.7) + .04; h = Hh * (1 + .34 * t ** 4); R_.append([(-w, h, L * (t - .5)), (-w * .98, h * .42, L * (t - .5)), (-w * .60, .5, L * (t - .5)), (0, 0 + 2.4 * max(0, t - .82), L * (t - .5)), (w * .60, .5, L * (t - .5)), (w * .98, h * .42, L * (t - .5)), (w, h, L * (t - .5))])
    v, f = loft(R_, False, (False, False)); f = np.vstack([f, f[:, ::-1], [(0, i, i + 1) for i in range(1, 6)], [(0, i + 1, i) for i in range(1, 6)]]); P = np.array(R_).reshape(-1, 3); c = np.where(P[:, 1:2] < Hh * .5, rgb(col), rgb(top)); s.m.add(move(v, T, (x, y, z)), f, M('#ffffff', .75, .3, 'metal', tile=.25), None, col=c, crease=40)
    dk = [[(-a[0][0] * -1 * .98, a[0][1] - .5, a[0][2]), (a[6][0] * .98, a[6][1] - .5, a[6][2])] for a in R_]; v = np.array(dk).reshape(-1, 3); g = grid(n, 2); s.m.add(move(v, T, (x, y, z)), np.vstack([g, g[:, ::-1]]), M('#4a3a2c', .9, 0, 'planks', tile=.4), None, crease=40); B_ = lambda sz, p, m: s.m.add(move(box(sz, p)[0], T, (x, y, z)), box(sz, p)[1], m, crease=30)
    B_((W * 1.4, 4.2, 5.4), (0, Hh + 1.4, -L * .32), M('#a8aaa2', .8, 0, 'plain', tile=.4)); B_((W * 1.0, 2.4, 3.6), (0, Hh + 4.6, -L * .32), M('#a8aaa2', .8, 0, 'plain', tile=.4)); [B_((.9, .8, .1), (q, Hh + 4.9, -L * .32 + 1.82), G_('#5affe0', .7)) for q in (-1.4, 0, 1.4)]; v, f, u = lathe([(.9, 0), (.8, 3.4), (.001, 3.4)], 14); s.m.add(move(v, T, tuple(T @ V(0, Hh + 5.4, -L * .36) + V(x, y, z))), f, M('#8a2a22', .7, .3, 'metal', tile=.4), u); v, f, u = tube([(0, Hh - .4, L * .12), (0, Hh + 7.5, L * .12)], .16, 7); s.m.add(move(v, T, (x, y, z)), f, M('#3a3430', .7, .4, 'metal', tile=.5), u)
    if name: at = T @ V(-W * .99, Hh * .82, L * .16) + V(x, y, z); sign(s, name, tuple(at), yaw - 90, 1.0, '#c8d0cc', box=False, glow=.10)
    return s


def coral(s, x, z, y, k, col, seed):
    r = np.random.RandomState(seed); m_ = M(col, .7, 0, 'rock', tile=2)
    def br(p, d, L, w, n):
        q = p + d * L; v, f, u = tube([p, (p + q) / 2 + V(*r.normal(size=3)) * L * .08, q], [w, w * .8, w * .55], 6); s.add(v, f, m_, u, crease=80)
        if n: [br(q, nz(d + V(r.uniform(-.8, .8), r.uniform(.0, .5), r.uniform(-.8, .8))), L * .68, w * .62, n - 1) for _ in range(3 if n > 1 else 2)]
    [br(V(x, y - .1, z), nz(V(r.uniform(-.5, .5), 1, r.uniform(-.5, .5))), .5 * k, .09 * k, 2) for _ in range(2)]


def port():
    s = Level(); rs = np.random.RandomState(12); SD = M('#6a6a5a', .85, 0, 'dirt', tile=.35); C = ['#8a3a28', '#2a5a7a', '#3a6a4a', '#a87a2a', '#6a6a72', '#7a2a3a', '#2a3a5a']; RS = M('#5a3a2c', .7, .4, 'metal', tile=.5); YL = M('#b0862a', .6, .4, 'metal', tile=.4); hf = lambda x, z: float(hprt(x, z))
    terrain(s, -34, 34, -16, 146, lambda X, Z: hprt(X, Z) + np.clip(-dprt(X, Z) - 1.0, 0, 9) ** 1.25 * .22, SD, 1.4, lambda X, Z: np.where((fbm2(X, Z, .12, 3, 8) > .12)[..., None], np.array([.56, .66, .64]), np.array([.86, .84, .74])))
    # 바다의 벽: 양옆과 끝. 위로 갈수록 밝고 꼭대기에 물거품
    def wall_(P, h, seed):
        nu, nv = len(P), 15; r = np.random.RandomState(seed); vs, cs = [], []
        for j in range(nv):
            t = j / (nv - 1)
            for i, (a, b, na, nb) in enumerate(P): q = 1.5 * float(fbm2(i * 1.1 + seed * 9, t * 9, .30, 3, seed)) + 2.6 * (t ** 3) * -1 + .8 * sin(i * .7 + t * 5); vs.append((a + na * q, -1.5 + (h + 1.6 * sin(i * .55)) * t, b + nb * q)); cs.append(rgb('#04181e') * (1 - t) + rgb('#1f7a80') * t ** 1.6 + (rgb('#b8e8e4') * .8 if j == nv - 1 else 0))
        v = np.array(vs); f = grid(nv, nu); g = f[3 * nu]; c = np.array([P[nu // 2][2], 0, P[nu // 2][3]]); f = f if np.cross(v[g[1]] - v[g[0]], v[g[2]] - v[g[0]]) @ c > 0 else f[:, ::-1]; s.m.add(v, f, M('#ffffff', .10, .1, 'plain', tile=1, glow=.16), None, col=np.clip(np.array(cs), 0, 1), smooth=True)
        for i in range(0, nu, 1): a, b, na, nb = P[i]; v, f, u = ball((rs.uniform(1.0, 2.2), rs.uniform(.6, 1.2), rs.uniform(1.0, 2.2)), (a - na * 1.2, h - 1.2 + 1.6 * sin(i * .55), b - nb * 1.2), 9); s.add(v, f, M('#d8f0ec', .9, 0, 'plain', glow=.22), u)
    ZZ = np.arange(-18, 90, 3.0); wall_([(-22.5 + .8 * sin(z * .2), z, 1, 0) for z in ZZ], 24, 1); wall_([(22.5 + .8 * sin(z * .17), z, -1, 0) for z in ZZ], 25, 2); A = np.linspace(-.42, pi + .42, 37); wall_([(cos(a) * 33, 104 + sin(a) * 36, -cos(a), -sin(a)) for a in A], 28, 3); [wall_([(e * (22.5 + 1.3 * k), 87 + .4 * k, -e * .5, .86) for k in range(8)], 25, 5 + e) for e in (-1, 1)]
    # 해변: 테트라포드, 지휘 천막, 조명
    def tetra(x, z, k, sd): r = np.random.RandomState(sd); Rr = ry(r.uniform(0, 360)) @ rx(r.uniform(-40, 40)); [s.add(*(lambda g: (g[0], g[1], M('#7a7c78', .9, 0, 'rock', tile=.7), g[2]))(tube([(0, 0, 0), tuple(Rr @ (nz(V(*d)) * k))], [.42 * k, .26 * k], 9)), (x, hf(x, z) + .45 * k, z)) for d in ((1, -1, 1), (-1, -1, -1), (1, 1, -1), (-1, 1, 1))]
    for i in range(18): e = 1 if i % 2 else -1; tetra(e * rs.uniform(13.5, 17.5), -6 + i * 1.6, rs.uniform(1.2, 1.7), i)
    for x, z in ((-9.6, 0), (9.8, 4)): y = hf(x, z); s.box((4.4, .1, 4.0), (x, y + 2.7, z), M('#3a4438', .9, 0, 'cloth', tile=.7), 0, .02); [s.box((.10, 2.7, .10), (x + a * 2.1, y + 1.35, z + b * 1.9), STEELM) for a in (-1, 1) for b in (-1, 1)]; s.box((2.0, .8, .9), (x, y + .4, z), M('#4a4038', .8, 0, 'planks', tile=1), 0, .02); s.block(x, z, 2.2, 1.1, 0, True); lamp(s, x, y + 2.3, z, .12, 2.6, 11)
    for x, z, y0 in ((-11, 9, 20), (11.2, -2, 200)): car(s, x, z, y0, '#3a4a3a', None, hf(x, z), True, kind='bus')
    for x, z, e in ((-7.6, 14, 1), (7.8, 17, -1), (-10.5, 34, 1), (10.6, 50, -1), (-10.6, 70, 1)): y = hf(x, z); [s.add(*(lambda g: (g[0], g[1], STEELM, g[2]))(tube([(x, y + 4.4, z), (x + sin(a) * .9, y, z + cos(a) * .9)], .05, 6))) for a in (0, 2.1, 4.2)]; s.box((1.5, .7, .24), (x, y + 4.6, z), M('#20242a', .5), 90 - e * 20, .03); s.box((1.3, .5, .06), (x + e * .14, y + 4.6, z), G_('#e8f4ff', 1.0), 90 - e * 20); lamp(s, x + e * 1.6, y + 4.0, z, .12, 7.5, 9); s.block(x, z, .9, .9, 0, True)
    # 컨테이너 부두의 잔해
    for i, z in enumerate(np.arange(27, 86, 6.6)):
        for e in (-1, 1):
            x = e * (14.6 + rs.uniform(-.4, .4)); n = 1 + int(rs.randint(1, 4)); [cont(s, x + rs.uniform(-.2, .2), hf(x, z) - .1 + 2.62 * q, z, rs.uniform(-4, 4), C[rs.randint(7)], None, q == 0) for q in range(n)]; rs.rand() < .6 and cont(s, x + e * 2.9, hf(x, z) - .2, z + 1, rs.uniform(-9, 9), C[rs.randint(7)], None, False)
    for x, z, yw, t, c in ((-3.8, 34, 68, None, 1), (6.4, 40, -14, None, 0), (-8.0, 48, 8, None, 3), (3.4, 54, 78, None, 4), (-4.4, 63, -24, None, 2), (8.2, 66, 12, rz(9), 5), (2.6, 75, 84, None, 1), (-8.6, 79, -8, None, 6)): cont(s, x, hf(x, z) - .22, z, yw, C[c], t)
    for z0 in (47,):                                                                                # 부두 크레인
        for e in (-1, 1):
            for q in (0, 9): s.box((.8, 19, .8), (e * 12.6, 9.0, z0 + q), YL, 0, .05); s.block(e * 12.6, z0 + q, 1.0, 1.0)
            s.box((.6, .7, 9), (e * 12.6, 8.0, z0 + 4.5), YL, 0, .04); v, f, u = tube([(e * 12.6, 1, z0), (e * 12.6, 8, z0 + 9)], .22, 6); s.add(v, f, YL, u)
        [s.box((44, 1.0, .9), (4, 18.4, z0 + q), YL, 0, .05) for q in (2, 7)]; [s.box((.4, .5, 5), (x, 18.4, z0 + 4.5), YL) for x in np.arange(-16, 27, 4.2)]; s.box((3, 2.2, 4), (1.4, 16.9, z0 + 4.5), M('#8a8c86', .7, 0, 'plain', tile=.5), 0, .06); [s.add(*(lambda g: (g[0], g[1], RS, g[2]))(tube([(1.4 + a, 16, z0 + 4.5 + b), (1.4 + a * 1.1, 9.4, z0 + 4.5 + b)], .05, 4))) for a in (-1, 1) for b in (-2, 2)]; cont(s, 1.4, 6.7, z0 + 4.5, 7, C[0], rz(5), False)
    wreck(s, -29, -2.2, 36, 6, 36, 5.4, 9, -16, name='제3 해운호'); wreck(s, 30, -3.0, 74, 188, 40, 6, 10, 20, '#2a4a5a', '#3a2a28'); wreck(s, -25, -2.4, 128, 132, 32, 5, 8.5, 24, '#4a2a20')
    # 골짜기: 고래 뼈, 무너진 등대, 산호
    for i in range(9): z = 88 + i * 4.4; a = 1.0 - abs(i - 4) * .10; [s.add(*(lambda g: (g[0], g[1], M('#b8b4a0', .8, 0, 'rock', tile=.8), g[2]))(tube([(e * 25.5, -.6, z), (e * 26.5 * (1), 5.5 * a, z + .4), (e * 22.5, 10.5 * a, z + .6), (e * 17.5, 12.6 * a, z + .4)], [.75, .62, .46, .10], 8)), crease=80) for e in (-1, 1)]
    v, f, u = lathe([(3.4, 0), (3.0, 8), (2.5, 17), (3.1, 17.4), (3.1, 18.2), (1.9, 18.3), (1.9, 21.0), (2.5, 21.2), (.001, 23)], 24); V2 = move(v, rz(7), (6, -.6, 137)); s.add(V2, f, M('#a8a69a', .85, 0, 'plain', tile=.3), u, crease=40); v, f, u = lathe([(1.92, 18.5), (1.92, 20.8)], 20); s.add(move(v, rz(7), (6, -.6, 137)), f, G_('#8affea', .95), u); lamp(s, 3.6, 19, 134, .1, 18, 6); [s.add(*(lambda g: (move(g[0], rz(7), (6, -.6, 137)), g[1], M('#8a2a24', .8, 0, 'plain', tile=.3), g[2]))(lathe([(np.interp(y, [0, 8, 17], [3.45, 3.05, 2.55]), y), (np.interp(y + 2.2, [0, 8, 17], [3.45, 3.05, 2.55]), y + 2.2)], 24))) for y in (2.5, 7.5, 12.5)]
    for i in range(46):
        x, z = rs.uniform(-27, 27), rs.uniform(18, 134); d = float(dprt(x, z))
        if d > .5 and (z < 84 and abs(x) < 9.5 or z > 84 and d > 3): continue
        if d < -9: continue
        y = hf(x, z) + max(0, -d - 1) ** 1.25 * .22; coral(s, x, z, y, rs.uniform(1.0, 2.4), ['#c85a4a', '#d8a04a', '#7a4a9a', '#4a9a8a', '#c87a9a'][i % 5], i); i % 5 == 0 and lamp(s, x, y + 1.2, z, .06, 3.0, 6 if i % 2 else 10)
    for i in range(60):
        x, z = rs.uniform(-20, 20), rs.uniform(20, 126); d = float(dprt(x, z))
        if d < -3: continue
        y = hf(x, z); q = rs.rand()
        if q < .4: v, f, u = ball((rs.uniform(.5, 1.5), .016, rs.uniform(.4, 1.1)), (x, y + .035, z), 14); s.add(v, f, M('#0a2a30', .04, .2, 'plain', tile=1), u)
        elif q < .7: rockpile(s, x, z, rs.uniform(.3, .6), y, M('#4a544e', .95, 0, 'rock', tile=.6), i, 2, .6, False)
        else: n = 7; L = rs.uniform(1.2, 3.4); a = rs.uniform(0, 6); v, f, u = tube([(x + sin(a + j * .3) * .15 * j, y + L * j / 6 if False else y + .06 + .03 * sin(j), z + L * j / 6) for j in range(n)], [.05, .10, .12, .12, .10, .07, .02], 5, flat=(1.5, .3)); s.add(v, f, M('#1f4a34', .8, 0, 'cloth', tile=1), u)
    for x, z in ((-18, 96), (18, 118), (-17, 120), (17, 92)): lamp(s, x, 4.2, z, .08, 10, 6)
    return s, hprt


def arc_wall(s, c, r0, y0, y1, m_, a0=-pi, a1=pi, n=65, out=False):
    """둥근 담: 안쪽(또는 바깥)을 본다"""
    A = np.linspace(a0, a1, n); v = np.array([(c[0] + sin(a) * r0, y, c[2] + cos(a) * r0) for y in (y0, y1) for a in A]); f = grid(2, n); q = v[f[0]]; w = np.cross(q[1] - q[0], q[2] - q[0]) @ (V(c[0], q[0][1], c[2]) - q[0]); f = f if (w > 0) != out else f[:, ::-1]; s.m.add(v, f, m_, np.array([(a * r0, y) for y in (y0, y1) for a in A]), smooth=True)


def disc(s, c, r, m_, y=.02, n=56): v, f, u = lathe([(r, y), (.001, y)], n); q = v[f[0]]; s.add(v, f if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0 else f[:, ::-1], m_, v[:, [0, 2]], (c[0], c[1], c[2]))


# ── 11장: 불 꺼진 공항 ── 출발장(-6~60) → 탑승 통로(58~86) → 둥근 전망대(중심 z=104)
def dair(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); b = lambda x, z0, z1: np.minimum(np.minimum(x - np.abs(X), Z - z0), z1 - Z); return np.maximum.reduce([b(13.2, -6, 60), b(4.6, 58, 92), 17.4 - np.hypot(X, Z - 104)])


def plane_(s, x, z, yaw, k=1.0):
    T = ry(yaw); W = M('#c8ccd4', .35, .2, 'plain', tile=.3); BL = M('#1c3a6a', .4, .2, 'plain', tile=.3); put = lambda v, f, m, u=None: s.m.add(move(np.asarray(v) * k, T, (x, 0, z)), f, m, u, crease=60); v, f, u = tube([(0, 4.4, -17), (0, 4.0, -13), (0, 3.6, -6), (0, 3.6, 10), (0, 3.4, 15), (0, 3.0, 18)], [.5, 1.5, 2.1, 2.1, 1.6, .3], 18); put(v, f, W, u); [put(*box((.05, .42, .32), (e * 2.09, 4.1, q), .02)[:2], G_('#ffe8b8', .6) if (q * 7) % 3 < 1.6 else M('#0c1218', .1)) for e in (-1, 1) for q in np.arange(-10, 12, 1.05)]
    for e in (-1, 1): v, f = loft([[(e * 1.6, 3.0, 4.0), (e * 1.6, 3.35, .5), (e * 1.6, 2.9, -3.0)], [(e * 15, 4.0, -5.4), (e * 15, 4.1, -6.2), (e * 15, 3.95, -7.0)]], True, (False, False)); put(v, np.vstack([f, f[:, ::-1]]), W); v, f, u = tube([(e * 5.4, 2.2, 3.4), (e * 5.4, 2.2, -.4)], [1.05, .7], 14); put(v, f, BL, u); v, f = loft([[(e * .4, 5.0, -13.5), (e * .4, 5.15, -15.0), (e * .4, 5.0, -16.6)], [(e * 5.6, 5.4, -17.0), (e * 5.6, 5.45, -17.6), (e * 5.6, 5.4, -18.2)]], True, (False, False)); put(v, np.vstack([f, f[:, ::-1]]), W)
    v, f = loft([[(-.18, 5.2, -11.5), (.18, 5.2, -11.5), (.18, 5.2, -16.5), (-.18, 5.2, -16.5)], [(-.10, 11.4, -16.6), (.10, 11.4, -16.6), (.10, 11.4, -18.8), (-.10, 11.4, -18.8)]]); put(v, f, BL); [put(*tube([(a, 0, b), (a, 2.4, b)], .16, 7)[:2], STEELM) for a, b in ((0, 13), (-2.4, -1), (2.4, -1))]


def airport():
    s = Level(); rs = np.random.RandomState(21); FL = M('#8e929a', .12, 0, 'ashlar', tile=.16); WH = M('#a8acb4', .5, 0, 'plain', tile=.4); GL = M('#0c1a26', .04, .2, 'plain', tile=1); FR = M('#5a606a', .35, .8, 'metal', tile=.8); DK = M('#22252c', .5, .1, 'plain', tile=.6); YW = '#ffd23a'; CP = M('#2a3a5a', .95, 0, 'cloth', tile=.5)
    s.floor(-14, 14, -8, 60, FL, 0, 1.0, bump=0); s.floor(-6, 6, 59.5, 92, CP, 0, 1.0, bump=0); disc(s, (0, 0, 104), 19.4, FL); s.box((29, .4, 70), (0, 10.6, 26), DK)
    for z in np.arange(-6, 61, 5.5):                                                                # 지붕 트러스와 유리벽
        P = [(x, 10.2 - .012 * x * x, z) for x in np.linspace(-14, 14, 11)]; Q = [(x, 8.9 + .004 * x * x, z) for x in np.linspace(-14, 14, 11)]; [s.add(*(lambda g: (g[0], g[1], FR, g[2]))(tube(q, .12, 6))) for q in (P, Q)]; [s.add(*(lambda g: (g[0], g[1], FR, g[2]))(tube([P[i], Q[i + 1 if i % 2 else i - 1 if i else 1]], .06, 5))) for i in range(10)]
        for e in (-1, 1): s.box((.34, 10, .34), (e * 13.7, 5, z), FR, 0, .03); s.box((.08, 9.6, 5.3), (e * 13.9, 5, z + 2.75), GL); s.box((.12, .12, 5.4), (e * 13.8, 3.3, z + 2.75), FR); s.box((.12, .12, 5.4), (e * 13.8, 6.6, z + 2.75), FR)
    [s.block(e * 14.2, 26, 1.2, 70) for e in (-1, 1)]; s.box((28, 10, .5), (0, 5, -7), WH); s.block(0, -7, 28, 1)
    # 전광판: 모두 결항
    s.box((9.4, 3.5, .4), (0, 6.0, 33.4), DK, 0, .05); [s.add(*(lambda g: (g[0], g[1], FR, g[2]))(tube([(q, 7.6, 33.4), (q, 9.2, 33.4)], .05, 5))) for q in (-3.6, 3.6)]
    for i, (t, c) in enumerate((('도쿄   21:40   결항', YW), ('파리   22:15   결항', YW), ('뉴욕   22:50   결항', YW), ('이름 없음   도착', '#ff3a2a'))): sign(s, t, (0, 7.05 - .72 * i, 33.12), 180, .36, c, box=False, glow=1.0, px=16)
    lamp(s, 0, 5.4, 32.0, .16, 5.0, 0)
    for k, z in enumerate((8, 20)):                                                                 # 수속대
        for e in (-1, 1):
            s.box((5.6, 1.15, 1.0), (e * 9.0, .58, z), WH, 0, .05); s.box((5.7, .08, 1.15), (e * 9.0, 1.18, z), DK, 0, .02); s.block(e * 9.0, z, 5.8, 1.4, 0, True); s.box((5.6, .9, .16), (e * 9.0, 3.4, z + .5), M('#1c3a6a', .4, 0, 'plain'), 0, .02); sign(s, f'{"AC"[e > 0]}{k + 1}  수속', (e * 9.0, 3.4, z + .38), 180, .40, '#e8f0ff', box=False, glow=.9); [s.box((.10, 3.0, .10), (e * 9.0 + q * 2.7, 1.9, z + .5), FR) for q in (-1, 1)]; [s.box((.5, .36, .05), (e * 9.0 + q, 1.45, z), G_('#7ab8ff', .8) if rs.rand() < .6 else M('#0a0c10', .1), 180, .01) for q in (-1.6, 0, 1.6)]; lamp(s, e * 9.0, 2.8, z - 1.2, .12, 3.4, 9)
    for z in (27, 40, 46, 52):                                                                       # 의자
        for e in (-1, 1):
            x = e * 7.6; [s.box((.58, .07, .55), (x + q * .66, .46, z), M('#1c1e26', .5, 0, 'leather', tile=3), 0, .02) for q in range(-3, 4)]; [s.box((.58, .55, .07), (x + q * .66, .78, z + .28), M('#1c1e26', .5, 0, 'leather', tile=3), 0, .02, tilt=rx(12)) for q in range(-3, 4)]; s.box((4.7, .08, .10), (x, .36, z), FR); [s.box((.08, .4, .5), (x + q, .2, z), FR) for q in (-2, 0, 2)]; s.block(x, z, 4.8, .9, 0, True)
    for x, z, y, c in ((-3.4, 12, 20, '#a03028'), (2.6, 24, -40, '#2a4a7a'), (4.2, 37, 70, '#3a3a42'), (-2.4, 45, 10, '#5a6a3a'), (10.4, 34, 30, '#7a5a2a'), (-10.8, 33, -20, '#4a3a6a')): s.box((.46, .72, .28), (x, .14 if (x * 7) % 2 < 1 else .38, z), M(c, .5, 0, 'plain', tile=2), y, .05, tilt=rx(90) if (x * 7) % 2 < 1 else None); s.box((.04, .30, .20), (x, .9, z), FR, y) if (x * 7) % 2 >= 1 else None                       # 버려진 가방
    v, f, u = tube([(8.4 * cos(a) * .55 - 0, .42, 0 + 3.4 * sin(a)) for a in np.linspace(0, 2 * pi, 41)], .55, 4, False, flat=(1.0, .3)); s.add(v, f, M('#16181e', .4, .3, 'metal', tile=2), u, (0, 0, 52)) if False else None
    for z in np.arange(-3, 58, 7.2): k = 0 if z < 30 else 1; s.box((5.2, .10, .5), (0, 8.6, z), G_('#dfeaff', 1.0) if (int(z) % 3) else M('#14161c', .3)); int(z) % 3 and lamp(s, 0, 7.6, z, .14, 7.5, 9)
    [lamp(s, e * 12.6, 2.6, z, .14, 3.0, 2) or s.box((.14, .22, .5), (e * 13.4, 2.8, z), G_('#ff2a2a', 1.0)) for e, z in ((-1, 15), (1, 31), (-1, 48), (1, 56))]
    [s.box((8.8, 10.4, .6), (e * 9.4, 5, 60.0), WH) for e in (-1, 1)]; [s.block(e * 9.6, 60.0, 9.2, 1.0) for e in (-1, 1)]; s.box((10.4, 5.4, .6), (0, 7.7, 60.0), WH); sign(s, '탑승구 13', (0, 5.8, 59.6), 180, .80, YW, '#14161c', glow=1.0, light=(11, 3.0))
    # 탑승 통로
    s.box((10.4, .3, 32), (0, 4.4, 75.5), DK)
    for e in (-1, 1):
        s.box((.30, 1.0, 31), (e * 5.0, .5, 75.5), WH); s.box((.08, 2.6, 31), (e * 5.05, 2.3, 75.5), GL); s.box((.34, .8, 31), (e * 5.0, 4.0, 75.5), WH); s.block(e * 5.2, 75.5, .8, 31); [s.box((.22, 3.0, .22), (e * 4.95, 2.4, z), FR) for z in np.arange(61, 92, 3.4)]
    [(s.box((.4, .05, 1.6), (0, 4.2, z), G_('#dfeaff', .9) if i % 2 else G_('#ff3a2a', .9)), lamp(s, 0, 3.7, z, .12, 3.6 if i % 2 else 2.8, 9 if i % 2 else 2)) for i, z in enumerate((64, 70, 76, 82, 88))]
    # 전망대: 둥근 유리, 바깥엔 비행기
    c = (0, 0, 104); arc_wall(s, c, 19.0, -.2, 1.0, WH, -pi + .27, pi - .27); arc_wall(s, c, 19.2, 1.0, 9.4, GL, -pi + .27, pi - .27); arc_wall(s, c, 18.9, 9.2, 10.6, WH)
    for i in range(24):
        a = -pi + .27 + (2 * pi - .54) * i / 23; p = V(sin(a) * 18.9, 5, 104 + cos(a) * 18.9); s.box((.22, 9.6, .30), tuple(p), FR, np.degrees(a)); i % 3 == 1 and lamp(s, sin(a) * 16.4, 7.2, 104 + cos(a) * 16.4, .12, 6.5, 9 if i % 2 else 8)
    v, f, u = lathe([(19.6, 10.4), (12, 11.6), (5, 12.0), (.001, 12.0)], 44); s.add(v, f[:, ::-1], DK, u, c); ring_(s, V(0, 9.6, 104), 0.01, .01, DK, 8) if False else None
    for rr in (5.0, 9.0): v, f, u = tube([(sin(a) * rr, 10.8, 104 + cos(a) * rr) for a in np.linspace(0, 2 * pi, 49)], .10, 6, False); s.add(v, f, G_('#dfeaff', 1.0), u)
    lamp(s, 0, 9.0, 104, .10, 12, 9); v, f, u = tube([(sin(a) * 11.5, .025, 104 + cos(a) * 11.5) for a in np.linspace(0, 2 * pi, 57)], .16, 5, False, flat=(1, .15)); s.add(v, f, M('#1c3a6a', .4), u)
    plane_(s, -30, 44, 78); plane_(s, 32, 16, -98); plane_(s, 6, 142, 150, 1.1); plane_(s, -36, 100, 60)
    s.floor(-70, 70, -30, 170, M('#1c1e24', .7, 0, 'dirt', tile=.3), -.35, 6.0, bump=0) if False else s.box((150, .1, 210), (0, -.5, 70), M('#1c1e24', .7, 0, 'dirt', tile=.3)); [s.box((.3, .12, .3), (e * 24, -.38, z), G_('#3a8aff' if e < 0 else '#ff9a3a', 1.0)) for e in (-1, 1) for z in range(-20, 160, 9)]
    return s, None


# ── 12장: 문 닫은 놀이공원 ── 들머리(-6~10) → 회전목마 길(10~92) → 큰 천막(중심 z=112)
def hprk(X, Z): return .10 * fbm2(X, Z, .10, 3, 6) * np.clip((94 - np.asarray(Z, float)) / 6, 0, 1)
def dprk(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); b = lambda x, z0, z1, c=0: np.minimum(np.minimum(x - np.abs(X - c), Z - z0), z1 - Z); return np.maximum.reduce([b(6.4, -7, 98), b(12.5, 22, 82), 17.4 - np.hypot(X, Z - 112)])


def horse_(s, p, yaw, col, k=1.0):
    T = ry(yaw); B_ = M(col, .35, 0, 'plain', tile=2); gd = M('#b8923e', .3, 1, 'metal', tile=3); put = lambda v, f, m, u=None: s.m.add(move(np.asarray(v) * k, T, p), f, m, u, crease=80); v, f, u = tube([(0, 0, -.62), (0, .03, -.3), (0, -.02, .2), (0, .10, .52), (0, .42, .74), (0, .62, .82)], [.10, .24, .22, .22, .13, .11], 11); put(v, f, B_, u); v, f, u = tube([(0, .64, .78), (0, .56, 1.0), (0, .48, 1.14)], [.12, .085, .055], 9); put(v, f, B_, u); [put(*tube([(e * .10, -.10, z), (e * .12, -.42, z + q), (e * .12, -.70, z + q * .2)], [.075, .05, .045], 7)[:2], B_) for e, z, q in ((-1, .42, .30), (1, .42, .12), (-1, -.42, -.10), (1, -.42, -.28))]; v, f, u = tube([(0, .05, -.62), (0, .0, -.84), (0, -.40, -.90)], [.05, .08, .01], 7); put(v, f, M('#1a1418', .8), u); v, f = box((.30, .10, .42), (0, .22, -.02), .04); put(v, f, M('#7a1c24', .5, 0, 'leather', tile=3)); v, f, u = tube([(0, -1.2, 0), (0, 2.2, 0)], .035, 7); put(v, f, gd, u)


def park():
    s = Level(); rs = np.random.RandomState(33); GD = M('#4a4a50', .7, 0, 'cobble', tile=.4); ST = M('#4a4e5a', .4, .8, 'metal', tile=1); RD, IV = '#7a1c22', '#b8ac94'; WD = M('#3a2a20', .85, 0, 'planks', tile=.8); hf = lambda x, z: float(hprk(x, z)); gd = M('#b8923e', .35, 1, 'metal', tile=2)
    terrain(s, -40, 40, -14, 140, lambda X, Z: hprk(X, Z) + np.clip(-dprk(X, Z) - 2, 0, 4) * .10, GD, 1.6, lambda X, Z: np.where((dprk(X, Z) > -.5)[..., None], np.array([.95, .95, 1.0]), np.array([.40, .52, .40])))
    def tent(x, z, r, h, c1, c2, wall=2.2, n=24, light=0):
        for i in range(n):
            a0, a1 = 2 * pi * i / n, 2 * pi * (i + 1) / n; P = lambda a, rr, y: (x + sin(a) * rr, y, z + cos(a) * rr); m_ = M(c1 if i % 2 else c2, .9, 0, 'cloth', tile=1); q = [P(a0, r, 0), P(a1, r, 0), P(a1, r, wall), P(a0, r, wall), P(a0, r * 1.06, wall), P(a1, r * 1.06, wall), P(a1, r * .45, wall + h * .42), P(a0, r * .45, wall + h * .42), P(a0, .05, wall + h)]; f = np.array([(0, 1, 2), (0, 2, 3), (4, 5, 6), (4, 6, 7), (7, 6, 8)]); s.m.add(np.array(q), np.vstack([f, f[:, ::-1]]), m_, None, crease=30)
        v, f, u = tube([(x, wall + h, z), (x, wall + h + 1.4, z)], .05, 5); s.add(v, f, gd, u); s.block(x, z, r * 1.7, r * 1.7, 45)
    # 들머리: 웃는 얼굴 아치
    for e in (-1, 1): s.box((1.6, 6.4, 1.6), (e * 6.6, 3.1, 4), M('#5a5a6a', .8, 0, 'plain', tile=.6), 0, .08); s.block(e * 6.6, 4, 1.8, 1.8); [s.box((1.7, .5, 1.7), (e * 6.6, y, 4), M(RD, .7, 0, 'plain'), 0, .03) for y in (1.2, 2.6, 4.0)]; lamp(s, e * 5.2, 3.2, 3.0, .16, 3.0, 0)
    v, f = loft([[(cos(a) * r0, 6.0 + sin(a) * r0 * .62, z_) for r0, z_ in ((7.4, 3.4), (7.4, 4.6), (5.6, 4.6), (5.6, 3.4))] for a in np.linspace(0, pi, 25)]); s.add(v, f, M(RD, .7, 0, 'plain', tile=.6)); sign(s, '꿈나라 놀이공원', (0, 9.0, 3.3), 180, .85, '#ffb04a', box=False, glow=.75, light=(0, 3.0)); [s.add(*(lambda g: (g[0], g[1], G_('#ffd88a', .95) if rs.rand() < .6 else M('#3a342c', .5), g[2]))(ball((.11, .11, .11), (cos(a) * 6.5, 6.0 + sin(a) * 6.5 * .62, 3.3), 8))) for a in np.linspace(.05, pi - .05, 27)]
    # 회전목마
    C = V(-19.5, 0, 44) ; v, f, u = lathe([(.001, .5), (6.4, .5), (6.6, .3), (6.6, -.2)], 36); s.add(v, f[:, ::-1], WD, u, tuple(C)); s.block(C[0], C[2], 10.6, 10.6, 45); v, f, u = lathe([(1.0, .5), (1.0, 5.2)], 18); s.add(v, f, M('#8a7a5a', .4, .6, 'metal', tile=1), u, tuple(C))
    for i in range(18): a0, a1 = 2 * pi * i / 18, 2 * pi * (i + 1) / 18; P = lambda a, r, y: tuple(C + V(sin(a) * r, y, cos(a) * r)); q = np.array([P(a0, 7.0, 4.8), P(a1, 7.0, 4.8), P(a0, .1, 7.4), P(a0, 7.0, 4.2), P(a1, 7.0, 4.2)]); f = np.array([(0, 1, 2), (3, 4, 1), (3, 1, 0)]); s.m.add(q, np.vstack([f, f[:, ::-1]]), M(RD if i % 2 else IV, .8, 0, 'cloth', tile=1), None, crease=20); s.add(*(lambda g: (g[0], g[1], G_('#ffc86a', 1.0) if rs.rand() < .7 else M('#3a342c', .5), g[2]))(ball((.12, .12, .12), P(a0, 7.05, 4.1), 8)))
    for i in range(9): a = 2 * pi * i / 9; horse_(s, tuple(C + V(sin(a) * 4.9, 1.5 + .3 * sin(i * 2.2), cos(a) * 4.9)), np.degrees(a) + 90, ['#d8d0c4', '#3a3038', '#8a5a4a'][i % 3])
    lamp(s, -13.0, 3.4, 42, .14, 8.0, 0); lamp(s, -13.4, 3.4, 48, .14, 6.0, 11)
    # 대관람차
    W = V(26, 15.5, 62); [s.add(*(lambda g: (g[0], g[1], ST, g[2]))(tube([tuple(W + V(q, sin(a) * 13, cos(a) * 13)) for a in np.linspace(0, 2 * pi, 49)], .17, 6, False))) for q in (-.9, .9)]
    for i in range(16):
        a = 2 * pi * i / 16; p = W + V(0, sin(a) * 13, cos(a) * 13); [s.add(*(lambda g: (g[0], g[1], ST, g[2]))(tube([tuple(W + V(q, 0, 0)), tuple(p + V(q, 0, 0))], .07, 4))) for q in (-.9, .9)]; v, f, u = lathe([(.001, .4), (.9, .1), (1.0, -.1), (1.0, -1.2), (.7, -1.7), (.001, -1.75)], 12); s.add(v, f[:, ::-1], M(['#7a2a2a', '#2a4a6a', '#6a5a2a', '#3a5a3a'][i % 4], .6, .2, 'plain', tile=1), u, tuple(p - V(0, .5, 0))); i % 3 == 0 and s.add(*(lambda g: (g[0], g[1], G_('#ff9a4a', .9), g[2]))(ball((.16, .16, .16), tuple(p), 8)))
    [s.add(*(lambda g: (g[0], g[1], ST, g[2]))(tube([tuple(W + V(q * 1.3, 0, 0)), (26 + q * 2.6, 0, 62 + e * 6.5)], .26, 7))) for q in (-1, 1) for e in (-1, 1)]
    # 롤러코스터 레일
    P = [(-30 + 3.4 * i, 8 + 5 * sin(i * .62) + 2.4 * sin(i * .27 + 1), 82 + 7 * sin(i * .33)) for i in range(20)]; [s.add(*(lambda g: (g[0], g[1], M('#6a2a2a', .5, .6, 'metal', tile=1), g[2]))(tube([(x, y, z + q) for x, y, z in P], .13, 6))) for q in (-.6, .6)]; [s.add(*(lambda g: (g[0], g[1], ST, g[2]))(tube([(x, 0, z), (x, y, z)], .14, 5))) for i, (x, y, z) in enumerate(P) if i % 2 == 0 and abs(x) > 7]
    # 우리: 창살 안에 갇힌 것들
    CG = ((-10.4, 28, 90), (10.6, 32, -90), (-10.6, 62, 90), (10.4, 56, -90), (10.6, 72, -90), (-10.4, 74, 90))
    for x, z, yw in CG:
        y = hf(x, z); s.box((3.4, .22, 5.0), (x, y + .5, z), WD, 0, .03); s.box((3.5, .3, 5.1), (x, y + 3.5, z), M(RD, .7, 0, 'planks', tile=1), 0, .04); [s.add(*(lambda g: (g[0], g[1], ST, g[2]))(tube([(x + a, y + .6, z + b), (x + a, y + 3.4, z + b)], .045, 6))) for a, b in [(q, e * 2.4) for q in np.linspace(-1.6, 1.6, 8) for e in (-1, 1)] + [(e * 1.62, q) for q in np.linspace(-2.2, 2.2, 10) for e in (-1, 1)]]
        for b in (-1.7, 1.7):
            for e in (-1, 1): v, f, u = tube([(x + e * 1.8, y + .42 + .42 * sin(a), z + b + .42 * cos(a)) for a in np.linspace(0, 2 * pi, 19)], .06, 6, False); s.add(v, f, M('#8a6a2a', .5, 0, 'planks', tile=1), u)
        s.block(x, z, 3.8, 5.4); lamp(s, x - np.sign(x) * 2.4, y + 2.6, z, .10, 2.6, 3)
    # 놀이 천막과 좌판
    for x, z, r, h, c in ((-11.6, 12, 3.6, 3.4, '#2a3a5a'), (12.0, 14, 3.8, 3.6, '#5a4a1c'), (15.4, 44, 3.4, 3.2, RD)): tent(x, z, r, h, c, IV, 2.2, 16); lamp(s, x - np.sign(x) * (r + .8), 2.0, z, .10, 2.8, 0)
    for i, z in enumerate(np.arange(14, 94, 8.0)):
        for e in (-1, 1): x = e * (6.9 if not 22 < z < 82 else 7.2); y = hf(x, z); v, f, u = tube([(x, y, z), (x, y + 4.0, z)], .06, 7); s.add(v, f, ST, u); s.add(*(lambda g: (g[0], g[1], G_('#ffc86a', .95) if (i + (e > 0)) % 3 else M('#3a342c', .5), g[2]))(ball((.20, .20, .20), (x, y + 4.15, z), 10))); (i + (e > 0)) % 3 and lamp(s, x, y + 3.7, z, .10, 3.6, 0); s.block(x, z, .3, .3, 0, True)
        a, b = V(-7, 4.1, z), V(7, 4.1, z); Q = [a + (b - a) * t + V(0, .9 - 3.6 * t * (1 - t), 0) for t in np.linspace(0, 1, 13)]; v, f, u = tube(Q, .012, 4); s.add(v, f, ST, u); [s.add(*(lambda g: (g[0], g[1], G_(['#ff5a3a', '#ffd05a', '#5a9aff', '#6aff9a'][(j + i) % 4], .9) if rs.rand() < .62 else M('#2a2a2e', .5), g[2]))(ball((.075, .10, .075), tuple(q), 7))) for j, q in enumerate(Q[1:-1])]
    for x, z in ((3.6, 36), (-4.2, 52), (4.8, 66), (-3.0, 80)): s.box((1.5, .5, .5), (x, hf(x, z) + .28, z), WD, rs.uniform(-40, 40), .03); s.block(x, z, 1.6, .7, 0, True)
    # 큰 천막: 안쪽
    c = (0, 0, 112); disc(s, c, 19.6, M('#6a5034', .95, 0, 'dirt', tile=.35), .05); n = 28
    for i in range(n):
        a0, a1 = -pi + 2 * pi * i / n, -pi + 2 * pi * (i + 1) / n; P = lambda a, r, y: (sin(a) * r, y, 112 + cos(a) * r); m_ = M(RD if i % 2 else IV, .9, 0, 'cloth', tile=.7); q = np.array([P(a0, 19.4, 0), P(a1, 19.4, 0), P(a1, 19.4, 6.4), P(a0, 19.4, 6.4), P(a1, 9, 10.6), P(a0, 9, 10.6), P(a0, .4, 16.5), P(a1, .4, 16.5)]); f = [(3, 2, 4), (3, 4, 5), (5, 4, 7), (5, 7, 6)]; abs((a0 + a1) / 2) < pi - .36 and f.extend([(0, 1, 2), (0, 2, 3)]); f = np.array(f); s.m.add(q, np.vstack([f, f[:, ::-1]]), m_, None, crease=30)
    for i in range(6): a = pi / 6 + i * pi / 3; x, z = sin(a) * 15.6, 112 + cos(a) * 15.6; v, f, u = tube([(x, 0, z), (x, 9, z)], .20, 8); s.add(v, f, M(RD, .6, 0, 'planks', tile=1), u); s.block(x, z, .5, .5); lamp(s, x * .9, 4.8, 112 + (z - 112) * .9, .16, 7.0, 0 if i % 2 else 11); s.add(*(lambda g: (g[0], g[1], G_('#ffc86a', 1.0), g[2]))(ball((.26, .26, .26), (x * .955, 5.2, 112 + (z - 112) * .955), 10)))
    for rr, y in ((13.6, .24),): v, f, u = tube([(sin(a) * rr, y, 112 + cos(a) * rr) for a in np.linspace(-pi + .34, pi - .34, 61)], .22, 6, True, flat=(1, .9)); s.add(v, f, M(RD, .6, 0, 'plain', tile=1), u)
    for i in range(11): a = -2.2 + .44 * i; links_(s, [(sin(a) * 8, 10.9, 112 + cos(a) * 8), (sin(a) * 9, 7.4, 112 + cos(a) * 9), (sin(a) * 8.6, 5.6 + (i % 3) * .5, 112 + cos(a) * 8.6)], .07, ST)
    lamp(s, 0, 10.4, 112, .10, 15, 11); return s, hprk


def links_(s, P, r, mat):
    P = [np.array(p, float) for p in P]; c = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(P, P[1:])])]); at = lambda t: np.array([np.interp(t, c, [p[k] for p in P]) for k in range(3)]); n = int(c[-1] / (r * 2.8))
    for i in range(n): t = c[-1] * (i + .5) / n; q = at(t); d = nz(at(min(c[-1], t + .02)) - at(max(0, t - .02))); a = nz(np.cross(d, V(.13, .2, 1))); a = a if i % 2 else np.cross(d, a); v, f, u = tube([q + d * cos(h) * r * 1.7 + a * sin(h) * r for h in np.linspace(0, 2 * pi, 8)], r * .34, 4, False); s.add(v, f, mat, u)


def face_up(v, f): v = np.asarray(v, float); g = f[len(f) // 2]; return f if np.cross(v[g[1]] - v[g[0]], v[g[2]] - v[g[0]])[1] > 0 else np.asarray(f)[:, ::-1]


# ── 13장: 겨울 성 하르덴 ── 다리(-6~34) → 성문 안뜰(32~74) → 알현실(72~128, 둥근 끝 중심 z=110)
def hkee(X, Z): return np.where(np.asarray(Z, float) < 74, .05 * fbm2(X, Z, .16, 3, 5), 0.0)
def dkee(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); b = lambda x, z0, z1: np.minimum(np.minimum(x - np.abs(X), Z - z0), z1 - Z); return np.maximum.reduce([b(4.3, -7, 40), b(14.0, 37, 72), b(4.0, 70, 80), b(9.0, 77, 110), 15.4 - np.hypot(X, Z - 110)])


def torch(s, x, y, z, k=.5, l=3.4, c=0): v, f, u = lathe([(.03, -.7), (.05, -.1), (.16, .10), (.12, .10), (.001, .02)], 9); s.add(v, f, M('#2a2622', .5, .8, 'metal', tile=2), u, (x, y, z)); lamp(s, x, y + .22, z, k, l, c)


def banner(s, x, y, z, yaw, w, h, col, em='#d8aa4a'):
    n, k = 9, 7; T = ry(yaw); v = np.array([tuple(T @ V((j / (k - 1) - .5) * w, -h * i / (n - 1) - (.35 * w * (1 - abs(j / (k - 1) - .5) * 2) if i == n - 1 else 0), .07 * sin(j * 1.9 + i * .7) * i / n) + V(x, y, z)) for i in range(n) for j in range(k)]); f = grid(n, k); s.m.add(np.vstack([v, v]), np.vstack([f, f[:, ::-1] + len(v)]), M(col, .9, 0, 'cloth', tile=1), None, crease=70); q = [(0, .5), (.35, 0), (0, -.5), (-.35, 0)]; p = np.array([tuple(T @ V(a * w * .5, -h * .42 + b * w * .62, .10) + V(x, y, z)) for a, b in q]); s.m.add(p, np.array([(0, 3, 1), (1, 3, 2), (0, 1, 3), (1, 2, 3)]), M(em, .3, .9, 'metal', tile=2), None, crease=10)


def keep():
    s = Level(); rs = np.random.RandomState(44); ST = M('#7a8494', .8, 0, 'ashlar', tile=.35); SD = M('#5a6472', .85, 0, 'ashlar', tile=.4); SN = M('#dfe8f2', .8, 0, 'plain', tile=.5); FL = M('#8a93a2', .6, 0, 'cobble', tile=.4); GO = M('#d8aa4a', .22, 1, 'metal', tile=1); MB = M('#c8ccd6', .16, 0, 'ashlar', tile=.22); RF = M('#2a3a5a', .8, 0, 'roof', tile=.6); WD = M('#3a2a20', .8, 0, 'planks', tile=.7); BL = '#23407a'
    def tower(x, z, r, h, hr=None, lit=True):
        v, f, u = lathe([(r * 1.12, -8), (r * 1.06, .6), (r, 1.0), (r * .97, h), (r * 1.18, h + .8), (r * 1.18, h + 2.0), (r * 1.02, h + 2.0), (r * 1.02, h + 1.2), (.001, h + 1.2)], 22); s.add(v, f, ST, u, (x, 0, z)); [s.box((r * .42, .9, .5), (x + sin(a) * r * 1.10, h + 2.3, z + cos(a) * r * 1.10), ST, np.degrees(a), .04) for a in np.linspace(0, 2 * pi, 11)[:-1]]; hr = hr or r * 2.6; v, f, u = lathe([(r * 1.25, h + 2.9), (r * .62, h + 2.9 + hr * .5), (.02, h + 2.9 + hr)], 22); s.add(v, f, RF, u, (x, 0, z)); v, f, u = lathe([(r * 1.27, h + 2.92), (r * 1.0, h + 2.9 + hr * .20), (r * 1.02, h + 2.9 + hr * .17)], 22); s.add(v, f, SN, u, (x, 0, z)); s.block(x, z, r * 1.8, r * 1.8, 45)
        lit and [s.box((.5, 1.3, .3), (x + sin(a) * r * .99, y, z + cos(a) * r * .99), G_('#ffb45a', .8), np.degrees(a), .04) for a, y in ((pi, h * .5), (pi - .8, h * .72), (pi + .9, h * .3))]
    # 다리
    s.floor(-4.6, 4.6, -12, 40, FL, 0, 1.0, bump=.05); s.box((11, 3.0, 54), (0, -1.62, 14), SD, 0, .1)
    for e in (-1, 1):
        for z in np.arange(-10, 36, 3.1): s.box((.7, 1.1, 2.0), (e * 4.95, .5, z), ST, 0, .05); s.box((.8, .16, 2.1), (e * 4.95, 1.12, z), SN, 0, .05)
        for z in (-2, 10, 22): s.box((1.3, 3.4, 1.3), (e * 5.1, 1.2, z), ST, 0, .06); s.box((1.4, .2, 1.4), (e * 5.1, 3.0, z), SN, 0, .06); torch(s, e * 4.6, 3.6, z, .42, 3.6)
        for z in (0, 16, 32): s.box((3, 26, 5), (e * 3.4, -15, z), SD, 0, .2)
    # 성문
    for e in (-1, 1): tower(e * 8.4, 37, 3.4, 13); s.box((26, 11, 2.6), (e * 24.5, 5, 38), ST, 0, .08); s.box((26.2, .3, 2.8), (e * 24.5, 10.7, 38), SN, 0, .05); s.block(e * 24.5, 38, 26, 3.2); s.box((1.4, 7, 3.2), (e * 5.2, 3.4, 37.4), ST, 0, .06); banner(s, e * 8.4, 11.4, 33.4, 180, 2.0, 6.0, BL); torch(s, e * 4.9, 3.4, 35.4, .55, 5.0)
    A = np.linspace(0, pi, 17); v, f = loft([[(cos(a) * 4.6, 5.0 + sin(a) * 2.6, 35.8), (cos(a) * 4.6, 5.0 + sin(a) * 2.6, 39.0), (cos(a) * 5.6, 5.0 + sin(a) * 3.6, 39.0), (cos(a) * 5.6, 5.0 + sin(a) * 3.6, 35.8)] for a in A]); s.add(v, f, ST); s.box((13, 5, 3.0), (0, 11.2, 37.4), ST, 0, .06); s.box((13.2, .3, 3.2), (0, 13.8, 37.4), SN, 0, .05); [s.box((.16, 2.6, .16), (x, 7.4 if abs(x) < 3 else 6.4, 37.4), M('#2a2a30', .4, .9, 'metal', tile=2)) for x in np.linspace(-4.0, 4.0, 11)]
    # 안뜰
    s.floor(-15, 15, 38.5, 73, FL, 0, 1.0, bump=.05); [(s.box((2.4, 10, 36), (e * 16.4, 4.6, 56), ST, 0, .08), s.box((2.6, .3, 36.2), (e * 16.4, 9.8, 56), SN, 0, .05), s.block(e * 16.4, 56, 3.0, 36), tower(e * 16.6, 74, 3.6, 17)) for e in (-1, 1)]
    gm = M('#e8b850', .38, .30, 'metal', tile=2, glow=.10); CL = stage.clips(); pose_ = lambda q: CL.get(q) or CL.get('k_idle') or list(CL.values())[0]
    for i, (x, z, y) in enumerate(((-9.6, 46, 60), (10.4, 45, -80), (-11.4, 55, 100), (11.2, 58, -60), (-9.0, 65, 150), (9.4, 66, -140), (-4.8, 69.4, 180), (5.0, 69.2, 180), (0, 57.5, 180))): frozen(s, 'soldier', pose_(['f_idle', 'guard', 'die', 'k_idle', 'hit', 'f_idle', 'guard', 'guard', 'k_idle'][i]), (x, 0 if i < 8 else 1.05, z), y, 1.0 if i < 8 else 1.35, 1500, gm); s.block(x, z, .8, .8, 0, True)
    v, f, u = lathe([(2.6, 0), (2.5, .5), (1.9, .55), (1.8, 1.0), (.001, 1.05)], 24); s.add(v, f, ST, u, (0, 0, 57.5)); s.block(0, 57.5, 4.4, 4.4, 45); [torch(s, x, 2.9, z, .5, 5.0) for x, z in ((-15.0, 48), (15.0, 48), (-15.0, 63), (15.0, 63))]; [banner(s, e * 15.1, 8.6, z, -90 * e, 1.7, 5.0, BL) for e in (-1, 1) for z in (43, 55.5, 69)]
    for i in range(26): x, z = rs.uniform(-13.5, 13.5), rs.uniform(-4, 71); x = x if z > 39 else float(np.sign(x)) * rs.uniform(3.4, 4.2); r_ = rs.uniform(.5, 1.5); v, f, u = ball((r_, r_ * .20, r_ * rs.uniform(.6, 1.2)), (x, .0, z), 10); s.add(v, f, SN, u)
    # 알현실 앞면과 안쪽
    [s.box((14.5, 17, 2.0), (e * 11.6, 8, 74.2), ST, 0, .08) for e in (-1, 1)]; [s.block(e * 11.6, 74.2, 14.6, 2.6) for e in (-1, 1)]; s.box((9.4, 10.4, 2.0), (0, 11.4, 74.2), ST, 0, .08); v, f, u = lathe([(3.2, -.2), (3.2, .2), (2.7, .2), (2.7, -.2)], 40); s.add(move(v, rx(90)), f, GO, u, (0, 11.2, 73.1)); v, f, u = lathe([(2.7, .06), (.001, .06)], 40); s.add(move(v, rx(-90)), f, G_('#6a9aff', .55), u, (0, 11.2, 73.12)); [s.add(*(lambda g: (g[0], g[1], GO, g[2]))(tube([(0, 11.2, 72.95), (sin(a) * 2.7, 11.2 + cos(a) * 2.7, 72.95)], .07, 5))) for a in np.linspace(0, 2 * pi, 13)[:-1]]; [banner(s, e * 6.6, 14, 73.0, 180, 2.2, 8.4, BL) for e in (-1, 1)]; lamp(s, 0, 9.4, 71, .1, 5, 1); [torch(s, e * 4.8, 3.2, 72.6, .5, 4.4) for e in (-1, 1)]
    s.floor(-10, 10, 73, 106, MB, 0, 1.0, bump=0); disc(s, (0, 0, 110), 17.4, MB, .015); s.box((3.2, .03, 44), (0, .03, 96), M('#2a4a8a', .9, 0, 'cloth', tile=1)); [s.box((.16, .035, 44), (e * 1.62, .035, 96), GO) for e in (-1, 1)]
    for e in (-1, 1):
        s.box((1.2, 14, 24), (e * 10.8, 7, 86), ST); s.block(e * 10.8, 86, 1.8, 24)
        for z in (78.5, 84.5, 90.5, 96.5): column(s, e * 7.8, z, 12.5, .62, MB, GO); torch(s, e * 7.0, 3.0, z, .34, 4.4, 11); s.box((.2, 6.4, 1.8), (e * 10.15, 7.6, z + 3 if z < 96 else z), G_('#5a86d8', .5), 0, .03)
    arc_wall(s, (0, 0, 110), 17.0, -.1, 14, ST, -pi + .72, pi - .72, 57)
    for i in range(9): a = -1.9 + 3.8 * i / 8; column(s, sin(a) * 15.6, 110 + cos(a) * 15.6, 12.5, .55, MB, GO); i < 8 and (s.box((1.7, 7.0, .2), (sin(a + .2375) * 16.75, 7.0, 110 + cos(a + .2375) * 16.75), G_('#5a86d8', .55), np.degrees(a + .2375), .03), lamp(s, sin(a + .2375) * 13.6, 6.4, 110 + cos(a + .2375) * 13.6, .10, 5.0, 1 if i % 2 else 11))
    v, f, u = lathe([(17.6, 13.8), (12, 16.6), (5, 18.4), (.001, 18.8)], 40); s.add(v, f[:, ::-1], SD, u, (0, 0, 110)); s.box((22, .5, 34), (0, 14.2, 90), SD); [s.box((21, .7, .7), (0, 13.6, z), WD, 0, .04) for z in (81.5, 87.5, 93.5)]
    for i in range(3): v, f, u = lathe([(5.2 - i * 1.1, .28 * i), (5.2 - i * 1.1, .28 * i + .28), (.001, .28 * i + .28)], 36); s.add(v, f if True else f, MB, u, (0, 0, 122.6))
    s.block(0, 122.8, 7, 6); s.box((2.2, .5, 1.8), (0, 1.3, 123.4), GO, 0, .06); s.box((2.4, 4.6, .4), (0, 3.2, 124.4), GO, 0, .06); [s.box((.36, 1.0, 1.7), (e * 1.1, 1.8, 123.4), GO, 0, .05) for e in (-1, 1)]; [s.add(*(lambda g: (g[0], g[1], GO, g[2]))(tube([(sin(a) * .9, 5.2 + cos(a) * .4, 124.4), (sin(a) * (3.0 if i % 2 else 2.2), 5.4 + cos(a) * (3.0 if i % 2 else 2.2), 124.4)], [.13, .01], 6))) for i, a in enumerate(np.linspace(-1.5, 1.5, 13))]; lamp(s, 0, 5.4, 121.4, .12, 9, 11)
    for i, (x, z) in enumerate(((-12, 104), (12, 104), (-12.6, 114), (12.6, 114))): frozen(s, 'soldier', pose_('guard'), (x, 0, z), -np.degrees(np.arctan2(x, z - 110)) + 180, 1.0, 1500, gm); s.block(x, z, .8, .8, 0, True)
    for i in range(16): a = rs.uniform(-2.4, 2.4); r_ = rs.uniform(42, 78); x, z = sin(a) * r_, 40 + cos(a) * r_ * 1.4; h = rs.uniform(18, 46); v, f, u = lathe([(h * .9, -12), (h * .5, h * .35), (h * .2, h * .75), (.01, h)], 7); s.add(v, f, M('#4a5668', .9, 0, 'rock', tile=.06), u, (x, -14, z), crease=20); v, f, u = lathe([(h * .30, h * .62), (h * .2, h * .76), (.01, h * 1.01)], 7); s.add(v, f, SN, u, (x, -13.9, z), crease=20)
    return s, hkee


# ── 14장: 대륙 횡단 열차 ── 식당칸(-4~26) → 이음새 → 화물칸(31~64, 지붕 없음) → 이음새 → 전투 갑판(69~103)
def dtra(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); b = lambda x, z0, z1: np.minimum(np.minimum(x - np.abs(X), Z - z0), z1 - Z); return np.maximum.reduce([b(5.0, -5, 26.4), b(1.7, 25, 33), b(6.0, 31, 64), b(1.7, 62, 71), b(8.6, 69, 103)])


def train():
    s = Level(); rs = np.random.RandomState(55); IR = M('#3a404c', .42, .8, 'metal', tile=.6); IR2 = M('#2a2e38', .5, .7, 'metal', tile=.7); BR = M('#b8883a', .28, 1, 'metal', tile=2); WD = M('#5a2e1c', .32, 0, 'planks', tile=.6); WD2 = M('#3a1c12', .4, 0, 'planks', tile=.6); CP = M('#5a1a22', .95, 0, 'cloth', tile=.6); GL = M('#0a1622', .04, .2, 'plain', tile=1); VE = M('#2a4a3a', .8, 0, 'cloth', tile=2); PL = M('#4a4e58', .5, .7, 'metal', tile=.9); SN = M('#dfe8f2', .8, 0, 'plain', tile=.5); RD = M('#7a1c1c', .5, .4, 'metal', tile=.6)
    def chassis(z0, z1, w):
        L = z1 - z0; c = (z0 + z1) / 2; s.box((w * 2 + .8, .7, L), (0, -.37, c), IR2, 0, .05); s.box((w * 1.3, .9, L - 1), (0, -1.1, c), IR2)
        for z in np.arange(z0 + 2.4, z1 - 1, 4.4):
            for e in (-1, 1): v, f, u = lathe([(.001, -.22), (.95, -.22), (1.12, -.14), (1.0, .0), (1.0, .22), (.001, .22)], 20); s.add(move(v, rz(90 * e)), f, M('#4a4e56', .35, .9, 'metal', tile=1), u, (e * w * .74, -1.7, z))
        for e in (-1, 1): s.box((.24, 1.2, L - .4), (e * (w + .45), -.2, c), RD, 0, .04); [s.box((.10, .10, .10), (e * (w + .60), .1, z), BR, 0, .02) for z in np.arange(z0 + .8, z1, 1.1)]
    # 식당칸
    chassis(-6, 26.6, 5.2); s.floor(-5.3, 5.3, -6, 26.6, WD, 0, 1.0, bump=0); s.box((3.0, .02, 32), (0, .012, 10.4), CP); [s.box((.10, .025, 32), (e * 1.52, .014, 10.4), BR) for e in (-1, 1)]
    for e in (-1, 1):
        s.box((.4, 1.2, 32.6), (e * 5.3, .6, 10.3), WD2, 0, .02); s.box((.36, 2.0, 32.6), (e * 5.36, 4.1, 10.3), WD2, 0, .02); s.block(e * 5.6, 10.3, 1.0, 34)
        for i, z in enumerate(np.arange(-3.4, 26, 4.2)):
            s.box((.10, 2.0, 3.0), (e * 5.42, 2.2, z), GL); s.box((.44, 2.1, 1.1), (e * 5.3, 2.15, z + 2.1), WD, 0, .02); [s.add(*(lambda g: (g[0], np.vstack([g[1], g[1][:, ::-1]]), CP, g[2]))(tube([(e * 5.06, 3.1, z + q * 1.4), (e * 5.02, 2.2, z + q * 1.25), (e * 5.06, 1.3, z + q * 1.42)], .13, 6, False))) for q in (-1, 1)]
            s.box((1.7, .07, 1.2), (e * 3.9, .82, z), M('#e8e2d4', .7, 0, 'cloth', tile=2), 0, .02); s.box((.12, .8, .12), (e * 3.9, .4, z), BR); s.block(e * 3.9, z, 1.6, 2.6, 0, True); [s.box((1.3, .5, .55), (e * 3.95, .32, z + q * 1.15), VE, 0, .08) for q in (-1, 1)]; [s.box((1.3, .9, .18), (e * 3.95, .85, z + q * 1.46), VE, 0, .06) for q in (-1, 1)]; v, f, u = lathe([(.10, .86), (.03, .9), (.03, 1.04), (.13, 1.08), (.10, 1.30), (.001, 1.32)], 12); s.add(v, f, G_('#ffd08a', .95), u, (e * 4.3, 0, z)); i % 2 == 0 and lamp(s, e * 4.0, 1.5, z, .08, 2.4, 11)
    A = np.linspace(-1.25, 1.25, 15); v = np.array([(sin(a) * 5.7, 3.4 + cos(a) * 2.6, z) for z in (-6, 26.6) for a in A]); f = grid(2, 15); g = f[7]; f = f if np.cross(v[g[1]] - v[g[0]], v[g[2]] - v[g[0]])[1] < 0 else f[:, ::-1]; s.m.add(v, np.vstack([f, f[:, ::-1]]), WD2, None, smooth=True); [s.add(*(lambda q: (q[0], q[1], BR, q[2]))(tube([(sin(a) * 5.55, 3.4 + cos(a) * 2.5, z) for a in A], .07, 5))) for z in np.arange(-4, 26.6, 4.2)]
    for z in (0.8, 9.2, 17.6, 24.0): v, f, u = lathe([(.001, .30), (.5, .22), (.62, .0), (.36, -.16), (.001, -.2)], 18); s.add(v, f[:, ::-1], G_('#ffe2b0', 1.0), u, (0, 5.3, z)); s.add(v, f, G_('#ffe2b0', 1.0), u, (0, 5.3, z)); lamp(s, 0, 4.7, z, .12, 5.0, 11)
    s.box((11, 6, .4), (0, 3, -6.0), WD2); s.block(0, -6, 11, .8); [s.box((3.7, 4.4, .4), (e * 3.7, 2.2, 26.6), WD2) for e in (-1, 1)]; [s.block(e * 3.75, 26.6, 3.8, .8) for e in (-1, 1)]; s.box((3.8, 2.4, .4), (0, 4.6, 26.6), WD2); sign(s, '화물칸', (0, 3.7, 26.3), 180, .34, '#ffd27a', '#1a1010', glow=.9)
    # 이음새
    for z in (29.0, 66.5):
        s.box((4.2, .3, 5.6), (0, -.16, z), IR, 0, .03); [s.box((.12, 1.1, 5.4), (e * 2.0, .55, z), IR, 0, .02) for e in (-1, 1)]; [s.block(e * 2.2, z, .5, 5.4) for e in (-1, 1)]
    # 화물칸
    chassis(31, 64.4, 6.2); s.floor(-6.4, 6.4, 31, 64.4, PL, 0, 1.0, bump=.01); C = ['#6a3a2a', '#2a4a5a', '#5a5a3a']
    for e in (-1, 1): s.block(e * 6.8, 47.7, 1.0, 34); [s.box((.26, 1.6, .26), (e * 6.4, .8, z), IR, 0, .02) for z in np.arange(31.4, 65, 3.0)]; [s.box((.12, .12, 33), (e * 6.4, y, 47.7), IR) for y in (.8, 1.5)]; [s.block(e * 4.3, z, 4.0, .6) for z in (31.2, 64.2)]; [s.box((4.4, 1.6, .24), (e * 4.2, .8, z), IR, 0, .02) for z in (31.2, 64.2)]
    for x, z, y, n in ((-4.2, 36, 4, 2), (3.8, 41, -8, 1), (-3.2, 47, 86, 1), (4.4, 50.5, 3, 2), (-4.4, 56, -5, 1), (2.8, 59.5, 82, 1)): [s.box((2.3, 1.5, 3.2), (x, .77 + 1.54 * q, z), M(C[(q + int(z)) % 3], .7, .2, 'planks', tile=.8), y, .04) for q in range(n)]; [s.box((2.4, .12, .14), (x, .8 + 1.54 * q, z), IR, y) for q in range(n)]; s.block(x, z, 2.5, 3.4, y); s.box((2.36, .1, 3.26), (x, 1.56 + 1.54 * (n - 1), z), SN, y, .04)
    for z in (33, 43.5, 54, 63):
        for e in (-1, 1): v, f, u = tube([(e * 6.5, 0, z), (e * 6.5, 3.6, z), (e * 6.0, 4.0, z)], .07, 6); s.add(v, f, IR, u); s.box((.5, .16, .3), (e * 5.8, 3.95, z), G_('#ffcf8a', 1.0), 0, .03); lamp(s, e * 5.2, 3.5, z, .12, 4.6, 11 if e > 0 else 0)
    # 전투 갑판: 포탑과 난간
    chassis(69, 103.6, 8.8); s.floor(-9, 9, 69, 103.6, PL, 0, 1.0, bump=.01)
    for e in (-1, 1): s.block(e * 9.4, 86.3, 1.0, 36); s.box((.5, 1.1, 34.4), (e * 9.1, .5, 86.3), RD, 0, .05); s.box((.6, .14, 34.4), (e * 9.1, 1.1, 86.3), SN, 0, .04); [s.block(e * 5.8, z, 7.0, .6) for z in (69.2, 103.4)]; [s.box((7.0, 1.5, .4), (e * 5.6, .7, z), RD, 0, .04) for z in (69.2, 103.4)]
    s.box((5, 4.6, 5), (0, 2.2, 107.4), IR, 0, .2); s.block(0, 104.2, 18, 1.2); v, f, u = lathe([(2.6, 0), (2.5, 1.2), (1.6, 2.0), (.001, 2.1)], 22); s.add(v, f, IR, u, (0, 4.4, 107.4)); [s.add(*(lambda g: (g[0], g[1], IR2, g[2]))(tube([(q, 5.6, 106), (q, 6.4, 100.5)], [.34, .24], 12))) for q in (-.7, .7)]; s.box((18, 1.0, 30), (0, -.4, 120), IR2); s.box((9, 5, 24), (0, 2.4, 123), IR, 0, .3); v, f, u = lathe([(.7, 0), (.6, 3.4), (.9, 3.8), (.7, 3.9)], 16); s.add(v, f, IR2, u, (0, 4.9, 129)); [s.box((.12, 1.0, 1.4), (e * 4.55, 3.4, z), G_('#ffb45a', .8)) for e in (-1, 1) for z in np.arange(114, 134, 3)]
    for z in (72, 80, 88, 96, 102):
        for e in (-1, 1): s.box((.18, .9, .18), (e * 9.0, 1.5, z), BR); s.box((.34, .34, .34), (e * 9.0, 2.0, z), G_('#ffcf8a' if z % 16 else '#ff5a3a', 1.0), 45, .05); lamp(s, e * 8.4, 2.0, z, .12, 4.4, 11 if z % 16 else 2)
    v, f, u = tube([(sin(a) * 5.2, .02, 87 + cos(a) * 5.2) for a in np.linspace(0, 2 * pi, 49)], .12, 5, False, flat=(1, .2)); s.add(v, f, M('#d8c078', .4, .8, 'metal', tile=1), u)
    # 눈 덮인 벌판과 먼 산, 철길
    terrain(s, -150, 150, -90, 220, lambda X, Z: -3.0 + 3.0 * fbm2(X, Z, .018, 4, 7) * np.clip((np.abs(X) - 12) / 20, 0, 1) - .3, M('#8a98b0', .9, 0, 'plain', tile=.1), 9.0); [s.box((.3, .3, 300), (e * 4.4, -2.75, 60), M('#8a8e98', .25, 1, 'metal', tile=1)) for e in (-1, 1)]
    for i in range(20): a = rs.uniform(0, 2 * pi); r_ = rs.uniform(95, 140); x, z = sin(a) * r_, 60 + cos(a) * r_; h = rs.uniform(22, 52); v, f, u = lathe([(h * 1.1, -4), (h * .6, h * .32), (h * .22, h * .74), (.01, h)], 7); s.add(v, f, M('#3a465a', .9, 0, 'rock', tile=.05), u, (x, -6, z), crease=20); v, f, u = lathe([(h * .42, h * .5), (h * .23, h * .75), (.01, h * 1.01)], 7); s.add(v, f, SN, u, (x, -5.8, z), crease=20)
    return s, None


# ── 15장: 이름들의 서고 ── 끝없는 책장 사이(-6~72) → 둥근 열람실(중심 z=92)
def dlib(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); b = lambda x, z0, z1, c=0: np.minimum(np.minimum(x - np.abs(X - c), Z - z0), z1 - Z); return np.maximum.reduce([b(4.6, -7, 80), b(10.5, 20, 30), b(10.5, 46, 56), 17.4 - np.hypot(X, Z - 92)])


def books(s, rs, T, at, w, y0, rows, dy=1.02, dens=1.0, depth=.62, both=False):
    """책이 빼곡한 책장 한 칸"""
    wd = M('#2e2018', .6, 0, 'planks', tile=.7); H = rows * dy + .2; B_ = lambda sz, p, m: s.m.add(move(box(sz, (0, 0, 0))[0], T, tuple(T @ V(*p) + V(*at))), box(sz, (0, 0, 0))[1], m, crease=30); [B_((.16, H, depth + .1), (e * w / 2, y0 + H / 2, 0), wd) for e in (-1, 1)]; B_((w, H, .06), (0, y0 + H / 2, -depth / 2), M('#1a120e', .9, 0, 'planks', tile=.7)); COL = ['#5a1c20', '#1c2c4a', '#2a4030', '#5a4320', '#3a2440', '#6a5a40', '#22282e']
    for r in range(rows):
        y = y0 + r * dy; B_((w, .07, depth), (0, y, 0), wd); x = -w / 2 + .12
        while x < w / 2 - .2:
            t = rs.uniform(.10, .30)
            if x + t > w / 2 - .1: break
            if rs.rand() < dens: h = rs.uniform(.55, .88) * dy; glow = rs.rand() < .016; B_((t - .012, h, depth * .72), (x + t / 2, y + .035 + h / 2, .04 + rs.uniform(-.03, .06)), G_('#8affc8', .75) if glow else M(COL[rs.randint(7)], .6, 0, 'leather', tile=2))
            x += t


def library():
    s = Level(); rs = np.random.RandomState(66); MB = M('#2e3a38', .16, 0, 'ashlar', tile=.24); WD = M('#2e2018', .6, 0, 'planks', tile=.7); GO = M('#b8923e', .3, 1, 'metal', tile=1.5); PAP = M('#d8ccb0', .85, 0, 'plain', tile=1); INK = M('#050508', .03, .2, 'plain', tile=1); GN = '#8affc8'; CP = M('#1c3a30', .95, 0, 'cloth', tile=.7)
    s.floor(-11.5, 11.5, -10, 78, MB, 0, 1.0, bump=0); disc(s, (0, 0, 92), 19.4, MB, .012); s.box((3.4, .02, 82), (0, .012, 34), CP); [s.box((.10, .025, 82), (e * 1.72, .014, 34), GO) for e in (-1, 1)]
    for z0, z1 in ((-9, 20), (30, 46), (56, 75)):                                                     # 양옆의 책장
        n = int(round((z1 - z0) / 3.6)); w = (z1 - z0) / n
        for e in (-1, 1):
            for i in range(n): z = z0 + w * (i + .5); books(s, rs, ry(-90 * e), (e * 5.45, 0, z), w, .25, 9, 1.04, .88); s.box((.9, .25, w), (e * 5.4, .12, z), WD, 0, .02); s.box((.8, .5, w), (e * 5.4, 9.95, z), WD, 0, .04); i % 2 == 0 and (s.box((.1, .5, .1), (e * 4.95, 3.3, z + w / 2), GO), lamp(s, e * 4.4, 3.5, z + w / 2, .14, 3.8, 11 if i % 4 else 10), s.add(*(lambda g: (g[0], g[1], G_('#ffd89a' if i % 4 else GN, 1.0), g[2]))(ball((.13, .17, .13), (e * 4.75, 3.6, z + w / 2), 10))))
            s.block(e * 5.6, (z0 + z1) / 2, 1.2, z1 - z0); [books(s, rs, ry(180 if q else 0), (e * 8.4, 0, z1 - .4 if not q else z0 + .4), 5.0, .25, 9, 1.04, .85) for q in (0, 1) if not (q and z0 < 0) and not (not q and z1 > 74)]; [s.block(e * 8.6, z1 - .4 if not q else z0 + .4, 5.4, .9) for q in (0, 1)]
    for zc in (25, 51):
        for e in (-1, 1): books(s, rs, ry(-90 * e), (e * 11.2, 0, zc), 10, .25, 9, 1.04, .85); s.block(e * 11.4, zc, 1.0, 10.6); s.box((1.6, .9, .9), (e * 8.2, .46, zc), WD, 90, .04); s.block(e * 8.2, zc, 1.2, 1.8, 0, True); v, f, u = ball((.16, .20, .16), (e * 8.2, 1.3, zc), 12); s.add(v, f, G_(GN, 1.0), u); lamp(s, e * 7.6, 2.0, zc, .12, 6.0, 10)
    for e, z in ((-1, 12), (1, 38), (-1, 64)): [s.add(*(lambda g: (g[0], g[1], GO, g[2]))(tube([(e * 3.7, 0, z + q * .32), (e * 4.8, 8.6, z + q * .32)], .045, 6))) for q in (-1, 1)]; [s.add(*(lambda g: (g[0], g[1], GO, g[2]))(tube([(e * (3.7 + 1.1 * t), 8.6 * t, z - .32), (e * (3.7 + 1.1 * t), 8.6 * t, z + .32)], .03, 5))) for t in np.linspace(.05, .95, 17)]; s.block(e * 4.0, z, .8, .9, 0, True)
    def book_(p, yaw, k, tilt, open_=True):                                                         # 떠 있는 책
        T = ry(yaw) @ rx(tilt)
        for e in (-1, 1): R_ = [[(e * .34 * t, .0 + .07 * sin(pi * min(1, t * 1.3)) - .02 + .10 * t, .24), (e * .34 * t, -.04 + .09 * t, .24), (e * .34 * t, -.04 + .09 * t, -.24), (e * .34 * t, .07 * sin(pi * min(1, t * 1.3)) - .02 + .10 * t, -.24)] for t in np.linspace(0, 1, 6)]; v, f = loft(R_); s.m.add(move(v * k, T, p), np.vstack([f, f[:, ::-1]]), M('#e8dcc0', .8, 0, 'plain', tile=1, glow=.10), None, crease=40)
    for i in range(30): z = rs.uniform(0, 72); book_((rs.uniform(-3.4, 3.4), rs.uniform(4.2, 9.5), z), rs.uniform(0, 360), rs.uniform(.8, 1.7), rs.uniform(-40, 40))
    # 열람실
    for i in range(19):
        a = -pi + .36 + (2 * pi - .72) * (i + .5) / 19; p = V(sin(a) * 18.6, 0, 92 + cos(a) * 18.6); books(s, rs, ry(np.degrees(a) + 180), tuple(p), 5.75, .25, 12, 1.04, .9); q = V(sin(a) * 16.4, 5.2, 92 + cos(a) * 16.4); i % 3 == 0 and lamp(s, *q, .10, 7.5, 10 if i % 2 else 11)
    arc_wall(s, (0, 0, 92), 19.4, 0, 22, M('#1a2422', .8, 0, 'ashlar', tile=.4), -pi + .30, pi - .30); [s.box((6, 13.5, .8), (e * 7.8, 6.6, 75.6), M('#1a2422', .8, 0, 'ashlar', tile=.4)) for e in (-1, 1)]
    for i in range(46): a = rs.uniform(0, 2 * pi); r_ = rs.uniform(3, 16); book_((sin(a) * r_, rs.uniform(5.5, 16), 92 + cos(a) * r_), rs.uniform(0, 360), rs.uniform(.9, 2.6), rs.uniform(-50, 50))
    for rr, hh in ((5.6, .3), (4.4, .6)): v, f, u = lathe([(rr, hh - .3), (rr, hh), (.001, hh)], 40); s.add(v, f, MB, u, (0, 0, 105.0))
    s.block(0, 105.6, 8.0, 6.6); Tb = rx(28)
    for e in (-1, 1): R_ = [[(e * 3.6 * t, .5 * sin(pi * min(1, t * 1.25)) + .25 * t, 2.4), (e * 3.6 * t, -.3 + .2 * t, 2.4), (e * 3.6 * t, -.3 + .2 * t, -2.4), (e * 3.6 * t, .5 * sin(pi * min(1, t * 1.25)) + .25 * t, -2.4)] for t in np.linspace(0, 1, 11)]; v, f = loft(R_); s.m.add(move(v, rx(-62), (0, 4.0, 105.6)), np.vstack([f, f[:, ::-1]]), M('#e8dcc0', .8, 0, 'plain', tile=.6, glow=.14), None, crease=40)
    v, f, u = lathe([(1.6, .6), (.7, 1.2), (.6, 2.2), (1.8, 3.0), (.001, 3.0)], 20); s.add(v, f, GO, u, (0, 0, 105.9)); lamp(s, 0, 4.4, 101.6, .12, 10, 10)
    for i in range(6): a = pi / 6 + i * pi / 3; x, z = sin(a) * 11.6, 92 + cos(a) * 11.6; v, f, u = lathe([(1.5, .02), (1.5, .16), (1.3, .18), (1.25, .10)], 26); s.add(v, f, GO, u, (x, 0, z)); v, f, u = lathe([(1.26, .11), (.001, .11)], 26); s.add(v, face_up(v, f), INK, u, (x, 0, z))
    for a in (-1.1, -.55, .55, 1.1): candles(s, sin(a) * 9.6, 92 + cos(a) * 9.6, .0, 7, int(a * 10) + 20)
    v, f, u = lathe([(19.8, 21), (13, 25), (5, 27), (.001, 27.5)], 40); s.add(v, f[:, ::-1], M('#141c1a', .9, 0, 'ashlar', tile=.3), u, (0, 0, 92)); v, f, u = tube([(sin(a) * 6.4, 15.5, 92 + cos(a) * 6.4) for a in np.linspace(0, 2 * pi, 49)], .13, 6, False); s.add(v, f, G_(GN, .9), u); lamp(s, 0, 13.5, 92, .1, 14, 10); return s, None


# ── 16장: 하늘이 뚫린 서울 ── 무너진 큰길(-6~92) → 파인 광장(중심 z=112)
def hrui(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); return .22 * fbm2(X, Z, .08, 4, 3) - 1.1 * np.clip(1 - np.hypot(X, Z - 112) / 21, 0, 1) ** .7
def drui(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); return np.maximum(np.minimum(np.minimum(10.0 - np.abs(X), Z + 7), 104 - Z), 20.5 - np.hypot(X, Z - 112))


def ruin():
    s = Level(); rs = np.random.RandomState(77); hf = lambda x, z: float(hrui(x, z)); C = ['#5a5c66', '#6a5a50', '#4a5260', '#70665c']
    terrain(s, -46, 46, -14, 150, lambda X, Z: hrui(X, Z) + np.clip(-drui(X, Z) - 1.5, 0, 6) * .14, M('#3a3a42', .55, 0, 'dirt', tile=.4), 1.5, lambda X, Z: np.where((np.abs(np.asarray(X)) < .16)[..., None], np.array([1.7, 1.3, .3]), np.array([.85, .85, .92])))
    for k in range(9):                                                                              # 기울거나 잘린 건물
        for e in (-1, 1):
            z = -2 + 12.4 * k + rs.uniform(-1, 1); x = e * (18.0 + rs.uniform(0, 3)); w, d, fl = rs.uniform(8, 11), rs.uniform(8, 10), int(rs.randint(3, 13)); T = ry(rs.uniform(-6, 6)) @ rz(e * -rs.uniform(0, 9) * (rs.rand() < .5)); col = C[k % 4]; B_ = lambda sz, p, m: s.m.add(move(box(sz, (0, 0, 0))[0], T, tuple(T @ V(*p) + V(x, -.6, z))), box(sz, (0, 0, 0))[1], m, crease=30)
            for f in range(fl):
                cut = 1.0 if f < fl - 2 else rs.uniform(.35, .85); B_((w * cut, .35, d), (e * w * (1 - cut) / 2, f * 3.1, 0), CONC); B_((w * cut * .96, 2.8, d * .94), (e * w * (1 - cut) / 2, f * 3.1 + 1.6, 0), M(col, .85, 0, 'plain', tile=.3))
                for q in range(3): rs.rand() < .75 and B_((.10, 1.5, 1.6), (-e * w * .49 + e * w * (1 - cut), f * 3.1 + 1.7, -d * .3 + q * d * .3), G_('#ff9a4a', float(rs.uniform(.4, .9))) if rs.rand() < .16 else M('#0a0c10', .1, .1))
            for q in range(6): a = V(rs.uniform(-w / 2, w / 2), fl * 3.1 - rs.uniform(0, 3), rs.uniform(-d / 2, d / 2)); p = T @ a + V(x, -.6, z); v, f, u = tube([p, p + V(rs.uniform(-1, 1), rs.uniform(.5, 2.4), rs.uniform(-1, 1))], .05, 4); s.add(v, f, STEELM, u)
            s.block(e * 16.6, z, 9, 11)
    v, f = box((9, 34, 9), (0, 0, 0), .1); T = rz(62) @ ry(20); s.m.add(move(v, T, (15, 12.5, 82)), f, M('#4a5260', .8, 0, 'plain', tile=.3), None, crease=30); [s.m.add(move(box((9.1, .5, 9.1), (0, 0, 0))[0], T, tuple(T @ V(0, y, 0) + V(15, 12.5, 82))), box((9.1, .5, 9.1), (0, 0, 0))[1], CONC, None, crease=30) for y in np.arange(-16, 17, 3.2)]; s.block(9.4, 84, 3.2, 8)
    for i in range(30):                                                                             # 하늘로 빨려 오르는 조각
        a = rs.uniform(-1.3, 1.3); r_ = rs.uniform(16, 60); y = rs.uniform(12, 52); k = rs.uniform(.6, 4.2); s.m.add(move(box((k, k * rs.uniform(.3, 1), k * rs.uniform(.5, 1.3)), (0, 0, 0), .04)[0], ry(rs.uniform(0, 360)) @ rx(rs.uniform(0, 360)), (sin(a) * r_, y, 96 + cos(a) * r_ * .8)), box((k, k * .6, k), (0, 0, 0), .04)[1], CONC if i % 2 else M('#4a3a34', .9, 0, 'dirt', tile=.4), None, crease=30)
    CC = ['#8a8d96', '#e8e8ec', '#20222a', '#5a1a1e', '#2a4a7a']
    for k, (x, z, y, t) in enumerate(((5.4, 8, 24, None), (-6.0, 17, 150, rz(180)), (3.4, 29, -50, None), (-4.6, 39, 100, None), (6.6, 49, 10, rz(90)), (-6.4, 60, 200, None), (4.8, 70, 60, rz(180)), (-3.8, 81, -20, None))): car(s, x, z, y, CC[k % 5], t, hf(x, z) + (1.5 if t is not None else 0), k % 3 == 0)
    car(s, -7.6, 90, 164, '#2a6a3a', None, hf(-7.6, 90), False, kind='bus')
    for x, z, r_ in ((-2.6, 23, 1.2), (6.4, 37, 1.5), (-7.2, 50, 1.4), (1.8, 57, 1.1), (7.4, 76, 1.5), (-13, 104, 1.8), (13.4, 108, 1.7), (-12, 122, 1.8), (11.8, 123, 1.6)): s.rubble(x, z, r_, 13, hf(x, z), .6); s.block(x, z, r_ * 1.5, r_ * 1.5, 0, True)
    for x, z, k in ((-6.2, 16.8, .9), (6.2, 50, 1.0), (4.6, 71, .8), (-9.4, 33, .7), (9.4, 60, .8), (-15.6, 110, .9), (15.8, 114, .9)): s.fire(x, hf(x, z) + .5, z, k, 3.4)
    for x, z in ((-8.6, 5), (8.8, 24), (-8.8, 45), (8.6, 66), (-8.8, 88)): y = hf(x, z); t = rs.uniform(-16, 16); T = rz(t); v, f, u = tube([(0, 0, 0), (0, 5.4, 0), (-np.sign(x) * 1.2, 5.9, 0)], [.10, .07, .05], 7); s.m.add(move(v, T, (x, y, z)), f, STEELM, u); s.block(x, z, .4, .4, 0, True); lamp(s, x * .6, 4.2, z, .10, 3.4, 2 if z % 2 else 3)
    for a in np.linspace(0, 2 * pi, 9)[:-1]: lamp(s, sin(a) * 15, 3.4, 112 + cos(a) * 15, .10, 5.6, 2 if int(a * 10) % 2 else 3)
    for i in range(24): a = 2 * pi * i / 24 + rs.uniform(-.1, .1); r_ = rs.uniform(15.5, 18.5); s.m.add(move(box((rs.uniform(1.4, 3), .35, rs.uniform(1.4, 3)), (0, 0, 0), .03)[0], ry(np.degrees(a)) @ rx(-rs.uniform(12, 38)), (sin(a) * r_, hf(sin(a) * r_, 112 + cos(a) * r_) + .3, 112 + cos(a) * r_)), box((2, .35, 2), (0, 0, 0), .03)[1], ASPH, None, crease=30)
    return s, hrui


# ── 17장: 먹물 벌판 ── 두 군대가 만나는 넓은 들(-6~96)과 끝의 언덕(중심 z=100)
def hfld(X, Z): return .55 * fbm2(X, Z, .035, 4, 13) + .08 * fbm2(X, Z, .3, 2, 6)
def dfld(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); return np.maximum(np.minimum(np.minimum(19.0 - np.abs(X), Z + 8), 92 - Z), 21.0 - np.hypot(X, Z - 98))


def field_():
    s = Level(); rs = np.random.RandomState(88); hf = lambda x, z: float(hfld(x, z)); INK = M('#050508', .03, .3, 'plain', tile=1); PAP = M('#c8bca0', .85, 0, 'plain', tile=.8); BN = M('#8a8478', .85, 0, 'rock', tile=.7)
    terrain(s, -60, 60, -30, 150, lambda X, Z: hfld(X, Z) + np.clip(-dfld(X, Z) - 2, 0, 20) ** 1.1 * .16, M('#3a363a', .75, 0, 'dirt', tile=.35), 1.8, lambda X, Z: np.where((fbm2(X, Z, .10, 3, 4) > .35)[..., None], np.array([.42, .42, .48]), np.array([.9, .86, .86])))
    for i in range(34): x, z = rs.uniform(-26, 26), rs.uniform(-6, 116); r_ = rs.uniform(.9, 2.8); v, f, u = ball((r_, .02, r_ * rs.uniform(.5, 1.1)), (x, hf(x, z) + .05, z), 16); s.add(v, f, INK, u)
    for i in range(110):                                                                            # 땅에 꽂힌 창과 깃발
        x, z = rs.uniform(-30, 30), rs.uniform(-10, 124); d = float(dfld(x, z)); y = hf(x, z) + max(0, -d - 2) ** 1.1 * .16
        if d > 1 and abs(x) < 9 and rs.rand() < .75: continue
        h = rs.uniform(2.0, 3.6); t = V(rs.uniform(-.5, .5), 1, rs.uniform(-.5, .5)); t = t / np.linalg.norm(t); p = V(x, y - .2, z); v, f, u = tube([p, p + t * h], .035, 5); s.add(v, f, M('#2a221e', .8, 0, 'planks', tile=2), u); v, f, u = lathe([(.05, 0), (.001, .34)], 4); s.m.add(move(v, None, tuple(p + t * h)), f, M('#8a8e98', .3, 1, 'metal', tile=2), u)
        if rs.rand() < .34: q = 7; w = rs.uniform(.8, 1.4); a = rs.uniform(0, 2 * pi); dr = V(cos(a), 0, sin(a)); vv = np.array([p + t * (h - .15 - r2 * .9) + dr * w * c + V(0, -.12 * c * c + .06 * sin(c * 6 + r2 * 3), 0) for r2 in (0, .5, 1) for c in np.linspace(0, 1, q)]); g = grid(3, q); s.m.add(np.vstack([vv, vv]), np.vstack([g, g[:, ::-1] + len(vv)]), M('#5a1218' if rs.rand() < .5 else '#26242c', .9, 0, 'cloth', tile=1), None, crease=70)
        d > 0 and s.block(x, z, .3, .3, 0, True)
    for x, z, k, yw, t in ((-31, 20, 1.0, 30, 38), (33, 44, 1.3, -40, -46), (-35, 72, 1.5, 70, 30), (30, 96, 1.1, 10, -34), (0, 142, 2.4, 0, 16)):                                                # 반쯤 묻힌 거대한 책
        T = ry(yw) @ rx(t) @ rz(rs.uniform(-10, 10))
        for sz, p, m in (((12, 16, .8), (0, 0, 1.6), M('#2a1a1c', .6, 0, 'leather', tile=.3)), ((12, 16, .8), (0, 0, -1.6), M('#2a1a1c', .6, 0, 'leather', tile=.3)), ((11.4, 15.2, 2.6), (.3, 0, 0), PAP), ((.8, 16, 4.0), (-6, 0, 0), M('#2a1a1c', .6, 0, 'leather', tile=.3))): s.m.add(move(box(tuple(q * k for q in sz), tuple(q * k for q in p), .06)[0], T, (x, 3.2 * k, z)), box(tuple(q * k for q in sz), (0, 0, 0), .06)[1], m, crease=30)
    for i in range(7): z = 4 + i * 13; [rib(s, e * 25, z, e * -90, 5.4, rs.uniform(7, 11), .55, BN, i, .12, hf(e * 25, z) + 1.0) for e in (-1, 1)] if False else [s.add(*(lambda g: (g[0], g[1], BN, g[2]))(tube([(e * 24, 0, z), (e * 25.5, 6, z + 1), (e * 21, 11, z + 2), (e * 15, 12.6, z + 2)], [.8, .66, .5, .06], 8)), crease=80) for e in (-1, 1)]
    for i in range(18): a = 2 * pi * i / 18; r_ = 20.5; lamp(s, sin(a) * r_, 3.0, 98 + cos(a) * r_, .10, 5.4, 2 if i % 3 else 3) if i % 2 == 0 else None
    for z in np.arange(2, 86, 12): [lamp(s, e * 15.5, 2.8, z + (4 if e > 0 else 0), .10, 5.0, 2 if e > 0 else 1) for e in (-1, 1)]
    for i in range(12): a = 2 * pi * i / 12; x, z = sin(a) * 19.4, 98 + cos(a) * 19.4; abs(x) > 7 and (s.box((1.0, rs.uniform(2.5, 5.5), .9), (x, hf(x, z) + 1.2, z), M('#2e2a30', .85, 0, 'ashlar', tile=.5), np.degrees(a), .06), s.block(x, z, 1.1, 1.1))
    return s, hfld


# ── 18장: 눈 내리는 마을 ── 돌담길(-6~70) → 서당 마당(중심 z=88)
XV = lambda Z: 3.2 * np.sin(np.asarray(Z, float) * .07) * np.clip(np.asarray(Z, float) / 10, 0, 1) * np.clip((66 - np.asarray(Z, float)) / 14, 0, 1)
def hvil(X, Z): return .16 * fbm2(X, Z, .07, 3, 15) + np.clip(np.asarray(Z, float) / 88, 0, 1) * 1.2
def dvil(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); return np.maximum(np.minimum(np.minimum(4.6 - np.abs(X - XV(Z)), Z + 7), 80 - Z), 15.8 - np.hypot(X, Z - 88))


def village():
    s = Level(); rs = np.random.RandomState(99); SN = M('#e2eaf4', .8, 0, 'plain', tile=.5); WD = M('#4a3626', .85, 0, 'planks', tile=.8); MU = M('#a8977c', .95, 0, 'dirt', tile=.5); TH = M('#8a7a58', .95, 0, 'hair', tile=.8); STN = M('#6a6c74', .9, 0, 'rock', tile=.6); hf = lambda x, z: float(hvil(x, z)); PA = '#ffc88a'; xv = lambda z: float(XV(z))
    terrain(s, -44, 44, -16, 130, lambda X, Z: hvil(X, Z) + np.clip(-dvil(X, Z) - 3, 0, 40) ** 1.25 * .12 + .10 * np.clip(-dvil(X, Z), 0, 1), SN, 1.4, lambda X, Z: np.where((np.abs(np.asarray(X) - XV(Z)) < 1.5)[..., None] & (np.asarray(Z) < 78)[..., None], np.array([.70, .68, .70]), np.array([1, 1, 1.02])))
    def house(x, z, yw, w=6.4, d=4.2, lit=True, big=False):
        T = ry(yw); y = hf(x, z); at = V(x, y, z); B_ = lambda sz, p, m: s.m.add(move(box(sz, (0, 0, 0), .02)[0], T, tuple(T @ V(*p) + at)), box(sz, (0, 0, 0), .02)[1], m, crease=30); B_((w + 1.4, .5, d + 1.4), (0, .15, 0), STN); B_((w, 2.4, d), (0, 1.5, 0), MU); [B_((.24, 2.6, .24), (a * w / 2, 1.6, b * d / 2), WD) for a in (-1, -.33, .33, 1) for b in (-1, 1)]; [B_((w + .1, .2, .24), (0, q, b * d / 2), WD) for q in (.5, 2.7) for b in (-1, 1)]
        for a in (-.66, 0, .66):
            B_((w * .24, 1.5, .08), (a * w / 2, 1.45, d / 2 + .06), G_(PA, .85) if lit and (a != 0 or big) else M('#c8bca0' if lit else '#3a3a40', .9)); [B_((.04, 1.5, .10), (a * w / 2 + q * w * .06, 1.45, d / 2 + .08), WD) for q in (-1, 0, 1)]; [B_((w * .24, .04, .10), (a * w / 2, 1.45 + q * .36, d / 2 + .08), WD) for q in (-1.5, -.5, .5, 1.5)]
        n, k = 9, 9; P = np.array([(a * (w / 2 + .9) * (1 - .30 * abs(b) ** 0 * 0), 2.7 + 1.9 * (1 - abs(b) ** 1.7) * (1 - .22 * abs(a) ** 3) - .1, b * (d / 2 + 1.0)) for b in np.linspace(-1, 1, k) for a in np.linspace(-1, 1, n)]); g = face_up(P, grid(k, n)); s.m.add(move(P, T, tuple(at)), g, SN, None, smooth=True); s.m.add(move(P - V(0, .34, 0), T, tuple(at)), np.vstack([g, g[:, ::-1]]), TH, None, smooth=True); E_ = [i for i in range(n)] + [n * j + n - 1 for j in range(1, k)] + [n * (k - 1) + i for i in range(n - 2, -1, -1)] + [n * j for j in range(k - 2, 0, -1)]; q = np.vstack([P[E_], P[E_] - V(0, .36, 0)]); m_ = len(E_); f = np.array([t for i in range(m_) for t in ((i, (i + 1) % m_, i + m_), ((i + 1) % m_, (i + 1) % m_ + m_, i + m_))]); s.m.add(move(q, T, tuple(at)), np.vstack([f, f[:, ::-1]]), TH, None, crease=60)
        s.block(x, z, w + .8, d + .8, yw); lit and lamp(s, *(T @ V(0, 1.6, d / 2 + 1.5) + at), .10, 3.4, 11)
    for x, z, yw, l in ((-9.4, 4, 74, 1), (9.8, 9, -80, 1), (-8.2, 19, 96, 0), (11.6, 23, -96, 1), (-7.6, 34, 84, 1), (10.0, 39, -76, 0), (-10.4, 49, 80, 1), (8.2, 54, -100, 1), (-9.8, 64, 98, 0), (10.6, 68, -70, 1), (-20, 12, 60, 1), (21, 30, -60, 1), (-21, 42, 110, 1), (20, 60, -110, 1)): house(x, z, yw, rs.uniform(5.6, 7.2), rs.uniform(3.8, 4.6), bool(l))
    house(0, 101.6, 180, 11.0, 5.4, True, True); sign(s, '글 읽는 집', (0, hf(0, 98) + 3.0, 98.3), 180, .42, '#2a1c14', '#c8b488', glow=.0, box=True)
    for e in (-1, 1):                                                                               # 돌담
        for z in np.arange(-5, 74, 1.15):
            x = xv(z) + e * 5.3
            if rs.rand() < .10: continue
            for q in range(2): v, f, u = ball((rs.uniform(.38, .52), rs.uniform(.26, .34), rs.uniform(.5, .68)), (x + rs.uniform(-.1, .1), hf(x, z) + .2 + .48 * q, z + rs.uniform(-.15, .15)), 7); s.add(v, f, STN, u, crease=30)
            v, f, u = ball((.46, .13, .66), (x, hf(x, z) + 1.0, z), 8); s.add(v, f, SN, u)
        s.block(e * 5.6, 34, .6, .6, 0, True)
    for x, z, h in ((-6.8, 12, 7), (7.2, 30, 8), (-6.6, 56, 7.5), (13, 82, 9), (-13.4, 84, 8.5), (-12, 98, 8), (12.6, 99, 9), (-16, 28, 8), (17, 48, 9)): tree(s, x, z, h, .30, '#3a3a40', 0, 1.0, int(abs(x) * 7), hf(x, z) + (0 if abs(x) < 14 else 1.0), 0, True, bark=M('#3a302a', .9, 0, 'planks', tile=1))
    for i in range(9): a = 2 * pi * (i + .5) / 9; x, z = sin(a) * 13.8, 88 + cos(a) * 13.8; z < 97 and (s.box((.16, 1.7, .16), (x, hf(x, z) + .8, z), WD), lantern(s, x, hf(x, z) + 1.75, z, .20, PA, 1.2), lamp(s, x * .95, hf(x, z) + 1.9, 88 + (z - 88) * .95, .08, 4.4, 11), s.block(x, z, .4, .4, 0, True))
    for z in np.arange(4, 74, 9.5): e = 1 if int(z) % 2 else -1; x = xv(z) + e * 4.4; s.box((.12, 1.9, .12), (x, hf(x, z) + .9, z), WD); lantern(s, x, hf(x, z) + 1.95, z, .17, PA, 1.2); lamp(s, x - e * .4, hf(x, z) + 1.9, z, .08, 3.4, 11)
    s.box((2.2, .5, 1.1), (-4.6, hf(-4.6, 92) + .3, 92), WD, 14, .03); s.block(-4.6, 92, 2.3, 1.3, 14, True); v, f, u = lathe([(.9, 0), (.95, .7), (.7, .72), (.66, .2), (.001, .18)], 16); s.add(v, f, STN, u, (5.4, hf(5.4, 91), 91)); s.block(5.4, 91, 1.9, 1.9, 0, True)
    for i in range(22): a = rs.uniform(0, 2 * pi); r_ = rs.uniform(100, 145); h = rs.uniform(20, 46); x, z = sin(a) * r_, 45 + cos(a) * r_; v, f, u = lathe([(h * 1.15, -6), (h * .7, h * .3), (h * .25, h * .75), (.01, h)], 8); s.add(v, f, SN if i % 2 else M('#8a9ab4', .9, 0, 'plain', tile=.1), u, (x, 0, z), crease=30)
    return s, hvil


# ── 19장: 마지막 장 ── 하늘의 구멍 안. 떠 있는 책장 길(-4~34) → 둥근 책상(중심 z=54)
def dvoi(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); return np.maximum(np.minimum(np.minimum(3.4 - np.abs(X), Z + 6), 42 - Z), 18.4 - np.hypot(X, Z - 54))


def void_():
    s = Level(); rs = np.random.RandomState(101); PAP = M('#d8ccb0', .7, 0, 'plain', tile=.6); PP = M('#e8dcc0', .7, 0, 'plain', tile=.5, glow=.12); ED = M('#1a1418', .5, 0, 'leather', tile=.6); GO = M('#b8923e', .3, 1, 'metal', tile=1); INK = M('#050508', .03, .3, 'plain', tile=1); LN = M('#2a2430', .8)
    for i, z in enumerate(np.arange(-7, 40, 4.6)):                                                   # 책장 길: 커다란 책들
        y = 0; s.box((7.6, .5, 4.5), (0, -.27, z), PAP, rs.uniform(-1.5, 1.5), .04); s.box((8.0, .16, 4.7), (0, -.58, z), ED, 0, .04); [s.box((6.0 - (q % 3) * .8, .012, .07), (-.4 * (q % 2), .012, z - 1.7 + .48 * q), LN) for q in range(8)]
    disc(s, (0, 0, 54), 19.6, PP, .004); v, f, u = lathe([(19.6, .0), (19.8, -.5), (19.4, -1.4), (14, -3.6), (.001, -5)], 56); s.add(v, f if np.cross(v[f[0][1]] - v[f[0][0]], v[f[0][2]] - v[f[0][0]]) @ V(v[f[0][0]][0], 0, v[f[0][0]][2]) > 0 else f[:, ::-1], ED, u, (0, 0, 54))
    for rr, w in ((18.8, .16), (17.9, .06), (9.0, .06)): v, f, u = tube([(sin(a) * rr, .02, 54 + cos(a) * rr) for a in np.linspace(0, 2 * pi, 73)], w, 5, False, flat=(1, .2)); s.add(v, f, GO if rr > 10 else LN, u)
    for q in range(-15, 16):                                                                        # 바닥 가득한 글줄. 마지막 줄만 비어 있다
        z = q * 1.1; L = np.sqrt(max(0, 17.2 ** 2 - z * z)); x = -L + 1
        if q == -15 or abs(q) == 20: continue
        while x < L - 1.4: w = rs.uniform(.5, 1.7); s.box((min(w, L - 1 - x), .010, .16), (x + w / 2, .012, 54 + z), LN); x += w + rs.uniform(.2, .45)
    for i in range(26):                                                                             # 떠 있는 기둥과 책
        a = 2 * pi * i / 26 + rs.uniform(-.1, .1); r_ = rs.uniform(26, 58); y = rs.uniform(-16, 24); k = rs.uniform(1.2, 5.0); T = ry(rs.uniform(0, 360)) @ rx(rs.uniform(-50, 50)) @ rz(rs.uniform(-40, 40)); at = (sin(a) * r_, y, 50 + cos(a) * r_)
        for sz, p, m in (((2.0, .24, 2.8), (0, .42, 0), ED), ((2.0, .24, 2.8), (0, -.42, 0), ED), ((1.9, .64, 2.65), (.04, 0, 0), PAP), ((.2, 1.0, 2.8), (-1.0, 0, 0), ED)): s.m.add(move(box(tuple(c * k for c in sz), tuple(c * k for c in p), .02)[0], T, at), box(tuple(c * k for c in sz), (0, 0, 0), .02)[1], m, crease=30)
    for i in range(12): a = 2 * pi * (i + .5) / 12; x, z = sin(a) * 18.9, 54 + cos(a) * 18.9; (z > 38 or abs(x) > 5) and (candles(s, x, z, 0, 6, i, 1.4), lamp(s, x * .94, 2.4, 54 + (z - 54) * .94, .08, 5.0, 11 if i % 2 else 2))
    for z in (0, 9, 18, 27): [candles(s, e * 3.5, z, 0, 4, int(z) + (e > 0), 1.2) for e in (-1, 1)]; lamp(s, 0, 4, z, .06, 4.0, 11)
    for i in range(8): a = 2 * pi * i / 8 + .4; r_ = 22; links_(s, [(sin(a) * 19.6, -.4, 54 + cos(a) * 19.6), (sin(a) * 30, 9, 54 + cos(a) * 30), (sin(a) * 40, 34, 54 + cos(a) * 40)], .34, M('#3a3a44', .4, .9, 'metal', tile=1))
    lamp(s, 0, 9, 54, .08, 15, 9); return s, None


if __name__ == '__main__':
    n, out = sys.argv[1:3]; os.makedirs(os.path.dirname(out), exist_ok=True); q = int(os.environ.get('RAYS', 0))
    if n == 'city': s, hf = city(); bake(s, out, (-28, 28, -10, 154), CITY, (.42, .66, .62), (1.2, 1.5, 2.6), hf, eyes_y=(.7, 1.9, 4.0), extra_eyes=[(x, y, z) for x in (-6, 0, 6) for y in (6, 12) for z in (-8, 20, 60, 105, 140)], sky=SK2 + '/seoul.npy', skyk=1.1, rays=q or 110, chunk=16, xs=(-9, 9), cut=2.6)
    if n == 'dawn': s, hf = city(); s.fires = [q for q in s.fires if len(q) > 5 and q[5] not in (0, 2, 3)] or s.fires[:6]; bake(s, out, (-28, 28, -10, 154), CITY, (-.35, .40, .85), (6.4, 4.4, 2.8), hf, eyes_y=(.7, 1.9, 4.0), extra_eyes=[(x, y, z) for x in (-6, 0, 6) for y in (6, 12) for z in (-8, 20, 60, 105, 140)], sky=SK2 + '/dawn.npy', skyk=1.3, rays=q or 90, chunk=16, xs=(-9, 9), cut=2.6)
    if n == 'subway': s, hf = subway(); bake(s, out, (-30, 30, -6, 226), lambda X, Z: dsub(X, Z) > 0, (0, 1, .1), (0, 0, 0), hf, eyes_y=(.7, 1.9, 3.4), extra_eyes=[(x, D2 + y, z) for x in (-12, 0, 12) for y in (6, 9) for z in (186, 196, 208)], sky=SK2 + '/dark.npy', skyk=.6, rays=q or 110, chunk=16, xs=(-9, 9), cut=2.4)
    if n == 'crypt': s, hf = crypt(); bake(s, out, (-22, 22, -6, 118), lambda X, Z: dcry(X, Z) > 0, (0, 1, .1), (0, 0, 0), hf, eyes_y=(.7, 1.9, 3.6), extra_eyes=[(x, y, z) for x in (-10, 0, 10) for y in (6, 12, 18) for z in (52, 70, 90, 105)], sky=SK2 + '/dark.npy', skyk=.7, rays=q or 120, chunk=16, xs=(-9, 9), cut=2.4)
    if n == 'dump': s, hf = dump(); bake(s, out, (-28, 28, -6, 138), lambda X, Z: ddump(X, Z) > 0, (0, 1, .1), (0, 0, 0), hf, eyes_y=(.7, 1.9, 3.2), extra_eyes=[(x, DY + y, z) for x in (-10, 0, 10) for y in (5, 8) for z in (104, 112, 122)], sky=SK2 + '/dark.npy', skyk=.7, rays=q or 110, chunk=16, xs=(-9, 9), cut=2.4)
    if n == 'guild': s, hf = guild(); bake(s, out, (-20, 20, -6, 146), lambda X, Z: dguild(X, Z) > 0, (0, 1, .1), (0, 0, 0), hf, eyes_y=(.7, 1.9, 3.2), extra_eyes=[(x, y, z) for x in (-8, 0, 8) for y in (4, 7) for z in (4, 18, 30, 118, 126, 134)], sky=SK2 + '/dark.npy', skyk=.7, rays=q or 110, chunk=16, xs=(-9, 9), cut=2.4)
    if n == 'forest': s, hf = forest(); bake(s, out, (-34, 34, -8, 154), lambda X, Z: dfor(X, Z) > 0, (-.46, .74, .50), (2.0, 3.0, 3.7), hf, eyes_y=(.7, 1.9, 3.6), extra_eyes=[(x, y, z) for x in (-8, 0, 8) for y in (5, 9) for z in (0, 30, 60, 90, 120, 136)], sky=SK2 + '/seoul.npy', skyk=2.4, rays=q or 100, chunk=16, xs=(-9, 9), cut=2.6)
    if n == 'bridge': s, hf = bridge(); bake(s, out, (-16, 16, -12, 184), lambda X, Z: dbri(X, Z) > 0, (.42, .66, .62), (1.4, 1.7, 2.9), hf, eyes_y=(.7, 1.9, 4.0), extra_eyes=[(x, y, z) for x in (-6, 0, 6) for y in (5, 10) for z in (-6, 30, 70, 110, 150, 176)], sky=SK2 + '/seoul.npy', skyk=1.2, rays=q or 100, chunk=16, xs=(-9, 9), cut=2.6)
    if n == 'market': s, hf = market(); bake(s, out, (-22, 22, -9, 116), lambda X, Z: dmkt(X, Z) > 0, (-.3, .8, -.5), (.35, .42, .85), hf, eyes_y=(.7, 1.9, 3.4), extra_eyes=[(x, y, z) for x in (-9, 0, 9) for y in (5, 9) for z in (84, 96, 106)] + [(0, 5, z) for z in (10, 30, 50, 70)], sky=SK2 + '/dark.npy', skyk=1.2, rays=q or 100, chunk=16, xs=(-9, 9), cut=2.4)
    if n == 'port': s, hf = port(); bake(s, out, (-30, 30, -10, 140), lambda X, Z: dprt(X, Z) > 0, (.30, .80, -.52), (1.7, 2.7, 3.2), hf, eyes_y=(.7, 1.9, 4.0), extra_eyes=[(x, y, z) for x in (-12, 0, 12) for y in (6, 13) for z in (0, 30, 60, 90, 106, 120)], sky=SK2 + '/dark.npy', skyk=2.6, rays=q or 90, chunk=16, xs=(-10, 10), cut=2.8)
    if n == 'airport': s, hf = airport(); bake(s, out, (-22, 22, -8, 126), lambda X, Z: dair(X, Z) > 0, (.35, .72, -.4), (.6, .8, 1.3), hf, eyes_y=(.7, 1.9, 3.4), extra_eyes=[(x, y, z) for x in (-9, 0, 9) for y in (4, 7) for z in (0, 20, 40, 96, 108, 116)], sky=SK2 + '/dark.npy', skyk=1.6, rays=q or 90, chunk=16, xs=(-9, 9), cut=2.4)
    if n == 'park': s, hf = park(); bake(s, out, (-24, 24, -8, 132), lambda X, Z: dprk(X, Z) > 0, (-.4, .7, .45), (.9, 1.1, 1.9), hf, eyes_y=(.7, 1.9, 3.6), extra_eyes=[(x, y, z) for x in (-9, 0, 9) for y in (4, 8) for z in (0, 26, 50, 74)] + [(sin(a) * q, y, 112 + cos(a) * q) for a in np.linspace(0, 6.28, 9)[:-1] for q in (5, 12) for y in (1.6, 5, 9)], sky=SK2 + '/seoul.npy', skyk=.9, rays=q or 90, chunk=16, xs=(-9, 9), cut=2.6)
    if n == 'keep': s, hf = keep(); bake(s, out, (-22, 22, -10, 128), lambda X, Z: dkee(X, Z) > 0, (-.5, .62, -.45), (1.8, 2.5, 4.4), hf, eyes_y=(.7, 1.9, 3.8), extra_eyes=[(x, y, z) for x in (-10, 0, 10) for y in (5, 9) for z in (-4, 20, 46, 62)] + [(x, y, z) for x in (-6, 0, 6) for y in (5, 10) for z in (82, 94, 104, 112)], sky=SK2 + '/seoul.npy', skyk=2.6, rays=q or 90, chunk=16, xs=(-9, 9), cut=2.6)
    if n == 'train': s, hf = train(); bake(s, out, (-14, 14, -8, 108), lambda X, Z: dtra(X, Z) > 0, (-.4, .7, -.4), (1.5, 2.0, 3.4), hf, eyes_y=(.7, 1.9, 3.8), extra_eyes=[(x, y, z) for x in (-5, 0, 5) for y in (5, 9) for z in (36, 50, 64, 76, 90, 100)] + [(x, 4, z) for x in (-3, 3) for z in (0, 10, 20)], sky=SK2 + '/dark.npy', skyk=2.4, rays=q or 90, chunk=16, xs=(-9, 9), cut=2.6)
    if n == 'library': s, hf = library(); bake(s, out, (-22, 22, -9, 112), lambda X, Z: dlib(X, Z) > 0, (0, 1, .1), (0, 0, 0), hf, eyes_y=(.7, 1.9, 3.6), extra_eyes=[(x, y, z) for x in (-8, 0, 8) for y in (6, 12) for z in (25, 51, 84, 92, 100)] + [(0, 6, z) for z in (0, 12, 38, 64)], sky=SK2 + '/dark.npy', skyk=.8, rays=q or 90, chunk=16, xs=(-9, 9), cut=2.4)
    if n == 'ruin': s, hf = ruin(); bake(s, out, (-28, 28, -8, 138), lambda X, Z: drui(X, Z) > 0, (.25, .70, -.55), (3.0, 1.5, 1.6), hf, eyes_y=(.7, 1.9, 4.0), extra_eyes=[(x, y, z) for x in (-8, 0, 8) for y in (6, 12) for z in (-4, 24, 52, 80, 112, 124)], sky=SK2 + '/hole.npy', skyk=1.8, rays=q or 90, chunk=16, xs=(-9, 9), cut=2.8)
    if n == 'field': s, hf = field_(); bake(s, out, (-34, 34, -14, 126), lambda X, Z: dfld(X, Z) > 0, (.25, .70, -.55), (3.0, 1.5, 1.6), hf, eyes_y=(.7, 1.9, 4.4), extra_eyes=[(x, y, z) for x in (-14, 0, 14) for y in (6, 12) for z in (-4, 24, 52, 80, 100)], sky=SK2 + '/hole.npy', skyk=2.0, rays=q or 90, chunk=18, xs=(-12, 12), cut=3.0)
    if n == 'village': s, hf = village(); bake(s, out, (-24, 24, -9, 110), lambda X, Z: dvil(X, Z) > 0, (-.5, .62, -.45), (1.9, 2.5, 4.2), hf, eyes_y=(.7, 1.9, 3.8), extra_eyes=[(x, y, z) for x in (-6, 0, 6) for y in (5, 9) for z in (0, 20, 40, 60, 84, 94)], sky=SK2 + '/winter.npy', skyk=1.5, rays=q or 90, chunk=16, xs=(-9, 9), cut=2.6)
    if n == 'void': s, hf = void_(); bake(s, out, (-22, 22, -9, 76), lambda X, Z: dvoi(X, Z) > 0, (-.1, .75, -.60), (2.2, 2.0, 1.8), hf, eyes_y=(.7, 1.9, 4.0), extra_eyes=[(x, y, z) for x in (-12, 0, 12) for y in (5, 10) for z in (0, 24, 44, 60)], sky=SK2 + '/void.npy', skyk=2.2, rays=q or 90, chunk=16, xs=(-9, 9), cut=2.6)
