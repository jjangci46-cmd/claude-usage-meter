"""반자동 산탄총 M1014 형식 (게임용 겉모습만). m 은 기본 총열 끝(어깨)에서 뒤로 잰 mm, 총열 축이 z=0. 살을 붙이는 도구(puff, settle, spl)는 m870.py 의 것을 같이 쓴다"""
from kit import *
from m870 import puff, settle, spl, lump, pin, ribs, ahead, moved, copy
import m870 as W
from scipy.interpolate import PchipInterpolator as PC
NAME = '반자동 산탄총'; DEFAULT = dict(front='std', stock='tele', mag='7', iron='std')
PH, AN, PO, PT, ST, RU, BR, SS, PA = 'phos', 'anod', 'poly', 'polytex', 'steel', 'rubber', 'brass', 'stainless', 'paint'
RX = lambda d: Matrix.Rotation(radians(d), 4, 'X'); RY = lambda d: Matrix.Rotation(radians(d), 4, 'Y'); TR = lambda m, y, z: Matrix.Translation((-m, y, z))
RF, RB, TZ, TR0 = 430., 646., -31.5, 13.4                                                             # 몸통 앞면, 뒷면, 탄창관 축 높이, 관 반지름
TOP, BOT, HW = 18.4, -46.0, 17.2; RAIL = TOP + 7.2; SIGHT = 41.0; MUZ = dict(std=0., short=114.3, long=-63.5); G0, G1 = 214., 428.   # 총열 덮개 앞뒤
def fin(o, w=.4, seg=2, ang=32): return weighted(bevel(o, w, seg, ang))
def both(P): return [(a, *r) for a, *r in P] + [(-a, *r) for a, *r in reversed(P)]


# ── 몸통 ───────────────────────────────────────────────
def rtop(m): return float(PC([-999, 586, 596, 606, 616, 626, 636, RB, 700], [TOP, TOP, TOP - .8, TOP - 3.2, TOP - 7.6, TOP - 13.4, TOP - 19.6, TOP - 24.4, TOP - 44])(m))


def receiver():
    M_ = [RF, RF + 1.2, RF + 60, RF + 130] + list(np.linspace(586, RB, 13)); R_ = lambda m, d=0: W.ring(m, rtop(m) - d, BOT + d, HW - d, h=13.0, rb=4.0, e=2.9); o = loft('recv', [R_(m, .9 if m == RF else 0) for m in M_], AN)
    cut(o, bar('c', [(-13.4, -60), (13.4, -60), (13.4, 2, 8), (9, 14.6, 4), (-9, 14.6, 4), (-13.4, 2, 8)], AN, RF + 22, RF + 158)); cut(o, lathe('c', [(RF - 5, 14.2), (RF + 30, 14.2)], AN, seg=44)); cut(o, lathe('c', [(RF - 5, TR0 + .4), (RF + 30, TR0 + .4)], AN, at=(0, 0, TZ), seg=44))
    cut(o, prism('c', [(RF + 24, -15.0, 6), (RF + 104, -15.0, 9), (RF + 104, -4.2, 2), (RF + 176, -4.2, 3.4), (RF + 176, 3.0, 3.4), (RF + 104, 3.0, 2), (RF + 104, 9.6, 5), (RF + 24, 9.6, 7)], AN, -30, -9, 8))                          # 배출구와 장전 손잡이 길
    for e in (-1, 1): cut(o, prism('c', [(RF + 8, -36.6, 1.4), (RF + 118, -36.6, 1.4), (RF + 118, -34.8, .8), (RF + 8, -34.8, .8)], AN, e * (HW - .6), e * 30))
    fin(o, .6, 2, 30); L = [o]; L += [pin(RF + 124, -38.4, 3.2, HW + .4, PH), pin(RF + 196, -31.0, 3.2, HW + .4, PH)]
    b = lathe('rel', [(-HW + 1, 0), (-HW + 1, 6.4), (-HW - 2.2, 6.4), (-HW - 2.8, 5.8), (-HW - 2.8, 0)], PH, at=(-(RF + 88), 0, -27.0), axis='y', seg=36); [cut(b, box('c', RF + 80, RF + 96, -30, -HW - 2.2, -27 + q, -26.2 + q, PH)) for q in (-3.6, -1.6, .4, 2.4)]; L.append(weighted(b))                                 # 노리쇠 멈치 단추
    L.append(W.matted(619, 640, 12.0, rtop, AN, 1.5, .40, .40)); k = weighted(lathe('ext', [(RF + 2, 13.8), (RF + 20, 13.8), (RF + 22.6, 12.4), (RF + 22.6, 10.2), (RF + 5, 10.0)], ST, seg=44)); return L + [k]


def guard():
    """방아쇠 뭉치와 넓은 방아쇠울"""
    P = [(RF + 116, BOT + 4), (RF + 116, BOT - 2.0, 2), *spl((RF + 124, -49.6), (RF + 130, -54), (RF + 134, -62), (RF + 139, -71), (RF + 148, -77.6), (RF + 162, -80.4), (RF + 178, -80.6), (RF + 191, -79.0), (RF + 201, -75.0), (RF + 206, -68.6)), (RF + 208, -58, 3), (RF + 212, -44), (RF + 212, BOT + 4)]
    I = [(RF + 146, -48.8, 5), *spl((RF + 141.6, -54), (RF + 142.4, -62), (RF + 147.4, -70), (RF + 157, -75.0), (RF + 172, -76.2), (RF + 186, -75.2), (RF + 195, -71.6), (RF + 199.6, -64)), (RF + 200, -52.4, 4), (RF + 192, -48.6, 4)]
    o = puff('guard', P, PO, lambda m, z: np.interp(-z, [42, 48, 56, 66], [14.6, 14.2, 8.4, 6.6]), 2.0, step=4., grid=6., k=3); cut(o, prism('c', I, PO, -30, 30, 8), box('c', RF + 166, RF + 194, -4.8, 4.8, -60, -30, PO)); settle(o); L = [o]; m0 = RF + 201
    L += [weighted(lathe('safe', [(-12.6, 0), (-12.6, 3.4), (-12.0, 4.0), (12.0, 4.0), (12.6, 3.4), (12.6, 0)], ST, at=(-m0, 0, -48.4), axis='y', seg=28))]
    lv = prism('drop', [(RF + 110, -40.0, 2), (RF + 110, -46.0, 2), (RF + 118, -53.6, 2), (RF + 127, -53.6, 2), (RF + 126, -48, 3), (RF + 118, -40.0, 2)], PH, -HW - 1.6, -HW + 2.0); L.append(fin(lv, .8, 2)); return L


def trigger():
    P = [(RF + 176, -40), *spl((RF + 177.4, -48), (RF + 180.0, -54.0), (RF + 180.6, -61), (RF + 178.2, -68)), (RF + 175.4, -73.0, 1.2), (RF + 177.8, -74.4, 1.2), *spl((RF + 184.0, -69), (RF + 186.4, -62), (RF + 186.0, -54), (RF + 184.8, -47)), (RF + 186, -40)]; return [settle(puff('trig', P, ST, 4.2, 2.4, step=2., grid=3., k=4))]


def bolt():
    """노리쇠와 오른쪽 장전 손잡이. 뒤로 88mm"""
    u = RF + 23; b = lathe('blt', [(u, 0), (u, 10.8), (u + 1, 12.6), (u + 78, 12.6), (u + 79, 11.8), (u + 79, 0)], SS, seg=52); cut(b, prism('c', [(u - 2, -2.2), (u + 26, -2.2, 1), (u + 26, 4.8, 1), (u - 2, 4.8)], ST, -20, -11.0)); M_ = np.linspace(u + 30, u + 84, 11); cut(b, prism('c', [(m, min(12.9, rtop(m + 88) - 2.2)) for m in M_] + [(u + 84, 24), (u + 30, 24)], ST, -20, 20)); fin(b, .3, 1, 30); e = prism('ext', [(u + 1, -1.6, 1), (u + 25, -1.6, .6), (u + 25, 4.2, .6), (u + 1, 4.2, 1)], PH, -12.6, -10.4); fin(e, .4, 1); c = box('car', u + 8, u + 82, -12.6, 12.6, -20, -11.0, PH); fin(c, 1.0, 2)
    m, z = u + 62, -.6; k = 20; R_ = [[(-(m + s + a * math.copysign(abs(cos(t)) ** .8, cos(t))), y, z + h + b_ * math.copysign(abs(sin(t)) ** .8, sin(t))) for t in [2 * pi * i / k for i in range(k)]] for y, a, b_, s, h in ((-10, 5.4, 3.0, 0, 0), (-18.6, 5.4, 3.0, 0, 0), (-21, 5.8, 3.1, .2, 0), (-26, 6.6, 3.6, .9, .5), (-32, 7.8, 4.6, 2.0, 1.2), (-37, 8.8, 5.6, 2.9, 1.8), (-41, 9.0, 6.0, 3.4, 2.1), (-43.2, 8.2, 5.4, 3.6, 2.2), (-44.4, 6.0, 3.8, 3.6, 2.2))]; h = weighted(loft('hand', R_, PH)); return [b, e, c, h]


def lifter():
    a, b = RF + 26, RF + 112; o = loft('lift', [[(-m, y, z + dz) for y, z in ((-11.4, 0), (-7, -1.8), (0, -2.6), (7, -1.8), (11.4, 0), (11.4, 1.6), (7, -.1), (0, -.9), (-7, -.1), (-11.4, 1.6))] for m, dz in ((a, BOT + 7.0), (a + 8, BOT + 5.6), (a + 44, BOT + 4.2), (b, BOT + 3.8))], ST); return [fin(o, .35, 1, 35)], (-b, 0, BOT + 4)


def toprail():
    r = picatinny('rail', RF + 6, 16, RAIL, AN, 0, base=1.6); cut(r, loft('c', [W.ring(m, TOP - .05, -20, HW, h=13.0, e=2.9) for m in (RF - 5, RF + 150)], AN)); fin(r, .28, 1, 30); L = [r]; n = 5
    for i in range(n): q = RF + 6 + 4.777 + 2.6 + 10.007 * (1 + 3 * i); L.append(weighted(lathe('ts', [(TOP + .6, 2.5), (TOP + 4.0, 2.5), (TOP + 4.3, 2.2), (TOP + 4.3, 0)], ST, at=(-q, 0, 0), axis='z', seg=18)))
    return L


def ghost():
    """고리형 뒤 가늠자. 레일 뒤쪽에 얹힌다"""
    m = 606.; b = prism('gb', [(m - 20, RAIL - 6.6), (m - 20, RAIL + 2, 1.4), (m - 12, RAIL + 5, 2), (m + 5, RAIL + 5, 2), (m + 10, RAIL + 2, 2), (m + 10, RAIL - 6.6)], PH, -10.8, 10.8); cut(b, loft('c', [W.ring(q, rtop(q) - .05, -20, HW, h=13.0, e=2.9) for q in np.linspace(m - 24, m + 14, 7)], PH)); fin(b, .6, 2); L = [b]
    for e in (-1, 1): p = prism('wing', [(m - 11, RAIL + 2), (m - 9, SIGHT + 2, 3), (m - 5, SIGHT + 8.4, 2.4), (m + 3, SIGHT + 8.4, 2.4), (m + 7, SIGHT + 2, 3), (m + 8, RAIL + 2)], PH, e * 9.0, e * 11.6); L.append(fin(p, .6, 2))
    r = lathe('ring', [(m - 3, 3.6), (m - 3, 6.0), (m - 2.4, 6.6), (m + 1.4, 6.6), (m + 2, 6.0), (m + 2, 3.6), (m - 3, 3.6)], PH, at=(0, 0, SIGHT), seg=40); join(r, prism('st', [(m - 3, RAIL + 3), (m - 3, SIGHT - 5), (m + 2, SIGHT - 5), (m + 2, RAIL + 3)], PH, -4.4, 4.4)); cut(r, lathe('c', [(m - 9, 3.6), (m + 9, 3.6)], PH, at=(0, 0, SIGHT), seg=32)); L.append(fin(r, .3, 1, 36)); k = lathe('wk', [(-11, 4.6), (-15.0, 4.6), (-15.6, 4.0), (-15.6, 0)], PH, at=(-m, 0, RAIL + 6.4), axis='y', seg=32); H = [lathe('c', [(-17, .5), (-11.8, .5)], PH, at=(-m + 4.8 * cos(i * pi / 9), 0, RAIL + 6.4 + 4.8 * sin(i * pi / 9)), axis='y', seg=6) for i in range(18)]; L.append(weighted(cut(k, lump('c', H, PH)))); return L


def rounds(): return W.rounds()


# ── 앞부분 ─────────────────────────────────────────────
def barrel(d):
    P = [(d - 13, 9.25), (d - 13, 9.8), (d - 12.4, 10.2), (d - .3, 10.2), (d, 11.0), (d + 40, 11.0), (260, 11.6), (RF - 30, 13.0), (RF + 20, 13.8)]; o = lathe('barrel', P, PH, seg=60); cut(o, lathe('c', [(d - 20, 9.3), (d + 90, 9.3), (d + 90, 0)], PH, seg=44)); return weighted(o)


def frontsight(d):
    """총열 끝의 높은 가늠쇠와 양옆 귀"""
    c = d + 24; b = prism('fb', [(c - 14, 9), (c - 13, 14.4, 2), (c - 7, 17.6, 2), (c + 8, 17.6, 2), (c + 15, 13.6, 2), (c + 17, 9)], PH, -6.6, 6.6); cut(b, lathe('c', [(c - 40, 10.7), (c + 40, 10.7)], PH, seg=60)); fin(b, .6, 2); L = [b]
    for e in (-1, 1): p = loft('ear', [[(-m, e * y, z) for m, y in ((a, y0), (b_, y0), (b_, y1), (a, y1))] for z, a, b_, y0, y1 in ((15.6, c - 6.4, c + 8, 3.8, 6.2), (24, c - 5.0, c + 7, 5.4, 7.8), (SIGHT - 4, c - 3.6, c + 5.4, 7.0, 9.2), (SIGHT + 3.6, c - 2.0, c + 3.6, 7.0, 9.0))], PH); L.append(fin(p, .6, 2, 30))
    s = prism('blade', [(c - 3, 16), (c - 1.6, SIGHT, .4), (c + 2.0, SIGHT, .4), (c + 6.0, 16)], PH, -1.25, 1.25); L.append(fin(s, .2, 1)); return L


def clampring(m):
    """총열과 탄창관을 함께 무는 고리와 멜빵 걸이"""
    a, b = m - 9, m + 9; o = lathe('cl', [(a, 15.0), (b, 15.0)], PH, seg=48); join(o, lathe('cl2', [(a, 16.8), (b, 16.8)], PH, at=(0, 0, TZ), seg=48)); join(o, prism('cw', [(a, TZ + 5), (a, -4), (b, -4), (b, TZ + 5)], PH, -12.0, 12.0)); cut(o, lathe('c', [(a - 5, 11.2), (b + 5, 11.2)], PH, seg=44)); cut(o, lathe('c', [(a - 5, TR0 + .05), (b + 5, TR0 + .05)], PH, at=(0, 0, TZ), seg=44)); fin(o, .7, 2, 30); L = [o]
    L.append(weighted(lathe('cs', [(-13.4, 0), (-13.4, 3.2), (-12.6, 3.9), (12.6, 3.9), (13.4, 3.2), (13.4, 0)], ST, at=(-m, 0, TZ / 2 + .6), axis='y', seg=28))); return L


def handguard():
    """가로 골이 진 두 쪽짜리 덮개"""
    n = 11; R_ = []; WD = lambda m: float(np.interp(m, [G0, G0 + 26, G0 + 120, G1], [21.0, 23.4, 24.6, 23.6])); ZB = lambda m: float(PC([G0, G0 + 20, G0 + 90, G1 - 30, G1], [-52.0, -56.2, -59.0, -58.0, -54.6])(m)); ZT = 15.6; K = 44
    def add(m, d, e=0.):
        w, zb, zt = WD(m) - e, ZB(m) + e, ZT - e; c, h = (zt + zb) / 2 - 2, (zt - zb) / 2; O = []
        for k in range(K):
            t = 2 * pi * k / K; s, q = sin(t), cos(t); y = w * math.copysign(abs(q) ** (2 / 2.6), q); z = c + (h + (2 if s > 0 else -2)) * math.copysign(abs(s) ** (2 / 2.6), s); g = d * max(0, min(1, (6 - z) / 8)); f = 1 - g / max(12, math.hypot(y, z - c)); O.append((-m, y * f, c + (z - c) * f))
        R_.append(O)
    add(G0, 0, 2.4); add(G0 + .8, 0, 1.0); add(G0 + 3.0, 0); p = (G1 - G0 - 70) / n; s0 = G0 + 58
    for i in range(n):
        for u, d in ((.10, 0), (.22, 1.4), (.34, 1.9), (.60, 1.9), (.72, 1.4), (.84, 0)): add(s0 + p * (i + u), d)
    add(G1 - 6, 0); add(G1 - 1, 0, .6); add(G1, 0, 1.6); o = loft('hg', R_, PO); cut(o, lathe('c', [(G0 - 9, 11.9), (G0 + 40, 11.9)], PO, seg=44)); cut(o, lathe('c', [(G0 - 9, TR0 + .4), (G0 + 40, TR0 + .4)], PO, at=(0, 0, TZ), seg=44)); weighted(o); L = [o]
    L.append(W.matted(G0 + 6, G1 - 6, 10.0, lambda m: 16.9, PO, 2.2, .5, .5, 2.4, 1.2))
    for t, z, y0 in ((180, 64.6, 0), (90, 32.0, -20.), (270, 32.0, -20.)):                               # 앞쪽 세 면의 짧은 레일
        c = 4 if t != 180 else 4; r = picatinny('hr', G0 + 12, c, z, PH, 0, base=3.4 if t != 180 else 3.0); r.data.transform(TR(0, 0, y0) @ RX(t)); L.append(fin(r, .3, 1, 30))
        for i in (0, 2): q = lathe('hs', [(z - 6, 0), (z - 6, 2.3), (z - 3.9, 2.3), (z - 3.6, 2.0), (z - 3.6, 0)], ST, at=(-(G0 + 12 + 4.777 + 2.6 + 10.007 * i), 0, 0), axis='z', seg=16); q.data.transform(TR(0, 0, y0) @ RX(t)); L.append(weighted(q))
    return L


def front(k): d = MUZ[k]; return [barrel(d)] + frontsight(d) + clampring(203) + [weighted(lathe('tube', [(190, TR0 - .8), (190, TR0), (RF + 26, TR0)], PH, at=(0, 0, TZ), seg=52))] + handguard()


# ── 탄창관 끝 ──────────────────────────────────────────
def tubecap(t):
    """t 까지 뻗은 탄창관과 마개. 191 뒤는 앞부분에 있다"""
    L = []
    if t < 170: L.append(weighted(lathe('xt', [(t + 12, TR0), (190.4, TR0)], PH, at=(0, 0, TZ), seg=52)))
    a = lathe('cap', [(t + 22, 13.2), (t + 22, 14.6), (t + 21.2, 15.4), (t + 4, 15.4), (t + 1.6, 14.0), (t, 11.0), (t, 0)], PH, at=(0, 0, TZ), seg=60); H = [lathe('c', [(t + 5, .95), (t + 19, .95)], PH, at=(0, 15.7 * cos(i * pi / 12), TZ + 15.7 * sin(i * pi / 12)), seg=8) for i in range(24)]; cut(a, lump('c', H, PH)); fin(a, .3, 1, 30); L.append(a); s = lathe('stud', [(t - 7.6, 0), (t - 7.6, 3.4), (t - 6.8, 4.2), (t - 3.4, 4.2), (t - 2.6, 3.0), (t + 1, 3.0)], PH, at=(0, 0, TZ), seg=24); cut(s, lathe('c', [(-9, 1.3), (9, 1.3)], PH, at=(-(t - 5.2), 0, TZ), axis='y', seg=14)); L.append(fin(s, .25, 1)); return L


# ── 개머리판 ───────────────────────────────────────────
GRIP = [(RB - 20, -8), (RB + 2, -8), *spl((RB + 8, -12), (RB + 15, -20), (RB + 20, -31), (RB + 24, -46), (RB + 30, -66), (RB + 40, -94), (RB + 50, -122), (RB + 56, -142)), (RB + 58.6, -151, 7), (RB + 16, -163, 7), *spl((RB + 14, -152), (RB + 11.6, -140), (RB + 6, -122), (RB + 1, -104), (RB - 4.4, -90), (RB - 6.4, -78), (RB - 4.4, -66), (RB - 6, -56)), (RB - 12, -47.4), (RB - 20, -46.6)]


def grip():
    """양쪽 개머리판이 함께 쓰는 권총손잡이"""
    Wd = lambda m, z: np.interp(-z, [0, 40, 58, 90, 130, 165], [17.0, 17.0, 15.4, 15.8, 16.6, 17.6]); R = lambda m, z: np.interp(-z, [0, 40, 66, 145, 163], [12.5, 13.0, 13.8, 13.6, 6.0]); Z = [([(RB + 2, -72, 6), (RB + 24, -62, 6), (RB + 32, -82, 6), (RB + 50, -134, 6), (RB + 24, -146, 6), (RB + 16, -120, 7), (RB + 5, -94, 6)], 'checker', .3)]; o = puff('grip', GRIP, PT, Wd, R, step=5., grid=8.5, k=6, zones=Z); cut(o, box('c', RB - 60, RB - .3, -40, 40, -47, 40, PT)); return [settle(o)]


def pad(o, m0, top, bot, m=RU): return o


def tele():
    """밀어 넣는 뼈대형 개머리판"""
    L = grip(); t = lathe('btube', [(RB - 6, 14.0), (RB + 2, 14.0), (RB + 3, 12.8), (888, 12.8), (889, 12.0), (889, 0)], AN, at=(0, 0, -21.0), seg=52); [cut(t, box('c', q, q + 9, -5, 5, -40, -32.6, AN)) for q in (716, 744, 772)]; L.append(fin(t, .4, 1, 30)); n = lathe('bnut', [(RB - .4, 12), (RB - .4, 16.6), (RB + .6, 17.4), (RB + 9, 17.4), (RB + 10, 16.6), (RB + 10, 12)], PH, at=(0, 0, -21.0), seg=48); H = [moved(box('c', RB + 3, RB + 14, 16.0, 20, -2, 2, PH), TR(0, 0, -21.0) @ RX(60 * i)) for i in range(6)]; cut(n, lump('c', H, PH)); L.append(fin(n, .4, 1))
    P = [(796, -3.6, 8), *spl((830, 1.0), (870, 2.6), (910, 2.0), (950, -.4), (974, -2.4)), (982, -4, 5), (978, -140, 6), (966, -139, 6), *spl((960, -128), (946, -106), (926, -82), (900, -62), (870, -48), (840, -42)), (800, -40, 8)]; I = [(938, -38, 6), (962, -38, 6), (963, -112, 5), *spl((957, -108), (944, -88), (928, -68), (914, -54)), (906, -42, 6)]
    Wd = lambda m, z: np.interp(-z, [-4, 40, 60, 150], [19.0, 19.0, 15.0, 17.0]); R = lambda m, z: np.interp(-z, [-4, 40, 60, 150], [13.0, 13.0, 7.0, 8.0]); b = puff('body', P, PT, Wd, R, step=6., grid=9.5, k=6); cut(b, prism('c', I, PT, -40, 40, 6)); cut(b, lathe('c', [(780, 13.1), (900, 13.1)], PT, at=(0, 0, -21.0), seg=48)); L.append(settle(b)); k = prism('lev', [(806, -36, 2), (806, -45, 3), (824, -47, 3), (830, -40, 2), (830, -36)], PH, -7, 7); L.append(fin(k, 1.2, 2)); r = puff('pad', [(977, -2, 8), (992, -4, 7), *spl((995, -30), (996, -70), (994, -110)), (990, -146, 8), (974, -146, 6)], RU, 19.6, 6.0, step=6., grid=9., k=5); settle(ribs(r, -20, -128, 10, w=22)); L.append(r); return L


def fixed():
    """권총손잡이가 달린 고정 개머리판"""
    L = grip(); P = [(RB - 10, -10), (RB + 4, -10, 4), *spl((RB + 14, -7.6), (RB + 40, -8.0), (RB + 120, -11), (RB + 230, -15.6), (RB + 330, -20)), (RB + 332, -148, 6), *spl((RB + 318, -146), (RB + 250, -124), (RB + 170, -92), (RB + 110, -66), (RB + 70, -52), (RB + 44, -48), (RB + 20, -46.6)), (RB - 10, -46)]; Wd = lambda m, z: np.interp(m, [RB, RB + 60, RB + 160, RB + 330], [17.0, 17.6, 20.0, 21.4]); R = lambda m, z: np.minimum(np.interp(m, [RB, RB + 60, RB + 200, RB + 330], [13.0, 14.0, 15.0, 14.0]), np.interp(RB + 332 - m, [0, 10], [9, 16])); o = puff('fst', P, PT, Wd, R, step=7., grid=11., k=6); cut(o, box('c', RB - 60, RB - .3, -40, 40, -60, 40, PT)); L.append(settle(o)); r = puff('pad', [(RB + 331, -18, 6), (RB + 348, -21, 8), *spl((RB + 351, -50), (RB + 351, -90), (RB + 348, -130)), (RB + 344, -152, 8), (RB + 331, -149, 6)], RU, 21.6, 7.0, step=6., grid=9., k=5); settle(ribs(r, -36, -138, 10, w=24)); L.append(r); return L


SOCKETS = {'optic': (510, 0, RAIL), 'optic0': (470, 0, RAIL), 'optic1': (556, 0, RAIL), 'irons': (606, 0, SIGHT), 'eject': (RF + 62, -17, -2), 'trigger': (RF + 180.4, 0, -60), 'port': (RF + 68, 0, BOT), 'maggrab': (RF + 68, 0, BOT), 'butt': (995, 0, -72)}
for _s, _b in (('tele', (995, 0, -72)), ('fixed', (RB + 351, 0, -86))): SOCKETS.update({f'stock/{_s}:grip': (RB + 10, 0, -58), f'stock/{_s}:gripend': (RB + 34, 0, -146), f'stock/{_s}:butt': _b})
for _k in MUZ: SOCKETS.update({f'front/{_k}:muzzle': (MUZ[_k], 0, 0), f'front/{_k}:under': (G0 + 29.4, 0, -64.6), f'front/{_k}:right': (G0 + 29.4, -32.0, -20), f'front/{_k}:left': (G0 + 29.4, 32.0, -20), f'front/{_k}:hold': (330, 0, -58.8)})


def build():
    G = {}; G['body'] = dict(main=receiver() + guard() + toprail(), bolt=bolt(), trigger=(trigger(), (-(RF + 181), 0, -42)), lifter=lifter(), rounds=rounds()); G['iron/std'] = dict(main=ghost())
    for k in MUZ: G[f'front/{k}'] = dict(main=front(k))
    G['stock/tele'] = dict(main=tele()); G['stock/fixed'] = dict(main=fixed()); G['mag/7'] = dict(main=tubecap(110)); G['mag/5'] = dict(main=tubecap(166)); return G
