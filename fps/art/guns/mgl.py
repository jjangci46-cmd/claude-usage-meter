"""회전식 6연발 40mm 유탄발사기 (게임용 겉모습만). m 은 기본 총열의 맨 끝에서 뒤로 잰 mm, 총열 축이 z=0.
통은 총열보다 위에 축이 있고, 맨 아래 칸이 총열과 맞는다"""
from kit import *
RX, RY, RZ = (lambda d: Matrix.Rotation(radians(d), 3, 'X')), (lambda d: Matrix.Rotation(radians(d), 3, 'Y')), (lambda d: Matrix.Rotation(radians(d), 3, 'Z'))
NAME = '6연발 유탄발사기'; DEFAULT = dict(front='std', stock='tele')
PH, BL, ST, PO, PT, AN, RU, AL = 'phos', 'blued', 'steel', 'poly', 'polytex', 'anod', 'rubber', 'magal'
CZ, PR, CR, CF, CB = 45.0, 45.0, 68.0, 310.0, 446.0                                                # 통 축 높이, 칸 중심까지 거리, 통 반지름, 통 앞끝과 뒤끝
KY, KZ = 12.0, -41.0                                                                               # 통을 밖으로 젖히는 축 (y, z)
ZT, ZS = 130.0, 40.0                                                                               # 윗레일 높이, 개머리판 관 높이
SOCKETS = {'optic': (372, 0, ZT), 'optic0': (310, 0, ZT), 'optic1': (440, 0, ZT), 'irons': (440, 0, ZT + 36), 'eject': (CB, 0, 0), 'grip': (506, 0, -58), 'gripend': (534, 0, -118), 'trigger': (468, 0, -44), 'maggrab': (378, 60, CZ), 'butt': (812, 0, 10)}
for _k, _m in (('std', 0), ('short', 97)): SOCKETS.update({f'front/{_k}:muzzle': (_m, 0, 0), f'front/{_k}:under': (206, 0, -36), f'front/{_k}:right': (206, -36, 0), f'front/{_k}:left': (206, 36, 0), f'front/{_k}:hold': (206, 0, -36)})


# ── 도구 ──
def fin(o, w=.4, seg=2, ang=32): return weighted(bevel(o, w, 1 if w <= .5 else seg, ang))              # 얇은 모따기는 한 단이면 충분하다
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


def pin(m0, z0, y0, y1, r, m=ST, seg=18, c=.35):
    """양 끝을 모따기한 짧은 원기둥 (y 방향)"""
    s = 1 if y1 > y0 else -1; return weighted(lathe('pin', [(y0, 0), (y0, r - c), (y0 + s * c, r), (y1 - s * c, r), (y1, r - c), (y1, 0)], m, at=(-m0, 0, z0), axis='y', seg=seg))


def torus(n, R0, r, at, m, turn=None, seg=36, k=10):
    o = lathe(n, [(r * cos(t), R0 + r * sin(t)) for t in [i * 2 * pi / k for i in range(k + 1)]], m, seg=seg)
    if turn: o.data.transform(turn.to_4x4())
    return weighted(move(o, *at))


def screw(m0, z0, e, y, r=2.9, h=1.0, m=PH, s=1.5):
    """육각 홈이 파인 나사"""
    o = lathe('screw', [(e * (y - .6), r), (e * (y + h - .4), r), (e * (y + h), r - .4), (e * (y + h), 0)], m, at=(-m0, 0, z0), axis='y', seg=20); cut(o, lathe('c', [(e * (y + h - 1.0), s), (e * (y + h + 1), s)], m, at=(-m0, 0, z0), axis='y', seg=6)); return weighted(o)


def mirror(P): return P + [(-q[0], *q[1:]) for q in reversed(P)]                                     # 앞에서 본 단면의 반쪽을 양쪽으로


# ── 몸통 ──
def frame():
    """앞판, 위 다리, 뒤판으로 이어진 틀. 통이 그 사이에 걸린다"""
    a = bar('fplate', mirror([(-15, -31, 8), (-29.4, -12, 14), (-30.4, 8, 14), (-34, CZ, 40), (-27, CZ + 54, 16), (-16.4, CZ + 74, 4), (-16.4, CZ + 79.6, 2)]), PH, 294, 305.6, 6); lug = loft('lug', [[(-m0, y, z) for y, z in fillet([(-12, -22), (26, -22), (KY + 9, KZ - 3, 7), (KY + 5, KZ - 8.6, 6), (KY - 5, KZ - 8.6, 6), (KY - 9, KZ - 3, 7)], 6)] for m0 in (294.6, 305.0)], PH); join(a, lug); cut(a, lathe('c', [(280, 21.4), (320, 21.4)], PH, seg=48)); L = [fin(a, 1.0, 2, 27)]
    for y, z, r in ((0, CZ + 40, 9.0), (-19, CZ + 22, 5.5), (19, CZ + 22, 5.5)): cut(L[0], lathe('c', [(290, r), (296.4, r - .8)], PH, at=(0, y, z), seg=30))
    L[0] = weighted(L[0])
    s = bar('strap', mirror([(-12.0, CZ + 70.6, 1), (-16.4, CZ + 72.4, 2), (-16.4, CZ + 78.0, 2), (-10.4, CZ + 80.0, 1)]), PH, 296, 470, 4)
    L.append(fin(s, .5)); L.append(fin(picatinny('urail', 262, 21, ZT, AN, 0, base=.6), .3, 1, 30)); g = prism('gus', [(262, CZ + 78.6), (262, CZ + 72, 2), (285, CZ + 69, 6), (296, CZ + 56, 4), (296, CZ + 78.6)], PH, -10.0, 10.0); L.append(fin(g, .8, 2))
    r = bar('rplate', mirror([(-21, -36, 8), (-31, -14, 16), (-52, 14, 30), (-61, CZ, 60), (-50, CZ + 42, 34), (-24, CZ + 68, 14), (-16.4, CZ + 79.6, 3)]), PH, 450.4, 464, 7); L.append(fin(r, 1.2, 2, 27)); L.append(weighted(lathe('sock', [(280, 21.4), (280, 27.4), (281, 28.4), (294.6, 28.4), (294.6, 21.4)], PH, seg=56)))
    for m0, y, z in ((464, 24, CZ + 46), (464, -24, CZ + 46), (464, 42, CZ + 4), (464, -42, CZ + 4)): L.append(weighted(move(lathe('bolt', [(463, 4.6), (465.6, 4.6), (466.2, 4.0), (466.2, 0)], ST, seg=6), y=y, z=z)))
    return L


def rear():
    """뒤 덩이: 뒤판에서 개머리판 관으로 줄어들고 아래에 방아쇠 뭉치가 붙는다"""
    def ov(m0, w, zt, zb, n, k=44):
        c, h = (zt + zb) / 2, (zt - zb) / 2; return [(-m0, w * np.sign(sin(t)) * abs(sin(t)) ** (2 / n), c + h * np.sign(cos(t)) * abs(cos(t)) ** (2 / n)) for t in [2 * pi * i / k for i in range(k)]]
    o = loft('hub', [ov(m0, w, zt, zb, n) for m0, w, zt, zb, n in ((462, 36, CZ + 40, -8, 3.2), (468, 35, CZ + 38, -8, 3.2), (482, 29, CZ + 28, -4, 3.0), (500, 23, 62, 6, 2.8), (520, 20.6, 60.4, 18, 2.6), (546, 20.0, 60, 20, 2.3), (552, 19.4, 59.4, 20.6, 2.2))], PH); L = [fin(o, .8, 2, 40)]
    t = prism('tgrp', [(452, 6), (452, -30, 2), (458, -34, 2), (486, -36), (530, -36, 5), (538, -26, 8), (538, -8, 10), (524, 24, 4), (490, 24)], PT, -15.0, 15.0, 6); L.append(fin(t, 1.6, 3, 30))
    C = [(440, -28), (438, -64.0, 13), (486, -66.0, 13), (492.4, -36)]; I = [(490.4, -36), (484.6, -63.6, 11), (440.4, -61.6, 11), (442.4, -28)]; L.append(fin(prism('guard', C + I, PT, -7.4, 7.4, 6), .9, 2, 40)); L.append(fin(prism('gfoot', [(436.0, -26, 1), (436.0, -33, 2), (456, -35, 1), (456, -26)], PT, -9.6, 9.6), .8, 2))
    for e in (-1, 1): L += [pin(468, -22, e * 14, e * 16.0, 2.3, PH), pin(500, -8, e * 14, e * 16.0, 2.3, PH), pin(526, -24, e * 14, e * 16.0, 2.3, PH)]
    lk = prism('lock', [(456, 66, 3), (474, 66, 3), (478, 56, 3), (470, 44, 4), (456, 44, 3)], ST, 37.0, 44.0); L.append(fin(lk, 1.0, 2)); L.append(torus('qd', 7.0, 1.8, (-532, 23.6, 34), PH, RX(90) @ RZ(0), 28)); return L


GF = [(488.0, -34), (489.0, -42), (492.6, -49), (497.2, -58), (502.2, -69), (505.6, -76.5), (508.0, -80), (512.4, -89), (517.8, -101), (523.0, -112), (527.0, -121), (528.8, -126)]
GB = [(538.0, -34), (534.0, -41), (532.6, -48), (535.6, -59), (541.0, -71), (545.0, -79), (547.2, -83), (552.0, -93), (557.6, -105), (563.0, -116), (567.6, -125), (569.4, -129.6)]


def grip():
    from scipy.interpolate import PchipInterpolator as PC
    K = np.linspace(0, 1, len(GF)); f = [PC(K, [p[j] for p in G]) for G in (GF, GB) for j in (0, 1)]; W_ = PC([0, .15, .3, .6, .9, 1], [14.6, 14.2, 13.6, 13.8, 14.8, 15.0]); R_ = []; N_ = 36
    def rr(u, d=0, dn=0, q=0):
        a, b = Vector((float(f[0](u)), float(f[1](u)))), Vector((float(f[2](u)), float(f[3](u)))); c, h = (a + b) / 2, (b - a) / 2; w = float(W_(u)) - d; n = 2 / 2.7; O = []
        for i in range(N_): t = 2 * pi * i / N_; k = 1 - (d + q * max(0, (abs(cos(t)) - .55) / .45) ** .5) / h.length; g = np.sign(cos(t)) * abs(cos(t)) ** n; O.append((-(c.x + h.x * k * g + dn * .45), w * np.sign(sin(t)) * abs(sin(t)) ** n, c.y + h.y * k * g - dn))
        return O
    for u in (0, .06, .12, .18, .25, .32): R_.append(rr(u))
    for i in range(13): u = .36 + i * .044; R_ += [rr(u), rr(u + .006, q=.8), rr(u + .02, q=.8), rr(u + .026)]
    R_ += [rr(u) for u in (.955, 1)] + [rr(1, .1, 2.2), rr(1, .9, 3.6), rr(1, 2.4, 4.4), rr(1, 5.0, 4.8)]; return [smooth(loft('grip', R_, PT), 40)]


def cylinder():
    """여섯 칸 통. 칸 사이 바깥은 둥글게 파였다"""
    o = lathe('cyl', [(CF, 12), (CF, CR - 5), (CF + 4, CR - 1), (CF + 5.4, CR), (CB - 10, CR), (CB - 8.6, CR - 1.6), (CB - 4.4, CR - 1.6), (CB - 3, CR), (CB, CR - .8), (CB, 12), (CF, 12)], PH, at=(0, 0, CZ), seg=120)
    for i in range(6):
        a = i * pi / 3; cut(o, lathe('c', [(CF - 5, 20.4), (CB - 2.0, 20.4), (CB - 2.0, 22.6), (CB + 5, 22.6)], PH, at=(0, PR * sin(a), CZ - PR * cos(a)), seg=48)); b = a + pi / 6; c = loft('c', [[(-m0, (R_ + r * cos(t)) * sin(b) + r * sin(t) * cos(b), CZ - (R_ + r * cos(t)) * cos(b) + r * sin(t) * sin(b)) for t in [2 * pi * j / 44 for j in range(44)]] for m0, R_, r in ((CF - 4, 77, 17.0), (CB - 30, 77, 17.0), (CB - 14, 86, 15.0))], PH); cut(o, c)
    L = [smooth(bevel(o, .6, 1, 30), 14)]
    for i in range(6):                                                                             # 뒤쪽 톱니와 앞쪽 작은 구멍
        b = i * pi / 3 + pi / 6; L.append(weighted(lathe('dot', [(CB - .5, 3.4), (CB + .5, 3.4), (CB + .9, 3.0), (CB + .9, 0)], ST, at=(0, 27 * sin(b), CZ - 27 * cos(b)), seg=18)))
    L.append(weighted(lathe('hubf', [(CF - .8, 9), (CF - .8, 19.4), (CF, 20.4), (CF + 1, 20.4)], PH, at=(0, 0, CZ), seg=48))); L.append(weighted(lathe('hubr', [(CB - 1, 15), (CB + 1.4, 15), (CB + 2.0, 14.4), (CB + 2.0, 9)], ST, at=(0, 0, CZ), seg=40))); return L


def crane():
    """통을 붙들고 왼쪽 아래 축으로 젖혀지는 팔"""
    P = [(KY - 8, KZ + 2, 7), (KY - 5, KZ - 8.4, 6), (KY + 8, KZ - 7, 7), (33.0, -24, 14), (35.0, 2, 24), (30.0, 28, 20), (13, CZ + 13, 12), (-13, CZ + 13, 12), (-13, CZ - 12, 12), (6, CZ - 14, 8), (18.6, 20.5, 14), (25.6, 2, 22), (23.6, -15, 16)]
    a = loft('arm', [[(-m0, y, z) for y, z in fillet(P, 6)] for m0 in (306.2, 309.0)], PH); L = [fin(a, .5)]; L.append(weighted(lathe('axle', [(306.4, 0), (306.4, 8.4), (CB + 3.0, 8.4), (CB + 3.6, 7.6), (CB + 3.6, 0)], ST, at=(0, 0, CZ), seg=28))); L.append(weighted(lathe('kpin', [(292.4, 0), (292.4, 4.6), (293, 5.2), (309.4, 5.2), (309.4, 0)], ST, at=(0, KY, KZ), seg=22))); return L


def selector():
    """양쪽 안전 손잡이. 앞을 가리키면 발사"""
    L = []
    for e in (-1, 1): L.append(pin(514, -6, e * 14.4, e * 18.4, 6.0, PH, 26, .6)); L.append(fin(side('lev', [(519, -2.4, 3.4), (519, -9.6, 3.4), (497, -8.8, 2.4), (495.6, -6, 2), (497, -3.2, 2.4)], PH, e, 15.8, 19.2), .7, 2))
    return L


def trigger():
    P = [(479, -26), (478.4, -38, 7), (476.0, -47, 10), (475.4, -51, 5), (473.6, -57.6, 1), (469.8, -58.8, .9), (468.8, -57.4, .9), (471.0, -51, 6), (470.8, -45, 8), (469.6, -38, 7), (466, -32, 4), (465, -26)]; return [fin(prism('trig', P, PH, -4.4, 4.4, 5), .9, 2, 40)]


def rounds():
    """40mm 유탄 한 발. 바닥이 x=0 이고 앞으로 뻗는다"""
    R = RZ(180); c = lathe('case', [(0, 0), (0, 7), (.8, 8), (.8, 13), (0, 14), (0, 21.0), (.6, 21.8), (2.4, 21.8), (3.0, 20.8), (4.4, 20.6), (45.4, 20.3), (46.2, 19.8), (46.2, 0)], AL, seg=44, R=R); b = lathe('body', [(46, 0), (46, 19.0), (47, 19.5), (52, 19.5), (52.6, 19.9), (57.0, 19.9), (57.6, 19.4), (66, 19.2)], 'olive', seg=44, R=R); n = lathe('nose', [(66, 0), (66, 18.6), (67, 19.0), (72, 18.6), (80, 16.4), (87, 13.0), (93, 8.4), (96.4, 5.6), (97.0, 5.0), (99, 4.6), (99, 0)], 'yellow', seg=44, R=R); return [weighted(c), weighted(b), weighted(n)]


# ── 앞쪽 ──
def front(a):
    """총열과 네 면 레일. a 는 총구 자리"""
    b = lathe('barrel', [(a, 20.3), (a, 23.4), (a + 1.0, 24.4), (a + 9, 24.4), (a + 10, 23.6), (270, 23.6), (270.6, 25.2), (304, 25.2), (304, 20.3), (a, 20.3)], PH, seg=72)
    for i in range(6): g = bar('c', [(19.0, -2.2), (20.9, -2.2), (20.9, 2.2), (19.0, 2.2)], PH, a + 3, 310); g.data.transform(Matrix.Rotation(i * pi / 3, 4, 'X')); cut(b, g)
    L = [weighted(b)]; m0, m1 = max(a + 26, 118), 279.0; o = bar('sleeve', mirror([(-12, -29.0, 2), (-29.0, -12, 2), (-29.0, 12, 2), (-12, 27.6, 3)]), AN, m0, m1); cut(o, lathe('c', [(0, 23.9), (300, 23.9)], AN, seg=56))
    for e in (-1, 1):
        for i in range(4): c = slot(m0 + 14 + 34 * i, m0 + 38 + 34 * i, 0, 4.4, 20, 34, m=AN, k=5); c.data.transform(Matrix.Rotation(radians(-45 if e > 0 else -135), 4, 'X')); cut(o, c)
    L.append(fin(o, .5)); n = int((m1 - m0 - 5) / 10.007) + 1
    for t in (180, 90, -90): L.append(fin(picatinny('r', m0 + .4, n, 36.0, AN, t, base=1.2), .3, 1, 30))
    for m2 in (m0 + 8, m1 - 8): L.append(fin(box('clamp', m2 - 5, m2 + 5, -8, 8, 25.6, 32.0, AN), 1.2, 2)); L.append(pin(m2, 29.2, -9.6, 9.6, 2.4, ST, 16))
    return dict(main=L)


# ── 개머리판 ──
def tubeset():
    zc = ZS; L = [fin(lathe('eplate', [(551, 0), (551, 20.0), (555, 20.0), (555, 0)], PH, at=(0, 0, zc), seg=48), .6, 2)]; n = lathe('nut', [(555, 12), (555, 17.6), (562, 17.6), (562, 12)], PH, at=(0, 0, zc), seg=40)
    for i in range(6): c = box('c', 557.6, 564, -2.2, 2.2, 16, 22, PH); c.data.transform(Matrix.Translation((0, 0, zc)) @ Matrix.Rotation(i * pi / 3 + .3, 4, 'X')); cut(n, c)
    L.append(fin(n, .4)); return L


def stocktele():
    zc = ZS; D = -50.0; L = tubeset(); tb = lathe('tube', [(560, 14.6), (788, 14.6), (790, 12.6), (790, 0)], AN, at=(0, 0, zc), seg=44); join(tb, bar('key', [(-4.6, zc - 12), (-4.6, zc - 18.4, 1), (4.6, zc - 18.4, 1), (4.6, zc - 12)], AN, 564, 786)); [cut(tb, lathe('c', [(-22, 3.1), (-15.6, 3.1)], AN, at=(-(580 + 19 * i), 0, zc), axis='z', seg=14)) for i in range(6)]; L.append(fin(tb, .5))
    o = bar('body', [(-9, zc + 21.6, 5), (-17.8, zc + 13, 8), (-18.8, zc - 5, 8), (-13.0, zc - 20.6, 6), (13.0, zc - 20.6, 6), (18.8, zc - 5, 8), (17.8, zc + 13, 8), (9, zc + 21.6, 5)], PT, 688, 801, 5); d = zc + 11; T = lambda P: [(q[0] + D, q[1] + d, *q[2:]) for q in P]
    cut(o, prism('c', T([(730, 40), (730, 12), (741, 9.0), (752, 12, 4), (756, 40)]), PT, -40, 40)); web = prism('web', T([(748, -24), (748, -31.6, 3), (786, -39.0, 14), (812, -62.0, 20), (834, -98.0, 10), (851, -104.6), (851, -24)]), PT, -12.6, 12.6, 8); cut(web, prism('c', T([(796, -35.6, 4), (840, -35.6, 5), (840, -86.0, 7), (822, -59.0, 14)]), PT, -40, 40, 6)); join(o, web); cut(o, lathe('c', [(640, 14.8), (792, 14.8)], PT, at=(0, 0, zc), seg=44)); cut(o, box('c', 640, 788, -5.2, 5.2, zc - 19.2, zc, PT))
    for e in (-1, 1): cut(o, slot(716, 782, zc - 1.0, 4.4, e * 19.6, e * 17.0, 3.4, PT))
    L.append(fin(o, 1.2, 2, 30)); L += pad(800.6, zc + 23, zc - 96); lv = prism('rel', T([(752, -32.4), (754, -37.6, 3), (782, -43.4, 5), (789, -40.4, 2), (784, -35.0, 3), (770, -32.0)]), PO, -6.4, 6.4); L.append(fin(lv, 1.1, 2)); L.append(pin(714, zc - 22.8, -9.4, 9.4, 2.4, ST)); return L


def pad(m0, zt, zb):
    def ov(m, w, d, k=36): c, h = (zt + zb) / 2, (zt - zb) / 2 - d; return [(-m, w * np.sign(sin(t)) * abs(sin(t)) ** (2 / 3.6), c + h * np.sign(cos(t)) * abs(cos(t)) ** (2 / 3.6)) for t in [2 * pi * i / k for i in range(k)]]
    o = loft('pad', [ov(m0, 17.0, 1.0), ov(m0 + .6, 17.8, .2), ov(m0 + 8.8, 17.8, .2), ov(m0 + 10.6, 17.0, 1.0), ov(m0 + 11.6, 15.2, 2.6)], RU); n = int((zt - zb - 18) / 9.2)
    for i in range(n): cut(o, box('c', m0 + 10.6, m0 + 16, -11.8, 11.8, zb + 9 + 9.2 * i, zb + 11.4 + 9.2 * i, RU))
    return [fin(o, .4, 1, 40)]


def stockfixed():
    """고정형: 속이 찬 합성수지"""
    zc = ZS; L = tubeset(); R_ = []
    for m, w, t, b, r in ((561, 18.4, 19.4, -19.4, 17), (562, 19.0, 20.0, -20.0, 17), (590, 19.0, 20.6, -22, 15), (630, 19.0, 21.4, -32, 13), (680, 19.4, 22.2, -52, 11), (740, 20.0, 22.8, -76, 10), (790, 20.0, 23.0, -96, 9), (800.6, 20.0, 23.0, -98, 9)): R_.append([(-m, y, zc + z) for y, z in fillet([(-w, t, r), (w, t, r), (w - 1.6, b, 8), (-w + 1.6, b, 8)], 6)])
    o = loft('fix', R_, PT)
    for e in (-1, 1): cut(o, side('c', [(640, zc - 2, 5), (784, zc - 2, 5), (784, zc - 80, 7), (742, zc - 62, 12), (690, zc - 40, 12), (640, zc - 24, 6)], PT, e, 17.4, 40))
    cut(o, prism('c', [(748, zc - 18, 5), (774, zc - 18, 5), (774, zc - 64, 5), (748, zc - 54, 6)], PT, -40, 40)); L.append(fin(o, .8, 2, 34)); return L + pad(800.8, zc + 23.4, zc - 98.6)


def build():
    G = {}; G['body'] = dict(main=frame() + rear() + grip(), cyl=(cylinder(), (0, 0, CZ)), crane=(crane(), (0, KY, KZ)), trigger=(trigger(), (-468, 0, -22)), selector=(selector(), (-514, 0, -6)), rounds=rounds())
    G['front/std'] = front(0); G['front/short'] = front(97); G['stock/tele'] = dict(main=stocktele()); G['stock/fixed'] = dict(main=stockfixed()); return G
