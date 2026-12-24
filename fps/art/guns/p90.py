"""P90 형식 불펍 기관단총 (게임용 겉모습만). 치수는 공개 왼쪽 옆모습 사진에서 잰 값(전체 길이 500mm 기준). m 은 기본 총열 끝에서 뒤로 잰 mm. 규격은 SPEC.md"""
from kit import *
from m870 import settle
NAME = 'P90 기관단총'; DEFAULT = dict(front='std', mag='50')
AN, PH, ST, PO, PT, PA, RU, BR, CO, OD, SL = 'anod', 'phos', 'steel', 'poly', 'polytex', 'paint', 'rubber', 'brass', 'copper', 'olive', 'magal'
RY = lambda d: Matrix.Rotation(radians(d), 3, 'Y'); RZ = lambda d: Matrix.Rotation(radians(d), 3, 'Z'); RX = lambda d: Matrix.Rotation(radians(d), 3, 'X')
MB, MT, MF, MR, WM = 17.0, 37.6, 71.0, 323.0, 22.0                                                 # 탄창 바닥과 윗면 높이, 앞뒤 끝, 반너비
TM, HI, LO, ZR, ZS = 309.5, 26.8, 20.4, 86.0, 88.0                                                  # 회전판 가운데, 몸통의 넓은 곳과 좁은 곳 반너비, 윗레일 높이, 조준선
SOCKETS = {'optic': (99.4, 0, ZR), 'optic0': (79.4, 0, ZR), 'optic1': (121.4, 0, ZR), 'irons': (163, 0, ZS), 'eject': (312, 0, -85.6), 'grip': (187, 0, -38), 'gripend': (226, 0, -78), 'trigger': (141.0, 0, -36), 'maggrab': (296, 0, 27.4), 'butt': (476.1, 0, -20), 'magtilt': (66, 0, 27.4)}
for _k, _m in (('std', 14), ('long', -130), ('short', 22)): SOCKETS.update({f'front/{_k}:muzzle': (_m, 0, 0), f'front/{_k}:right': (101.4, -30.0, 61.8), f'front/{_k}:left': (101.4, 30.0, 61.8), f'front/{_k}:hold': (128, 0, -100.3), f'front/{_k}:grip': (84, 0, -42), f'front/{_k}:gripend': (119, 0, -82)})
def fin(o, w=.4, seg=2, ang=32): return weighted(bevel(o, w, seg, ang))
def turn(o, d): o.data.transform(Matrix.Rotation(radians(d), 4, 'X')); return o
def flow(P, seg=12):
    """(m, z, k) 조절점을 둥근 곡선으로 잇는다. k 는 0(각진 모서리)~1(이웃 가운데까지 이어지는 매끈한 곡선)"""
    O = []; n = len(P)
    for i in range(n):
        a = Vector(P[i][:2]); k = P[i][2] if len(P[i]) > 2 else 1; u, v = (Vector(P[i - 1][:2]) - a) * k / 2, (Vector(P[(i + 1) % n][:2]) - a) * k / 2
        if k == 0 or u.length < 1e-6: O.append(tuple(a)); continue
        w = pi - u.angle(v); c = max(1, int(math.ceil(seg * w / (pi / 2)))); O += [tuple(a + u * (1 - t) ** 2 + v * t ** 2) for t in [j / c for j in range(c + (k < .995))]]
        if k < .995: O.append(tuple(a + v))
    return [p for i, p in enumerate(O) if (Vector(p) - Vector(O[i - 1])).length > 1e-3]
def off_(P, d):
    """닫힌 단면을 바깥으로 d 만큼"""
    A = np.array(P, float); u = A - np.roll(A, 1, 0); v = np.roll(A, -1, 0) - A; u /= np.maximum(1e-9, np.hypot(*u.T))[:, None]; v /= np.maximum(1e-9, np.hypot(*v.T))[:, None]; q = np.c_[u[:, 1] + v[:, 1], -u[:, 0] - v[:, 0]]; q /= np.maximum(1e-9, np.hypot(*q.T))[:, None]; s = np.sign(np.sum(A[:, 0] * np.roll(A[:, 1], -1) - np.roll(A[:, 0], -1) * A[:, 1])); return [tuple(p) for p in A + q * s * d]
def thru(P, n=5, closed=True):
    """사진에서 읽은 점들을 그대로 지나는 매끈한 곡선"""
    A = np.array(P, float); N = len(A); O = []
    for i in range(N if closed else N - 1):
        q = [A[(i + k) % N] if closed else A[min(max(i + k, 0), N - 1)] if 0 <= i + k < N else 2 * A[0] - A[1] if i + k < 0 else 2 * A[-1] - A[-2] for k in (-1, 0, 1, 2)]; t = np.r_[0, np.cumsum(np.maximum(1e-3, np.hypot(*np.diff(q, axis=0).T)) ** .5)]
        for u in np.linspace(t[1], t[2], n, endpoint=False): a = [q[j] + (q[j + 1] - q[j]) * (u - t[j]) / (t[j + 1] - t[j]) for j in range(3)]; b = [a[j] + (a[j + 1] - a[j]) * (u - t[j]) / (t[j + 2] - t[j]) for j in range(2)]; O.append(tuple(b[0] + (b[1] - b[0]) * (u - t[1]) / (t[2] - t[1])))
    return O + ([] if closed else [tuple(A[-1])])
def both(P): return [(a, *r) for a, *r in P] + [(-a, *r) for a, *r in reversed(P)]
def sgn(v, e): return math.copysign(abs(v) ** e, v)


def sdf(X, Q):
    """점들에서 다각형까지의 거리. 안쪽이 양수"""
    X = np.asarray(X, float); D = np.full(len(X), 1e9); c = np.zeros(len(X), bool); A = np.asarray(Q, float)
    for a, b in zip(A, np.roll(A, -1, 0)):
        e = b - a; l = e @ e
        if l < 1e-9: continue
        t = np.clip(((X - a) @ e) / l, 0, 1); D = np.minimum(D, np.hypot(*(X - a - t[:, None] * e).T)); h = (a[1] > X[:, 1]) != (b[1] > X[:, 1]); c ^= h & (X[:, 0] < a[0] + (X[:, 1] - a[1]) * (e[0] / e[1] if e[1] else 0))
    return np.where(c, D, -D)


def slab(n, outer, holes, W, rd, mt, loops=5, gap=9, grid=13, lines=()):
    """둥근 판: 옆모습(구멍 포함)을 반너비 W 로 세우고 가장자리를 rd 만큼 둥글린다. W 와 rd 는 수나 함수(m 배열, z 배열). lines 는 너비가 꺾이는 자리를 따라 더 촘촘히 놓을 점"""
    from scipy.spatial import cKDTree
    from mathutils.geometry import delaunay_2d_cdt
    fW = W if callable(W) else (lambda a, b: np.full(len(a), float(W))); fr = rd if callable(rd) else (lambda a, b: np.full(len(a), float(rd))); L = []
    for P in [outer] + list(holes):
        Q = []
        for i in range(len(P)):
            a, b = np.array(P[i]), np.array(P[(i + 1) % len(P)]); k = max(1, int(math.ceil(np.hypot(*(b - a)) / gap)))
            if np.hypot(*(b - a)) > 1e-3: Q += [tuple(a + (b - a) * j / k) for j in range(k)]
        s = sum(Q[i][0] * Q[(i + 1) % len(Q)][1] - Q[(i + 1) % len(Q)][0] * Q[i][1] for i in range(len(Q))); L.append(Q if (s > 0) == (not L) else Q[::-1])     # 바깥은 반시계, 구멍은 시계 방향: 왼쪽이 늘 안쪽이다
    F = np.concatenate([np.concatenate([np.linspace(P[i], P[(i + 1) % len(P)], max(2, int(np.hypot(*(np.array(P[(i + 1) % len(P)]) - P[i])) / .25) + 1), endpoint=False) for i in range(len(P))]) for P in L]); T = cKDTree(F)
    def inside(q):
        q = np.atleast_2d(q); c = np.zeros(len(q), int)
        for P in L:
            A = np.array(P); B = np.roll(A, -1, 0)
            for a, b in zip(A, B): h = (a[1] > q[:, 1]) != (b[1] > q[:, 1]); c += h & (q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / (b[1] - a[1] if b[1] != a[1] else 1e-9) + a[0])
        return c % 2 == 1
    V_, E_ = [], []
    for k in range(loops + 1):
        for P in L:
            A = np.array(P); d = np.minimum(fr(A[:, 0], A[:, 1]), fW(A[:, 0], A[:, 1])) * (1 - cos(pi / 2 * k / loops)); u = A - np.roll(A, 1, 0); v = np.roll(A, -1, 0) - A; u /= np.hypot(*u.T)[:, None]; v /= np.hypot(*v.T)[:, None]; N1 = np.c_[-u[:, 1], u[:, 0]]; N2 = np.c_[-v[:, 1], v[:, 0]]; q = N1 + N2; q /= np.hypot(*q.T)[:, None]; X = A + q * (d / np.maximum(.5, (q * N1).sum(1)))[:, None]; ok = np.ones(len(X), bool) if k == 0 else (T.query(X)[0] > d - .03) & inside(X); base = len(V_); ix = {}
            for i in range(len(X)):
                if ok[i]: ix[i] = len(V_); V_.append((*X[i],))
            for i in ix:
                j = (i + 1) % len(X)
                if j in ix: E_.append((ix[i], ix[j]))
    lo, hi = F.min(0), F.max(0); g = np.array([(a, b) for a in np.arange(lo[0], hi[0], grid) for b in np.arange(lo[1], hi[1], grid)]); g = g[inside(g)]; dg = T.query(g)[0]; g = g[dg > fr(g[:, 0], g[:, 1]) + grid * .3]
    if len(lines): e = np.array(lines); e = e[inside(e)]; e = e[cKDTree(np.array(V_)).query(e)[0] > .9]; g = g[cKDTree(e).query(g)[0] > grid * .4]; V_ += [tuple(p) for p in e]
    V_ += [tuple(p) for p in g]
    R_ = delaunay_2d_cdt([Vector(p) for p in V_], E_, [], 0, 1e-5); P2 = np.array([tuple(p) for p in R_[0]]); tri = np.array([t for t in R_[2]]); cen = P2[tri].mean(1); tri = tri[inside(cen)]; w_ = fW(P2[:, 0], P2[:, 1]); r_ = np.minimum(fr(P2[:, 0], P2[:, 1]), w_); dd = np.minimum(T.query(P2)[0], r_); dd[dd < 1e-3] = 0; y = w_ - r_ + np.sqrt(np.maximum(0, r_ ** 2 - (r_ - dd) ** 2))
    K = len(P2); v = [(-a, t, b) for (a, b), t in zip(P2, y)] + [(-a, -t, b) for (a, b), t in zip(P2, y)]; f = [tuple(t) for t in tri] + [tuple(t[::-1] + K) for t in tri]; cnt = {}
    for t in tri:
        for i in range(3): e = (int(t[i]), int(t[(i + 1) % 3])); s = tuple(sorted(e)); cnt[s] = None if s in cnt else e
    f += [(e[0], e[0] + K, e[1] + K, e[1]) for e in cnt.values() if e]; o = obj(n, v, f, mt)
    # 계산으로 구한 매끈한 법선을 점마다 적어 둔다 (settle 이 쓴다)
    D = lambda X: np.min([sdf(X, L[0])] + [-sdf(X, P) for P in L[1:]], 0); X = np.array([(-q.co.x, q.co.z) for q in o.data.vertices]); h = 1.2; gr = lambda q: np.stack([(q(X + [h, 0]) - q(X - [h, 0])) / (2 * h), (q(X + [0, h]) - q(X - [0, h])) / (2 * h)], 1); gd = gr(D); gd /= np.maximum(.3, np.hypot(*gd.T))[:, None]; gw = gr(lambda X: fW(X[:, 0], X[:, 1])); r_ = np.minimum(fr(X[:, 0], X[:, 1]), fW(X[:, 0], X[:, 1])); c = np.clip(1 - np.maximum(D(X), 0) / r_, 0, 1); t = np.sqrt(1 - c * c); sg = np.sign([q.co.y for q in o.data.vertices]); o.data.attributes.new('an', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.stack([gd[:, 0] * c + gw[:, 0] * t, t * sg, -gd[:, 1] * c - gw[:, 1] * t], 1).astype(np.float32).ravel()); return o


def many(n, prof, at, m, a0=0, a1=360, k=10):
    """같은 회전체를 y 축으로 눕혀 여러 자리에 놓는다. prof: (y, 반지름), at: (m, z)"""
    v, f = [], []; full = a1 - a0 >= 360; c = k if full else k + 1
    for a, z in at:
        b = len(v)
        for y, r in prof: v += [(-a + r * cos(radians(a0 + (a1 - a0) * j / k)), y, z + r * sin(radians(a0 + (a1 - a0) * j / k))) for j in range(c)]
        f += [(b + i * c + j, b + i * c + (j + 1) % c, b + (i + 1) * c + (j + 1) % c, b + (i + 1) * c + j) for i in range(len(prof) - 1) for j in range(k)]
    me = bpy.data.meshes.new('GEO-' + n); me.from_pydata(v, [], f); me.validate(); o = bpy.data.objects.new('GEO-' + n, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat(m)); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return o


def screw(m, y, z, r, mt=ST, slot=20, h=1.0):
    e = 1 if y > 0 else -1; o = lathe('scr', [(y - e * 3, 0), (y - e * 3, r), (y + e * h * .6, r), (y + e * h, r * .82), (y + e * h, 0)], mt, at=(-m, 0, z), axis='y', seg=24)
    if slot is not None: cut(o, box('c', m - r * 1.4, m + r * 1.4, y + e * (h - .7), y + e * 5, z - r * .15, z + r * .15, mt, RY(slot)))
    return weighted(o)


def plate(n, P, m, z0, z1, seg=6):
    """위에서 본 모양 (m, y[, r]) 을 z0..z1 로 세운다"""
    Q = fillet(P, seg); k = len(Q); v = [(-a, b, z0) for a, b in Q] + [(-a, b, z1) for a, b in Q]; return obj(n, v, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], m)


# ── 몸통 ───────────────────────────────────────────────
OUT = [(31.2, -11.6), (23.4, -22.4), (27.5, -62.0), (28.2, -62.3), *thru([(35.4, -62.2), (38.0, -61.2), (39.2, -58.4), (38.9, -50.6), (40.6, -45.2), (44.0, -41.4), (48.6, -39.9)], 3, False), *thru([(61.0, -39.9), (66.0, -42.2), (69.6, -46.4), (70.6, -51), (71.4, -59), (73.6, -68), (77.4, -77), (82.8, -84.4), (90, -90.8), (99, -96.2), (108, -99.2), (118, -100.4)], 4, False), *thru([(146.0, -100.4), (148.8, -99.0), (149.5, -96.0), (145.0, -79.6), (143.8, -73.0), (145.2, -68.6), (148.6, -65.4), (153.4, -64.1)], 4, False), *thru([(166, -64.1), (170.6, -65.6), (175, -69.4), (181, -76.2), (189, -83.0), (199, -89.2), (210, -94.4), (222, -98.0), (236, -99.8), (244, -100)], 4, False), (279.4, -100), (280.2, -99.4), (283.0, -94.4), (284.0, -93.6), (338, -76.2), (342.4, -75.2), (346.6, -75.2), (350.4, -76.4), (353.6, -78.4), (357.6, -79.3), (474, -79.3), (474, 38.6), (331, 38.6), (328.4, 38.0), (325.2, 35.0), (324.6, 33.6), (324.6, 15.2), (198.6, 15.2), (198.6, 1.2), (163.4, 1.2), (163.4, -11.6)]
THUMB = thru([(210.3, -35.4), (211.8, -28.0), (216, -22.4), (222, -19.4), (229, -18.7), (243, -18.7), (257, -18.7), (265, -20.2), (272, -24.6), (277, -31.0), (279.4, -39.4), (278.4, -48.6), (274, -56.8), (266.6, -62.4), (257, -64.6), (248, -63.2), (240, -59.6), (230, -54.8), (220.4, -50.2), (213.8, -44.4)], 4)
TRIG = thru([(100.0, -44), (101.0, -37), (105.0, -31.6), (110.8, -29.0), (114.4, -24.4), (120, -20.8), (128, -19.4), (138, -19.0), (150, -19.0), (157.6, -21.2), (162.4, -27.0), (163.6, -34.4), (162.0, -42.6), (158.8, -48.4)], 4, False) + [(158.6, -56.3), (131.0, -56.3)] + thru([(127.6, -56.6), (122.6, -59.0), (115.6, -60.0), (108.4, -58.2), (103.0, -53.4), (100.6, -48.6)], 4, False)
HIGH = fillet([(163.4, 60), (163.4, -16.6, 1.5), (347.4, -16.6, 7), (347.4, -120), (520, -120), (520, 60)], 5)
NUT = [(29, -29), (77.5, -28), (118, -80), (191.5, -28.5), (212.5, -74.6), (271, -79), (353.6, -58.4), (427, -66), (399, 16.4), (459.6, 11)]
ease = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1))


def width(m, z):
    """위쪽 띠와 개머리판은 넓고, 손잡이 쪽은 한 단 좁다. 개머리판 가운데에는 옅은 골이 있다"""
    s = ease((sdf(np.stack([m, z], 1), HIGH) + 3.2) / 4.6); low = LO - 3.2 * ease((44 - m) / 8) - 2.4 * ease((-z - 46) / 40); groove = .5 * np.exp(-((z + 13.4) / 2.6) ** 2) * ease((m - 352) / 14) * ease((462 - m) / 12); return low + (HI - low) * s - groove


def soft(m, z):
    """가장자리 둥글기"""
    low = np.interp(m, [20, 40, 66, 270, 300, 340, 352], [3.2, 4.0, 9.0, 9.0, 6.0, 4.0, 5.0]); k = ease((z + 32) / 8) * (m > 90) * (m < 300); low = low + (2.2 - low) * k; top = np.interp(m, [324, 330, 350, 430, 474], [2.2, 6.0, 9.0, 16.0, 16.0]); return low + (top - low) * ease((z + 14) / 6)


def shell():
    """플라스틱 몸통과 고무 받침"""
    E = [(m, -16.6 + d) for d in (-3.4, -2.2, -1.1, 0, 1.4) for m in np.arange(166, 340, 7.)] + [(347.4 + d, z) for d in (-3.4, -2.2, -1.1, 0, 1.4) for z in np.arange(-66, -24, 6.)]
    for a in np.linspace(0, pi / 2, 5): E += [(340.4 + (7 + d) * sin(a), -23.6 + (7 + d) * cos(a)) for d in (-3.4, -2.2, -1.1, 0, 1.4)]
    E += [(m, -13.4 + d) for d in (-4.4, -2.2, 0, 2.2, 4.4) for m in np.arange(368, 470, 10.)]
    o = slab('shell', OUT, [THUMB, TRIG], width, soft, PT, lines=E, grid=12); bowl = lathe('bowl', [(2.6, 0), (2.6, 26.6), (3.4, 28.4), (5.2, 29.3), (15.2, 29.3), (15.2, 0)], PT, at=(-TM, 0, 0), axis='z', seg=96); join(o, bowl)
    cut(o, lathe('c', [(6.4, 24.6), (60, 24.6)], PT, at=(-TM, 0, 0), axis='z', seg=64)); cut(o, plate('c', [(318, -WM - .5), (318, WM + .5), (325.4, WM + .5, 2), (325.4, -WM - .5, 2)], PT, 15.6, 60)); cut(o, plate('c', [(MR - 4, -12.6), (MR - 4, 12.6), (MR + 9, 12.6, 3), (MR + 9, -12.6, 3)], PT, 27, 60))
    cut(o, prism('c', [(431.4, -73.2, 1.3), (458.6, -73.2, 1.3), (458.6, -70.2, 1.3), (431.4, -70.2, 1.3)], PT, -40, 40, 4)); q = box('c', -23, 23, -12.4, 12.4, -30, 30, PT); q.data.transform(Matrix.Translation((-312, 0, -80)) @ Matrix.Rotation(math.atan2(19.0, 57.4), 4, 'Y')); cut(o, q)                     # 멜빵 구멍과 아래 배출구
    for e in (-1, 1):
        cut(o, prism('c', [(320, 15.4), (351, 15.4, .8), (351, 29.6, .8), (320, 29.6)], PT, e * (HI - 2.0), e * 40)); H = []
        for m, z in NUT: y = float(width(np.array([m]), np.array([z]))[0]); H.append(lathe('c', [(e * (y - 1.7), 4.35), (e * (y + 6), 4.35)], PT, at=(-m, 0, z), axis='y', seg=6))
        cut(o, *H)
    cut(o, box('c', 470.0, 520, -40, 40, -120, 80, PT)); L = [settle(o, 34)]
    # 고무 받침: 뒤가 살짝 우묵하다
    rear = lambda z: 476.1 + 3.6 * ((z + 18) / 58) ** 2
    z0, z1 = -79.3, 38.6; R_ = []; zz = np.r_[z0 + 5.2 * (1 - np.cos(np.linspace(0, pi / 2, 6))), np.linspace(-68, 16, 8), z1 - 17 * (1 - np.sin(np.linspace(0, pi / 2, 9)))]; mm = np.full(len(zz), 470.); rr = soft(mm, zz); d = np.minimum(np.minimum(zz - z0, z1 - zz), rr); yy = width(mm, zz) - rr + np.sqrt(np.maximum(0, rr ** 2 - (rr - d) ** 2)); S_ = [(y, z) for y, z in zip(yy, zz)] + [(-y, z) for y, z in zip(yy[::-1], zz[::-1])]     # 몸통 뒤끝과 같은 단면
    for k, g in ((0, .1), (.55, .1), (.86, 1.0), (1, 3.0)): R_.append([(-(472.4 + (rear(z) - 472.4) * k), q, w) for (q, w), (_, z) in zip(off_(S_, -g), S_)])
    n = len(S_); L.append(weighted(obj('pad', [p for q in R_ for p in q], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(3) for j in range(n)] + [(3 * n + j, 3 * n + j + 1, 3 * n + n - 2 - j, 3 * n + n - 1 - j) for j in range(n // 2 - 1)] + [tuple(range(n))], RU))); L.append(fin(bar('plate', off_(S_, .45), PO, 469.8, 472.6), .3, 1, 40))
    f = plate('frame', [(-23.6, -14.0, 3), (-23.6, 14.0, 3), (23.6, 14.0, 3), (23.6, -14.0, 3)], PO, -2.4, 1.0); cut(f, plate('c', [(-21, -11.4, 2), (-21, 11.4, 2), (21, 11.4, 2), (21, -11.4, 2)], PO, -9, 9)); f.data.transform(Matrix.Translation((-312, 0, -83.4)) @ Matrix.Rotation(math.atan2(19.0, 57.4), 4, 'Y')); L.append(fin(f, .5, 1))
    for e in (-1, 1):
        for m, z in NUT: y = float(width(np.array([m]), np.array([z]))[0]); L += [weighted(lathe('nut', [(e * (y - 3), 3.6), (e * (y - .7), 3.6), (e * (y - .4), 3.2), (e * (y - .4), 2.2), (e * (y - .9), 2.0), (e * (y - .9), 1.7), (e * (y - .3), 1.5), (e * (y - .3), 0)], PH, at=(-m, 0, z), axis='y', seg=18))]
        q = prism('rel', [(323.6, 15.8, .8), (323.6, 29.2, .8), (339.4, 29.2, .8), (339.4, 15.8, .8)], SL, e * (HI - 3), e * (HI + 1.4)); [cut(q, box('c', 325.0 + 1.3 * i, 325.6 + 1.3 * i, e * (HI + .8), e * 40, 10, 40, SL)) for i in range(3)]; L.append(fin(q, .5, 1))                 # 탄창 멈치
    lid = lathe('well', [(5.4, 0), (5.4, 24.4), (6.6, 24.4), (6.6, 0)], ST, at=(-TM, 0, 0), axis='z', seg=48); cut(lid, box('c', TM - 26, TM + 26, -4.6, 4.6, 4, 9, ST)); L.append(fin(lid, .3, 1)); return L


# 총열 뭉치와 조준기 틀: 앞 기둥, 위 들보, 총열을 감싸는 아래 들보
CAGE = flow([(31.0, 78.8, .12), (50.2, 78.8, .3), (59, 70.4, .4), (80, 70.0, .5), (104, 71.8, .6), (139, 79.0, .3), (174.4, 79.6, .06), (187.6, 50.6, .2), (150.4, 51.6, .2), (103, 43.8, .4), (78, 40.8, .3), (72, 44.0, .5), (57.4, 44.0, .8), (57.4, 9.0, .8), (74, 8.2, .6), (81, 13.6, .5), (163.2, 13.6, .02), (163.2, -11.4, .02), (31.2, -11.4, .05), (31.2, 8.2, .1), (24.6, 8.2, .15), (24.8, 34), (28.2, 60)])
ARM = flow([(150.4, 51.8, .1), (140, 70, .3), (143, 79.4, .3), (174.4, 79.5, .06), (188.6, 49.0, .3), (197.0, 31, .9), (197.2, 1.8, .55), (164.4, 1.8, .03), (164.6, 24, .5)])


def cage():
    """앞 기둥과 뒤로 내려오는 팔이 탄창을 넘는 틀"""
    Wc = lambda m, z: np.interp(z, [-12, 14, 40, 62, 80], [21.4, 21.4, 19.4, 18.4, 16.4]) - 3.4 * ease((30.5 - m) / 6) * ease((z - 2) / 6); o = slab('cage', CAGE, [], Wc, 2.2, AN, loops=3, grid=14)
    for e in (-1, 1): a = prism('arm', ARM, AN, e * (WM + .7), e * (WM + 4.7)); join(o, a)
    join(o, prism('roof', [(151.4, 52.4), (143, 70), (146, 79.2), (174.2, 79.2), (187.0, 51.0)], AN, -WM - 4.6, WM + 4.6)); cut(o, prism('c', [(144.4, 57.6, 1.2), (175.4, 57.6, 1.2), (175.4, 65.0, 1.2), (144.4, 65.0, 1.2)], AN, -60, 60)); cut(o, lathe('c', [(20, 8.9), (60, 8.9)], AN, seg=40))
    for e in (-1, 1):
        cut(o, prism('c', [(143.4, 57.0, 2), (179.0, 57.0, 2), (174.0, 73.4, 2), (143.4, 73.4, 2)], AN, e * (WM + 1.6), e * 40)); cut(o, prism('c', [(82.6, -11.2), (82.6, 1.0, .6), (170, 1.0), (170, -11.2)], AN, e * 19.6, e * 40)); cut(o, prism('c', [(57.6, 8.0, .5), (130, 8.0, .5), (130, 9.0, .5), (57.6, 9.0, .5)], AN, e * 20.6, e * 40))
    fin(o, .5, 1, 36); L = [o]
    for e in (-1, 1):
        f = prism('panel', [(29.6, 14.2, 3), (53.0, 14.2, 3), (53.0, 34.0, 3), (29.6, 34.0, 3)], AN, e * 14, e * 21.6); cut(f, prism('c', [(31.8, 16.6, 2.4), (50.6, 16.6, 2.4), (50.6, 31.6, 2.4), (31.8, 31.6, 2.4)], AN, e * 19.6, e * 40)); L.append(fin(f, .7, 2)); d = lathe('disc', [(e * 14, 0), (e * 14, 11.4), (e * 18.9, 11.4), (e * 19.7, 10.6), (e * 19.7, 0)], AN, at=(-49.4, 0, 65.4), axis='y', seg=48); L.append(weighted(d)); L.append(weighted(lathe('pin', [(e * 18, 0), (e * 18, 2.2), (e * 20.0, 2.2), (e * 20.2, 1.9), (e * 20.2, 0)], PH, at=(-48, 0, 65.0), axis='y', seg=18)))
        L.append(fin(prism('slide', [(82.8, -11.0), (82.8, .8, .5), (163.2, .8), (163.2, -11.0)], SL, e * 17, e * 21.0), .4, 1))
        # 옆 레일: 양 끝은 나사가 박힌 덩이
        rl = picatinny('srail', 0, 5, 30.0, AN, 0, base=3.4); rl.data.transform(Matrix.Translation((-101.4 + 22.4, 0, 0))); L_ = [rl]
        for m0, m1, c in ((62.8, 79.4, 72.0), (123.4, 140.0, 131.4)): b_ = bar('blk', [(-9.9, 20.4), (9.9, 20.4), (10.4, 24, .6), (10.4, 27.0, .6), (8.2, 30.0, .8), (-8.2, 30.0, .8), (-10.4, 27.0, .6), (-10.4, 24, .6)], AN, m0, m1); cut(b_, lathe('c', [(26.6, 4.6), (40, 4.6)], AN, at=(-c, 0, 0), axis='z', seg=28)); s = lathe('bolt', [(24, 0), (24, 3.9), (29.0, 3.9), (29.5, 3.4), (29.5, 0)], ST, at=(-c, 0, 0), axis='z', seg=24); cut(s, lathe('c', [(27.6, 2.1), (34, 2.1)], ST, at=(-c, 0, 0), axis='z', seg=6)); L_ += [b_, weighted(s)]
        fin(rl, .3, 1, 30); [fin(q, .5, 1) for q in L_[1::2]]
        for q in L_: q.data.transform(Matrix.Translation((0, 0, 61.8)) @ Matrix.Rotation(radians(90 if e < 0 else 270), 4, 'X')); L.append(q)
    return L


def irons():
    """조준기를 떼었을 때 쓰는 작은 가늠자"""
    f = prism('fs', [(33, 77.6), (36, ZS + 1.6, 1), (43, ZS + 1.6, 1), (49.4, 77.6)], PH, -5.2, 5.2); cut(f, box('c', 20, 60, -3.5, 3.5, 80.6, 100, PH)); L = [fin(f, .4, 1)]; L.append(weighted(lathe('post', [(79, 1.4), (82, 1.4), (ZS, .8), (ZS, 0)], ST, at=(-39.6, 0, 0), axis='z', seg=16)))
    q = prism('rs', [(152, 78.6), (156, ZS + 2.6, 1), (163, ZS + 2.6, 1), (168.6, 78.6)], PH, -6.4, 6.4); cut(q, lathe('c', [(140, 1.7), (180, 1.7)], PH, at=(0, 0, ZS), seg=24)); cut(q, lathe('c', [(159.6, 1.7), (164.4, 3.6), (170, 3.6)], PH, at=(0, 0, ZS), seg=24)); L.append(fin(q, .4, 1)); return L


def topmount():
    """틀 위에 얹는 레일과 받침"""
    r = picatinny('top', 52.0, 10, ZR, AN, 0, base=1.4); b = prism('base', [(53.4, 69.4), (53.4, 79.6, 1), (145.4, 79.6, 1), (145.4, 76), (139, 76), (104, 69.4)], AN, -9.6, 9.6); [cut(b, prism('c', [(q, 72.6, 1.8), (q + 17, 72.6, 1.8), (q + 17, 76.8, 1.8), (q, 76.8, 1.8)], AN, -30, 30)) for q in (59, 81, 103)]; return [fin(r, .35, 1, 30), fin(b, .6, 1)]


def charge():
    """양쪽 장전 손잡이: 둥근 고리 끝과 꼬리"""
    L = []
    for e in (-1, 1):
        k = lathe('chg', [(e * 20.8, 0), (e * 20.8, 9.3), (e * 30.4, 9.3), (e * 31.6, 8.2), (e * 31.6, 6.4), (e * 30.2, 5.4), (e * 30.2, 0)], PO, at=(-65.6, 0, -5.5), axis='y', seg=44); cut(k, box('c', 69.4, 90, e * 24.4, e * 40, -30, 30, PO)); join(k, prism('tail', [(64, 2.6), (73, .8, 4), (81.6, 2.0, 1), (81.6, -12.8, 1), (73, -11.8, 4), (64, -13.4)], PO, e * 20.8, e * 24.4)); cut(k, prism('c', [(69.6, -2.4, 2), (79.0, -2.4, 2), (79.0, -9.0, 2), (69.6, -9.0, 2)], PO, e * 23.6, e * 40)); fin(k, .7, 2, 36); L.append(k); L.append(weighted(lathe('pin', [(e * 23, 0), (e * 23, 2.6), (e * 25.1, 2.6), (e * 25.4, 2.2), (e * 25.4, 0)], SL, at=(-76.4, 0, -5.4), axis='y', seg=20)))
    return L


def trigger():
    P = flow([(126, -19.6, .3), (134.4, -22.4), (141.6, -34), (140.0, -48.6, .1), (158.0, -48.6, .2), (164.4, -34), (158, -19.6, .8)]); return [fin(prism('trig', P, PO, -6.6, 6.6), 1.6, 3, 40)]


def selector():
    d = lathe('dial', [(-56.0, 0), (-56.0, 11.9), (-55.0, 12.9), (-50.4, 12.9), (-49.3, 11.9), (-49.3, 0)], PO, at=(-145.6, 0, 0), axis='z', seg=48)
    for i in range(24): a = 2 * pi * i / 24; cut(d, lathe('c', [(-80, .7), (-40, .7)], PO, at=(-145.6 + 13.2 * cos(a), 13.2 * sin(a), 0), axis='z', seg=6))
    return [weighted(d)] + [text('sel', t, 4.4, (-145.6 + 9.0 * cos(radians(a)), 9.0 * sin(radians(a)), -49.26), RZ(a - 90), c, .03) for t, a, c in (('S', 0, PA), ('1', -90, 'redplug'), ('A', 90, 'redplug'))]


def rounds():
    c = lathe('case', [(0, 0), (0, 3.7), (.3, 3.95), (1.1, 3.95), (1.4, 3.3), (2.2, 3.3), (2.8, 3.95), (22.4, 3.93), (24.8, 3.2), (28.8, 3.18), (28.8, 2.85), (24, 2.8)], BR, seg=28, R=RZ(180)); return [weighted(c)]


# ── 앞부분 ─────────────────────────────────────────────
def barrel(d):
    P = [(d, 0), (d, 4.6), (d + .8, 5.4), (d + 1.8, 5.4)]
    for i in range(6): q = d + 2.2 + i * 1.8; P += [(q, 5.4), (q + .7, 4.8), (q + 1.4, 5.4)]
    P += [(d + 14.0, 5.4), (d + 14.2, 6.4), (d + 14.8, 7.0)] + ([(-124, 7.0), (-121, 8.4), (18, 8.4)] if d < -20 else []) + [(56, 8.4), (56, 0)]; o = lathe('barrel', P, PH, seg=40)
    if d < -20:                                                                                    # 긴 총열의 세로 홈
        for i in range(6): c = lathe('c', [(-112, 1.4), (-110, 2.2), (14, 2.2), (16, 1.4)], PH, at=(0, 0, 9.6), seg=14); cut(o, turn(c, 60 * i))
    cut(o, lathe('c', [(d - 6, 2.9), (d + 70, 2.9)], PH, seg=22)); return weighted(o)


def front(d):
    """총열과 총열 뿌리의 고리"""
    a = max(21.6, d + 14.4); n = lathe('nut', [(a, 7), (a, 8.2), (a + .8, 9.0), (34, 9.0), (34, 7)], PH, seg=44); return [barrel(d), weighted(n)]


# ── 탄창 ───────────────────────────────────────────────
def magazine(n):
    """어두운 껍데기의 옆과 위 창으로 탄 줄이 비친다. 뒤쪽은 탄을 돌려 내리는 둥근 판"""
    p, k = 7.95, n // 2; F = MF + (25 - k) * p; z0, z1 = MB + 2.6, MT - 3.0; a, b = F + 3.6, F + 3.6 + (k + .5) * p + 1.4
    o = plate('mag', [(F - 2, -WM, 1.5), (F - 2, WM, 1.5), (MR, WM, 16), (MR, -WM, 16)], PO, MB, MT, 9); fin(o, 1.0, 2, 40); cut(o, plate('c', [(a, -17.8, 2), (a, 17.8, 2), (b, 17.8, 2), (b, -17.8, 2)], PO, MT - 1.1, 60)); [cut(o, prism('c', [(a, z0, 1.2), (b + 28, z0, 1.2), (b + 28, z1, 1.2), (a, z1, 1.2)], PO, e * (WM - 1.0), e * 40)) for e in (-1, 1)]; cut(o, lathe('c', [(MT - .8, 17.6), (MT + 3, 17.6), (MT + 3, 18.8), (MT - .8, 18.8), (MT - .8, 17.6)], PO, at=(-TM + 9, 0, 0), axis='z', seg=56)); L = [weighted(o)]
    for e in (-1, 1):
        L.append(prism('floor', [(a - .2, z0 - .2), (b + 28.2, z0 - .2), (b + 28.2, z1 + .2), (a - .2, z1 + .2)], 'glassy', e * (WM - 2), e * (WM - .92)))
        for i in range(k // 2 + 1): L.append(prism('rib', [(a + .4 + 2 * p * i, z0), (a + 1.1 + 2 * p * i, z0), (a + 1.1 + 2 * p * i, z1), (a + .4 + 2 * p * i, z1)], PO, e * (WM - 1), e * (WM - .06)))
    zu = z1 - 3.75; zl = z0 + 3.75; U_ = [(a + .8 + p * (i + .5), zu) for i in range(k)]; D_ = [(a + .8 + p * (i + 1), zl) for i in range(k)]; T_ = [(q, MT - .2 - 3.97) for q, _ in U_]
    L.append(weighted(many('row', [(-17.6, 3.95), (-16.4, 3.95), (-16.1, 3.3), (-15.2, 3.3), (-14.7, 3.97), (5.0, 3.95), (7.4, 3.2), (11.2, 3.18)], T_, BR, 40, 140, 6))); L.append(weighted(many('rowb', [(11.2, 2.85), (13.6, 2.7), (15.8, 2.0), (17.6, 1.0)], T_, CO, 40, 140, 6)))
    L.append(weighted(many('head', [(-WM + 1.3, 3.72), (-WM + .55, 3.72), (-WM + .22, 3.4), (-WM + .22, 1.5), (-WM + .5, 1.4), (-WM + .5, .01)], U_ + D_, BR, k=10))); L.append(weighted(many('tipb', [(WM - 1.3, 3.72), (WM - .8, 3.1)], U_ + D_, BR, k=10))); L.append(weighted(many('tip', [(WM - .8, 2.85), (WM - .5, 2.3), (WM - .26, 1.0), (WM - .22, .01)], U_ + D_, CO, k=10)))
    c = prism('clip', flow([(62.6, 14.6, .4), (62.4, 38.4, .4), (66.6, 40.4, .8), (70.8, 38.2, .4), (70.8, 13.8, .3), (65, 12.6, .6)]), PO, -WM - .6, WM + .6); L.append(fin(c, .7, 2, 40))
    if F > MF + 1: t = prism('tongue', [(69, MB, 1), (69, MB + 7, 2), (F + 2, MB + 7), (F + 2, MB)], PO, -15, 15); [cut(t, box('c', 78 + 14 * i, 86 + 14 * i, -11, 11, MB + 6, 60, PO)) for i in range(int((F - 84) / 14))]; L.append(fin(t, .7, 1))
    t = prism('tab', [(MR - 4, 28), (MR + 6, 30, 2), (MR + 6.6, MT - .2, 1.6), (MR - 4, MT - .2)], PO, -11, 11); [cut(t, box('c', MR - 2.4 + 2.2 * i, MR - 1.5 + 2.2 * i, -9, 9, MT - .9, MT + 5, PO)) for i in range(4)]; L.append(fin(t, .8, 1)); L.append(fin(lathe('feed', [(MB - 7, 13), (MB - 7, 20.4), (MB + 1, 21.6), (MB + 1, 13)], PO, at=(-TM + 9, 0, 0), axis='z', seg=48), .5, 1)); return L


def build():
    G = {}; G['body'] = dict(main=shell() + cage() + irons(), topmount=topmount(), charge=charge(), trigger=(trigger(), (-150, 0, -21)), selector=(selector(), (-145.6, 0, -52.6)), rounds=rounds())
    G['front/std'] = dict(main=front(0)); G['front/long'] = dict(main=front(-144)); G['front/short'] = dict(main=front(8)); G['mag/50'] = dict(main=magazine(50)); G['mag/30'] = dict(main=magazine(30)); return G
