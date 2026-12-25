"""50구경 반자동 대물 저격총 (게임용 겉모습만). m 은 총구 제동기 앞끝에서 뒤로 잰 mm, 전체 1448.
치수는 비스듬한 사진 둘(왼쪽 위 뒤, 오른쪽 뒤)에 카메라를 맞추고(윗레일 홈 간격 10.007mm 기준) 옆면을 펴서 쟀다. 규격은 SPEC.md"""
from kit import *
from scar import fin, fine, side, move, mirror, pin, screw, cap
from mp5 import rings
from scipy.interpolate import PchipInterpolator as PC
from p90 import thru
NAME = '대물 저격총'; DEFAULT = dict(front='std', stock='std', mag='10', iron='std')
PH, AN, ST, SS, PO, CH, RU, BR, BL = 'phos', 'anod', 'steel', 'stainless', 'poly', 'checker', 'rubber', 'brass', 'anod'
ZT, ZU, ZM, ZL, W, WT = 36.0, 22.0, -11.2, -28.0, 23.4, 16.5                                         # 윗레일, 윗몸통 위, 위아래 판의 금, 아랫몸통 밑, 반너비, 윗면 반너비
MF, MR, EYE, MI, MS = 503.0, 1415.0, 73.0, 1130.0, 528.0                                              # 몸통 앞뒤, 가늠선 높이, 뒤와 앞 가늠자의 축
MB, ZB = 632.0, -41.0                                                                                # 양각대 다리의 축
SOCKETS = {'optic': (1000, 0, ZT), 'optic0': (900, 0, ZT), 'optic1': (1060, 0, ZT), 'irons': (MI, 0, EYE), 'eject': (985, -24, 4), 'grip': (1113, 0, -66), 'gripend': (1151, 0, -141), 'trigger': (1073, 0, -74), 'maggrab': (962, 0, -122), 'butt': (1448, 0, -30)}
for _k, _m in (('std', 0), ('short', 229)): SOCKETS.update({f'front/{_k}:muzzle': (_m, 0, 0), f'front/{_k}:hold': (780, 0, ZL), f'front/{_k}:right': (536, -31.4, -2), f'front/{_k}:left': (536, 31.4, -2)})
RY = lambda d: Matrix.Rotation(radians(d), 3, 'Y')


# ── 몸통 ──
def usec(d=0): return mirror([(-W + d, ZM), (-W + d, 0, 12), (-WT + d * .8, ZU - d, 3.2 if not d else 1)])
def lsec(d=0): r = 19 - d; return mirror([(-21.6 + d, -4), (-21.6 + d, -9)] + [(-2.6 - r * cos(t), -9 - r * sin(t)) for t in np.linspace(.12, pi / 2, 10)])
def deck(n, P, m, z0, z1, seg=6):
    """위에서 본 모양 (m, y[, r]) 을 z0..z1 로 세운다"""
    Q = fillet(P, seg); k = len(Q); v = [(-a, b, z0) for a, b in Q] + [(-a, b, z1) for a, b in Q]; return obj(n, v, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], m)
def rod(n, P, r, m, k=14):
    """점들을 잇는 둥근 막대. P 는 (m, y, z)"""
    V = [Vector((-a, b, c)) for a, b, c in P]; R_ = []; u = None
    for i, p in enumerate(V):
        t = ((V[min(i + 1, len(V) - 1)] - p).normalized() + (p - V[max(i - 1, 0)]).normalized()).normalized(); u = (u - t * u.dot(t)).normalized() if u else t.orthogonal().normalized(); w = t.cross(u); R_.append([tuple(p + (u * cos(2 * pi * j / k) + w * sin(2 * pi * j / k)) * r) for j in range(k)])
    return weighted(loft(n, R_, m))
def bend(P, n=5):
    """꺾인 길을 부드럽게"""
    V = [Vector(p) for p in P]; O = [V[0]]
    for a, b, c in zip(V, V[1:], V[2:]): p, q = b.lerp(a, min(.45, 16 / (a - b).length)), b.lerp(c, min(.45, 16 / (c - b).length)); O += [p.lerp(b, t).lerp(b.lerp(q, t), t) for t in np.linspace(0, 1, n)]
    return [tuple(p) for p in O + [V[-1]]]


def upper():
    """윗몸통: 위가 좁은 철판 상자. 앞쪽 옆면에 둥근 구멍 여덟, 오른쪽에 뒤로 갈수록 낮아지는 긴 배출구"""
    o = bar('upper', usec(), PH, MF, MR, 6); cut(o, bar('c', usec(2.6)[:3] + usec(2.6)[3:], PH, MF - 5, 862)); cut(o, bar('c', mirror([(-20.6, -20), (-20.6, 0, 8), (-15.4, 17.4, 3)]), PH, 861, 1240))
    for i in range(8): cut(o, cap(546.4 + 29.2 * i, 565.6 + 29.2 * i, 12.4, 6.4, -40, 40, m=PH, k=8))
    cut(o, prism('c', [(1119.6, 4.8, 1.5), (1063, 4.8, 7), (1031, 15.6, 8), (870, 15.6, 2), (867.6, -9.2, 1.5), (1119.6, -9.2, 1.5)], PH, -40, -8, 6)); L = [fine(o, .5, 28)]
    lp = prism('lip', [(1119, 5.6), (1064, 5.6, 7), (1031.4, 16.4, 8), (872, 16.4), (872, 17.8), (1031.8, 17.8, 8), (1064.4, 7.0, 7), (1119, 7.0)], PH, -21.2, -14.0); L.append(weighted(lp))
    b = bar('bulk', [(y * .9, z * .9) for y, z in fillet(usec(), 4)], PH, MF + 5, MF + 12); cut(b, lathe('c', [(490, 15.4), (530, 15.4)], PH, seg=48)); L.append(fin(b, .4))
    for i in range(5): L.append(weighted(lathe('coil', [(1088 + 6.6 * i + 1.1 * cos(t), 10.4 + 1.1 * sin(t)) for t in np.linspace(0, 2 * pi, 9)], ST, at=(0, -8.4, -1.6), seg=36)))        # 배출구 뒤쪽으로 보이는 용수철
    for e in (-1, 1): L.append(pin(1407.4, -3.6, e * 20, e * 24.6, 3.5, SS, 24, .5)); L.append(screw(520.4, -4.4, e, W - .4, 3.3, 1.0, PH, 1.7))
    L.append(rod('loop', bend([(1399.4, -18.0, 18.4), (1399.4, -23.4, 19.6), (1375.4, -26.8, 6.4), (1375.4, -21.8, 5.2)]), 1.75, PH)); return L


def lower():
    """아랫몸통: 밑이 둥근 U 자 철판. 앞쪽에 작은 구멍 줄"""
    o = bar('lower', lsec(), PH, MF + 3, MR); cut(o, bar('c', [(y, z + (3 if z > -5 else 0)) for y, z in lsec(2.4)], PH, MF - 5, 862))
    for i in range(8): cut(o, cap(547.4 + 29.2 * i, 564.6 + 29.2 * i, -17.4, 2.9, -40, 40, m=PH, k=6))
    cut(o, box('c', 893, 1027, -17, 17, -60, 6, PH)); L = [fine(o, .5, 28)]
    L.append(fin(prism('lug', [(816, -24), (816, -35.4, 2.5), (822, -38.4, 3), (845, -38.4, 5), (851, -32, 3), (851, -24)], PH, -8, 8), .7, 2)); L += [pin(823.4, -33.0, e * 7, e * 9.4, 2.9, SS, 20) for e in (-1, 1)]; return L


def topside():
    """몸통 위에 길게 이어진 레일과 받침"""
    r = picatinny('urail', 584.5, 54, ZT, PH, 0, base=.6); fin(r, .35, 1, 30); b = bar('riser', mirror([(-9.4, ZU - 1), (-9.4, ZT - 6.0, .6), (-7.9, ZT - 5.8)]), PH, 584.5, 1119.6); L = [r, fin(b, .5)]
    for i in range(9): m0 = 599.4 + 62.6 * i; L += [pin(m0, 26.2, e * 9.0, e * 10.1, 2.3, PH, 16, .4) for e in (-1, 1)]
    return L


def well():
    """탄창집 옆판: 밑변이 앞으로 갈수록 올라가고 안으로 살짝 접혔다"""
    P = [(1050.4, -14.6, 3), (1045.4, -85.6, 1.5), (1029.6, -84.6, 1), (869.6, -50.4, 2), (857.0, -27.2, 1.5), (855.2, -14.6, 3)]; o = prism('well', P, PH, -23.8, 23.8, 4); cut(o, prism('c', [(1030.4, 0), (1030.4, -120), (888.8, -120), (888.8, 0)], PH, -21.4, 21.4))
    L = [fine(o, .9, 30)]
    for e in (-1, 1):                                                                              # 밑변의 접힌 턱과 위쪽의 도드라진 띠
        l = loft('hem', [[(-m, e * y, z + d) for y, d in ((21.6, 5.4), (23.9, 5.4), (24.9, 4.4), (22.6, -.8), (21.2, -.6))] for m, z in ((1045.6, -85.4), (1030.0, -84.4), (870.0, -50.2))], PH); L.append(fin(l, .3, 1, 34)); L.append(fin(prism('band', [(1049.6, -12.6, 1.5), (1049.0, -18.8, 1.5), (857.4, -18.8, 1.5), (855.4, -12.6, 1.5)], PH, e * 20, e * 24.7), .6)); L += [pin(m, -30.0, e * 23, e * 24.5, 2.1, PH, 16, .4) for m in (1038, 902)]
    return L


def frame():
    """방아쇠틀과 방아쇠울"""
    o = prism('frame', [(1051, -24), (1051, -58, 1), (1139.4, -58, 3), (1170, -28, 2), (1170, -24)], PH, -12.8, 12.8); cut(o, prism('c', [(1112.4, -38.6, 1.4), (1112.0, -44.2, 1.4), (1100.0, -42.6, 2)], PH, -40, 40)); cut(o, box('c', 1064, 1086, -4.6, 4.6, -70, -36, PH)); L = [fin(o, .8, 2, 30)]
    p = prism('post', [(1053, -54), (1053, -80, 2), (1060.4, -82.4, 1), (1064.4, -79, 1), (1062.6, -54)], PH, -6.4, 6.4); L.append(fin(p, .7, 2)); C = [(1106, -93.4), (1098, -93.8), (1091, -94.4), (1082, -96.8), (1072, -98.2), (1063, -96.0), (1057, -90.4), (1054.4, -81.4)]; C = thru(C, 4, False)
    g = loft('guard', [[(-(m + a * nx), y, z + a * nz_) for y, a in ((-5.6, -.9), (-4.6, -1.4), (4.6, -1.4), (5.6, -.9), (5.6, .9), (4.6, 1.4), (-4.6, 1.4), (-5.6, .9))] for m, z, nx, nz_ in ((m, z, *((lambda t: (-t.y, t.x))((Vector(C[min(i + 1, len(C) - 1)]) - Vector(C[max(i - 1, 0)])).normalized()))) for i, (m, z) in enumerate(C))], PH); L.append(weighted(g))
    for e in (-1, 1): L += [pin(1082.6, -46.6, e * 12, e * 13.6, 2.2, ST, 18), pin(1127.4, -34.4, e * 12, e * 13.6, 2.4, PH, 18), pin(1062.0, -34.4, e * 12, e * 13.6, 2.4, PH, 18)]
    return L


def grip():
    """AR 식 권총손잡이. 앞쪽 가운데에 턱, 밑은 뒤가 들렸다"""
    G_ = [((1100.6, -56), (1142.6, -56), 12.2, 3.4), ((1100.6, -60), (1142.6, -60), 12.7, 3.2), ((1100.8, -66), (1143.0, -66), 13.6, 3.0), ((1101.4, -78), (1147.2, -76.6), 14.2, 2.7), ((1104.6, -90), (1154.4, -88.4), 14.8, 2.6), ((1111.6, -99), (1160.4, -98.4), 15.0, 2.6), ((1113.6, -106.4), (1165.0, -106.4), 15.1, 2.6), ((1112.6, -109.8), (1166.6, -109.0), 15.1, 2.6), ((1114.0, -112.6), (1168.4, -111.6), 15.1, 2.6), ((1120.0, -115.2), (1170.6, -114.8), 15.1, 2.6), ((1127.0, -127.4), (1178.6, -125.4), 15.4, 2.6), ((1132.6, -138.6), (1185.2, -134.4), 15.6, 2.7), ((1133.0, -143.4), (1187.6, -137.2), 15.6, 2.8), ((1130.4, -148.4), (1186.8, -139.4), 15.4, 2.8), ((1132.0, -151.0), (1185.0, -141.0), 14.6, 2.8), ((1136, -151.4), (1180, -142.6), 12.4, 2.7)]
    G_ = [((a - 8, b - 3 * min(1, (-56 - b) / 12)), (c - 8, d - 3 * min(1, (-56 - d) / 12)), w, n) for (a, b), (c, d), w, n in G_]; return [weighted(rings('grip', G_, CH, 44))]


def bipod():
    """접이식 양각대: 몸통 밑의 멍에. 구멍 뚫린 철판 다리와 속다리, 발은 leg 에서 앞으로 접어 둔다"""
    y = prism('yoke', [(612, -22), (612, -30, 2), (621, -47.4, 6), (643, -47.4, 6), (652, -30, 2), (652, -22)], AN, -11.0, 11.0); L = [fin(y, 1.2, 2), pin(626, -26.8, -13.4, 13.4, 3.2, ST, 22)]
    for e in (-1, 1): L.append(weighted(lathe('ax', [(e * 9, 0), (e * 9, 6.2), (e * 21.0, 6.2), (e * 21.8, 5.4), (e * 21.8, 3.0), (e * 20.8, 2.6), (e * 20.8, 0)], ST, at=(-MB, 0, ZB), axis='y', seg=32)))
    return L
def leg(e):
    """다리 하나(e=1 왼쪽). 축을 중심으로 아래로 돌리면 선다"""
    L = []
    for e in (e,):
        c = e * 16.4; a = bar('leg', [(c - 7.4, 5.4, 1.5), (c + 7.4, 5.4, 1.5), (c + 7.4, -6.6), (c + 6.0, -6.6), (c + 6.0, 4.0), (c - 6.0, 4.0), (c - 6.0, -6.6), (c - 7.4, -6.6)], AN, MB - 206, MB + 9); [cut(a, prism('c', [(MB - 206 + d, -5), (MB - 197 + d, -12), (MB - 215 + d, -12)] if s else [(MB + 9, 6.6), (MB + 14, 6.6), (MB + 14, -8), (MB + 2, -8)], AN, -60, 60)) for s, d in ((0, 0),)]
        for i in range(9): cut(a, lathe('c', [(-60, 2.5), (60, 2.5)], AN, at=(-(MB - 194 + 19.6 * i), 0, -2.4), axis='y', seg=14))
        K = [fin(a, .5, 1, 34)]; s = lathe('shin', [(MB - 262, 0), (MB - 262, 4.6), (MB - 30, 4.6), (MB - 30, 0)], PH, at=(0, c, -1.6), seg=26)
        for i in range(5): cut(s, box('c', MB - 238 + 9 * i, MB - 234.4 + 9 * i, c - 9, c + 9, -9, -4.4, PH))
        K.append(fin(s, .4, 1)); K.append(weighted(lathe('collar', [(MB - 213, 6.0), (MB - 212, 7.0), (MB - 203, 7.0), (MB - 202, 6.0)], AN, at=(0, c, -1.2), seg=30)))
        f = loft('foot', [[(-(MB - 262 - d), c + h * sgn2(cos(t)), -1.6 + q * sgn2(sin(t))) for t in [2 * pi * j / 28 for j in range(28)]] for d, h, q in ((-6, 5.4, 5.4), (0, 7.2, 6.8), (6, 11.4, 10.4), (11, 12.6, 12.4), (13, 11.8, 11.6))], RU); K.append(fin(f, .5, 1, 40)); K.append(pin(MB - 199, 1.0, c + e * 6, c + e * 10.4, 3.6, ST, 20, .6))
        M = Matrix.Translation((-MB, 0, ZB)) @ Matrix.Rotation(radians(1.6), 4, 'Y') @ Matrix.Rotation(radians(e * 1.5), 4, 'Z') @ Matrix.Translation((MB, 0, 0)); [o.data.transform(M) for o in K]; L += K
    return L
def sgn2(v): return math.copysign(abs(v) ** .62, v)


def handle():
    """오른쪽으로 접은 운반 손잡이"""
    o = prism('clamp', [(722, 26, 1), (722, 41.0, 3), (727, 43.4, 3), (755, 43.4, 3), (760, 41.0, 3), (760, 26, 1)], AN, -13.8, 13.8); cut(o, bar('c', [(-10.9, 20), (10.9, 20), (10.9, ZT - 2.9), (8, ZT + .2), (-8, ZT + .2), (-10.9, ZT - 2.9)], AN, 700, 780)); L = [fin(o, .9, 2)]
    L.append(weighted(lathe('barrelh', [(718, 0), (718, 6.4), (719, 7.4), (763, 7.4), (764, 6.4), (764, 0)], AN, at=(0, -17.0, 35.4), seg=32))); L.append(weighted(lathe('pin', [(764, 0), (764, 3.8), (765.6, 3.4), (765.6, 0)], ST, at=(0, -17.0, 35.4), seg=24))); L.append(weighted(lathe('knob', [(13, 0), (13, 7.6), (14, 8.6), (21, 8.6), (22, 7.6), (22, 0)], AN, at=(-742, 0, 27.6), axis='y', seg=28)))
    L.append(rod('rod', bend([(740, -17.0, 35.4), (712, -17.0, 35.4), (706, -36.0, 20.0), (690, -38.0, 11.0), (668, -38.0, 10.0)], 7), 3.9, PH, 18)); R_ = []; P = [(0, 7), (.012, 9.6), (.03, 10.8)] + [(.03 + .94 * (i / 40), 11.4) for i in range(1, 40)] + [(.97, 10.8), (.988, 9.6), (1, 7)]
    for t, r in P: g = 2.6 * max(0, -cos(2 * pi * t * 4.0)) ** .8 if .05 < t < .95 else 0; R_.append([(-(694 - 112 * t), -38.0 + r * cos(a) + (g if cos(a) < 0 else 0) * abs(cos(a)), 10.0 + r * 1.08 * sin(a)) for a in [2 * pi * j / 32 for j in range(32)]])
    L.append(weighted(loft('hgrip', R_, PO))); return L


def bolt():
    """노리쇠뭉치 옆면과 밖으로 뻗은 장전 손잡이"""
    o = bar('carrier', [(-20.0, -8.6, 1), (-20.0, 1, 6), (-15.4, 13.6, 3), (12, 13.6), (12, -8.6)], PH, 879, 1084); cut(o, prism('c', [(895, 5.4, 1), (1040, 5.4, 1), (1040, 6.4, 1), (895, 6.4, 1)], ST, -30, -17)); L = [fin(o, .6, 2)]
    L.append(fin(box('ext', 868, 884, -20.6, -16.4, -8.4, 2, ST), .8)); a = prism('arm', [(866.4, -8.0, 2), (880.4, -8.0, 2), (882.4, 6, 4), (880.0, 19.4, 4), (867.6, 19.4, 4), (865.0, 6, 5)], PH, -27.8, -21.6); L.append(fin(a, 1.0, 2)); k = [[(-(873.6 + a_ * sgn2(cos(t))), y, 13.0 + b_ * sgn2(sin(t))) for t in [2 * pi * j / 28 for j in range(28)]] for y, a_, b_ in ((-24, 5.0, 5.4), (-34, 5.0, 5.4), (-37, 5.8, 6.0), (-57, 6.2, 6.4), (-59.4, 5.8, 6.0), (-60.6, 4.4, 4.6))]; L.append(weighted(loft('bar', k, PH))); return L


def trigger(): return [fin(prism('trig', [(1084.4, -50), (1082.4, -64, 10), (1078.6, -75, 12), (1072.6, -83, 10), (1065.0, -88.8, 1.2), (1064.2, -87.4, 1.2), (1069.4, -81.6, 10), (1073.0, -73, 12), (1073.6, -62, 10), (1072.6, -50)], PH, -4.2, 4.2, 6), 1.2, 3, 30)]
def selector(): L = [weighted(lathe('ax', [(11, 0), (11, 5.4), (15.6, 5.4), (16.4, 4.6), (16.4, 0)], PH, at=(-1104, 0, -34.6), axis='y', seg=30))]; L.append(fin(prism('lev', [(1108, -31.4, 2.5), (1108, -37.8, 2.5), (1086.0, -40.4, 3), (1086.0, -34.6, 3)], PH, 13.6, 17.6), .8, 2)); return L
def catch(): return [fin(prism('catch', [(1048.6, -70), (1057.0, -84, 2), (1055.6, -98.6, 2), (1050.4, -99.4, 1.5), (1047.4, -88, 3), (1044, -78)], PH, -7.4, 7.4), .8, 2)]


def rounds():
    """튀어나가는 탄피"""
    c = lathe('case', [(0, 0), (0, 9.6), (.8, 10.15), (2.4, 10.15), (3.2, 8.7), (5.6, 8.7), (7.0, 10.1), (76, 9.1), (84.6, 7.1), (99, 7.0), (99, 6.4), (84, 6.4)], BR, seg=36, R=Matrix.Rotation(pi, 3, 'Z')); return [weighted(c)]


def rails():
    """전등과 레이저를 달 때만 보이는 옆 레일"""
    L = []
    for t in (90, -90): r = picatinny('srail', 514, 5, 31.4, AN, t, base=1.6); L.append(fin(move(r, z=-2), .3, 1, 30))
    return L


# ── 앞부분 ──
def front(d):
    m0 = d + 92; P = [(m0, 0), (m0, 12.0), (d + 113, 12.0), (d + 117, 13.2), (462, 12.8), (470, 14.4), (640, 14.4), (642, 16.6), (866, 16.6), (866, 0)]; o = lathe('barrel', P, PH, seg=72); cut(o, lathe('c', [(850, 9), (900, 9)], PH, seg=36))
    for i in range(6): c = lathe('c', [(d + 122, .6), (d + 126, 2.5), (446, 2.5), (452, .6)], PH, at=(0, 0, 14.0), seg=18); c.data.transform(Matrix.Rotation(radians(60 * i + 30), 4, 'X')); cut(o, c)
    L = [fine(o, .35, 30)]; w, h = 28.5, 18.4                                                          # 위에서 보면 갈매기꼴, 옆으로 큰 구멍 두 칸
    b = deck('brake', [(d, 0, 5), (d + 30, w, 2.5), (d + 101, w, 2.0), (d + 68, 11), (d + 68, -11), (d + 101, -w, 2.0), (d + 30, -w, 2.5)], PH, -h, h, 5); s = 30 / 28.5
    for e in (-1, 1):
        for a, c in ((12, 33), (42, 62)): cut(b, deck('c', [(d + a + s * 9.4, e * 9.4, 2), (d + a + s * 45, e * 45), (d + c + (c - a) * 0 + (s + (.14 if a > 20 else .06)) * 45, e * 45), (d + c + s * 9.4, e * 9.4, 2)], PH, -h + 4.2, h - 4.2, 4))
    cut(b, lathe('c', [(d - 5, 9.6), (d + 3, 8.4), (d + 120, 8.4)], PH, seg=40)); L.append(fine(b, .8, 28)); c = lathe('neck', [(d + 58, 11), (d + 58, 16.4), (d + 105, 16.4), (d + 113, 14.0), (d + 113, 11)], PH, seg=60); L.append(fin(c, .5, 2))
    for e in (-1, 1): q = box('ear', d + 72, d + 106, min(e * 1.4, e * 9.6), max(e * 1.4, e * 9.6), -24.4, -10, PH); L.append(fin(q, 1.6, 2)); L += [pin(d + a, -20.0, e * 8.6, e * 12.2, 3.4, ST, 22, .5) for a in (80, 97)]
    return L


# ── 가늠자 ──
def leaf_f():
    c = MS; o = bar('fl', mirror([(-6.4, ZU + 6), (-6.4, EYE - 16, 6), (-3.4, EYE - 7.0)]), PH, c - 2.6, c + 2.6); cut(o, bar('c', mirror([(-3.6, ZT + 3, 2), (-3.6, EYE - 19, 4), (-1.6, EYE - 13, 2)]), PH, c - 9, c + 9)); L = [fin(o, .4, 1)]
    L.append(fin(lathe('hood', [(c - 4, 6.8), (c - 4, 8.2), (c + 4, 8.2), (c + 4, 6.8), (c - 4, 6.8)], PH, at=(0, 0, EYE), seg=44), .3, 1)); L.append(weighted(lathe('post', [(EYE - 9, 1.5), (EYE - 3.5, 1.4), (EYE, .9), (EYE, 0)], ST, at=(-c, 0, 0), axis='z', seg=16))); return L
def leaf_r():
    c = MI; z0 = ZT + 5; o = bar('rl', mirror([(-9.0, z0 - 2, 2), (-9.0, z0 + 17, 3), (-6.6, EYE - 5, 6), (-6.6, EYE + 7, 6)]), PH, c - 2.4, c + 2.4); cut(o, bar('c', mirror([(-5.4, z0 + 6, 2), (-5.4, z0 + 15, 2), (-2.4, EYE - 11, 2)]), PH, c - 9, c + 9)); cut(o, lathe('c', [(c - 9, 2.9), (c - .4, 2.9), (c + 3, 5.0)], PH, at=(0, 0, EYE), seg=32)); L = [fin(o, .4, 1)]
    k = lathe('wind', [(-9, 0), (-9, 5.2), (-15, 5.2), (-15.8, 4.4), (-15.8, 0)], PH, at=(-c, 0, z0 + 10), axis='y', seg=28); [cut(k, lathe('c', [(-20, 1.1), (-10, 1.1)], PH, at=(-c + 5.9 * cos(i * pi / 5), 0, z0 + 10 + 5.9 * sin(i * pi / 5)), axis='y', seg=8)) for i in range(10)]; L.append(weighted(k)); return L
def irons(up):
    A, B = leaf_f(), leaf_r()
    if not up:
        for L_, c, z, d in ((A, MS, ZU + 9.6, -89), (B, MI, ZT + 5, 90)): M = Matrix.Translation((-c, 0, z)) @ Matrix.Rotation(radians(d), 4, 'Y') @ Matrix.Translation((c, 0, -z)); [o.data.transform(M) for o in L_]
    f = prism('fb', [(518, ZU - 1), (518, ZU + 9, 2), (523, ZU + 13.6, 2), (533.4, ZU + 13.6, 2), (536, ZU + 5.8, 2), (583, ZU + 5.8, 1), (583, ZU - 1)], PH, -9.4, 9.4); cut(f, box('c', 510, 600, -6.8, 6.8, ZU + 5.6, 60, PH)); r = prism('rb', [(1120.4, ZU - 1), (1120.4, ZT + 1.4, 1.5), (1124, ZT + 9.6, 3), (1135.6, ZT + 9.6, 3), (1140, ZT + 2, 4), (1137, ZU - 1)], PH, -12.4, 12.4); cut(r, box('c', 1084, 1133.4, -9.4, 9.4, ZT + .6, 80, PH))
    return A + B + [fin(f, .7, 2), fin(r, .9, 2), pin(MS, ZU + 9.6, -10.6, 10.6, 2.4, ST, 20), pin(MI, ZT + 5, -13.8, 13.8, 2.6, ST, 20)]


# ── 뒤쪽 ──
def pad(zb, bite=0):
    """두꺼운 고무 어깨받침. 위 모서리는 몸통처럼 깎이고 뒤는 우묵하다"""
    Z_ = [(19.6, 1427, 10.5), (18.6, 1435.6, 14.2), (15.6, 1441.6, 16.8), (10, 1445.8, 18.6), (2, 1448.0, 20.8), (-7, 1446.6, 22.3), (-16, 1442.6, 22.4), (-24, 1440.2, 20.0), (-36, 1438.4, 18.4)] + [(z, 1437.4 + ((z + 60) / 40) ** 2 * 2.0, 18.0) for z in np.linspace(-50, zb + 10, 5)] + [(zb + 4, 1438.6, 17.2), (zb + 1, 1434, 15.4), (zb, 1428, 13)]; R_ = []
    Z_ = np.array(Z_)[::-1]; zz = np.unique(np.r_[np.linspace(zb, zb + 5, 5), np.linspace(zb + 5, -28, 8), np.linspace(-28, 12, 16), np.linspace(12, Z_[-1, 0], 9)]); Z_ = [(z, float(PC(Z_[:, 0], Z_[:, 1])(z)), float(PC(Z_[:, 0], Z_[:, 2])(z))) for z in zz]
    for z, r, w in Z_: R_.append([(-m, y, z) for m, y in fillet([(1415.2, -w, .8), (1415.2, w, .8), (r - 1.6, w * .93, 7), (r, 0, 40), (r - 1.6, -w * .93, 7)], 5)])
    k = min(len(q) for q in R_); R_ = [[q[int(round(i * (len(q) - 1) / (k - 1)))] for i in range(k)] for q in R_]; o = loft('pad', R_, RU); L = [weighted(o)]
    return L


def st_std():
    """뼈대처럼 뚫린 아래 개머리와 뒤 외다리"""
    p = prism('plate', [(1401.4, -10), (1401.4, -110, 2), (1415.4, -110, 2), (1415.4, -10)], PH, -14.6, 14.6); cut(p, prism('c', [(1398, -36, 1), (1404.0, -36, 1), (1404.0, -64, 1), (1398, -64, 1)], PH, -9, 9)); L = pad(-111.0) + [fin(p, .9, 2)]
    o = prism('skel', [(1272, -23), (1274.6, -33), (1284.4, -54, 9), (1291.4, -72, 9), (1292.0, -84, 9), (1287.6, -94, 7), (1288.4, -106.6, 8), (1300.6, -109.4, 8), (1311, -101.4, 12), (1324, -98.0, 12), (1347, -101.4), (1402, -109.6), (1402, -73.6), (1308.4, -59.6, 5), (1298.6, -23)], PO, -11.6, 11.6, 7); fin(o, 2.3, 3, 40); L.append(o)
    for m, z in ((1381.0, -88.8), (1314.4, -81.2)): L += [screw(m, z, e, 10.9, 4.6, 1.3, ST, 2.2) for e in (-1, 1)]
    for m, z in ((1358.6, -86.2), (1336.4, -83.6)): L += [pin(m, z, e * 11, e * 12.0, 3.4, PH, 22, .5) for e in (-1, 1)]
    at = (-1366.0, 0, 0); L.append(weighted(lathe('sock', [(-98, 0), (-98, 10.4), (-109.4, 10.4), (-110.4, 9.4), (-110.4, 0)], AN, at=at, axis='z', seg=40))); w = lathe('wheel', [(-111, 0), (-111, 11.6), (-112, 12.8), (-120, 12.8), (-121, 11.6), (-121, 0)], AN, at=at, axis='z', seg=48)
    for i in range(18): cut(w, lathe('c', [(-130, 1.1), (-100, 1.1)], AN, at=(at[0] + 13.2 * cos(i * pi / 9), 13.2 * sin(i * pi / 9), 0), axis='z', seg=8))
    L.append(fin(w, .3, 1, 40)); S_ = [(-119, 0), (-119, 6.0)] + [q for i in range(9) for q in ((-122.4 - i * 2.4, 6.0), (-123.6 - i * 2.4, 5.2))] + [(-145, 6.0), (-145, 0)]; L.append(smooth(lathe('stem', S_, ST, at=at, axis='z', seg=36), 50)); L.append(weighted(lathe('foot', [(-143, 0), (-143, 7.4), (-146, 10.8), (-153, 12.0), (-156.4, 10.6), (-158, 6.4), (-158.4, 0)], RU, at=at, axis='z', seg=44))); return L


def st_light():
    """뼈대와 외다리를 떼고 짧은 받침만 둔 것"""
    p = prism('plate', [(1401.4, -10), (1401.4, -76, 5), (1415.4, -80, 2), (1415.4, -10)], PH, -14.6, 14.6); cut(p, lathe('c', [(-40, 5.4), (40, 5.4)], PH, at=(-1408, 0, -52), axis='y', seg=28)); q = prism('rib', [(1330, -23), (1398, -58, 8), (1404, -58), (1404, -23)], PH, -5.6, 5.6); cut(q, prism('c', [(1364, -31, 4), (1396, -31, 4), (1396, -48, 5)], PH, -20, 20)); return pad(-82.0) + [fin(p, .9, 2), fin(q, 1.2, 2)]


# ── 탄창 ──
def mag(n):
    """네모난 철판 탄창. 밑이 앞으로 갈수록 올라간다. n 은 발수"""
    k = 0 if n == 10 else 44; a, b, w = 891.4, 1028.0, 20.6; zf, zr = -136.4 + k, -157.6 + k; o = prism('mag', [(a, -20), (a, zf, 3), (b, zr, 3), (b, -20)], BL, -w, w)
    for e in (-1, 1):                                                                              # 앞뒤의 세로 골
        for m0, m1 in ((904, 916), (1008, 1015)): t = lambda m: zf + (zr - zf) * (m - a) / (b - a); cut(o, prism('c', [(m0, -18, 1), (m1, -18, 1), (m1, t(m1) + 9, 2), (m0, t(m0) + 9, 2)], BL, e * (w - 1.3), e * 40))
    L = [fine(o, 1.5, 30)]; c = Vector((1, (zr - zf) / (b - a))).normalized(); f = prism('floor', [(a - 1.6, zf + 5.0, 1), (a - 1.6, zf - 1.6, 2), (b + 1.8, zr - 2.0, 2), (b + 1.8, zr + 4.6, 1)], BL, -w - 1.3, w + 1.3); L.append(fin(f, 1.0, 2)); L.append(fin(prism('tab', [(b - 1, -78), (b + 5.4, -80, 1.5), (b + 5.4, -90, 1.5), (b - 1, -92)], BL, -6, 6), .7))
    for e in (-1, 1): L += [pin(m, zf + (zr - zf) * (m - a) / (b - a) + 20 + d, e * (w - .6), e * (w + .5), 2.0, BL, 14, .3) for m, d in ((950, 0), (986, 0))]
    return L


def build():
    G = {}; G['body'] = dict(main=upper() + lower() + topside() + well() + frame() + grip(), bolt=bolt(), trigger=(trigger(), (-1078, 0, -52)), selector=(selector(), (-1104, 0, -34.6)), catch=(catch(), (-1052, 0, -74)), bipod=bipod(), legl=(leg(1), (-MB, 0, ZB)), legr=(leg(-1), (-MB, 0, ZB)), handle=handle(), rails=rails(), rounds=rounds())
    G['front/std'] = dict(main=front(0)); G['front/short'] = dict(main=front(229)); G['iron/std'] = dict(main=irons(0)); G['iron/up'] = dict(main=irons(1))
    G['stock/std'] = dict(main=st_std()); G['stock/light'] = dict(main=st_light()); G['mag/10'] = dict(main=mag(10)); G['mag/5'] = dict(main=mag(5)); return G
