"""우지 기관단총 (게임용 겉모습만). 탄창이 손잡이 속에 들어가는 철판 몸통. m 은 기본 총열 끝에서 뒤로 잰 mm, 접은 길이 470.
비스듬한 오른쪽 사진(개머리판 달린 형)과 왼쪽 사진(같은 손잡이의 권총형, 전체 240)에 카메라를 맞춰 옆면을 펴고, 둘에 같이 있는 손잡이로 크기를 맞춰 쟀다. 규격은 SPEC.md"""
from kit import *
from scar import fin, fine, move, mirror, pin, screw, cap
from mp5 import rings, screw as slot
from p90 import thru
NAME = '우지 기관단총'; DEFAULT = dict(front='std', stock='steel', mag='32')
PH, ST, SS, PO, CO, BR, WO, RU, BL = 'phos', 'steel', 'stainless', 'poly', 'copper', 'brass', 'wood', 'rubber', 'phos'
W, WH, ZT, ZC, ZB, ZH, EYE, ZR = 20.0, 21.4, 31.0, 25.4, -11.6, -30.0, 47.0, 48.6                     # 철판 반너비, 방아쇠틀 반너비, 철판 위, 덮개 밑선, 철판 밑, 방아쇠틀 밑, 조준선, 얹는 레일
MF, MH, MR, MK = 117.0, 213.0, 433.0, 194.0                                                           # 몸통 앞, 앞손잡이 덮개 뒤, 몸통 뒤, 장전 손잡이
SOCKETS = {'optic': (347, 0, ZR), 'optic0': (330, 0, ZR), 'optic1': (362, 0, ZR), 'irons': (412, 0, EYE), 'eject': (278, -20, 19), 'grip': (291, 0, -54), 'gripend': (294, 0, -122), 'trigger': (243, 0, -46), 'maggrab': (282, 0, -158), 'butt': (650, 0, -50),
           'front/std:muzzle': (14, 0, 0), 'front/std:hold': (166, 0, -30.4), 'front/std:right': (152, -31.0, -6), 'front/std:left': (152, 31.0, -6), 'front/std:under': (152, 0, -39.4),
           'front/short:muzzle': (80, 0, 0), 'front/short:hold': (166, 0, -30.4), 'front/short:right': (152, -31.0, -6), 'front/short:left': (152, 31.0, -6), 'front/short:under': (152, 0, -39.4)}
RY = lambda d: Matrix.Rotation(radians(d), 3, 'Y')


# ── 몸통 ──
def rib(m0, m1, z, e, r=3.8, h=1.5, y=W):
    """철판을 밖으로 두드려 낸 둥근 줄무늬"""
    R_ = []
    for a, b, k in ((r + .9, 0, 0), (r + .3, .10, .25), (r - .5, .55, .7), (r - 1.4, .9, .92), (r - 2.6, 1.0, 1.0)): R_.append([(-(m1 - r + a * sin(t)), e * (y - .5 + (h + .5) * b), z + a * cos(t)) for t in np.linspace(0, pi, 9)] + [(-(m0 + r - a * sin(t)), e * (y - .5 + (h + .5) * b), z - a * cos(t)) for t in np.linspace(0, pi, 9)])
    return weighted(loft('rib', R_, PH))


def shell():
    """접은 철판 몸통. 앞쪽 아래는 손잡이 덮개가 들어갈 만큼 파였다"""
    o = bar('shell', mirror([(-W, ZB), (-W, ZT, 2.2)]), PH, MF, MR); cut(o, bar('c', mirror([(-W + 1.8, ZB - 9), (-W + 1.8, 40)]), PH, MF + 2, MR - 6)); cut(o, box('c', MF - 9, MH, -40, 40, -40, 16.0, PH))
    cut(o, bar('c', [(-40, ZC + 3), (40, ZC + 3), (40, 60), (-40, 60)], PH, 160, 385)); cut(o, prism('c', [(253.8, 6.0, 5), (302, 6.0, 11), (302, 60), (253.8, 60)], PH, -40, 0, 7)); L = [fine(o, .45, 30)]
    for e in (-1, 1):
        L += [rib(334, 391, 11.4, e), rib(334, 391, .4, e), rib(216, 248.4, 11.6, e), rib(216, 321.4, .8, e, 3.6), rib(306.4 if e < 0 else 258, 321.4, 11.4, e), pin(425.4, -3.6, e * 19, e * 20.7, 2.0, PH, 16, .3)]
    L.append(fin(box('rear', MR - 5, MR - .4, -18.4, 18.4, ZB + 1, ZT - 1, PH), .5)); L.append(fin(box('front', MF + 1, MF + 9, -18.4, 18.4, 16.4, ZT - 1, PH), .4)); b = lathe('bulk', [(MF + 3, 7), (MF + 3, 18.6), (MF + 6, 18.6), (MF + 6, 7)], PH, at=(0, 0, -6.0), seg=48); L.append(weighted(b)); return L


def cover():
    """위 덮개: 살짝 불룩한 철판. 오른쪽은 배출구만큼 파였고 가운데에 장전 손잡이가 오가는 홈이 있다. 앞끝은 옆으로 내려와 걸린다"""
    o = bar('cover', mirror([(-20.7, ZC), (-20.7, 31.6, 5), (-13, 36.2, 14)]), PH, 160, 383, 6); cut(o, bar('c', mirror([(-19.2, 10), (-19.2, 30.8, 4), (-12, 34.6)]), PH, 150, 378)); cut(o, prism('c', [(253.8, 0), (302.8, 0), (302.8, 60), (253.8, 60)], PH, -40, -5.4)); cut(o, box('c', 184, 254, -3.4, 3.4, 26, 44, PH)); [cut(o, lathe('c', [(26, 3.4), (44, 3.4)], PH, at=(-m, 0, 0), axis='z', seg=24)) for m in (184, 254)]; L = [fine(o, .5, 30)]
    for e in (-1, 1): L.append(fin(prism('lug', [(174, ZC + .4, 2), (161, 18.0, 3), (145.6, 17.6, 1.5), (145.0, 31.4, 1.5), (174, 31.4)], PH, *sorted((e * 19.2, e * 20.9))), .4, 2))
    L.append(fin(prism('lip', [(255.2, 33.2, .5), (301.4, 33.2, .5), (301.4, 37.2, .8), (255.2, 37.2, .8)], ST, -6.8, -4.6), .4)); L.append(fin(prism('tail', [(378, ZC + 3), (378, 35.2, 2), (386, 35.2, 5), (391, 30, 2), (391, ZC + 3)], PH, -13, 13), .8, 2)); L.append(fine(bar('cov2', mirror([(-18.1, 20), (-18.1, 29.6, 5), (-11, 33.4, 14)]), PH, 380, 431, 6), .5, 30)); return L


def ear(n, c, r_, z, z0, a, b):
    """둥근 귀 모양 옆판 (가운데 c, 반지름, 원 가운데 높이, 밑)"""
    return fin(prism(n, [(c + r_, z0, 2)] + [(c + r_ * cos(t), z + r_ * sin(t)) for t in np.linspace(0, pi, 21)] + [(c - r_, z0, 2)], PH, *sorted((a, b))), .6, 2, 30)
def sights():
    """앞뒤 가늠자를 감싸는 둥근 귀"""
    L = []
    for e in (-1, 1): L += [ear('rear', 412.4, 21.8, 36.0, 14, e * 16.9, e * 19.4), slot(411.4, e * 19.2, 43.6, 2.8, ST, 20, .9), ear('front', 134.6, 14.8, 37.4, 20, e * 11.4, e * 14.0)] + [pin(126.8 + 7.8 * i, 41.4, e * 13, e * 14.7, 1.8, PH, 16, .5) for i in range(3)]
    b = prism('fbase', [(118.6, ZT - 3), (118.6, 34.8, 2), (156, 34.8, 3), (163, ZT, 2), (163, ZT - 3)], PH, -15.4, 15.4); L.append(fin(b, .8, 2)); L.append(weighted(lathe('post', [(33, 2.4), (39.6, 2.4), (40.4, 1.2), (EYE, .95), (EYE, 0)], ST, at=(-134.6, 0, 0), axis='z', seg=20)))
    r = bar('ap', mirror([(-8.0, 28), (-8.0, 39, 3), (-6.2, 42, 3), (-6.2, EYE + 5.6, 5)]), PH, 409.4, 415.4); cut(r, lathe('c', [(395, 2.3), (411, 2.3), (418, 4.8)], PH, at=(0, 0, EYE), seg=36)); L.append(fin(r, .5, 2)); L.append(fin(box('rb', 393, 431, -16.9, 16.9, 28, 34.6, PH), .5)); return L


def housing():
    """방아쇠틀: 몸통 철판을 밖에서 감싸는 얇은 틀. 가운데에 네모나게 두드려 낸 무늬"""
    o = bar('hous', mirror([(-WH, -4.4, .5), (-WH, ZH, 3.4)]), PH, 211.6, 318.4); cut(o, bar('c', mirror([(-20.05, 5), (-20.05, ZB - .3), (-18, ZB - .3)]), PH, 200, 330))
    for e in (-1, 1): cut(o, prism('c', [(318.4, -2), (318.4, -9.8), (313, -4.3), (311, -2)], PH, e * 18, e * 40)); cut(o, prism('c', [(211, -2), (218, -2), (211, -9)], PH, e * 18, e * 40))
    cut(o, box('c', 230, 254, -4.6, 4.6, -40, -22, PH)); L = [fine(o, .6, 30)]
    for e in (-1, 1):
        P = [(236.0, -10.2, 3), (292.6, -10.2, 3), (292.6, -21.2, 3), (236.0, -21.2, 3)]; a = prism('pan', P, PH, *sorted((e * (WH - .5), e * (WH + 1.2)))); cut(a, prism('c', [(238.2, -12.4, 1.6), (290.4, -12.4, 1.6), (290.4, -19.0, 1.6), (238.2, -19.0, 1.6)], PH, *sorted((e * (WH + .1), e * 40)))); L.append(fin(a, .7, 2, 30))
        L += [slot(306.8, e * (WH - .2), -17.4, 5.2, SS, 35, 1.3), slot(247.0, e * WH, -15.8, 2.9, ST, 70, .9), slot(218.6, e * (WH - .2), -15.2, 2.6, ST, 25, .9)]
    L.append(fin(prism('strap', [(319.2, ZB, 1), (323.0, ZB, 1), (324.0, ZH - 1.4, 1), (318.8, ZH - 1.4, 1)], PH, -15.4, 15.4), .7)); L.append(fin(box('nose', 204, 214, -17.0, 17.0, -28.4, -8, PH), 1.4, 2)); C = thru([(213.6, -27), (210.0, -36), (209.2, -47), (211.6, -55.6), (218.6, -62.4), (229, -63.8), (244, -63.4), (253, -58.4), (264, -52.6)], 5, False); n = len(C); R_ = []
    for i, (m, z) in enumerate(C): t = (Vector(C[min(i + 1, n - 1)]) - Vector(C[max(i - 1, 0)])).normalized(); w = 6.4 - 1.4 * min(1, max(0, i / n * 2 - .6)); R_.append([(-(m - a * t.y), y, z + a * t.x) for y, a in ((-w, -.8), (-w + .9, -1.4), (w - .9, -1.4), (w, -.8), (w, .8), (w - .9, 1.4), (-w + .9, 1.4), (-w, .8))])
    L.append(weighted(loft('guard', R_, PH))); return L


GR = [(-29.6, 329.6, 15.0), (-32, 331.8, 15.4), (-35.6, 332.2, 15.4), (-39.6, 330.0, 15.4), (-44, 325.4, 15.4), (-50, 321.8, 15.4), (-57, 320.6, 15.6), (-67, 321.2, 15.9), (-80, 323.2, 16.2), (-95, 326.0, 16.4), (-110, 329.0, 16.5), (-118, 330.4, 16.3), (-123, 330.0, 15.8), (-126, 327.8, 14.8), (-127.6, 324.6, 13.4)]   # 높이, 뒤끝 m, 반너비
def grip():
    """손잡이: 앞은 탄창이 들어가는 네모난 철통, 옆과 뒤는 가로 골이 난 플라스틱"""
    GF = 262.0; t = prism('tube', [(GF, -20), (GF, -127.4, 1), (304, -127.4, 1), (304, -20)], PH, -13.8, 13.8); cut(t, prism('c', [(GF + 2.4, -40), (GF + 2.4, -140), (301.6, -140), (301.6, -40)], PH, -11.8, 11.8)); L = [fin(t, 1.4, 2, 40)]; from scipy.interpolate import PchipInterpolator as PC
    A = np.array(GR)[::-1]; fr, fw = PC(A[:, 0], A[:, 1]), PC(A[:, 0], A[:, 2]); ff = lambda z, e=1: GF + (5.0 + (-30 - z) * .10 if e > 0 else 3.4 + (-30 - z) * .012); K = 44
    def ring(z, d=0): b, w = float(fr(z)) - d, float(fw(z)) - d; c = b - min(21, (b - ff(z)) * .42); return [(-(c + (b - c) * max(0, cos(t)) ** .86), w * math.copysign(abs(sin(t)) ** .8, sin(t)), z) if cos(t) > 1e-6 else (-(c - (c - ff(z, sin(t))) * min(1, -cos(t) * 3)), math.copysign(w - 1.6 * max(0, -cos(t) * 3 - .7), sin(t)), z) for t in [2 * pi * i / K for i in range(K)]]
    Z_ = list(np.linspace(-29.6, -73, 17)); z = -76.0                                              # 아래쪽은 손잡이를 빙 두르는 골
    while z > -113: Z_ += [(z, 0), (z - .35, .75), (z - 1.15, .75), (z - 1.5, 0)]; z -= 2.7
    Z_ += [-116, -119, -122, -124, -126, -127.6]; o = loft('grip', [ring(*q) if isinstance(q, tuple) else ring(q) for q in Z_], PO); cut(o, prism('c', [(261, -20), (261, -140), (303.4, -140), (303.4, -20)], PO, -13.6, 13.6)); cut(o, box('c', 312, 345, -5.6, 5.6, -76.4, -43, PO)); smooth(o, 42); L.append(weighted(o))
    for e in (-1, 1):
        for i in range(9): z = -51.6 - 2.7 * i; a = ff(z, e) + (6 if e > 0 else 5); b = a + 5.0 + 3.4 * i; g_ = box('g', a, b, e * (float(fw(z)) - .9), e * (float(fw(z)) + .62), z - .75, z + .75, PO); L.append(fin(g_, .5, 1))
        for m, z in ((303.4, -66.6), (302.6, -97.4)): L.append(weighted(lathe('ring', [(e * 14, 0), (e * 14, 5.4), (e * 17.0, 5.4), (e * 17.3, 4.8), (e * 16.6, 4.3), (e * 16.6, 0)], PO, at=(-m, 0, z), axis='y', seg=30))); L.append(slot(m, e * 16.3, z, 3.7, ST, 40, .7))
    c = prism('mcatch', [(283, -103.6, 1.5), (300.0, -103.6, 1.5), (300.0, -126.4, 1.5), (283, -126.4, 1.5)], PH, 15.4, 18.4); [cut(c, box('c', 270, 310, 17.7, 30, z - .55, z + .55, PH)) for z in np.arange(-123.4, -113, 2.2)]; L.append(fin(c, .5, 1)); return L


def safety():
    """손잡이 뒤의 누름판"""
    S_ = [(((330.0, -42.4), (322.0, -44.0)), 4.8), (((327.4, -47), (317.6, -50)), 5.0), (((325.4, -56), (316.0, -58)), 5.0), (((325.6, -67), (316, -68)), 5.0), (((326.4, -73.4), (317, -74)), 5.0), (((324.4, -76.0), (318, -76)), 4.2)]; return [weighted(rings('safe', [(b, a, w, 3.2) for (a, b), w in S_], ST, 26))]


def bolt():
    o = prism('bolt', [(255.2, 6.8, 1), (255.2, 29.6, 1), (345, 29.6, 1), (345, 6.8, 1)], ST, -17.6, 17.4); cut(o, prism('c', [(250, 15, 1), (250, 44), (266, 44), (266, 15, 2)], ST, -40, -4)); cut(o, box('c', 274, 360, -40, -16.6, 16.4, 17.8, ST)); return [fin(o, .7, 2)]
def charge():
    """위에서 당기는 장전 손잡이. 조준선이 지나가게 가운데가 파였다"""
    o = lathe('knob', [(35.6, 0), (35.6, 5.8), (37.6, 5.8), (38.8, 8.2), (48.2, 8.6), (49.2, 7.8), (49.2, 0)], PH, at=(-MK, 0, 0), axis='z', seg=48)
    for i in range(24): a = 2 * pi * i / 24; cut(o, lathe('c', [(38.0, .8), (50, .8)], PH, at=(-MK + 8.9 * cos(a), 8.9 * sin(a), 0), axis='z', seg=6))
    cut(o, lathe('c', [(180, 4.4), (210, 4.4)], PH, at=(0, 0, 47.6), seg=28)); s = box('stem', MK - 5.6, MK + 5.6, -3.0, 3.0, 28, 37, ST); return [fin(o, .35, 1, 40), fin(s, .5)]
def trigger(): return [fin(prism('trig', [(250.4, -25), (250.8, -38, 10), (248.2, -48.6, 15), (240.6, -57.8, 9), (234.6, -60.2, 1.2), (233.8, -58.6, 1.2), (239.0, -54.4, 9), (242.6, -46, 13), (242.4, -36, 11), (238.4, -25)], PH, -4.2, 4.2, 6), 1.2, 3, 30)]
def selector():
    """왼쪽 손잡이 위의 밀어 바꾸는 조정간"""
    o = prism('sel', [(272, -30.4, 1), (272, -42.4, 2), (290, -42.4, 2), (290, -30.4, 1)], PH, 15.4, 19.6); [cut(o, box('c', m - .6, m + .6, 18.8, 30, -60, 0, PH)) for m in np.arange(274.6, 289, 2.4)]; return [fin(o, .5, 1)]


def rounds():
    c = lathe('case', [(0, 0), (0, 4.6), (.3, 4.96), (1.1, 4.96), (1.4, 4.35), (2.2, 4.35), (2.8, 4.96), (19.1, 4.80), (19.1, 4.45), (15, 4.4)], BR, seg=32); c.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); c.data.flip_normals(); return [weighted(c)]


def topmount():
    """덮개 뒤쪽에 물리는 낮은 레일"""
    r = picatinny('top', 312, 7, ZR, PH, 0, base=1.4); b = bar('sad', mirror([(-9.6, ZR - 7.0), (-9.6, 38.4, 2), (-22.4, 34.4, 4), (-23.0, 24.0, 1), (-20.95, 24.0), (-20.95, 31.8, 5), (-13, 36.35, 14)]), PH, 313, 376); L = [fin(r, .35, 1, 30), fin(b, .7, 2)]
    for e in (-1, 1): L += [screw(m, 28.6, e, 22.6, 2.7, 1.1, ST, 1.4) for m in (325, 364)]
    return L
def rails():
    L = []
    for t in (90, -90): r = picatinny('srail', 130, 5, 31.0, PH, t, base=2.6); L.append(fin(move(r, z=-6), .3, 1, 30))
    return L
def railu(): return [fin(picatinny('ur', 120, 7, 39.4, PH, 180, base=2.6), .3, 1, 30)]


# ── 앞부분 ──
def guard():
    """가로 골이 빽빽한 둥근 플라스틱 덮개"""
    K = 34; S_ = [(20.9 * math.copysign(abs(cos(t)) ** .86, cos(t)), -4.0 - 26.4 * abs(sin(t)) ** .92) for t in np.linspace(0, pi, K - 10)]; P = [(21.4, 15.8), (21.8, 10), (21.8, 3), (21.4, -2)] + S_[1:-1] + [(-21.4, -2), (-21.8, 3), (-21.8, 10), (-21.4, 15.8)]; I = [(y * .86, z * .86 if z < 15 else 15.8) for y, z in P]; R_ = []
    def ring(m, d): return [(-m, y * (1 - d / 21.8), z + (d if z < 0 else 0) * min(1, -z / 24)) if z < 15 else (-m, y - math.copysign(d, y), z) for y, z in P] + [(-m, y, z) for y, z in reversed(I)]
    R_ += [ring(MF + 1.2, 1.6), ring(MF + 1.6, .6), ring(MF + 3.0, 0)]; m = MF + 5.0
    while m < MH - 5: R_ += [ring(m, 0), ring(m + .4, .8), ring(m + .95, .8), ring(m + 1.35, 0)]; m += 2.35
    R_ += [ring(MH - 3.4, 0), ring(MH - 2.6, .5), ring(MH - 2.4, 2.4), ring(MH - .4, 2.6)]; o = loft('hg', R_, PO); L = [smooth(o, 44)]
    for e in (-1, 1):
        for m in (127.4, 187.6): L.append(weighted(lathe('boss', [(e * 16, 0), (e * 16, 6.0), (e * 21.6, 6.0), (e * 22.1, 5.4), (e * 21.0, 4.4), (e * 21.0, 0)], PO, at=(-m, 0, -11.6), axis='y', seg=34))); L.append(slot(m, e * 20.8, -11.6, 3.4, ST, 65, .8))
    return L


def barrel(d):
    P = [(d, 0), (d, 6.2), (d + 1.2, 7.0), (d + 13.2, 7.0), (d + 14.0, 7.3), (97, 7.3), (97, 8.4), (119, 8.4), (119, 7.3), (253, 7.3), (253, 0)]; o = lathe('barrel', P, PH, seg=64); cut(o, lathe('c', [(d - 4, 5.2), (d + .8, 4.5), (d + 90, 4.5)], PH, seg=28)); L = [weighted(o)]
    n = 40; S_ = [((13.7 if i % 2 else 13.1) * cos(pi * i / n), (13.7 if i % 2 else 13.1) * sin(pi * i / n)) for i in range(2 * n)]; k = bar('nut', S_, ST, 101.6, 114.4); L.append(smooth(k, 20)); L.append(weighted(lathe('nutf', [(96.8, 7.6), (96.8, 10.6), (97.8, 12.0), (99.6, 13.0), (102, 13.7), (102, 8)], ST, seg=64))); L.append(weighted(lathe('nutr', [(113.8, 8), (113.8, 13.0), (114.8, 15.0), (117.8, 15.0), (118.8, 14.0), (118.8, 8)], ST, seg=64)))
    L.append(fin(box('latch', 108, 125, -5.0, 5.0, 14.8, 18.4, PH), .8, 2)); return L


# ── 개머리판 ──
def bracket():
    """몸통 뒤 아래를 잡는 두 옆판과 뒤의 축"""
    L = []
    for e in (-1, 1):
        o = prism('brk', [(330, -12.6, 2), (438.6, -12.6), (439.0, 3.0, 8), (455.6, 3.0, 9), (466.0, -37.0, 5), (338, -34.4, 8), (325.4, -26.0, 6)], PH, *sorted((e * 16.6, e * 19.0))); L.append(fin(o, .6, 2, 30)); L.append(rib(350, 441, -25.4, e, 5.2, 2.2, 19.0)); L += [weighted(lathe('rv', [(e * 18, 0), (e * 18, 4.4), (e * 20.0, 4.4), (e * 20.8, 3.0), (e * 21.0, 0)], c, at=(-m, 0, z), axis='y', seg=26)) for m, z, c in ((447.4, -5.4, CO), (340.0, -23.0, ST))]
    L.append(fin(box('br', 434, 456, -16.8, 16.8, -33, -4, PH), 1.2, 2)); L.append(pin(463, -22.4, -17, 17, 5.2, ST, 26)); L.append(fin(prism('latch', [(433, 14, 1), (443, 14, 4), (450, 8, 4), (450, -12, 2), (433, -12)], PH, -12.4, 12.4), 1.2, 2)); L.append(weighted(lathe('btn', [(446, 0), (446, 6.6), (457, 6.6), (459, 5.4), (459, 0)], ST, at=(0, 0, 2.0), seg=36))); return L


def channel(n, A, B, w, h, y, t=1.5):
    """점 A 에서 B 까지 ㄷ 자로 접은 철판 팔 (m, z)"""
    a, b = Vector((-A[0], 0, A[1])), Vector((-B[0], 0, B[1])); L_ = (b - a).length; o = bar(n, [(y - w, h, 1), (y + w, h, 1), (y + w, -h, 1), (y + w - t, -h), (y + w - t, h - t), (y - w + t, h - t), (y - w + t, -h), (y - w, -h, 1)], PH, 0, L_); fin(o, .4, 1, 34); d = (b - a).normalized(); M = Matrix.Translation(a) @ Matrix.Rotation(math.atan2(d.z, -d.x), 4, 'Y'); o.data.transform(M); return o
def plate(m, z, tilt, h=57.0):
    """둥근 끝의 어깨받침: 앞이 트인 얕은 접시. 가로 골과 긴 구멍이 있고 뒤로 살짝 휘었다. 가운데 (m, z), tilt 도 기울인다"""
    w = 18.0; st = lambda d: [((w - d) * cos(t), math.copysign(h - w, sin(t)) + (w - d) * sin(t)) for t in np.linspace(0, 2 * pi, 49)[:-1]]
    def lay(n, d, a, b, mt=PH): return loft(n, [[(-q, y, s) for (y, s) in dense(st(d))] for q in (a, b)], mt)
    o = lay('plate', 0, 0, 8.0); cut(o, lay('c', 1.7, -4, 6.2)); cut(o, bar('c', [(-3.4, 8, 3.3), (3.4, 8, 3.3), (3.4, 34, 3.3), (-3.4, 34, 3.3)], PH, -5, 20))
    for i in range(14): s = -40 + 3.2 * i; cut(o, box('c', 7.2, 12, -13.6, 13.6, s - .7, s + .7, PH))
    fin(o, .45, 2, 34); bow = lambda s: 6.0 * (s / h) ** 2
    for v in o.data.vertices: v.co.x += bow(v.co.z)
    o.data.transform(Matrix.Translation((-m, 0, z)) @ Matrix.Rotation(radians(tilt), 4, 'Y')); return [o]
def dense(P, g=9.0):
    O = []
    for a, b in zip(P, P[1:] + P[:1]): a, b = Vector(a), Vector(b); k = max(1, int((b - a).length / g)); O += [tuple(a.lerp(b, i / k)) for i in range(k)]
    return O


def arc(P, y, w, t=1.6):
    """휘어진 납작한 버팀살. P 는 (m, z)"""
    C = thru(P, 5, False); n = len(C); R_ = []
    for i, (m, z) in enumerate(C): d = (Vector(C[min(i + 1, n - 1)]) - Vector(C[max(i - 1, 0)])).normalized(); R_.append([(-(m - a * d.y), y + b, z + a * d.x) for a, b in ((-w, -t), (w, -t), (w, t), (-w, t))])
    return fin(loft('arc', R_, PH), .5, 1, 34)


def st_steel():
    """편 철 개머리판: 두 팔, 아래로 휘는 버팀살, 어깨받침"""
    L = bracket(); J = (556, -25.4)
    for e in (-1, 1): L.append(channel('arm', (456, -22.4), J, 4.4, 7.0, e * 10.6)); L.append(channel('arm2', (547, -24.8), (642, -28.0), 3.7, 6.2, e * 10.6)); L.append(arc([(560, -30), (576, -40), (592, -55), (612, -72), (643, -85)], e * 10.6, 5.4))
    L += [pin(551, -25.0, -15.8, 15.8, 4.2, ST, 22)]; return L + plate(641.4, -46.0, 0)


def st_fold():
    """접은 철 개머리판: 팔은 몸통 밑으로, 어깨받침은 그 아래에 눕는다"""
    L = bracket()
    for e in (-1, 1): L.append(channel('arm', (460, -39.4), (353, -39.4), 4.4, 4.8, e * 10.6)); L.append(channel('arm2', (355, -48.4), (462, -48.4), 3.7, 4.4, e * 10.6)); L.append(arc([(355, -44), (370, -51), (392, -55), (430, -56)], e * 5.0, 3.6))
    L += [pin(354, -44.0, -15.8, 15.8, 4.2, ST, 22)]; L.append(fin(box('hin', 452, 469.6, -15, 15, -53, -36, PH), 2, 2)); return L + plate(412, -53.4, 90, 55)


def st_wood():
    """나무 개머리판: 목은 가늘고 뒤로 갈수록 높아진다. 뒤에 철판"""
    from scipy.interpolate import PchipInterpolator as PC
    K = [(434, 9.4, -26.0, 15.0), (446, 8.6, -27.4, 15.6), (470, 5.4, -30.0, 16.6), (500, 2.0, -36.0, 17.4), (540, -1.6, -49.0, 18.2), (580, -4.4, -65.0, 18.8), (616, -6.4, -80.4, 19.2), (643, -7.8, -92.0, 19.2)]; A = np.array(K, float); f = [PC(A[:, 0], A[:, i]) for i in (1, 2, 3)]; R_ = []
    for m in np.r_[434, 434.8, np.linspace(438, 640, 17), 642.6, 643.2]:
        t_, b_, w = (float(q(m)) for q in f); d = .8 if m in (434, 643.2) else 0; c, h = (t_ + b_) / 2, (t_ - b_) / 2 - d; R_.append([(-(m + (0 if m < 600 else (c - (c + h * q[1])) * .05 * (m - 600) / 43)), (w - d) * q[0], c + h * q[1]) for q in [(math.copysign(abs(cos(a)) ** .72, cos(a)), math.copysign(abs(sin(a)) ** .72, sin(a))) for a in [2 * pi * i / 36 for i in range(36)]]])
    o = loft('stock', R_, WO); L = [weighted(o), fin(box('collar', 430.4, 436.4, -16.4, 16.4, -27.6, 10.6, PH), 1.6, 2)]; e = R_[-1]; p = loft('bp', [[(x - .2, y * 1.01, z) for x, y, z in e], [(x - 3.4, y * 1.01, z) for x, y, z in e], [(x - 4.4, y * .95, -50 + (z + 50) * .97) for x, y, z in e]], PH); L.append(fin(p, .4, 1, 40)); s = prism('sling', [(560, -57), (560, -66, 3), (584, -76, 3), (584, -66)], PH, -7, 7); cut(s, prism('c', [(563.6, -50), (563.6, -63.6, 2), (580.6, -71, 2), (580.6, -50)], PH, -20, 20)); L.append(fin(s, .8, 2)); L += [slot(462, e_ * 15.8, -12, 3.4, ST, 30, .9) for e_ in (-1, 1)]; return L


# ── 탄창 ──
def mag(n):
    """곧은 철판 탄창. 옆에 남은 탄을 보는 구멍"""
    zb = {20: -139.0, 32: -180.0, 40: -216.0}[n]; a, b = 265.0, 300.6; o = prism('mag', [(a, -14), (a, zb + 2, 1), (b, zb + 2, 1), (b, -14)], BL, -11.0, 11.0); [cut(o, prism('c', [(a + 5.6, -20, 1.5), (a + 10, -20, 1.5), (a + 10, zb + 12, 1.5), (a + 5.6, zb + 12, 1.5)], BL, *sorted((e * 10.1, e * 30)))) for e in (-1, 1)]
    for e in (-1, 1):
        for i in range(12):
            z = -132 - 11.4 * i
            if z > zb + 12: [cut(o, lathe('c', [(e * 9.8, 1.7), (e * 14, 1.7)], BL, at=(-m, 0, z - q), axis='y', seg=14)) for m, q in ((283.0, 0), (292.4, 5.4))]
    L = [fin(o, 1.4, 2, 30)]; f = prism('floor', [(a - 2.6, zb + 3.4, 1), (a - 2.6, zb - 1.6, 2), (b + 2.6, zb - 1.6, 2), (b + 2.6, zb + 3.4, 1)], BL, -12.4, 12.4); L.append(fin(f, 1.0, 2)); L.append(fin(prism('nib', [(276, zb - .8), (290, zb - .8), (290, zb - 3.0, 1), (276, zb - 3.0, 1)], BL, -5, 5), .6)); return L


def build():
    G = {}; G['body'] = dict(main=shell() + cover() + sights() + housing() + grip(), bolt=bolt(), charge=(charge(), (-MK, 0, 36)), trigger=(trigger(), (-245, 0, -28)), selector=selector(), safety=safety(), topmount=topmount(), rails=rails(), railu=railu(), rounds=rounds())
    G['front/std'] = dict(main=guard() + barrel(0)); G['front/short'] = dict(main=guard() + barrel(66)); G['stock/steel'] = dict(main=st_steel()); G['stock/fold'] = dict(main=st_fold()); G['stock/wood'] = dict(main=st_wood())
    for n in (32, 20, 40): G[f'mag/{n}'] = dict(main=mag(n))
    return G
