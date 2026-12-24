"""폴리머 틀 9mm 권총. m 은 기본 총열 끝에서 뒤로 잰 mm, z 는 총열 축에서 위로"""
import os, importlib.util
_s = importlib.util.spec_from_file_location('m4base', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'm4.py')); b = importlib.util.module_from_spec(_s); _s.loader.exec_module(b); from kit import *
from scipy.interpolate import PchipInterpolator as PC
NAME = '9mm 권총'; DEFAULT = dict(front='std', mag='17')
PO, PT, PH, ST, PA, AN, BL, GL = 'poly', 'polytex', 'phos', 'steel', 'paint', 'anod', 'blued', 'glassy'
fin, RX, RY, RZ = b.fin, b.RX, b.RY, b.RZ


# ───────── 세 권총이 같이 쓰는 도구 ─────────
def curve(S, k):
    """[(z, 값...)] 표를 매끈하게 잇는다. k 번째 값"""
    S = sorted(S); f = PC([-9e3 + S[0][0]] + [r[0] for r in S] + [9e3 + S[-1][0]], [S[0][k]] + [r[k] for r in S] + [S[-1][k]]); return lambda z: float(f(z))


def handle(n, S, m, z0, z1, N=60, K=64, front=None, grow=0., slope=0., back=None, zs=None):
    """손잡이나 탄창처럼 위아래로 이어지는 몸. S = [(z, 앞 m, 뒤 m, 반너비, 앞 둥글기, 뒤 둥글기)], 둥글기 2 는 타원이고 클수록 네모지다. slope 는 단면이 기운 정도(dz/dm)"""
    F = [curve(S, k) for k in range(1, 6)]; R_ = []
    for z in (zs or [z0 + (z1 - z0) * i / N for i in range(N + 1)]):
        mf, mr, w, nf, nr = [f(z) for f in F]; mf -= front(z) if front else 0; mr += back(z) if back else 0; mf -= grow; mr += grow; w += grow; c = (mf + mr) / 2; h = (mr - mf) / 2; q = []
        for j in range(K):
            a = 2 * pi * (j + .5) / K; e = 2 / (nr if cos(a) > 0 else nf); u = math.copysign(abs(cos(a)) ** e, cos(a)); v = math.copysign(abs(sin(a)) ** e, sin(a)); q.append((-(c + h * u), w * v, z + slope * h * u))
        R_.append(q)
    return loft(n, R_, m)


def patch(n, S, P, m, y0, y1, t=.35, seg=6, w=.18, **k):
    """손잡이 겉에 도드라진 무늬판. P 는 옆에서 본 (m, z[, r]) 윤곽"""
    o = handle(n, S, m, grow=t, **k); cut(o, prism('c', P, m, y0, y1, seg), op='INTERSECT'); return fin(o, w, 2, 40)


def rnd(o, w, r=5.5):
    """위에서 본 네 모서리를 둥글린다"""
    v = [o.data.vertices[i].co for i in range(len(o.data.vertices))]; m0, m1 = min(-q.x for q in v) - .01, max(-q.x for q in v) + .01; Q = fillet([(-m0, -w, r), (-m1, -w, r), (-m1, w, r), (-m0, w, r)], 6); c = loft('c', [[(x, y, z) for x, y in Q] for z in (-400, 100)], 'poly'); return cut(o, c, op='INTERSECT')


def rib(m0, w, y, z0, z1, d, m, s=1, v=.32):
    """옆면(y)에 세로로 판 톱니 홈 하나를 깎는 칼. 바닥이 좁다"""
    return bar('c', [], m, 0, 1) if False else loft('c', [[(-(m0 + a), s * yy, z) for a, yy in ((-w / 2, y + 3), (-w / 2, y), (-w * v / 2, y - d), (w * v / 2, y - d), (w / 2, y), (w / 2, y + 3))] for z in (z0, z1)], m)


def arc(r, a0, a1, k=14, y=0, z=0): return [(y + r * cos(radians(a0 + (a1 - a0) * i / k)), z + r * sin(radians(a0 + (a1 - a0) * i / k))) for i in range(k + 1)]
def move(L, x=0, y=0, z=0): [o.data.transform(Matrix.Translation((x, y, z))) for o in L]; return L
def spin(o, d, ax='X', at=(0, 0, 0)): t = Matrix.Translation(at); o.data.transform(t @ Matrix.Rotation(radians(d), 4, ax) @ t.inverted()); return o
def pin(m0, z0, r, y, m=ST, s=0, dome=.35):
    """옆면의 핀 머리. s=0 이면 양쪽"""
    L = []
    for e in ((-1, 1) if not s else (s,)): L.append(weighted(lathe('pin', [(e * (y - 3), 0), (e * (y - 3), r), (e * y, r), (e * (y + dome * .6), r * .86), (e * (y + dome), r * .5), (e * (y + dome), 0)], m, at=(-m0, 0, z0), axis='y', seg=28)))
    return L


def case(L, r, mouth, rim, extr=True):
    """날아가는 탄피. 뒤 끝이 x=0 이고 앞(+x)을 본다"""
    P = [(0, 0), (0, 1.9), (.12, 2.0), (.12, 2.2), (0, 2.3), (0, rim - .35), (.35, rim), (1.15, rim), (1.35, rim - 1.0), (2.6, rim - 1.0), (3.3, r), (L - .1, mouth), (L, mouth - .1), (L, mouth - .35), (L - 14, mouth - .45), (L - 14, 0)]; return [weighted(lathe('case', [(-a, q) for a, q in P], 'brass', seg=32))]


def sweep(n, R, m, K=36, sub=4, e=2.6, caps=True):
    """휘어진 길을 따라가는 몸. R = [(m, z, 반너비 y, 반두께, 둥글기)]. 단면은 길에 수직이다"""
    t = [0]
    for i in range(1, len(R)): t.append(t[-1] + hypot(R[i][0] - R[i - 1][0], R[i][1] - R[i - 1][1]))
    F = [PC(t, [(r[k] if len(r) > k else e) for r in R]) for k in range(5)]; T = np.linspace(0, t[-1], (len(R) - 1) * sub + 1); O = []
    for s in T:
        a, z, w, h, q = [float(f(s)) for f in F]; da, dz = float(F[0](min(s + .05, t[-1])) - F[0](max(s - .05, 0))), float(F[1](min(s + .05, t[-1])) - F[1](max(s - .05, 0))); l = hypot(da, dz); na, nz = dz / l, -da / l; c = []
        for j in range(K): p_ = 2 * pi * (j + .5) / K; u = math.copysign(abs(cos(p_)) ** (2 / q), cos(p_)) * h; v = math.copysign(abs(sin(p_)) ** (2 / q), sin(p_)) * w; c.append((-(a + na * u), v, z + nz * u))
        O.append(c)
    return loft(n, O, m, caps)


def checkers(n, P, yf, m, s, holes=(), pa=1.35, pb=2.3, h=.30, inset=0):
    """옆판의 마름모 격자 새김을 실제 모양으로 만든다. yf(m, z) 는 판의 겉면 y, s 는 옆(+1 왼쪽)"""
    Q = fillet(P, 8); a0, a1, z0, z1 = min(q[0] for q in Q) - 3, max(q[0] for q in Q) + 3, min(q[1] for q in Q) - 3, max(q[1] for q in Q) + 3; v, f = [], []; ix = {}
    def pt(a, z, d):
        k = (round(a, 3), round(z, 3), d)
        if k not in ix: ix[k] = len(v); v.append((-a, s * (yf(a, z) + d), z))
        return ix[k]
    na, nz = int((a1 - a0) / pa) + 1, int((z1 - z0) / pb) + 1
    for i in range(na * 2):
        for j in range(nz * 2):
            if (i + j) % 2: continue
            a, z = a0 + i * pa / 2 * 1, z0 + j * pb / 2; c = pt(a, z, h); r = [pt(a - pa / 2, z, 0.), pt(a, z - pb / 2, 0.), pt(a + pa / 2, z, 0.), pt(a, z + pb / 2, 0.)]; f += [(r[k], r[(k + 1) % 4], c) for k in range(4)]
    me = obj(n, v, f, m); bm = bmesh.new(); bm.from_mesh(me.data); g = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:], use_keep_orig=True); [setattr(q.co, 'y', s * (yf(-q.co.x, q.co.z) - 1.2)) for q in g['geom'] if isinstance(q, bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me.data); bm.free()
    cut(me, prism('c', P, m, *sorted((s * 1, s * 40)), 8), op='INTERSECT')
    for H in holes: cut(me, prism('c', H, m, *sorted((s * 1, s * 40)), 8))
    me.data.shade_flat(); return me


def dots(L, m, size=.03): return [box('dot', *q, m) for q in L]


# ───────── 치수 ─────────
ZT, ZB, W = 10.3, -13.0, 12.75                                                                    # 슬라이드 윗면, 아랫면, 반너비
M1 = 186.4                                                                                         # 슬라이드 뒤
SLIDE = [(-W, ZB), (W, ZB), (W, ZT - 3.0, .8), (W - 2.7, ZT, .9), (-W + 2.7, ZT, .9), (-W, ZT - 3.0, .8)]
RAILZ = -27.6
GRIP = [(-13.3, 134.0, 189.0, 12.75, 7, 9), (-16, 134.0, 191.6, 12.8, 7, 7), (-19.5, 134.0, 191.8, 12.9, 6, 5), (-24, 131.8, 187.6, 13.0, 8, 3.6), (-30, 132.0, 184.4, 13.3, 6, 2.8), (-40, 134.2, 184.6, 14.0, 4.0, 2.4), (-52, 138.8, 188.0, 14.7, 3.1, 2.5), (-66, 144.0, 193.6, 15.0, 2.8, 2.6), (-80, 148.6, 198.8, 15.0, 2.8, 2.6), (-92, 152.4, 201.6, 15.0, 3.0, 2.6), (-104, 156.0, 203.0, 15.0, 3.5, 2.7), (-120, 160.8, 204.2, 15.1, 4.0, 2.8)]
GF, GR = curve(GRIP, 1), curve(GRIP, 2); gm = lambda u, z: GF(z) + u * (GR(z) - GF(z))                # 손잡이 앞면에서 뒷면까지 u(0~1) 자리의 m
BL_ = lambda m0: -112.4 + .20 * (m0 - 158)                                                         # 손잡이 바닥 선
SOCKETS = {'optic': (143.5, 0, ZT + 2.2), 'optic0': (141, 0, ZT + 2.2), 'optic1': (146, 0, ZT + 2.2), 'eject': (99, -10, 6), 'irons': (177.0, 0, ZT + 6.1), 'grip': (161, 0, -44), 'gripend': (179.6, 0, -104), 'trigger': (113.0, 0, -33), 'maggrab': (180, 0, -111.5),
           'front/std:muzzle': (0, 0, 0), 'front/std:under': (29.6, 0, RAILZ), 'front/long:muzzle': (-37.0, 0, 0), 'front/long:under': (29.6, 0, RAILZ)}


def fingers(z):
    """앞면의 손가락 골"""
    return -1.25 + sum(2.1 * math.exp(-((z - c) / 5.2) ** 2) for c in (-59.5, -80.5)) + .9 * math.exp(-((z + 40) / 4.) ** 2) + 1.0 * math.exp(-((z + 104) / 6.) ** 2)


# ───────── 슬라이드 ─────────
def slide():
    o = bar('slide', SLIDE, PH, 1.2, M1); nose = bar('nose', [(-8.6, -19.4, 3.4), (8.6, -19.4, 3.4), (9.0, -12), (-9.0, -12)], PH, 1.6, 8.4); join(o, nose)
    # 앞 끝: 옆과 위를 비스듬히 깎는다
    for e in (-1, 1): cut(o, loft('c', [[(-m0, e * (W + a), z) for m0, a in ((-2, 0), (-2, -3.2), (1.0, -2.0), (9.0, 0), (9.0, 4), (-2, 4))] for z in (-30, 30)], PH))
    cut(o, loft('c', [[(-m0, y, ZT + a) for m0, a in ((-2, -2.6), (1.0, -1.5), (6.0, 0), (6, 4), (-2, 4))] for y in (-30, 30)], PH))
    # 속: 총열 구멍, 유도봉 구멍, 아래가 트인 통로
    cut(o, lathe('c', [(-5, 7.15), (60, 7.15)], PH, seg=72)); cut(o, lathe('c', [(-5, 7.9), (1.9, 7.15), (1.9, 0), (-5, 0)], PH, seg=72)); cut(o, lathe('c', [(-5, 4.6), (20, 4.6)], PH, at=(0, 0, -13.2), seg=40))
    cut(o, bar('c', [(-9.7, -30), (9.7, -30), (9.7, -5)] + arc(8.6, 0, 180, 18) + [(-9.7, -5)], PH, 8.4, 114.6)); cut(o, bar('c', [(-8.6, -30), (8.6, -30), (8.6, -7.6), (-8.6, -7.6)], PH, 114, 172))
    for e in (-1, 1): cut(o, box('c', 90, 200, e * 8, e * 11.2, -11.4, -8.6, PH))                       # 틀의 레일이 드는 홈
    # 탄피가 나가는 창: 위와 오른쪽
    cut(o, bar('c', [(-30, 1.0), (-8, 1.0), (-8, 4), (8.9, 4), (8.9, 30), (-30, 30)], PH, 85.2, 115.4))
    # 뒤쪽 톱니: 양옆 세로 홈
    for i in range(15):
        for e in (-1, 1): cut(o, rib(149.6 + 2.16 * i, 1.35, W, ZB - 3, ZT - 2.2, .62, PH, e))
    # 갈퀴가 드는 자리
    cut(o, box('c', 115.0, 134.4, -W - 3, -W + 1.6, .3, 4.9, PH)); cut(o, bar('c', [(-4.2, ZT - .9), (4.2, ZT - .9), (4.6, ZT + 3), (-4.6, ZT + 3)], PH, 12.0, 24.0)) if False else None
    # 뒷면: 덮개판이 드는 얕은 자리
    cut(o, prism_yz('c', [(-9.3, ZB - 4), (9.3, ZB - 4), (9.3, 1.6, 3.2), (6.6, 5.4, 3.0), (-6.6, 5.4, 3.0), (-9.3, 1.6, 3.2)], PH, M1 - 1.7, M1 + 4))
    fin(o, .32, 2, 30); L = [o]
    # 뒤 덮개판
    p = prism_yz('plate', [(-9.05, ZB + .1), (9.05, ZB + .1), (9.05, 1.5, 3.0), (6.45, 5.15, 2.9), (-6.45, 5.15, 2.9), (-9.05, 1.5, 3.0)], PO, M1 - 1.9, M1 - .25); cut(p, prism_yz('c', [(-7.7, -11.7, .5), (7.7, -11.7, .5), (7.7, .9, 2.4), (5.6, 3.8, 2.3), (-5.6, 3.8, 2.3), (-7.7, .9, 2.4)], PO, M1 - .55, M1 + 3))
    L.append(fin(p, .22, 2, 30))
    # 갈퀴
    x = prism('ext', [(115.6, .7, .4), (133.9, .7, .8), (133.9, 4.5, .8), (118.4, 4.5, .4), (115.6, 3.6, .4)], ST, -W - .12, -W + 3); cut(x, prism('c', [(127, 1.6, .5), (132.6, 1.6, .5), (132.6, 3.6, .5), (127, 3.6, .5)], ST, -W - 3, -W + .5)); L.append(fin(x, .22, 2)); return L + sights()


def prism_yz(n, P, m, m0, m1, seg=8): return bar(n, P, m, m0, m1, seg)


def sights():
    """앞 가늠쇠와 뒤 가늠자. 1인칭에서 가장 가까이 보인다"""
    f = prism('fs', [(13.0, ZT - 1.0), (13.0, ZT + .5, .4), (16.8, ZT + 6.0, .8), (20.2, ZT + 6.0, .4), (21.0, ZT - 1.0)], PO, -2.0, 2.0); fin(f, .22, 2); L = [f]
    d = lathe('fd', [(20.3, 0), (20.3, 1.45), (20.75, 1.45), (20.75, 0)], PA, at=(0, 0, ZT + 3.7), seg=36); L.append(weighted(d))
    r = prism('rs', [(168.0, ZT - 1.2), (168.0, ZT + 1.6, .6), (172.2, ZT + 6.1, 1.0), (181.6, ZT + 6.1, .5), (182.6, ZT + .4, .5), (182.6, ZT - 1.2)], PO, -11.0, 11.0)
    for e in (-1, 1): cut(r, loft('c', [[(-m0, e * (yy + 0), z) for m0 in (160, 190) for yy in ((y0, y0 + 9) if m0 == 160 else (y0 + 9, y0))] for z, y0 in ((ZT - 3, 11.6), (ZT + 1.2, 11.1), (ZT + 9, 7.4))], PO))
    n = 1.95; cut(r, bar('c', [(-n, ZT + 9), (-n, ZT + 2.7, .3), (n, ZT + 2.7, .3), (n, ZT + 9)], PO, 160, 190)); fin(r, .3, 2, 28); L.append(r)
    q = bar('rw', [(-n - 1.75, ZT + 5.65, .15), (-n - 1.75, ZT + 1.35, .5), (n + 1.75, ZT + 1.35, .5), (n + 1.75, ZT + 5.65, .15), (n + .55, ZT + 5.65, .15), (n + .55, ZT + 2.3, .2), (-n - .55, ZT + 2.3, .2), (-n - .55, ZT + 5.65, .15)], PA, 182.0, 182.9, 4); q.data.transform(Matrix.Translation((182.6, 0, -ZT - .4)) ); q.data.transform(Matrix.Rotation(math.atan2(1.0, 5.7), 4, 'Y')); q.data.transform(Matrix.Translation((-182.6, 0, ZT + .4))); L.append(weighted(q)); return L


def optplate():
    P = [(-10.9, ZT - .9, .3), (10.9, ZT - .9, .3), (10.9, ZT + 1.3, .8), (9.7, ZT + 2.2, .6), (-9.7, ZT + 2.2, .6), (-10.9, ZT + 1.3, .8)]; o = bar('oplate', P, AN, 121.5, 166.8)
    for m0 in (127, 161):
        for y in (-6.6, 6.6): cut(o, lathe('c', [(ZT + 1.1, 1.9), (ZT + 6, 1.9)], AN, at=(-m0, y, 0), axis='z', seg=24))
    for m0 in (133.6, 154.4): cut(o, box('c', m0 - 1.4, m0 + 1.4, -20, 20, ZT + 1.5, ZT + 6, AN))
    fin(o, .28, 2); L = [o]
    for m0 in (127, 161):
        for y in (-6.6, 6.6): s = lathe('os', [(ZT + .4, 0), (ZT + .4, 1.75), (ZT + 1.85, 1.75), (ZT + 2.0, 1.5), (ZT + 2.0, 0)], ST, at=(-m0, y, 0), axis='z', seg=24); cut(s, lathe('c', [(ZT + 1.0, .85), (ZT + 6, .85)], ST, at=(-m0, y, 0), axis='z', seg=6)); L.append(weighted(s))
    return L


# ───────── 총열 ─────────
def barrel():
    """슬라이드 안에 있는 총열. 창으로 약실 덩이가 보인다"""
    o = lathe('barrel', [(11.0, 5.2), (11.0, 6.9), (86, 6.9), (86, 5.2)], ST, seg=72); cut(o, lathe('c', [(0, 4.6), (120, 4.6)], ST, seg=40)); weighted(o); L = [o]
    h = bar('hood', [(-11.3, 1.4), (-11.3, 7.2, .4), (-9.9, ZT - .35, .7), (8.55, ZT - .35, .5), (8.55, -8), (-8.4, -8), (-8.4, 1.4)], ST, 85.7, 108.8); join(h, bar('hood2', [(-6.6, 2), (-6.6, ZT - .35, .5), (6.6, ZT - .35, .5), (6.6, 2)], ST, 108, 114.4)); cut(h, lathe('c', [(80, 4.6), (95, 4.6), (95.5, 5.0), (120, 5.0)], ST, seg=40)); join(h, prism('lug', [(88, -6), (88, -14, 2), (98, -17, 2), (106, -10)], ST, -6, 6)) ; fin(h, .28, 2); return L + [h]


def tip(m0): o = lathe('tip', [(m0, 4.55), (m0, 5.9), (m0 + .9, 6.9), (11.0, 6.9), (11.0, 4.55), (m0, 4.55)], ST, seg=72); return weighted(o)


def comp():
    """길게 나온 총열 끝에 씌운 보정기. 슬라이드 단면을 따라간다"""
    a, c = -34.6, .4; P = [(-W, -14, 2.4), (-8.6, -19.4, 2.6), (8.6, -19.4, 2.6), (W, -14, 2.4), (W, ZT - 3.0, .8), (W - 2.7, ZT, .9), (-W + 2.7, ZT, .9), (-W, ZT - 3.0, .8)]; o = bar('comp', P, AN, a, c)
    cut(o, prism('c', [(a - 2, -8), (a - 2, -30), (a + 12, -30), (a + 9.5, -19.4), (a + .0, -11.0)], AN, -30, 30)); cut(o, lathe('c', [(a - 5, 7.2), (c + 3, 7.2)], AN, seg=64))
    for q in (a + 6.0, a + 16.4):                                                                  # 위로 트인 큰 구멍 둘과 옆 구멍
        cut(o, prism('c', [(q, 3.4, 1.0), (q + 6.2, 3.4, 1.0), (q + 7.4, 22), (q + 1.2, 22)], AN, -8.1, 8.1)); cut(o, prism('c', [(q + .2, -3.6, 1.6), (q + 5.4, -3.6, 1.6), (q + 6.4, 5.0, 1.6), (q + 1.2, 5.0, 1.6)], AN, -30, 30))
    for i in range(3):
        for e in (-1, 1): cut(o, rib(c - 2.6 - 2.3 * i, 1.3, W, -30, ZT - 2.2, .6, AN, e))
    fin(o, .4, 2, 28); L = [o]
    for q in (a + 26.4,): L += pin(q, -13.4, 1.9, W - .5, ST, 0)
    # 안쪽 총열: 구멍 자리에서 비스듬히 뚫려 있다
    t = lathe('btip', [(-37, 4.55), (-37, 6.4), (-36.4, 7.0), (11.0, 6.9), (11.0, 4.55), (-37, 4.55)], ST, seg=64)
    for q in (a + 7.4, a + 17.8): cut(t, prism('c', [(q, 2), (q + 4.4, 2), (q + 4.4, 20), (q, 20)], ST, -4.2, 4.2))
    return L + [fin(t, .2, 2, 34)]


# ───────── 손잡이틀 ─────────
def frame():
    o = bar('dust', [(-W, -13.25, .3), (W, -13.25, .3), (W, -18.2, 1.0), (10.8, -20.6, .8), (-10.8, -20.6, .8), (-W, -18.2, 1.0)], PO, 5.4, 74); join(o, box('up', 60, 150, -W, W, -24, -13.25, PO))
    # 앞 아래 레일: 규격 단면
    zb = RAILZ; join(o, bar('rail', [(-7.8, zb, .3), (7.8, zb, .3), (10.6, zb + 2.75, .3), (10.6, zb + 3.4, .3), (7.9, zb + 6.0), (7.9, zb + 8), (-7.9, zb + 8), (-7.9, zb + 6.0), (-10.6, zb + 3.4, .3), (-10.6, zb + 2.75, .3)], PO, 7.0, 53.0)); cut(o, box('c', 32.6, 37.9, -30, 30, zb - 5, zb + 3.0, PO)); cut(o, box('c', 21.4, 26.6, -30, 30, zb - 5, zb + 3.0, PO))
    cut(o, prism('c', [(2, -30), (2, -23.6), (10.6, -30)], PO, -30, 30))
    # 방아쇠울
    G = [(49, -20), (49, -27.6, 1), (72, -29.4, 6), (77.6, -36.4, 6), (78.4, -50.2, 4), (77.0, -55.2, 2.0), (80.6, -56.6, 2), (122, -54.6, 9), (139.6, -47.2, 7), (150, -40), (150, -20)]; g = prism('guard', G, PO, -6.6, 6.6, 9); fin(g, 1.5, 3, 40); I = [(84.0, -30.6, 5.0), (129.4, -27.0, 6), (131.2, -40.6, 9), (118.0, -50.0, 12), (88.0, -51.4, 7), (84.0, -46.0, 5)]
    n = prism('neck', [(49.0, -18), (49.0, -27.4, 1), (76, -29.6, 5), (90, -28.0), (134, -26.0), (150, -28), (160, -22), (160, -18)], PO, -W, W, 8); fin(n, 1.2, 2, 40); join(o, n); join(o, g)
    h = handle('grip', GRIP, PO, -123, -13.3, 110, 72, fingers); join(o, h)
    cut(o, prism('c', [(100, BL_(100)), (260, BL_(260)), (260, -170), (100, -170)], PO, -40, 40))  # 바닥
    # 속: 슬라이드 통로, 탄창 구멍, 방아쇠 자리
    cut(o, box('c', 1, 60, -9.9, 9.9, -19.6, 0, PO)); cut(o, bar('c', [(-9.4, -17.9, 1), (9.4, -17.9, 1), (9.4, 0), (-9.4, 0)], PO, 60, 178)); cut(o, prism('c', I, PO, -30, 30, 9)); cut(o, box('c', 92, 130, -4.2, 4.2, -34, -10, PO))
    cut(o, handle('c', MAGT(.45), PO, -150, -14, 8, 48)); cut(o, handle('c', [(-118, 163.2, 201.0, 12.6, 4, 4), (-108, 160.6, 196.4, 12.0, 4.4, 4), (-98, 158.4, 190.4, 11.0, 5, 5)], PO, -118, -98, 6, 48))
    # 옆의 얕은 자리들: 엄지 받침, 분해 걸쇠, 멈치
    for e in (-1, 1): cut(o, prism('c', [(88.4, -14.6, .8), (100.4, -14.6, .8), (100.4, -20.0, .8), (88.4, -20.0, .8)], PO, e * (W - .9), e * 30))
    cut(o, prism('c', [(111.4, -10), (111.4, -18.6, 1.2), (146.6, -18.6, 1.2), (146.6, -10)], PO, W - 1.5, 30)); cut(o, prism('c', [(136.2, -33.4, 1.6), (146.6, -36.4, 1.6), (149.2, -45.6, 1.6), (139.4, -45.6, 1.6)], PO, 11.6, 30))
    L = [weighted(bevel(o, .34, 2, 33))]
    # 방아쇠울 앞의 미끄럼 홈
    q = prism('gtex', [(77.35, -38.2, .3), (78.15, -49.6, .3), (80.4, -49.6), (80.2, -38.2)], PT, -5.0, 5.0); q.data.transform(Matrix.Translation((.25, 0, 0))); L.append(fin(q, .2, 2))
    # 무늬판: 양옆, 앞, 뒤
    kw = dict(z0=-122, z1=-20, N=80, K=72, front=fingers); side = [(gm(u, z), z, r) for u, z, r in ((.24, -49.0, 5), (.70, -45.0, 6), (.86, -57, 12), (.90, -84, 14), (.87, -101.6, 3), (.27, -109.0, 3), (.24, -90, 6), (.24, -70, 6))]
    for e in (-1, 1): L.append(patch('gt', GRIP, side, PT, e * 6, e * 30, .32, 8, .2, **kw))
    for z0, z1 in ((-56.4, -49.8), (-76.8, -63.6), (-99.6, -84.4), (-110.6, -106.4)): L.append(patch('gf', GRIP, [(110, z1), (gm(.2, z1), z1), (gm(.2, z0), z0), (110, z0)], PT, -10.2, 10.2, .32, 4, .2, **kw))
    L.append(patch('gb', GRIP, [(gm(.8, -46), -46), (240, -46), (240, -101.6), (gm(.8, -101.6), -101.6)], PT, -8.6, 8.6, .32, 4, .2, **kw))
    # 핀 셋, 유도봉, 틀 속의 강철 레일
    for m0, z0, r in ((117.0, -20.4, 2.3), (108.6, -15.8, 1.45), (171.6, -29.4, 1.5)): L += pin(m0, z0, r, 12.9 if z0 > -28 else 13.25, PO if r < 2 else ST, 0, .12)
    L.append(weighted(lathe('rod', [(2.6, 0), (2.6, 3.4), (3.2, 4.1), (84, 4.1), (84, 0)], PO, at=(0, 0, -13.2), seg=36)))
    for e in (-1, 1):
        for a, c in ((92, 100), (160, 170)): L.append(fin(box('fr', a, c, e * 8.6, e * 10.9, -11.2, -8.9, ST), .2)); L.append(box('fr', a, c, e * 8.6, e * 9.7, -16, -9.4, ST))
    L.append(fin(prism('block', [(84, -17.8), (84, -10.4, 1), (92, -8.6, 1), (106, -8.6, 1), (108, -17.8)], ST, -8.4, 8.4), .3))
    # 분해 걸쇠(양옆), 탄창 멈치 단추
    for e in (-1, 1):
        c = prism('tdl', [(89.2, -15.3, .6), (99.6, -15.3, .6), (99.6, -19.3, .6), (89.2, -19.3, .6)], ST, e * 8, e * (W + .55)); [cut(c, box('c', 90.6 + 1.7 * i, 91.4 + 1.7 * i, e * (W + .1), e * 30, -30, 0, ST)) for i in range(5)]; L.append(fin(c, .16, 2))
    r = prism('mrel', [(137.3, -34.6, 1.2), (145.8, -37.0, 1.2), (147.9, -44.6, 1.2), (140.2, -44.6, 1.2)], PO, 8, 15.4); [cut(r, prism('c', [(136 + .28 * (i * 2.0), -36.9 - 2.0 * i), (152, -36.9 - 2.0 * i), (152, -37.7 - 2.0 * i), (136, -37.7 - 2.0 * i)], PO, 14.9, 30)) for i in range(4)]; L.append(fin(r, .3, 2)); return L


def catch():
    """왼쪽 옆의 슬라이드 멈치"""
    o = prism('stop', [(112.6, -13.7, .6), (133.6, -13.7, .6), (136.0, -12.7, .8), (145.4, -12.7, .8), (145.4, -16.9, 1.0), (133, -17.0, 1.6), (112.6, -17.6, 1.2)], PH, W - 1.4, W + .1); join(o, prism('tab', [(135.4, -13.0, .8), (145.0, -13.0, .8), (145.0, -16.7, .8), (135.4, -16.7, .8)], PH, W - 1, W + 1.9)); [cut(o, box('c', 137.0 + 1.75 * i, 137.8 + 1.75 * i, W + 1.4, 30, -30, 0, PH)) for i in range(5)]; return [fin(o, .24, 2)]


def trigger():
    P = [(112.0, -18), (111.4, -26, 6), (113.6, -34, 9), (111.8, -42.4, 5), (107.4, -47.4, 1.2), (109.4, -48.6, 1.2), (115.4, -44.6, 6), (118.6, -36, 9), (118.4, -27, 6), (121.0, -18)]
    o = prism('trig', P, PO, -3.6, 3.6, 9); cut(o, prism('c', [(100, -28), (114.6, -28), (116.6, -34), (115.2, -39.8), (108.4, -44.6), (100, -44)], PO, -1.45, 1.45)); fin(o, .8, 3, 28); s = prism('safe', [(113.4, -26.6), (111.5, -29.4, 3), (112.7, -34.4, 6), (111.0, -41.6, 4), (109.4, -43.6, .5), (113.6, -41.0), (116.0, -34), (115.4, -26.6)], PO, -1.2, 1.2, 8); fin(s, .4, 2, 28); return [o, s]


# ───────── 탄창 ─────────
def MAGT(g=0.):
    """탄창통: 손잡이 기울기를 따라 내려간다"""
    return [(z, 130.4 + (-z - 14) * .33 - g, 163.2 + (-z - 14) * .33 + g, 11.0 + g, 5, 6) for z in (-14, -60, -122, -230)]


def mag(n):
    ext = 0 if n == 17 else 76; dm = ext * .33; B = lambda m0, d: (m0 + dm, BL_(m0) - ext + d); o = handle('mtube', MAGT(), PO, -124 - ext, -15.5, 40, 64); sl = lambda z, r: 129.2 + (-z - 14) * .33 + r
    cut(o, prism('c', [(100, -8), (133.4, -15.2), (158, -17.6), (200, -20.4), (200, 10), (100, 10)], PO, -30, 30)); cut(o, handle('c', [(z, sl(z, 2.8), sl(z, 32.4), 8.3, 6, 7) for z in (-10, -60)], PO, -52, -4, 6, 48)); cut(o, prism('c', [B(100, -.9), B(260, -.9), B(260, -90), B(100, -90)], PO, -30, 30))
    for i in range(15 if n > 17 else 6): z = -46 - 9.4 * i; mr = sl(z, 34.0); cut(o, lathe('c', [(mr - 2, 1.5), (mr + 4, 1.5)], PO, at=(0, 0, z), seg=20))
    for e in (-1, 1): cut(o, prism('c', [(sl(-30, 8), -30, 1.2), (sl(-30, 14), -30, 1.2), (sl(-98 - ext, 14), -98 - ext, 1.2), (sl(-98 - ext, 8), -98 - ext, 1.2)], PO, e * 10.55, e * 20))
    fin(o, .4, 2, 36); L = [o]; f = prism('foll', [(131.4, -17.6, 2), (142, -16.4, 3), (156.4, -18.6, 2), (160, -30), (136, -30)], PO, -7.8, 7.8); L.append(fin(f, .6, 2))
    # 바닥판: 앞은 손가락이 걸리게 조금 나온다
    if n == 17: p = prism('floor', [(*B(156.8, -.25), .6), (*B(203.4, -.25), .8), (*B(204.2, -3.2), 1.4), (*B(202.0, -6.4), 1.8), (*B(158.4, -6.8), 1.8), (*B(155.6, -4.0), 1.6)], PO, -14.6, 14.6, 6)
    else: p = prism('floor', [(*B(158.0, 1.0), 1.0), (*B(199.4, 1.0), 1.0), (*B(203.0, -5.4), 2.0), (*B(201.0, -9.4), 2), (*B(158.6, -9.8), 2.2), (*B(155.6, -6.4), 1.6)], PO, -13.8, 13.8, 6)
    rnd(p, 14.6 if n == 17 else 13.8); fin(p, .9, 3, 30); return L + [p]


def build():
    G = {}; G['body'] = dict(main=frame(), bolt=slide(), optplate=optplate(), barrel=barrel(), trigger=(trigger(), (-117.0, 0, -20.4)), catch=(catch(), (-113.5, 0, -15.6)), rounds=case(19.1, 4.95, 4.82, 4.98))
    G['front/std'] = dict(main=[tip(0)]); G['front/long'] = dict(main=comp()); G['mag/17'] = dict(main=mag(17)); G['mag/33'] = dict(main=mag(33)); return G
