"""MP5 형식 9mm 기관단총 (게임용 겉모습만). 치수는 공개 옆모습 사진에서 잰 값. m 은 기본 총열 끝에서 뒤로 잰 mm. 규격은 SPEC.md"""
from kit import *
NAME = 'MP5 기관단총'; DEFAULT = dict(front='std', stock='slide', mag='30')
PH, ST, PO, PT, PA, RU, BR, CO = 'phos', 'steel', 'poly', 'polytex', 'paint', 'rubber', 'brass', 'copper'
ZT, RT, ZS = 29.4, 8.5, 57.5                                                                      # 장전 손잡이 관의 높이와 반지름, 조준선 높이
SOCKETS = {}
RY = lambda d: Matrix.Rotation(radians(d), 3, 'Y'); RZ = lambda d: Matrix.Rotation(radians(d), 3, 'Z'); RX = lambda d: Matrix.Rotation(radians(d), 3, 'X')
def fin(o, w=.4, seg=2, ang=32): return weighted(bevel(o, w, seg, ang))
def turn(o, d, c=(0, 0, 0)): c = Vector(c); o.data.transform(Matrix.Translation(c) @ Matrix.Rotation(radians(d), 4, 'X') @ Matrix.Translation(-c)); return o
def both(P): return [(a, *r) for a, *r in P] + [(-a, *r) for a, *r in reversed(P)]
def sgn(v, e): return math.copysign(abs(v) ** e, v)


def off(P, d):
    """촘촘한 단면을 바깥으로 d 만큼 키운다"""
    n = len(P); s = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); s = 1 if s > 0 else -1; O = []
    for i in range(n):
        a, b, c = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % n]); u, v = (b - a).normalized(), (c - b).normalized(); N1, N2 = Vector((u.y, -u.x)) * s, Vector((v.y, -v.x)) * s; q = (N1 + N2).normalized(); O.append(tuple(b + q * d / max(.5, q.dot(N1))))
    return O


def shell(d=0, k=33, zc=1.7, ry=18.2, rz=20.2, n=2.35):
    """받침부 단면: 넓은 몸통 위에 좁은 관이 얹힌 눈사람 모양. d 만큼 안으로"""
    H = [(( ry - d) * sgn(cos(t), 2 / n), zc + (rz - d) * sgn(sin(t), 2 / n)) for t in np.linspace(-pi / 2, pi / 2, k)]; H = [(max(0, y), z) for y, z in H if z < zc or y > 9.4]; r = RT - d; H = H + [(r + .25, 23.9), (r + .1, 25.4)] + [(r * cos(t), ZT + r * sin(t)) for t in np.linspace(0, pi / 2, (k + 3) // 4)]
    if H[-1][0] < 1e-6: H[-1] = (0, H[-1][1])
    H = [H[0]] + [q for q in H[1:] if q[0] > 1e-4] + [H[-1]]; return [(y, z) for y, z in H] + [(-y, z) for y, z in reversed(H) if y > 1e-4]


def rings(n, R_, m, k=36):
    """앞점, 뒤점(m, z), 반너비, [모남] 으로 쌓은 살. 손잡이와 어깨받침에 쓴다"""
    L = []
    for F, B, w, *e in R_:
        e = e[0] if e else 2.5; a, b = Vector(F), Vector(B); c, h = (a + b) / 2, (a - b) / 2; L.append([(-(c.x + h.x * sgn(cos(t), 2 / e)), w * sgn(sin(t), 2 / e), c.y + h.y * sgn(cos(t), 2 / e)) for t in [2 * pi * i / k for i in range(k)]])
    return loft(n, L, m)


def screw(m, y, z, r, mat_=ST, slot=20, h=1.0):
    """옆면에 박힌 일자 홈 나사 머리"""
    e = 1 if y > 0 else -1; o = lathe('scr', [(y - e * 3, 0), (y - e * 3, r), (y + e * h * .6, r), (y + e * h, r * .82), (y + e * h, 0)], mat_, at=(-m, 0, z), axis='y', seg=28)
    if slot is not None: c = box('c', m - r * 1.4, m + r * 1.4, y + e * (h - .7), y + e * 5, z - r * .15, z + r * .15, mat_, RY(slot)); cut(o, c)
    return weighted(o)


def rail(mc, count, z, turn_, base, dz=0):
    """덮개에 볼트로 단 짧은 레일. 겉면 높이 z, 가운데 mc"""
    L = (count - 1) * 10.007 + 4.777; m0 = mc - L / 2; r = picatinny('rail', m0, count, z, PH, turn_, base=base); O = [r]
    for i in (0, count - 2):
        q = m0 + 4.777 + 10.007 * i + 2.6; c = lathe('c', [(z - 4.6, 2.5), (z + 9, 2.5)], PH, at=(-q, 0, 0), axis='z', seg=20); cut(r, turn(c, turn_)); s = lathe('rs', [(z - 6, 0), (z - 6, 2.4), (z - 3.9, 2.4), (z - 3.6, 2.1), (z - 3.6, 0)], ST, at=(-q, 0, 0), axis='z', seg=20); cut(s, box('c', q - .4, q + .4, -4, 4, z - 4.3, z, ST)); O.append(weighted(turn(s, turn_)))
    fin(r, .3, 1, 30); [o.data.transform(Matrix.Translation((0, 0, dz))) for o in O]; return O


# ── 몸통 ───────────────────────────────────────────────
def receiver():
    o = bar('shell', shell(), PH, 191.6, 408.4); join(o, bar('tube', [(RT * cos(t), ZT + RT * sin(t)) for t in np.linspace(0, 2 * pi, 33)[:-1]], PH, 123.6, 200)); cut(o, box('c', 226.6, 420, -40, 40, -40, -11.6, PH))
    M = [(269.2, -10.4), (259.8, -57.8, 1), (223.0, -43.2, 1), (226.2, -39.0, 1.5), (226.0, -22, 3), (226.8, -10.4)]; w = prism('well', M, PH, -15.0, 15.0); fin(w, 1.8, 2, 40); fr = loft('fair', [[(-m, a * sgn(cos(t), 2 / e), (b - 4) / 2 + (-4 - b) / 2 * sgn(sin(t), 2 / e)) for t in [2 * pi * i / 40 for i in range(40)]] for m, a, b, e in ((228, 14.9, -30, 9), (226.5, 14.9, -27.4, 8), (225.4, 14.8, -24.2, 6.5), (223.8, 14.6, -21.8, 5.2), (221.4, 14.2, -20.0, 4.2), (218.4, 13.6, -18.9, 3.4), (214, 12.6, -17.9, 2.7))], PH); weighted(fr)
    for e in (-1, 1): cut(w, prism('c', [(259.6, -18.6, 2.6), (232.8, -18.0, 2.6), (231.2, -32.4, 3), (249.6, -41.6, 4), (256.4, -38.4, 3)], PH, e * 13.2, e * 20))
    lp = prism('lip', [(259.9, -54.4), (260.0, -58.6, 1), (221.6, -43.6, 1), (224.2, -40.0)], PH, -16.5, 16.5); L = [fr]
    ch = lambda: prism('c', [(261.2, -8), (260.0, -40), (255.6, -66), (224.8, -66), (228.6, -42), (231.6, -8)], PH, -11.9, 11.9, 3)
    cut(w, ch()); cut(lp, ch()); L += [weighted(w), fin(lp, .8, 2)]
    # 속을 비운다: 구멍으로 얇은 철판 두께가 보인다
    cut(o, prism('c', [(236, -20), (236, 10.6), (430, 10.6), (430, -20)], PH, -12.2, 12.2)); u = bar('c', shell(1.5, 19), PH, 240, 430); cut(u, box('k', 200, 440, -40, 40, -40, 10.7, PH)); cut(o, u); cut(o, lathe('c', [(110, 6.7), (430, 6.7)], PH, at=(0, 0, ZT), seg=28))
    for e in (-1, 1):
        cut(o, prism('c', [(248.0, .3, 1.6), (248.0, 9.5, 1.6), (430, 9.5), (430, .3)], PH, e * 13.6, e * 30))                       # 옆면의 긴 골
        cut(o, prism('c', [(307.4, 25.4, 1.6), (307.4, 31.0, 1.6), (401.0, 31.0, 1.6), (401.0, 25.4, 1.6)], PH, e * 7.7, e * 12)); cut(o, prism('c', [(212.6, 25.6, 1.6), (212.6, 32.4, 1.6), (239.6, 32.4, 1.6), (239.6, 25.6, 1.6)], PH, e * 7.8, e * 12))
        cut(o, lathe('c', [(e * 15.2, 2.7), (e * 30, 2.7)], PH, at=(-198.4, 0, -8.0), axis='y', seg=28)); cut(o, lathe('c', [(e * 14.6, 3.0), (e * 30, 3.0)], PH, at=(-201.4, 0, 15.8), axis='y', seg=28))
    cut(o, prism('c', [(248.0, 12.4, 6.5), (248.0, 30.4, 4), (285.4, 30.4, 5.5), (285.4, 12.4, 8)], PH, -40, -1.5, 9))                 # 배출구
    P = [(0, 0)] + [(16 * cos(radians(a)), 16 * sin(radians(a))) for a in np.linspace(-1, 62, 10)]; cut(o, bar('c', [(a, b + ZT) for a, b in P], PH, 199.8, 207.8)); c = box('c', 128.9, 207.8, 2, 16, ZT - 3.9, ZT + 3.9, PH); cut(o, turn(c, 14, (0, 0, ZT)))     # 손잡이가 오가는 길과 뒤의 걸이 홈
    fin(o, .42, 1, 27); L.insert(0, o)
    for e in (-1, 1):
        L.append(weighted(lathe('rivet', [(e * 15, 0), (e * 15, 4.2), (e * 17.9, 4.2), (e * 18.7, 3.6), (e * 19.2, 2.2), (e * 19.3, 0)], PH, at=(-229.6, 0, 4.4), axis='y', seg=22)))
        for a, b in (((209, 245.6), (292, 407)) if e < 0 else ((209, 407),)): L.append(weighted(lathe('seam', [(a, 0), (a + 1, .55), (b - 1, .55), (b, 0)], PH, at=(0, e * 9.05, 23.2), seg=8)))   # 접힌 자리의 용접 비드
        for m in (297.4, 312.8): L.append(weighted(lathe('spot', [(-1.2, 0), (-1.2, 2.6), (.1, 2.5), (.55, 1.6), (.7, 0)], PH, at=(-m, e * 14.6, 17.3), axis='y', seg=14, R=RX(e * 40) @ (RZ(180) if e < 0 else RZ(0)))))
    s = lathe('ringf', [(122.8, 8.2), (122.8, 8.9), (123.4, 9.2), (126.0, 9.2), (126.6, 8.9), (126.6, 8.2)], PH, at=(0, 0, ZT), seg=40); L.append(weighted(s)); return L


def rearsight():
    b = prism('rs', [(399.0, 33.4), (399.0, 39.4, 2), (395.6, 42.8, 2), (368.6, 42.8, 2.4), (362.6, 39.4, 2), (362.6, 33.4)], PH, -10.6, 10.6); cut(b, lathe('c', [(340, 8.75), (420, 8.75)], PH, at=(0, 0, ZT), seg=56)); [cut(b, prism('c', [(393, 38.4), (372, 38.4), (372, 39.4), (393, 39.4)], PH, e * 9.8, e * 20)) for e in (-1, 1)]; L = [fin(b, .5, 2)]
    k = prism('rb', [(397.4, 41), (397.8, 46.4, 5), (393.2, 53.4, 8), (384.6, 55.6, 5), (378.4, 55.2, 2), (376, 41)], PH, -7.6, 7.6, 8); cut(k, bar('c', [(-4.2, 50.6, 1.4), (4.2, 50.6, 1.4), (4.2, 70), (-4.2, 70)], PH, 350, 420)); A = (-371.0, 0, 58.5); T = RY(22.5); cut(k, lathe('c', [(-30, 9.1), (10, 9.1)], PH, at=A, axis='z', seg=48, R=T)); L.append(fin(k, .6, 2)); L.append(screw(392.4, -7.6, 45.8, 3.0, PH, 60, .6)); L.append(screw(392.4, 7.6, 45.8, 3.0, PH, 60, .6))
    d = lathe('drum', [(-15, 0), (-15, 8.7), (-3.2, 8.7), (-2.6, 8.3), (-2.0, 8.3), (-1.4, 8.7), (-.5, 8.7), (0, 8.2), (0, 7.0), (-9.6, 7.0), (-9.6, 0)], PH, at=A, axis='z', seg=36, R=T)
    cut(d, lathe('c', [(373, 1.7), (386, 1.7)], PH, at=(0, 0, ZS), seg=28)); cut(d, lathe('c', [(379.0, 1.7), (381.0, 3.4), (386, 3.4)], PH, at=(0, 0, ZS), seg=28))
    cut(d, box('c', 358, 368, -3.0, 3.0, 53.0, 62, PH))                                            # 조준선이 지나가는 앞턱
    for a, r in ((90, 1.2), (-90, 1.5)): c = lathe('c', [(5, r), (12, r)], PH, axis='x', seg=20); c.data.transform(Matrix.Translation(A) @ T.to_4x4() @ Matrix.Translation((0, 0, -4.6)) @ Matrix.Rotation(radians(a), 4, 'Z')); cut(d, c)
    L.append(fin(d, .18, 1, 40)); s = lathe('ds', [(-10, 0), (-10, 3.4), (-7.4, 3.4), (-6.8, 2.8), (-6.8, 0)], ST, at=A, axis='z', seg=28, R=T); L.append(weighted(s)); return L


def lower():
    """플라스틱 손잡이틀과 손잡이, 방아쇠울"""
    P = [(268.6, -12.2), (409.4, -12.2), (409.4, -30.4, 1.5), (405.0, -34.8, 6), (395.6, -36.8, 6), (388.0, -41.4, 9), (380.0, -52.6, 9), (373.0, -57.8, 11), (260.0, -58.4, 1.2)]; o = prism('housing', P, PT, -15.6, 15.6, 8)
    cut(o, box('c', 316, 334, -4.4, 4.4, -70, -20, PT)); cut(o, box('c', 262.5, 276, -6.6, 6.6, -70, -44, PT)); [cut(o, lathe('c', [(e * 14.7, 11.4), (e * 20, 11.4)], PT, at=(-343.4, 0, -31.4), axis='y', seg=36)) for e in (-1, 1)]; cut(o, lathe('c', [(-14.4, 6.2), (-20, 6.2)], PT, at=(-268.9, 0, -34.8), axis='y', seg=28)); [cut(o, lathe('c', [(e * 14.6, 4.3), (e * 20, 4.3)], PT, at=(-268.4, 0, -51.4), axis='y', seg=22)) for e in (-1, 1)]; cut(o, prism('c', [(276.0, -26.4, 3), (269.6, -26.0, 2), (264.6, -32), (262.4, -47.4, 2), (268.0, -43.4, 4), (276.0, -40.0, 5)], PT, -14.5, -20)); fin(o, 1.5, 2, 35); L = [o]
    G = [((339, -46), (383.5, -42), 13.6, 3), ((343, -60), (386.2, -53.4), 14.0, 2.9), ((347.6, -70.5), (388.0, -61.4), 14.2, 2.8), ((351.0, -80), (391.0, -67.6), 14.3, 2.7), ((353.4, -89.4), (396.4, -76.4), 14.5, 2.6), ((357.4, -98), (402.2, -85.8), 14.8, 2.5), ((363.6, -110), (409.6, -97.6), 15.2, 2.5), ((370.4, -123), (417.2, -109.8), 15.5, 2.5), ((376.4, -134.4), (423.0, -119.2), 15.7, 2.6), ((379.4, -141.4), (425.8, -123.8), 15.8, 2.7), ((379.2, -147.4), (427.0, -126.4), 15.6, 2.8), ((378.8, -150.2), (426.4, -128.4), 15.0, 2.8), ((380.6, -152.0), (424.6, -129.8), 13.6, 2.7), ((385, -151.6), (420.6, -130.4), 11, 2.6)]
    from scipy.interpolate import PchipInterpolator as PC
    A = np.array([[*f, *b, w, e] for f, b, w, e in G]); t = np.r_[0, np.cumsum(np.hypot(*(np.diff(A[:, :2], axis=0) + np.diff(A[:, 2:4], axis=0)).T / 2))]; u = np.unique(np.r_[np.linspace(0, t[9], 18), t[9:]]); q = PC(t, A)(u); L.append(weighted(rings('grip', [((a, b), (c, d), w, e) for a, b, c, d, w, e in q], PT)))
    g = prism('guard', [(278.8, -50), (279.0, -61.4, 2), (284.4, -66.8, 3), (295.2, -93.2, 9), (304, -98.7, 6), (337.4, -97.9, 8), (347, -92.6, 8), (360, -92.0), (360, -50)], PT, -6.2, 6.2, 9); cut(g, prism('c', [(289.0, -58.0, 3), (290.6, -64.0, 4), (299.6, -89.0, 6), (306, -94.9, 5), (336.0, -94.0, 7), (349.6, -86.0, 7), (350.6, -78.0, 7), (341.6, -58.0)], PT, -30, 30, 9)); fin(g, 1.3, 3, 40); L.append(g)
    b = lathe('mbut', [(-13, 0), (-13, 5.4), (-16.2, 5.4), (-16.8, 4.9), (-16.8, 0)], ST, at=(-268.9, 0, -34.8), axis='y', seg=32); [cut(b, lathe('c', [(-20, r + .35), (-16.45, r + .35), (-16.45, r - .35), (-20, r - .35), (-20, r + .35)], ST, at=(-268.9, 0, -34.8), axis='y', seg=24)) for r in (1.7, 3.2)]; L.append(weighted(b)); L += [screw(268.4, e * 15.0, -51.4, 3.9, ST, 40, 1.0) for e in (-1, 1)]
    for e in (-1, 1):                                                                              # 조정간 표시
        R = RX(90) if e < 0 else RZ(180) @ RX(90)
        for s, m, z, c in (('S', 341.2, -48.4, PA), ('E', 329.4, -42.6, 'redplug'), ('F', 326.6, -30.4, 'redplug')): L.append(text('sel', s, 5.2, (-m, e * 15.62, z), R, c, .03))
    return L


def selector():
    L = []
    for e in (-1, 1):
        p = prism('lev', [(359.2, -15.2, 2.4), (354.6, -14.6, 3), (336.4, -26.6, 7), (333.6, -35.6, 7), (339.0, -43.6, 8), (347.6, -42.6, 6), (351.6, -31.4, 14)], PO, e * 14.9, e * 18.4, 6); fin(p, 1.1, 2, 40); L.append(p); L.append(weighted(lathe('ax', [(e * 13, 0), (e * 13, 5.2), (e * 18.9, 5.2), (e * 19.4, 4.7), (e * 19.4, 0)], PO, at=(-343.0, 0, -32.0), axis='y', seg=36))); q = box('idx', 341.4, 342.6, e * 18.0, e * 18.46, -42.4, -38.4, PA, None); L.append(q)
    return L


def trigger():
    o = prism('trig', [(333.0, -50), (331.4, -60, 8), (330.8, -72, 14), (327.6, -81.4, 10), (321.6, -89.4, 1.4), (318.2, -88.8, 1.4), (322.6, -80.4, 12), (325.0, -73, 12), (324.6, -66.6, 8), (320.2, -58, 6), (318, -50)], PH, -3.9, 3.9, 8); return [fin(o, 1.3, 3, 25)]


def catch():
    """탄창집 뒤의 누름판"""
    o = prism('catch', [(265.4, -46), (270.6, -46), (270.6, -60, 3), (270.8, -65.4, 2), (274.2, -72.0, 2), (273.2, -75.4, 1.6), (270.0, -75.2, 1.6), (267.0, -67.0, 3), (265.4, -60, 3)], PH, -5.8, 5.8, 6); join(o, prism('b', [(269.4, -66.2, 1), (268.6, -72.8, 1), (273.6, -75.6, 1.6), (274.8, -71.6, 1.6)], PH, -8.6, 8.6)); return [fin(o, .8, 1)]


def bolt():
    S_ = both([(12.0, -9.4), (12.0, 10.9), (14.0, 12.2)] + [(14.0 * cos(t) ** .8, 13.4 + 7.2 * sin(t) ** .9) for t in np.linspace(.12, 1.3, 8)]); o = bar('bolt', S_, ST, 254, 337); join(o, lathe('head', [(248.4, 9.4), (249.2, 10.2), (256, 10.2)], ST, at=(0, 0, 6.0), seg=48)); cut(o, lathe('c', [(240, 5.6), (250.4, 5.6)], ST, at=(0, 0, 6), seg=32)); cut(o, box('c', 261, 277, -20, -12.6, 13.3, 14.3, ST)); return [fin(o, .3, 1, 40)]


def charge():
    """왼쪽 앞의 장전 손잡이. 관 가운데를 축으로 눕거나 선다"""
    c0 = 132.9; k = 26; R_ = []
    for h, a, b in ((9.2, 6.6, 4.7), (10.6, 7.3, 5.4), (12.2, 7.6, 5.7), (22, 7.7, 5.8), (28.4, 7.6, 5.7), (30.6, 7.25, 5.35), (32.0, 6.5, 4.6), (33.0, 5.1, 3.4), (33.6, 3.0, 1.8)): R_.append([(-c0 + a * sgn(cos(t), .82), h, ZT + b * sgn(sin(t), .82)) for t in [2 * pi * i / k for i in range(k)]])
    o = loft('knob', R_, PO)
    for i in range(5): y = 15.4 + 3.2 * i; [cut(o, box('c', c0 - 12, c0 + 12, y, y + 1.3, ZT + e * 5.0, ZT + e * 9, PO)) for e in (-1, 1)]
    fin(o, .3, 1, 34); s = box('stem', c0 - 3.5, c0 + 3.5, 0, 11, ZT - 3.5, ZT + 3.5, ST); fin(s, .8, 2); r = weighted(lathe('rod', [(127.4, 0), (127.4, 5.4), (128.2, 6.2), (168, 6.2), (169, 5.4), (169, 0)], ST, at=(0, 0, ZT), seg=32)); return [turn(q, 14, (0, 0, ZT)) for q in (o, s, r)]


def rounds():
    """튀어나가는 9mm 탄피"""
    c = lathe('case', [(0, 0), (0, 4.6), (.3, 4.96), (1.1, 4.96), (1.4, 4.35), (2.2, 4.35), (2.8, 4.96), (19.1, 4.80), (19.1, 4.45), (15, 4.4)], BR, seg=32); c.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); c.data.flip_normals(); return [weighted(c)]


def topmount():
    """몸통 관 위에 물리는 낮은 집게식 레일"""
    zt = 47.6; r = picatinny('top', 252.0, 11, zt, PH, 0, base=1.6); s = bar('saddle', both([(8.0, 39.9), (9.8, 39.4, 1), (9.8, 34.6, 1.6), (6, 34)]), PH, 254, 355); cut(s, lathe('c', [(230, 8.62), (380, 8.62)], PH, at=(0, 0, ZT), seg=72)); join(r, s); cut(r, bar('c', [(-3.2, 43.4), (3.2, 43.4), (3.2, 60), (-3.2, 60)], PH, 240, 370)); fin(r, .35, 1, 30); L = [r]
    for mc in (299.4, 343.0):
        for e in (-1, 1):
            j = bar('jaw', [(e * 9.4, 41.6, 1), (e * 12.6, 41.0, 1.4), (e * 13.4, 34, 3), (e * 12.4, 27.0, 1.4), (e * 9.3, 25.8, .8), (e * 8.85, 28.4), (e * 9.0, 32.0), (e * 9.4, 35.6)], PH, mc - 7.2, mc + 7.2); L.append(fin(j, .5, 2)); L.append(screw(mc, e * 13.0, 35.0, 3.4, ST, 90 if e > 0 else None, 1.3))
            if e < 0: h = lathe('c', [(-20, 1.75), (-13.4, 1.75)], ST, at=(-mc, 0, 35.0), axis='y', seg=6); cut(L[-1], h)
    return L


# ── 앞부분 ─────────────────────────────────────────────
def barrel(d, m1, lugs=True):
    """소염기를 뺀 총열. 끝이 m=d, 끼우는 어깨가 d+14"""
    P = [(d, 0), (d, 5.3), (d + .8, 6.1), (d + 1.8, 6.1)]
    for i in range(6): q = d + 2.2 + i * 1.8; P += [(q, 6.1), (q + .7, 5.4), (q + 1.4, 6.1)]
    P += [(d + 14.0, 6.1), (d + 14.2, 6.6), (d + 14.8, 7.0), (d + 40, 7.0), (d + 40.4, 7.6), (m1, 7.6), (m1, 0)]; o = lathe('barrel', P, PH, seg=36)
    cut(o, lathe('c', [(d - 6, 4.5), (d + 70, 4.5)], PH, seg=24)); L = [weighted(o)]
    if lugs:
        for a in (90, 210, 330): g = prism('lug', [(d + 21.6, 6.4), (d + 24.8, 8.7, .8), (d + 31.4, 8.7, .8), (d + 32, 6.4)], PH, -2.9, 2.9); turn(g, a - 90); L.append(fin(g, .4, 2))
    return L


def frontsight(d, collar=True, sd=False):
    """관 끝을 막고 총열을 무는 가늠쇠 뭉치. 기준 위치에서 d 만큼 뒤로"""
    o = lathe('plug', [(34.0 + d, 0), (34.0 + d, 5.0), (35.2 + d, 7.4), (37.4 + d, 8.8), (48.6 + d, 8.8), (49.4 + d, 8.5), (49.4 + d, 0)], PH, at=(0, 0, ZT), seg=36); N_ = prism('neck', [(37.0 + d, 34), (38.6 + d, 41.0, 6), (38.4 + d, 49.8), (51.4 + d, 49.8), (50.6 + d, 41.0, 6), (49.0 + d, 34)], PH, -5.2, 5.2, 7); join(o, N_)
    if sd: w = bar('web', both([(7.4, 26), (7.0, 21.0, 2), (11.4, 17.4, 1), (8, 15)]), PH, 36.4 + d, 48.6 + d); cut(w, lathe('c', [(0, 20.05), (90, 20.05)], PH, seg=96)); join(o, w)
    else: join(o, prism('web', [(36.2 + d, 2), (36.0 + d, 9.5), (37.6 + d, 17, 6), (35.6 + d, 25), (49.0 + d, 25), (48.2 + d, 2)], PH, -6.6, 6.6, 7)); c = lathe('col', [(35.8 + d, 9.6), (37.2 + d, 10.8), (48.0 + d, 10.8), (48.6 + d, 10.4)], PH, seg=36); join(o, c); cut(o, lathe('c', [(20 + d, 7.0), (70 + d, 7.0)], PH, seg=36))
    fin(o, .55, 1, 33); L = [o]; r = lathe('hood', [(37.6 + d, 7.6), (37.6 + d, 9.0), (38.4 + d, 9.5), (51.6 + d, 9.5), (52.4 + d, 9.0), (52.4 + d, 7.6), (37.6 + d, 7.6)], PH, at=(0, 0, ZS), seg=40); L.append(fin(r, .3, 1, 34)); p = prism('post', [(46.8 + d, 47.6), (46.8 + d, 52.4), (45.8 + d, ZS), (43.6 + d, ZS), (42.6 + d, 52.4), (42.6 + d, 47.6)], PH, -.95, .95); L.append(fin(p, .15, 1)); q = prism('pb', [(48.6 + d, 47.4), (48.6 + d, 50.2, 1), (40.8 + d, 50.2, 1), (40.8 + d, 47.4)], PH, -3.6, 3.6); L.append(fin(q, .4))
    if not sd: L += [screw(40.8 + d, e * 6.4, 10.4, 3.4, PH, None, 1.2) for e in (-1, 1)]
    L += [screw(39.2 + d, e * 6.6, 21.0, 2.0, PH, None, 1.1) for e in (-1, 1)] if not sd else []; return L


def fronttube(m0, m1=123.8):
    """받침부에서 가늠쇠까지 이어지는 관"""
    o = lathe('ftube', [(m0, 5), (m0, RT), (m0 + 18, RT), (m0 + 18.3, 7.9), (m0 + 19.7, 7.9), (m0 + 20, RT), (m1, RT), (m1, 5)] if m1 - m0 > 40 else [(m0, 5), (m0, RT), (m1, RT), (m1, 5)], PH, at=(0, 0, ZT), seg=56); return weighted(o)


HG = both([(10.2, 24.4, 1.4), (17.0, 21.4, 6), (23.0, 13.4, 9), (25.2, 3.6, 12), (23.4, -6.4, 10), (15.4, -14.6, 7), (6.0, -15.9, 6)])
def panels(o, S_, L, spec, m=PT, d=.95):
    """덮개 옆면을 눌러 들어가게 하고 거친 면을 깐다. spec: (m0, m1, z0, z1)"""
    for m0, m1, z0, z1 in spec:
        for e in (-1, 1):
            q = lambda g: prism('c', [(m0 - g, z0 - g, 1.6 + g), (m1 + g, z0 - g, 1.6 + g), (m1 + g, z1 + g, 1.6 + g), (m0 - g, z1 + g, 1.6 + g)], m, e * 6, e * 45); c = q(.7); cut(c, bar('k', off(S_, -d - .5), m, m0 - 9, m1 + 9)); cut(o, c); p = bar('panel', off(S_, -d + .55), m, m0 - 5, m1 + 5); cut(p, q(0), op='INTERSECT'); cut(p, bar('k', off(S_, -d - 2.5), m, m0 - 9, m1 + 9)); L.append(fin(p, .3, 2, 34))


def guard_std():
    S_ = fillet(HG, 7); o = bar('hg', S_, PO, 68.6, 181.8); L = []; panels(o, S_, L, [(72.6, 178.6, 8.6, 20.4), (72.6, 178.6, -11.4, -2.4)]); ch = lambda: lathe('c', [(30, 9.2), (220, 9.2)], PO, at=(0, 0, ZT), seg=48); cut(o, ch()); fin(o, .5, 1, 30); L.append(o)
    b = bar('hgr', off(S_, .55), PO, 181.6, 190.9); cut(b, ch()); L.append(fin(b, .9, 2, 34)); f = bar('hgf', off(S_, .35), PO, 50.2, 68.8); cut(f, prism('c', [(45, -8), (50, -8), (55.6, -20), (45, -20)], PO, -40, 40)); cut(f, ch())
    for e in (-1, 1): cut(f, lathe('c', [(e * 18, 5.2), (e * 40, 5.2)], PO, at=(-58.6, 0, 14.0), axis='y', seg=36))
    fin(f, 1.0, 2, 34); L.append(f)
    for e in (-1, 1):
        q = screw(58.6, e * 20.6, 14.0, 4.3, ST, 45, 1.4); L.append(q)
    return L


def std():
    L = barrel(0, 60) + frontsight(0) + [fronttube(49.0)] + guard_std()
    L += rail(98, 5, 25.4, 180, 3.8); L += rail(98, 5, 33.0, 90, 3.0, 2.6); L += rail(98, 5, 33.0, 270, 3.0, 2.6); return L


KS = both([(9.8, 23.8, 1.4), (15.4, 21.0, 6), (20.0, 13.0, 8), (21.2, 3.0, 10), (19.4, -7.6, 9), (13.0, -15.6, 7), (5.0, -16.6, 6)])
def short():
    D = 73.0; L = barrel(D + 18.6, 150, False) + frontsight(D) + [fronttube(D + 49.0, 124.6)]; S_ = fillet(KS, 7); o = bar('khg', S_, PO, 123.4, 190.6); ch = lathe('c', [(100, 9.2), (220, 9.2)], PO, at=(0, 0, ZT), seg=48); cut(o, ch); cut(o, prism('c', [(118, 26), (123.4, 26), (126.2, 6), (126.2, -30), (118, -30)], PO, -40, 40)); fin(o, .9, 3, 32); L.append(o); b = bar('khr', off(S_, .55), PO, 183.0, 191.0); cut(b, lathe('c', [(100, 9.2), (220, 9.2)], PO, at=(0, 0, ZT), seg=48)); L.append(fin(b, .9, 2, 34))
    from scipy.interpolate import PchipInterpolator as PC
    G = [((134, -4), (186, -4), 16, 3), ((137, -14), (183, -14), 15.8, 2.9), ((141.2, -22), (179.6, -22), 15.0, 2.7), ((143.6, -31), (177.6, -31), 14.4, 2.5), ((144.6, -48), (177.0, -48), 14.6, 2.4), ((144.4, -66), (177.6, -66), 15.0, 2.4), ((143.8, -82), (179.0, -82), 15.2, 2.5), ((142.4, -92), (180.4, -92), 15.6, 2.6), ((142.2, -97.4), (180.6, -97.4), 15.4, 2.7), ((143.4, -100.0), (179.4, -100.0), 14.2, 2.7), ((147, -101.0), (175.6, -101.0), 11, 2.6)]; A = np.array([[*f, *b, w, e] for f, b, w, e in G]); t = -A[:, 1]; u = np.unique(np.r_[np.linspace(4, 92, 24), t[7:]]); L.append(weighted(rings('vgrip', [((a, b), (c, d), w, e) for a, b, c, d, w, e in PC(t, A)(u)], PT)))
    h = prism('stop', [(124.8, -9), (124.6, -27, 5), (128.6, -33.4, 3), (133.0, -31.6, 3), (134.6, -20, 9), (143, -13), (143, -9)], PO, -13.6, 13.6, 8); fin(h, 2.0, 4, 40); L.append(h); L += rail(155, 4, 28.8, 90, 3.0, 1.6); L += rail(155, 4, 28.8, 270, 3.0, 1.6); return L


SDS = [(23.6 * cos(t), 23.6 * sin(t)) for t in np.linspace(0, 2 * pi, 73)[:-1]]
def sd():
    L = frontsight(0, sd=True) + [fronttube(49.0)]; P = [(-120, 6.4), (-120, 17.6), (-119.2, 18.6), (-113.4, 18.6), (-112.8, 18.0), (-111.6, 18.0), (-110.6, 19.4), (-109.8, 20.0), (62, 20.0), (62, 0)]; o = lathe('can', P, PH, seg=52); cut(o, lathe('c', [(-130, 16.2), (-118.4, 15.6), (-118.4, 8.4), (-116.2, 5.2), (0, 5.2)], PH, seg=32))
    for i in range(6): c = lathe('c', [(-125, 1.5), (-116.6, 1.5)], PH, at=(0, 12.0 * cos(i * pi / 3), 12.0 * sin(i * pi / 3)), seg=10); cut(o, c)
    for i in range(12): c = box('c', -119.6, -112.9, 17.7, 25, -.8, .8, PH); cut(o, turn(c, i * 30 + 15))
    fin(o, .3, 1, 30); L.append(o); k = lathe('nut', [(52.6, 19.8), (52.6, 21.2), (53.2, 21.8), (59.4, 21.8), (60.0, 21.2), (60, 19.8)], PH, seg=48); [cut(k, turn(box('c', 50, 58.0, 21.0, 25, -1.3, 1.3, PH), i * 45 + 22.5)) for i in range(8)]; cut(k, lathe('c', [(30, 9.0), (100, 9.0)], PH, at=(0, 0, ZT), seg=48)); L.append(fin(k, .3, 1)); b = 23.6
    R_ = [(59.8, 18), (59.8, b - 1.2), (61.0, b), (120.0, b)]                                       # 뒤쪽은 둥근 덮개. 가로 홈이 촘촘하다
    for i in range(8): q = 122.0 + 7.0 * i; R_ += [(q, b), (q + .8, b - 1.4), (q + 2.8, b - 1.4), (q + 3.6, b)]
    R_ += [(181.0, b), (182.0, b + .7), (189.8, b + .7), (190.9, b - .3), (190.9, 18)]; g = lathe('sdhg', R_, PO, seg=48); ch = lambda: lathe('c', [(30, 9.2), (220, 9.2)], PO, at=(0, 0, ZT), seg=48); cut(g, ch()); cut(g, box('c', 55, 200, -9.2, 9.2, 21.6, 40, PO)); weighted(g); L.append(g)
    L += rail(91, 5, 32.6, 180, 3.8); L += rail(91, 5, 32.6, 90, 3.8); L += rail(91, 5, 32.6, 270, 3.8); return L


# ── 개머리판 ───────────────────────────────────────────
def cap(wide=False):
    """받침부 뒤를 덮는 마개. 옆면 아래 띠는 밀대가 지나가면 더 넓다"""
    S_ = shell(-1.25); o = bar('cap', S_, PH, 407.6, 455.0); cut(o, box('c', 400, 460, -40, 40, -60, -10.6, PH)); cut(o, prism('c', [(440.6, 50), (440.6, 39.65, 5), (454.6, 13.0, 2), (470, 13), (470, 50)], PH, -40, 40, 8)); cut(o, bar('c', shell(-.12), PH, 400, 409.8))
    for e in (-1, 1): cut(o, prism('c', [(411.8, 25.2, 1.6), (411.8, 32.2, 1.6), (428.4, 32.2, 1.6), (425.6, 25.2, 2)], PH, e * 8.4, e * 20))
    if wide: join(o, bar('band', both([(23.4, -11.0, 2), (23.4, 9.2, 2), (18.2, 11.2)]), PH, 407.8, 455.4))
    e_ = bar('c', off(shell(-1.25), -3.0), PH, 400, 470); cut(e_, prism('k', [(400, 60), (429.0, 60), (451.9, 16.4), (451.9, -30), (400, -30)], PH, -40, 40)); cut(e_, box('k', 400, 480, -40, 40, -40, 16.6, PH)); cut(o, e_)
    fin(o, .6, 1, 28); L = [o]; g = prism('lug', [(409.8, -9), (409.8, -30.8, 1), (442.4, -31.0, 1.5), (454.6, -12.4, 1), (454.6, -9)], PH, -14.0, 14.0); L.append(fin(g, .9, 2))
    for e in (-1, 1): L.append(weighted(lathe('boss', [(e * 13, 0), (e * 13, 8.6), (e * 14.5, 8.6), (e * 15.0, 8.0), (e * 15.0, 5.4), (e * 14.5, 5.0), (e * 14.5, 0)], PH, at=(-424, 0, -21), axis='y', seg=32))); L.append(screw(424, e * 14.6, -21, 4.6, ST, 25, 1.4))
    return L


def slide():
    """밀어 넣는 금속봉 두 줄과 어깨받침"""
    L = cap(True); n = prism('nub', [(454, -9.4), (454, 13.6), (472.0, 13.4, 6), (479.6, 6.8, 4), (479.6, -9.4, 3)], PH, -11.6, 11.6, 8); L.append(fin(n, 1.6, 3)); lv = prism('latch', [(454.8, -9), (444.2, -28.6, 2), (444.2, -32.0, 4), (448.0, -36.8, 4), (456.6, -36.8, 5), (460.8, -31, 6), (460.4, -9)], PH, -9.4, 9.4, 8); [cut(lv, box('c', 459.6, 470, -20, 20, -25.4 - 2.6 * i, -24.4 - 2.6 * i, PH)) for i in range(3)]; L.append(fin(lv, 1.0, 2))
    for e in (-1, 1):
        r = bar('rod', [(e * 15.6, -11.6, 1.6), (e * 21.0, -11.6, 1.6), (e * 21.0, 6.4, 1.6), (e * 15.6, 6.4, 1.6)], PH, 420, 629); cut(r, prism('c', [(462, -8.8, 1), (462, 3.4, 1), (640, 3.4), (640, -8.8)], PH, e * 20.4, e * 30)); L.append(fin(r, .5, 2)); w = prism('wing', [(632, 21), (618.4, 17.4, 4), (615.2, 13.6, 3), (611.6, 6.4, 2), (611.6, -11.8, 3), (619.2, -15.2, 6), (625.4, -19.6, 6), (631, -27), (640, -27), (640, 21)], PT, e * 13.4, e * 24.6, 8); L.append(fin(w, 2.2, 4, 40))
    from scipy.interpolate import PchipInterpolator as PC
    G = [((641, 24.4), (649, 24.2), 12, 2.4), ((636, 23.4), (651.4, 22.8), 17.6, 2.7), ((631.4, 21.0), (653.6, 20.4), 21.6, 3), ((629.4, 15), (654.9, 15), 24.0, 3.2), ((628.8, 5), (654.8, 5), 24.8, 3.3), ((629.4, -8), (654.4, -8), 24.8, 3.2), ((631.0, -17), (654.2, -17), 23.6, 3), ((632.4, -27), (654.2, -27), 20.4, 2.8), ((634.6, -40), (654.7, -40), 18.0, 2.6), ((637.2, -55), (656.4, -55), 17.4, 2.5), ((639.6, -69), (660.2, -69), 17.2, 2.5), ((641.8, -78), (661.0, -78), 16.4, 2.4), ((645.2, -85), (658.6, -85), 13.8, 2.3), ((648.4, -88.8), (655.0, -88.8), 9, 2.2)]; A = np.array([[*f, *b, w, e] for f, b, w, e in G]); t = -A[:, 1]; u = np.unique(np.r_[t[:4], np.linspace(-15, 78, 26), t[11:], 82, 87]); L.append(weighted(rings('pad', [((a, b), (c, d), w, e) for a, b, c, d, w, e in PC(t, A)(u)], PT, 32))); return L


def fixed():
    L = cap(); from scipy.interpolate import PchipInterpolator as PC
    G = [(453.6, 12.6, -31.0, 17.4, 3.2), (458, 13.0, -31.6, 18.4, 3.2), (470, 13.4, -33.0, 19.0, 3.1), (486, 13.4, -36.0, 19.0, 3.0), (510, 13.0, -44.4, 18.6, 2.9), (545, 12.4, -58.6, 18.0, 2.8), (590, 11.6, -77.6, 17.8, 2.8), (630, 10.9, -94.4, 18.0, 2.9), (656, 10.4, -104.6, 18.2, 3.0), (668.4, 10.2, -108.4, 18.2, 3.1)]; A = np.array(G); u = np.unique(np.r_[453.6, 455.4, np.linspace(458, 668.4, 24)]); k = 44; R_ = []
    for m, a, b, w, e in PC(A[:, 0], np.c_[A[:, 0], A[:, 1:]])(u): c, h = (a + b) / 2, (a - b) / 2; R_.append([(-m, w * sgn(cos(t), 2 / e), c + h * sgn(sin(t), 2 / e)) for t in [2 * pi * i / k for i in range(k)]])
    q = bar('fill', [(p[1], p[2]) for p in R_[0]], PT, 441, 455.2); cut(q, prism('c', [(430, 30), (460, 30), (460, -10.9), (455.0, -10.9), (443.0, -31.0), (443.0, -50), (430, -50)], PT, -40, 40)); L.append(fin(q, .5, 1, 40))   # 마개 아래 빗면을 메운다
    o = loft('fst', R_, PT); cut(o, prism('c', [(600, -100), (600, -75.6, 3), (614, -80.6, 3), (614, -100)], PT, -4.8, 4.8)); L.append(fin(o, .7, 2, 40)); L.append(weighted(lathe('sb', [(-6, 2.0), (6, 2.0)], ST, at=(-607, 0, -82.6), axis='y', seg=18)))   # 멜빵 걸이 홈과 가로막대
    E_ = [(q[1], q[2]) for q in R_[-1]]; B_ = []                                                    # 고무 받침: 끝 단면을 그대로 잇는다
    for m, d in ((667.6, .2), (669.2, .9), (676.4, .9), (678.8, .1), (680.2, -1.8), (680.8, -4.6)): B_.append([(-m, y, z) for y, z in off(E_, d)])
    b = loft('butt', B_, RU)
    for i in range(8): cut(b, box('c', 679.5, 690, -30, 30, -9.0 - 10.6 * i, -7.2 - 10.6 * i, RU))
    L.append(weighted(b)); return L


def none():
    L = cap(); p = prism('plate', [(454.0, 11.8), (457.8, 11.4, 1.4), (457.8, -12.4, 3), (446.2, -31.6, 2), (440.6, -31.6), (454.0, -11.6)], PH, -14.6, 14.6); L.append(fin(p, 1.0, 3)); b = prism('boss', [(456, -3.6, 2), (463.6, -3.6, 2), (463.6, -13.6, 2), (456, -13.6, 2)], PH, -4.8, 4.8); cut(b, lathe('c', [(-9, 2.1), (9, 2.1)], PH, at=(-460.4, 0, -8.6), axis='y', seg=16)); L.append(fin(b, .5, 1)); r = lathe('ring', [(2.0 * cos(t), 13.0 + 2.0 * sin(t)) for t in [i * 2 * pi / 10 for i in range(11)]], ST, at=(-460.4, 0, -21.0), axis='x', seg=32); L.append(weighted(r)); return L


# ── 탄창 ───────────────────────────────────────────────
ZM = [0, 40, 60, 80, 100, 120, 140, 160, 180, 200]
def curve():
    from scipy.interpolate import PchipInterpolator as PC
    return PC(ZM, [260.2, 257.4, 254.6, 250.7, 245.9, 239.6, 231.2, 221.4, 211.2, 200.6]), PC(ZM, [231.8, 228.3, 225.0, 219.9, 213.4, 206.4, 198.8, 189.8, 179.6, 169.0])


def box_mag(z1, floor):
    """휜 철판 탄창. 앞쪽 4분의 1 지점에 이음 골이 있다"""
    rear, front = curve(); U = [(0, 9.0), (.02, 10.6), (.07, 11.3), (.61, 11.3), (.63, 10.7), (.72, 10.7), (.735, 11.3), (.745, 10.1), (.775, 10.1), (.785, 11.0), (.92, 11.0), (.975, 10.0), (1, 8.2)]; R_ = []; n = int((z1 - 9) / 6.6)
    for z in np.linspace(9, z1, n):
        a, b = float(rear(z)), float(front(z)); s = max(0, min(1, (z - 9) / 40)) * .47; R_.append([(-(a + (b - a) * u), -y, -z - (u - .5) * (b - a) * s) for u, y in U] + [(-(a + (b - a) * u), y, -z - (u - .5) * (b - a) * s) for u, y in reversed(U)])
    o = weighted(loft('mag', R_, PH)); L = [o]
    if not floor: return L
    a, b = Vector((float(rear(z1)), -z1 - (-.5) * (float(front(z1)) - float(rear(z1))) * .47)), Vector((float(front(z1)), -z1 - .5 * (float(front(z1)) - float(rear(z1))) * .47)); d = (b - a).normalized(); q = Vector((d.y, -d.x)); q = q if q.y < 0 else -q
    pt = lambda s, t: tuple(a + d * s + q * t); W_ = (b - a).length; f = prism('floor', [(*pt(-.9, -3.6), .8), (*pt(-1.2, 1.5), 1), (*pt(W_ + 1.7, 1.5), 1), (*pt(W_ + 1.2, -1.8), 1), (*pt(W_ - .5, -1.8), .5), (*pt(1.5, -1.8), .5)], PH, -12.2, 12.2); L.append(fin(f, .6, 2)); return L


def lips(L):
    """맨 위의 밀대와 탄을 무는 입술"""
    fo = prism('follow', [(257.6, -5.8, 2), (234.6, -4.6, 3), (234.0, -13), (257.8, -13)], PO, -7.4, 7.4); L.append(fin(fo, .8, 2))
    for e in (-1, 1): p = bar('lip', [(e * 11.2, -11), (e * 11.2, -5.4, 2.4), (e * 8.0, -2.2, 1.6), (e * 5.0, -2.2, .5), (e * 5.0, -3.2, .5), (e * 7.6, -3.4, 1.2), (e * 10.0, -6.0, 1.8), (e * 10.0, -11)], PH, 240.0, 259.0); L.append(fin(p, .25, 1))
    return L


def drum():
    """50발 원통 탄창"""
    L = box_mag(82, False); lips(L); c = Vector((223.4, 0, -111.0)); T = RY(-15.5); A = (-c.x, 0, c.z); h = 19.4
    P = [(-h, 0), (-h, 17), (-h + 1.2, 18.4), (-h + 1.2, 40), (-h, 41.6), (-h, 47.6), (-h + 2.4, 50.4), (-h + 6, 51.4), (h - 9.4, 51.4), (h - 8.8, 52.6), (h - 5.0, 52.6), (h - 4.2, 51.4), (h - 2.2, 50.4), (h, 47.6), (h, 0)]; o = lathe('drum', P, PO, at=A, seg=54, R=T)
    for i in range(12):                                                                            # 앞면의 방사형 골
        k = box('c', -h - 6, -h + 2.2, 22, 37, -2.2, 2.2, PO); fin(k, 1.6, 1); k.data.transform(Matrix.Translation(A) @ T.to_4x4() @ Matrix.Rotation(radians(30 * i + 15), 4, 'X')); cut(o, k)
    fin(o, .5, 1, 28); L.append(o); q = lathe('hub', [(-h - 3.0, 0), (-h - 3.0, 9.6), (-h - 1.8, 11), (-h + 2, 11)], PH, at=A, seg=32, R=T); cut(q, *[(lambda w: (w.data.transform(Matrix.Translation(A) @ T.to_4x4()), w)[1])(box('c', -h - 6, -h - 1.4, -7.6, 7.6, -1.1, 1.1, PH))]); L.append(fin(q, .5, 1))
    n = rings('neck', [((222.8, -54.4), (257.4, -59), 14.4, 5), ((220.0, -63), (255.0, -69), 16.4, 5), ((219.6, -78), (249, -86), 19, 4)], PO); L.append(fin(n, .5, 2, 40)); r = lathe('back', [(h - 1, 24), (h + 1.6, 23), (h + 1.6, 0)], PO, at=A, seg=48, R=T); L.append(fin(r, .8, 1))
    for i in range(6):
        w = lathe('sc', [(h - 2, 0), (h - 2, 2.6), (h + .7, 2.6), (h + 1.0, 2.2), (h + 1.0, 0)], ST, seg=20); cut(w, box('c', h + .4, h + 3, -3, 3, -.4, .4, ST)); w.data.transform(Matrix.Translation(A) @ T.to_4x4() @ Matrix.Rotation(radians(60 * i), 4, 'X') @ Matrix.Translation((0, 0, 42.6))); L.append(weighted(w))
    return L


SOCKETS.update({'optic': (304.4, 0, 47.6), 'optic0': (274.4, 0, 47.6), 'optic1': (336.4, 0, 47.6), 'irons': (378.6, 0, ZS), 'eject': (266.6, -13.0, 21.0), 'grip': (368, 0, -70), 'gripend': (401.4, 0, -134), 'trigger': (324.8, 0, -72), 'maggrab': (231.4, 0, -96), 'butt': (654.4, 0, -20), 'stock/slide:butt': (654.4, 0, -20), 'stock/fixed:butt': (680.8, 0, -49), 'stock/none:butt': (457.8, 0, 0),
                'front/std:muzzle': (14.0, 0, 0), 'front/std:under': (98, 0, -25.4), 'front/std:right': (98, -33.0, 2.6), 'front/std:left': (98, 33.0, 2.6), 'front/std:hold': (150, 0, -15.9),
                'front/short:muzzle': (105.6, 0, 0), 'front/short:right': (155, -28.8, 1.6), 'front/short:left': (155, 28.8, 1.6), 'front/short:hold': (161, 0, -62), 'front/short:grip': (160.6, 0, -34), 'front/short:gripend': (161.4, 0, -94),
                'front/sd:muzzle': (-120, 0, 0), 'front/sd:under': (91, 0, -32.6), 'front/sd:right': (91, -32.6, 0), 'front/sd:left': (91, 32.6, 0), 'front/sd:hold': (152, 0, -23.6)})


def build():
    G = {}; G['body'] = dict(main=receiver() + rearsight() + lower(), topmount=topmount(), bolt=bolt(), charge=(charge(), (-132.9, 0, ZT)), trigger=(trigger(), (-326, 0, -53)), selector=(selector(), (-343.0, 0, -32.0)), catch=(catch(), (-268.4, 0, -51.4)), rounds=rounds())
    G['front/std'] = dict(main=std()); G['front/short'] = dict(main=short()); G['front/sd'] = dict(main=sd()); G['stock/slide'] = dict(main=slide()); G['stock/fixed'] = dict(main=fixed()); G['stock/none'] = dict(main=none())
    G['mag/30'] = dict(main=lips(box_mag(190, True))); G['mag/15'] = dict(main=lips(box_mag(118, True))); G['mag/50'] = dict(main=drum()); return G
