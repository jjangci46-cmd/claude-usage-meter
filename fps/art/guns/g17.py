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
    return loft('c', [[(-(m0 + a), s * yy, z) for a, yy in ((-w / 2, y + 3), (-w / 2, y), (-w * v / 2, y - d), (w * v / 2, y - d), (w / 2, y), (w / 2, y + 3))] for z in (z0, z1)], m)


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
ZT, ZB, W = 8.6, -10.0, 12.75                                                                     # 슬라이드 윗면, 아랫면, 반너비
M1 = 187.8                                                                                         # 슬라이드 뒤
SLIDE = [(-W, ZB), (W, ZB), (W, ZT, 2.0), (-W, ZT, 2.0)]
RAILZ = -22.6; RODZ = -13.5
# 손잡이: 사진을 옆면으로 펴서 읽은 앞뒤 선. 위는 슬라이드 밑의 네모난 틀, 뒤 위는 손아귀 위로 뻗은 꼬리
GRIP = [(-10.25, 122.0, 187.6, 12.75, 9, 10), (-12.5, 122.0, 190.6, 12.8, 9, 8), (-15.5, 122.0, 191.4, 12.9, 8, 6), (-18.6, 122.0, 189.6, 12.9, 8, 4.6), (-21.4, 122.4, 186.2, 13.0, 8, 3.8), (-24, 123.0, 181.4, 13.1, 8, 3.2), (-27.8, 123.6, 178.6, 13.2, 7, 2.8), (-32, 124.2, 177.6, 13.4, 6, 2.5), (-40, 125.6, 178.8, 13.9, 4.4, 2.4), (-49, 128.4, 182.2, 14.5, 3.4, 2.4), (-61, 133.0, 187.4, 14.9, 3.1, 2.5),
        (-75, 138.8, 194.0, 15.0, 3.1, 2.6), (-87, 143.6, 199.8, 15.0, 3.1, 2.6), (-94.5, 146.4, 203.0, 15.0, 3.1, 2.7), (-100, 148.4, 204.6, 15.0, 3.3, 2.8), (-106, 150.4, 205.2, 15.0, 3.6, 3.0), (-112, 152.0, 205.6, 15.0, 4.0, 3.2), (-122, 154.6, 205.6, 15.0, 4.0, 3.2)]
GF, GR = curve(GRIP, 1), curve(GRIP, 2); gm = lambda u, z: GF(z) + u * (GR(z) - GF(z))                # 손잡이 앞면에서 뒷면까지 u(0~1) 자리의 m
BL_ = lambda m0: -114.2 + .02 * (m0 - 150)                                                         # 손잡이 바닥 선
SOCKETS = {'optic': (143.5, 0, ZT + 2.2), 'optic0': (141, 0, ZT + 2.2), 'optic1': (146, 0, ZT + 2.2), 'eject': (99, -10, 5), 'irons': (177.0, 0, ZT + 6.1), 'grip': (153.0, 0, -48), 'gripend': (178.0, 0, -106), 'trigger': (105.2, 0, -36), 'maggrab': (175.6, 0, -118),
           'front/std:muzzle': (0, 0, 0), 'front/std:under': (36.0, 0, RAILZ), 'front/long:muzzle': (-37.0, 0, 0), 'front/long:under': (36.0, 0, RAILZ)}


def fingers(z):
    """앞면의 손가락 골: 무늬판이 놓인 곳이 움푹하고 그 사이가 솟는다"""
    return max(0, min(1, (-z - 42) / 10)) * (-1.1 + sum(2.7 * math.exp(-((z - c) / 5.0) ** 2) for c in (-71.4, -89.0)) + 2.2 * math.exp(-((z + 107) / 4.6) ** 2) )


# ───────── 슬라이드 ─────────
def slide():
    o = bar('slide', SLIDE, PH, 1.5, M1, 8); nose = bar('nose', [(-6.4, -18.3, 3.0), (6.4, -18.3, 3.0), (6.6, -9), (-6.6, -9)], PH, 1.9, 8.4); join(o, nose)
    # 앞 끝 모서리를 조금 죽인다
    for e in (-1, 1): cut(o, loft('c', [[(-m0, e * (W + a), z) for m0, a in ((0, -1.8), (1.5, -1.2), (3.1, 0.02), (3.1, 4), (0, 4))] for z in (-30, 30)], PH))
    cut(o, loft('c', [[(-m0, y, ZT + a) for m0, a in ((0, -1.8), (1.5, -1.2), (3.1, 0.02), (3.1, 4), (0, 4))] for y in (-30, 30)], PH))
    # 속: 총열 구멍, 유도봉 구멍, 아래가 트인 통로
    cut(o, lathe('c', [(-5, 7.15), (60, 7.15)], PH, seg=72)); cut(o, lathe('c', [(-5, 7.9), (2.2, 7.15), (2.2, 0), (-5, 0)], PH, seg=72)); cut(o, lathe('c', [(-5, 4.5), (20, 4.5)], PH, at=(0, 0, RODZ), seg=40))
    cut(o, bar('c', [(-9.7, -30), (9.7, -30), (9.7, -4)] + arc(7.4, 0, 180, 18) + [(-9.7, -4)], PH, 8.4, 114.6)); cut(o, bar('c', [(-8.6, -30), (8.6, -30), (8.6, -6.0), (-8.6, -6.0)], PH, 114, 172))
    for e in (-1, 1): cut(o, box('c', 90, 200, e * 8, e * 11.2, -8.9, -6.4, PH))                       # 틀의 레일이 드는 홈
    # 탄피가 나가는 창: 위와 오른쪽
    cut(o, bar('c', [(-30, .2), (-8, .2), (-8, 4), (8.9, 4), (8.9, 30), (-30, 30)], PH, 85.2, 115.4))
    # 뒤쪽 톱니: 넓고 얕은 홈 일곱 줄
    for i in range(7):
        for e in (-1, 1): cut(o, rib(146.7 + 5.15 * i, 3.1, W, ZB - 3, ZT + 3, .55, PH, e, .93))
    cut(o, box('c', 115.0, 134.4, -W - 3, -W + 1.6, -.3, 4.3, PH))                                       # 갈퀴가 드는 자리
    # 뒷면: 덮개판이 드는 얕은 자리
    Q = lambda y, z, t, r: [(-y, ZB - 4), (y, ZB - 4), (y, z, r), (y - 2.6, z + 3.4, r - .3), (-y + 2.6, z + 3.4, r - .3), (-y, z, r)]; cut(o, prism_yz('c', Q(9.3, .8, 0, 3.0), PH, M1 - 1.7, M1 + 4)); fin(o, .32, 2, 30); L = [o]
    p = prism_yz('plate', [(y, max(z, ZB + .1), *r) for y, z, *r in Q(9.05, .7, 0, 2.9)], PO, M1 - 1.9, M1 - .25); cut(p, prism_yz('c', [(-7.7, ZB + 1.3, .5), (7.7, ZB + 1.3, .5), (7.7, .2, 2.4), (5.6, 2.9, 2.3), (-5.6, 2.9, 2.3), (-7.7, .2, 2.4)], PO, M1 - .5, M1 + 3)); L.append(fin(p, .22, 2, 30))
    # 갈퀴
    x = prism('ext', [(115.6, .1, .4), (133.9, .1, .8), (133.9, 3.9, .8), (118.4, 3.9, .4), (115.6, 3.0, .4)], ST, -W - .12, -W + 3); cut(x, prism('c', [(127, 1.0, .5), (132.6, 1.0, .5), (132.6, 3.0, .5), (127, 3.0, .5)], ST, -W - 3, -W + .5)); L.append(fin(x, .22, 2)); return L + sights()


def prism_yz(n, P, m, m0, m1, seg=8): return bar(n, P, m, m0, m1, seg)


def sights():
    """앞 가늠쇠와 뒤 가늠자. 1인칭에서 가장 가까이 보인다"""
    f = prism('fs', [(13.0, ZT - 1.0), (13.0, ZT + .5, .4), (16.8, ZT + 6.0, .8), (20.2, ZT + 6.0, .4), (21.0, ZT - 1.0)], PO, -2.0, 2.0); fin(f, .22, 2); L = [f]
    d = lathe('fd', [(20.3, 0), (20.3, 1.45), (20.75, 1.45), (20.75, 0)], PA, at=(0, 0, ZT + 3.7), seg=36); L.append(weighted(d))
    r = prism('rs', [(168.6, ZT - 1.2), (168.6, ZT + 1.6, .6), (172.2, ZT + 6.1, 1.0), (181.6, ZT + 6.1, .5), (182.6, ZT + .4, .5), (182.6, ZT - 1.2)], PO, -11.0, 11.0)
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
    h = bar('hood', [(-11.9, .5), (-11.9, 6.6, .4), (-10.7, ZT - .3, .7), (8.55, ZT - .3, .5), (8.55, -7), (-8.4, -7), (-8.4, .5)], ST, 85.7, 108.8); join(h, bar('hood2', [(-6.6, 2), (-6.6, ZT - .3, .5), (6.6, ZT - .3, .5), (6.6, 2)], ST, 108, 114.4)); cut(h, lathe('c', [(80, 4.6), (95, 4.6), (95.5, 5.0), (120, 5.0)], ST, seg=40)); join(h, prism('lug', [(88, -5), (88, -11, 2), (98, -14.4, 2), (106, -8)], ST, -6, 6)) ; fin(h, .28, 2); return L + [h]


def tip(m0): o = lathe('tip', [(m0, 4.55), (m0, 5.9), (m0 + .9, 6.9), (11.0, 6.9), (11.0, 4.55), (m0, 4.55)], ST, seg=72); return weighted(o)


def comp():
    """길게 나온 총열 끝에 씌운 보정기. 슬라이드 단면을 따라간다"""
    a, c = -34.6, .4; P = [(-W, -11.6, 2.4), (-8.0, -17.6, 2.6), (8.0, -17.6, 2.6), (W, -11.6, 2.4), (W, ZT, 2.2), (-W, ZT, 2.2)]; o = bar('comp', P, AN, a, c)
    cut(o, prism('c', [(a - 2, -8), (a - 2, -30), (a + 12, -30), (a + 9.5, -17.6), (a + .0, -9.6)], AN, -30, 30)); cut(o, lathe('c', [(a - 5, 7.2), (c + 3, 7.2)], AN, seg=64))
    for q in (a + 6.0, a + 16.4):                                                                  # 위로 트인 큰 구멍 둘과 옆 구멍
        cut(o, prism('c', [(q, 3.4, 1.0), (q + 6.2, 3.4, 1.0), (q + 7.4, 22), (q + 1.2, 22)], AN, -8.1, 8.1)); cut(o, prism('c', [(q + .2, -4.0, 1.6), (q + 5.4, -4.0, 1.6), (q + 6.4, 4.0, 1.6), (q + 1.2, 4.0, 1.6)], AN, -30, 30))
    for i in range(3):
        for e in (-1, 1): cut(o, rib(c - 2.6 - 2.3 * i, 1.3, W, -30, ZT - 2.2, .6, AN, e))
    fin(o, .4, 2, 28); L = [o]
    for q in (a + 26.4,): L += pin(q, -11.0, 1.9, W - .5, ST, 0)
    # 안쪽 총열: 구멍 자리에서 비스듬히 뚫려 있다
    t = lathe('btip', [(-37, 4.55), (-37, 6.4), (-36.4, 7.0), (11.0, 6.9), (11.0, 4.55), (-37, 4.55)], ST, seg=64)
    for q in (a + 7.4, a + 17.8): cut(t, prism('c', [(q, 2), (q + 4.4, 2), (q + 4.4, 20), (q, 20)], ST, -4.2, 4.2))
    return L + [fin(t, .2, 2, 34)]


# ───────── 손잡이틀 ─────────
def pads(zc, rows=3, dz=2.75, da=2.35, half=14.0, tiltk=.30):
    """앞면을 감싸는 작은 네모 돌기들. 손잡이 겉면을 따라 둘레 길이로 고르게 놓는다"""
    F = [curve(GRIP, k) for k in range(1, 6)]
    def pt(z, a, g):
        mf, mr, w, nf, nr = [f(z) for f in F]; mf -= fingers(z) + g; w += g; c, h = (mf + mr) / 2, (mr - mf) / 2; return Vector((-(c - h * abs(cos(a)) ** (2 / nf)), math.copysign(w * abs(sin(a)) ** (2 / nf), a), z + tiltk * h * (1 - abs(cos(a)) ** (2 / nf))))
    A = np.linspace(0, 1.45, 400); D = np.r_[0, np.cumsum([(pt(zc, A[i + 1], 0) - pt(zc, A[i], 0)).length for i in range(399)])]; an = lambda d: math.copysign(float(np.interp(abs(d), D, A)), d); n = int(half / da); L = []
    for r in range(rows):
        z1 = zc + dz * (rows / 2 - r); z0 = z1 - dz
        for k in range(-n, n + 1):
            q = lambda g, e: [pt(z, an(d), g) for z, d in [(z1 - e, k * da - da / 2 + e), (z1 - e, k * da), (z1 - e, k * da + da / 2 - e), (z0 + e, k * da + da / 2 - e), (z0 + e, k * da), (z0 + e, k * da - da / 2 + e)]]; L.append(loft('pad', [q(-.5, .28), q(.30, .28), q(.48, .5)], PO))
    o = group('pads', L); return [smooth(o, 30)]


def frame():
    top = ZB - .25; zb = RAILZ; o = bar('dust', [(-W, top, .3), (W, top, .3), (W, -14.9, .9), (10.8, -16.8, .6), (-10.8, -16.8, .6), (-W, -14.9, .9)], PO, 2.2, 74)
    # 앞 아래 레일: 규격 단면, 홈 하나
    r = bar('rail', [(-7.8, zb, .3), (7.8, zb, .3), (10.6, zb + 2.75, .3), (10.6, zb + 3.4, .3), (7.9, zb + 6.0), (7.9, zb + 8), (-7.9, zb + 8), (-7.9, zb + 6.0), (-10.6, zb + 3.4, .3), (-10.6, zb + 2.75, .3)], PO, 3.2, 58.0); cut(r, box('c', 18.8, 24.03, -30, 30, zb - 5, zb + 3.0, PO)); join(o, r); cut(o, prism('c', [(0, -40), (0, -18.6), (3.0, -18.6), (5.6, zb - .1), (5.6, -40)], PO, -30, 30))
    # 방아쇠 위의 넓은 틀. 앞은 턱이 져서 레일로 이어진다
    n = prism('neck', [(52.6, top), (53.0, -18.0, 3), (56.6, -23.4, 3), (64, -25.4, 6), (118, -25.4), (136, -25.4), (136, top)], PO, -W, W, 8); fin(n, 1.3, 3, 40); join(o, n)
    G = [(56, -18), (59, -24.0, 4), (67.6, -25.2, 6), (73.6, -31.0, 6), (74.2, -39.0, 12), (72.4, -46.6, 14), (71.0, -54.0, 1.0), (111, -54.0, 14), (121.0, -52.0, 8), (127.6, -47.6, 5), (140, -46), (140, -18)]; g = prism('guard', G, PO, -5.9, 5.9, 9); fin(g, 1.3, 3, 40); join(o, g); h = handle('grip', GRIP, PO, -121, top, 150, 72, fingers); join(o, h)
    cut(o, prism('c', [(100, BL_(100)), (260, BL_(260)), (260, -170), (100, -170)], PO, -40, 40))      # 바닥
    # 속: 슬라이드 통로, 탄창 구멍, 방아쇠 자리
    cut(o, box('c', 1, 60, -9.9, 9.9, -15.2, 0, PO)); cut(o, box('c', 1, 60, -6.9, 6.9, -18.9, 0, PO)); cut(o, bar('c', [(-9.4, -15.0, 1), (9.4, -15.0, 1), (9.4, 0), (-9.4, 0)], PO, 60, 178))
    I = [(78.0, -25.2, 5), (114.0, -25.0, 8), (121.6, -30.4, 8), (121.2, -39.6, 10), (111.0, -49.3, 13), (78.0, -49.3, 9)]; cut(o, prism('c', I, PO, -30, 30, 10)); cut(o, box('c', 98, 121, -4.2, 4.2, -34, -8, PO)); cut(o, handle('c', MAGT(.45), PO, -150, -8, 8, 48)); cut(o, handle('c', [(-122, 157.0, 200.6, 12.6, 4, 4), (-112, 155.8, 197.0, 12.0, 4.4, 4), (-103, 153.4, 190.0, 11.0, 5, 5)], PO, -122, -103, 6, 48))
    # 옆의 얕은 자리들: 분해 걸쇠, 탄창 단추, 슬라이드 멈치 아래 턱, 슬라이드 밑 틈
    for e in (-1, 1): cut(o, prism('c', [(82.4, -11.4, 2), (93.0, -11.4, 4), (97.4, -19.6, 4), (95.0, -24.0, 3), (87.4, -24.0, 3), (83.2, -17, 6)], PO, e * (W - .75), e * 30)); cut(o, prism('c', [(86.6, -13.6, .4), (90.6, -13.6, .4), (92.4, -21.6, .4), (88.4, -21.6, .4)], PO, e * (W - 3.2), e * 30)); cut(o, prism('c', [(74, -9), (82, -11.3, 2), (94.6, -11.3, .3), (94.8, -9)], PO, e * 11.0, e * 30))
    cut(o, prism('c', [(128.0, -39.5, 1), (133.8, -39.1, 1), (135.9, -48.7, 1), (130.0, -49.5, 1)], PO, 12.6, 30)); cut(o, prism('c', [(126.6, -15.8), (131, -9), (143, -9), (144.8, -15.8), (142.6, -18.8, 1.2), (129.4, -19.2, 1.2)], PO, W - .9, 30))
    L = [weighted(bevel(o, .34, 2, 33))]; kw = dict(z0=-113, z1=-20, N=110, K=72, front=fingers)
    # 무늬: 옆판, 앞면의 격자 세 칸, 뒷면
    for e in (-1, 1): L.append(patch('gt', GRIP, [(139.2, -46.8, 2.4), (166.8, -43.0, 3), (172.4, -54.4, 30), (183.6, -75, 40), (195.8, -97.4, 2.4), (161.6, -100.2, 2)], PT, e * 6, e * 30, .32, 8, .16, **kw))
    for z in (-62.4, -80.4, -98.0): L += pads(z)
    L.append(patch('gb', GRIP, [(gm(.8, -48), -48), (240, -48), (240, -97), (gm(.8, -97), -97)], PT, -8.2, 8.2, .3, 4, .16, **kw))
    for i in range(6): y = -4.0 + 1.6 * i; L.append(fin(prism('gs', [(73.0, -31.6), (73.75, -39.0, 12), (71.9, -46.8, 14), (70.7, -52.4), (74, -52.4), (76, -39), (75, -31.6)], PO, y - .45, y + .45, 8), .2, 2))
    # 핀, 유도봉, 틀 속의 강철 레일
    L += pin(107.0, -20.4, 2.1, 12.9, PO, 0, .05) + pin(111.2, -14.0, 1.3, W + .05, PO, 0, .1) + pin(174.6, -35.4, 1.4, 8.1, PO, 0, .15); L.append(weighted(lathe('rod', [(2.8, 0), (2.8, 3.3), (3.4, 4.0), (84, 4.0), (84, 0)], PO, at=(0, 0, RODZ), seg=36)))
    for e in (-1, 1):
        for a, c in ((92, 100), (160, 170)): L.append(fin(box('fr', a, c, e * 8.6, e * 10.9, -8.7, -6.6, ST), .2)); L.append(box('fr', a, c, e * 8.6, e * 9.7, -14, -7.0, ST))
    L.append(fin(prism('block', [(84, -14.9), (84, -8.4, 1), (92, -6.8, 1), (104, -6.8, 1), (106, -14.9)], ST, -8.4, 8.4), .3))
    # 분해 걸쇠(양옆), 탄창 멈치 단추
    for e in (-1, 1):
        c = prism('tdl', [(86.8, -13.8, .4), (90.4, -13.8, .4), (91.4, -17.8, .4), (87.8, -17.8, .4)], ST, e * 8, e * (W + .5)); [cut(c, box('c', 80, 96, *sorted((e * (W + .05), e * 30)), -14.9 - 1.0 * i, -14.45 - 1.0 * i, ST)) for i in range(3)]; L.append(fin(c, .14, 2))
    q = prism('mrel', [(128.4, -40.0, .8), (133.4, -39.6, .8), (135.4, -48.2, .8), (130.4, -49.0, .8)], PO, 8, 15.6)
    for i in range(4): a = 129.9 + 1.05 * i; cut(q, prism('c', [(a, -36), (a + .45, -36), (a + .45 + 3.4, -52), (a + 3.4, -52)], PO, 15.1, 30))
    L.append(fin(q, .3, 2)); return L


def catch():
    """왼쪽 옆의 슬라이드 멈치: 세로로 짧고 가로줄이 있는 손잡이"""
    o = prism('stop', [(108.0, -11.0, .6), (133.0, -10.5), (133.0, -13.4), (108.0, -13.8, .6)], PH, W - 3.6, W - 2.2); join(o, prism('tab', [(131.2, -10.5, 1.0), (140.2, -10.4, 1.8), (142.4, -12.6, 1.8), (140.6, -14.9, 1.6), (133.0, -14.9, 1.8)], PH, W - 3.4, W + 2.5)); [cut(o, box('c', 120, 150, W + 2.0, 30, -11.9 - 1.2 * i, -11.35 - 1.2 * i, PH)) for i in range(3)]; return [fin(o, .24, 2)]


def trigger():
    """앞으로 휜 방아쇠와 가운데의 안전 혀"""
    P = [(105.4, -16), (107.0, -27.4, 8), (107.4, -35.0, 14), (104.8, -41.8, 12), (100.0, -47.4, 1.0), (102.2, -48.7, 1.2), (107.4, -46.6, 8), (112.4, -40.8, 14), (116.2, -36.4, 4), (120.4, -32.6, 1.4), (118.4, -25, 6), (115.4, -16)]; o = prism('trig', P, PO, -3.7, 3.7, 10); cut(o, prism('c', [(95, -28), (108.6, -28), (109.4, -35, 12), (106.8, -41.4, 8), (103.4, -45.4), (92, -40)], PO, -1.5, 1.5)); fin(o, .8, 3, 28)
    s_ = prism('safe', [(107.2, -27.6), (105.0, -30.6, 4), (105.4, -35.4, 12), (102.6, -41.4, 8), (99.6, -45.0, .6), (101.8, -46.6, .6), (107.0, -42.0, 8), (110.0, -35, 10), (110.0, -27.6)], PO, -1.2, 1.2, 8); return [o, fin(s_, .4, 2, 28)]


# ───────── 탄창 ─────────
MK = .37                                                                                           # 탄창이 기운 정도


def MAGT(g=0.):
    """탄창통: 손잡이 기울기를 따라 내려간다"""
    return [(z, 121.0 + (-z - 14) * MK - g, 155.0 + (-z - 14) * MK + g, 11.0 + g, 5, 6) for z in (-14, -60, -122, -230)]


def mag(n):
    ext = 0 if n == 17 else 76; dm = ext * MK; B = lambda m0, d: (m0 + dm, BL_(m0) - ext + d); o = handle('mtube', MAGT(), PO, -124 - ext, -13.0, 40, 64); sl = lambda z, r: 121.0 + (-z - 14) * MK + r
    cut(o, prism('c', [(100, -5), (124.6, -12.8), (149.6, -15.2), (190, -18.0), (190, 10), (100, 10)], PO, -30, 30)); cut(o, handle('c', [(z, sl(z, 1.6), sl(z, 32.4), 8.3, 6, 7) for z in (-10, -60)], PO, -52, -4, 6, 48)); cut(o, prism('c', [B(100, -.9), B(260, -.9), B(260, -90), B(100, -90)], PO, -30, 30))
    for i in range(14 if n > 17 else 6): z = -46 - 9.4 * i; mr = sl(z, 34.0); cut(o, lathe('c', [(mr - 2, 1.5), (mr + 4, 1.5)], PO, at=(0, 0, z), seg=20))
    for e in (-1, 1): cut(o, prism('c', [(sl(-30, 8), -30, 1.2), (sl(-30, 14), -30, 1.2), (sl(-98 - ext, 14), -98 - ext, 1.2), (sl(-98 - ext, 8), -98 - ext, 1.2)], PO, e * 10.55, e * 20))
    fin(o, .4, 2, 36); L = [o]; f = prism('foll', [(123.2, -15.2, 2), (133.6, -14.0, 3), (148.2, -16.2, 2), (151.6, -28), (127.6, -28)], PO, -7.8, 7.8); L.append(fin(f, .6, 2))
    # 바닥판: 앞은 손가락이 걸리게 조금 나온다
    if n == 17: p = prism('floor', [(*B(152.6, -.8), .8), (*B(197.6, -.8), 1.0), (*B(198.6, -2.4), 1.4), (*B(197.8, -7.0), 2.0), (*B(155.4, -7.2), 2.4), (*B(151.6, -3.6), 1.6)], PO, -13.8, 13.8, 6)
    else: p = prism('floor', [(*B(152.6, 1.0), 1.0), (*B(192.0, 1.0), 1.0), (*B(195.6, -5.4), 2.0), (*B(193.6, -9.4), 2), (*B(154.4, -9.8), 2.2), (*B(151.2, -6.4), 1.6)], PO, -13.8, 13.8, 6)
    rnd(p, 13.8); fin(p, .9, 3, 30); return L + [p]


def build():
    G = {}; G['body'] = dict(main=frame(), bolt=slide(), optplate=optplate(), barrel=barrel(), trigger=(trigger(), (-107.0, 0, -20.4)), catch=(catch(), (-110.0, 0, -12.4)), rounds=case(19.1, 4.95, 4.82, 4.98))
    G['front/std'] = dict(main=[tip(0)]); G['front/long'] = dict(main=comp()); G['mag/17'] = dict(main=mag(17)); G['mag/33'] = dict(main=mag(33)); return G
