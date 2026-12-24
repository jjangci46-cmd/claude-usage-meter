"""SCAR-H 형 7.62mm 전투소총 (게임용 겉모습만). 모래색 알루미늄 윗몸통과 플라스틱 아랫몸통. m 은 기본(16인치) 총열의 맨 끝에서 뒤로 잰 mm"""
from kit import *
from scipy.interpolate import PchipInterpolator as PC
NAME = 'SCAR-H 소총'; DEFAULT = dict(front='std', stock='ugg', mag='20', iron='std')
TN, TX, PH, BL, ST, PO, PT, AN, RU, BR = 'tan', 'tantex', 'phos', 'blued', 'steel', 'poly', 'polytex', 'anod', 'rubber', 'brass'
ZT, MF, MR, HW = 38.0, 205.0, 655.0, 19.4                                                          # 윗레일 높이, 윗몸통 앞끝과 뒤끝, 반폭
EYE, MI, MS = ZT + 33.4, 634.0, 186.0                                                              # 가늠선 높이, 가늠자와 가늠쇠 자리
NS = 45                                                                                            # 윗레일 칸 수
SOCKETS = {'optic': (520, 0, ZT), 'optic0': (440, 0, ZT), 'optic1': (590, 0, ZT), 'irons': (MI, 0, EYE), 'eject': (470, -20, 9), 'grip': (609, 0, -58), 'gripend': (641, 0, -124), 'trigger': (564.4, 0, -46), 'maggrab': (463, 0, -104), 'butt': (905, 0, -34),
           'front/std:muzzle': (14, 0, 0), 'front/std:under': (296, 0, -34), 'front/std:right': (272, -27, 0), 'front/std:left': (272, 27, 0), 'front/std:top': (236, 0, ZT), 'front/std:hold': (300, 0, -34),
           'front/short:muzzle': (90, 0, 0), 'front/short:under': (296, 0, -34), 'front/short:right': (262, -27, 0), 'front/short:left': (262, 27, 0), 'front/short:top': (236, 0, ZT), 'front/short:hold': (300, 0, -34),
           'front/long:muzzle': (-87, 0, 0), 'front/long:under': (256, 0, -34), 'front/long:right': (232, -27, 0), 'front/long:left': (232, 27, 0), 'front/long:top': (160, 0, ZT), 'front/long:hold': (290, 0, -34)}


# ── 도구 ──
def fin(o, w=.4, seg=2, ang=32): return weighted(bevel(o, w, 1 if w <= .5 else seg, ang))
def side(n, P, m, e, a, b, seg=5): return prism(n, P, m, *sorted((e * a, e * b)), seg)                # 한쪽 옆면에 붙는 판 (e=-1 오른쪽)
def move(o, x=0, y=0, z=0): o.data.transform(Matrix.Translation((x, y, z))); return o
def mirror(P): return P + [(-q[0], *q[1:]) for q in reversed(P)]                                     # 앞에서 본 단면의 반쪽을 양쪽으로


def pin(m0, z0, y0, y1, r, m=PH, seg=18, c=.35):
    """양 끝을 모따기한 짧은 원기둥 (y 방향)"""
    s = 1 if y1 > y0 else -1; return weighted(lathe('pin', [(y0, 0), (y0, r - c), (y0 + s * c, r), (y1 - s * c, r), (y1, r - c), (y1, 0)], m, at=(-m0, 0, z0), axis='y', seg=seg))


def screw(m0, z0, e, y, r=2.9, h=1.0, m=PH, s=1.5):
    """육각 홈이 파인 나사"""
    o = lathe('screw', [(e * (y - .6), r), (e * (y + h - .4), r), (e * (y + h), r - .4), (e * (y + h), 0)], m, at=(-m0, 0, z0), axis='y', seg=20); cut(o, lathe('c', [(e * (y + h - 1.0), s), (e * (y + h + 1), s)], m, at=(-m0, 0, z0), axis='y', seg=6)); return weighted(o)


def cap(m0, m1, z, h, y0, y1, h1=None, m=TN, k=6):
    """옆면을 뚫거나 파는 길쭉한 구멍: y0 에서 반높이 h, y1 에서 h1"""
    h1 = h if h1 is None else h1; R_ = []
    for y, r in ((y0, h), (y1, h1)): a, b = m0 + h, m1 - h; R_.append([(-(b + r * sin(t)), y, z + r * cos(t)) for t in np.linspace(0, pi, k + 1)] + [(-(a - r * sin(t)), y, z - r * cos(t)) for t in np.linspace(0, pi, k + 1)])
    return loft('slot', R_, m)


def oval(m0, w, zt, zb, n, k=40, sh=0):
    """초타원 단면. sh 는 아래로 갈수록 뒤로 물러나는 정도"""
    c, h = (zt + zb) / 2, (zt - zb) / 2; R_ = []
    for i in range(k): t = 2 * pi * i / k; y, z = w * np.sign(cos(t)) * abs(cos(t)) ** (2 / n), c + h * np.sign(sin(t)) * abs(sin(t)) ** (2 / n); R_.append((-(m0 + (zt - z) * sh), y, z))
    return R_


# ── 몸통 ──
def section(d=0): return mirror([(-HW + d, -13.4 + d, 1.2), (-HW + d, 21.0, 3), (-12.4 + d, 30.4 - d, 2.5), (-8.0, 31.8 - d)])


def shell(m0, m1, inner):
    """앞쪽 덮개: 아래가 트인 ㄷ자"""
    o = bar('upper', section(), TN, m0, m1); cut(o, bar('c', mirror([(-15.4, -30), (-15.4, 6, 3), (-10, 13.4, 3)]), TN, m0 - 5, inner)); cut(o, lathe('c', [(m0 - 5, 8.4), (inner, 8.4)], TN, at=(0, 0, 21.0), seg=32)); return o


def upper():
    o = shell(MF, MR, 417); cut(o, bar('c', mirror([(-13.8, -30), (-13.8, 17, 3), (-10, 24.4, 3)]), TN, 416, 648))
    for i in range(5): cut(o, cap(214 + 25 * i, 233 + 25 * i, 15.6, 3.5, -40, 40))                   # 윗줄 구멍
    cut(o, cap(343, 458, 15.6, 3.6, -40, 40))                                                       # 장전 손잡이 길
    cut(o, prism('c', [(428, -6.4, 5), (513, -6.4, 5), (513, 24.6, 6), (428, 24.6, 6)], TN, -30, -18.5, 5)); cut(o, prism('c', [(432, -3.4, 3), (509, -3.4, 3), (509, 21.4, 4), (432, 21.4, 4)], TN, -30, 0, 5))
    for e in (-1, 1): cut(o, box('c', 419, 700, e * (HW - .7), e * 30, -9.6, -8.2, TN)); cut(o, prism('c', [(560, 2, 3), (644, 2, 3), (644, 17, 3), (560, 17, 3)], TN, *sorted((e * (HW - .8), e * 30)), 4))
    df = loft('defl', [[(-m0, y, z) for y, z in Q] for m0, Q in ((511.0, [(-15, 20.6), (-24.4, 18.6), (-27.0, 13.0), (-25.2, 1.0), (-15, -1.0)]), (518.0, [(-15, 20.4), (-24.0, 18.2), (-26.4, 12.6), (-24.6, 1.4), (-15, -.6)]), (527.0, [(-15, 18.0), (-20.8, 16.4), (-22.2, 11.8), (-21.2, 3.4), (-15, 1.8)]), (534.0, [(-15, 14.6), (-18.6, 13.8), (-19.2, 10.6), (-18.8, 6.0), (-15, 5.0)]))], TN); bevel(df, 1.4, 2, 20); join(o, df)
    L = [fin(o, .45, 1, 27), fin(picatinny('urail', MF + .4, NS, ZT, TN, 0, base=1.6), .3, 1, 30), weighted(lathe('oprod', [(198, 0), (198, 5.4), (420, 5.4), (420, 0)], ST, at=(0, 0, 21.0), seg=20))]
    for e in (-1, 1):
        for m0, z0 in ((424, 25), (548, 9.5)): L.append(screw(m0, z0 if m0 > 500 else -2.5, e, HW))
    return L


def lower():
    o = prism('lower', [(500, -13.0), (500, -44), (590, -44), (640, -46.5, 6), (652, -39, 6), (654.6, -30, 3), (654.6, -13.0)], TX, -15.8, 15.8); mw = prism('mw', [(414.6, -13.0), (414.6, -30, 8), (409.6, -52, 8), (406.6, -60.5, 2.5), (408.6, -65.4, 2), (519, -71.4, 2.5), (524, -67, 2.5), (524.6, -50, 6), (530, -43, 4), (538, -26, 6), (538, -13.0)], TX, -17.8, 17.8); join(o, mw)
    join(o, prism('lip', [(409.0, -55.4, 1), (406.0, -60.8, 2.5), (408.2, -66.0, 2), (519.4, -72.0, 2.5), (524.8, -67.2, 2.5), (524.8, -61.6, 1)], TX, -19.4, 19.4)); cut(o, prism('c', [(421.4, 0), (421.4, -90), (507.0, -90), (507.0, 0)], TX, -13.4, 13.4)); cut(o, box('c', 536, 584, -5.2, 5.2, -60, -20, TX)); cut(o, box('c', 500, 640, -12.6, 12.6, -30, 0, TX))
    for e in (-1, 1):
        cut(o, side('c', [(420, -24, 4), (498, -24, 4), (498, -58.6, 4), (415.6, -54.4, 4)], TX, e, 17.0, 40)); cut(o, side('c', [(602, -20, 3), (646, -20, 3), (646, -30, 3), (636, -38, 4), (602, -38, 3)], TX, e, 15.0, 40))
    L = [fin(o, .7, 2, 27)]
    for e in (-1, 1):
        for i in range(5): L.append(fin(side('rib', [(424.4 - .5 * i, -29.4 - 5 * i, 1), (493, -29.4 - 5.2 * i, 1), (493, -31.4 - 5.2 * i, 1), (424.2 - .5 * i, -31.4 - 5 * i, 1)], TX, e, 16.6, 17.7, 2), .3, 1))
        L.append(pin(425.6, -18.6, e * 15, e * 18.6, 4.2, PH, 26)); L.append(pin(646, -17.4, e * 14, e * 17.0, 3.2, PH, 22)); [L.append(pin(m0, z0, e * 14.6, e * 16.4, 2.1, PH, 16)) for m0, z0 in ((560, -27), (580, -21))]
        L.append(fin(side('fence', [(508.6, -35, 2), (521, -35, 2), (521, -49.4, 2), (508.6, -49.4, 2)], TX, e, 16.8, 19.0), .5)); L.append(fin(lathe('mrel', [(e * 17, 0), (e * 17, 4.6), (e * 20.2, 4.6), (e * 20.2, 0)], PH, at=(-514.8, 0, -42.2), axis='y', seg=28), .6, 2))
        L.append(weighted(lathe('sboss', [(e * 15, 0), (e * 15, 8.2), (e * 16.4, 8.2), (e * 16.8, 7.6), (e * 16.8, 0)], TX, at=(-596, 0, -26), axis='y', seg=32)))
    c = prism('catch', [(500, -18, 2), (513, -18, 2), (516, -28, 3), (509, -31, 3), (506, -24, 3), (500, -23, 2)], PH, 17.4, 20.6); L.append(fin(c, .7, 2))
    G_ = [(519, -66), (520.4, -72.0, 3), (574, -75.0, 14), (591, -61.0, 10), (596, -45)]; I_ = [(590, -44), (586.4, -60.0, 8), (572, -71.0, 12), (524, -68.6, 1), (524, -66)]; L.append(fin(prism('guard', G_ + I_, TX, -7.4, 7.4, 7), 1.2, 2, 40)); return L


GF = [(585.0, -42), (586.4, -50), (590.0, -57), (594.6, -66), (599.6, -77), (603.0, -84.5), (605.4, -88), (609.8, -97), (615.2, -109), (620.4, -120), (624.4, -129), (626.2, -134)]
GB = [(641.0, -42), (635.4, -49), (633.6, -56), (636.6, -67), (642.0, -79), (646.0, -87), (648.2, -91), (653.0, -101), (658.6, -113), (664.0, -124), (668.6, -133), (670.4, -137.6)]


def grip():
    K = np.linspace(0, 1, len(GF)); f = [PC(K, [p[j] for p in G]) for G in (GF, GB) for j in (0, 1)]; W_ = PC([0, .15, .3, .6, .9, 1], [15.4, 14.4, 13.8, 13.9, 15.0, 15.2]); R_ = []; N_ = 40
    def ring(u, d=0, dn=0):
        a, b = Vector((float(f[0](u)), float(f[1](u)))), Vector((float(f[2](u)), float(f[3](u)))); c, h = (a + b) / 2, (b - a) / 2; k = 1 - d / h.length; w = float(W_(u)) - d; n = 2 / (4.0 if u < .06 else 2.7); g = lambda t: np.sign(cos(t)) * abs(cos(t)) ** n; return [(-(c.x + h.x * k * g(t) + dn * .45), w * np.sign(sin(t)) * abs(sin(t)) ** n, c.y + h.y * k * g(t) - dn) for t in [2 * pi * i / N_ for i in range(N_)]]
    for u in [0, .05, .1, .15, .2, .26, .32, .38, .43, .47, .51, .55, .62, .7, .78, .86, .93, 1]: R_.append(ring(u))
    R_ += [ring(1, .1, 2.2), ring(1, .9, 3.6), ring(1, 2.4, 4.4), ring(1, 5.0, 4.8)]; L = [weighted(loft('grip', R_, TX))]
    return L


def selector():
    """양쪽 조정간. 앞 아래를 가리키는 자리가 단발"""
    L = []
    for e in (-1, 1): L.append(pin(596, -26, e * 16.0, e * 20.6, 5.4, PH, 28, .6)); L.append(fin(side('sl', [(600.6, -22.0, 4), (600.6, -30.0, 4), (577, -29.4, 2.6), (575.4, -26.4, 2), (577, -23.4, 2.6)], PH, e, 17.4, 21.2), .8, 2))
    return L


def trigger():
    P = [(572.0, -36), (571.4, -47, 8), (569.4, -55.6, 12), (568.8, -61, 5), (566.0, -67.4, 1), (562.6, -69.4, .9), (561.4, -68.0, .9), (564.4, -61.6, 6), (565.0, -55, 10), (564.6, -47, 8), (561, -36)]; return [fin(prism('trig', P, PH, -4.0, 4.0, 5), .9, 2, 40)]


def bolt():
    """노리쇠뭉치와 왼쪽 장전 손잡이"""
    o = bar('carrier', mirror([(-13.0, -6.0), (-13.0, 14.6, 2), (-9.4, 23.4, 3)]), PH, 431, 548); cut(o, prism('c', [(500, 30), (506, 17.4, 5), (560, 17.4), (560, 30)], PH, -30, 30)); cut(o, prism('c', [(446, 7.6, 3), (497, 7.6, 3), (497, 1.6, 3), (446, 1.6, 3)], PH, -30, -11.8)); L = [fin(o, .5)]
    L.append(weighted(lathe('head', [(425, 0), (425, 8.4), (426, 9.2), (434, 9.2)], ST, seg=32))); L.append(fin(box('arm', 345, 433, -10.6, 10.6, 11.6, 18.6, PH), .5)); R_ = []
    for y, a, h, dm in ((9, 5.0, 3.2, 0), (20.4, 5.0, 3.2, 0), (22.0, 5.8, 4.2, 0), (24.0, 6.3, 5.4, .2), (29.0, 6.4, 5.7, .5), (30.0, 5.8, 5.0, .6), (31.2, 5.8, 5.0, .7), (32.2, 6.4, 5.7, .8), (34.4, 6.4, 5.7, 1.0), (35.4, 5.8, 5.0, 1.1), (36.6, 5.8, 5.0, 1.2), (37.6, 6.4, 5.6, 1.3), (40.6, 6.2, 5.4, 1.6), (42.2, 5.0, 4.2, 1.7)): R_.append([(-(351.5 + dm + a * np.sign(cos(t)) * abs(cos(t)) ** .7), y, 15.4 + h * np.sign(sin(t)) * abs(sin(t)) ** .7) for t in [i * 2 * pi / 24 for i in range(24)]])
    L.append(smooth(loft('handle', R_, PH), 40)); return L


def rounds():
    """튀어나가는 탄피 (7.62x51). 바닥이 x=0"""
    c = lathe('case', [(0, 0), (0, 5.7), (.5, 5.98), (1.3, 5.98), (1.8, 5.1), (3.0, 5.2), (3.6, 5.95), (39.6, 5.72), (43.4, 4.36), (51.2, 4.3), (51.2, 3.9), (43, 3.9)], BR, seg=28, R=Matrix.Rotation(pi, 3, 'Z')); return [weighted(c)]


# ── 앞쪽 ──
def barrel(s, r, flute=False):
    """소염기 없는 총열. s 는 어깨 자리, r 은 총구 쪽 굵기"""
    a = s - 14; b = lathe('barrel', [(a, 0), (a, 6.6), (a + .8, 7.4)] + [(a + 1.6 + i * 1.15, 7.5 - .42 * (i % 2)) for i in range(10)] + [(s - 1.2, 6.9), (s, 6.9), (s, r - .4), (s + .5, r), (172, r), (173.5, 10.4), (420, 10.4), (420, 0)], PH, seg=48)
    if flute:
        for i in range(6): c = cap(s + 26, 92, 0, 2.3, r + 1.2, r - 1.5, 1.2, PH); c.data.transform(Matrix.Rotation(i * pi / 3, 4, 'X')); cut(b, c)
    cut(b, lathe('c', [(a - 5, 5.4), (a + 1.4, 3.9), (a + 60, 3.9), (a + 60, 0)], PH, seg=24)); return weighted(b)


def gasblock():
    o = lathe('gb', [(174, 12.4), (204.4, 12.4)], PH, seg=40); join(o, bar('web', mirror([(-9.6, 0), (-9.6, 14, 2), (-10.6, 21, 6), (-8.6, 30.8, 3)]), PH, 175, 204.4, 5)); join(o, lathe('gc', [(170, 9.6), (170.8, 10.4), (200, 10.4)], PH, at=(0, 0, 21.0), seg=36)); join(o, prism('lug', [(179, -9), (203, -9), (203, -19.6, 2), (188, -19.6, 5)], PH, -4.6, 4.6)); cut(o, lathe('c', [(-9, 3.2), (9, 3.2)], PH, at=(-195.6, 0, -14.8), axis='y', seg=22)); cut(o, lathe('c', [(160, 9.0), (220, 9.0)], PH, seg=36)); L = [fin(o, .5, 1, 27)]
    rg = lathe('reg', [(156.6, 0), (156.6, 5.4), (157.4, 6.2), (161, 6.2), (161.8, 7.4), (170.6, 7.4)], PH, at=(0, 0, 21.0), seg=32); [cut(rg, box('c', 150, 160.4, -1.1, 1.1, 14, 28, PH)) for _ in (0,)]; L.append(weighted(rg)); L.append(fin(prism('rlev', [(162.6, 21, 2), (162.6, 32.4, 2.4), (168.0, 32.4, 2.4), (168.0, 21, 2)], PH, -2.6, 2.6), .6, 2)); L.append(fin(picatinny('grail', 175.8, 3, ZT, PH, 0, base=2.6), .3, 1, 30))
    for z0 in (-1.5,): L += [screw(m0, z0, e, 12.0, 2.4, .9, ST, 1.2) for m0 in (181, 197) for e in (-1, 1)]
    return L


def tray(m0, m1): o = bar('tray', mirror([(-14.8, -11.6), (-14.8, -17.4, 2), (-11.4, -27.8, 2.5)]), TN, m0, m1); cut(o, lathe('c', [(m0 - 5, 11.6), (m1 + 5, 11.6)], TN, seg=32)); return o


def rails(m0, n, nb):
    """옆 레일 둘과 아래 레일"""
    L = [fin(move(picatinny('sr', m0, n, 27, TN, t, base=1.9)), .3, 1, 30) for t in (90, -90)] + [fin(picatinny('br', m0, nb, 34, TN, 180, base=1.4), .3, 1, 30)]
    for e in (-1, 1): L += [screw(m0 + 7.4 + 10.007 * i, 0, e, 24.0, 2.6, .6, PH, 1.4) for i in (1, n - 2)]
    return L


def front(s, r, n, nb): o = tray(207, 412); return [barrel(s, r)] + gasblock() + [fin(o, .5)] + rails(213, n, nb)


def frontlong():
    """정밀형: 윗몸통과 같은 단면이 가스 뭉치 위까지 길게 덮는다"""
    o = shell(96, MF - .4, 300); [cut(o, cap(104 + 25 * i, 123 + 25 * i, 15.6, 3.5, -40, 40)) for i in range(4)]; t = tray(98, 412)
    L = [barrel(-87, 9.9, True), fin(o, .45, 1, 27), fin(t, .5), fin(picatinny('urail', 96.4, 11, ZT, TN, 0, base=1.6), .3, 1, 30), weighted(lathe('gt', [(100, 0), (100, 6.4), (101, 7.2), (206, 7.2)], PH, at=(0, 0, 21.0), seg=24))]; return L + rails(103, 23, 28)


# ── 가늠자 ──
def clamp(c, L_, top):
    o = prism('clamp', [(c - L_, ZT - 5.8, 1), (c + L_, ZT - 5.8, 1), (c + L_, top, 1.4), (c - L_, top, 1.4)], PH, -12.4, 12.4); cut(o, bar('c', [(-10.75, 20), (10.75, 20), (10.75, ZT - 3.1), (8, ZT + .05), (-8, ZT + .05), (-10.75, ZT - 3.1)], PH, c - 40, c + 40)); return o


def rearbase(up):
    c = MI; o = clamp(c - 4, 13, ZT + 5.2); cut(o, box('c', c - 30, c + 3.0, -8.4, 8.4, ZT + 1.8, 80, PH)); L = [fin(o, .4)]; L.append(pin(c, ZT + 5.4, -13.6, 13.6, 2.4, ST, 18)); k = lathe('wk', [(-12.0, 5.2), (-16.4, 5.2), (-17.0, 4.6), (-17.0, 0)], PH, at=(-c, 0, ZT + 5.4), axis='y', seg=30)
    for i in range(10): q = lathe('c', [(-20, .7), (-13, .7)], PH, at=(-c + 5.5 * cos(i * pi / 5), 0, ZT + 5.4 + 5.5 * sin(i * pi / 5)), axis='y', seg=6); cut(k, q)
    L.append(weighted(k)); L.append(screw(c - 10, ZT - 2.4, 1, 12.2, 3.2, 1.4, PH, 1.6)); return L


def leaf():
    """세운 가늠자 판. 구멍 안지름 5mm, 둘레는 얇은 고리"""
    c, z = MI, ZT + 5.4; a = bar('leaf', mirror([(-6.8, z - 3.4, 1), (-6.8, z + 12, 3), (-3.0, EYE - 6.4, 4), (-2.7, EYE - 2)]), PH, c - 2.0, c + 2.0, 5); cut(a, bar('c', mirror([(-4.2, z + 3.6, 1.6), (-4.2, z + 11, 2), (-1.2, EYE - 9.4, 1.4)]), PH, c - 20, c + 20, 4)); cut(a, lathe('c', [(c - 9, 3.4), (c + 9, 3.4)], PH, at=(0, 0, EYE), seg=36)); return [fin(a, .3, 1, 28), weighted(lathe('ap', [(c - 1.7, 2.9), (c - 1.7, 3.6), (c - 1.4, 3.9), (c + 1.4, 3.9), (c + 1.7, 3.6), (c + 1.7, 2.9), (c + .5, 2.5), (c - .5, 2.5), (c - 1.7, 2.9)], PH, at=(0, 0, EYE), seg=48))]


def tower():
    """세운 가늠쇠. 기둥 끝이 EYE"""
    c, d = MS, ZT - 30.4; t = bar('ft', mirror([(-8.2, 32.4 + d, 2), (-8.2, 45 + d, 3), (-11.2, 52.5 + d, 5), (-11.2, 64 + d, 8), (-7.4, 72.0 + d, 1.6), (-4.8, 70.8 + d, 1.2), (-7.6, 63.6 + d, 7), (-7.6, 56.5 + d, 6), (-2.6, 52.0 + d, 3)]), PH, c - 6.4, c + 6.4, 5)
    for s in (-1, 1): cut(t, prism('c', [(c + s * 22, 28), (c + s * 6, 28), (c + s * 6, 40 + d), (c + s * 4.4, 51 + d, 8), (c + s * 3.6, 84), (c + s * 22, 84)], PH, -20, 20, 5))
    cut(t, bar('c', mirror([(-4.4, 37 + d, 1.6), (-4.4, 45 + d, 1.6)]), PH, c - 30, c + 30, 4)); return [fin(t, .4, 1, 28), weighted(lathe('fp', [(50 + d, 2.8), (55.4 + d, 2.8), (56.2 + d, 1.8), (57.0 + d, 1.0), (EYE, .95), (EYE, 0)], ST, at=(-c, 0, 0), axis='z', seg=18))]


def frontbase(): c = MS; o = clamp(c, 10.6, ZT + 5.0); cut(o, box('c', c - 6.8, c + 30, -8.6, 8.6, ZT + 1.6, 80, PH)); return [fin(o, .4), pin(c - 2.6, ZT + 3.4, -13.4, 13.4, 2.2, ST, 18), pin(c + 5, ZT - 1.6, 11.6, 16.0, 3.6, PH, 24, .6)]


def lay(L, c, z, d):
    """세운 것을 (c, z) 둘레로 눕힌다. d>0 이면 앞으로"""
    M = Matrix.Translation((-c, 0, z)) @ Matrix.Rotation(radians(d), 4, 'Y') @ Matrix.Translation((c, 0, -z)); [o.data.transform(M) for o in L]; return L


def irons(up):
    A, B = leaf(), tower()
    if not up: lay(A, MI, ZT + 5.4, 90); lay(B, MS - 2.6, ZT + 5.6, -90)
    return rearbase(up) + A + frontbase() + B


# ── 개머리판 ──
def hinge():
    """몸통 뒤에 붙는 경첩 뭉치. 왼쪽 축으로 접힌다"""
    o = bar('hinge', mirror([(-15.6, -40, 4), (-16.8, 8, 6), (-11, 30.0, 4)]), TX, 655.0, 669.0); L = [fin(o, .8, 2)]; L.append(fin(lathe('hpin', [(-34, 0), (-34, 5.4), (18, 5.4), (18, 0)], PH, at=(-668.6, 17.0, 0), axis='z', seg=28), .7, 2)); [L.append(fin(lathe('knk', [(a, 0), (a, 6.6), (b, 6.6), (b, 0)], TX, at=(-668.6, 17.0, 0), axis='z', seg=28), .5)) for a, b in ((-31, -19), (-6, 10))]; L.append(fin(prism('hbtn', [(658.4, 6, 2), (666.4, 6, 2), (666.4, -8, 2), (658.4, -8, 2)], PH, -18.6, -15), .6, 2)); return L


def stockugg():
    """목이 가늘고 뒤가 장화처럼 내려오는 접이식"""
    K = [669, 676, 700, 760, 790, 806, 820, 834, 848, 862, 880, 896.5]; T_ = PC(K, [25, 24, 20.6, 20, 20, 20, 20, 20, 19.8, 19.6, 19, 18.4]); B_ = PC(K, [-37, -38, -39, -40.6, -45, -53, -65, -78, -88.6, -95, -99, -99.4]); W_ = PC(K, [15.0, 15.8, 16.4, 16.8, 17.0, 17.2, 17.2, 17.2, 17.2, 17.2, 17.0, 16.8]); M_ = [669, 670, 677, 688, 702, 724, 748, 768, 782, 792, 800, 808, 816, 824, 832, 840, 848, 856, 866, 878, 890, 896.5]
    def sec(m0): return [(-m0, y, z) for y, z in fillet([(-float(W_(m0)), float(T_(m0)), 9), (float(W_(m0)), float(T_(m0)), 9), (float(W_(m0)), float(B_(m0)), 6), (-float(W_(m0)), float(B_(m0)), 6)], 4)]
    o = loft('ugg', [sec(m0) for m0 in M_], TX)
    for e in (-1, 1):
        cut(o, side('c', [(690, -8, 4), (786, -8, 4), (786, -33, 5), (690, -31.5, 5)], TX, e, 15.6, 40)); cut(o, side('c', [(800.6, 40), (802.4, 40), (802.4, -120), (800.6, -120)], TX, e, 16.2, 40)); cut(o, side('c', [(822, -20, 5), (882, -20, 5), (882, -86, 6), (856, -80, 8), (826, -50, 8)], TX, e, 15.8, 40))
    cut(o, prism('c', [(868, -58, 3), (878, -58, 3), (878, -78, 3), (868, -74, 3)], TX, -40, 40)); L = hinge() + [fin(o, .8, 2, 30)]
    ck = loft('cheek', [[(-m0, y, z) for y, z in fillet([(-18.6 + d, 3 + d), (-18.6 + d, zt - 11, 9), (-9, zt, 7), (9, zt, 7), (18.6 - d, zt - 11, 9), (18.6 - d, 3 + d)], 5)] for m0, zt, d in ((716, 27.0, 1.4), (717.6, 29.0, 0), (770, 30.4, 0), (850, 31.0, 0), (857, 29.0, 0), (858.6, 27.0, 1.4))], TX); L.append(fin(ck, .6, 2, 40))
    for e in (-1, 1): L.append(fin(side('ckb', [(728, 8.6, 2.4), (738, 8.6, 2.4), (738, 14, 2.4), (728, 14, 2.4)], PH, e, 18, 20.2), .6, 2)); L.append(pin(790, -26, e * 16.4, e * 18.8, 5.2, PH, 28, .8)); L.append(pin(706, 4, e * 15.6, e * 17.4, 3.4, PH, 22))
    for i in range(5): L.append(fin(box('grip', 742 + 5 * i, 744.4 + 5 * i, -11, 11, -41.6, -36, TX), .5))
    pd = loft('pad', [oval(m0, w, 18.6 - d, -100.0 + d, 4.2, 36, .02) for m0, w, d in ((896.0, 16.4, .8), (896.6, 17.2, 0), (902.4, 17.2, 0), (904.4, 16.2, 1), (905.2, 14.6, 2.6))], RU); [cut(pd, box('c', 904.0, 912, -11.4, 11.4, -90 + 8.6 * i, -87.8 + 8.6 * i, RU)) for i in range(12)]; L.append(fin(pd, .4, 1, 40)); return L


def stockfixed():
    """정밀 사격용 고정형: 볼받침과 어깨판을 손잡이로 돌려 맞춘다"""
    o = prism('fix', [(669, 24.0, 2), (706, 20.6, 10), (742, 20.6, 3), (742, 14.0, 2), (852, 14.0, 2), (852, 20.6, 3), (880, 20.6, 4), (880, -104.0, 5), (842, -104.0, 8), (834, -86, 10), (828, -62.0, 16), (790, -48.0, 20), (704, -41.0, 20), (669, -39.0, 3)], TX, -16.4, 16.4, 5)
    for e in (-1, 1): cut(o, side('c', [(692, 8, 5), (828, 8, 5), (828, -36, 8), (786, -36, 12), (692, -30, 6)], TX, e, 14.8, 40)); cut(o, side('c', [(846, 4, 5), (872, 4, 5), (872, -95, 5), (850, -95, 5)], TX, e, 15.2, 40))
    cut(o, prism('c', [(764, -14, 6), (820, -14, 6), (820, -32, 7), (764, -28.6, 6)], TX, -40, 40)); L = hinge() + [fin(o, 1.0, 2, 30)]
    ck = loft('cheek', [[(-m0, y, z) for y, z in fillet([(-17.6 + d, 15.6), (-17.6 + d, zt - 10, 9), (-8, zt, 7), (8, zt, 7), (17.6 - d, zt - 10, 9), (17.6 - d, 15.6)], 5)] for m0, zt, d in ((745, 32.4, 1.4), (746.6, 34.4, 0), (848, 34.4, 0), (849.6, 32.4, 1.4))], TX); L.append(fin(ck, .6, 2, 40)); [L.append(weighted(lathe('post', [(2, 3.6), (18, 3.6)], ST, at=(-m0, 0, 0), axis='z', seg=18))) for m0 in (770, 824)]
    def knob(m0, z0, r, h):
        k = lathe('knob', [(-15, 0), (-15, r), (-15 - h + .8, r), (-15 - h, r - .8), (-15 - h, 0)], PH, at=(-m0, 0, z0), axis='y', seg=32)
        for i in range(12): cut(k, lathe('c', [(-15 - h - 2, .9), (-16.6, .9)], PH, at=(-m0 + (r + .3) * cos(i * pi / 6), 0, z0 + (r + .3) * sin(i * pi / 6)), axis='y', seg=6))
        return weighted(k)
    L += [knob(797, -1.0, 7.4, 6), knob(859, -18, 6.6, 6)]
    for z0 in (4, -78): L.append(fin(lathe('rod', [(878, 0), (878, 4.2), (892, 4.2), (892, 0)], ST, at=(0, 0, z0), seg=20), .3))
    L.append(fin(prism('bplate', [(888.6, 17, 3), (893.6, 17, 3), (893.6, -102, 3), (888.6, -102, 3)], PH, -15.4, 15.4), .7, 2)); pd = loft('pad', [oval(m0, w, 19.4 - d, -104.0 + d, 4.4, 36) for m0, w, d in ((893.2, 16.6, .8), (893.8, 17.4, 0), (901.6, 17.4, 0), (904.2, 16.2, 1), (905.2, 14.4, 2.8))], RU); [cut(pd, box('c', 903.8, 912, -11.4, 11.4, -94 + 9 * i, -91.6 + 9 * i, RU)) for i in range(12)]; L.append(fin(pd, .4, 1, 40)); L.append(fin(prism('hook', [(834, -100), (872, -100), (872, -108.4, 2), (840, -108.4, 3)], TX, -8, 8), .8, 2)); return L


# ── 탄창 ──
def cartridge(at, tilt=0):
    R = Matrix.Rotation(pi, 3, 'Z'); c = lathe('rc', [(0, 0), (0, 5.7), (.5, 5.98), (1.3, 5.98), (1.8, 5.1), (3.0, 5.2), (3.6, 5.95), (39.6, 5.72), (43.4, 4.36), (51.2, 4.3), (51.2, 3.8)], BR, seg=18, R=R); b = lathe('rb', [(50, 3.9), (55, 3.9), (61, 3.2), (66, 1.9), (70, .6), (70.6, 0)], 'copper', seg=18, R=R)
    for o in (c, b): o.data.transform(Matrix.Translation((-at[0], at[1], at[2])) @ Matrix.Rotation(radians(-tilt), 4, 'Y')); weighted(o)
    return [c, b]


def magazine(h):
    """곧은 강판 탄창. h 는 바닥 높이. 아래로 갈수록 바닥이 살짝 기운다"""
    b = 12.6; U = [(0, 9.6, 0), (.014, 11.6, 0), (.04, b, 0), (.13, b, 0), (.155, b, -1), (.245, b, -1), (.27, b, 0), (.40, b, 0), (.425, b, -1), (.515, b, -1), (.54, b, 0), (.70, b, 0), (.72, b - .9, 0), (.955, b - .9, 0), (.985, b - 2.4, 0), (1, b - 5.0, 0)]; R_ = []; zs = [-12, -30, -66, -73, -75.5] + list(np.linspace(-80, h + 9, 3 if h > -110 else 5)) + [h + 6.5, h]
    for z in zs:
        k = 1. if -74.5 > z > h + 8 else 0.; dm = .05 * max(0, -66 - z); a, f = 505.6 - dm, 423.0 - dm; sl = lambda u: z + (a - f) * u * .055 * max(0, min(1, (-40 - z) / 40)); R_.append([(-(a + (f - a) * u), -(y + .9 * q * k), sl(u)) for u, y, q in U] + [(-(a + (f - a) * u), y + .9 * q * k, sl(u)) for u, y, q in reversed(U)])
    o = loft('mag', R_, PH); L = [smooth(bevel(o, .35, 1, 42), 32)]; d = .05 * (-66 - h); s = lambda m0: (505.6 - d - m0) * .055
    L.append(fin(prism('floor', [(507.6 - d, h + 1.2 + s(507.6 - d), 1), (507.6 - d, h - 4.2 + s(507.6 - d), 1.2), (420.4 - d, h - 4.2 + s(420.4 - d), 1.2), (420.4 - d, h + 1.2 + s(420.4 - d), 1)], PH, -13.8, 13.8), .8, 2)); L.append(fin(box('lock', 455, 473, -5, 5, h - 3.6, h - 1.4, ST), .3)) if False else None
    for e in (-1, 1): L.append(fin(bar('lipm', [(e * 11.9, -13), (e * 12.2, -8, 2), (e * 8.4, -4.4, 2), (e * 7.4, -5.6), (e * 10.6, -9.2, 2), (e * 10.4, -13)], PH, 430, 504), .3))
    return L + cartridge((503.6, -2.4, -9.0), 1.5)


def build():
    G = {}; G['body'] = dict(main=upper() + lower() + grip(), bolt=bolt(), trigger=(trigger(), (-561, 0, -30)), selector=(selector(), (-596, 0, -26)), rounds=rounds())
    G['front/std'] = dict(main=front(14, 8.6, 12, 17)); G['front/short'] = dict(main=front(90, 8.6, 10, 14)); G['front/long'] = dict(main=frontlong())
    G['stock/ugg'] = dict(main=stockugg()); G['stock/fixed'] = dict(main=stockfixed()); G['mag/20'] = dict(main=magazine(-150)); G['mag/10'] = dict(main=magazine(-104)); G['iron/std'] = dict(main=irons(False)); G['iron/up'] = dict(main=irons(True)); return G
