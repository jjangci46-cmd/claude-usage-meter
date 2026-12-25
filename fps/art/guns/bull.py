"""5.56mm 불펍 돌격소총 (게임용 겉모습만). 탄창이 손잡이 뒤에 있다. 오른쪽 옆모습 사진을 580mm 로 맞춰 쟀다. m 은 소염기 끝에서 뒤로 잰 mm.
사진은 탄창을 뺀 모습이라 탄창은 같은 규격의 소총 것(m4.py)을 옮겨 쓴다. 규격은 SPEC.md"""
import importlib.util, os
from kit import *
from scar import fin, fine, move, mirror, pin, screw, cap
from mp5 import screw as slot
from m870 import settle
from p90 import slab, thru, sdf, ease
NAME = '불펍 돌격소총'; DEFAULT = dict(front='std', stock='std', mag='30', iron='std')
PO, PT, PH, AN, ST, SS, CO, BR, RU = 'poly', 'poly', 'phos', 'anod', 'steel', 'stainless', 'copper', 'brass', 'rubber'
ZT, EYE, HI, LO, MB = 53.0, 77.0, 25.6, 22.8, 62.0                                                    # 윗레일, 가늠선, 몸통의 넓은 곳과 좁은 곳 반너비, 탄창을 옮기는 거리
SOCKETS = {'optic': (214, 0, ZT), 'optic0': (196, 0, ZT), 'optic1': (236, 0, ZT), 'irons': (270, 0, EYE), 'eject': (394, -25, 9), 'grip': (251.5, 0, -62), 'gripend': (259.5, 0, -132), 'trigger': (196.6, 0, -48), 'maggrab': (393, 0, -112), 'butt': (585, 0, -15)}
for _k, _m in (('std', 47), ('long', -37)): SOCKETS.update({f'front/{_k}:muzzle': (_m, 0, 0), f'front/{_k}:under': (98, 0, -37.6), f'front/{_k}:right': (92, -33.0, -4), f'front/{_k}:left': (92, 33.0, -4), f'front/{_k}:top': (104, 0, 38.6), f'front/{_k}:hold': (104, 0, -37.6)})
RY = lambda d: Matrix.Rotation(radians(d), 3, 'Y')
def deck(n, P, m, z0, z1, seg=6):
    """위에서 본 모양 (m, y[, r]) 을 z0..z1 로 세운다"""
    Q = fillet(P, seg); k = len(Q); v = [(-a, b, z0) for a, b in Q] + [(-a, b, z1) for a, b in Q]; return obj(n, v, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], m)


# ── 몸통: 한 덩어리로 찍은 플라스틱 ──
OUT = fillet([(576.0, 49.2, 5), (579.6, 8, 40), (578.6, -4, 40), (573.6, -79, 6), (520, -78.4, 8), (506, -74.0, 8), (438, -72.6, 8), (428, -78.6, 5), (419.6, -78.8, 5), (404.6, -51.8, 7), (345.4, -52.6, 4), (345.0, -34, 14), (336, -23.4, 10), (288, -23.0, 24), (264.4, -34, 14), (264.6, -52, 30), (273.0, -80, 60), (280.0, -112, 60), (281.0, -141.4, 4), (232, -139.4, 3), (230.0, -134.4, 3), (240.0, -127.0, 12), (239.8, -110, 30), (233.4, -92.6, 14), (228.4, -87.4, 5), (231.6, -76, 12), (226.6, -66.0, 9), (190, -65.6, 14), (178.4, -73.8, 7), (170.8, -72.0, 6), (152.6, -28.6, 8), (147.4, -22, 5), (147.4, 14.2), (124, 14.2, 3), (119.0, 21, 3), (123.4, 29.4, 3), (135.4, 29.8, 3), (141.4, 39.6, 7), (153, 41.8, 6), (285, 42.0, 4), (322, 43.6, 6), (334, 49.4, 8)], 6)
TRIG = fillet([(228.0, -31.6, 6), (184, -28.4, 16), (167.6, -31, 16), (168.0, -58.0, 14), (190, -61.0, 30), (206, -62.2, 20), (218.4, -61.4, 10), (227.4, -46, 20)], 6)
SLIT = fillet([(182.0, -70.8, 2), (174.4, -71.0, 3), (167.6, -61.6, 2), (175.0, -62.4, 3)], 4)
HIGH = fillet([(640, 90), (640, 6.2), (542, 6.2, 9), (532, 25.4, 16), (337, 26.2, 15), (326.4, -4.6, 22), (279.6, -4.6, 22), (274, 30.4, 12), (262, 31.4), (100, 31.4), (100, 90)], 8)
EDGE = np.array([[-34, -20, 0, 13, 14.4], [166, 160.4, 154.6, 157.4, 157.4]])                        # 방아쇠틀과 앞손잡이가 만나는 꺾인 턱


def width(m, z):
    """윗부분은 한 단 넓고, 손잡이와 방아쇠울 쪽으로 가면서 좁아진다"""
    m, z = np.asarray(m, float), np.asarray(z, float); w = LO + (HI - LO) * ease((sdf(np.stack([m, z], 1), HIGH) + 1.6) / 3.4); wl = 11.8 + 4.6 * ease((m - 211) / 24) + 1.2 * ease((168 - m) / 18); t = ease((-z - 17) / 23) * ease((345 - m) / 10); w = w + (wl - w) * t
    return w - 2.4 * ease((np.interp(z, *EDGE) - m) / 4.0) * (z < 14.4) - 1.0 * ease((m - 573) / 5)
def soft(m, z):
    """가장자리 둥글기"""
    m, z = np.asarray(m, float), np.asarray(z, float); r = 3.0 + 5.0 * ease((z - 34) / 8) * ease((m - 135) / 20); r = r + 9.0 * ease((-z - 8) / 6) * ease((343 - m) / 6) * ease((m - 268) / 8); g = ease((-z - 30) / 20) * ease((m - 218) / 18) * ease((290 - m) / 6); r = r + (14.4 - r) * g; return r + (5.4 - r) * ease((-z - 24) / 14) * ease((232 - m) / 20)
def surf(m, z):
    """옆면이 m, z 에서 얼마나 나와 있는가"""
    X = np.array([[m, z]], float); d = float(sdf(X, OUT)[0]); w = float(width([m], [z])[0]); r = min(w, float(soft([m], [z])[0])); d = min(max(d, 0), r); return w - r + (r * r - (r - d) ** 2) ** .5
def patch(n, m, P, h, e, nu=14, nv=6, r=1.6):
    """옆면을 따라 도드라진 판. P 는 네 모서리 (앞위, 뒤위, 뒤아래, 앞아래)"""
    A, B, C_, D = (np.array(p, float) for p in P); v, L = [], []; f = lambda u, t: (A + (B - A) * u) * (1 - t) + (D + (C_ - D) * u) * t; lu, lv = np.linalg.norm(B - A), np.linalg.norm(D - A); U = np.r_[0, .5 / lu, r / lu, np.linspace(2.2 * r / lu, 1 - 2.2 * r / lu, nu), 1 - r / lu, 1 - .5 / lu, 1]; T = np.r_[0, .5 / lv, r / lv, np.linspace(2.0 * r / lv, 1 - 2.0 * r / lv, nv), 1 - r / lv, 1 - .5 / lv, 1]
    for t in T:
        for u in U: q = f(u, t); du, dv = min(u, 1 - u) * lu, min(t, 1 - t) * lv; dd = min(du, dv) if min(du, dv) > r else max(0, r - math.hypot(max(0, r - du), max(0, r - dv))); k = -.8 + (h + .8) * min(1, dd / 1.0) ** .6; v.append((-q[0], e * (surf(*q) + k), q[1]))
    a, b = len(U), len(T); o = obj(n, v, [(i * a + j, i * a + j + 1, (i + 1) * a + j + 1, (i + 1) * a + j) for i in range(b - 1) for j in range(a - 1)], m); me = o.data; s = sum(p.normal.y * p.area for p in me.polygons)
    if s * e < 0: me.flip_normals()
    return smooth(o, 50)


def shell():
    Q = np.array([(min(a, 577.), b) for a, b in HIGH]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; ok = np.r_[True, np.diff(l) > 1e-6]; Q, l = Q[ok], l[ok]; at = lambda t: np.array([np.interp(t, l, Q[:, 0]), np.interp(t, l, Q[:, 1])]); E = []
    for t in np.arange(2, l[-1], 4.2):                                                             # 턱을 따라 점을 고르게 놓는다
        p, d = at(t), at(t + 1.5) - at(t - 1.5); d /= np.hypot(*d); 0 if p[0] < 101 else E.extend(tuple(p + np.array([-d[1], d[0]]) * q) for q in (-7.5, -4.6, -2.6, -1.6, -.6, .6, 1.7, 2.8, 4.8))
    E += [(float(np.interp(z, *EDGE)) - d, z) for z in np.arange(-32, 14, 4.) for d in (-.8, 0, .9, 1.8, 2.6, 3.4)]
    E += [(a, b) for a in np.arange(150, 352, 4.6) for b in np.arange(-139, 14, 4.6) if (a < 292 or -30 < b < 6) and min(math.hypot(a - p, b - q) for p, q in E) > 2.0]; o = slab('shell', OUT, [TRIG, SLIT], width, soft, PT, lines=E, grid=11, gap=5)
    cut(o, box('c', 348, 520, -18.4, 18.4, -3.4, 21.0, PT)); cut(o, prism('c', [(352, -50), (352, -90), (412.6, -90), (412.6, -20), (352, -20)], PT, -13.4, 13.4)); cut(o, box('c', 352, 412.6, -12.4, 12.4, -30, 6, PT)); cut(o, box('c', 188, 214, -5.0, 5.0, -40, -16, PT))
    for e in (-1, 1):
        cut(o, lathe('c', [(e * (surf(268.6, -79.8) - 1.2), 4.1), (e * 40, 4.1)], PT, at=(-265.6, 0, -79.8), axis='y', seg=28)); y = lambda d: (e * (HI - d), e * 40); yl = lambda d: (e * (LO - d), e * 40)
        cut(o, prism('c', [(482.6, 21.4, 5), (482.6, -1.6, 5), (443.6, -1.6), (443.6, 21.4)], PT, *sorted(yl(2.6)), 5)); cut(o, prism('c', [(262.4, 31.2, 9), (262.4, 12.6, 9), (118, 12.6), (118, 31.2)], PT, *sorted(yl(1.4)), 8)); cut(o, prism('c', [(248.4, 25.4, 3.3), (248.4, 18.4, 3.3), (133.0, 18.4, 1), (133.0, 25.4, 1)], PT, *sorted((e * 13, e * 40))))
        cut(o, prism('c', [(188.0, -7.0, 3), (188.0, -25.4, 4), (170.6, -25.4, 2), (169.6, -11, 6), (174, -6.0, 4)], PT, *sorted(yl(4.0)))); [cut(o, box('c', a - .35, a + .35, *sorted(y(.8)), 4, 60, PT)) for a in (324.6, 284.8)]; cut(o, lathe('c', [(e * (HI - .9), 13.9), (e * 40, 13.9), (e * 40, 14.8), (e * (HI - .9), 14.8), (e * (HI - .9), 13.9)], PT, at=(-303.4, 0, 18.8), axis='y', seg=56)); cut(o, lathe('c', [(e * (HI - 3), 6.7), (e * 40, 6.7)], PT, at=(-303.4, 0, 18.8), axis='y', seg=36))
        cut(o, lathe('c', [(e * (HI - 1.0), 9.5), (e * 40, 9.5)], PT, at=(-557.4, 0, 27.6), axis='y', seg=44)); cut(o, lathe('c', [(e * (HI - 9), 4.5), (e * 40, 4.5)], PT, at=(-557.4, 0, 27.6), axis='y', seg=28)); [cut(o, box('c', *sorted(q[:2]), *sorted(y(.55)), *sorted(q[2:]), PT)) for q in ((538.0, 538.6, 9, 38.6), (538.0, 571, 38.0, 38.6))]
        cut(o, lathe('c', [(e * (LO - 1.8), 12.2), (e * 40, 12.2)], PT, at=(-490.6, 0, -49.0), axis='y', seg=52)); cut(o, lathe('c', [(e * (LO - 1.0), 10.6), (e * 40, 10.6)], PT, at=(-446.6, 0, -64.6), axis='y', seg=48))
    cut(o, prism('c', [(437.6, 16.4, 2.4), (437.6, .4, 2.4), (351.8, .4, 2.4), (351.8, 16.4, 2.4)], PT, -40, -10)); [cut(o, lathe('c', [(e * 9, 5.4), (e * 40, 5.4)], PT, at=(-529.6, 0, -32.0), axis='y', seg=32)) for e in (-1, 1)]; cut(o, lathe('c', [(-40, 2.4), (40, 2.4)], PT, at=(-341.2, 0, -20.4), axis='y', seg=20)); cut(o, box('c', 176, 283, -8.4, 8.4, 38, 60, PT)); return [settle(o, 34)]


def trims():
    """옆면에 붙거나 도드라진 것들"""
    L = []
    for e in (-1, 1):
        y = lambda a, b: sorted((e * a, e * b)); f = prism('port', [(442.0, 19.0, 4), (442.0, -2.4, 4), (347.4, -2.4, 4), (347.4, 19.0, 4)], PT, *y(LO - 2, LO + .9)); cut(f, prism('c', [(438.4, 17.2, 2.4), (438.4, -.4, 2.4), (351.0, -.4, 2.4), (351.0, 17.2, 2.4)], PT, *y(LO - 6, 60))); L.append(fin(f, .6, 2, 30))
        if e > 0: p = prism('blank', [(439, 17.4, 2), (439, -.6, 2), (350.6, -.6, 2), (350.6, 17.4, 2)], PT, *y(LO - 3, LO - .5)); [cut(p, prism('c', [(360 + 9 * i, 14, .8), (361.6 + 9 * i, 14, .8), (361.6 + 9 * i, 2.6, .8), (360 + 9 * i, 2.6, .8)], PT, *y(LO - 1.1, 60))) for i in range(9)]; L.append(fin(p, .5, 1))
        q = prism('cover', [(478.0, 19.6, 2), (478.0, .8, 2), (444.4, .8, 1), (444.4, 5.4, 1), (449, 5.4, 1), (449, 16.6, 1), (444.4, 16.6, 1), (444.4, 19.6, 1)], AN, *y(LO - 4, LO - .7)); L.append(fin(q, .6, 2, 30)); L.append(screw(454.6, 11.0, e, LO - .9, 4.2, 1.2, PH, 2.0))
        L += [patch('pA', PT, ((420.4, -24.4), (446.0, -24.4), (446.0, -53.0), (420.4, -68.0)), .7, e, 8, 8, 3.0), patch('pB', PT, ((354.4, -24.4), (417.4, -24.4), (417.4, -46.6), (354.4, -46.6)), .7, e, 14, 7, 3.0)]
        L.append(weighted(lathe('but', [(e * 18, 0), (e * 18, 7.4), (e * (LO + 1.0), 7.4), (e * (LO + 1.8), 6.4), (e * (LO + 1.9), 0)], PT, at=(-430.0, 0, -35.2), axis='y', seg=40)))
        L.append(weighted(lathe('disc', [(e * 16, 0), (e * 16, 9.4), (e * (LO + .1), 9.4), (e * (LO + .5), 8.8), (e * (LO + .5), 0)], PT, at=(-490.6, 0, -49.0), axis='y', seg=44))); L.append(pin(490.6, -48.6, e * 20, e * (LO + 1.1), 3.7, CO, 26)); L.append(weighted(lathe('disc2', [(e * 16, 0), (e * 16, 9.6), (e * (LO + .4), 9.6), (e * (LO + .8), 9.0), (e * (LO + .8), 0)], PT, at=(-446.6, 0, -64.6), axis='y', seg=44))); L.append(pin(446.6, -64.4, e * 20, e * (LO + 1.4), 3.7, ST, 26))
        L.append(screw(146.0, 34.8, e, surf(146.0, 34.8) - .5, 4.2, 1.4, PH, 2.1)); L += [screw(a, z, e, LO + .2, 3.6, 1.0, PH, 1.8) for a, z in ((411.6, -52.0), (356.4, -33.2))]; L.append(slot(549.4, e * (LO - 1.0), -72.4, 4.7, ST, 25, 1.4)); L.append(pin(198.8, -17.6, e * 18, e * (LO + .3), 2.1, PH, 16)); L.append(pin(341.2, -20.4, e * 15, e * 17, 2.2, ST, 16))
        s = lathe('sock', [(e * 14, 5.0), (e * 14, 6.6), (e * (HI - .5), 6.6), (e * (HI - .1), 6.1), (e * (HI - .1), 5.0), (e * (HI - .7), 4.4), (e * 16, 4.4), (e * 16, 0)], ST, at=(-303.4, 0, 18.8), axis='y', seg=36); L.append(weighted(s)); L.append(fin(box('key', 301.0, 305.8, *y(16, HI - 1.4), 14.2, 23.4, ST), .8)); L.append(weighted(lathe('qd', [(e * 14, 0), (e * 14, 4.4), (e * (HI - 1.4), 4.4), (e * (HI - 1.4), 3.0), (e * (HI - 5), 2.6), (e * (HI - 5), 0)], ST, at=(-557.4, 0, 27.6), axis='y', seg=28)))
        P = thru([(505, -72.6), (470, -71.4), (440, -70.6), (433, -72.4), (427.4, -76.2), (421.6, -76.6), (417.6, -73.0), (411.4, -61.4), (404.6, -51.8), (399, -50.0), (380, -49.8), (352, -50.4)], 4, False); n = len(P); R_ = []            # 탄창구 둘레의 도드라진 테
        for i, (a, b) in enumerate(P): d = (Vector(P[min(i + 1, n - 1)]) - Vector(P[max(i - 1, 0)])).normalized(); k = 1.5 * min(1, i / 3, (n - 1 - i) / 2) + .05; R_.append([(-(a - q * d.y), e * (LO + h * k / 1.5), b + q * d.x) for q, h in ((-2.2, -1.2), (-1.7, .9), (-.7, 1.5), (.7, 1.5), (1.7, .9), (2.2, -1.2))])
        L.append(weighted(loft('rim', R_, PT))); L.append(fin(prism('ridge', [(461.0, -18), (459.4, -18), (460.4, -69, 1), (463.6, -69, 1)], PT, *y(LO - 1, LO + .9)), .7, 2))
        # 손잡이 옆판의 가로 무늬
        F = lambda z: float(np.interp(-z, [44, 60, 80, 100, 120, 133], [233.6, 236.0, 239.4, 243.0, 245.6, 246.6])); B = lambda z: float(np.interp(-z, [44, 60, 80, 100, 120, 133], [259.4, 265.0, 270.0, 274.0, 276.8, 277.4])); L.append(patch('gp', PT, ((F(-43.4), -43.4), (B(-43.4), -43.4), (B(-133), -133), (F(-133), -133)), .45, e, 12, 26, 2.0))
        for i, z in enumerate((-49.4, -59.4, -69.4, -79.8, -90.2, -100.6, -111.2, -122.0)): L.append(patch('gr', PT, ((F(z) + 1.4, z + 3.3), ((B(z) - 2.4) if i != 3 else 259.0, z + 3.3), ((B(z) - 2.0) if i != 3 else 259.0, z - 3.3), (F(z) + 1.8, z - 3.3)), 1.15, e, 9, 3, 1.4))
        L.append(screw(265.6, -79.8, e, surf(268.6, -79.8) - 1.4, 3.4, 1.2, ST, 1.7)); L.append(weighted(lathe('sdisc', [(e * 16, 0), (e * 16, 16.6), (e * (LO + .2), 16.6), (e * (LO + .7), 16.0), (e * (LO + .7), 0)], PT, at=(-238.0, 0, -13.6), axis='y', seg=60)))
        k = prism('lipf', [(133.4, 28.0, 1), (133.4, 14.6, 1), (124.6, 14.6, 4), (120.4, 19, 5), (122.6, 28.4, 3)], AN, *y(17, LO - .4)); L.append(fin(k, .8, 2)); L.append(fin(prism('rs', [(248, 24.8), (248, 19), (134, 19), (134, 24.8)], PH, *y(12.0, 14.6)), .3))
    L.append(fin(box('fill', 113, 150, -12.6, 12.6, 15.4, 29.4, PH), .6)); return L


def toprail():
    """몸통 위의 긴 레일과 받침"""
    r = picatinny('urail', 155.4, 13, ZT, AN, 0, base=1.0); b = prism('ubase', [(154.4, 40), (143.2, 40.6, 2), (150.4, 45.4, 2), (157, 46.6), (286.4, 46.6, 2), (286.4, 40)], AN, -11.6, 11.6); L = [fin(r, .35, 1, 30), fin(b, .8, 2)]
    for e in (-1, 1): L += [screw(a, 42.6, e, 11.2, 3.2, 1.2, PH, 1.6) for a in (166, 250)]
    k = lathe('sling', [(43, 0), (43, 8.0), (50.4, 8.0), (52.2, 6.8), (52.2, 0)], ST, at=(-343.0, 0, 0), axis='z', seg=40); cut(k, box('c', 338, 348, -1.4, 1.4, 51.0, 60, ST)); L.append(weighted(k)); return L


def cut_mag(L): return [move(o, x=MB) for o in L]
_s = importlib.util.spec_from_file_location('g_m4mag', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm4.py')); M4 = importlib.util.module_from_spec(_s); _s.loader.exec_module(M4)


# ── 움직이는 것 ──
def bolt():
    o = prism('bolt', [(352.6, 1.6, 1), (352.6, 15.4, 2), (470, 15.4, 2), (470, 1.6, 1)], ST, -17.4, 6); cut(o, prism('c', [(340, 9.4, 1), (340, 40), (368, 40), (368, 9.4, 2)], ST, -40, 40)); cut(o, prism('c', [(388, 11.4, 1.2), (432, 11.4, 1.2), (432, 9.2, 1.2), (388, 9.2, 1.2)], ST, -30, -16.2)); L = [fin(o, .8, 2)]; L.append(fin(prism('ext', [(356, 3.0, 1), (356, 6.6, 1), (398, 8.0, 1), (398, 3.0, 1)], PH, -18.2, -16.8), .4)); L.append(weighted(lathe('head', [(346, 0), (346, 7.6), (347, 8.4), (360, 8.4), (360, 0)], ST, at=(0, 0, 0), seg=32))); return L
def charge():
    """왼쪽 앞의 장전 손잡이"""
    k = 26; R_ = []; g = lambda v, e: math.copysign(abs(v) ** e, v)
    for h, a, b in ((14, 6.0, 3.0), (23.6, 6.0, 3.0), (24.4, 7.4, 5.0), (26, 8.4, 5.8), (36, 8.8, 6.0), (42, 8.4, 5.8), (44.4, 7.2, 4.8), (45.4, 4.4, 2.8)): R_.append([(-(146.0 + a * g(cos(t), .7)), h, 21.9 + b * g(sin(t), .7)) for t in [2 * pi * i / k for i in range(k)]])
    o = loft('knob', R_, PO); [cut(o, box('c', 130, 160, 28.4 + 3 * i, 29.6 + 3 * i, 21.9 + s * 5.2, 21.9 + s * 9, PO)) for i in range(5) for s in (-1, 1)]; return [fin(o, .3, 1, 34)]
def trigger(): return [fin(prism('trig', [(209, -22), (207.4, -36, 8), (205.0, -46, 12), (202.6, -54, 8), (198, -59.6, 5), (191.0, -61.4, 1.2), (190.2, -59.8, 1.2), (194.4, -55.8, 8), (197.2, -48, 12), (197.0, -40, 12), (193.6, -31, 8), (193, -22)], PO, -4.4, 4.4, 6), 1.4, 3, 30)]
def selector():
    """둥근 머리에 앞을 가리키는 뿔이 난 조정간"""
    L = []
    for e in (-1, 1): o = prism('sel', [(238 + 8.4 * cos(t), -16.6 + 8.4 * sin(t)) for t in np.linspace(radians(-138), radians(138), 25)] + [(225.4, -16.0), (225.4, -17.2)], PO, *sorted((e * 20, e * (LO + 6.4)))); fin(o, 2.0, 3, 25); L += [o, pin(238, -16.6, e * 20, e * (LO + 6.8), 1.3, ST, 14, .3)]
    return L
def catch():
    """방아쇠 앞의 탄창 멈치 단추"""
    L = []
    for e in (-1, 1): o = prism('mc', [(182.4, -8.6, 2), (182.4, -23.6, 2), (172.4, -23.6, 2), (172.4, -8.6, 2)], PO, *sorted((e * 15, e * (LO + 1.2)))); [cut(o, box('c', 173.6 + 2.2 * i, 174.6 + 2.2 * i, *sorted((e * (LO + .3), e * 40)), -40, 0, PO)) for i in range(4)]; L.append(fin(o, .5, 1))
    return L
def rounds(): return M4.b.rounds()
def rails():
    L = []
    for t in (90, -90): r = picatinny('srail', 70, 5, 33.0, AN, t, base=2.0); L.append(fin(move(r, z=-4), .3, 1, 30))
    return L


# ── 앞손잡이 ──
def handguard():
    """통 모양 덮개. 앞은 접시처럼 벌어지고 아래로 턱이 진다"""
    K = 72; T_ = [(41.4, 7, -5, 9.0), (41.9, 12.4, -11, 14.6), (43.6, 18.8, -20.6, 20.4), (46.2, 23.4, -29.4, 24.0), (49.6, 26.8, -36.0, 26.2), (53.4, 28.4, -39.2, 26.8), (56.8, 28.2, -38.6, 26.4), (59.6, 27.6, -34.6, 25.8), (61.4, 27.3, -29.4, 25.5), (62.4, 27.2, -26.8, 25.4), (65, 27.0, -25.4, 25.2)]; M_ = [t[0] for t in T_]
    from scipy.interpolate import PchipInterpolator as PC
    A = np.array(T_ + [(112, 27.0, -25.4, 25.2), (128, 27.0, -27.4, 25.0), (142, 26.2, -29.0, 24.6), (152, 24.6, -27.4, 23.6)]); f = [PC(A[:, 0], A[:, i]) for i in (1, 2, 3)]
    def ring(m, d=0, sm=0):
        t_, b, w = (float(q(m)) for q in f); t_, b, w = t_ - d, b + d, w - d; zc = 1.0 if m > 61 else (t_ + b) / 2 + 1.0 * min(1, max(0, (m - 41) / 20)); n = 2 / 2.25; return [(-m, w * math.copysign(abs(cos(a)) ** n, cos(a)), zc + ((t_ - zc) if sin(a) > 0 else (zc - b)) * math.copysign(abs(sin(a)) ** n, sin(a))) for a in [2 * pi * i / K for i in range(K)]]
    R_ = [ring(m) for m in M_]
    for c in (74.6, 89.4, 104.6): R_ += [ring(c - 1.1), ring(c - .7, .7), ring(c + .7, .7), ring(c + 1.1)]
    R_ = sorted(R_ + [ring(m) for m in (45, 48, 51.6, 55.2, 58.4, 70, 82, 97, *np.arange(108, 152, 4.0), 152)], key=lambda r: -r[0][0]); o = loft('hg', R_, PT); cut(o, lathe('c', [(62, 17.8), (170, 17.8)], PT, at=(0, 0, 1.0), seg=56)); cut(o, lathe('c', [(30, 11.2), (60, 11.2)], PT, seg=44)); cut(o, box('c', 118, 170, -17.8, 17.8, 6, 60, PT))
    for e in (-1, 1):
        cut(o, prism('c', [(170, 40), (170, -16.4)] + [(131 + 25 * cos(t), 9.6 + 25 * sin(t)) for t in np.linspace(radians(266), radians(128), 33)] + [(112, 40)], PT, *sorted((e * 20.0, e * 40)))); cut(o, lathe('c', [(e * 10, 8.6), (e * 40, 8.6)], PT, at=(-66.4, 0, 7.0), axis='y', seg=44)); cut(o, lathe('c', [(e * 10, 2.0), (e * 40, 2.0)], PT, at=(-80.4, 0, 8.2), axis='y', seg=18))
        [cut(o, cap(a - 3.6, a + 3.6, 24.6, 1.9, *sorted((e * 6, e * 30)), m=PT, k=5)) for a in (66, 81, 96, 111)]
    [cut(o, lathe('c', [(e * 20.4, 5.0), (e * 40, 5.0)], PT, at=(-48.8, 0, 8.6), axis='y', seg=36)) for e in (-1, 1)]; L = [fin(o, .5, 1, 30)]
    for e in (-1, 1):
        L.append(screw(48.8, 8.6, e, 20.4, 3.6, 1.2, PH, 1.9))
        for a, z in ((94.6, 8.6),): y = 24.2; L.append(weighted(lathe('ring', [(e * 18, 0), (e * 18, 5.0), (e * (y + 1.0), 5.0), (e * (y + 1.5), 4.4), (e * (y + .4), 3.6), (e * (y + .4), 0)], PT, at=(-a, 0, z), axis='y', seg=30))); L.append(screw(a, z, e, y + .2, 3.2, .8, PH, 1.8))
    r = picatinny('frail', 72.0, 7, 38.6, AN, 0, base=.8); b = bar('fbase', mirror([(-9.4, 25), (-9.4, 32.2, 1), (-7.9, 32.6)]), AN, 68.6, 139.6); u = picatinny('brail', 64.4, 7, 37.6, AN, 180, base=.8); c = bar('bbase', mirror([(-9.4, -23), (-9.4, -31.2, 1), (-7.9, -31.6)]), AN, 62.6, 133.6); L += [fin(r, .35, 1, 30), fin(b, .6, 1), fin(u, .35, 1, 30), fin(c, .6, 1)]; return L


def barrel(d):
    P = [(d + 33, 0), (d + 33, 5.6), (d + 33.8, 6.3)] + [q for i in range(6) for q in ((d + 35 + i * 1.8, 6.3), (d + 35.7 + i * 1.8, 5.7), (d + 36.4 + i * 1.8, 6.3))] + [(d + 47, 6.3), (d + 47.2, 7.2), (d + 48, 8.2), (d + 52, 8.6), (76, 8.6), (76, 9.8), (150, 9.8), (150, 0)]; o = lathe('barrel', P, PH, seg=56); cut(o, lathe('c', [(d + 26, 4.4), (d + 33.8, 2.9), (d + 120, 2.9)], PH, seg=24)); L = [weighted(o)]
    g = lathe('gb', [(58, 9), (58, 13.0), (59, 14.0), (75, 14.0), (76, 13.0), (76, 9)], PH, seg=48); L.append(weighted(g)); L.append(weighted(lathe('gt', [(60, 0), (60, 5.4), (150, 5.4), (150, 0)], ST, at=(0, 0, 14.6), seg=28))); return L


# ── 가늠자 ──
def irons(up):
    L = []; c = (56.6, 34.0); b = prism('fsb', [(50.8, 26), (51.6, 40.6, 5), (56, 45.6, 5), (60.8, 44.0, 4), (68, 33.6, 3), (68, 26)], PH, -8.6, 8.6); cut(b, box('c', 40, 90, -5.4, 5.4, 31.4, 60, PH)); L += [fin(b, 1.0, 2), slot(56.6, -8.4, 40.4, 3.0, ST, 60, 1.0), slot(56.6, 8.4, 40.4, 3.0, ST, 60, 1.0)]
    f = bar('fl', mirror([(-4.8, 32, 1), (-4.8, 50, 4), (-9.6, EYE - 9, 5), (-9.6, EYE + 1, 5), (-6.6, EYE + 5.4, 1.5), (-5.0, EYE + 4.0, 1), (-7.0, EYE - 1, 6), (-7.0, EYE - 8, 6), (-2.4, EYE - 11.4, 3)]), PH, 53.6, 59.6, 5); cut(f, bar('c', mirror([(-2.6, 46, 1.4), (-2.6, EYE - 16, 1.4)]), PH, 40, 80)); F_ = [fin(f, .5, 2), weighted(lathe('fp', [(EYE - 13, 2.4), (EYE - 6.4, 2.4), (EYE - 5.4, 1.1), (EYE, .9), (EYE, 0)], ST, at=(-56.6, 0, 0), axis='z', seg=18))]
    r = prism('rsb', [(262.0, ZT - 5.8, 1), (262.0, ZT + 3.0, 1.5), (278.6, ZT + 3.0, 1.5), (278.6, ZT - 5.8, 1)], PH, -12.6, 12.6); cut(r, bar('c', [(-10.8, 20), (10.8, 20), (10.8, ZT - 3), (8, ZT + .06), (-8, ZT + .06), (-10.8, ZT - 3)], PH, 200, 320)); L += [fin(r, .7, 2), pin(270.2, ZT + 4.4, -9.0, 9.0, 2.6, ST, 20)]
    a = bar('rl', mirror([(-7.4, ZT + 2, 1), (-7.4, ZT + 11, 3), (-6.4, EYE - 6, 5), (-6.4, EYE + 6.4, 6)]), PH, 268.0, 272.4, 5); cut(a, lathe('c', [(200, 2.8), (269.6, 2.8), (273, 5.0)], PH, at=(0, 0, EYE), seg=36)); cut(a, bar('c', mirror([(-3.6, ZT + 5, 1.6), (-3.6, EYE - 9, 2)]), PH, 200, 300)); R_ = [fin(a, .5, 2)]; w = lathe('wk', [(7.0, 0), (7.0, 5.4), (12.4, 5.4), (13.2, 4.6), (13.2, 0)], PH, at=(-270.2, 0, ZT + 8.4), axis='y', seg=28); R_.append(weighted(w))
    if not up:
        for Q, (cm, cz), d in ((F_, c, 90), (R_, (270.2, ZT + 4.4), -90)): M = Matrix.Translation((-cm, 0, cz)) @ Matrix.Rotation(radians(d), 4, 'Y') @ Matrix.Translation((cm, 0, -cz)); [o.data.transform(M) for o in Q]
        [bpy.data.objects.remove(o, do_unlink=True) for o in F_]; F_ = []                          # 앞 가늠쇠는 받침 속으로 접혀 보이지 않는다
    return L + F_ + R_


# ── 어깨받침 ──
def pad(x):
    """뒤끝의 고무판. x 만큼 두껍다"""
    Z_ = [(24.4, 579.4, 582.0, 17), (22.6, 579.4, 583.6, 18.6), (10, 579.8, 584.8, 19.6), (0, 579.0, 585.2, 19.8), (-14, 578.0, 584.2, 19.8), (-34, 576.4, 582.0, 19.6), (-52, 575.0, 580.2, 19.4), (-64, 574.2, 579.2, 18.8), (-66.4, 574.0, 577.4, 17)]; from scipy.interpolate import PchipInterpolator as PC
    A = np.array(Z_)[::-1]; f = [PC(A[:, 0], A[:, i]) for i in (1, 2, 3)]; zz = np.unique(np.r_[A[:, 0], np.linspace(-64, 22, 30)]); R_ = []
    for z in zz: a, b, w = (float(q(z)) for q in f); b += x; R_.append([(-m, y, z) for m, y in fillet([(a - 3, -w, 0), (a - 3, w, 0), (b, w, 3.4), (b, -w, 3.4)], 4)])
    k = min(len(q) for q in R_); R_ = [[q[int(round(i * (len(q) - 1) / (k - 1)))] for i in range(k)] for q in R_]; o = loft('pad', R_, RU); fin(o, .6, 2, 50); L = [o]; g = lambda z: float(f[1](z)) + x
    for i in range(14): z = -58 + 6.0 * i; L.append(fin(box('rb', g(z) - 1.0, g(z) + .9, -14.6, 14.6, z - 1.3, z + 1.3, RU), .8, 1))
    if x > 5: q = prism('spc', [(577, 26.6, 2), (577 + x - 2, 26.0, 2), (575 + x - 2, -68, 2), (571.4, -69.6, 2)], PO, -20.6, 20.6); fin(q, 1.0, 2); L.append(q)
    return L


def build():
    G = {}; G['body'] = dict(main=shell() + trims() + toprail(), bolt=bolt(), charge=(charge(), (-146.0, 0, 21.9)), trigger=(trigger(), (-202, 0, -26)), selector=(selector(), (-238.0, 0, -16.6)), catch=catch(), rails=rails(), rounds=rounds())
    G['front/std'] = dict(main=handguard() + barrel(0)); G['front/long'] = dict(main=handguard() + barrel(-84)); G['iron/std'] = dict(main=irons(0)); G['iron/up'] = dict(main=irons(1)); G['stock/std'] = dict(main=pad(0)); G['stock/thick'] = dict(main=pad(20))
    G['mag/30'] = dict(main=cut_mag(M4.b.magazine())); G['mag/20'] = dict(main=cut_mag(M4.mag20())); G['mag/p30'] = dict(main=cut_mag(M4.magp30())); return G
