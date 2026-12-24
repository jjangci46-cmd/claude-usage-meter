"""SVD 형 지정사수소총 (게임용 겉모습만). m 은 소염기를 뺀 총열의 맨 끝에서 뒤로 잰 mm"""
from kit import *
from scipy.interpolate import PchipInterpolator as PC
RX, RY, RZ = (lambda d: Matrix.Rotation(radians(d), 3, 'X')), (lambda d: Matrix.Rotation(radians(d), 3, 'Y')), (lambda d: Matrix.Rotation(radians(d), 3, 'Z'))
NAME = 'SVD 지정사수소총'; DEFAULT = dict(front='std', stock='wood', mag='10')
PH, BL, ST, WD, WK, PO, PT, AN, RU, BR = 'phos', 'blued', 'steel', 'wood', 'wooddark', 'poly', 'polytex', 'anod', 'rubber', 'brass'
EYE, MI = 48.0, 584.0                                                                              # 가늠선 높이, 가늠자 홈의 자리
RAIL, NR, ZR = 640.0, 16, 46.0                                                                     # 옆 받침 위 레일
SOCKETS = {'optic': (722, 0, ZR), 'optic0': (664, 0, ZR), 'optic1': (772, 0, ZR), 'irons': (MI, 0, EYE), 'eject': (642, -15, 15), 'grip': (823, 0, -62), 'gripend': (848, 0, -118), 'trigger': (772, 0, -47), 'maggrab': (662, 0, -70), 'butt': (1168, 0, -76)}
for _k, _m in (('std', 14), ('short', 69)): SOCKETS.update({f'front/{_k}:muzzle': (_m, 0, 0), f'front/{_k}:under': (318, 0, -32), f'front/{_k}:right': (318, -29, 8), f'front/{_k}:left': (318, 29, 8), f'front/{_k}:hold': (400, 0, -22)})


# ── 도구 ──
def fin(o, w=.4, seg=2, ang=32): return weighted(bevel(o, w, 1 if w <= .5 else seg, ang))              # 얇은 모따기는 한 단이면 충분하다
def pebble(n, P, H, m, w, r, step=13., rings=(.07, .28, .6, 1.)):
    """옆모습 P(구멍 H)를 두께 ±w 로 만들고 가장자리를 반지름 r 로 둥글린다. 가장자리까지의 거리로 두께를 정하므로 좁은 곳에서도 깨지지 않는다"""
    from mathutils.geometry import delaunay_2d_cdt
    def even(Q):
        Q = [Vector(q) for q in fillet(Q, 7)]; O = []
        for i, q in enumerate(Q):
            t = Q[(i + 1) % len(Q)]; k = max(1, int((t - q).length / step)); O += [q.lerp(t, j / k) for j in range(k)]
        return [q for i, q in enumerate(O) if (q - O[i - 1]).length > .05]
    L = [even(P)] + [even(h) for h in H]; A = np.array([q for l in L for q in l]); B = np.array([l[(i + 1) % len(l)] for l in L for i in range(len(l))]); D = B - A; LL = (D ** 2).sum(1)
    def dist(p): t = np.clip(((p - A) * D).sum(1) / LL, 0, 1); return float(np.hypot(*(p - A - D * t[:, None]).T).min())
    def inside(p): c = (A[:, 1] > p[1]) != (B[:, 1] > p[1]); x = A[:, 0] + (p[1] - A[:, 1]) / np.where(D[:, 1] == 0, 1e-9, D[:, 1]) * D[:, 0]; return bool((c & (p[0] < x)).sum() % 2)
    V, E, k = [Vector(q) for q in A], [], 0
    for l in L: E += [(k + i, k + (i + 1) % len(l)) for i in range(len(l))]; k += len(l)
    for f_ in rings:
        k = 0; got = []
        for l in L:
            for i, q in enumerate(l):
                t = (l[(i + 1) % len(l)] - l[i - 1]).normalized(); u = Vector((-t.y, t.x)); p = q + u * r * f_
                if not inside(np.array(p)): p = q - u * r * f_
                if inside(np.array(p)) and abs(dist(np.array(p)) - r * f_) < .03 * r and all((p - g).length > step * .22 for g in got[-4:]): got.append(p)
        V += got
    v, _, F, *_ = delaunay_2d_cdt(V, E, [], 0, 1e-4); F = [t for t in F if inside(np.array(sum((v[i] for i in t), Vector((0, 0))) / 3))]; N = len(v); d = [min(r, dist(np.array(q))) for q in v]; y = [w - r + (r * r - (r - q) ** 2) ** .5 for q in d]
    O = [(-q.x, h, q.y) for q, h in zip(v, y)] + [(-q.x, -h, q.y) for q, h in zip(v, y)]; cnt = {}
    for t in F:
        for i in range(3): e = (t[i], t[(i + 1) % 3]); cnt[tuple(sorted(e))] = cnt.get(tuple(sorted(e)), []) + [e]
    return smooth(obj(n, O, [tuple(t) for t in F] + [tuple(i + N for i in reversed(t)) for t in F] + [(e[0][1], e[0][0], e[0][0] + N, e[0][1] + N) for e in cnt.values() if len(e) == 1], m), 60)


def side(n, P, m, e, a, b, seg=6): return prism(n, P, m, *sorted((e * a, e * b)), seg)                # 한쪽 옆면에 붙는 판 (e=-1 오른쪽)
def curve(K, V): f = PC(K, V); return lambda m: float(f(min(max(m, K[0]), K[-1])))
def move(o, x=0, y=0, z=0): o.data.transform(Matrix.Translation((x, y, z))); return o


def spin(o, d, m, z):
    """옆에서 볼 때 (m, z) 둘레로 돌린다. + 는 앞쪽이 내려가는 방향"""
    p = Matrix.Translation((-m, 0, z)); o.data.transform(p @ Matrix.Rotation(radians(d), 4, 'Y') @ p.inverted()); return o


def slot(m0, m1, z, h, y0, y1, h1=None, m=PH, k=8):
    """옆면에 눌러 찍은 길쭉한 홈이나 볼록: y0 에서 반높이 h, y1 에서 h1"""
    h1 = h if h1 is None else h1; R_ = []
    for y, r in ((y0, h), (y1, h1)): a, b = m0 + h, m1 - h; R_.append([(-(b + r * sin(t)), y, z + r * cos(t)) for t in np.linspace(0, pi, k + 1)] + [(-(a - r * sin(t)), y, z - r * cos(t)) for t in np.linspace(0, pi, k + 1)])
    return loft('slot', R_, m)


def bead(p, q, w, y, h, e, m=PH):
    """판을 눌러 도드라진 줄. 옆면 (m, z) 두 점 사이, 옆면 y 에서 h 만큼"""
    a, b = Vector(p), Vector(q); d = b - a; L = d.length; an = math.atan2(d.y, d.x); R_ = []
    for yy, r in ((y - .4, w), (y + h * .55, w * .82), (y + h, w * .45)):
        r_ = []
        for t in np.linspace(0, pi, 7): r_.append((L + r * sin(t), r * cos(t)))
        for t in np.linspace(0, pi, 7): r_.append((-r * sin(t), -r * cos(t)))
        R_.append([(-(a.x + u * cos(an) - v * sin(an)), e * yy, a.y + u * sin(an) + v * cos(an)) for u, v in r_])
    return weighted(loft('bead', R_, m))


def rivet(m0, z0, e, y=16.2, r=2.9, h=1.3, m=PH): return weighted(lathe('rivet', [(e * (y - .5), r), (e * (y + .15), r)] + [(e * (y + .15 + h * sin(t)), r * cos(t) ** .8) for t in (.4, .85, 1.25)] + [(e * (y + .15 + h), 0)], m, at=(-m0, 0, z0), axis='y', seg=16))
def pin(m0, z0, y0, y1, r, m=ST, seg=18, c=.35):
    """양 끝을 모따기한 짧은 원기둥 (y 방향)"""
    s = 1 if y1 > y0 else -1; return weighted(lathe('pin', [(y0, 0), (y0, r - c), (y0 + s * c, r), (y1 - s * c, r), (y1, r - c), (y1, 0)], m, at=(-m0, 0, z0), axis='y', seg=seg))


def torus(n, R0, r, at, m, turn=None, seg=36, k=10):
    o = lathe(n, [(r * cos(t), R0 + r * sin(t)) for t in [i * 2 * pi / k for i in range(k + 1)]], m, seg=seg)
    if turn: o.data.transform(turn.to_4x4())
    return weighted(move(o, *at))


# ── 몸통 ──
BM, BZ = 556.0, -30.6                                                                              # 몸통 앞끝, 바닥 높이


def receiver():
    """깎아 만든 쇠 몸통. 위가 트인 ㄷ자"""
    P = fillet([(-16.4, 7.0), (-16.4, BZ, 3.6), (16.4, BZ, 3.6), (16.4, 7.0), (14.2, 7.0), (14.2, BZ + 2.4, 1.6), (-14.2, BZ + 2.4, 1.6), (-14.2, 7.0)], 6); o = loft('receiver', [[(-m0, y, z) for y, z in P] for m0 in (BM, 806)], PH)
    cut(o, prism('c', [(624, -60), (624, -20), (712.6, -20), (712.6, -60)], PH, -13.9, 13.9)); cut(o, prism('c', [(758, -60), (758, -20), (782, -20), (782, -60)], PH, -4.6, 4.6))
    for e in (-1, 1): cut(o, slot(634, 706, -14.6, 6.4, e * 16.45, e * 15.0, 5.0)); cut(o, prism('c', [(550, -1.6), (600, -1.6), (600, -3.0), (550, -3.0)], PH, *sorted((e * 15.8, e * 20))))
    L = [fin(o, .5, 2, 28)]
    f = prism('trun', [(BM + .3, -29.4), (BM + .3, 16.4, 1.6), (560, 17.8, 2), (596.6, 21.0, 1), (596.6, 5.4), (622, 5.4), (622, -18), (604, -29.4)], PH, -15.4, 15.4); cut(f, prism('c', [(597, 40), (597, -14), (640, -14), (640, 40)], PH, -12.6, 12.6)); cut(f, lathe('c', [(550, 9.6), (600, 9.6)], PH, seg=36)); L.append(fin(f, .5, 2, 28))
    L += [fin(prism('lrail', [(596, 5.0), (596, 12.2, .8), (640, 12.2, 1), (646, 5.0)], PH, 13.6, 15.7), .4), box('lback', 598, 654, 13.6, 14.3, 4.6, 15.6, PH), fin(prism('rrail', [(596, 4.4), (596, 6.4, .4), (770, 6.4, 1), (772, 4)], PH, -15.4, -13.6), .3)]
    r = prism('rtrun', [(784, 1), (784, -29), (806, -30.4, 2), (812, -20, 3), (812, 6.4, 2), (792, 6.4, 1), (790, 3)], PH, -14.6, 14.6); L.append(fin(r, .8, 2)); L.append(fin(prism('spring', [(786, 8), (786, 17), (792, 20.6), (799, 20.8, 1.6), (803.4, 16.8, 1.2), (803.4, 12.4, 1), (797, 8), (797, 5), (788, 5)], BL, -5.0, 5.0), .7, 3))
    sp = [(724, 3.4)]
    for i in range(12): sp += [(724.4 + i * 5.2, 3.6), (726.8 + i * 5.2, 5.2)]
    L.append(weighted(lathe('coil', sp + [(790, 3.4)], ST, at=(0, 0, 14.5), seg=10))); L.append(fin(box('hammer', 716, 750, -8, 8, -20, 4.0, BL), 2, 2))
    for e in (-1, 1): L += [pin(m0, z0, e * 15.6, e * 17.0, r_, BL) for m0, z0, r_ in ((744, -17.4, 3.4), (770, -20.4, 3.2), (573, -10, 3.0))]
    L.append(pin(790, -8.0, 15.6, 17.4, 4.4, BL)); return L


def cover():
    """윗덮개: 반원 지붕에 세로 치마. 오른쪽은 장전 손잡이가 지나갈 만큼 열려 있다"""
    def sec(d): a = 15.0 - d; w = 16.0 - d; return [(-w, 4.6), (-w, 18.6), (-a, 20.6)] + [(-a * cos(t), 20.4 + (a + .8) * sin(t)) for t in np.linspace(.12, pi - .12, 26)] + [(a, 20.6), (w, 18.6), (w, 4.6)]
    def prof(d): return [(560, 2), (560, 60), (780.0 - d * .4, 60), (780.0 - d * .4, 36.0 - d), (793.0 - d, 22.4, 3), (796.0 - d, 21.4, 3), (804.6 - d, 9.0, 2), (804.6 - d, 2)]
    o = bar('cover', sec(0), BL, 597.0, 830); cut(o, prism('c', prof(0), BL, -30, 30), op='INTERSECT'); bevel(o, 3.2, 4, 24); q = bar('c', sec(1.4), BL, 590, 830); cut(q, prism('c', prof(1.6), BL, -30, 30), op='INTERSECT'); cut(o, q)
    cut(o, prism('c', [(580, -5), (580, 25.8), (690, 25.8, 7), (698.6, 16.0, 5), (699.6, 14.2, 1), (764, 14.2, 3), (774.6, 4.8, 2), (775, -5)], BL, -40, -1, 9)); cut(o, prism('c', [(580, -5), (580, 12.6), (641, 12.6, 1), (647.4, 5.4), (648, -5)], BL, 1, 40)); L = [fin(o, .3, 2, 30)]
    L.append(bead((776, 11.4), (792, 11.4), 1.3, 16.0, .7, -1, BL)); L.append(bead((660, 11.6), (788, 11.4), 1.8, 16.0, .7, 1, BL)); return L


def rearsight():
    """총열 뒤 덩이와 긴 가늠자"""
    o = prism('rsb', [(501, 7), (501, 34, 2), (504, 37.0, 1.5), (596.8, 36.6, 1), (596.8, 21.4), (562, 18.0, 2), (556, 12), (552, 7)], PH, -13.4, 13.4); cut(o, lathe('c', [(490, 9.4), (610, 9.4)], PH, seg=36)); cut(o, lathe('c', [(585, 11.0), (610, 11.0)], PH, at=(0, 0, 21), seg=36)); fin(o, 1.0, 2, 30); L = [o]
    r = prism('ramp', [(508, 36), (509, 42.2, 3), (511.4, 45.4), (514, 47.4), (517, 47.8), (520, 46.8), (523, 45.2), (534.0, 44.8, 1), (556, 41.8, 10), (595, 38.0, 1), (595, 36)], PH, -9.2, 9.2); cut(r, prism('c', [(512.0, 60), (512.0, 41.6), (536, 41.4), (596, 36.8), (596, 60)], PH, -5.9, 5.9)); L.append(fin(r, .4, 2, 28)); L.append(pin(516, 43.4, -9.8, 9.8, 1.9, BL))
    lf = prism('leaf', [(513, 42.0, 1), (513.4, 45.0, 1), (522, 45.4, 1), (582.6, 45.0), (582.6, 41.4), (524, 41.6)], BL, -5.4, 5.4)
    for i in range(13): cut(lf, box('c', 527 + 3.4 * i, 528.6 + 3.4 * i, 4.3, 8, 40, 47, BL))
    L.append(fin(lf, .2)); L.append(fin(prism('slide', [(571.6, 40.0, 1), (571.6, 45.8, 1), (579.4, 45.8, 1), (579.4, 40.0, 1)], BL, -6.8, 6.8), .4))
    for e in (-1, 1): L.append(weighted(lathe('drum', [(e * 6, 3.4), (e * 7.4, 4.1), (e * 11.2, 4.1), (e * 11.7, 3.6), (e * 11.7, 0)], BL, at=(-575.5, 0, 43.6), axis='y', seg=26)))
    n = prism('notch', [(581.8, 38.8, .8), (582.6, 49.4, .6), (585.4, 50.2, .6), (585.0, 38.8, .8)], BL, -7.6, 7.6); cut(n, box('c', 570, 600, -1.6, 1.6, EYE - 2.2, 60, BL)); L.append(fin(n, .35))
    lv = prism('latch', [(502, 34, 3), (502, 40, 5), (507, 42.6, 5), (514, 40.0, 2), (528, 34.0, 2), (531, 30.0, 2), (526, 24.0, 3), (518, 27.0, 3), (508, 31, 3)], PH, -15.8, -13.0); L.append(fin(lv, .5)); ear = prism('ear', [(501.6, 33), (501.6, 40.6, 5), (506.6, 43.6, 5), (513, 42.0, 3), (516, 35)], PH, -13.2, 12.8); fin(ear, .9, 2); L.append(ear); L.append(pin(507, 38.6, -17.4, -15.0, 3.1, ST)); L.append(pin(507, 38.6, 12.4, 14.0, 3.1, ST)); return L


def guard():
    """방아쇠울과 탄창 멈치"""
    C = [(806.0, -30), (803.0, -46, 14), (788.0, -62.0, 14), (742, -62.4, 12), (733.6, -56, 8), (732.0, -30)]; I = [(733.8, -30), (735.4, -55.0, 7), (742.6, -60.6, 11), (787.2, -60.2, 13), (801.2, -45.4, 13), (804.2, -30)]; L = [fin(prism('guard', C + I, BL, -7.0, 7.0, 7), .45)]
    pl = prism('gplate', [(716, BZ + .4), (806, BZ + .4), (806, BZ - 1.8), (716, BZ - 1.8)], BL, -10.6, 10.6); cut(pl, box('c', 758, 782, -4.6, 4.6, -60, 0, BL)); L.append(fin(pl, .4)); L.append(fin(prism('gfront', [(719, -30), (719, -40, 4), (724, -47.6, 3), (734.4, -48.6, 1.2), (734.4, -30)], BL, -9.0, 9.0), .8, 2)); L.append(pin(726, -39.4, -9.8, 9.8, 1.7, ST))
    c = prism('mcatch', [(712.4, -29.0), (712.4, -31), (715.6, -32.4), (715.6, -41.8, 1), (720, -41.8, 1), (720, -29.0)], ST, -5.0, 5.0); L.append(fin(c, .5)); c = prism('paddle', [(720.4, -40), (721.6, -48, 6), (722.4, -55.0, 6), (726.0, -65.4, .6), (727.6, -65.0, .6), (726.0, -55.0, 6), (724.2, -46.0, 6), (723.6, -40)], ST, -5.4, 5.4); L.append(fin(c, .5)); return L


def sidemount():
    """왼쪽 옆 받침에서 올라와 윗덮개를 감싸는 팔과 레일"""
    p = prism('splate', [(690, -8, 2), (696, -2.0, 2), (776, -2.0, 2), (782, -8, 2), (782, -22.0, 3), (690, -22.0, 3)], PH, 16.0, 18.8); L = [fin(p, .5)]; dv = bar('dove', [(18.2, -18.4), (18.2, -5.4), (22.2, -3.6), (22.2, -20.2)], PH, 693, 779); L.append(fin(dv, .4))
    A = [(19.4, -23.6, 1), (27.8, -23.6, 3), (28.8, -8.0, 6), (25.0, 4.0, 10), (24.0, 24.0, 12), (15.4, 37.2, 7), (8.0, 40.4, 1), (-8.0, 40.4, 1), (-8.0, 37.8, 1), (4.8, 37.6, 5), (13.6, 32.4, 6), (19.0, 21.8, 8), (19.0, 1.0, 3), (23.0, -2.2, 1.5), (23.0, -21.2), (19.4, -21.2)]
    o = bar('arm', A, AN, 642, 794, 5); cut(o, prism('c', [(630, 35.4), (644, 35.4, 3), (670, 24.0, 16), (686.0, 4.0, 10), (692, -10, 6), (692, -40), (630, -40)], AN, -40, 40, 5)); cut(o, prism('c', [(810, 35.4), (792.0, 35.4, 3), (780, 10.0, 14), (776, -4.0, 6), (776, -40), (810, -40)], AN, -40, 40, 5))
    cut(o, prism('c', [(690, 29.0, 5), (724, 29.0, 5), (724, 8, 5), (698, 8, 7)], AN, 12, 40, 4), prism('c', [(735, 29.0, 5), (770, 29.0, 5), (764, 8, 5), (735, 8, 5)], AN, 12, 40, 4)); L.append(fin(o, .7, 2, 30)); L.append(fin(picatinny('orail', RAIL, NR, ZR, AN, 0, base=.4), .3, 1, 30))
    lv = prism('lever', [(702, -18.2, 3), (702, -11.0, 3), (711, -8.6, 6), (750, -11.6, 3), (752.4, -15.0, 1.8), (750, -17.8, 2), (714, -20.2, 6)], BL, 28.6, 31.6); L.append(fin(lv, .8, 2)); L.append(pin(710, -14.4, 27, 33.2, 4.4, ST, 26, .6)); [L.append(weighted(lathe('scr', [(39.8, 3.0), (40.4, 3.0), (40.7, 2.7), (40.7, 0)], ST, at=(-(RAIL + 7.3 + 10.007 * i), 0, 0), axis='z', seg=18))) for i in (2, 12)]; return L


def bolt():
    """노리쇠뭉치와 장전 손잡이"""
    o = bar('carrier', [(-13.4, 7.8), (-13.4, 15.4, 1.2), (-12.2, 16.8, 1), (-11.8, 24.4, 7), (-6.0, 31.4, 5), (6.0, 31.4, 5), (11.8, 24.4, 7), (12.2, 16.8, 1), (13.4, 15.4, 1.2), (13.4, 7.8)], ST, 597.4, 692); cut(o, prism('c', [(664, 40), (672, 26, 8), (700, 25), (700, 40)], ST, -30, 30)); cut(o, box('c', 636, 710, -9, 9, 0, 13.0, ST)); cut(o, prism('c', [(642.2, 16.4), (642.2, 6), (644.2, 6), (644.2, 16.4)], ST, -20, -12.7)); L = [fin(o, .5, 2, 28)]
    L.append(weighted(lathe('head', [(599, 0), (599, 7.6), (600, 8.4), (616, 8.4), (617, 7.4), (664, 7.4), (664, 0)], ST, at=(0, 0, 4.6), seg=32))); R_ = []
    for y, zc, a, h, dm in ((-10.5, 10.6, 4.6, 3.3, 0), (-13.6, 10.6, 4.6, 3.3, 0), (-16.4, 10.6, 4.5, 3.4, .1), (-18.4, 11.2, 4.4, 5.2, .4), (-21.0, 12.1, 4.2, 7.6, .8), (-24.2, 12.8, 3.9, 8.8, 1.1), (-27.4, 13.1, 3.6, 8.5, 1.1), (-30.2, 13.3, 3.2, 7.2, .8), (-32.0, 13.5, 2.5, 5.4, .4), (-32.9, 13.7, 1.4, 3.2, .1)): R_.append([(-(602.8 + dm + a * np.sign(cos(t)) * abs(cos(t)) ** .85), y, zc + h * np.sign(sin(t)) * abs(sin(t)) ** .92) for t in [i * 2 * pi / 28 for i in range(28)]])
    L.append(smooth(loft('handle', R_, ST), 60)); return L


SEL = (786.0, -8.0)                                                                                # 조정간 축


def selector():
    """큰 조정간. 한 칸 내린 단발 자리"""
    c, z = SEL; P = [(c, z - 9.0, 9), (c + 9.0, z - 7.4, 8), (c + 9.4, z + 5.6, 8), (c, z + 8.8, 9), (c - 18, z + 14.4, 6), (c - 24, z + 21.0, 4), (c - 96.6, z + 21.0, 2.4), (c - 101.4, z + 18.6, 2), (c - 101.4, z + 13.6, 1.2), (c - 78, z + 8.2, 6)]
    o = prism('sel', P, BL, -18.4, -17.0, 9); fin(o, .4); L = [o]; L.append(bead((c - 3, z - 7.0), (c - 84, z + 11.4), 1.7, 18.4, .9, -1, BL)); L.append(pin(c, z, -16.6, -20.2, 5.2, BL, 28, .6)); L.append(weighted(lathe('ring', [(-18.1, 6.8), (-18.9, 7.1), (-19.2, 7.5), (-19.2, 8.0), (-18.9, 8.4), (-18.1, 8.7), (-18.1, 6.8)], BL, at=(-c, 0, z), axis='y', seg=32)))
    t = prism('sthumb', [(c - 98.6, z + 15.0, .8), (c - 87.0, z + 12.2, .8), (c - 87.4, z + 10.4, .8), (c - 99.0, z + 13.2, .8)], BL, -25.0, -18.2); L.append(fin(t, .6, 2)); [spin(q, 14, c, z) for q in L]; return L


def trigger():
    P = [(777.6, -24, 2), (776.6, -36, 6), (774.6, -45.0, 12), (768.8, -52.6, 9), (761.6, -56.0, .9), (761.2, -54.2, .9), (767.4, -50.6, 9), (772.0, -44.4, 10), (772.2, -38.0, 8), (767.2, -32.4, 3), (765.8, -24, 2)]; return [fin(prism('trig', P, BL, -4.1, 4.1, 6), .9, 2, 40)]


def rounds():
    """튀어나가는 탄피 (7.62x54R). 테가 있는 바닥이 x=0"""
    return [weighted(lathe('case', [(0, 0), (0, 6.8), (.5, 7.2), (1.4, 7.2), (1.7, 6.1), (2.4, 6.2), (39.0, 5.8), (44.6, 4.3), (53.7, 4.25), (53.7, 3.9), (44, 3.9)], BR, seg=30, R=RZ(180)))]


# ── 앞쪽 ──
ZG = 23.6                                                                                          # 가스관 높이


def barrel(m0):
    """소염기 없는 총열. m0 은 어깨 자리"""
    a = m0 - 14; b = lathe('barrel', [(a, 0), (a, 5.9), (a + .8, 6.7)] + [(a + 1.6 + i * 1.15, 6.8 - .42 * (i % 2)) for i in range(10)] + [(m0 - 1.2, 6.3), (m0, 6.3), (m0, 7.6), (m0 + .5, 8.0), (200, 8.4), (262, 8.8), (263, 9.4), (600, 9.4)], BL, seg=44); cut(b, lathe('c', [(a - 5, 5.4), (a + 1.2, 3.95), (a + 60, 3.95), (a + 60, 0)], BL, seg=24)); return weighted(b)


EARS = [(-5.6, 0), (-5.6, 33.0, 3), (-8.9, 38.0, 3), (-9.6, 43.6, 6), (-8.2, 51.6, 3), (-4.6, 54.4, 2), (-3.4, 52.6, 1), (-6.2, 50.0, 2.4), (-7.4, 43.6, 5), (-6.4, 39.6, 2.5), (-3.0, 37.4, 2)]


def frontsight(d=0):
    """가늠쇠: 양 귀가 위로 거의 맞닿는다. 아래에는 대검 걸이"""
    c = 33.0 + d; o = bar('fsb', EARS + [(-y, z, *r) for y, z, *r in reversed(EARS)], PH, c - 30, c + 30, 5); cut(o, prism('c', [(c - 15, 0), (c - 15, 9), (c - 9.4, 34, 3), (c - 9.4, 44, 3), (c - 6.0, 55, 4), (c + 5.6, 55, 5), (c + 9.4, 44, 4), (c + 9.4, 34, 3), (c + 15, 9), (c + 15, 0)], PH, -20, 20, 5), op='INTERSECT')
    cut(o, prism('c', [(c - 7.6, 13.6, 3.2), (c + 7.6, 13.6, 3.2), (c + 5.4, 23.4, 3), (c - 5.4, 23.4, 3)], PH, -20, 20, 5)); join(o, lathe('r', [(c - 17.6, 10.6), (c - 16.8, 11.2), (c + 16.4, 11.2), (c + 17.2, 10.6)], PH, seg=40)); join(o, prism('lug', [(c - 12, 0), (c - 12, -20.4, 1.4), (c + 3, -20.4, 1.4), (c + 5, -15.6, 1), (c + 14, -14.8, 1.4), (c + 14, 0)], PH, -4.4, 4.4)); cut(o, lathe('c', [(c - 40, 7.9), (c + 40, 7.9)], PH, seg=36)); fin(o, .5, 2, 28)
    p = weighted(lathe('post', [(35, 3.2), (39.6, 3.2), (40.2, 2.1), (42.0, 2.1), (42.6, 1.2), (EYE, 1.1), (EYE, 0)], ST, at=(-c, 0, 0), axis='z', seg=18)); return [o, p, pin(c, 28.8, -6.1, 6.5, 4.2, PH, 28)] + [pin(c + q, -8.4, -6.0, 6.0, 1.4, ST, 12) for q in (-8, 9)]


def gasblock():
    o = lathe('gb', [(208.6, 10.8), (209.4, 11.4), (246.4, 11.4), (247.2, 10.8)], PH, seg=40); join(o, bar('web', [(-8.6, 0), (-8.6, 12, 4), (-10.0, 23.6, 6), (-7.4, 33.0, 5), (7.4, 33.0, 5), (10.0, 23.6, 6), (8.6, 12, 4), (8.6, 0)], PH, 213, 246, 6)); join(o, lathe('gc', [(202, 9.2), (202.8, 10.0), (250, 10.0)], PH, at=(0, 0, ZG), seg=36)); cut(o, lathe('c', [(150, 8.3), (260, 8.3)], PH, seg=36)); L = [fin(o, .5, 1, 27)]
    r = lathe('reg', [(193.6, 0), (193.6, 6.2), (194.4, 7.0), (197.6, 7.0), (198.0, 8.6), (201.6, 8.6), (202.4, 7.4), (204, 7.4)], PH, at=(0, 0, ZG), seg=30); cut(r, box('c', 180, 196.4, -1.3, 1.3, 10, 40, PH)); L.append(weighted(r)); L += [pin(m0, 10.0, -9.8, 9.8, 1.7, ST, 14) for m0 in (219, 239)]
    L.append(fin(prism('swb', [(228, -9), (244, -9), (242, -17, 2), (230, -17, 2)], PH, -3.4, 3.4), .6, 2)); L.append(torus('swl', 7.0, 1.6, (-236, 0, -21.6), PH, RZ(90), 28)); return L


def gastube(m0=248): return weighted(lathe('gastube', [(m0, 8.4), (268, 8.4), (268.8, 9.2), (501, 9.2)], BL, at=(0, 0, ZG), seg=40))


HW, HB, HTP = curve([268, 280, 330, 420, 490, 500], [18.4, 19.6, 20.6, 21.4, 21.0, 20.2]), curve([268, 330, 430, 480, 500], [-18.4, -20.4, -23.4, -24.8, -24.4]), curve([268, 300, 420, 500], [36.6, 38.0, 39.0, 38.0])


def handguard():
    """나무 덮개. 왼쪽과 오른쪽 두 짝이 위아래에서 만나고 옆면에 긴 바람구멍이 두 줄"""
    def sec(m0, d=0, n=2.7, k=52):
        w, a, b = HW(m0) - d, HTP(m0) - d, HB(m0) + d; c, h = (a + b) / 2, (a - b) / 2; O = []
        for i in range(k): t = 2 * pi * i / k; O.append((-m0, w * np.sign(sin(t)) * abs(sin(t)) ** (2 / n), c + h * np.sign(cos(t)) * abs(cos(t)) ** (2 / n)))
        return O
    M_ = [268.2, 269.0] + list(np.linspace(280, 490, 14)) + [499.2, 500]; o = loft('hand', [sec(m0, .7 if i in (0, len(M_) - 1) else 0) for i, m0 in enumerate(M_)], WD); q = bar('c', [(-13.6, -11, 8), (-13.6, 33, 8), (13.6, 33, 8), (13.6, -11, 8)], WD, 260, 510, 5); cut(o, q)
    for z0 in (21.0, -2.0):
        for i in range(3): cut(o, slot(290 + 66 * i, 344 + 66 * i, z0, 4.4, -40, 40, m=WD, k=6))
    cut(o, box('c', 260, 510, -.5, .5, 32, 50, WD)); cut(o, box('c', 260, 510, -.5, .5, -40, -9, WD)); L = [fin(o, .4, 1, 34), fin(box('shield', 272, 498, -1.0, 1.0, 8.5, 16, PH), .3)]
    H = lambda m0, d: [(-m0, y * (1 - d / 18), 9.1 + (z - 9.1) * (1 - d / 27)) for _, y, z in sec(268.2)]; c = loft('cap', [H(256.8, 2.2), H(257.8, .8), H(267.6, .6), H(268.6, .9)], PH); cut(c, lathe('c', [(240, 8.9), (280, 8.9)], PH, seg=32)); cut(c, lathe('c', [(240, 8.6), (280, 8.6)], PH, at=(0, 0, ZG), seg=32)); L.append(fin(c, .5, 1, 30)); lv = prism('clv', [(258.4, -4, 1), (266.4, -4, 1), (266.4, 14, 2), (258.4, 14, 2)], PH, -21.6, -17.4); L.append(fin(lv, .6, 2))
    R = lambda m0, d: [(-m0, y * (1 - d / 18), 6.8 + (z - 6.8) * (1 - d / 27)) for _, y, z in sec(500)]; f = loft('fer', [R(499.6, 1.6), R(500.4, .6), R(505.0, .6), R(506, 1.6)], PH); L.append(fin(f, .5, 1, 30)); return L


def rails():
    """부착물을 달 때만 보이는 조임 레일"""
    u = [fin(picatinny('ru', 290, 6, 32, AN, 180, base=1.6), .3, 1, 30)]; k = bar('band', [(-9, -20, 2), (9, -20, 2), (9, -26, 1), (-9, -26, 1)], AN, 292, 343); u.append(fin(k, .5)); s = []
    for t in (90, -90): s.append(fin(move(picatinny('rs', 290, 6, 29, AN, t, base=1.6), z=8), .3, 1, 30))
    return u, s


def front(d):
    u, s = rails(); return dict(main=[barrel(14 + d), gastube()] + frontsight(d) + gasblock() + handguard(), railu=u, rails=s)


# ── 개머리판 ──
def ring(m0, w, zt, zb, n, k=36):
    c, h = (zt + zb) / 2, (zt - zb) / 2; O = []
    for i in range(k): t = 2 * pi * i / k; O.append((-m0, w * np.sign(sin(t)) * abs(sin(t)) ** (2 / n), c + h * np.sign(cos(t)) * abs(cos(t)) ** (2 / n)))
    return O


def tube(n, P, W, m, k=28, e=2.6, caps=True):
    """옆면의 두 윤곽(위 점, 아래 점)을 잇는 둥근 막대. P = [((m, z), (m, z)), ...], W 는 반폭"""
    R_ = []
    for (a, b), w in zip(P, W):
        a, b = Vector(a), Vector(b); c, h = (a + b) / 2, (a - b) / 2; R_.append([(-(c.x + h.x * np.sign(cos(t)) * abs(cos(t)) ** (2 / e)), w * np.sign(sin(t)) * abs(sin(t)) ** (2 / e), c.y + h.y * np.sign(cos(t)) * abs(cos(t)) ** (2 / e)) for t in [2 * pi * i / k for i in range(k)]])
    return loft(n, R_, m, caps)


SO = [(800, 4.6, 1), (816, 4.0, 14), (850, -12.0, 40), (880, -17.4, 40), (1000, -17.8, 60), (1172, -17.0, 1), (1176, -80, 1), (1176, -136.4, 1), (1100, -132.6, 60), (980, -124.0, 60), (892, -122.4, 20), (862, -129.4, 14), (838, -127.4, 12), (831.0, -112.0, 14), (821, -84, 40), (808.0, -56.0, 20), (800, -46, 14), (800, -31, 1)]
SH = [(862, -44.0, 13), (900, -48.6, 30), (1000, -50.0, 80), (1094, -52.4, 16), (1108, -67, 16), (1108, -97, 14), (1093, -110.0, 14), (985, -104.6, 60), (902, -101.4, 16), (882, -91, 14)]


def stockwood():
    """가운데가 뚫린 나무 개머리판. 손잡이와 한 덩이다"""
    o = pebble('stock', SO, [SH], WD, 17.0, 11.0); cut(o, box('c', 760, 806.8, -40, 40, -60, 20, WD)); cut(o, box('c', 1162.4, 1200, -40, 40, -160, 20, WD)); L = [smooth(o, 50)]
    p = loft('plate', [ring(m0, w, zt, zb, 4.2, 40) for m0, w, zt, zb in ((1161.4, 16.2, -18.2, -134.8), (1162.2, 17.2, -17.0, -136.0), (1166.4, 17.2, -17.0, -136.0), (1167.8, 16.4, -17.8, -135.2), (1168.4, 15.0, -19.2, -133.8))], BL); L.append(weighted(p)); [L.append(weighted(lathe('bscr', [(1168.0, 4.0), (1169.0, 3.8), (1169.4, 2.8), (1169.4, 0)], ST, at=(0, 0, z0), seg=22))) for z0 in (-32, -120)]
    L.append(fin(prism('sbase', [(1084, -130), (1112, -132), (1112, -135.6, 1), (1084, -134.0, 1)], PH, -7, 7), .6, 2)); L.append(torus('sring', 8.0, 1.7, (-1098, 0, -141), PH, RZ(90), 30)); return L


def stockpoly():
    """검은 합성수지 접이식: 경첩, 위 막대와 비스듬한 버팀, 볼받침, 따로 붙은 권총손잡이"""
    L = [fin(prism('hinge', [(807, 5, 2), (826, 5, 3), (830, -2, 3), (830, -30, 4), (822, -34, 3), (807, -33, 1)], PH, -15.0, 15.0), 1.2, 2)]
    L.append(fin(lathe('hpin', [(-36, 0), (-36, 5.6), (7, 5.6), (7, 0)], PH, at=(-824.0, 15.4, 0), axis='z', seg=28), .8, 2)); L.append(fin(prism('hbtn', [(812, -6, 2), (820, -6, 2), (820, -20, 2), (812, -20, 2)], ST, -17.0, -14), .6, 2))
    b = tube('beam', [((829, 2.0), (829, -28.0)), ((842, 1.0), (842, -30.0)), ((880, -6.0), (880, -36.0)), ((930, -10.0), (930, -38.0)), ((1060, -10.6), (1060, -39.0)), ((1140, -10.0), (1140, -40.0))], [13.8, 14.4, 14.0, 13.6, 13.6, 14.0], PT, 30, 3.0); L.append(fin(b, .6, 2, 45))
    s = tube('strut', [((905, -32), (888, -34)), ((925, -46), (908, -56)), ((1010, -80), (1002, -98)), ((1090, -106), (1084, -125)), ((1140, -114), (1140, -136))], [11.0, 11.4, 11.4, 12.0, 13.0], PT, 26, 3.0); L.append(fin(s, .6, 2, 45))
    w = prism('butt', [(1112, -12, 6), (1152, -9.0, 4), (1156, -138.0, 5), (1118, -132.0, 8), (1128, -100, 20), (1124, -60, 20)], PT, -15.6, 15.6, 6); L.append(fin(w, 2.6, 3, 34)); c = loft('cheek', [[(-m0, y, z) for y, z in fillet([(-17.4 + d, -26), (-17.4 + d, zt - 11, 9), (-8, zt, 7), (8, zt, 7), (17.4 - d, zt - 11, 9), (17.4 - d, -26)], 5)] for m0, zt, d in ((906, 6.4, 1.4), (907.6, 8.4, 0), (1052, 8.8, 0), (1053.6, 6.8, 1.4))], PO); L.append(fin(c, .6, 2, 40)); [L.append(pin(m0, -17, e * 16.4, e * 19.0, 4.2, PH, 22, .7)) for m0 in (930, 1030) for e in (-1, 1)]
    pd = loft('pad', [ring(m0, w_, zt, zb, 4.0, 36) for m0, w_, zt, zb in ((1152.6, 15.6, -10.0, -137.2), (1153.4, 16.6, -9.0, -138.4), (1164.0, 16.6, -9.0, -138.4), (1167.0, 15.4, -10.2, -137.0), (1168.0, 13.4, -12.4, -134.6))], RU); [cut(pd, box('c', 1166.6, 1175, -10.8, 10.8, -126 + 9.2 * i, -123.6 + 9.2 * i, RU)) for i in range(12)]; L.append(fin(pd, .4, 1, 40))
    F = [(806.6, -31), (806.6, -44), (809.4, -54), (813.6, -64), (820.4, -80), (827.4, -97), (832.0, -109), (834.4, -118), (834.6, -124)]; B_ = [(850.0, -31), (850.6, -40), (848.2, -50), (849.6, -61), (855.0, -77), (862.0, -94), (867.0, -106), (870.4, -116), (870.0, -122.4)]
    K = np.linspace(0, 1, 9); f = [PC(K, [p[j] for p in G]) for G in (F, B_) for j in (0, 1)]; R_ = []; P = lambda u: (Vector((float(f[0](u)), float(f[1](u)))), Vector((float(f[2](u)), float(f[3](u)))))
    def rr(u, w, dn=0, q=0, d=0):
        a, b = P(u); c, h = (a + b) / 2, (a - b) / 2; O = []
        for i in range(36): t = 2 * pi * i / 36; n = 2 / 2.8; k = 1 - (d + q * max(0, (abs(cos(t)) - .6) / .4) ** .5) / h.length; g = np.sign(cos(t)) * abs(cos(t)) ** n; O.append((-(c.x + h.x * k * g + dn * .4), (w - d) * np.sign(sin(t)) * abs(sin(t)) ** n, c.y + h.y * k * g - dn))
        return O
    for u in (0, .06, .12, .2, .28, .34): R_.append(rr(u, 14.6 - 1.2 * min(1, u / .3)))
    for i in range(12): u = .37 + i * .045; R_ += [rr(u, 13.4), rr(u + .006, 13.4, q=.8), rr(u + .02, 13.4, q=.8), rr(u + .026, 13.4)]
    R_ += [rr(.94, 13.8), rr(1, 14.2), rr(1, 14.2, 2.4), rr(1, 14.2, 3.8, d=1.2), rr(1, 14.2, 4.4, d=4)]; L.append(smooth(loft('grip', R_, PT), 40)); return L


# ── 탄창 ──
CM, CZ, R0, R1 = 160.0, -4.0, 550.6, 466.0                                                         # 조금 휜 탄창이 따르는 원의 중심과 뒤, 앞 반지름


def cartridge(at, tilt=0):
    c = lathe('rc', [(0, 0), (0, 6.8), (.5, 7.2), (1.4, 7.2), (1.7, 6.1), (2.4, 6.2), (39.0, 5.8), (44.6, 4.3), (53.7, 4.25), (53.7, 3.8)], BR, seg=18, R=RZ(180)); b = lathe('rb', [(52, 3.92), (58, 3.92), (65, 3.2), (71, 1.9), (76, .7), (77, 0)], 'copper', seg=18, R=RZ(180))
    for o in (c, b): o.data.transform(Matrix.Translation((-at[0], at[1], at[2])) @ Matrix.Rotation(radians(-tilt), 4, 'Y')); weighted(o)
    return [c, b]


def magazine(deg):
    """짧고 조금 휜 강판 탄창. 옆면에 눌러 찍은 골. deg 는 휜 각도의 끝"""
    b, rib = 12.9, 1.0; P_ = lambda r, t: (CM + r * cos(radians(t)), CZ - r * sin(radians(t))); S_ = [(R0, 8.6, 0), (R0 - .5, 11.0, 0), (R0 - 1.8, 13.0, 0), (R0 - 3.6, 13.5, 0), (R0 - 6.0, b, 0)]
    for c in (536.4, 523.4, 510.4): S_ += [(c + 4.0, b, 0), (c + 2.4, b, .78), (c, b, 1), (c - 2.4, b, .78), (c - 4.0, b, 0)]
    S_ += [(500.0, b, 0), (498.6, b - 1.2, 0), (497.4, b - 1.2, 0), (495.8, b - .4, 0), (R1 + 3.0, b - .7, 0), (R1 + .9, b - 1.8, 0), (R1, b - 4.4, 0)]; t0, e_ = 3.5, deg - 1.7; th = [-.8, 0, 2.2, t0, t0 + .25, t0 + .5, t0 + .75] + list(np.linspace(t0 + 1.0, e_ - .8, 4 if deg < 12 else 8)) + [e_ - .5, e_ - .25, e_, deg]; R_ = []
    for t in th:
        k = min(max(0, min(1, (t - t0) / .7)), max(0, min(1, (e_ - t) / .45))); k = k * k * (3 - 2 * k); H = [(r, y + rib * q * k) for r, y, q in S_]; R_.append([(-P_(r, t)[0], -y, P_(r, t)[1]) for r, y in H] + [(-P_(r, t)[0], y, P_(r, t)[1]) for r, y in reversed(H)])
    o = loft('mag', R_, PH); L = [smooth(bevel(o, .35, 1, 42), 38)]; fl = prism('floor', [(*P_(R0 + 1.4, deg - .15), 1), (*P_(R0 + 1.6, deg + .3), 1), (*P_(R1 - 2.0, deg + .35), 1), (*P_(R1 - 2.0, deg - .15), 1)], PH, -14.0, 14.0); L.append(fin(fl, .6, 2))
    for e in (-1, 1): L.append(bead(P_(R0 - 9, deg - .95), P_(503, deg - .95), 1.5, b, .9, e)); L.append(bead(P_(494, deg - .95), P_(R1 + 6, deg - .95), 1.5, b - .6, .9, e)); L.append(fin(bar('lip', [(e * 12.4, -9), (e * 12.7, -4.4, 2), (e * 8.6, -.4, 2), (e * 7.6, -1.6), (e * 11.0, -5.4, 2), (e * 10.8, -9)], PH, 640, 708), .3))
    L.append(fin(prism('lug', [(708, -29.6, .8), (714.4, -31.6, .8), (714.4, -37.0, .8), (706.6, -39.0)], PH, -5.2, 5.2), .5)); return L + cartridge((707, -2.4, -5.0), 1.5)


def build():
    G = {}; G['body'] = dict(main=receiver() + cover() + rearsight() + guard(), sidemount=sidemount(), bolt=bolt(), trigger=(trigger(), (-770, 0, -20.4)), selector=(selector(), (-SEL[0], 0, SEL[1])), rounds=rounds())
    G['front/std'] = front(0); G['front/short'] = front(55); G['stock/wood'] = dict(main=stockwood()); G['stock/poly'] = dict(main=stockpoly()); G['mag/10'] = dict(main=magazine(8.6)); G['mag/20'] = dict(main=magazine(15.6)); return G
