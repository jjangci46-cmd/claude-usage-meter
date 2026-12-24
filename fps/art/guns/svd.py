"""SVD 형 지정사수소총 (게임용 겉모습만). 치수는 공개된 왼쪽 옆면 사진(전체 길이로 환산)에서 잰 값. m 은 소염기를 뺀 총열의 맨 끝에서 뒤로 잰 mm.
사진에 없는 오른쪽(장전 손잡이, 조정간, 탄피 배출구)은 같은 계열의 모양을 따랐다"""
from kit import *
from scipy.interpolate import PchipInterpolator as PC
RX, RY, RZ = (lambda d: Matrix.Rotation(radians(d), 3, 'X')), (lambda d: Matrix.Rotation(radians(d), 3, 'Y')), (lambda d: Matrix.Rotation(radians(d), 3, 'Z'))
NAME = 'SVD 지정사수소총'; DEFAULT = dict(front='std', stock='wood', mag='10')
PH, BL, ST, WD, WK, PO, PT, AN, RU, BR = 'phos', 'blued', 'steel', 'wood', 'wooddark', 'poly', 'polytex', 'anod', 'rubber', 'brass'
EYE, MI = 38.6, 625.0                                                                              # 가늠선 높이, 가늠자 홈의 자리
RAIL, NR, ZR = 668.0, 16, 35.0                                                                     # 옆 받침 위 레일
SOCKETS = {'optic': (752, 0, ZR), 'optic0': (692, 0, ZR), 'optic1': (802, 0, ZR), 'irons': (MI, 0, EYE), 'eject': (698, -15, 13), 'grip': (894, 0, -66), 'gripend': (908, 0, -110), 'trigger': (836, 0, -56), 'maggrab': (700, 0, -86), 'butt': (1149, 0, -60)}
for _k, _m in (('std', 14), ('short', 69)): SOCKETS.update({f'front/{_k}:muzzle': (_m, 0, 0), f'front/{_k}:under': (382, 0, -28), f'front/{_k}:right': (382, -29, 7), f'front/{_k}:left': (382, 29, 7), f'front/{_k}:hold': (460, 0, -19)})


# ── 도구 ──
def fin(o, w=.4, seg=2, ang=32): return weighted(bevel(o, w, 1 if w <= .5 else seg, ang))              # 얇은 모따기는 한 단이면 충분하다
def pebble(n, P, H, m, w, r, step=9., rings=(.06, .22, .45, .72, 1.)):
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
        got = []
        for l in L:
            for i, q in enumerate(l):
                t = (l[(i + 1) % len(l)] - l[i - 1]).normalized(); u = Vector((-t.y, t.x)); p = q + u * r * f_
                if not inside(np.array(p)): p = q - u * r * f_
                if inside(np.array(p)) and abs(dist(np.array(p)) - r * f_) < .03 * r and all((p - g).length > step * .3 for g in got[-4:]): got.append(p); E += [(len(V) + len(got) - 2, len(V) + len(got) - 1)] if len(got) > 1 and (got[-1] - got[-2]).length < step * 1.7 else []
        V += got
    T_ = np.array([(q.x, q.y) for q in V]); lo, hi = T_.min(0), T_.max(0)                                # 좁은 곳의 한가운데 줄: 양쪽 가장자리에서 가장 먼 점
    for a in np.arange(lo[0] + 4, hi[0], step * 1.2):
        for b in np.arange(lo[1] + 1, hi[1], 1.5):
            p = np.array((a, b))
            if inside(p) and dist(p) < r * .98 and dist(p) > dist(p + (0, 1.5)) and dist(p) >= dist(p - (0, 1.5)) and dist(p) > r * .3 and np.hypot(*(T_ - p).T).min() > step * .22: V.append(Vector(p)); T_ = np.vstack([T_, p])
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


def ridge(P, w, y, h, e, m=PH):
    """판을 눌러 도드라진 줄 하나. 옆면 점들 P 를 이어 간다"""
    P = [Vector(p) for p in P]; T = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized() for i in range(len(P))]; Q = [(P[0] - T[0] * w * .9, T[0], .35, .3)] + [(p, t, 1., 1.) for p, t in zip(P, T)] + [(P[-1] + T[-1] * w * .9, T[-1], .35, .3)]
    return smooth(loft('ridge', [[(-(p.x - t.y * w * k * u), e * (y - .3 + (h + .3) * g * q), p.y + t.x * w * k * u) for u, g in ((-1, 0), (-.66, .62), (0, 1), (.66, .62), (1, 0))] for p, t, k, q in Q], m), 70)


def rivet(m0, z0, e, y=16.2, r=2.9, h=1.3, m=PH): return weighted(lathe('rivet', [(e * (y - .5), r), (e * (y + .15), r)] + [(e * (y + .15 + h * sin(t)), r * cos(t) ** .8) for t in (.4, .85, 1.25)] + [(e * (y + .15 + h), 0)], m, at=(-m0, 0, z0), axis='y', seg=16))
def pin(m0, z0, y0, y1, r, m=ST, seg=18, c=.35):
    """양 끝을 모따기한 짧은 원기둥 (y 방향)"""
    s = 1 if y1 > y0 else -1; return weighted(lathe('pin', [(y0, 0), (y0, r - c), (y0 + s * c, r), (y1 - s * c, r), (y1, r - c), (y1, 0)], m, at=(-m0, 0, z0), axis='y', seg=seg))


def torus(n, R0, r, at, m, turn=None, seg=36, k=10):
    o = lathe(n, [(r * cos(t), R0 + r * sin(t)) for t in [i * 2 * pi / k for i in range(k + 1)]], m, seg=seg)
    if turn: o.data.transform(turn.to_4x4())
    return weighted(move(o, *at))


# ── 몸통 ──
def receiver():
    """깎아 만든 쇠 몸통. 앞은 얕고 탄창 뒤는 깊다"""
    P = [(620, 8.5), (620, -28.3, 2), (650, -28.3, 6), (662, -31.0, 10), (700, -31.6, 20), (730, -36.6, 12), (741, -42.0, 6), (846, -42.4, 6), (856.6, -34, 8), (860, -30.0, 3), (905, -25.0, 4), (912.6, -20, 5), (914.6, -9, 5), (910.6, 2, 9), (906.4, 8.5)]
    o = prism('receiver', P, PH, -17.0, 17.0, 6); bevel(o, 1.8, 2, 40); cut(o, bar('c', [(-14.6, -25, 1.5), (14.6, -25, 1.5), (14.6, 30), (-14.6, 30)], PH, 642, 898, 3)); cut(o, prism('c', [(657.4, -60), (657.4, -18), (743.6, -18), (743.6, -60)], PH, -14.2, 14.2)); cut(o, prism('c', [(822, -60), (822, -20), (845, -20), (845, -60)], PH, -4.6, 4.6)); cut(o, lathe('c', [(600, 9.7), (660, 9.7)], PH, seg=36)); cut(o, lathe('c', [(600, 7.0), (660, 7.0)], PH, at=(0, 0, 17), seg=30)); cut(o, box('c', 629, 786, -30, -10, 5.0, 40, PH))
    for e in (-1, 1):                                                                              # 깎아 낸 홈들: 앞 홈, 네모 우묵한 곳, 긴 줄 홈, 뒤 홈
        cut(o, prism('c', [(600, -7.6), (651.6, -7.6, 4.4), (655.8, -11.6, 4), (651.6, -15.8, 4.4), (600, -15.8)], PH, *sorted((e * 15.4, e * 30)), 6)); cut(o, prism('c', [(669.4, -10.4, 2.6), (699.0, -10.4, 2.6), (699.0, -25.6, 2.6), (669.4, -25.6, 2.6)], PH, *sorted((e * 15.6, e * 30)), 5))
        cut(o, slot(660, 880, .4, 2.6, e * 17.2, e * 15.9, 1.6)); cut(o, slot(796, 829.4, -20.4, 5.4, e * 17.2, e * 15.0, 4.2)); cut(o, slot(831, 853, -20.4, 5.4, e * 17.2, e * 15.0, 4.2))
    L = [fin(o, .5, 1, 28)]; L.append(fin(prism('rail', [(629, 3), (629, 6.4, .4), (784, 6.4, 1), (786, 3)], PH, -14.9, -13.6), .3)); L.append(fin(prism('spring', [(884, 2), (884, 16), (902, 16.4, 3), (909.0, 9.0, 2), (911.6, 2.0, 1)], PH, -7, 7), .8, 2))
    sp = [(744, 3.0)]
    for i in range(24): sp += [(744.4 + i * 5.6, 3.2), (747.0 + i * 5.6, 4.8)]
    L.append(weighted(lathe('coil', sp + [(886, 3.0)], ST, at=(0, 0, 13.0), seg=10))); L.append(fin(box('hammer', 748, 790, -8, 8, -24, 0.0, BL), 2, 2))
    for e in (-1, 1): L += [pin(m0, z0, e * 16, e * 17.7, r_, BL) for m0, z0, r_ in ((770, -24, 3.2), (806, -32, 3.0), (832, -36, 2.4))]
    L.append(pin(886, -17.0, 16, 18.2, 4.2, BL)); return L


def cover():
    """윗덮개: 낮고 둥근 지붕. 뒤끝은 둥글게 내려온다. 오른쪽은 장전 손잡이가 지나갈 만큼 열려 있다"""
    def sec(d): w, h = 16.2 - d, 13.8 - d; return [(-w, 7.8 - d * .3), (-w, 11.0)] + [(-w * cos(t), 11.0 + h * sin(t)) for t in np.linspace(.08, pi - .08, 30)] + [(w, 11.0), (w, 7.8 - d * .3)]
    def prof(d): return [(600, 0), (600, 60), (886, 60), (886, 25.4 - d), (896 - d * .5, 22.4 - d * .7, 16), (904.4 - d, 13.6, 14), (908.6 - d, 6.0), (908.6 - d, 0)]
    o = bar('cover', sec(0), BL, 620.6, 940); cut(o, prism('c', prof(0), BL, -30, 30, 8), op='INTERSECT'); q = bar('c', sec(1.4), BL, 610, 940); cut(q, prism('c', prof(1.5), BL, -30, 30, 8), op='INTERSECT'); cut(o, q)
    cut(o, prism('c', [(629, 0), (629, 18.6, 3), (741, 18.6, 6), (747.6, 13.2, 3), (782, 13.2, 3), (787, 8, 1), (787, 0)], BL, -40, -3, 7)); L = [fin(o, .35, 1, 30)]
    return L


def rearsight():
    """덮개 위로 나온 가늠자 받침과 긴 가늠자"""
    r = prism('ramp', [(556, 28), (556.6, 32.0, 2), (560.4, 34.6, 2), (563.4, 37.0, 2), (567.6, 37.4, 2), (573, 34.8, 3), (580, 33.2, 6), (618.6, 30.2, 2), (619.6, 24.0), (600, 24), (590, 27)], PH, -8.6, 8.6); cut(r, prism('c', [(566, 60), (566, 33.4), (580, 32.2), (622, 28.8), (622, 60)], PH, -5.6, 5.6)); L = [fin(r, .5, 1, 28), pin(565.6, 34.0, -9.4, 9.4, 1.9, BL)]
    lf = prism('leaf', [(564, 32.6, 1), (564.4, 35.4, 1), (572, 35.6, 1), (623.4, 35.6), (623.4, 32.6), (574, 32.6)], BL, -5.2, 5.2)
    for i in range(12): cut(lf, box('c', 576 + 2.5 * i, 577.2 + 2.5 * i, 4.0, 8, 30, 38, BL))
    L.append(fin(lf, .2)); L.append(fin(prism('slide', [(607.4, 31.6, 1), (607.4, 36.4, 1), (615.6, 36.4, 1), (615.6, 31.6, 1)], BL, -6.6, 6.6), .4))
    for e in (-1, 1): L.append(weighted(lathe('drum', [(e * 6, 3.8), (e * 7.4, 4.5), (e * 10.8, 4.5), (e * 11.3, 4.0), (e * 11.3, 0)], BL, at=(-611.6, 0, 33.8), axis='y', seg=26)))
    n = prism('notch', [(622.6, 32.4, .6), (623.4, 38.8, .8), (627.0, 40.6, .8), (626.8, 32.4, .6)], BL, -7.2, 7.2); cut(n, box('c', 610, 640, -1.6, 1.6, EYE - 1.9, 60, BL)); L.append(fin(n, .35)); return L


def guard():
    """방아쇠울과 탄창 멈치"""
    C = [(790, -41.6), (798.0, -43.0, 8), (801.4, -58.0, 20), (805.6, -71.4, 14), (817.0, -79.4, 14), (838, -77.6, 20), (851.4, -69.6, 14), (854.0, -52, 14), (846.6, -41.6)]; I = [(844.0, -41.6), (852.0, -53, 13), (849.6, -68.6, 13), (837.4, -76.0, 19), (817.4, -77.6, 12.6), (807.0, -70.4, 13), (803.0, -57.6, 19), (799.6, -41.6)]
    L = [fin(prism('guard', C + I, BL, -6.6, 6.6, 7), .45)]; b = prism('gfront', [(743.4, -36), (743.4, -56, 3), (748.6, -62.6, 4), (761.0, -62.8, 1.5), (761.0, -40)], BL, -9.6, 9.6); L.append(fin(b, .8, 2)); L.append(pin(752.4, -56.4, -10.6, 10.6, 3.6, ST, 22, .6))
    c = prism('paddle', [(748.0, -58), (750.4, -66, 6), (754.4, -75.4, .6), (755.4, -75.0, .6), (753.6, -66.0, 6), (752.0, -58)], ST, -5.4, 5.4); L.append(fin(c, .4)); return L


def sidemount():
    """왼쪽 옆 받침에서 올라와 윗덮개를 감싸는 팔과 레일"""
    p = prism('splate', [(690, -8, 2), (696, -2.0, 2), (776, -2.0, 2), (782, -8, 2), (782, -22.0, 3), (690, -22.0, 3)], PH, 16.0, 18.8); L = [fin(p, .5)]; dv = bar('dove', [(18.2, -18.4), (18.2, -5.4), (22.2, -3.6), (22.2, -20.2)], PH, 693, 779); L.append(fin(dv, .4))
    A = [(19.4, -23.6, 1), (27.8, -23.6, 3), (28.8, -8.0, 6), (25.0, 4.0, 10), (24.0, 24.0, 12), (15.4, 37.2, 7), (8.0, 40.4, 1), (-8.0, 40.4, 1), (-8.0, 37.8, 1), (4.8, 37.6, 5), (13.6, 32.4, 6), (19.0, 21.8, 8), (19.0, 1.0, 3), (23.0, -2.2, 1.5), (23.0, -21.2), (19.4, -21.2)]
    o = bar('arm', A, AN, 642, 794, 5); cut(o, prism('c', [(630, 35.4), (644, 35.4, 3), (670, 24.0, 16), (686.0, 4.0, 10), (692, -10, 6), (692, -40), (630, -40)], AN, -40, 40, 5)); cut(o, prism('c', [(810, 35.4), (792.0, 35.4, 3), (780, 10.0, 14), (776, -4.0, 6), (776, -40), (810, -40)], AN, -40, 40, 5))
    cut(o, prism('c', [(690, 29.0, 5), (724, 29.0, 5), (724, 8, 5), (698, 8, 7)], AN, 12, 40, 4), prism('c', [(735, 29.0, 5), (770, 29.0, 5), (764, 8, 5), (735, 8, 5)], AN, 12, 40, 4)); L.append(fin(o, .7, 2, 30)); L.append(fin(picatinny('orail', RAIL - 28, NR, ZR + 11, AN, 0, base=.4), .3, 1, 30))
    lv = prism('lever', [(702, -18.2, 3), (702, -11.0, 3), (711, -8.6, 6), (750, -11.6, 3), (752.4, -15.0, 1.8), (750, -17.8, 2), (714, -20.2, 6)], BL, 28.6, 31.6); L.append(fin(lv, .8, 2)); L.append(pin(710, -14.4, 27, 33.2, 4.4, ST, 26, .6)); [L.append(weighted(lathe('scr', [(39.8, 3.0), (40.4, 3.0), (40.7, 2.7), (40.7, 0)], ST, at=(-(RAIL - 28 + 7.3 + 10.007 * i), 0, 0), axis='z', seg=18))) for i in (2, 12)]; [move(o, x=-28, z=-11) for o in L]; return L


def bolt():
    """노리쇠뭉치와 장전 손잡이"""
    o = bar('carrier', [(-13.4, 6.8), (-13.4, 12.6, 1.2), (-12.4, 13.8, 1), (-10.8, 18.4, 5), (-5.0, 22.4, 5), (5.0, 22.4, 5), (10.8, 18.4, 5), (12.4, 13.8, 1), (13.4, 12.6, 1.2), (13.4, 6.8)], ST, 630.4, 742); cut(o, box('c', 668, 745, -9, 9, 0, 10.0, ST)); cut(o, prism('c', [(676.2, 13.4), (676.2, 5), (678.2, 5), (678.2, 13.4)], ST, -20, -12.7)); L = [fin(o, .5, 2, 28)]
    L.append(weighted(lathe('head', [(632, 0), (632, 7.6), (633, 8.4), (650, 8.4), (651, 7.4), (720, 7.4), (720, 0)], ST, at=(0, 0, 1.0), seg=32))); R_ = []
    for y, zc, a, h, dm in ((-10.5, 9.4, 4.6, 2.9, 0), (-13.6, 9.4, 4.6, 2.9, 0), (-17.2, 9.4, 4.5, 3.1, .1), (-19.2, 9.8, 4.4, 5.0, .4), (-21.8, 10.4, 4.2, 7.6, .8), (-25.0, 10.8, 3.9, 8.8, 1.1), (-28.2, 11.0, 3.6, 8.5, 1.1), (-31.0, 11.1, 3.2, 7.2, .8), (-32.8, 11.2, 2.5, 5.4, .4), (-33.7, 11.3, 1.4, 3.2, .1)): R_.append([(-(636.6 + dm + a * np.sign(cos(t)) * abs(cos(t)) ** .85), y, zc + h * np.sign(sin(t)) * abs(sin(t)) ** .92) for t in [i * 2 * pi / 28 for i in range(28)]])
    L.append(smooth(loft('handle', R_, ST), 60)); return L


SEL = (886.0, -17.0)                                                                                # 조정간 축


def selector():
    """큰 조정간. 한 칸 내린 단발 자리"""
    c, z = SEL; P = [(c, z - 9.0, 9), (c + 9.0, z - 7.4, 8), (c + 9.4, z + 5.6, 8), (c, z + 9.4, 9), (c - 20, z + 21.0, 8), (c - 28, z + 29.4, 4), (c - 96.6, z + 29.4, 2.4), (c - 101.4, z + 27.0, 2), (c - 101.4, z + 21.6, 1.2), (c - 76, z + 13.8, 8)]
    o = prism('sel', P, BL, -19.0, -17.6, 9); fin(o, .4); L = [o]; L.append(bead((c - 3, z - 7.0), (c - 82, z + 17.4), 1.7, 19.0, .9, -1, BL)); L.append(pin(c, z, -17.2, -20.8, 5.2, BL, 28, .6)); L.append(weighted(lathe('ring', [(-18.7, 6.8), (-19.5, 7.1), (-19.8, 7.5), (-19.8, 8.0), (-19.5, 8.4), (-18.7, 8.7), (-18.7, 6.8)], BL, at=(-c, 0, z), axis='y', seg=32)))
    t = prism('sthumb', [(c - 98.6, z + 23.0, .8), (c - 87.0, z + 19.6, .8), (c - 87.4, z + 17.8, .8), (c - 99.0, z + 21.2, .8)], BL, -25.6, -18.8); L.append(fin(t, .6, 2)); [spin(q, 14, c, z) for q in L]; return L


def trigger():
    P = [(828.4, -30), (828.6, -42, 4), (834.4, -51.6, 12), (836.8, -60.0, 12), (834.6, -69.0, .8), (836.4, -70.2, .8), (840.0, -63.6, 8), (840.6, -56.0, 12), (837.6, -47.6, 10), (836.4, -30)]; return [fin(prism('trig', P, BL, -4.1, 4.1, 7), .8, 2, 40)]


def rounds():
    """튀어나가는 탄피 (7.62x54R). 테가 있는 바닥이 x=0"""
    return [weighted(lathe('case', [(0, 0), (0, 6.8), (.5, 7.2), (1.4, 7.2), (1.7, 6.1), (2.4, 6.2), (39.0, 5.8), (44.6, 4.3), (53.7, 4.25), (53.7, 3.9), (44, 3.9)], BR, seg=30, R=RZ(180)))]


# ── 앞쪽 ──
ZG = 19.6                                                                                          # 가스관 높이


def barrel(m0):
    """소염기 없는 총열. m0 은 어깨 자리"""
    a = m0 - 14; b = lathe('barrel', [(a, 0), (a, 5.9), (a + .8, 6.7)] + [(a + 1.6 + i * 1.15, 6.8 - .42 * (i % 2)) for i in range(10)] + [(m0 - 1.2, 6.3), (m0, 6.3), (m0, 7.6), (m0 + .5, 8.0), (315, 8.0), (316, 9.4), (640, 9.4)], BL, seg=44); cut(b, lathe('c', [(a - 5, 5.4), (a + 1.2, 3.95), (a + 60, 3.95), (a + 60, 0)], BL, seg=24)); return weighted(b)


EARS = [(-5.4, 0), (-5.4, 25.0, 3), (-9.0, 30.4, 4), (-10.2, 38.4, 8), (-7.6, 46.0, 5), (-2.2, 48.6, 1), (-2.0, 46.2, .8), (-5.6, 44.2, 4), (-7.8, 38.2, 6), (-6.6, 32.6, 3), (-3.0, 30.4, 2)]


def frontsight(d=0):
    """가늠쇠: 양 귀가 위에서 거의 맞닿는 둥근 울. 아래에는 대검 걸이"""
    c = 39.0 + d; o = bar('fsb', EARS + [(-y, z, *r) for y, z, *r in reversed(EARS)], PH, c - 30, c + 30, 6); cut(o, prism('c', [(c - 10.6, 0), (c - 10.6, 27.4, 1), (c - 12.0, 31.0, 3), (c - 12.0, 44.6, 4), (c - 9.0, 50, 3), (c + 8.4, 50, 3), (c + 11.0, 44.6, 4), (c + 11.0, 34, 5), (c + 9.4, 27.4, 5), (c + 16.4, 6.0), (c + 16.4, 0)], PH, -20, 20, 5), op='INTERSECT')
    cut(o, lathe('c', [(-20, 5.8), (20, 5.8)], PH, at=(-c - .6, 0, 17.0), axis='y', seg=32)); join(o, lathe('r', [(c - 12.6, 8.8), (c - 12.0, 9.4), (c + 16.0, 9.4), (c + 16.8, 8.8)], PH, seg=40)); join(o, prism('lug', [(c + 4.0, 0), (c + 4.0, -19.0, 1.2), (c + 16.4, -19.0, 1.2), (c + 16.4, 0)], PH, -4.4, 4.4)); cut(o, lathe('c', [(c - 40, 7.9), (c + 40, 7.9)], PH, seg=36)); fin(o, .5, 2, 28)
    p = weighted(lathe('post', [(28, 3.0), (32.6, 3.0), (33.2, 2.0), (34.4, 2.0), (35.0, 1.2), (EYE, 1.1), (EYE, 0)], ST, at=(-c, 0, 0), axis='z', seg=18)); return [o, p] + [pin(c + q, 6.4, -7.0, 7.0, 1.3, ST, 12) for q in (-6, 11)]


def gasblock():
    o = lathe('gb', [(228.6, 8.7), (229.4, 9.3), (259, 9.3), (259.8, 8.7)], PH, seg=40); join(o, bar('web', [(-8.0, -11.6, 1), (-9.6, 0), (-7.4, 10, 5), (-8.0, 19.6, 6), (-5.6, 26.6, 4), (5.6, 26.6, 4), (8.0, 19.6, 6), (7.4, 10, 5), (9.6, 0), (8.0, -11.6, 1)], PH, 228.8, 262, 6)); cut(o, prism('c', [(200, 60), (252.6, 60), (252.6, 27.6, 2), (248.6, 23.0, 3), (247.0, 17.6, 8), (240.0, 11.0, 10), (228.0, 9.0), (200, 9)], PH, -30, 30, 7)); g = lathe('gc', [(250, 6.4), (250.8, 7.4), (300.4, 7.4), (301.2, 6.8)], PH, at=(0, 0, ZG), seg=36); cut(g, prism('c', [(200, 60), (252.6, 60), (252.6, 27.6, 2), (248.6, 23.0, 3), (247.0, 17.6, 8), (240.0, 11.0), (200, 9)], PH, -30, 30, 7)); join(o, g); cut(o, lathe('c', [(150, 7.9), (270, 7.9)], PH, seg=36)); L = [fin(o, .5, 1, 27)]
    L.append(weighted(lathe('reg', [(281.0, 7.2), (281.4, 7.9), (287.6, 7.9), (288.0, 7.2)], PH, at=(0, 0, ZG), seg=32))); L.append(weighted(lathe('nut', [(301, 5.0), (301.4, 6.4), (307.6, 6.4), (308.2, 5.6)], ST, at=(0, 0, ZG), seg=6))); L += [pin(m0, 9.2, -8.8, 8.8, 1.6, ST, 14) for m0 in (238, 254)]; L.append(pin(290.4, ZG, 6.6, 9.4, 1.8, ST, 14)); L.append(torus('swl', 8.4, 1.5, (-259, 10.6, -2.0), ST, RZ(0), 30)); return L


def gastube(): return weighted(lathe('gastube', [(296, 5.4), (612, 5.4)], BL, at=(0, 0, ZG), seg=32))


HW, HB, HTP = curve([340, 352, 420, 500, 560, 607], [19.4, 20.2, 20.4, 20.8, 21.8, 21.4]), curve([340, 420, 480, 512, 548, 584, 607], [-19.2, -19.0, -18.8, -20.4, -25.2, -29.4, -30.4]), curve([340, 420, 556, 562, 607], [32.4, 33.0, 33.6, 33.4, 28.0])


def handguard():
    """나무 덮개. 왼쪽과 오른쪽 두 짝이 위아래에서 만나고, 옆면에 긴 바람구멍이 두 줄로 엇갈린다"""
    def sec(m0, d=0, n=2.6, k=52):
        w, a, b = HW(m0) - d, HTP(m0) - d, HB(m0) + d; c, h = (a + b) / 2, (a - b) / 2; O = []
        for i in range(k): t = 2 * pi * i / k; O.append((-m0, w * np.sign(sin(t)) * abs(sin(t)) ** (2 / n), c + h * np.sign(cos(t)) * abs(cos(t)) ** (2 / n)))
        return O
    M_ = [340.0, 340.8] + list(np.linspace(354, 500, 7)) + list(np.linspace(514, 598, 9)) + [606.4, 607.2]; o = loft('hand', [sec(m0, .7 if i in (0, len(M_) - 1) else 0) for i, m0 in enumerate(M_)], WD); cut(o, bar('c', [(-13.0, -11, 8), (-13.0, 27, 8), (13.0, 27, 8), (13.0, -11, 8)], WD, 330, 620, 5))
    for z0, L_ in ((13.5, (347, 402, 457)), (-.4, (376, 431, 485.4))):
        for m0 in L_: cut(o, slot(m0, m0 + 27.6, z0, 3.1, -40, 40, m=WD, k=6))
    cut(o, box('c', 330, 556, -.4, .4, 30, 50, WD)); cut(o, box('c', 330, 620, -.4, .4, -40, -9, WD)); cut(o, box('c', 556, 620, -8.8, 8.8, 26, 50, WD)); L = [fin(o, .4, 1, 34), fin(box('shield', 342, 604, -1.0, 1.0, 8.5, 15, PH), .3)]
    H = lambda m0, d, sc, ref=340.0: [(-m0, y * sc * (1 - d / 19), 6.6 + (z - 6.6) * sc * (1 - d / 26)) for _, y, z in sec(ref)]; c = loft('cap', [H(329.6, 1.4, 1), H(330.4, .4, 1), H(340.0, .1, 1), H(340.8, .4, 1)], PH); cut(c, lathe('c', [(310, 8.6), (350, 8.6)], PH, seg=32)); cut(c, lathe('c', [(310, 5.6), (350, 5.6)], PH, at=(0, 0, ZG), seg=28)); L.append(fin(c, .5, 1, 30))
    c = bar('cap2', [(-11.6, 9.6, 2), (-13.4, 2, 5), (-12.6, -9, 5), (-7, -13.6, 3), (7, -13.6, 3), (12.6, -9, 5), (13.4, 2, 5), (11.6, 9.6, 2)], PH, 320.4, 330.4, 5); cut(c, lathe('c', [(310, 8.6), (350, 8.6)], PH, seg=32)); L.append(fin(c, .8, 2)); L.append(pin(325.6, 5.4, -14.8, 14.8, 2.4, ST, 18))
    R_ = lambda m0, d: [(-m0, y * (1 - d / 21), (z if z < 24 else 24 + (z - 24) * .5) * (1 - d / 28)) for _, y, z in sec(606)]; r = loft('fer', [R_(606.6, .8), R_(607.4, .1), R_(618.6, .1), R_(619.8, 1.0)], PH); cut(r, lathe('c', [(600, 8.8), (630, 8.8)], PH, seg=32)); L.append(fin(r, .5, 1, 30)); return L


def rails():
    """부착물을 달 때만 보이는 조임 레일"""
    u = [fin(picatinny('ru', 355, 6, 28, AN, 180, base=1.6), .3, 1, 30), fin(bar('band', [(-9, -17, 2), (9, -17, 2), (9, -22, 1), (-9, -22, 1)], AN, 357, 408), .5)]; return u, [fin(move(picatinny('rs', 355, 6, 29, AN, t, base=1.6), z=7), .3, 1, 30) for t in (90, -90)]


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


SO = [(916, -6.4, 2), (960, -6.8, 60), (1140, -7.2, 10), (1153.0, -9.4, 5), (1153.0, -22, 20), (1147.6, -64, 80), (1144.4, -108, 30), (1142.8, -118.6, 4), (1130, -117.6, 20), (1040, -106.0, 80), (962, -96.6, 20), (946, -98.6, 9), (939.6, -110.2, 9), (912, -120.4, 20), (886.6, -123.0, 5), (882.6, -100, 40), (877.6, -72.0, 16), (864, -67.4, 10), (853.6, -67.0, 2.5), (854.6, -44, 10), (856.0, -28.0, 1), (906, -22.6, 5), (912, -14, 3)]
SH = [(917.2, -44.0, 14), (927, -30.0, 11), (990, -27.6, 30), (1008, -35.4, 9), (1033.6, -30.4, 7), (1034.0, -56, 40), (1031.4, -87.6, 12), (1012, -89.4, 12), (960, -82.6, 40), (930.0, -82.4, 11)]
SS = [(1106, -29.6, 11), (1130, -29.6, 11), (1130, -77.0, 11), (1106, -77.0, 11)]                     # 멜빵이 지나는 긴 구멍


def stockwood():
    """가운데가 뚫린 나무 개머리판. 손잡이와 한 덩이고 앞쪽은 몸통 밑을 감싼다"""
    o = pebble('stock', SO, [SH, SS], WD, 18.0, 9.0); L = [smooth(o, 50)]
    p = prism('plate', [(1150.0, -8.6, 2), (1155.0, -9.6, 3), (1155.2, -22, 20), (1149.6, -64, 80), (1146.4, -108, 30), (1144.8, -119.4, 2), (1140.6, -119.2, 1), (1144.0, -64, 80), (1149.4, -22, 20)], RU, -16.6, 16.6, 8); L.append(fin(p, 1.5, 3, 40))
    # 볼받침과 조임쇠
    R_ = []
    for m0, w, zt, zb in ((963.0, 12.0, 11, -4), (964.6, 17.0, 14.0, -12), (969, 20.6, 16.0, -16), (978, 21.8, 16.8, -17.4), (1068, 21.8, 16.4, -17.8), (1079, 20.6, 14.0, -17.0), (1084, 17.0, 9.6, -13), (1085.4, 12.0, 5, -5)): c, h = (zt + zb) / 2, (zt - zb) / 2; R_.append([(-m0, w * np.sign(sin(t)) * abs(sin(t)) ** .8, c + h * np.sign(cos(t)) * abs(cos(t)) ** .8) for t in [2 * pi * i / 36 for i in range(36)]])
    L.append(smooth(loft('cheek', R_, PT), 60)); q = prism('buckle', [(1016, -18, 2), (1036, -18, 2), (1036, -27, 3), (1028.6, -34.4, 2), (1016, -32.4, 2)], PH, -19.4, 19.4); L.append(fin(q, .8, 2)); return L


def stockpoly():
    """검은 합성수지 접이식: 경첩, 위 막대와 비스듬한 버팀, 볼받침, 따로 붙은 권총손잡이"""
    L = [fin(prism('hinge', [(912, 0, 2), (930, 0, 3), (934, -6, 3), (934, -34, 4), (924, -38, 3), (904, -38, 2), (904, -22, 2)], PH, -15.4, 15.4), 1.2, 2)]
    L.append(fin(lathe('hpin', [(-40, 0), (-40, 5.6), (3, 5.6), (3, 0)], PH, at=(-926.0, 15.8, 0), axis='z', seg=28), .8, 2)); L.append(fin(prism('hbtn', [(916, -10, 2), (924, -10, 2), (924, -24, 2), (916, -24, 2)], ST, -17.4, -14), .6, 2))
    b = tube('beam', [((933, -3.0), (933, -33.0)), ((944, -4.0), (944, -35.0)), ((966, -6.0), (966, -36.0)), ((1000, -7.0), (1000, -35.6)), ((1080, -7.4), (1080, -36.0)), ((1130, -7.0), (1130, -37.0))], [13.8, 14.4, 14.0, 13.6, 13.6, 14.0], PT, 30, 3.0); L.append(fin(b, .6, 2, 45))
    st = tube('strut', [((968, -30), (951, -32)), ((985, -44), (970, -54)), ((1040, -76), (1032, -93)), ((1100, -95), (1095, -113)), ((1130, -98), (1130, -119))], [11.0, 11.4, 11.4, 12.0, 13.0], PT, 26, 3.0); L.append(fin(st, .6, 2, 45))
    w = pebble('butt', [(1103, -7, 8), (1141, -6.0, 5), (1144, -121.0, 6), (1106, -116.0, 9), (1117, -86, 24), (1114, -46, 24)], [], PT, 15.6, 4.5, 9.); L.append(w); c = loft('cheek', [[(-m0, y, z) for y, z in fillet([(-17.4 + d, -22), (-17.4 + d, zt - 11, 9), (-8, zt, 7), (8, zt, 7), (17.4 - d, zt - 11, 9), (17.4 - d, -22)], 5)] for m0, zt, d in ((966, 12.0, 1.4), (967.6, 14.0, 0), (1082, 14.0, 0), (1083.6, 12.0, 1.4))], PO); L.append(fin(c, .6, 2, 40)); [L.append(pin(m0, -13, e * 16.4, e * 19.0, 4.2, PH, 22, .7)) for m0 in (990, 1062) for e in (-1, 1)]
    pd = loft('pad', [ring(m0, w_, zt, zb, 4.0, 36) for m0, w_, zt, zb in ((1140.6, 15.6, -7.0, -120.2), (1141.4, 16.6, -6.0, -121.4), (1149.0, 16.6, -6.0, -121.4), (1151.0, 15.4, -7.2, -120.0), (1152.0, 13.4, -9.4, -117.6))], RU); [cut(pd, box('c', 1150.6, 1160, -10.8, 10.8, -111 + 9.2 * i, -108.6 + 9.2 * i, RU)) for i in range(11)]; L.append(fin(pd, .4, 1, 40))
    L.append(fin(prism('gbase', [(855.6, -31, 2), (904, -25.4, 2), (906, -40, 5), (900, -52, 5), (858, -52, 4)], PT, -17.0, 17.0), 1.4, 2, 30))
    F = [(857.0, -46), (862.4, -53), (870.6, -60), (875.0, -69), (880.6, -83), (886.0, -98), (889.0, -108), (890.6, -116), (890.4, -121)]; B_ = [(903.0, -46), (906.0, -53), (908.4, -60), (910.6, -70), (916.0, -85), (922.0, -100), (926.0, -111), (928.4, -119), (927.8, -124.4)]
    K = np.linspace(0, 1, 9); f = [PC(K, [p[j] for p in G]) for G in (F, B_) for j in (0, 1)]; R_ = []; P = lambda u: (Vector((float(f[0](u)), float(f[1](u)))), Vector((float(f[2](u)), float(f[3](u)))))
    def rr(u, w, dn=0, q=0, d=0):
        a, b = P(u); c, h = (a + b) / 2, (a - b) / 2; O = []
        for i in range(36): t = 2 * pi * i / 36; n = 2 / 2.8; k = 1 - (d + q * max(0, (abs(cos(t)) - .6) / .4) ** .5) / h.length; g = np.sign(cos(t)) * abs(cos(t)) ** n; O.append((-(c.x + h.x * k * g + dn * .4), (w - d) * np.sign(sin(t)) * abs(sin(t)) ** n, c.y + h.y * k * g - dn))
        return O
    for u in (0, .06, .12, .2, .28, .34): R_.append(rr(u, 14.6 - 1.2 * min(1, u / .3)))
    for i in range(12): u = .37 + i * .045; R_ += [rr(u, 13.4), rr(u + .006, 13.4, q=.8), rr(u + .02, 13.4, q=.8), rr(u + .026, 13.4)]
    R_ += [rr(.94, 13.8), rr(1, 14.2), rr(1, 14.2, 2.4), rr(1, 14.2, 3.8, d=1.2), rr(1, 14.2, 4.4, d=4)]; L.append(smooth(loft('grip', R_, PT), 40)); return L


# ── 탄창 ──
CM, CZ, R0, R1 = 524.0, -64.0, 220.0, 136.0                                                         # 휜 탄창이 따르는 원의 중심과 뒤, 앞 반지름


def cartridge(at, tilt=0):
    c = lathe('rc', [(0, 0), (0, 6.8), (.5, 7.2), (1.4, 7.2), (1.7, 6.1), (2.4, 6.2), (39.0, 5.8), (44.6, 4.3), (53.7, 4.25), (53.7, 3.8)], BR, seg=18, R=RZ(180)); b = lathe('rb', [(52, 3.92), (58, 3.92), (65, 3.2), (71, 1.9), (76, .7), (77, 0)], 'copper', seg=18, R=RZ(180))
    for o in (c, b): o.data.transform(Matrix.Translation((-at[0], at[1], at[2])) @ Matrix.Rotation(radians(-tilt), 4, 'Y')); weighted(o)
    return [c, b]


def magazine(h):
    """휜 강판 탄창. 옆면에 도드라진 줄이 바둑판처럼 찍혀 있다. h 는 앞쪽 바닥 높이"""
    b = 13.4; X = lambda r, z: CM + max(1., r * r - (z - CZ) ** 2) ** .5; zr = lambda z: z - 19.4 * max(0, min(1, (-34 - z) / 60)); at = lambda u, z: (X(R0 + (R1 - R0) * u, zr(z) + (z - zr(z)) * u), zr(z) + (z - zr(z)) * u)   # u: 뒤 0, 앞 1. z: 앞 모서리 높이
    U = [(0, 8.6), (.006, 11.0), (.022, 13.0), (.045, 13.6), (.075, b), (.28, b), (.52, b), (.70, b), (.90, b - .3), (.97, b - 1.4), (.99, b - 3.0), (1, b - 5.4)]; R_ = []
    for z in [-9, -28, -36] + list(np.linspace(-44, h, 9 if h > -130 else 14)): H = [(*at(u, z), y) for u, y in U]; R_.append([(-m, -y, q) for m, q, y in H] + [(-m, y, q) for m, q, y in reversed(H)])
    o = loft('mag', R_, PH); L = [smooth(bevel(o, .35, 1, 42), 38)]; q = [at(-.015, h + .8), at(-.015, h - 2.6), at(1.02, h - 2.6), at(1.02, h + .8)]; L.append(fin(prism('floor', [(*p, 1) for p in q], PH, -14.2, 14.2), .6, 2))
    def line(e, u, z0, z1, n=4):
        L.append(ridge([at(u, z0 + (z1 - z0) * i / n) for i in range(n + 1)], 2.2, b, 1.3, e))
    Z = lambda z: -34 + (z + 34) * ((h + 12 + 34) / (-95.0 + 34))
    for e in (-1, 1):
        for u, z0, z1 in ((.83, -40, -87), (.665, -37, -89), (.46, -41, -88), (.285, -41, -87), (.17, -40, -89)): line(e, u, z0, Z(z1), 4 if h > -130 else 6)
        for u0, u1, z in ((.94, .72, -66), (.60, .19, -66), (.86, .72, -40.6), (.60, .19, -40.6)) + (((.94, .72, -100), (.60, .19, -100)) if h < -130 else ()): L.append(ridge([at(u0, z), at(u1, z)], 2.2, b, 1.3, e))
        for i in range(3): L.append(ridge([at(.955, h + 14.5 - 4.6 * i), at(.05, h + 14.5 - 4.6 * i)], 1.7, b, 1.2, e))
        L.append(fin(bar('lip', [(e * 12.6, -12), (e * 12.9, -7.4, 2), (e * 8.6, -3.4, 2), (e * 7.6, -4.6), (e * 11.0, -8.4, 2), (e * 10.8, -12)], PH, 668, 738), .3))
    L.append(fin(prism('lug', [(740, -30, .8), (746, -32, .8), (746, -38, .8), (741, -40)], PH, -5.2, 5.2), .5)); return L + cartridge((738, -2.4, -8.0), 1.5)


def build():
    G = {}; G['body'] = dict(main=receiver() + cover() + rearsight() + guard(), sidemount=sidemount(), bolt=bolt(), trigger=(trigger(), (-832, 0, -36)), selector=(selector(), (-SEL[0], 0, SEL[1])), rounds=rounds())
    G['front/std'] = front(0); G['front/short'] = front(55); G['stock/wood'] = dict(main=stockwood()); G['stock/poly'] = dict(main=stockpoly()); G['mag/10'] = dict(main=magazine(-105)); G['mag/20'] = dict(main=magazine(-150)); return G
