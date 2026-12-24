"""큰 틀의 6연발 회전식 권총 (게임용 겉모습만). m 은 기본(4인치) 총열 끝에서 뒤로 잰 mm, 총열 축이 z=0. 살을 붙이는 도구는 m870.py 의 것을 같이 쓴다"""
from kit import *
from m870 import puff, settle, spl, lump, ahead, moved, copy
from scipy.interpolate import PchipInterpolator as PC
NAME = '.357 회전식 권총'; DEFAULT = dict(front='std', stock='wood', mag='6')
BL, ST, WD, RU, BR, CO, PA, AN, PO, RE = 'blued', 'steel', 'wood', 'rubber', 'brass', 'copper', 'paint', 'anod', 'poly', 'redplug'
RX = lambda d: Matrix.Rotation(radians(d), 4, 'X'); RY = lambda d: Matrix.Rotation(radians(d), 4, 'Y'); TR = lambda m, y, z: Matrix.Translation((-m, y, z))
CZ, CR, CP, C0, C1 = -13.0, 19.8, 13.0, 104.2, 145.0                                                  # 통 축 높이, 반지름, 약실이 놓인 원, 앞면, 뒷면
HP = (6.0, -32.5); RIB, SIGHT = 17.4, 25.4; MUZ = dict(std=0., long=-50.8, short=38.1); FF = 97.0     # 받침 회전축 (y, z), 리브 윗면, 조준선, 틀 앞면
def fin(o, w=.4, seg=2, ang=32): return weighted(bevel(o, w, seg, ang))
def both(P): return [(a, *r) for a, *r in P] + [(-a, *r) for a, *r in reversed(P)]
def screw(m, y, z, r, mt=BL, d=30):
    e = 1 if y > 0 else -1; o = lathe('scr', [(y - e * 2, 0), (y - e * 2, r), (y + e * .15, r), (y + e * .55, r * .8), (y + e * .7, 0)], mt, at=(-m, 0, z), axis='y', seg=22); c = box('c', -r * 1.4, r * 1.4, y + e * .1, y + e * 4, -r * .14, r * .14, mt); c.data.transform(TR(m, 0, z) @ RY(d)); return weighted(cut(o, c))


# ── 틀 ─────────────────────────────────────────────────
OUT = [(FF, -9.6), (FF, RIB, .8), (147, RIB), (158.6, RIB, 1.5), *spl((160.4, 12), (163, 5), (166.8, -.6), (172, -3.4), (178, -4.6), (184.6, -7.4), (187.6, -12.2), (187.0, -18.6), (184.4, -26), (183.4, -34), (185.6, -46), (190.4, -60), (197, -75), (205, -92), (212, -106)), (214.4, -111, 3), (196, -117, 3), *spl((192, -106), (184, -86), (175.4, -68), (168.0, -55), (165.6, -50.6), (163.8, -52.0), (161, -57), (156, -62.4), (148.6, -65.8), (139, -66.6), (129.4, -64.4), (122.6, -59.0), (118.6, -51), (116.4, -43.6), (112.4, -39.8), (105, -38.6)), (FF + .2, -38.0, 2)]
WIN = [(C0 - .7, 8.4, 1.2), (C1 + 2.6, 8.4, 1.2), (C1 + 2.6, -34.4, 1.6), (C0 - .7, -34.4, 1.6)]
TG = spl((126.4, -44.6), (125.4, -50), (128, -56), (133.6, -60.4), (140.6, -62), (148, -60.6), (154, -56.6), (157.4, -51), (157.8, -45.6), (155, -42.0), (146, -40.6), (136, -40.6), (129.6, -41.6), (126.4, -44.6))[:-1]


def frame():
    Wd = lambda m, z: np.where(z > 6, 7.6, np.interp(-z, [0, 36, 41, 48, 70, 116], [8.6, 8.6, 7.4, 6.2, 6.2, 6.6])); R = lambda m, z: np.interp(-z, [-18, -6, 36, 46, 116], [1.6, 2.2, 2.6, 3.0, 2.6]); o = puff('frame', OUT, BL, Wd, R, step=4., grid=6.5, k=4)
    cut(o, prism('c', WIN, BL, -40, 40, 5), prism('c', TG, BL, -40, 40)); cut(o, prism('c', [(FF - 3, -9.8), (C0 - .4, -9.8), (C0 - .4, -36.0, 1), (FF - 3, -36.0)], BL, -4.9, 40)); cut(o, prism('c', [(156, 30), (156, -21), (170.4, -21), (171.4, -8), (174.6, -1.6), (182, 3), (192, 8), (192, 30)], BL, -3.4, 3.4)); cut(o, box('c', 134, 152, -2.9, 2.9, -50, -34, BL)); settle(o); L = [o]
    s = lathe('shield', [(C1 + 1.4, 0), (C1 + 1.4, 19.4), (C1 + 2.4, 20.0), (C1 + 7, 19.8), (C1 + 12, 17.4), (C1 + 17, 12.6), (C1 + 20, 8.0), (C1 + 20, 0)], BL, at=(0, 0, CZ), seg=72); cut(s, box('c', C1 + 8, 180, -3.4, 3.4, -10, 40, BL)); cut(s, box('c', 130, 180, -30, 30, 7.6, 40, BL)); cut(s, lathe('c', [(C1, 3.6), (C1 + 1.9, 3.6)], BL, seg=28), lathe('c', [(C1, 1.1), (C1 + 5, 1.1)], BL, seg=14)); L.append(fin(s, .6, 2, 34))
    fr = bar('front', both([(9.3, -9.5, 1.5), (10.4, -4.0, 4), (10.4, 3.6, 5), (7.6, 10.4, 3), (7.6, RIB - .02, .8)]), BL, FF, C0 - .7); cut(fr, lathe('c', [(FF - 5, 9.25), (FF + 1.2, 9.25)], BL, seg=48)); L.append(fin(fr, .5, 2, 34)); L.append(weighted(lathe('cone', [(FF, 9.2), (C0 - .25, 9.2), (C0 - .25, 4.6)], ST, seg=36)))
    L += [screw(118.0, -8.5, -37.0, 2.3), screw(170.0, -8.5, -23.0, 2.6, d=70), screw(155.6, -8.5, -37.6, 2.3, d=-20)]
    k = prism('latch', [(156.6, -2.2, 2), (163.6, -1.6, 2.6), (171.4, -5.6, 3), (171.4, -11.6, 3), (163.0, -13.8, 3), (156.6, -12.0, 2)], BL, 7.0, 15.4); [cut(k, box('c', 158.6 + 1.7 * i, 159.4 + 1.7 * i, 14.8, 20, -20, 5, BL)) for i in range(5)]; L.append(fin(k, 1.2, 3, 34)); return L + rearsight()


def rearsight():
    b = prism('rs', [(141.6, RIB - 1), (141.6, RIB + 1.2, .6), (152, RIB + 2.4, 1), (157.4, RIB + 3.4, .8), (162.6, RIB + 3.4, .8), (162.6, RIB - 1)], BL, -6.4, 6.4); fin(b, .4, 2); l = box('leaf', 159.0, 161.6, -7.4, 7.4, RIB + .6, SIGHT, BL); cut(l, box('c', 150, 170, -1.75, 1.75, SIGHT - 3.4, SIGHT + 4, BL)); fin(l, .3, 1); s = weighted(lathe('ws', [(-8.0, 0), (-8.0, 1.9), (-7.0, 1.9)], ST, at=(-160.2, 0, RIB + 3.4), axis='y', seg=18)); t = lathe('es', [(RIB + 1, 2.1), (RIB + 2.4, 2.1), (RIB + 2.6, 1.8), (RIB + 2.6, 0)], ST, at=(-150.4, 0, 0), axis='z', seg=20); cut(t, box('c', 147, 154, -.35, .35, RIB + 1.9, RIB + 5, ST)); L = [b, l, s, weighted(t)]
    for e in (-1, 1): L.append(weighted(lathe('dot', [(161.4, 0), (161.62, 0), (161.66, .55), (161.62, .8), (161.4, .8)], PA, at=(0, e * 4.0, SIGHT - 2.4), axis='x', seg=14)))
    return L


def topmount():
    """리브 위에 얹는 짧은 레일"""
    z = RIB + 7.8; r = picatinny('top', 92.6, 5, z, AN, 0, base=1.8); s = bar('skirt', both([(9.9, RIB + 1.4, 1), (9.9, RIB - 5.6, 1.2), (7.75, RIB - 5.6, .5)]), AN, 96.6, 135); cut(s, box('c', 90, 140, -7.72, 7.72, 0, RIB + .04, AN)); L = [fin(r, .28, 1, 30), fin(s, .5, 1)]
    for m in (105, 127): L += [screw(m, e * 9.9, RIB - 2.4, 2.0, ST) for e in (-1, 1)]
    return L


def trigger():
    P = [(138.6, -38), *spl((139.4, -42.6), (141.6, -47.0), (143.2, -51.4), (142.8, -55.6)), (140.4, -59.0, 1), (142.2, -60.2, 1), *spl((146.4, -56.6), (148.0, -52.0), (147.6, -46.6), (146.8, -42)), (147.4, -38)]; o = puff('trig', P, BL, 4.0, 2.4, step=2., grid=3., k=4); return [settle(o)]


def hammer():
    P = [(158.6, -20), (156.0, -4), (155.2, 6.0, 1), (156.4, 11.6, 1.6), (161.6, 13.4, 2), *spl((166.6, 11.4), (172.0, 10.4), (178.6, 12.8), (184.0, 16.6)), (186.4, 15.4, 1), *spl((184.2, 11.0), (179.0, 6.6), (173.2, 3.4), (170.4, -1.6), (170.0, -8)), (171, -20)]; o = prism('ham', P, ST, -3.1, 3.1, 6); s = loft('spur', [[(-(m + a), y * w, z + b) for a, b, y in ((-1.2, 1.4, -1), (-1.2, 1.4, 1), (.8, -1.4, 1), (.8, -1.4, -1))] for m, z, w in ((172, 9.4, 3.0), (177, 11.0, 4.4), (182, 13.8, 5.2), (185.6, 16.0, 4.6))], ST); join(o, s); [cut(o, moved(box('c', -1.0 + 2 * i, -.2 + 2 * i, -9, 9, 1.0, 4, ST), TR(179.0, 0, 11.6) @ RY(-33))) for i in range(-2, 4)]; return [fin(o, .4, 2, 34)]


# ── 통과 받침 ──────────────────────────────────────────
def cyl():
    """여섯 칸 통. 칸 하나가 60도"""
    o = lathe('cyl', [(C0, 0), (C0, 17.6), (C0 + 1.0, 18.9), (C0 + 2.6, CR), (C1 - .8, CR), (C1, CR - .8), (C1, 0)], BL, seg=96); H = [lathe('c', [(C0 - 9, 4.65), (C1 + 9, 4.65)], BL, at=(0, CP * sin(i * pi / 3), CP * cos(i * pi / 3)), seg=26) for i in range(6)]
    for i in range(6):
        a = (i + .5) * pi / 3; q = lathe('c', [(C0 - 6, 6.0), (C0 + 21, 6.0), (C0 + 25, 4.8), (C0 + 27.4, 2.6), (C0 + 28, 0)], BL, seg=26); q.data.transform(RX(-math.degrees(a)) @ Matrix.Translation((0, 0, CR + 2.9)) ); cut(o, q); n = prism('n', [(C1 - 9.6, -1.9, 1), (C1 - 5.4, -1.9, 1), (C1 - 5.4, 1.9, 1), (C1 - 9.6, 1.9, 1)], BL, 0, 5); n.data.transform(RX(-math.degrees(i * pi / 3)) @ Matrix.Translation((0, 0, CR - 1.2)) @ RX(90)); cut(o, n)
    cut(o, lump('c', H, BL)); cut(o, lathe('c', [(C0 - 1, 4.2), (C0 + 1.6, 4.2)], BL, seg=24)); fin(o, .3, 1, 30); L = [o]; S_ = []
    for i in range(12): r = 8.4 if i % 2 == 0 else 7.2; a = i * pi / 6 + pi / 6; S_.append((r * sin(a), r * cos(a), 1.0))
    s = bar('star', S_, ST, C1 - .6, C1 + .5); fin(s, .2, 1); t = bar('rat', [(( 4.9 if i % 2 else 3.6) * sin(i * pi / 6), (4.9 if i % 2 else 3.6) * cos(i * pi / 6)) for i in range(12)], ST, C1 + .3, C1 + 1.2); fin(t, .15, 1); L += [s, t]; [q.data.transform(TR(0, 0, CZ)) for q in L]; return L


def crane():
    """왼쪽으로 젖혀지는 받침과 밀대"""
    y, z = HP; o = lathe('cr', [(FF + .4, 9.6), (C0 - .9, 9.6)], BL, at=(0, 0, CZ), seg=44); join(o, lathe('cr2', [(FF + .4, 3.3), (C0 - .9, 3.3)], BL, at=(0, y - .7, z), seg=32)); join(o, bar('cw', [(-9.0, CZ), (8.6, CZ), (8.6, z), (4.0, z - 3.2), (-4.7, z - 3.2)], BL, FF + .2, C0 - .9)); cut(o, box('c', 90, 110, -30, -4.7, -60, 10, BL)); fin(o, .6, 2, 34); r = lathe('rod', [(48.6, 0), (48.6, 2.6), (49.4, 3.6), (57.6, 3.6), (58.4, 2.5), (FF + 2, 2.5)], ST, at=(0, 0, CZ), seg=28); H = [lathe('c', [(48, .45), (57, .45)], ST, at=(0, 3.75 * cos(i * pi / 9), CZ + 3.75 * sin(i * pi / 9)), seg=6) for i in range(18)]; cut(r, lump('c', H, ST)); return [o, weighted(r)]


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
    d = MUZ[k]; o = lathe('barrel', [(d, 0), (d, 8.0), (d + .9, 9.0), (d + 2.0, 9.2), (FF + .1, 9.2), (FF + .1, 0)], BL, seg=64)
    lug = lathe('lug', [(d + 1.0, 0), (d + 1.0, 5.6), (d + 3.0, 7.2), (FF + .1, 7.2), (FF + .1, 0)], BL, at=(0, 0, -14.6), seg=52); join(o, bar('web', both([(8.6, -2), (7.2, -8), (7.15, -14.6)]), BL, d + 2.6, FF + .08)); join(o, lug); n = {'std': 3, 'long': 5, 'short': 2}[k]; join(o, prism('rib', [(d + .6, 5), (d + 1.2, RIB - 1.2, 1.4), (d + 4.0, RIB, 1.5), (FF + .1, RIB), (FF + .1, 5)], BL, -3.9, 3.9)); p = (FF - d - 16) / n
    for i in range(n): a = d + 10 + p * i; cut(o, prism('c', [(a, 9.9, 1.9), (a + p - 7, 9.9, 1.9), (a + p - 7, 13.9, 1.9), (a, 13.9, 1.9)], BL, -20, 20, 5))
    cut(o, lathe('c', [(d - 3, 8.6), (d, 6.4), (d + 1.1, 4.5), (FF + 5, 4.5)], BL, seg=36)); c = lathe('c', [(46, 4.3), (FF + 5, 4.3)], BL, at=(0, 0, CZ), seg=28); join(c, box('c2', 46, FF + 5, 0, 20, CZ - 4.3, CZ + 4.3, BL)); cut(o, c); fin(o, .5, 2, 34); L = [o]
    b = prism('fs', [(d + 3.4, RIB - 1), (d + 4.6, SIGHT - .6, .6), (d + 6.8, SIGHT, .4), (d + 12, SIGHT - 1.2), (d + 28, RIB + .4), (d + 28, RIB - 1)], BL, -1.6, 1.6); cut(b, prism('c', [(d + 8, SIGHT + 3), (d + 8, SIGHT - 3.4), (d + 19, SIGHT - 6.4), (d + 19, SIGHT + 3)], BL, -5, 5)); fin(b, .25, 1); L.append(b); u = lambda m: float(np.interp(m, [d + 6.8, d + 12, d + 28], [SIGHT, SIGHT - 1.2, RIB + .4])); L.append(fin(prism('ins', [(d + 8.05, u(d + 8.05)), (d + 12, u(d + 12)), (d + 18.95, u(d + 18.95)), (d + 18.95, SIGHT - 6.5), (d + 8.05, SIGHT - 3.5)], RE, -1.55, 1.55), .2, 1)); return L


# ── 손잡이 ─────────────────────────────────────────────
def checkering(P, Wd, R, zone, m, cell=.95, h=.42, tilt=28):
    """손잡이 옆면에 얹는 마름모 새김. 살(puff)과 같은 식으로 면의 높이를 구해 촘촘한 네모뿔을 세운다"""
    from m870 import sdf
    Q = np.array(fillet(P, 6)); Z = np.array(fillet(zone, 5)); c, s_ = cos(radians(tilt)), sin(radians(tilt)); u0 = Z.mean(0); N = int(np.hypot(*(Z.max(0) - Z.min(0))) / cell / 2) + 2; I = np.arange(-N, N + 1); a, b = np.meshgrid(I, I, indexing='ij'); X = np.stack([a, b], -1).reshape(-1, 2) * cell; X = np.stack([X[:, 0] * .62 * c - X[:, 1] * s_, X[:, 0] * .62 * s_ + X[:, 1] * c], 1) + u0; B_ = np.concatenate([Z[i] + (Z[(i + 1) % len(Z)] - Z[i]) * np.linspace(0, 1, 40)[:, None] for i in range(len(Z))]); e = sdf(X, Z); nr = B_[np.argmin(((X[:, None] - B_[None]) ** 2).sum(-1), 1)]; X = np.where((np.abs(e) < cell * .55)[:, None], nr, X); hy = lambda X: (lambda d, r_, w: w - r_ + np.sqrt(np.maximum(0, r_ ** 2 - np.maximum(0, r_ - np.maximum(d, 0)) ** 2)))(sdf(X, Q), np.minimum(R(X[:, 0], X[:, 1]), Wd(X[:, 0], X[:, 1])), Wd(X[:, 0], X[:, 1])); y = hy(X); pk = ((a % 2 == 1) & (b % 2 == 1)).ravel() & (e > cell * .75); y = y + np.where(pk, h, .05); y = np.where(np.abs(e) < cell * .55, y - .04, y); K = 2 * N + 1; ok = e > -cell * .55; f = []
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


def wood():
    """격자 무늬가 든 넓은 나무 손잡이. 뒤쪽은 틀이 드러난다"""
    P = [(166.0, -31.0, 4), (180.4, -28.4, 4), *spl((180.0, -36), (182.2, -48), (187.0, -62), (194.0, -77), (202, -94), (210, -110)), (214.0, -118.6, 5), (188.6, -126.6, 6), *spl((184.6, -118), (178.8, -104), (173.6, -90), (169.4, -78), (163.4, -68), (160.0, -60.6), (161.6, -53.0), (164.4, -45)), (164.6, -38, 3)]; Wd = lambda m, z: np.interp(-z, [26, 40, 60, 80, 104, 127], [11.6, 15.0, 15.6, 15.2, 17.0, 18.6]); R = lambda m, z: np.interp(-z, [26, 40, 70, 115, 127], [6.0, 9.0, 11.0, 11.0, 6.0])
    Z = [(166.4, -57, 4), (180.4, -49, 4), (188, -70, 20), (201.4, -100, 5), (184.6, -108, 5), (177, -88, 20), (169.4, -72, 10)]; o = puff('grip', P, WD, Wd, R, step=4., grid=6.5, k=6); cut(o, prism('c', [(150, -20), (165.6, -20), (165.6, -48), (158.4, -58), (150, -58)], WD, -6.3, 6.3)); settle(o); L = [o] + checkering(P, Wd, R, Z, WD)
    for e in (-1, 1): L.append(weighted(lathe('esc', [(e * 12, 0), (e * 12, 3.6), (e * 16.0, 3.8), (e * 16.5, 3.4), (e * 16.5, 2.9), (e * 16.2, 2.7), (e * 16.2, 0)], BR, at=(-184.8, 0, -84), axis='y', seg=28)))
    return L


def rubber():
    P = [(165.4, -30.0, 4), (181.0, -27.8, 4), *spl((184.6, -36), (187.6, -47), (192.4, -61), (199.4, -77), (207.4, -94), (214, -108)), (217.0, -116.4, 6), (190.0, -124.6, 6), *spl((186, -115), (184.4, -107), (180.4, -100), (177.2, -94), (177.0, -87), (172.4, -81), (168.8, -75.6), (168.0, -68.4), (162.6, -62.6), (160.6, -56.6), (163, -48)), (164.4, -38, 3)]; Wd = lambda m, z: np.interp(-z, [26, 40, 60, 90, 125], [11.0, 14.6, 15.4, 15.6, 16.6]); R = lambda m, z: np.interp(-z, [26, 40, 70, 112, 125], [6.0, 10.0, 12.4, 12.0, 6.5]); Z = [([(170, -50, 5), (184, -44, 5), (191, -66, 8), (207.4, -103, 6), (191, -110, 6), (184, -92, 8), (174, -70, 6)], 'checker', .25)]; o = settle(puff('grip', P, RU, Wd, R, step=4., grid=6.5, k=6, zones=Z)); return [o]


def loader():
    """급속장전기 몸통과 손잡이. 탄 바닥이 닿는 면이 통 뒷면"""
    m = C1 + 1.4; o = lathe('ld', [(m - 3.4, 0), (m - 3.4, 8.0), (m - 2.4, 8.6), (m + .1, 8.6), (m + .1, 18.6), (m + .9, 19.4), (m + 8.4, 19.4), (m + 9.4, 18.6), (m + 11.0, 12.0), (m + 11.4, 0)], PO, at=(0, 0, CZ), seg=56); H = [lathe('c', [(m - 1, 5.75), (m + 1.6, 5.75)], PO, at=(0, CP * sin(i * pi / 3), CZ + CP * cos(i * pi / 3)), seg=24) for i in range(6)]; H += [lathe('c', [(m + 2.4, 1.5), (m + 13, 1.5)], PO, at=(0, 20.0 * sin((i + .5) * pi / 9), CZ + 20.0 * cos((i + .5) * pi / 9)), seg=10) for i in range(18)]; cut(o, lump('c', H, PO)); fin(o, .4, 1, 34); k = lathe('kn', [(m + 11, 6.0), (m + 14, 5.6), (m + 15, 7.6), (m + 25.6, 7.6), (m + 27, 6.4), (m + 27, 0)], AN, at=(0, 0, CZ), seg=40); H = [lathe('c', [(m + 16.4, .7), (m + 25, .7)], AN, at=(0, 7.9 * cos(i * pi / 10), CZ + 7.9 * sin(i * pi / 10)), seg=8) for i in range(20)]; cut(k, lump('c', H, AN)); return [o, fin(k, .3, 1, 34)]


ZM = RIB + 7.8
SOCKETS = {'optic': (115, 0, ZM), 'optic0': (110, 0, ZM), 'optic1': (120, 0, ZM), 'irons': (160.2, 0, SIGHT), 'eject': (C1, 0, CZ), 'grip': (176, 0, -46), 'gripend': (198, 0, -110), 'trigger': (142.6, 0, -50), 'maggrab': (C1 + 18, 0, CZ), 'cylrear': (C1, 0, CZ), 'butt': (201, 0, -122)}
for _k in MUZ: SOCKETS[f'front/{_k}:muzzle'] = (MUZ[_k], 0, 0)


def build():
    G = {}; ax = (-(C0 + C1) / 2, 0, CZ); G['body'] = dict(main=frame(), topmount=topmount(), cyl=(cyl(), ax), shells=(ringof(True, C1 + 1.35), ax), crane=(crane(), (-(FF + 3.4), *HP)), trigger=(trigger(), (-142, 0, -36)), hammer=(hammer(), (-165.4, 0, -17)), rounds=round_(False))
    for k in MUZ: G[f'front/{k}'] = dict(main=front(k))
    G['stock/wood'] = dict(main=wood()); G['stock/rubber'] = dict(main=rubber()); G['mag/6'] = dict(main=loader(), shells=ringof(True, C1 + 1.35)); return G
