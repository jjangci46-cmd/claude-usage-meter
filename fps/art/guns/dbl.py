"""수평 쌍열 산탄총, 공이치기가 밖에 있다 (게임용 겉모습만). 공개 사진(스미스소니언, CC0)에서 잰 비율. m 은 긴 총열 끝에서 뒤로 잰 mm, 두 총열의 가운데가 z=0
이 총에만 쓰는 재질(쓰던 청회색 쇠, 격자를 새긴 나무)이 있어 굽기는 이 파일로 한다: python guns/dbl.py bake base 4096 (다른 명령은 pipe.py 와 같다. uv 다음에 mend 를 한 번, 묶을 때는 결이 뭉개지지 않게 Q=91)"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from kit import *
from m870 import fin, moved, ahead, spl, slab, copy, puff, settle, lump, RX, RY, TR, rounds as shell_
NAME = '쌍열 산탄총'; DEFAULT = dict(front='std', stock='wood'); BL, ST, SP, WD, BR = 'blued.old', 'steel.old', 'steel', 'wooddark.ck', 'brass'
MB, YB, HZ, SIGHT = 729., 11.2, (667., -25.0), 16.4; MUZ = dict(std=0., short=300.); HAM = (764., -14.0); YH = 25.6           # 총열 뒷면, 총열 사이 절반, 꺾이는 축, 눈높이, 공이치기 축
SOCKETS = {'irons': (MB, 0, SIGHT), 'eject': (MB + 3, 0, 6), 'hinge': (HZ[0], 0, HZ[1]), 'breech': (MB, 0, 0), 'trigger': (776.6, 0, -59), 'butt': (1151, 0, -112), 'grip': (826, 0, -38), 'gripend': (878, 0, -57)}
for _s in ('wood', 'grip'): SOCKETS[f'stock/{_s}:grip'] = SOCKETS['grip']; SOCKETS[f'stock/{_s}:gripend'] = SOCKETS['gripend']
for _k in MUZ: SOCKETS[f'front/{_k}:muzzle'] = (MUZ[_k], 0, 0); SOCKETS[f'front/{_k}:hold'] = (566, 0, -30.8)
I_ = lambda x, *P: float(np.interp(x, *zip(*P))); yb = lambda m: 10.7 + (YB - 10.7) * m / MB


def curve(P):
    from scipy.interpolate import PchipInterpolator as PC
    a = np.array(P, float); f = PC(a[:, 0], a[:, 1]); return lambda x: f(np.clip(x, a[0, 0], a[-1, 0]))
def sheer(o, f):
    """점마다 (m, y, z) 를 받아 새 (m, y, z) 로 옮긴다"""
    for v in o.data.vertices: m, y, z = f(-v.co.x, v.co.y, v.co.z); v.co = (-m, y, z)
    return o
def plain(o, ang=55):
    """puff 로 만든 뒤 휜 덩어리: 적어 둔 법선을 버리고 새로 고른다"""
    if 'an' in o.data.attributes: o.data.attributes.remove(o.data.attributes['an'])
    return smooth(o, ang)


def strap(n, P, m, w, t, e=2.6, K=20, caps=True):
    """(m, z) 길을 따라가는 납작한 띠. w 는 반폭, t 는 반두께 (수나 길 위의 비율 함수)"""
    A = np.array(P, float); d = np.gradient(A, axis=0); d /= np.hypot(*d.T)[:, None]; s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(A, axis=0).T))]); s /= s[-1]; fw = w if callable(w) else lambda u: w; ft = t if callable(t) else lambda u: t; R = []
    for (a, b), (dm, dz), u in zip(A, d, s):
        r = []
        for k in range(K): q = 2 * pi * (k + .5) / K; y = fw(u) * np.sign(cos(q)) * abs(cos(q)) ** (2 / e); h = ft(u) * np.sign(sin(q)) * abs(sin(q)) ** (2 / e); r.append((-(a - dz * h), y, b + dm * h))
        R.append(r)
    return loft(n, R, m, caps)


# ------------------------------------------------------------------ 총열
def tube(m0, seg=80):
    f = curve([(0, 10.55), (180, 10.55), (400, 10.8), (520, 11.5), (640, 12.7), (700, 13.35), (MB, 13.5)]); M_ = [m for m in (60, 180, 300, 400, 460, 520, 580, 640, 680, 712) if m > m0 + 30]; P = [(m0, f(m0) - .7), (m0 + .7, f(m0))] + [(m, f(m)) for m in M_] + [(MB - 9, 13.45), (MB - 8.4, 13.75), (MB - .5, 13.75), (MB, 13.3)]; T = []
    for e in (-1, 1): T.append(sheer(lathe('br', P, BL, seg=seg), lambda m, y, z, e=e: (m, y + e * yb(m), z)))
    o = join(*T)
    for e in (-1, 1):
        cut(o, sheer(lathe('c', [(m0 - 5, 9.0), (m0 + 70, 9.0), (m0 + 90, 7.0), (m0 + 90, 0)], BL, seg=48), lambda m, y, z: (m, y + e * yb(m), z)))
        cut(o, moved(lathe('c', [(MB + 5, 11.12), (MB - 1.9, 11.12), (MB - 1.9, 10.3), (MB - 72, 10.1), (MB - 76, 9), (MB - 130, 9), (MB - 130, 0)], BL, seg=48), TR(0, e * YB, 0)))
    return fin(o, .35, 2, 32)


def rib(m0):
    """총열 사이 윗띠와 아랫띠, 구슬 가늠쇠"""
    zt = lambda m: 12.1 + 2.1 * m / MB; w = lambda m: 2.7 + 1.5 * m / MB; f = curve([(0, 10.55), (180, 10.55), (400, 10.8), (520, 11.5), (640, 12.7), (700, 13.35), (MB, 13.5)]); R = []
    for m in [m0 + .5] + [m for m in range(60, 720, 60) if m > m0 + 20] + [MB - .3]:
        a, z = w(m), zt(m); b = a + 1.3; q = float(np.sqrt(f(m) ** 2 - (yb(m) - b) ** 2)) - .15; H = [(0, z - .35), (a * .6, z - .28), (a, z), (a + .05, z - .9), (a + .35, (z + q) / 2 - .3), (b, q), (b - .4, 1.0)]; R.append([(-m, y, h) for y, h in H] + [(-m, -y, h) for y, h in H[:0:-1]])
    t = fin(loft('rib', R, BL), .16, 1, 40); R = []
    for m in (m0 + .5, 180, 330, 470, 480) if m0 < 100 else (m0 + .5, 400, 470, 480): r = float(f(m)); R.append([(-m, y, h) for y, h in ((-3.6, -r + 1.2), (-2.4, -r + .5), (2.4, -r + .5), (3.6, -r + 1.2), (1.6, -3), (-1.6, -3))])
    L = [t, fin(loft('rib2', R, BL), .3, 2)]; z = zt(m0 + 9); L.append(fin(loft('ramp', [[(-m, a, h) for a, h in ((-2.5, z - .6), (-1.5, h_), (1.5, h_), (2.5, z - .6))] for m, h_ in ((m0 + 3, z + .6), (m0 + 6, z + 2.0), (m0 + 11, z + 2.1), (m0 + 24, z - .1))], BL), .3, 2)); L.append(weighted(lathe('post', [(z + 1.5, 0), (z + 1.5, 1.35), (z + 2.5, 1.35), (z + 2.8, .95), (SIGHT, .95), (SIGHT, 0)], BR, at=(-(m0 + 9), 0, 0), axis='z', seg=24)))
    L.append(weighted(lathe('bead', [(-1.75 * cos(a), 1.75 * sin(a)) for a in [k * pi / 14 for k in range(15)]], BR, at=(-(m0 + 9), 0, SIGHT), seg=28))); return L


def ring_(m, z, R=4.6, r=.85, mt=SP, y=0):
    """멜빵 고리와 그 꼭지"""
    o = lathe('ring', [(r * cos(a), R + r * sin(a)) for a in [2 * pi * k / 12 for k in range(13)]], mt, at=(-m, y, z - R - 1.6), axis='y', seg=36); s = lathe('stud', [(z + 3, 0), (z + 3, 3.0), (z + .6, 3.0), (z, 2.3), (z - 1.6, 2.1), (z - 3.6, 1.4), (z - 4, 0)], mt, at=(-m, y, 0), axis='z', seg=24); return [weighted(o), weighted(s)]


FZ = curve([(463, -12.6), (472, -12.2), (482, -11.7), (500, -10.8), (530, -10.4), (600, -10.6), (640, -11.4), (653, -12.4)]); FB = curve([(463, -13.7), (466, -16.4), (472, -19.2), (482, -22.4), (500, -25.6), (530, -28.6), (560, -30.6), (600, -33.8), (640, -36.4), (653, -37.2)]); FW = curve([(463, 3.0), (466, 7.6), (472, 11.8), (482, 15.4), (500, 18.2), (530, 19.8), (560, 20.4), (600, 21.0), (640, 21.5), (653, 21.7)])
def fore(m0, m1, mt, N, K=30):
    """총열을 밑에서 받치는 나무"""
    R = []; s = [m0 + (m1 - m0) * (i / (N - 1)) ** (1.35 if m0 < 470 else 1) for i in range(N)]
    for m in s:
        w, zt, zb = float(FW(m)), float(FZ(m)), float(FB(m)); h = zt - zb; r = [(w - .5, zt), (w, zt - min(.6, h * .3))]; e = 2.35
        for k in range(1, K): q = -pi * k / K; r.append((w * np.sign(cos(q)) * abs(cos(q)) ** (2 / e), zt - min(.6, h * .3) - (h - min(.6, h * .3)) * abs(sin(q)) ** (2 / e)))
        R.append([(-m, y, z) for y, z in r + [(-w, zt - min(.6, h * .3)), (-w + .5, zt)]])
    return weighted(loft('fore', R, mt))


def front(m0):
    L = [tube(m0)] + rib(m0) + [fore(463, 650.6, WD, 40), fore(650.7, 653.15, ST, 3)]
    for e in (-1, 1):                                                                              # 나무를 문 타원 쇠
        P = [(573 + 12.6 * cos(a), -21.6 + 5.3 * sin(a)) for a in [2 * pi * k / 40 for k in range(40)]]; o = prism('esc', P, ST, *sorted((e * 16, e * 20.75))); cut(o, box('c', 565.5, 580.5, *sorted((e * 20.1, e * 24)), -22.1, -21.1, ST)); L.append(fin(o, .5, 3, 40))
    lk = prism('lump', [(673, -10), (673, -13, 1), (676, -20, 4), (681, -26.6, 3), (722, -26.6, 2), (724, -16, 1), (724, -10)], SP, -5.2, 5.2); cut(lk, box('c', 708, 716, -9, 9, -30, -22, SP)); L.append(fin(lk, .5, 2)); L.append(weighted(lathe('ext', [(MB - 3, 0), (MB - 3, 3.0), (MB + .05, 3.0), (MB + .05, 0)], SP, at=(0, 0, -9.6), seg=24)))
    return L + (ring_(246, -9.6) if m0 < 200 else ring_(420, -9.9))


def shells(e): return [moved(o, TR(MB - .1, e * YB, 0)) for o in shell_()]


# ------------------------------------------------------------------ 몸통
TOPW = curve([(757, 1.5), (775, .9), (790, -1.6), (800, -5.0), (812, -11.4), (825, -17.6), (850, -26.2), (870, -33.6), (884, -39.2)]); BOTW = curve([(738, -39.4), (760, -41.5), (780, -44.1), (800, -48), (815, -52.2), (830, -57.2), (850, -64.8), (875, -75), (900, -85.7), (940, -102.6), (970, -115), (1000, -126.5), (1050, -146.5), (1100, -164.5), (1148, -180)])
WW = curve([(738, 21.7), (770, 21.5), (800, 20.0), (825, 18.2), (850, 17.0), (880, 16.8), (910, 17.4), (950, 19.0), (1000, 21.0), (1080, 22.4), (1150, 22.6)])


def action():
    """납작한 받침, 총열 뒷면을 막는 둥근 볼 둘, 꼬리쇠"""
    b = bar('bar', [(-21.6, -13.5, 1.0), (-21.9, -25, 9), (-13, -37.0, 11), (13, -37.0, 11), (21.9, -25, 9), (21.6, -13.5, 1.0)], ST, 653.3, 738.6, 8); sheer(b, lambda m, y, z: (m, y, -13.5 + (z + 13.5) * (1 + .10 * (m - 653) / 85))); up = bar('up', [(-13, -30, 2), (-13, -18.2), (-21.2, -18.2), (-21.2, -13.6, 2.5), (-14, -12.6, 2), (-14, -2, 5), (14, -2, 5), (14, -12.6, 2), (21.2, -13.6, 2.5), (21.2, -18.2), (13, -18.2), (13, -30, 2)], ST, MB + .15, 748); join(b, up)
    for e in (-1, 1): join(b, moved(lathe('ball', [(MB + .15, 0), (MB + .15, 13.2), (MB + .5, 13.65), (MB + 2.4, 13.6), (MB + 4.8, 12.9), (MB + 6.8, 11.5), (MB + 8.4, 9.3), (MB + 9.4, 6.6), (MB + 10.4, 4.6), (MB + 15, 3.4), (MB + 15, 0)], ST, seg=64), TR(0, e * YB, 0)))
    join(b, fin(prism('mid', [(MB + .15, -16), (MB + .15, 14.35, 1.2), (MB + 6, 13.9, 5), (MB + 13, 8.4, 9), (MB + 21, 3.6, 12), (764, 1.75), (771, 1.4), (771, -16)], ST, -6.9, 6.9, 8), 1.3, 3, 40))
    cut(b, prism('c', [(664, -10), (664, -20, 2), (676, -29.4, 3), (728, -29.4, 1), (728, -10)], ST, -5.7, 5.7)); cut(b, prism('c', [(684.6, -18.6, 4.4), (746, -18.6, 1), (746, -29.4, 1), (684.6, -29.4, 4.4)], ST, -26, -18.4, 8))                       # 가운데 홈, 오른쪽 여는 손잡이 자리
    fin(b, .5, 2, 30); L = [b]
    for e in (-1, 1):                                                                              # 볼 뒤로 솟은 날, 공이, 꺾이는 축의 나사
        P = [(726, -13.9), *spl((734, -12.4), (739.4, -8.4), (744.4, -1.8), (748.6, 5.4)), (750.2, 7.0, .5), (751.2, 5.2, .5), *spl((749.4, -2.0), (746.6, -8.6), (742, -14.4)), (738.4, -17.8), (728, -17.8), (726, -14.4)]; o = prism('crest', P, ST, *sorted((e * 11, e * 21.5))); sheer(o, lambda m, y, z: (m, y * (1 - .16 * max(0, min(1, (z + 12) / 16))), z)); L.append(fin(o, .55, 2, 34))
        p = lathe('pin', [(0, 0), (0, 3.4), (4.2, 3.4), (4.9, 2.7), (4.9, 1.9), (9.2, 1.9), (9.6, 1.5), (9.6, 0)], SP, axis='x', seg=24); L.append(weighted(moved(p, TR(736.2, e * 14.2, 2.8) @ RY(40)))); d = lathe('hs', [(0, 0), (0, 6.9), (1.8, 6.9), (2.3, 6.4), (2.3, 0)], ST, axis='y', seg=44); cut(d, box('c', -9, 9, 1.5, 9, -.55, .55, ST)); d.data.transform(TR(HZ[0], e * 20.0, HZ[1]) @ (Matrix.Rotation(pi, 4, 'Z') if e < 0 else Matrix.Identity(4)) @ RY(4)); L.append(fin(d, .25, 2))
    M_ = np.linspace(762, 817, 14); L.append(weighted(strap('tang', [(m, float(TOPW(m)) - .5) for m in M_], ST, lambda u: 6.6 - 1.6 * u - 2.6 * max(0, u - .85) / .15, 1.1, 4.0))); s = lathe('ts', [(0, 0), (0, 3.1), (.7, 3.1), (1.1, 2.6), (1.1, 0)], SP, axis='z', seg=24); cut(s, box('c', -9, 9, -.4, .4, .6, 9, SP)); L.append(fin(moved(s, TR(804, 0, float(TOPW(804)) - .3) @ RY(-27)), .15, 1))
    return L


LOCK = [(740.6, -14.6, 1), (744, -20.4), *spl((748, -23.6), (756, -28.2), (768, -32.0), (788, -36.4), (810, -40.8), (830, -44.7), (841, -46.7), (847.0, -46.8), (851.6, -44.6), (853.2, -40.8), (851, -37.2), (845.6, -34.8), (838, -32.2), (830, -29.4), (812, -22.0), (796, -14.4), (782, -7.4), (772, -3.6), (763, -2.6), (756, -4.4)), (748, -9.4)]
def plate(o, e):
    """나무의 휜 옆면을 따라 휘는 납작한 판"""
    b = bmesh.new(); b.from_mesh(o.data)
    for m in np.arange(746.3, 852, 5.37): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], dist=1e-4, plane_co=(-m, 0, 0), plane_no=(1, 0, 0))
    b.to_mesh(o.data); b.free(); sheer(o, lambda m, y, z: (m, e * (float(WW(m)) + (.4 if abs(y) > 20 else -5)), z)); q = o.modifiers.new('v', 'BEVEL'); q.width = .5; q.segments = 2; q.limit_method = 'ANGLE'; q.angle_limit = radians(40); apply(o); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=4e-3); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=4e-3); b.to_mesh(o.data); b.free(); return weighted(o)
def locks():
    L = []
    for e in (-1, 1):
        L.append(plate(prism('lock', LOCK, ST, *sorted((e * 14, e * 24)), 5), e))
        for m, z, r in ((778, -23.6, 1.35), (781.6, -20.4, 1.0), (777.6, -30.6, 1.35), (829, -37.4, 1.35)): p = lathe('lp', [(0, 0), (0, r), (1.0, r), (1.0 + r * .45, r * .72), (1.0 + r * .62, 0)], SP, axis='y', seg=18); p.data.transform(TR(m, e * (float(WW(m)) - .25), z) @ (Matrix.Rotation(pi, 4, 'Z') if e < 0 else Matrix.Identity(4))); L.append(weighted(p))
    return L


def hammer(e):
    """백조 목처럼 휜 공이치기. 머리는 안쪽으로 굽어 공이를 덮는다. 쏜 뒤의 자세로 만든다"""
    P = [(738.3, 12.0, .5), (742.8, 6.0, .5), *spl((745.4, 8.6), (748.2, 9.6), (750.8, 8.0), (750.6, 3.6), (748.6, -2), (747.0, -8), (747.8, -13.6), (751.0, -18.4), (756.2, -21.2), (762, -21.7), (767.4, -20.8), (771, -17.4), (771.9, -13), (770.2, -8.8), (766.4, -6.5), (762, -6.6), (758.8, -7.2), (757.4, -4.0), (758.2, 1.0), (760.4, 5.4), (763.0, 8.4), (764.6, 12.6), (765.0, 19), (765.9, 25), (767.8, 28.4), (770.8, 30.2), n=6), (770.6, 31.2, .3), *spl((766.6, 30.0), (764.0, 26.4), (762.9, 20), (762.0, 14.6), (759.4, 12.6), (754, 14.2), (748, 14.9), (742.6, 14.2), n=6)]
    W = lambda m, z: np.where((z > 12.5) & (m > 758), np.interp(z, [12.5, 17, 23, 30], [2.6, 2.4, 3.4, 4.6]), np.where(m < 752, np.interp(z, [-20, -8, 4, 12], [4.0, 4.3, 4.2, 4.0]), 3.8)); o = puff('ham', P, ST, W, lambda m, z: np.where((m > 756) & (z < -5), 1.6, 3.2), step=1.7, grid=3.2, k=5)
    yc = curve([(-22, YH), (-9, YH - .2), (-2, YH - 3.0), (8, 15.8), (13, 14.8), (32, 15.6)]); L = []
    c = lathe('hc', [(-1, 0), (-1, 3.0), (3.4, 3.0), (3.4, 0)], ST, axis='x', seg=24); cut(o, moved(c, TR(740.55, 0, 9.0) @ RY(40)))
    for i in range(5): cut(o, moved(box('c', -1.2, .7, -9, 9, -.32, .32, ST), TR(764.6 + .35 * i, 0, 19 + 2.0 * i) @ RY(8 + 5 * i)))                          # 엄지가 닿는 홈
    L.append(sheer(settle(o), lambda m, y, z: (m, y + e * float(yc(z)), z))); s = lathe('hs', [(3.2, 0), (3.2, 5.4), (4.0, 5.4), (4.3, 5.1), (4.3, 4.3), (4.1, 4.1), (5.0, 3.6), (5.5, 2.4), (5.6, 0)], SP, axis='y', seg=36); cut(s, box('c', -9, 9, 4.9, 9, -.45, .45, SP)); s.data.transform(TR(HAM[0], e * YH, HAM[1]) @ (Matrix.Rotation(pi, 4, 'Z') if e < 0 else Matrix.Identity(4)) @ RY(70)); L.append(fin(s, .2, 1, 40)); return L


def guard():
    P = spl((759, -40.6), (751, -41.0), (744, -43.6), (738.4, -48.6), (735.4, -56), (737.2, -63.6), (743.4, -69.4), (753, -72.6), (767, -74.4), (782, -74.8), (794, -73.6), (803, -70), (810, -64.6), (815.4, -60.6), (821.4, -58.2), (829, -58.0), n=7) + [(m, float(BOTW(m)) - .35) for m in np.linspace(835, 878, 8)]; o = strap('guard', P, ST, lambda u: I_(u, (0, 3.4), (.12, 4.4), (.45, 6.2), (.62, 5.0), (.75, 4.6), (.97, 4.4), (1, 2.0)), lambda u: I_(u, (0, 1.3), (.1, .95), (.45, 1.05), (.7, 1.4), (1, 1.0)), 2.5); L = [weighted(o)]
    L.append(weighted(strap('plate', [(m, float(BOTW(m)) + .72) for m in np.linspace(738.9, 816, 16)], ST, lambda u: 7.4 - 1.2 * u, 1.0, 5.0))); L.append(weighted(strap('curl', spl((797, -47.8), (804, -50.0), (808.2, -54.4), (808.8, -60.0), (807.2, -65.8), n=6), ST, 3.2, .8, 2.6))); return L


def trig(d, z=0., k=1.):
    P = [(764, -40.0), (762.6, -42.2, .6), *spl((768.4, -45.2), (773.6, -50.0), (776.4, -56.4), (776.2, -62.4), (774.0, -68.0), n=6), (773.6, -70.2, .7), (775.2, -70.2, .7), *spl((778.0, -64.6), (779.2, -58.0), (777.8, -50.8), (773.6, -45.4), n=6), (772.6, -40.0)]; o = puff('trig', [(a + d, (b if b > -45 else -45 + (b + 45) * k) + z, *r) for a, b, *r in P], SP, lambda m, h: np.interp(h - z, [-70, -52, -44], [3.0, 3.2, 2.2]), 1.3, step=1.6, grid=3., k=4); return settle(o)


def latch():
    """오른쪽 옆의 여는 손잡이. 뒤가 축이고 앞이 바깥으로 벌어진다"""
    d = lathe('ld', [(-29.0, 0), (-29.0, 4.4), (-28.4, 5.0), (-19.6, 5.0), (-19.0, 4.4), (-19.0, 0)], ST, at=(-738.4, -19.6, 0), axis='z', seg=36); a = prism('la', [(737, -21.6, 1), (724.4, -21.6, 1), (723.6, -20.2, 1), (706.2, -20.2, 1), (706.2, -26.8, 1), (723.6, -26.8, 1), (724.4, -25.8, 1), (737, -25.8, 1)], ST, -23.3, -19.4); b = prism('lb', [(706.8, -22, .5), (701, -22, .5), (701, -19.6, 2), (690.4, -19.6, 3), (690.4, -28.2, 3), (701, -28.2, 2), (701, -25.4, .5), (706.8, -25.4, .5)], ST, -23.6, -19.4); k = lathe('lk', [(-3.1 * cos(t), 3.1 * sin(t)) for t in [pi * i / 14 for i in range(15)]], SP, at=(-729.6, -22.0, -23.8), axis='y', seg=28); return [fin(d, .3, 2), fin(a, .5, 2), fin(b, .6, 2), weighted(k)]


# ------------------------------------------------------------------ 개머리판
HEAD = [(715, -39.0), (715, -17), (738.9, -17), (757, -4.4), (757, 1.5), *[(m, float(TOPW(m))) for m in (763, 769, 775, 781, 787, 793, 799, 805, 812, 818, 825, 834, 842, 850, 860, 870)]]; TAIL = [(m, float(BOTW(m))) for m in (875, 862, 850, 840, 830, 822, 815, 807, 800, 790, 780, 770, 760, 750)]
RW = lambda m, z=0: np.interp(m, [738, 760, 790, 815, 850, 900, 960, 1150], [5.0, 6.0, 8.0, 11.5, 16.0, 16.6, 17.4, 17.6])
RB_ = lambda m, z: RW(m) + np.maximum(0, 11.5 - RW(m)) * np.interp(z, [-36, -26], [1, 0])                                   # 앞쪽 아래 모서리는 받침처럼 둥글다


def st_wood():
    P = HEAD + [*spl((877, -36.1), (883, -37.6), (888, -37.0), (892, -34.6), (896, -31.9), (901, -30.0), (908, -29.4), n=6), (950, -31.8), (1000, -35.4), (1050, -39.4), (1100, -43.4), (1127, -45.6), *spl((1137, -47.4), (1144.4, -51.4), (1148.8, -58.6), (1150.4, -70), n=5), (1151.4, -100), (1151.2, -135), (1149.4, -168), (1147.6, -180.2, 3)] + [(m, float(BOTW(m))) for m in (1120, 1080, 1040, 1000, 965, 930, 900)] + TAIL
    o = puff('wood', P, WD, lambda m, z: WW(m) * (1 - .30 * np.clip((m - 868) / 100, 0, 1) * np.clip(1 + (z + 29.5 + .065 * (m - 900)) / 42, 0, 1) ** 1.4), lambda m, z: np.minimum(RB_(m, z), np.interp(1151 - m, [0, 10, 40], [9, 14, 18])), step=6., grid=9., k=7)
    p = settle(slab(copy(o, ST), 1148.4, None)); settle(slab(o, 738.8, 1148.1)); L = [o, p]; L.append(weighted(strap('heel', [(m, z) for m, z in spl((1120, -44.5), (1130, -45.6), (1138, -47.4), (1144, -50.8), n=5)], ST, lambda u: 1.6 + 7 * u, .7, 3.)))
    P = [(m, float(BOTW(m)) - .1) for m in np.linspace(866, 938, 9)]; L.append(weighted(strap('gt', P, ST, lambda u: 4.0 - 1.4 * max(0, u - .9) / .1, .8, 4.))); return L + ring_(1043, float(BOTW(1043)) + .4)


def st_grip():
    P = HEAD + [*spl((880, -37.8), (894, -44.4), (908, -52.4), (920, -61.4), (928.6, -72.0), (931.6, -84.4), (928.6, -95.6), (920.4, -102.0), (909.6, -101.8), (899, -95.4), (888, -85.2), n=6)] + TAIL; o = puff('stub', P, WD, lambda m, z: WW(np.minimum(m, 880)) + np.interp(m, [880, 920], [0, .8]), RB_, step=5., grid=8., k=7); return [settle(slab(o, 738.8, None))]


def build():
    G = {}; G['body'] = dict(main=action() + locks() + guard(), trigger=([trig(0)], (-768, 0, -41)), trigger2=([trig(24.6, -4.2, .84)], (-792, 0, -45)), lever=(latch(), (-738.4, -19.6, -24)), hamr=(hammer(-1), (-HAM[0], -YH, HAM[1])), haml=(hammer(1), (-HAM[0], YH, HAM[1])), rounds=shell_())
    for k in MUZ: G[f'front/{k}'] = dict(main=front(MUZ[k]), s0=shells(-1), s1=shells(1))
    G['stock/wood'] = dict(main=st_wood()); G['stock/grip'] = dict(main=st_grip()); return G


# ------------------------------------------------------------------ 이 총에만 쓰는 재질
WOOD = ((.044, .0195, .0105), 0., .42, (.135, .078, .046), .52, .45, .5)                                 # 짙은 호두나무
OLD = {'wooddark': WOOD, 'blued.old': ((.072, .084, .098), .92, .34, (.33, .33, .32), .26, .50, .4), 'steel.old': ((.172, .182, .192), .95, .36, (.45, .44, .42), .25, .50, .4)}
def carve(n):
    """손잡이와 앞나무의 격자 새김. (높이, 새긴 곳) 을 돌려준다"""
    A = lambda v: n.m('ABSOLUTE', v); m = n.mul(n.x, -1.); w = n.step(m, 700., 701.); zc = n.add(n.mul(n.add(n.mul(n.add(m, -825.), -.36), -37.5), w), n.mul(n.inv(w), -9.)); th = n.m('ARCTAN2', A(n.y), n.add(n.z, n.mul(zc, -1.))); sg = n.m('SIGN', n.y); s = n.mul(n.mul(th, sg), 17.5); a, b = n.add(n.mul(m, .62), s), n.add(n.mul(m, .62), n.mul(s, -1.)); k = 1.1
    h = n.m('MINIMUM', A(n.m('SINE', n.mul(a, k))), A(n.m('SINE', n.mul(b, k)))); v1 = n.m('MINIMUM', A(n.add(th, -.95)), A(n.add(th, -2.15))); d1 = n.add(m, n.mul(n.add(806., n.mul(v1, 34.)), -1.)); d2 = n.add(n.add(883., n.mul(n.add(n.z, 40.), -1.15)), n.mul(m, -1.)); dw = n.m('MINIMUM', d1, d2)
    q = n.add(n.mul(A(n.add(m, -573.)), 1 / 40.), n.mul(A(n.add(n.z, 21.6)), 1 / 11.)); df = n.m('MINIMUM', n.mul(n.add(q, -1.), 11.), n.m('MINIMUM', n.add(n.mul(n.z, -1.), -14.2), n.m('MINIMUM', n.add(m, -474.), n.add(647.5, n.mul(m, -1.))))); d = n.add(n.mul(dw, w), n.mul(df, n.inv(w))); R = n.step(d, .7, 1.1); line = n.mul(n.step(d, -.5, -.1), n.inv(n.step(d, .3, .7))); return n.add(n.mul(n.mul(n.step(h, 0., .85), R), .34), n.mul(line, -.30)), R, n.mul(n.inv(n.step(h, .05, .45)), R)


def dress(P=OLD, extra=None):
    """bake.shade 에 점이 붙은 이름의 재질(blued.old 따위)을 얹는다"""
    import bake as B; B.P.update(P); base = B.shade; done = set()
    def link(nt, a, b): nt.links.new(a, b)
    def shade(name, what, gid='dbl'):
        base(name, what, gid); I = bpy.data.materials
        for q in [q for q in I if q.name.startswith('MAT-') and '.' in q.name and q.name not in done]:
            k = q.name[4:]; done.add(q.name)
            if k in P: base(k, what, gid)
            else:                                                                                  # 원래 이름을 잠깐 빌린다
                o = I.get('MAT-' + k.split('.')[0]); o and setattr(o, 'name', 'tmp'); q.name = 'MAT-' + k.split('.')[0]; base(k.split('.')[0], what, gid); q.name = 'MAT-' + k; o and setattr(o, 'name', 'MAT-' + k.split('.')[0])
            (extra or grain)(q, k, what, B)
    B.shade = shade


def grain(q, k, what, B):
    nt = q.node_tree; n = B.N(nt)
    if k == 'wooddark.ck':
        h, R, pit = carve(n)
        if what == 'normal': i = [x for x in nt.nodes if x.type == 'BUMP'][0].inputs['Height']; v = i.links[0].from_socket; nt.links.new(n.add(n.mul(v, n.inv(n.mul(R, .7))), h), i)
        elif what == 'base': i = [x for x in nt.nodes if x.type == 'EMISSION'][0].inputs[0]; v = i.links[0].from_socket; c = n.mix(n.mul(R, .35), v, (.056, .031, .021)); nt.links.new(n.mix(n.mul(pit, .75), c, (.012, .007, .005)), i)
        else: i = [x for x in nt.nodes if x.type == 'EMISSION'][0].inputs[0]; v = i.links[0].from_socket; s = n.new('SeparateXYZ', v).outputs; nt.links.new(n.rgb(n.mul(s[0], n.inv(n.mul(pit, .35))), n.m('ADD', s[1], n.mul(R, .16), clamp=True), s[2]), i)
    if k == 'blued.old' and what == 'normal':                                                      # 윗띠의 빛을 죽이는 가로줄
        i = [x for x in nt.nodes if x.type == 'BUMP'][0].inputs['Height']; v = i.links[0].from_socket; r = n.mul(n.mul(n.step(n.z, 11.4, 11.6), n.inv(n.step(n.m('ABSOLUTE', n.y), 2.6, 2.8))), n.inv(n.step(n.mul(n.x, -1.), 728., 729.))); nt.links.new(n.add(v, n.mul(n.mul(n.m('SINE', n.mul(n.x, 5.2)), r), .10)), i)


def mend(gid):
    """실처럼 가는 조각은 접선이 없어 화면에 점을 찍는다. 거의 붙은 두 점을 합쳐 없앤다 (uv 다음, export 전에 한 번. 그림 자리는 그대로다)"""
    f = os.path.join(os.environ.get('W', '/tmp/claude-0/s/027124233555/scratchpad/guns'), f'{gid}_uv.blend'); bpy.ops.wm.open_mainfile(filepath=f); k = left = 0
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.uv_layers]:
        for _ in range(5):
            me = o.data; me.calc_tangents(); bad = [p.index for p in me.polygons if p.area > 1e-3 and any(me.loops[i].tangent.length < .5 for i in p.loop_indices)]; me.free_tangents()
            if not bad: break
            m = bmesh.new(); m.from_mesh(me); m.faces.ensure_lookup_table(); T = {}
            for i in bad:
                e = min(m.faces[i].edges, key=lambda e: e.calc_length())
                if e.calc_length() < .12 and e.verts[0] not in T and e.verts[1] not in T.values() and e.verts[1] not in T: T[e.verts[0]] = e.verts[1]
            bmesh.ops.weld_verts(m, targetmap=T); bmesh.ops.triangulate(m, faces=[q for q in m.faces if len(q.verts) > 3]); m.to_mesh(me); m.free(); k += len(T)
        left += len(bad); me = o.data; N = [list(c.vector) for c in me.corner_normals]; w = 0
        for p in me.polygons:                                                                      # 점을 합치며 엉뚱해진 법선은 면을 따른다
            for i in p.loop_indices:
                if p.area > .5 and Vector(N[i]).dot(p.normal) < .64: N[i] = list(p.normal); w += 1
        if w: me.normals_split_custom_set(N); k += w
    bpy.ops.wm.save_as_mainfile(filepath=f); print('고친 곳', gid, k, '남은 조각', left)
def run(gid):
    """이 파일을 바로 돌리면 재질을 얹은 뒤 pipe.py 에 넘긴다"""
    if sys.argv[1] == 'mend': return mend(gid)
    import runpy; sys.argv[:] = ['pipe.py', sys.argv[1], gid] + sys.argv[2:]; runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pipe.py'), run_name='__main__')
if __name__ == '__main__': dress(); run('dbl')
