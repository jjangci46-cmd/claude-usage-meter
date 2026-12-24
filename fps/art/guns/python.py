"""큰 틀의 6연발 회전식 권총 (게임용 겉모습만). 치수는 공개 왼쪽 옆모습 사진에서 잰 값(4인치 총열 기준). m 은 기본(4인치) 총열 끝에서 뒤로 잰 mm, 총열 축이 z=0. 살을 붙이는 도구는 m870.py 의 것을 같이 쓴다"""
from kit import *
from m870 import puff, settle, spl, lump, ahead, moved, copy
from scipy.interpolate import PchipInterpolator as PC
NAME = '.357 회전식 권총'; DEFAULT = dict(front='std', stock='wood', mag='6')
BL, ST, WD, RU, BR, CO, PA, AN, PO, RE = 'blued', 'steel', 'wood', 'rubber', 'brass', 'copper', 'paint', 'anod', 'poly', 'redplug'
RX = lambda d: Matrix.Rotation(radians(d), 4, 'X'); RY = lambda d: Matrix.Rotation(radians(d), 4, 'Y'); TR = lambda m, y, z: Matrix.Translation((-m, y, z))
CZ, CR, CP, C0, C1 = -12.6, 19.7, 12.6, 102.0, 142.0                                                  # 통 축 높이, 반지름, 약실이 놓인 원, 앞면, 뒷면
ZM = 22.6; HP = (3.0, -37.2); RIB, SIGHT = 13.8, 20.6; MUZ = dict(std=0., long=-50.8, short=38.1); FF = 80.0     # 받침 회전축 (y, z), 리브 윗면, 조준선, 틀 앞면
def fin(o, w=.4, seg=2, ang=32): return weighted(bevel(o, w, seg, ang))
def both(P): return [(a, *r) for a, *r in P] + [(-a, *r) for a, *r in reversed(P)]
def screw(m, y, z, r, mt=BL, d=30):
    e = 1 if y > 0 else -1; o = lathe('scr', [(y - e * 2, 0), (y - e * 2, r), (y + e * .15, r), (y + e * .55, r * .8), (y + e * .7, 0)], mt, at=(-m, 0, z), axis='y', seg=22); c = box('c', -r * 1.4, r * 1.4, y + e * .1, y + e * 4, -r * .14, r * .14, mt); c.data.transform(TR(m, 0, z) @ RY(d)); return weighted(cut(o, c))


# ── 틀 ─────────────────────────────────────────────────
OUT = [(FF, -8.4), (FF, RIB, .8), (88, RIB - .6, 6), (112, RIB - .4, 8), (124, 14.7, 10), (146.8, 14.7, .8), (147.4, 11.3, .6), (155.4, 11.2, 1.2), *spl((157.4, 7.4), (158.8, 1.6), (161.0, -3.0), (164.4, -7.2), (169.4, -11.2), (175.4, -14.2), (182, -15.2), (190, -15.0), (196, -16.4), (200, -20.4), (202.6, -27), (205, -33), (212, -46), (219, -61), (225, -78), (229, -94)), (230, -99, 2), (206, -99, 2), *spl((203, -88), (197, -74), (189, -63.4), (178, -56.6), (168, -53.6), (161.4, -53.2)), *spl((159.6, -55), (158.8, -60), (156.8, -66.4), (152.4, -72.4), (146, -76.6), (137, -78.4), (128, -77.8), (120.6, -74.8), (115.2, -69.2), (112.4, -62.4), (111.4, -55.4), (109.4, -50.4), (104.4, -47.7), (98, -47.0)), (87.0, -46.6, 1.6), *spl((85.6, -41), (84.4, -31), (81.6, -21.4), (80.2, -14))]
WIN = [(99.6, 8.6, 2.0), (144.4, 8.6, 2.0), (144.4, -32.4, 2.4), (99.6, -32.4, 2.4)]
TG = spl((112.9, -52.6), (113.3, -59), (115.8, -66), (120.6, -71.8), (127, -75.0), (136, -75.9), (145, -73.8), (151.6, -68.6), (155.6, -61.6), (156.8, -54.0), (154.2, -47.8), (148.0, -44.2), (140, -42.6), (131, -42.2), (122.6, -42.4), (116.6, -45.8), (112.9, -52.6), n=4)[:-1]


def frame():
    def Wd(m, z): t = np.where(z > 4, 8.0, 8.6); low = np.interp(-z, [0, 42, 49, 58, 100], [1, 1, .66, .58, .72]); w = t * low; return np.where((m > 160) & (z < -30), np.maximum(w, 6.6), w)
    R = lambda m, z: np.interp(-z, [-16, -4, 30, 44, 52, 99], [1.8, 2.6, 2.6, 2.6, 2.8, 2.6]); o = puff('frame', OUT, BL, Wd, R, step=3.6, grid=6.5, k=5)
    cut(o, prism('c', WIN, BL, -40, 40, 5), prism('c', TG, BL, -40, 40)); cut(o, prism('c', [(FF - 4, -8.6), (99.4, -8.6), (99.4, -44.2, 1), (FF - 4, -44.2)], BL, -4.9, 40), lathe('c', [(76, 6.3), (102.2, 6.3)], BL, at=(0, *HP), seg=40))
    cut(o, prism('c', [(154, 30), (156.0, 9), (159.8, -2), (163, -7), (163, -30), (178.4, -30), (181.6, -14.6), (185, -4), (185, 30)], BL, -3.4, 3.4)); cut(o, box('c', 126, 149, -3.3, 3.3, -56, -30, BL)); settle(o); L = [o]
    # 뒤 방패: 오른쪽은 크고 둥글고, 왼쪽은 걸쇠 뒤로 작다
    s = lathe('shield', [(143.0, 0), (143.0, 19.2), (143.8, 19.8), (147, 19.7), (152, 17.8), (157, 13.4), (161, 8.0), (161, 0)], BL, at=(0, 0, CZ), seg=72); cut(s, box('c', 130, 180, 0, 40, -60, 40, BL)); q = lathe('shieldl', [(143.0, 0), (143.0, 12.4), (143.6, 13.0), (146.6, 12.8), (148.2, 11.8), (150, 9.6), (150, 0)], BL, at=(0, 2.6, CZ), seg=60); cut(q, box('c', 130, 180, -40, 0, -60, 40, BL)); join(s, q); cut(s, box('c', 150, 180, -3.4, 3.4, -10, 40, BL)); cut(s, box('c', 130, 180, -30, 30, 7.6, 40, BL)); cut(s, lathe('c', [(140, 3.6), (143.5, 3.6)], BL, seg=28), lathe('c', [(140, 1.1), (147, 1.1)], BL, seg=14)); L.append(fin(s, .5, 2, 34))
    fr = bar('front', both([(8.2, -8.45, 1), (9.2, -3.6, 4), (9.2, 3.4, 5), (7.9, 8.6, 2), (7.2, RIB - .8, 1)]), BL, FF, 99.6); cut(fr, lathe('c', [(FF - 5, 8.3), (FF + 1.0, 8.3)], BL, seg=48))
    for e in (-1, 1): c = lathe('c', [(0, 4.6), (4, 3.4), (8.6, 0)], BL, at=(-FF, e * 9.6, 10.0), axis='x', seg=32); cut(fr, c)                                                                                              # 총열이 끼워지는 곳의 우묵한 자리
    L.append(fin(fr, .4, 2, 34)); L.append(weighted(lathe('cone', [(98, 8.4), (C0 - .3, 8.4), (C0 - .3, 4.6)], ST, seg=36)))
    L += [screw(128.2, e * 8.5, -38.2, 2.2, d=-18) for e in (-1, 1)] + [screw(170.0, -8.5, -24.0, 2.6, d=70)]
    k = lathe('latch', [(146.6, 0), (146.6, 5.6), (148.6, 5.4), (150.6, 4.4), (154, 4.0), (156.8, 4.3), (157.4, 4.9), (158.8, 5.1), (160.8, 4.6), (162.6, 3.2), (163.3, 0)], BL, at=(0, 11.6, -11.8), seg=36); cut(k, lathe('c', [(157.2, 4.3), (157.2, 9), (157.55, 9), (157.55, 4.3), (157.2, 4.3)], BL, at=(0, 11.6, -11.8), seg=36)); join(k, prism('lk', [(147, -7.6, 1), (157, -8.4, 1), (157, -15.2, 1), (147, -16, 1)], BL, 5, 11)); L.append(weighted(k)); return L + rearsight()


def rearsight():
    z = 14.7; b = prism('rs', [(136, z - 1), (138, z + .3), (147, z + 3.0, 1), (149.4, z + 3.2), (149.4, z - 1)], BL, -5.6, 5.6); fin(b, .4, 2); l = prism('leaf', [(148.6, 12.0, .5), (148.6, SIGHT - 2, 1.4), (150.2, SIGHT, .5), (154.4, SIGHT, .4), (154.4, 12.0, .5)], BL, -7.4, 7.4); cut(l, box('c', 140, 170, -1.75, 1.75, SIGHT - 3.2, SIGHT + 4, BL)); fin(l, .35, 1); L = [b, l]
    for e in (-1, 1): L.append(weighted(lathe('ws', [(e * 6.0, 0), (e * 6.0, 1.7), (e * 7.8, 1.7), (e * 8.0, 1.4), (e * 8.0, 0)], ST, at=(-152.4, 0, SIGHT - 3.4), axis='y', seg=18))); L.append(weighted(lathe('dot', [(154.2, 0), (154.42, 0), (154.46, .55), (154.42, .8), (154.2, .8)], PA, at=(0, e * 4.0, SIGHT - 2.2), axis='x', seg=14)))
    t = lathe('es', [(z, 1.9), (z + 2.3, 1.9), (z + 2.5, 1.6), (z + 2.5, 0)], ST, at=(-142.6, 0, 0), axis='z', seg=20); cut(t, box('c', 139, 146, -.35, .35, z + 1.8, z + 5, ST)); L.append(weighted(t)); return L


def topmount():
    """틀 윗면에 얹는 짧은 레일"""
    r = picatinny('top', 87.0, 5, ZM, AN, 0, base=1.8); s = bar('skirt', both([(10.3, 13.0, 1), (10.3, 7.8, 1.2), (8.15, 7.8, .5), (8.15, 13.0)]), AN, 103, 130); join(r, box('pad', 88.5, 130.2, -10.3, 10.3, 14.75, 16.6, AN)); L = [fin(r, .28, 1, 30)]
    for e in (-1, 1): q = bar('skirt', [(e * 10.3, 16.0, .8), (e * 10.3, 6.6, 1.2), (e * 8.2, 6.6, .5), (e * 8.2, 16.0)], AN, 101.5, 130); L.append(fin(q, .5, 1)); L += [screw(m, e * 10.3, 11.0, 2.0, ST) for m in (107, 124.4)]
    bpy.data.objects.remove(s, do_unlink=True); return L


def trigger():
    P = [(129.4, -40), *spl((128.6, -46), (129.4, -50), (132.0, -53.8), (134.8, -57.4), (135.9, -61.4), (134.8, -65.8), (131.2, -69.8), (125.4, -72.2), n=5), (125.2, -73.2, .4), *spl((130.6, -72.8), (136.0, -69.4), (139.6, -64.0), (141.0, -58.4), (140.6, -53.6), (142.4, -51.0), (147.6, -46.8), n=5), (147, -40)]; o = puff('trig', P, BL, lambda m, z: np.interp(-z, [44, 52, 74], [2.9, 4.0, 4.2]), 1.9, step=1.8, grid=2.8, k=4); return [settle(o)]


def hammer():
    P = [(158.2, 7.2, .4), (158.8, 8.6, .4), (161.2, 8.7, .6), *spl((162.4, 6.8), (164.2, 4.9), (167, 4.2), (170, 5.0), (173.4, 6.8), (176.6, 9.0), (180.4, 10.6), (184.6, 11.2), n=4), (188.6, 10.4, .5), (188.2, 9.4, .4), *spl((183.6, 8.4), (178.4, 6.6), (174, 3.4), (170.2, 0), (167.2, -3.4), (166.4, -5.6), (168.2, -7.2), (172, -8.2), (176.4, -10.4), (180.4, -13.6), n=4), (178, -26), (163.4, -26), *spl((163.0, -8), (161.2, -4), (159.2, 1.4), n=4)]; o = puff('ham', P, 'stainless', lambda m, z: np.interp(m, [172, 178, 184, 189], [3.1, 3.4, 4.4, 4.6]), 1.0, step=2.2, grid=3.4, k=3); [cut(o, moved(box('c', -.35, .35, -9, 9, -.7, 3, ST), TR(m, 0, zz))) for m, zz in ((177.4, 9.6), (179.2, 10.3), (181.0, 10.9), (182.8, 11.2), (184.6, 11.35), (186.4, 11.1))]; return [settle(o)]


# ── 통과 받침 ──────────────────────────────────────────
def cyl():
    """여섯 칸 통. 칸 하나가 60도"""
    o = lathe('cyl', [(C0, 0), (C0, 17.6), (C0 + 1.0, 18.9), (C0 + 2.6, CR), (C1 - 1.4, CR), (C1, CR - 1.2), (C1, 0)], BL, seg=96); H = [lathe('c', [(C0 - 9, 4.65), (C1 + 9, 4.65)], BL, at=(0, CP * sin(i * pi / 3), CP * cos(i * pi / 3)), seg=26) for i in range(6)]
    for i in range(6):
        a = (i + .5) * pi / 3; q = lathe('c', [(C0 - 6, 6.0), (C0 + 20, 6.0), (C0 + 25, 5.0), (C0 + 28.6, 3.0), (C0 + 30, 0)], BL, seg=26); q.data.transform(RX(-math.degrees(a)) @ Matrix.Translation((0, 0, CR + 2.9)) ); cut(o, q); n = prism('n', [(C1 - 7.4, -1.9, .5), (C1 - 2.4, -1.9, .5), (C1 - 2.4, 1.9, .5), (C1 - 7.4, 1.9, .5)], BL, 0, 5); n.data.transform(RX(-math.degrees(i * pi / 3)) @ Matrix.Translation((0, 0, CR - 1.2)) @ RX(90)); cut(o, n)
    cut(o, lump('c', H, BL)); cut(o, lathe('c', [(C0 - 1, 4.2), (C0 + 1.6, 4.2)], BL, seg=24)); fin(o, .3, 1, 30); L = [o]; S_ = []
    for i in range(12): r = 8.4 if i % 2 == 0 else 7.2; a = i * pi / 6 + pi / 6; S_.append((r * sin(a), r * cos(a), 1.0))
    s = bar('star', S_, ST, C1 - .6, C1 + .5); fin(s, .2, 1); t = bar('rat', [(( 4.9 if i % 2 else 3.6) * sin(i * pi / 6), (4.9 if i % 2 else 3.6) * cos(i * pi / 6)) for i in range(12)], ST, C1 + .3, C1 + 1.2); fin(t, .15, 1); L += [s, t]; [q.data.transform(TR(0, 0, CZ)) for q in L]; return L


def crane():
    """왼쪽으로 젖혀지는 받침과 밀대. 아래의 굵은 관이 회전축이다"""
    y, z = HP; P = [(FF + .25, -8.7, .5), *spl((FF + .45, -14), (81.8, -21.4), (84.6, -31), (85.7, -39), n=4), (86.0, -43.4), (99.2, -43.4), (99.2, -8.7, .5)]; o = prism('arm', P, BL, -4.7, 8.5); fin(o, .9, 2, 36); q = lathe('tube', [(85.2, 0), (85.2, 5.2), (86.0, 6.0), (101.8, 6.0), (101.8, 0)], BL, at=(0, y, z), seg=40); cut(q, lathe('c', [(88.4, 5.7), (88.4, 9), (89.0, 9), (89.0, 5.7), (88.4, 5.7)], BL, at=(0, y, z), seg=40), lathe('c', [(98.6, 5.7), (98.6, 9), (99.2, 9), (99.2, 5.7), (98.6, 5.7)], BL, at=(0, y, z), seg=40)); hub = lathe('hub', [(98, 8.6), (C0 - .5, 8.6), (C0 - .5, 0)], BL, at=(0, 0, CZ), seg=40); cut(hub, box('c', 90, 110, -30, -4.7, -60, 10, BL))
    r = lathe('rod', [(46.8, 0), (46.8, 2.4), (47.4, 3.0), (51.0, 3.0), (51.4, 1.8), (52.2, 1.8), (52.6, 3.1), (58.6, 3.1), (59.2, 2.4), (59.4, 1.9), (FF + 3, 1.9)], ST, at=(0, 0, CZ), seg=26); H = [lathe('c', [(46, .4), (59.0, .4)], ST, at=(0, 3.2 * cos(i * pi / 9), CZ + 3.2 * sin(i * pi / 9)), seg=6) for i in range(18)]; cut(r, lump('c', H, ST)); return [o, weighted(q), weighted(hub), weighted(r)]


def round_(bullet=True):
    h = [ahead(lathe('case', [(0, 0), (0, 5.1), (.3, 5.55), (1.3, 5.55), (1.6, 4.75), (32.8, 4.72), (32.8, 4.4), (31.0, 4.3), (31.0, 0)] if not bullet else [(0, 0), (0, 5.1), (.3, 5.55), (1.3, 5.55), (1.6, 4.75), (32.8, 4.72), (32.8, 4.4)], BR, seg=24))]
    if bullet: h.append(ahead(lathe('bul', [(32.4, 4.5), (34.6, 4.45), (37.6, 3.9), (40.0, 2.9), (40.4, 2.2), (40.4, 0)], CO, seg=24)))
    return [weighted(o) for o in h]


def ringof(bullet, m):
    """통 자리에 꽂힌 여섯 발. 바닥이 m, 앞쪽(-m)으로"""
    L = []
    for i in range(6):
        for o in round_(bullet): L.append(moved(o, TR(m, CP * sin(i * pi / 3), CZ + CP * cos(i * pi / 3))))
    return L


# ── 총열 ───────────────────────────────────────────────
def front(k):
    d = MUZ[k]; o = lathe('barrel', [(d, 0), (d, 7.4), (d + .8, 8.0), (d + 2.0, 8.2), (FF + .4, 8.2), (FF + .4, 0)], BL, seg=64)
    lug = lathe('lug', [(d + 1.8, 0), (d + 1.8, 6.4), (d + 2.8, 7.1), (FF - .02, 7.1), (FF - .02, 0)], BL, at=(0, 0, -12.2), seg=52); join(o, bar('web', both([(7.6, -3), (6.5, -7.6, 1), (7.0, -11)]), BL, d + 2.6, FF - .02)); join(o, lug); join(o, prism('rib', [(d + 2.2, 5), (d + 2.2, RIB - .8, .8), (d + 3.2, RIB, .5), (FF - .02, RIB), (FF - .02, 5)], BL, -4.6, 4.6))
    for a in {'std': (10.6, 49.6), 'long': (-41.0, 4.3, 49.6), 'short': (49.6,)}[k]: cut(o, prism('c', [(a, 9.4, .5), (a + 23, 9.4, 1.6), (a + 23.6, 11.8, .5), (a, 11.8, .5)], BL, -20, 20, 5))
    cut(o, lathe('c', [(d - 3, 7.4), (d, 5.6), (d + .8, 4.5), (FF + 5, 4.5)], BL, seg=36)); cut(o, lathe('c', [(45.4, 3.5), (FF + 5, 3.5)], BL, at=(0, 0, CZ), seg=26)); cut(o, prism('c', [(45.0, -8.8, 3.2), (61.4, -8.8, 2), (62.6, -9.6, 1), (90, -9.6), (90, -15.4), (62.6, -15.4, 1), (61.4, -16.0, 2), (45.0, -16.0, 3.2)], BL, -1.5, 20)); fin(o, .5, 2, 34); L = [o]
    b = prism('fs', [(d + 4.2, RIB - 1), (d + 4.4, SIGHT - 1.8, 1), (d + 6.4, SIGHT, .6), (d + 9, SIGHT - .1), (d + 14, SIGHT - 1.1), (d + 21.6, RIB + 1.6, 2), (d + 23, RIB - 1)], BL, -1.6, 1.6); cut(b, prism('c', [(d + 8, SIGHT + 3), (d + 8, SIGHT - 3.0), (d + 18, SIGHT - 4.6), (d + 18, SIGHT + 3)], BL, -5, 5)); fin(b, .2, 1); L.append(b); u = lambda m: float(np.interp(m, [d + 6.4, d + 9, d + 14, d + 21.6], [SIGHT, SIGHT - .1, SIGHT - 1.1, RIB + 1.6])); L.append(fin(prism('ins', [(d + 8.05, u(d + 8.05)), (d + 14, u(d + 14)), (d + 17.95, u(d + 17.95)), (d + 17.95, SIGHT - 4.7), (d + 8.05, SIGHT - 3.1)], RE, -1.55, 1.55), .2, 1))
    for m in (6.2, 12.6): L.append(weighted(lathe('fp', [(-1.95, 0), (-1.95, .75), (1.95, .75), (1.95, 0)], ST, at=(-(d + m), 0, RIB + 1.3), axis='y', seg=14)))
    return L


# ── 손잡이 ─────────────────────────────────────────────
def checkering(P, Wd, R, zone, m, a_=(1.2, 1.9), h=.42):
    """손잡이 옆면에 얹는 마름모 새김. 살(puff)과 같은 식으로 면의 높이를 구해 촘촘한 네모뿔을 세운다"""
    from m870 import sdf
    Q = np.array(fillet(P, 6)); Z = np.array(fillet(zone, 5)); cell = a_[0] * .8; u0 = Z.mean(0); N = int(np.hypot(*((Z.max(0) - Z.min(0)) / a_))) + 2; I = np.arange(-N, N + 1); a, b = np.meshgrid(I, I, indexing='ij'); X = np.stack([(a + b).ravel() * a_[0] / 2, (a - b).ravel() * a_[1] / 2], 1) + u0; B_ = np.concatenate([Z[i] + (Z[(i + 1) % len(Z)] - Z[i]) * np.linspace(0, 1, 40)[:, None] for i in range(len(Z))]); e = sdf(X, Z); nr = B_[np.argmin(((X[:, None] - B_[None]) ** 2).sum(-1), 1)]; X = np.where((np.abs(e) < cell * .55)[:, None], nr, X); hy = lambda X: (lambda d, r_, w: w - r_ + np.sqrt(np.maximum(0, r_ ** 2 - np.maximum(0, r_ - np.maximum(d, 0)) ** 2)))(sdf(X, Q), np.minimum(R(X[:, 0], X[:, 1]), Wd(X[:, 0], X[:, 1])), Wd(X[:, 0], X[:, 1])); y = hy(X); pk = ((a % 2 == 1) & (b % 2 == 1)).ravel() & (e > cell * .75); y = y + np.where(pk, h, .05); y = np.where(np.abs(e) < cell * .55, y - .04, y); K = 2 * N + 1; ok = e > -cell * .55; f = []
    for i in range(K - 1):
        for j in range(K - 1):
            q = [i * K + j, (i + 1) * K + j, (i + 1) * K + j + 1, i * K + j + 1]
            if all(ok[k] for k in q): k = next((t for t in range(4) if pk[q[t]]), 0); q = q[k:] + q[:k]; f += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    use = sorted({k for t in f for k in t}); ix = {k: i for i, k in enumerate(use)}; L = []
    for g in (-1, 1):
        o = obj('chk', [(-X[k][0], g * y[k], X[k][1]) for k in use], [tuple(ix[k] for k in (t if g < 0 else t[::-1])) for t in f], m); o.data.flip_normals() if sum(p.normal.y * p.area for p in o.data.polygons) * g < 0 else None; smooth(o, 12); L.append(o)
    l = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[Z, Z[:1]], axis=0).T))]; q = np.linspace(0, l[-1], int(l[-1] / 1.3), endpoint=False); B = np.stack([np.interp(q, l, np.r_[Z[:, k], Z[:1, k]]) for k in (0, 1)], 1); t = np.roll(B, -1, 0) - np.roll(B, 1, 0); t /= np.hypot(*t.T)[:, None]; nn = np.stack([-t[:, 1], t[:, 0]], 1)   # 새김을 두르는 얇은 테두리
    for g in (-1, 1): L.append(smooth(loft('rim', [[(-(p + n * w)[0], g * (hy(np.array([p + n * w]))[0] + k), (p + n * w)[1]) for w, k in ((-1.15, -.3), (-.7, .3), (0, .46), (.7, .3), (1.15, -.3))] for p, n in zip(np.concatenate([B, B[:1]]), np.concatenate([nn, nn[:1]]))], m, caps=False, close=False), 50))
    return L


GTOP = spl((160.8, -51), (161.8, -44), (164.2, -37.4), (168, -30.4), (173.2, -24.4), (180, -19.6), (186.6, -17.2), (192, -16.6), (196.6, -18.0), (199.2, -21.4), (200.6, -28), (204.4, -35.8), (212.2, -42.8), n=5)
GRIP = GTOP[:-1] + spl((212.2, -42.8), (217.4, -50.4), (222.6, -60.4), (227.6, -71), (232, -81.6), (236, -92), (239.4, -103), (241.4, -113), n=4)[:-1] + [(241.9, -119.4, 1.6), (182.4, -119.4, 1.6)] + spl((183.0, -115), (184.6, -105), (185.8, -92), (186.0, -80), (185.2, -71.6), (182.8, -65.4), (178.4, -61.2), (172, -59.0), (166, -58.8), n=5)[:-1] + [(162.6, -59.2, 1.6), (160.4, -56.4, 1.6)]
THUMB_ = spl((166, -50), (169.6, -44.4), (175, -37), (181, -31.6), (188, -29.0), (201, -28.2), n=5) + [(203, -10), (150, -10), (150, -50)]
def gwide(m, z):
    """목은 가늘고 바닥으로 갈수록 넓다. 위쪽에는 엄지가 놓이는 단이 있다"""
    from m870 import sdf
    w = PC([-10, 20, 34, 48, 60, 80, 104, 120], [12.4, 13.0, 14.6, 15.4, 15.2, 16.6, 18.4, 19.4])(-z); f = np.clip((187 - m) / 26, 0, 1) * np.clip((z + 62) / 12, 0, 1); t = np.clip((sdf(np.stack([m, z], 1), THUMB_) + 4.4) / 8.8, 0, 1); return w * (1 - .10 * f) - 1.7 * t * t * (3 - 2 * t)


def wood():
    """마름모 새김이 든 넓은 나무 손잡이. 등 위쪽만 틀이 드러난다"""
    R = lambda m, z: np.interp(-z, [10, 30, 50, 66, 108, 119], [4.6, 6.0, 9.0, 11.0, 11.0, 4.2]); Z = [(187.4, -64.8, 1.5), (211.2, -45.4, 2.5), (217.2, -54), (224.2, -68.6), (230.6, -83.6), (235.4, -97.4), (238.6, -114.6, 1), (187.6, -114.6, 1), (188.8, -102), (189.6, -88), (189.4, -75)]; o = puff('grip', GRIP, WD, gwide, R, step=3.4, grid=5.6, k=6); settle(o); L = [o] + checkering(GRIP, gwide, R, Z, WD)
    for e in (-1, 1):
        w = float(gwide(np.array([191.2]), np.array([-46.]))[0]); L.append(weighted(lathe('medal', [(e * (w - 2), 0), (e * (w - 2), 6.7), (e * (w + .25), 6.7), (e * (w + .55), 6.4), (e * (w + .55), 5.9), (e * (w + .3), 5.6), (e * (w + .3), 0)], BR, at=(-191.2, 0, -46.0), axis='y', seg=40))); w = float(gwide(np.array([208.]), np.array([-73.]))[0]); L.append(screw(208, e * (w + .5), -73, 3.1, ST, 30))
    return L


def rubber():
    P = GTOP[:-1] + spl((212.2, -42.8), (217.6, -52), (223, -64), (228.6, -79), (233.4, -96), (236.4, -112), n=4)[:-1] + [(237.2, -119, 4), (187.6, -120, 4)] + spl((187.8, -114), (189.6, -107.6), (186.4, -101), (184.4, -95), (188.0, -88), (188.4, -83.6), (184.4, -78), (182.0, -72.6), (182.6, -66.8), (179, -62.0), (172, -59.4), (166, -58.8), n=5)[:-1] + [(162.6, -59.2, 1.6), (160.4, -56.4, 1.6)]
    Wd = lambda m, z: PC([-10, 20, 34, 48, 60, 80, 104, 120], [12.4, 13.0, 14.8, 15.8, 15.8, 16.6, 17.6, 18.2])(-z); R = lambda m, z: np.interp(-z, [10, 30, 50, 66, 108, 119], [4.6, 7.0, 10.0, 13.0, 12.6, 6.0]); Z = [([(188, -62, 4), (209, -47, 4), (218, -64), (226, -86), (231, -108, 5), (196, -110, 5), (196, -92), (194, -76)], 'checker', .3)]; return [settle(puff('grip', P, RU, Wd, R, step=3.6, grid=6., k=6, zones=Z))]


def loader():
    """급속장전기 몸통과 손잡이. 탄 바닥이 닿는 면이 통 뒷면"""
    m = C1 + 1.4; o = lathe('ld', [(m - 3.4, 0), (m - 3.4, 8.0), (m - 2.4, 8.6), (m + .1, 8.6), (m + .1, 18.6), (m + .9, 19.4), (m + 8.4, 19.4), (m + 9.4, 18.6), (m + 11.0, 12.0), (m + 11.4, 0)], PO, at=(0, 0, CZ), seg=56); H = [lathe('c', [(m - 1, 5.75), (m + 1.6, 5.75)], PO, at=(0, CP * sin(i * pi / 3), CZ + CP * cos(i * pi / 3)), seg=24) for i in range(6)]; H += [lathe('c', [(m + 2.4, 1.5), (m + 13, 1.5)], PO, at=(0, 20.0 * sin((i + .5) * pi / 9), CZ + 20.0 * cos((i + .5) * pi / 9)), seg=10) for i in range(18)]; cut(o, lump('c', H, PO)); fin(o, .4, 1, 34); k = lathe('kn', [(m + 11, 6.0), (m + 14, 5.6), (m + 15, 7.6), (m + 25.6, 7.6), (m + 27, 6.4), (m + 27, 0)], AN, at=(0, 0, CZ), seg=40); H = [lathe('c', [(m + 16.4, .7), (m + 25, .7)], AN, at=(0, 7.9 * cos(i * pi / 10), CZ + 7.9 * sin(i * pi / 10)), seg=8) for i in range(20)]; cut(k, lump('c', H, AN)); return [o, fin(k, .3, 1, 34)]


SOCKETS = {'optic': (109.4, 0, ZM), 'optic0': (106, 0, ZM), 'optic1': (113, 0, ZM), 'irons': (152, 0, SIGHT), 'eject': (C1, 0, CZ), 'grip': (190, 0, -46), 'gripend': (210, 0, -104), 'trigger': (135.4, 0, -59), 'maggrab': (C1 + 18, 0, CZ), 'cylrear': (C1, 0, CZ), 'butt': (212, 0, -119.4)}
for _k in MUZ: SOCKETS[f'front/{_k}:muzzle'] = (MUZ[_k], 0, 0)


def build():
    G = {}; ax = (-(C0 + C1) / 2, 0, CZ); G['body'] = dict(main=frame(), topmount=topmount(), cyl=(cyl(), ax), shells=(ringof(True, C1 + 1.35), ax), crane=(crane(), (-93.5, *HP)), trigger=(trigger(), (-139, 0, -41)), hammer=(hammer(), (-170, 0, -24)), rounds=round_(False))
    for k in MUZ: G[f'front/{k}'] = dict(main=front(k))
    G['stock/wood'] = dict(main=wood()); G['stock/rubber'] = dict(main=rubber()); G['mag/6'] = dict(main=loader(), shells=ringof(True, C1 + 1.35)); return G
