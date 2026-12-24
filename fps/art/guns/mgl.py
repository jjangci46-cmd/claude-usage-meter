"""회전식 6연발 40mm 유탄발사기 (게임용 겉모습만). m 은 기본 총열의 맨 끝에서 뒤로 잰 mm, 총열 축이 z=0.
생김새는 공개된 사진(앞 오른쪽에서 비스듬히)을 따랐다: 통은 총열 아래에 매달려 맨 위 칸이 총열과 맞고, 앞은 둥근 판이 다 덮는다"""
from kit import *
RX, RY, RZ = (lambda d: Matrix.Rotation(radians(d), 3, 'X')), (lambda d: Matrix.Rotation(radians(d), 3, 'Y')), (lambda d: Matrix.Rotation(radians(d), 3, 'Z'))
NAME = '6연발 유탄발사기'; DEFAULT = dict(front='std', stock='tele')
PH, BL, ST, PO, PT, AN, RU, AL, OD, TX = 'phos', 'blued', 'steel', 'poly', 'polytex', 'anod', 'rubber', 'magal', 'od', 'tantex'
CZ, PR, CR, CF, CB = -45.0, 45.0, 69.0, 310.0, 446.0                                               # 통 축 높이, 칸 중심까지 거리, 통 반지름, 통 앞끝과 뒤끝
KY, KZ = 46.0, 13.0                                                                                # 통을 왼쪽 밖으로 젖히는 경첩 축 (y, z)
ZT, ZS, ZH = 58.0, -4.0, 40.0                                                                      # 윗레일 높이, 개머리판 관 높이, 앞 덮개 레일 겉면
SOCKETS = {'optic': (396, 0, ZT), 'optic0': (340, 0, ZT), 'optic1': (448, 0, ZT), 'irons': (440, 0, ZT + 36), 'eject': (CB, 0, 0), 'grip': (535, 0, -84), 'gripend': (561, 0, -145), 'trigger': (496, 0, -70), 'maggrab': (378, 62, CZ), 'butt': (812, 0, -34)}
for _k, _m in (('std', 0), ('short', 97)): SOCKETS.update({f'front/{_k}:muzzle': (_m, 0, 0), f'front/{_k}:under': (206, 0, -ZH), f'front/{_k}:right': (206, -ZH, 0), f'front/{_k}:left': (206, ZH, 0), f'front/{_k}:top': (206, 0, ZH), f'front/{_k}:hold': (206, 0, -ZH)})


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
    """앞을 다 덮는 둥근 판, 총열을 무는 앞덩이, 통 위를 지나는 굵은 관, 뒤판"""
    d = lathe('disc', [(305.8, 0), (305.8, 70), (299.6, 70), (297.4, 68.6), (296.0, 65.4), (294.6, 40), (294.0, 14), (294.0, 0)], OD, at=(0, 0, CZ), seg=112); cut(d, lathe('c', [(280, 21.4), (320, 21.4)], OD, seg=48))
    for a, r0, r1 in ((180, 12, 66.5), (62, 14, 60), (-62, 14, 60)):                                # 판을 버티는 살
        q = loft('rib', [[(-(m0 + (0 if r < 60 else 1.6)), w * u, r) for u in (-1, 1)] + [(-298, (w + 1.4) * u, r) for u in (1, -1)] for r, w, m0 in ((r0, 4.0, 289.6), (r1 - 9, 2.6, 292.6), (r1, 1.6, 295.0))], OD); q.data.transform(Matrix.Translation((0, 0, CZ)) @ Matrix.Rotation(radians(-a), 4, 'X')); join(d, q)
    L = [fin(d, .8, 2, 27)]; b = bar('block', mirror([(-26.0, -19, 10), (-28.4, 0, 14), (-25.0, 17, 9), (-17.0, 28, 5), (-17.0, 51.4, 3)]), OD, 281, 307, 6); cut(b, lathe('c', [(270, 21.4), (320, 21.4)], OD, seg=48)); L.append(fin(b, 1.2, 2, 27)); L.append(weighted(lathe('sock', [(272, 21.4), (272, 27.0), (273, 28.0), (283, 28.0), (283, 21.4), (272, 21.4)], OD, seg=56)))
    for e in (-1, 1): L.append(pin(294, 36, e * 16, e * 19.6, 5.0, ST, 24, 1.2))
    L.append(weighted(lathe('strap', [(300, 9), (300, 11.0), (338, 11.0), (338.6, 11.8), (344.4, 11.8), (345, 11.0), (452, 11.0), (452, 9)], OD, at=(0, 0, 37.6), seg=40))); L.append(fin(bar('seat', mirror([(-7.8, 44, 1), (-7.8, 50.4)]), AN, 318, 466), .4)); L.append(fin(picatinny('urail', 317, 15, ZT, AN, 0, base=1.6), .3, 1, 30))
    # 가운데 축 머리와 잠금 갈고리
    L.append(weighted(lathe('axis', [(278.6, 0), (278.6, 6.4), (279.6, 7.6), (289, 7.6), (289.6, 10.8), (295, 11.4)], OD, at=(0, 0, CZ), seg=36)))
    for y, z, r in ((-17, CZ + 9, 6.4), (15, CZ + 13, 5.6)): L.append(weighted(move(lathe('hook', [(279.4, 0), (279.4, r - 1), (280.4, r), (296, r)], OD, seg=28), y=y, z=z))); L.append(fin(box('hk', 280.6, 296, y - r * .75, y + r * .75, z - r - 9, z - r * .3, OD), 1.6, 2))
    r = bar('rplate', [(66.0 * sin(t), CZ + 66.0 * cos(t)) for t in [2 * pi * i / 72 for i in range(72)]], OD, 450.6, 462); join(r, bar('rtop', mirror([(-20, 0, 1), (-20, 26, 8), (-15, 49.4, 5)]), OD, 450.6, 466, 5)); L.append(fin(r, 1.2, 2, 27)); L.append(weighted(lathe('rim', [(448.6, 64.0), (448.6, 69.6), (449.6, 70.8), (456.6, 70.8), (457.6, 69.6), (457.6, 64.0), (448.6, 64.0)], RU, at=(0, 0, CZ), seg=96)))
    # 왼쪽 위의 경첩 막대. 통이 이 막대를 축으로 열린다
    L.append(weighted(lathe('hinge', [(288, 0), (288, 3.2), (288.8, 4.0), (460.6, 4.0), (461.4, 3.2), (461.4, 0)], ST, at=(0, KY, KZ), seg=22)))
    for m0, m1 in ((291, 304.6), (451.4, 459)):
        k = loft('knk', [[(-m, y, z) for y, z in fillet([(20, 14, 2), (20, -12, 2), (KY + 1, KZ - 8.6, 7), (KY + 8.4, KZ - 1, 7), (KY + 3, KZ + 8.0, 6)], 6)] for m in (m0, m1)], OD); L.append(fin(k, .9, 2, 30))
    for y, z in ((30, CZ + 36), (-30, CZ + 36), (44, CZ - 14), (-44, CZ - 14)): L.append(weighted(move(lathe('bolt', [(461, 4.6), (463.8, 4.6), (464.4, 4.0), (464.4, 0)], ST, seg=6), y=y, z=z)))
    return L


def rear():
    """뒤 덩이: 뒤판에서 개머리판 관으로 줄어들고 아래에 방아쇠 뭉치가 붙는다"""
    def ov(m0, w, zt, zb, n, k=44):
        c, h = (zt + zb) / 2, (zt - zb) / 2; return [(-m0, w * np.sign(sin(t)) * abs(sin(t)) ** (2 / n), c + h * np.sign(cos(t)) * abs(cos(t)) ** (2 / n)) for t in [2 * pi * i / k for i in range(k)]]
    o = loft('hub', [ov(m0, w, zt, zb, n) for m0, w, zt, zb, n in ((460, 32, 28, -74, 3.2), (466, 31.4, 27.4, -73, 3.2), (482, 27, 24, -58, 3.0), (502, 22.6, 19.6, -38, 2.7), (524, 20.4, 17, -27, 2.4), (546, 20.0, 16, -24, 2.1), (552, 19.4, 15.4, -23.4, 2.05))], OD); L = [fin(o, .8, 2, 40)]
    t = prism('tgrp', [(461, -30), (461, -60, 2), (486, -63, 4), (556, -63, 5), (566, -53, 8), (566, -34, 10), (546, -10, 8), (500, -6)], PT, -15.0, 15.0, 6); L.append(fin(t, 1.6, 3, 30))
    C = [(463, -56), (462, -92.0, 13), (513, -94.0, 13), (521, -62)]; I = [(519, -62), (511.6, -91.6, 11), (464.4, -89.6, 11), (465.4, -56)]; L.append(fin(prism('guard', C + I, PT, -7.4, 7.4, 6), .9, 2, 40))
    for e in (-1, 1): L += [pin(494, -48, e * 14, e * 16.0, 2.3, PH), pin(526, -26, e * 14, e * 16.0, 2.3, PH), pin(554, -48, e * 14, e * 16.0, 2.3, PH)]
    lk = prism('lock', [(455, 12, 3), (476, 12, 3), (480, 3, 3), (472, -9, 4), (455, -9, 3)], ST, 33.0, 40.0); L.append(fin(lk, 1.0, 2)); L.append(torus('qd', 7.0, 1.8, (-536, 23.4, -6), PH, RX(90) @ RZ(0), 28)); return L


GF = [(515.0, -61), (516.0, -69), (519.6, -76), (524.2, -85), (529.2, -96), (532.6, -103.5), (535.0, -107), (539.4, -116), (544.8, -128), (550.0, -139), (554.0, -148), (555.8, -153)]
GB = [(565.0, -61), (561.0, -68), (559.6, -75), (562.6, -86), (568.0, -98), (572.0, -106), (574.2, -110), (579.0, -120), (584.6, -132), (590.0, -143), (594.6, -152), (596.4, -156.6)]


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
    """여섯 칸 통. 칸마다 겉이 둥글게 불룩하다"""
    def out(t, d=0):
        a = (t + pi / 6) % (pi / 3) - pi / 6; q = 24.6 ** 2 - (PR * sin(a)) ** 2; r = PR * cos(a) + max(0, q) ** .5; return (r ** 16 + 57.5 ** 16) ** (1 / 16) - d
    N_ = 144; ring = lambda m0, d: [(-m0, out(2 * pi * i / N_, d) * sin(2 * pi * i / N_), CZ + out(2 * pi * i / N_, d) * cos(2 * pi * i / N_)) for i in range(N_)]; o = loft('cyl', [ring(CF, 3.4), ring(CF + 1.0, 1.4), ring(CF + 3.4, 0), ring(CB - 13, 0), ring(CB - 11.6, 1.2), ring(CB - 8.0, 1.2), ring(CB - 6.6, 0), ring(CB - 1.2, 0), ring(CB, 1.2)], OD)
    for i in range(6): a = i * pi / 3; cut(o, lathe('c', [(CF - 5, 20.4), (CB - 2.0, 20.4), (CB - 2.0, 22.6), (CB + 5, 22.6)], OD, at=(0, PR * sin(a), CZ + PR * cos(a)), seg=48))
    cut(o, lathe('c', [(CF - 5, 8.8), (CB + 5, 8.8)], OD, at=(0, 0, CZ), seg=28)); L = [smooth(bevel(o, .6, 1, 32), 20)]
    for i in range(6): b = i * pi / 3 + pi / 6; L.append(weighted(lathe('dot', [(CB - .5, 3.4), (CB + .5, 3.4), (CB + .9, 3.0), (CB + .9, 0)], ST, at=(0, 27 * sin(b), CZ + 27 * cos(b)), seg=18)))
    L.append(weighted(lathe('hubr', [(CB - 1, 9), (CB - 1, 15), (CB + 1.4, 15), (CB + 2.0, 14.4), (CB + 2.0, 9), (CB - 1, 9)], ST, at=(0, 0, CZ), seg=40))); return L


def crane():
    """통을 붙들고 왼쪽 위 경첩 막대를 축으로 돌아 나가는 팔"""
    u = Vector((KY, KZ - CZ)); n = Vector((-u.y, u.x)).normalized(); P = [Vector((0, CZ)) - u.normalized() * 12 + n * 12, Vector((0, CZ)) - u.normalized() * 12 - n * 12, Vector((KY, KZ)) + u.normalized() * 7.4 - n * 7.4, Vector((KY, KZ)) + u.normalized() * 7.4 + n * 7.0]
    a = loft('arm', [[(-m0, y, z) for y, z in fillet([(*P[0], 11), (*P[1], 11), (*P[2], 7), (*P[3], 7)], 7)] for m0 in (306.4, 309.0)], PH); cut(a, lathe('c', [(300, 4.2), (315, 4.2)], PH, at=(0, KY, KZ), seg=24)); L = [fin(a, .5)]
    L.append(weighted(lathe('axle', [(306.6, 0), (306.6, 8.2), (CB + 3.0, 8.2), (CB + 3.6, 7.4), (CB + 3.6, 0)], ST, at=(0, 0, CZ), seg=28))); return L


def selector():
    """양쪽 안전 손잡이. 앞을 가리키면 발사"""
    L = []
    for e in (-1, 1): L.append(pin(540, -40, e * 14.4, e * 18.4, 6.0, PH, 26, .6)); L.append(fin(side('lev', [(545, -36.4, 3.4), (545, -43.6, 3.4), (523, -42.8, 2.4), (521.6, -40, 2), (523, -37.2, 2.4)], PH, e, 15.8, 19.2), .7, 2))
    return L


def trigger():
    P = [(505, -52), (504.4, -64, 7), (502.0, -73, 10), (501.4, -77, 5), (499.6, -83.6, 1), (495.8, -84.8, 0.9), (494.8, -83.4, 0.9), (497.0, -77, 6), (496.8, -71, 8), (495.6, -64, 7), (492, -58, 4), (491, -52)]; return [fin(prism('trig', P, PH, -4.4, 4.4, 5), .9, 2, 40)]


def rounds():
    """40mm 유탄 한 발. 바닥이 x=0 이고 앞으로 뻗는다"""
    R = RZ(180); c = lathe('case', [(0, 0), (0, 7), (.8, 8), (.8, 13), (0, 14), (0, 21.0), (.6, 21.8), (2.4, 21.8), (3.0, 20.8), (4.4, 20.6), (45.4, 20.3), (46.2, 19.8), (46.2, 0)], AL, seg=44, R=R); b = lathe('body', [(46, 0), (46, 19.0), (47, 19.5), (52, 19.5), (52.6, 19.9), (57.0, 19.9), (57.6, 19.4), (66, 19.2)], 'olive', seg=44, R=R); n = lathe('nose', [(66, 0), (66, 18.6), (67, 19.0), (72, 18.6), (80, 16.4), (87, 13.0), (93, 8.4), (96.4, 5.6), (97.0, 5.0), (99, 4.6), (99, 0)], 'yellow', seg=44, R=R); return [weighted(c), weighted(b), weighted(n)]


# ── 앞쪽 ──
def front(a):
    """검은 총열과 여덟모 덮개. 빗면에는 비스듬한 구멍, 네 면에는 검은 레일. a 는 총구 자리"""
    b = lathe('barrel', [(a, 20.3), (a, 23.8), (a + 1.0, 24.8), (a + 30, 24.8), (a + 30.6, 24.4), (a + 31.6, 24.4), (a + 32.2, 24.8), (290, 24.8), (290, 20.3), (a, 20.3)], AN, seg=72)
    for i in range(6): g = bar('c', [(19.0, -2.2), (20.9, -2.2), (20.9, 2.2), (19.0, 2.2)], AN, a + 3, 320); g.data.transform(Matrix.Rotation(i * pi / 3 + pi / 6, 4, 'X')); cut(b, g)
    L = [weighted(b)]; m0, m1 = max(a + 22, 122), 276.0; S_ = lambda d: mirror([(-12.6, -31.4 + d, 2), (-31.4 + d, -12.6, 2), (-31.4 + d, 12.6, 2), (-12.6, 31.4 - d, 2)]); o = bar('sleeve', S_(0), OD, m0, m1); cut(o, bar('c', mirror([(-11.6, -28.4, 1), (-28.4, -11.6, 1), (-28.4, 11.6, 1), (-11.6, 28.4, 1)]), OD, m0 - 5, m1 - 8)); cut(o, lathe('c', [(0, 25.0), (320, 25.0)], OD, seg=56)); W = (m1 - m0) / 9.0
    for e in (-1, 1):
        for q in (45, -45):                                                                        # 위아래 빗면의 비스듬한 구멍
            for i in range(8):
                c0 = m0 + W * (i + .75); h = 8.6; k = 3.6; c = prism('c', [(c0 - 2.9 - k, h, 1.4), (c0 + 2.9 - k, h, 1.4), (c0 + 2.9 + k, -h, 1.4), (c0 - 2.9 + k, -h, 1.4)] if q == 45 or i < 3 else [(c0 - 5.4, 3.0, 2.8), (c0 + 5.4, 3.0, 2.8), (c0 + 5.4, -3.0, 2.8), (c0 - 5.4, -3.0, 2.8)], OD, 22, 44, 4)
                if q < 0 and i >= 3 and i % 2: bpy.data.objects.remove(c, do_unlink=True); continue
                c.data.transform(Matrix.Rotation(radians(q if e > 0 else 180 - q), 4, 'X')); cut(o, c)
    L.append(fin(o, .5)); n = int((m1 - m0 - 6) / 10.007) + 1
    for t in (0, 180, 90, -90): L.append(fin(picatinny('r', m0 + 1.4, n, ZH, AN, t, base=2.8), .3, 1, 30))
    for e in (-1, 1): L += [pin(m0 + 1.4 + 7.4 + 10.007 * i, 0, e * 34, e * 37.8, 2.7, ST, 16) for i in (1, 5, n - 6, n - 2)]
    return dict(main=L)


# ── 개머리판 ──
def tubeset():
    zc = ZS; L = [fin(lathe('eplate', [(551, 0), (551, 20.0), (555, 20.0), (555, 0)], PH, at=(0, 0, zc), seg=48), .6, 2)]; n = lathe('nut', [(555, 12), (555, 17.6), (562, 17.6), (562, 12)], PH, at=(0, 0, zc), seg=40)
    for i in range(6): c = box('c', 557.6, 564, -2.2, 2.2, 16, 22, PH); c.data.transform(Matrix.Translation((0, 0, zc)) @ Matrix.Rotation(i * pi / 3 + .3, 4, 'X')); cut(n, c)
    L.append(fin(n, .4)); return L


def stocktele():
    zc = ZS; D = -50.0; L = tubeset(); tb = lathe('tube', [(560, 14.6), (788, 14.6), (790, 12.6), (790, 0)], AN, at=(0, 0, zc), seg=44); join(tb, bar('key', [(-4.6, zc - 12), (-4.6, zc - 18.4, 1), (4.6, zc - 18.4, 1), (4.6, zc - 12)], AN, 564, 786)); [cut(tb, lathe('c', [(-22, 3.1), (-15.6, 3.1)], AN, at=(-(580 + 19 * i), 0, zc), axis='z', seg=14)) for i in range(6)]; L.append(fin(tb, .5))
    o = bar('body', [(-9, zc + 21.6, 5), (-17.8, zc + 13, 8), (-18.8, zc - 5, 8), (-13.0, zc - 20.6, 6), (13.0, zc - 20.6, 6), (18.8, zc - 5, 8), (17.8, zc + 13, 8), (9, zc + 21.6, 5)], TX, 688, 801, 5); d = zc + 11; T = lambda P: [(q[0] + D, q[1] + d, *q[2:]) for q in P]
    cut(o, prism('c', T([(730, 40), (730, 12), (741, 9.0), (752, 12, 4), (756, 40)]), TX, -40, 40)); web = prism('web', T([(748, -24), (748, -31.6, 3), (786, -39.0, 14), (812, -62.0, 20), (834, -98.0, 10), (851, -104.6), (851, -24)]), TX, -12.6, 12.6, 8); cut(web, prism('c', T([(796, -35.6, 4), (840, -35.6, 5), (840, -86.0, 7), (822, -59.0, 14)]), TX, -40, 40, 6)); join(o, web); cut(o, lathe('c', [(640, 14.8), (792, 14.8)], TX, at=(0, 0, zc), seg=44)); cut(o, box('c', 640, 788, -5.2, 5.2, zc - 19.2, zc, TX))
    for e in (-1, 1): cut(o, slot(716, 782, zc - 1.0, 4.4, e * 19.6, e * 17.0, 3.4, TX))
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
    G = {}; G['body'] = dict(main=frame() + rear() + grip(), cyl=(cylinder(), (0, 0, CZ)), crane=(crane(), (0, KY, KZ)), trigger=(trigger(), (-494, 0, -48)), selector=(selector(), (-540, 0, -40)), rounds=rounds())
    G['front/std'] = front(0); G['front/short'] = front(97); G['stock/tele'] = dict(main=stocktele()); G['stock/fixed'] = dict(main=stockfixed()); return G
