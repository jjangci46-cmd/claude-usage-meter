"""분대 기관총. m 은 긴 총열에 단 소염기의 끝에서 뒤로 잰 거리, 총열 축이 z 0"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *
NAME = '분대 기관총'; DEFAULT = dict(front='std', stock='fixed', mag='200')
AN, PH, PO, PT, RU, ST, BL = 'anod', 'phos', 'poly', 'polytex', 'rubber', 'steel', 'blued'
ZT = 50.4                                                                                          # 덮개 윗레일의 높이
SOCKETS = {'optic': (586, 0, ZT), 'optic0': (536, 0, ZT), 'optic1': (622, 0, ZT), 'eject': (590, -24, -18), 'grip': (748, 0, -72), 'gripend': (768, 0, -140), 'trigger': (703, 0, -64), 'maggrab': (556, 30, -130), 'butt': (1043, 0, -40), 'stock/para:butt': (1008, 0, -38), 'irons': (690, 0, 68.6),
           'front/std:muzzle': (42, 0, 0), 'front/std:under': (330, 0, -66), 'front/std:right': (320, -36, -24), 'front/std:left': (320, 36, -24), 'front/std:hold': (390, 0, -66),
           'front/short:muzzle': (150, 0, 0), 'front/short:under': (330, 0, -66), 'front/short:right': (320, -36, -24), 'front/short:left': (320, 36, -24), 'front/short:hold': (390, 0, -66)}
RX = lambda d: Matrix.Rotation(radians(d), 3, 'X'); RY = lambda d: Matrix.Rotation(radians(d), 3, 'Y'); RZ = lambda d: Matrix.Rotation(radians(d), 3, 'Z')


def fin(o, w=.4, seg=2, ang=32): return weighted(bevel(o, w, seg, ang))
def rot(o, t, at=(0, 0, 0)): c = Vector(at); o.data.transform(Matrix.Translation(c) @ Matrix.Rotation(radians(t), 4, 'X') @ Matrix.Translation(-c)); return o
def move(o, x=0, y=0, z=0): o.data.transform(Matrix.Translation((x, y, z))); return o
def pin(m, z, y0, y1, r=2.4, k=PH, seg=14, dome=.5):
    """옆면에 솟은 핀이나 리벳. y0 은 속, y1 은 겉"""
    s = 1 if y1 > y0 else -1; return weighted(lathe('pin', [(y0, 0), (y0, r), (y1 - s * dome, r), (y1, r - dome), (y1, 0)], k, at=(-m, 0, z), axis='y', seg=seg))


def soft(o, w=.5, seg=2, ang=35):
    """휘어진 면을 합치지 않고 모서리만 깎는다"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=4e-3); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=4e-3); bm.to_mesh(o.data); bm.free(); q = o.modifiers.new('v', 'BEVEL'); q.width = w; q.segments = seg; q.limit_method = 'ANGLE'; q.angle_limit = radians(ang); q.use_clamp_overlap = False; q.profile = .62; apply(o); return weighted(o)


def pipe(n, P, r, m, seg=14, sub=6):
    """점들을 부드럽게 잇는 둥근 막대. P 는 (m, y, z)"""
    Q = [Vector((-a, y, z)) for a, y, z in P]; C = []
    for i in range(len(Q) - 1):
        a, b, c, d = Q[max(0, i - 1)], Q[i], Q[i + 1], Q[min(len(Q) - 1, i + 2)]
        for j in range(sub): t = j / sub; C.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    C.append(Q[-1]); R_ = []; u = None
    for i, p in enumerate(C):
        t = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized(); u = (u - t * u.dot(t)).normalized() if u else t.orthogonal().normalized(); v = t.cross(u); rr = r(i / (len(C) - 1)) if callable(r) else r; R_.append([p + (u * cos(q) + v * sin(q)) * rr for q in [2 * pi * k / seg for k in range(seg)]])
    return weighted(loft(n, R_, m))


# ── 총열과 앞부분 ──
def barrel(S):
    """S 는 소염기가 닿는 어깨"""
    o = lathe('barrel', [(S - 14, 0), (S - 14, 4.6), (S - 13.4, 5.9)] + [q for i in range(6) for q in ((S - 12.2 + i * 1.9, 5.9), (S - 11.6 + i * 1.9, 5.25), (S - 11.2 + i * 1.9, 5.25), (S - 10.6 + i * 1.9, 5.9))] + [(S + .2, 5.9), (S + .4, 8.3), (S + 1, 8.7), (186, 8.7), (186.4, 9.6), (228, 9.6), (300, 10.6), (404, 11.6), (406, 13.4), (446, 13.4), (447, 15.6), (470, 15.6), (470, 0)], PH, seg=40)
    cut(o, lathe('c', [(S - 20, 2.8), (S + 30, 2.8), (S + 30, 0)], PH, seg=24)); return [weighted(o)]


def gasblock():
    """총열을 무는 가스 블록과 그 위의 가늠쇠, 앞으로 나온 가스 조절기"""
    o = lathe('gb', [(188, 9), (188, 12.6), (189, 13.6), (221, 13.6), (222, 12.6), (222, 9)], PH, seg=32); join(o, bar('gbw', [(-8.4, 0), (8.4, 0), (9.6, -25), (-9.6, -25)], PH, 191, 219)); join(o, lathe('gc', [(186, 0), (186, 12.0), (187, 13.0), (223, 13.0), (224, 12.0), (224, 0)], PH, at=(0, 0, -25), seg=36))
    join(o, prism('fsb', [(192, 8), (195, 20, 3), (200.4, 40, 4), (200.4, 47, 1), (213.4, 47, 1), (214, 38, 4), (219, 18, 4), (220, 8)], PH, -7.4, 7.4)); cut(o, prism('c', [(200.6, 17, 3), (212.6, 17, 3), (209.6, 34, 3), (204.0, 34, 3)], PH, -30, 30)); cut(o, lathe('c', [(180, 9.4), (230, 9.4)], PH, seg=24)); fin(o, .5, 1, 28); L = [o]
    h = bar('hood', [(-8.2, 43, 2), (8.2, 43, 2), (12.4, 54, 5), (12.4, 67, 9), (8.6, 76.4, 1.6), (5.4, 74.8, 1.4), (8.8, 66.6, 8), (8.8, 57.6, 6.6), (0, 51.0, 5), (-8.8, 57.6, 6.6), (-8.8, 66.6, 8), (-5.4, 74.8, 1.4), (-8.6, 76.4, 1.6), (-12.4, 67, 9), (-12.4, 54, 5)], PH, 199.8, 214.0, 5); L.append(fin(h, .5, 1, 28)); L.append(weighted(lathe('post', [(49, 3.0), (56.6, 3.0), (57.4, 1.8), (58.2, 1.05), (68.6, .95), (68.6, 0)], ST, at=(-206.9, 0, 0), axis='z', seg=20)))
    g = lathe('reg', [(168, 0), (168, 5.4), (168.8, 6.2), (174, 6.2), (174.4, 8.2), (175.2, 9.0), (180, 9.0), (180.8, 8.2), (181, 7.2), (186.2, 7.2)], ST, at=(0, 0, -25), seg=28); [cut(g, rot(box('c', 174, 181.4, 8.2, 12, -25 - 1.4, -25 + 1.4, ST), 40 * i, (0, 0, -25))) for i in range(9)]; cut(g, box('c', 160, 171.4, -10, 10, -26.1, -23.9, ST)); L.append(fin(g, .25, 1)); L.append(fin(prism('lev', [(175.4, -31), (180, -31), (180.6, -46, 2.4), (175, -46, 2.4)], PH, -3.4, 3.4), .6, 2)); L.append(weighted(lathe('gt', [(222, 9.6), (226, 9.6), (226.6, 9.0), (470, 9.0)], BL, at=(0, 0, -25), seg=40))); return L


def shield():
    """총열 위를 덮는 방열판: 얇은 반원통에 긴 구멍 석 줄"""
    ri, ro = 15.4, 17.2; A = [radians(a) for a in np.linspace(-8, 188, 27)]; P = [(ro * cos(a), 2.4 + ro * sin(a)) for a in A] + [(ri * cos(a), 2.4 + ri * sin(a)) for a in reversed(A)]; o = bar('hs', P, PH, 230, 402)
    for t in (-52, 0, 52):
        for i in range(8): cut(o, rot(box('c', 238 + 20.6 * i, 252 + 20.6 * i, -3.3, 3.3, 7, 40, PH), t, (0, 0, 2.4)))
    fin(o, .3, 1, 30); L = [o]
    for m in (229.4, 396): b = bar('hb', [((ro + .9) * cos(a), 2.4 + (ro + .9) * sin(a)) for a in A] + [(ri * cos(a), 2.4 + ri * sin(a)) for a in reversed(A)], PH, m, m + 7.4); L.append(fin(b, .35, 2, 30))
    return L


def carry():
    """총열 뒤쪽에 달린 운반 손잡이. 오른쪽 위로 비스듬히 접혀 있다"""
    k = lathe('cr', [(418, 11), (418, 16.4), (419, 17.4), (437, 17.4), (438, 16.4), (438, 11)], PH, seg=40); join(k, bar('cb', [(-7, 14, 1), (7, 14, 1), (6, 27, 5), (-6, 27, 5)], PH, 419, 437)); cut(k, lathe('c', [(400, 13.2), (450, 13.2)], PH, seg=32)); L = [fin(k, .5, 1)]; L.append(weighted(lathe('cp', [(414.6, 0), (414.6, 3.4), (415.2, 4), (440.8, 4), (441.4, 3.4), (441.4, 0)], ST, at=(0, 0, 21), seg=24)))
    L.append(pipe('arm', [(428, -3, 22), (426, -12, 27), (420, -24, 33.4), (408, -30, 36.6), (392, -31, 37)], 4.4, PH, 16)); h = lathe('ch', [(292, 0), (292, 8), (293.6, 10.2), (297, 11.2), (299, 11.2)] + [q for i in range(9) for q in ((301 + 9.4 * i, 11.2), (302 + 9.4 * i, 12.0), (307 + 9.4 * i, 12.0), (308 + 9.4 * i, 11.2))] + [(388, 11.2), (392, 10.0), (394, 7.6), (394, 0)], PO, at=(0, -31, 37), seg=26); L.append(weighted(h)); return L


def bipod():
    """뒤로 접은 양각대"""
    y = lathe('yk', [(227, 9.4), (227, 14.0), (228, 15.0), (243, 15.0), (244, 14.0), (244, 9.4)], PH, at=(0, 0, -25), seg=36); join(y, box('yb', 228.6, 242.4, -27, 27, -44, -34, PH)); cut(y, lathe('c', [(220, 9.2), (250, 9.2)], PH, at=(0, 0, -25), seg=24)); L = [fin(y, .7, 1)]
    for s in (-1, 1):
        q = [(-5.6, -5.2, 1.4), (5.6, -5.2, 1.4), (5.6, 5.2, 1.4), (-5.6, 5.2, 1.4)]; a = bar('leg', q, PH, 232, 352); cut(a, bar('c', [(-3.9, -9), (3.9, -9), (3.9, 3.2), (-3.9, 3.2)], PH, 236, 360)); [cut(a, lathe('c', [(-20, 2.3), (20, 2.3)], PH, at=(-(262 + 26 * i), 0, 0), axis='z', seg=10)) for i in range(3)]; fin(a, .4, 1)
        t = lathe('leg2', [(338, 0), (338, 4.6), (446, 4.6), (446, 0)], ST, seg=24); weighted(t); c = lathe('col', [(346, 4.4), (346, 7.0), (347, 7.8), (359, 7.8), (360, 7.0), (360, 4.4)], PH, seg=24); [cut(c, rot(box('c', 344, 362, 7.2, 9, -.6, .6, PH), 60 * i)) for i in range(6)]; weighted(c)
        f = prism('foot', [(436, 7, 2), (452, 8.4, 3), (459, 3, 3), (459, -6, 2), (452, -10.6, 3), (447, -7, 2), (436, -6, 2)], PH, -8.4, 8.4); cut(f, prism('c', [(449, -3), (470, -3), (470, 3), (449, 3)], PH, -4, 4)); fin(f, .8, 1)
        for o in (a, t, c, f): move(o, 0, s * 25.5, -55.6); L.append(o)
        L.append(weighted(lathe('bp', [(s * 18, 0), (s * 18, 3.4), (s * 32.0, 3.4), (s * 32.8, 2.6), (s * 32.8, 0)], ST, at=(-236, 0, -52), axis='y', seg=24))); L.append(fin(prism('ear', [(229, -36, 2), (243, -36, 2), (243, -58, 5), (229, -58, 5)], PH, min(s * 18.2, s * 19.8), max(s * 18.2, s * 19.8)), .3, 1))
    return L


def forend():
    """아래와 옆에 레일이 있는 앞덮개"""
    P = [(-20.5, 0, 2), (-23.6, -6, 2), (-26.8, -12, 1.5), (-26.8, -36, 1.5), (-20, -46, 3), (-12, -56, 1.5), (12, -56, 1.5), (20, -46, 3), (26.8, -36, 1.5), (26.8, -12, 1.5), (23.6, -6, 2), (20.5, 0, 2)]; o = bar('fe', P, AN, 252, 440, 5); cut(o, bar('c', [(-17.4, 10), (-17.4, -4, 2), (-21, -10, 2), (-21, -34, 4), (-10, -48, 4), (10, -48, 4), (21, -34, 4), (21, -10, 2), (17.4, -4, 2), (17.4, 10)], AN, 240, 460, 4))
    for i in range(6):
        for s in (-1, 1): c = prism('c', [(262 + 29 * i, -4, 3.4), (281 + 29 * i, -4, 3.4), (281 + 29 * i, 4, 3.4), (262 + 29 * i, 4, 3.4)], AN, 0, 30, 3); rot(c, -53 if s > 0 else -127); cut(o, move(c, 0, s * 8, -36 + 0))
    fin(o, .45, 1, 26); L = [o]
    for t in (90, 270): r = picatinny('sr', 258, 18, 36, AN, t, base=3.4); move(r, 0, 0, -24); L.append(fin(r, .28, 1, 30))
    r = picatinny('br', 258, 18, 66, AN, 180, base=4.2); L.append(fin(r, .28, 1, 30)); return L


# ── 몸통 ──
def receiver():
    o = prism('rcv', [(450, 24, 1), (792, 24, 1), (792, -44, 2), (680, -44, 1), (680, -50, 2), (462, -50, 2), (450, -42, 3)], PH, -21, 21); cut(o, box('c', 486, 700, -18.2, 18.2, 8, 40, PH)); cut(o, lathe('c', [(440, 15.7), (476, 15.7)], PH, seg=48)); cut(o, lathe('c', [(440, 9.2), (470, 9.2)], PH, at=(0, 0, -25), seg=40))
    cut(o, prism('c', [(560, -6.6, 2), (742, -6.6, 2), (742, 2.2, 2), (560, 2.2, 2)], PH, -40, -17)); cut(o, prism('c', [(566, -40, 3), (622, -40, 3), (622, -14, 3), (566, -14, 3)], PH, -40, -12)); cut(o, box('c', 520, 584, 10, 40, 6, 21, PH)); cut(o, box('c', 552, 786, -17.4, 17.4, -38.6, 9, PH)); fin(o, .5, 2, 30); L = [o]
    for s in (-1, 1):                                                                              # 옆판에 덧댄 긴 돋을새김과 리벳
        L.append(fin(prism('sp', [(466, 20.4, 2), (780, 20.4, 2), (780, 9.4, 2), (466, 9.4, 2)], PH, min(s * 20.6, s * 22.5), max(s * 20.6, s * 22.5)), .5, 2))
        for m, z in ((470, -8), (470, -36), (486, -44), (540, -44), (648, -44), (672, -30), (760, -14), (778, -14), (778, -34), (500, 15), (720, 15), (760, 15)): L.append(pin(m, z, s * 20, s * (23.7 if z == 15 else 22.1), 3.0))
    L.append(fin(prism('ejf', [(562, -44, 3), (626, -44, 3), (626, -41, 1), (562, -41, 1)], PH, -27, -20.6), .4)); d = prism('ejd', [(624, -42, 2), (632, -42, 2), (632, -12, 2), (624, -12, 2)], PH, -28, -20.6); L.append(fin(d, 1.2, 2))
    t = prism('trn', [(446, 21, 3), (468, 25, 3), (484, 25, 1), (484, -20, 1), (446, -20, 2)], PH, -23.4, 23.4); cut(t, lathe('c', [(430, 15.8), (500, 15.8)], PH, seg=48)); cut(t, box('c', 474, 500, -18, 18, 8, 40, PH)); L.append(fin(t, .8, 2))
    dr = prism('mw', [(500, 0, 3), (586, 0, 3), (586, -40, 4), (500, -40, 4)], PH, 20.6, 24.4); [cut(dr, prism('c', [(508 + 26 * i, -6, 2), (526 + 26 * i, -6, 2), (526 + 26 * i, -34, 2), (508 + 26 * i, -34, 2)], PH, 23.2, 30)) for i in range(3)]; L.append(fin(dr, .5, 2)); L.append(weighted(lathe('mwh', [(498, 0), (498, 2.6), (588, 2.6), (588, 0)], ST, at=(0, 24.2, 1.6), seg=20)))   # 왼쪽 탄창 구멍의 덮개
    L.append(fin(prism('emb', [(604, -8, 3), (756, -8, 3), (756, -20, 3), (604, -20, 3)], PH, 20.4, 22.0), .5, 2))
    lv = prism('blv', [(452, 22, 2), (462, 22, 2), (466, 40, 4), (458, 42, 3)], PH, 17, 25); L.append(fin(lv, 1.0, 2)); L.append(fin(prism('rb', [(782, 22, 2), (796, 22, 2), (796, -42, 3), (782, -42, 3)], PH, -22.6, 22.6), .8, 2)); return L


def tray():
    """왼쪽으로 나온 급탄판"""
    o = bar('tray', [(20, 7.6), (47, 2.6, 2), (47, 4.6, 1), (20, 10.4)], PH, 506, 578); L = [fin(o, .35, 1)]; t = bar('tr', [(-18, 7.0), (18, 7.0), (18, 9.0), (-18, 9.0)], ST, 488, 698); cut(t, box('c', 586, 676, -7.4, 7.4, 0, 20, ST)); L.append(fin(t, .3, 1)); L.append(fin(prism('stop', [(500, 8.6), (512, 8.6), (512, 15.4, 1), (506, 18.4, 2), (500, 14, 1)], ST, -13, 13), .4, 1))
    for y in (-12.6, 9.6): L.append(fin(box('grd', 590, 680, y, y + 3, 8.6, 12.4, ST), .4, 1))
    return L


def rearsight():
    b_ = prism('rs', [(698, 22, 1), (716, 22, 1), (716, 50, 2), (712, 54, 2), (700, 54, 2), (698, 50, 1)], PH, -15, 15); fin(b_, .6, 2); L = [b_]; L.append(weighted(lathe('apr', [(703.4, 3.1), (703.4, 4.1), (703.8, 4.5), (707.2, 4.5), (707.6, 4.1), (707.6, 3.1), (706, 2.6), (705, 2.6), (703.4, 3.1)], PH, at=(0, 0, 68.6), seg=56))); a = bar('ap', [(-8, 52, 1), (8, 52, 1), (8, 55, 2), (3.4, 60, 3), (3.0, 65.4), (-3.0, 65.4), (-3.4, 60, 3), (-8, 55, 2)], PH, 703.8, 707.2); cut(a, lathe('c', [(690, 3.6), (720, 3.6)], PH, at=(0, 0, 68.6), seg=28)); L.append(fin(a, .4, 2))
    for s, m, z, r in ((-1, 706, 40, 8.6), (1, 706, 36, 7.2)):
        k = lathe('kn', [(s * 14.6, r - 1), (s * 16.6, r - 1), (s * 17, r), (s * 22.6, r), (s * 23.2, r - .6), (s * 23.2, 0)], PH, at=(-m, 0, z), axis='y', seg=32)
        for i in range(16): a = 2 * pi * i / 16; cut(k, lathe('c', [(s * 16.2, .7), (s * 30, .7)], PH, at=(-m + (r + .1) * cos(a), 0, z + (r + .1) * sin(a)), axis='y', seg=5))
        L.append(weighted(k))
    return L


def lower():
    """방아쇠 뭉치, 방아쇠울, 권총손잡이"""
    o = prism('th', [(684, -40), (800, -40), (800, -50, 3), (766, -56, 8), (722, -58, 3), (684, -54, 3)], PH, -17.6, 17.6); fin(o, .8, 2); L = [o]
    g = prism('tg', [(678, -50, 2), (688, -50), (686, -80, 9), (694, -89.4, 8), (728, -89.4, 2), (738, -89.4), (738, -93, 1), (690, -93, 12), (680.6, -82, 12)], PH, -7, 7, 8); L.append(fin(g, .8, 2));
    from scipy.interpolate import PchipInterpolator as PC
    zz = [50, 64, 78, 92, 100, 112, 124, 138, 152]; f, r = PC(zz, [726, 726, 727, 729.6, 733.4, 737.4, 741, 745.4, 750]), PC(zz, [763, 765, 770, 775.6, 778.6, 783, 787, 791, 794]); R_ = []
    for t in list(np.linspace(50, 145, 40)) + [147, 149, 150.6, 151.8]:
        sh = max(0, t - 145) / 6.8; k = 1 - .18 * sh ** 2.2; a0, a1 = float(f(t)), float(r(t)); c, h = (a0 + a1) / 2, (a1 - a0) / 2 * k; rib = .55 * max(0, min(1, (t - 66) / 3)) * max(0, min(1, (143 - t) / 3)) * (1 if int((t - 66) / 5.4) % 2 else 0); w = (13.6 + 2.0 * min(1, (t - 50) / 40)) * k
        S_ = fillet([(-w, h, 8.4), (w, h, 8.4), (w * .82, -h, 9.4), (-w * .82, -h, 9.4)], 8.01); R_.append([(-(c + b_), y + (rib * (1 if y > 0 else -1) if abs(y) > 9 else 0), -t + (b_ * -.20 * min(1, max(0, t - 100) / 45))) for y, b_ in S_])
    q = loft('grip', R_, PT)
    weighted(q); L.append(q); L.append(pin(712, -48.6, -10, 21.0, 4.2, ST, 28, .8)); L.append(pin(712, -48.6, 10, -21.0, 4.2, ST, 28, .8)); return L


def trigger():
    P = [(711, -52), (710.4, -60), (708.0, -68), (704.6, -75.4), (699.4, -81.6, 1), (697.0, -80, 1), (700.6, -73.4), (702.8, -66), (702.6, -58), (699, -52)]; return [fin(prism('trig', P, PH, -4.4, 4.4), 1.0, 3, 25)]


def bolt():
    """노리쇠 뭉치와 오른쪽 장전 손잡이"""
    o = prism('bc', [(558, 5.6, 2), (640, 5.6, 2), (640, -11.4, 2), (558, -11.4, 2)], ST, -15.6, 15.6); [cut(o, box('c', 592 + i * 12, 598 + i * 12, -20, -14.6, -8, 3, ST)) for i in range(4)]; fin(o, .8, 2); L = [o]; L.append(weighted(lathe('ph', [(556, 0), (556, 9.6), (557, 10.4), (582, 10.4), (582.4, 8.6), (606, 8.6), (606.4, 10.4), (636, 10.4), (636, 0)], ST, at=(0, 0, -27), seg=40)))
    h = prism('hb', [(560.6, -5.6, 1.6), (584, -5.6, 1.6), (584, 1.2, 1.6), (560.6, 1.2, 1.6)], PH, -27, -15); L.append(fin(h, .6, 2)); k = loft('hk', [[(-(572 + rm * cos(a)), y, -2 + rz * sin(a)) for a in [2 * pi * i / 28 for i in range(28)]] for y, rm, rz in ((-25, 5.4, 4.6), (-29, 5.6, 5.0), (-33, 7.4, 6.6), (-44, 8.6, 7.6), (-52, 8.4, 7.4), (-55, 6.6, 5.8), (-56, 3.8, 3.2))], PO); L.append(weighted(k)); return L


def cover():
    """급탄 덮개. 앞쪽 경첩(m 478, z 25)을 축으로 뒤끝이 위로 열린다"""
    S_ = [(-25, 20, .8), (-25, 33, 6), (-17, 40.4, 3), (17, 40.4, 3), (25, 33, 6), (25, 20, .8), (23, 20), (23, 32, 4), (16, 38, 2), (-16, 38, 2), (-23, 32, 4), (-23, 20)]; o = bar('cv', S_, PH, 480, 696, 6); cut(o, prism('c', [(470, 34), (484, 34, 6), (500, 42), (500, 60), (470, 60)], PH, -40, 40)); cut(o, box('c', 516, 580, 22.6, 40, 10, 29, PH)); fin(o, .5, 2, 28); L = [o]
    L.append(fin(prism('cf', [(480, 21.6, 1), (486, 21.6, 1), (500, 39, 2), (497, 39.6, 1), (482, 34, 4)], PH, -22.8, 22.8), .3)); L.append(fin(bar('cbk', [(-22.8, 21, 1), (22.8, 21, 1), (22.8, 32, 4), (16, 38, 2), (-16, 38, 2), (-22.8, 32, 4)], PH, 690, 695.6), .3)); L.append(weighted(lathe('hg', [(-20.4, 0), (-20.4, 4.4), (-19.8, 5), (19.8, 5), (20.4, 4.4), (20.4, 0)], PH, at=(-478, 0, 25), axis='y', seg=32)))
    r = picatinny('crail', 508, 18, ZT, AN, base=4.4); L.append(fin(r, .3, 1, 30))
    for s in (-1, 1): L.append(fin(prism('rib', [(520, 36.6, .6), (676, 36.6, .6), (676, 39.2, .6), (520, 39.2, .6)], PH, min(s * 18, s * 22), max(s * 18, s * 22)), .5, 2)); L.append(fin(prism('lt', [(676, 20, 2), (692, 20, 2), (692, 31, 3), (684, 34, 3), (676, 31, 3)], PH, min(s * 24.4, s * 29), max(s * 24.4, s * 29)), .8, 2))
    L.append(fin(box('fp', 512, 584, -20, 20, 27.4, 37.6, ST), .8, 1)); L.append(fin(bar('fl', [(-3, 24.6, 1), (5, 24.6, 1), (5, 30), (-3, 30)], ST, 530, 676), .4, 1)); L.append(weighted(lathe('fv', [(23.6, 0), (23.6, 7), (24.4, 7.8), (38, 7.8), (38, 0)], ST, at=(-664, 1, 0), axis='z', seg=32)))   # 뒤집으면 보이는 밀대
    for m in (530, 556):
        for y in (-12, 8): L.append(fin(prism('pawl', [(m, 28), (m + 14, 28), (m + 13, 22.4, 1), (m + 6, 21.4, 1)], ST, y - 4, y + 4), .4, 1))
    return L


BELT = [(5, 15.2), (17, 15.6), (28.8, 14.4), (39.6, 9.4), (47.4, .6), (51.4, -10.6), (52.0, -22.4), (50.6, -34.2), (47.4, -45.6), (43, -56.6)]
def link(y, z, t):
    """탄 하나를 무는 고리와 옆 탄으로 건너가는 혀"""
    A = [radians(a) for a in np.linspace(-150, 150, 17)]; P = [(5.75 * cos(a), 5.75 * sin(a)) for a in A] + [(5.15 * cos(a), 5.15 * sin(a)) for a in reversed(A)]; o = bar('lk', P, 'phos', -14.5, 1.5); smooth(o, 40); c = bar('lk2', [(4.6, -5.4), (11.9, -5.6), (12.2, -5.0), (4.8, -4.7)], 'phos', -10, -2.5); smooth(c); L = [o, c]
    for q in L: q.data.transform(Matrix.Translation((-(520 + 28), y, z)) @ Matrix.Rotation(radians(t), 4, 'X'))
    return L


def belt():
    L = []
    for i, (y, z) in enumerate(BELT):
        a = lathe('case', [(576, 0), (576, 4.6), (575.6, 4.8), (574.8, 4.8), (574.4, 4.1), (573, 4.2), (572.4, 4.75), (539.6, 4.5), (536, 3.2), (531.4, 3.18), (531.4, 0)], 'brass', at=(0, y, z), seg=20); b_ = lathe('bul', [(518.6, 0), (518.8, .5), (522, 1.5), (526, 2.35), (531.6, 2.84), (531.6, 0)], 'copper', at=(0, y, z), seg=16); L += [weighted(a), weighted(b_)]; n = BELT[min(i + 1, 9)]; p = BELT[max(i - 1, 0)]; t = math.degrees(math.atan2(n[1] - p[1], n[0] - p[0])); L += link(y, z, t)
    return L


def rounds():
    P = [(0, 0), (0, 4.7), (.6, 4.8), (1.2, 4.8), (1.6, 4.1), (3.0, 4.2), (3.6, 4.75), (36.5, 4.5), (40.0, 3.2), (44.6, 3.18)]; c = lathe('case', P + [(44.6, 2.9), (38, 2.9)], 'brass', seg=32); c.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); return [weighted(c)]


# ── 개머리판 ──
def fixed():
    """플라스틱 고정형. 뒤끝에 고무판과 접히는 어깨 받침"""
    from scipy.interpolate import PchipInterpolator as PC
    top = PC([794, 806, 830, 870, 1000, 1034], [18.6, 19.6, 20.6, 21.4, 21.8, 22.0]); bot = PC([794, 806, 840, 880, 930, 975, 1008, 1020, 1034], [-41, -42.0, -47, -56, -72, -91, -106.4, -109.4, -110.6]); R_ = []
    for m in [794, 796] + list(np.linspace(806, 1026, 17)) + [1035]: u = float(np.clip((m - 800) / 150, 0, 1)); w = 17.2 + 3.6 * u * u * (3 - 2 * u) - (.8 if m < 795 else 0); r = 6 + 4 * u; R_.append([(-m, y, z) for y, z in fillet([(-w, float(top(m)), r), (w, float(top(m)), r), (w, float(bot(m)), 7), (-w, float(bot(m)), 7)], 7.01)])
    o = loft('stk', R_, PT)
    for s in (-1, 1):                                                                              # 옆면의 얕은 홈
        c = prism('c', [(884, -4, 8), (1012, -4, 8), (1012, -84, 10), (984, -77, 24), (930, -53, 40), (884, -37, 8)], PT, min(s * 18.7, s * 40), max(s * 18.7, s * 40), 6); cut(o, c); cut(o, box('c', 806, 870, min(s * 16.6, s * 30), max(s * 16.6, s * 30), 6.0, 8.0, PT)); cut(o, box('c', 806, 870, min(s * 16.6, s * 30), max(s * 16.6, s * 30), -.6, 1.4, PT)); cut(o, box('c', 806, 870, min(s * 16.6, s * 30), max(s * 16.6, s * 30), -7.2, -5.2, PT))
    cut(o, prism('c', [(972, -60.6, 3.6), (1004, -72.2, 3.6), (1004, -80.4, 3.6), (972, -68.4, 3.6)], PT, -50, 50, 6)); L = [soft(o, .5, 1, 40)]
    pd = bar('bp', [(-21, 22.6, 9.6), (21, 22.6, 9.6), (21, -111.4, 8.4), (-21, -111.4, 8.4)], RU, 1035.4, 1044); cut(pd, prism('c', [(1041, 40), (1041, -120), (1070, -120), (1070, 40)], RU, -60, 60)); [cut(pd, box('c', 1039.8, 1050, -40, 40, -100 + 10 * i, -97.6 + 10 * i, RU)) for i in range(9)]; L.append(fin(pd, .9, 2, 40))
    L.append(fin(bar('sr', [(-15, 25.4, 3), (15, 25.4, 3), (15, -4, 4), (-15, -4, 4)], PH, 1040.4, 1043.4), .6, 2)); L.append(weighted(lathe('srh', [(-16, 0), (-16, 2.6), (-15.4, 3.2), (15.4, 3.2), (16, 2.6), (16, 0)], PH, at=(-1040.6, 0, 24.0), axis='y', seg=24))); L.append(fin(bar('fer', [(-19.4, 21.2, 5), (19.4, 21.2, 5), (19.4, -43.4, 5), (-19.4, -43.4, 5)], PH, 794.6, 801), .5, 2))
    for s in (-1, 1): L.append(pin(812, -28, s * 15, s * 18.6, 4.2, ST, 28, .7))
    return L


def para():
    """밀어 넣는 금속형: 위아래 두 막대와 세로 어깨판"""
    b_ = bar('pb', [(-19.4, 20.6, 6), (19.4, 20.6, 6), (19.4, -43.4, 6), (-19.4, -43.4, 6)], PH, 794.6, 806, 7); L = [fin(b_, .9, 3)]; h = lathe('hub', [(804, 0), (804, 17.4), (818, 17.4), (819.4, 16.4), (820, 15), (826, 14.4), (827, 13.4), (827, 0)], PH, at=(0, 0, -11.5), seg=48)
    for i in range(16): a = 2 * pi * i / 16; cut(h, lathe('c', [(819.0, 1.0), (830, 1.0)], PH, at=(0, 14.7 * cos(a), -11.5 + 14.7 * sin(a)), seg=6))
    L.append(weighted(h))
    for z in (9.0, -32.0):
        r = lathe('rod', [(798, 0), (798, 5.4), (1001, 5.4), (1001, 0)], ST, at=(0, 0, z), seg=32)
        if z < 0: [cut(r, box('c', 846 + 30 * i, 852 + 30 * i, -10, 10, z - 9, z - 4.0, ST)) for i in range(5)]
        L.append(fin(r, .4, 2)); L.append(fin(lathe('sl', [(804, 5), (804, 8.8), (816, 8.8), (816, 5)], PH, at=(0, 0, z), seg=36), .5, 2)); L.append(fin(lathe('sl2', [(987, 5), (987, 8.0), (1002, 8.0), (1002, 5)], PH, at=(0, 0, z), seg=36), .5, 2))
    w = prism('web', [(988, 9, 1), (1002, 9), (1002, -32), (988, -32, 1), (993, -26, 5), (993, 3, 5)], PH, -3, 3); L.append(fin(w, .5, 2)); y = [(998.0, 24.4, 2), (1003.4, 25, 2), (1005.6, 4, 40), (1005.4, -50, 80), (1008.6, -100, 3), (1003.6, -102, 2), (1000.6, -52, 80), (1001, 4, 40)]; p = prism('bpl', y, PH, -19, 19, 8); cut(p, box('c', 980, 1020, -7, 7, -84, -48, PH)); L.append(fin(p, .9, 3, 28)); q = prism('pad', [(1003.2, 22, 1), (1006.4, 22, 1.5), (1008.6, 4, 40), (1008.4, -42, 60), (1005.2, -42, 1), (1005.4, 4, 40)], RU, -17.6, 17.6, 8); [cut(q, box('c', 1007.0, 1030, -40, 40, -38 + 7 * i, -36.2 + 7 * i, RU)) for i in range(9)]; L.append(fin(q, .6, 1)); lk = prism('lk', [(806, -40, 1), (832, -40, 2), (836, -46, 2), (832, -51, 2), (806, -49, 2)], PH, -6, 6); L.append(fin(lk, .8, 2)); return L


# ── 탄통 ──
BX = (507, 591)                                                                                    # 탄통의 앞뒤
def box200():
    """플라스틱 200발 상자: 뚜껑 띠, 세로 골, 걸쇠, 위쪽 걸이"""
    m0, m1 = BX; K = 'od'; o = bar('bx', [(-37, -72, 2), (65, -72, 2), (66.4, -160, 14), (54, -178, 10), (-26, -178, 10), (-38.4, -160, 14)], K, m0, m1, 7)
    for s in (-1, 1):                                                       # 앞뒤 면의 세로 골
        for i in range(7): y = -26 + 13.4 * i; cut(o, box('c', (m0 - 5 if s < 0 else m1 - 1.6), (m0 + 1.6 if s < 0 else m1 + 5), y, y + 6.4, -163, -84, K))
    for i in range(4): cut(o, prism('c', [(m0 + 11 + 17 * i, -84, 1.5), (m0 + 22 + 17 * i, -84, 1.5), (m0 + 22 + 17 * i, -150, 1.5), (m0 + 11 + 17 * i, -150, 1.5)], K, 64.0, 80, 3))
    for i in range(4): cut(o, prism('c', [(m0 + 11 + 17 * i, -84, 1.5), (m0 + 22 + 17 * i, -84, 1.5), (m0 + 22 + 17 * i, -150, 1.5), (m0 + 11 + 17 * i, -150, 1.5)], K, -80, -36.2, 3))
    fin(o, .8, 1, 30); L = [o]; l = bar('lid', [(-39, -54, 3), (30, -54, 2), (36, -50, 2), (62, -50, 4), (67, -56, 4), (67, -73.4, 1.5), (-39, -73.4, 1.5)], K, m0 - 1.6, m1 + 1.6, 6); cut(l, box('c', 514, 582, 36, 57, -60, -40, K)); L.append(fin(l, .9, 3))
    for m in (m0 + 14, m1 - 14): L.append(fin(prism('clip', [(m - 7, -61, 2), (m + 7, -61, 2), (m + 7, -86, 3), (m - 7, -86, 3)], K, 66, 69.4), .8, 2)); L.append(fin(prism('clip', [(m - 7, -61, 2), (m + 7, -61, 2), (m + 7, -86, 3), (m - 7, -86, 3)], K, -42.0, -38), .8, 2))
    L += hanger(); return L


def hanger():
    """몸통 밑의 걸이에 물리는 윗부분"""
    L = [fin(bar('hang', [(-15, -44, 1), (15, -44, 1), (15, -49, 1), (19, -55, 1), (-19, -55, 1), (-15, -49, 1)], PO, 520, 578), .5, 2)]; L.append(fin(prism('rel', [(589, -52, 1), (600, -52, 2), (603, -66, 3), (598, -76, 2), (595, -76, 1), (596, -64, 2), (589, -60, 1)], PO, -9, 9), .7, 2)); return L


def pouch100():
    """천으로 된 100발 주머니. 윗부분만 딱딱한 틀"""
    K = 'tantex'; R_ = []; m0, m1 = BX; cm, cy = (m0 + m1) / 2, 14.; N_ = 60
    from mathutils import noise
    for i in range(26):
        t = i / 25; z = -58 - 92 * (1 - (1 - t) ** 1.25); q = 1 - .30 * max(0, (t - .55) / .45) ** 2.4; bu = sin(pi * min(1, t * 1.02)) ** .8; a, b_ = (38.6 + 3.4 * bu) * q, (47.4 + 4.2 * bu) * q; Q = fillet([(-a, -b_, 17), (a, -b_, 17), (a, b_, 17), (-a, b_, 17)], 10.01); Q = [Vector((*p, 0)) for p in Q]; S_ = [0.]
        for k in range(len(Q)): S_.append(S_[-1] + (Q[(k + 1) % len(Q)] - Q[k]).length)
        R = []
        for k in range(N_):
            d = S_[-1] * k / N_; j = max(0, int(np.searchsorted(S_, d, 'right')) - 1); v = Q[j].lerp(Q[(j + 1) % len(Q)], (d - S_[j]) / max(1e-6, S_[j + 1] - S_[j])); n = v.normalized(); w = 2 * pi * k / N_; f = 2.6 * noise.noise(Vector((cos(w) * 1.5, sin(w) * 1.5, z * .030 + 3))) + 1.5 * noise.noise(Vector((cos(w) * 3.4, sin(w) * 3.4, z * .075))) * (.3 + t); R.append((-(cm + v.x + n.x * f * min(1, 4 * t)), cy + v.y + n.y * f * min(1, 4 * t), z + 1.6 * noise.noise(Vector((cos(w) * 1.2, sin(w) * 1.2, 9))) * t))
        R_.append(R)
    c_ = Vector((-cm, cy, R_[-1][0][2] - 3)); [R_.append([tuple(Vector(p).lerp(c_, u) - Vector((0, 0, 1.4 * u))) for p in R_[25]]) for u in (.12, .3, .6, .9)]; o = loft('pch', R_, K); smooth(o, 60); L = [o]
    for z in (-84, -139): k = min(range(26), key=lambda i: abs(R_[i][0][2] - z)); L.append(pipe('pipg', [(-x, cy + (y - cy) * 1.006, zz) for x, y, zz in R_[k][::4]] + [(-R_[k][0][0], cy + (R_[k][0][1] - cy) * 1.006, R_[k][0][2])], 1.0, K, 6, 2))
    L.append(fin(bar('rim', [(-35.5, -52, 3), (63, -52, 3), (64.4, -67, 2), (-37, -67, 2)], PO, m0 + .6, m1 - .6, 6), .8, 2)); cut(L[-1], box('c', 514, 582, 36, 57, -57, -40, PO))
    for s, y0 in ((1, 64.6), (-1, -36.6)):                                                          # 옆면의 띠와 똑딱단추
        w = min(y0, y0 + s * 2.4), max(y0, y0 + s * 2.4)
        for m in (m0 + 20, m1 - 20): L.append(fin(prism('web', [(m - 7, -60, 1), (m + 7, -60, 1), (m + 7, -116, 2), (m - 7, -116, 2)], K, w[0] + (s * .4), w[1] + s * 1.6), .8, 2)); L.append(weighted(lathe('snap', [(y0, 0), (y0, 5.4), (y0 + s * 5.0, 5.4), (y0 + s * 5.8, 4.2), (y0 + s * 5.8, 2.6), (y0 + s * 5.2, 2.2), (y0 + s * 5.2, 0)], PH, at=(-m, 0, -104), axis='y', seg=28)))
    L += hanger(); return L


def build():
    G = {}; G['body'] = dict(main=receiver() + tray() + rearsight() + lower(), bolt=bolt(), cover=(cover(), (-478, 0, 25)), trigger=(trigger(), (-706, 0, -50)), rounds=rounds(), belt=belt())
    G['front/std'] = dict(main=barrel(42) + gasblock() + shield() + carry() + bipod() + forend()); G['front/short'] = dict(main=barrel(150) + gasblock() + shield() + carry() + bipod() + forend()); G['stock/fixed'] = dict(main=fixed()); G['stock/para'] = dict(main=para()); G['mag/200'] = dict(main=box200()); G['mag/100'] = dict(main=pouch100()); return G
