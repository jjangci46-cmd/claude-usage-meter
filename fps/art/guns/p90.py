"""P90 형식 불펍 기관단총 (게임용 겉모습만). m 은 기본 총열 끝에서 뒤로 잰 mm. 규격은 SPEC.md"""
from kit import *
NAME = 'P90 기관단총'; DEFAULT = dict(front='std', mag='50')
AN, PH, ST, PO, PT, PA, RU, BR, CO, OD = 'anod', 'phos', 'steel', 'poly', 'polytex', 'paint', 'rubber', 'brass', 'copper', 'olive'
RY = lambda d: Matrix.Rotation(radians(d), 3, 'Y'); RZ = lambda d: Matrix.Rotation(radians(d), 3, 'Z'); RX = lambda d: Matrix.Rotation(radians(d), 3, 'X')
MB, MT, MR, WM = 27.6, 47.0, 344.0, 21.6                                                            # 탄창 바닥과 윗면 높이, 뒤끝, 반너비
SOCKETS = {'optic': (147.4, 0, 68.0), 'optic0': (112.4, 0, 68.0), 'optic1': (182.4, 0, 68.0), 'irons': (208, 0, 60.4), 'eject': (369, 0, -61.0), 'grip': (261, 0, -34), 'gripend': (262, 0, -108), 'trigger': (218.9, 0, -42), 'maggrab': (312, 0, 37), 'butt': (489, 0, -18), 'magtilt': (215, 0, 48)}
for _k, _m in (('std', 14), ('long', -130), ('short', 26)): SOCKETS.update({f'front/{_k}:muzzle': (_m, 0, 0), f'front/{_k}:under': (47, 0, -28.6), f'front/{_k}:right': (98, -37.0, 43.0), f'front/{_k}:left': (98, 37.0, 43.0), f'front/{_k}:hold': (90, 0, -99.7), f'front/{_k}:grip': (87, 0, -30), f'front/{_k}:gripend': (86, 0, -92)})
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
def both(P): return [(a, *r) for a, *r in P] + [(-a, *r) for a, *r in reversed(P)]
def sgn(v, e): return math.copysign(abs(v) ** e, v)


def slab(n, outer, holes, W, rd, mt, ry=None, loops=5, gap=9, ws=None, grid=13):
    """둥근 판: 옆모습(구멍 포함)을 두께 ±W 로 세우고 가장자리를 안쪽으로 rd, 두께로 ry 만큼 둥글린다. ws(m, z) 는 너비 배율"""
    from scipy.spatial import cKDTree
    from mathutils.geometry import delaunay_2d_cdt
    ry = min(ry or rd, W); L = []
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
    V_, E_, nb = [], [], []
    for k in range(loops + 1):
        d = rd * (1 - cos(pi / 2 * k / loops))
        for P in L:
            A = np.array(P); u = A - np.roll(A, 1, 0); v = np.roll(A, -1, 0) - A; u /= np.hypot(*u.T)[:, None]; v /= np.hypot(*v.T)[:, None]; N1 = np.c_[-u[:, 1], u[:, 0]]; N2 = np.c_[-v[:, 1], v[:, 0]]; q = N1 + N2; q /= np.hypot(*q.T)[:, None]; X = A + q * (d / np.maximum(.5, (q * N1).sum(1)))[:, None]; ok = np.ones(len(X), bool) if k == 0 else (T.query(X)[0] > d - .03) & inside(X); base = len(V_); ix = {}
            for i in range(len(X)):
                if ok[i]: ix[i] = len(V_); V_.append((*X[i],)); nb.append(d)
            for i in ix:
                j = (i + 1) % len(X)
                if j in ix: E_.append((ix[i], ix[j]))
    lo, hi = F.min(0), F.max(0); g = np.array([(a, b) for a in np.arange(lo[0], hi[0], grid) for b in np.arange(lo[1], hi[1], grid)]); g = g[inside(g)]; dg = T.query(g)[0]; g = g[dg > rd + grid * .3]; V_ += [tuple(p) for p in g]
    R_ = delaunay_2d_cdt([Vector(p) for p in V_], E_, [], 0, 1e-5); P2 = np.array([tuple(p) for p in R_[0]]); tri = np.array([t for t in R_[2]]); cen = P2[tri].mean(1); tri = tri[inside(cen)]; dd = np.minimum(T.query(P2)[0], rd); y = W - ry + ry * np.sqrt(np.maximum(0, 1 - ((rd - dd) / rd) ** 2)); rim = dd < 1e-3; y[rim] = W - ry
    if ws: y = y * np.array([ws(a, b) for a, b in P2])
    K = len(P2); v = [(-a, t, b) for (a, b), t in zip(P2, y)] + [(-a, -t, b) for (a, b), t in zip(P2, y)]; f = [tuple(t) for t in tri] + [tuple(t[::-1] + K) for t in tri]; cnt = {}
    for t in tri:
        for i in range(3): e = (int(t[i]), int(t[(i + 1) % 3])); s = tuple(sorted(e)); cnt[s] = None if s in cnt else e
    if W - ry > 1e-6: f += [(e[0], e[0] + K, e[1] + K, e[1]) for e in cnt.values() if e]
    return obj(n, v, f, mt)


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
OUT = flow([(37.2, 12), (37.6, 27, .95), (52, 27.2), (74, 27.2, .1), (75, 34.6, .5), (347, 34.6, .12), (351, 47, .7), (440, 47), (487, 47, .85), (489, 10), (489, -60), (485, -82, .8), (446, -76), (412, -66), (380, -59, .9), (346, -60), (336, -82), (320, -122, .95), (278, -122), (246, -122), (218, -108), (168, -102), (112, -102), (72, -98), (43, -84, .8), (52, -68, .9), (72, -56), (72, -34), (56, -17.4, .9), (38, -17, .5)])
THUMB = flow([(280, -38), (281, -19), (299, -18), (319, -19), (324, -40), (315, -70), (304, -99), (288, -98), (280, -78)])
TRIG = flow([(110, -34), (118, -18.6), (166, -18), (234, -16.6), (241, -40), (241, -66), (234, -92), (206, -89), (164, -81), (112, -81), (101, -61)])

def wide(m, z):
    """손이 감싸는 곳은 얇고, 개머리판 뒤로 갈수록 조금 좁다"""
    k = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (v - a) / (b - a)))); low = k(-z, 12, 38); g = 1 - k(m, 300, 352); return 1 - low * (.27 * g + .06 * (1 - g))


def shell():
    """몸통. 위쪽 앞은 총열 뭉치라 따로 갈라지고, 맨 뒤는 고무 받침이다"""
    o = slab('shell', OUT, [THUMB, TRIG], 26.6, 10, PT, ry=9, ws=wide); b = o.copy(); b.data = o.data.copy(); bpy.context.scene.collection.objects.link(b); b.data.materials.clear(); b.data.materials.append(mat(RU)); u = o.copy(); u.data = o.data.copy(); bpy.context.scene.collection.objects.link(u); u.data.materials.clear(); u.data.materials.append(mat(PO))
    ch = lambda: plate('c', [(66, -WM - .8, 2), (66, WM + .8, 2), (MR + 1.4, WM + .8, 13), (MR + 1.4, -WM - .8, 13)], PO, MB - .6, 80)
    SEAM = [(20, 4.6), (330, 4.6, 8), (339, 20, 8), (339, 60), (20, 60)]; cut(o, prism('c', SEAM, PT, -40, 40, 5)); cut(o, box('c', 479.4, 520, -40, 40, -120, 80, PT)); cut(b, box('c', 479.0, 520, -40, 40, -200, 80, RU), op='INTERSECT'); cut(u, prism('k', [(a + (.0 if a < 100 else -1.1), b + (1.1 if b < 50 else 0), *r) for a, b, *r in SEAM], PO, -40, 40, 5), op='INTERSECT')
    cut(u, ch()); cut(o, ch()); cut(o, plate('c', [(MR - 4, -12.4), (MR - 4, 12.4), (MR + 7, 12.4, 3), (MR + 7, -12.4, 3)], PT, MB + 8, 80)); cut(o, plate('c', [(352, -12.5, 3), (352, 12.5, 3), (386, 12.5, 3), (386, -12.5, 3)], PT, -90, -14))                    # 아래 배출구
    [cut(b, box('c', 486.0, 495, -40, 40, 31.0 - 8.6 * i, 33.2 - 8.6 * i, RU)) for i in range(11)]
    for e in (-1, 1):
        cut(u, prism('c', [(82, 8.4, 3), (82, 18.8, 3), (156, 18.8, 3), (156, 8.4, 3)], PO, e * 23.6, e * 40)); cut(o, prism('c', flow([(368, 31), (420, 31), (466, 31, .5), (466, -20), (466, -60, .6), (424, -52), (382, -44, .8), (364, 0)]), PT, e * 25.7, e * 40))         # 장전 손잡이 길, 옆 판
    cut(o, plate('c', [(384, -13, 4), (384, 13, 4), (468, 13, 4), (468, -13, 4)], PT, MT - .7, 60)); [cut(o, box('c', 392 + 9 * i, 394.4 + 9 * i, -9.6, 9.6, MT - 1.5, 60, PT)) for i in range(8)]   # 볼이 닿는 윗면
    core = prism('core', [(46, 1), (338, 1), (344, 12), (344, 26), (326, 26), (320, 9), (46, 9)], PO, -21.4, 21.4); well = lambda: lathe('c', [(9, 19.8), (40, 19.8)], PO, at=(-MR + 25, 0, 0), axis='z', seg=44); [cut(q, well()) for q in (o, u, core)]     # 탄이 내려가는 둥근 자리
    ramp = lathe('ramp', [(8, 0), (8, 19.9), (10.4, 19.9), (10.4, 0)], ST, at=(-MR + 25, 0, 0), axis='z', seg=44); cut(ramp, box('c', MR - 45, MR - 5, -4.4, 4.4, 9, 20, ST)); L = [fin(o, .5, 2, 40), weighted(b), fin(u, .5, 2, 40), core, fin(ramp, .3)]
    f = plate('frame', [(349.6, -14.6, 4), (349.6, 14.6, 4), (388.4, 14.6, 4), (388.4, -14.6, 4)], PO, -61.8, -52); cut(f, plate('c', [(353, -11.6, 2.4), (353, 11.6, 2.4), (385, 11.6, 2.4), (385, -11.6, 2.4)], PO, -90, 0)); L.append(fin(f, .7, 2))
    for e in (-1, 1):
        L.append(screw(306, e * 26.4, -5.4, 3.6, PO, None, 1.0)); L.append(screw(355, e * 26.4, 9, 3.6, PO, None, 1.0)); q = prism('rel', [(326, 22, 3), (326, 31.6, 3), (344, 31.6, 3), (346, 22, 3)], PO, e * 24, e * 29.2); [cut(q, box('c', 329.4 + 2.8 * i, 330.6 + 2.8 * i, e * 28.4, e * 40, 10, 50, PO)) for i in range(5)]; L.append(fin(q, .9, 2))          # 탄창 멈치 단추
    return L


def bridge():
    """탄창 위를 넘는 다리. 윗면에 작은 가늠자가, 앞쪽 양옆에 짧은 레일이 있다"""
    a, b = WM + 1.0, WM + 6.4; L = []
    for e in (-1, 1):
        s = prism('side', [(70, 23.0, 2), (70, 34, 4), (80, 53, 3), (214, 53, 3), (226, 34, 4), (226, 23.0, 2), (198, 23.0, 2), (198, 32, 2), (184, 46.4, 5), (136, 46.4, 5), (124, 32, 2), (124, 23, 2)], AN, e * a, e * b); L.append(fin(s, .8, 2)); L += [screw(m, e * b, 28.6, 3.4, ST, d, 1.2) for m, d in ((97, 30), (212, 70))]
    t = bar('top', both([(b, MT + 1.2, 1), (b, MT + 3.4, 2.4), (b - 3.6, MT + 6)]), AN, 79.2, 215); fin(t, .8, 2); L.append(t)
    for e in (90, 270): r = picatinny('srail', 80.6, 4, 37.0, AN, e, base=3.2); r.data.transform(Matrix.Translation((0, 0, 43.0))); L.append(fin(r, .3, 1, 30))
    return L


def irons():
    z = MT + 6; f = prism('fs', [(81, z - 1), (85, z + 8.8, 1), (91, z + 8.8, 1), (97, z - 1)], PH, -4.8, 4.8); cut(f, box('c', 70, 110, -3.3, 3.3, z + 1.6, z + 20, PH)); L = [fin(f, .3)]; L.append(weighted(lathe('post', [(z, 1.2), (z + 3, 1.2), (z + 7.4, .7), (z + 7.4, 0)], ST, at=(-88, 0, 0), axis='z', seg=16))); r = prism('rs', [(199, z - 1), (203, z + 9.6, 1), (208, z + 9.6, 1), (212, z - 1)], PH, -4.8, 4.8); cut(r, lathe('c', [(180, 1.6), (220, 1.6)], PH, at=(0, 0, z + 7.4), seg=24)); cut(r, lathe('c', [(204.4, 1.6), (210, 3.4), (214, 3.4)], PH, at=(0, 0, z + 7.4), seg=24)); L.append(fin(r, .3)); return L


def topmount():
    zt = MT + 6 + 15; r = picatinny('top', 80, 14, zt, AN, 0, base=6.0); L = 13 * 10.007 + 4.777; join(r, prism('b', [(80, MT + 6.02), (83, MT + 10.6), (77 + L, MT + 10.6), (80 + L, MT + 6.02)], AN, -12, 12)); cut(r, box('c', 60, 240, -5.6, 5.6, MT, MT + 16.4, AN)); [cut(r, prism('c', [(q, MT + 7.2, 1.3), (q + 22, MT + 7.2, 1.3), (q + 22, MT + 9.8, 1.3), (q, MT + 9.8, 1.3)], AN, -30, 30)) for q in (88, 121, 154, 187)]; fin(r, .35, 1, 30); return [r]


def charge():
    L = []
    for e in (-1, 1): k = prism('chg', [(85, 9.0, 3), (86, 18.2, 3), (102, 18.2, 4), (109, 12, 3), (103, 9.0, 3)], PO, e * 22.4, e * 34.4); [cut(k, box('c', 88.6 + 3 * i, 89.8 + 3 * i, e * 33.7, e * 40, 0, 30, PO)) for i in range(4)]; L.append(fin(k, 1.3, 2))
    return L


def trigger(): return [fin(prism('trig', [(231, -12), (229, -26, 10), (227, -42, 14), (221, -58, 3), (217, -57.4, 2), (219, -44, 14), (218, -30, 12), (210, -12)], PO, -5.4, 5.4, 8), 1.6, 3, 25)]


def selector():
    d = lathe('dial', [(-72.6, 0), (-72.6, 16.4), (-71.6, 17.4), (-66.4, 17.4), (-65.4, 16.4), (-65.4, 0)], PO, at=(-237, 0, 0), axis='z', seg=48)
    for i in range(24): a = 2 * pi * i / 24; cut(d, lathe('c', [(-80, .8), (-60, .8)], PO, at=(-237 + 17.7 * cos(a), 17.7 * sin(a), 0), axis='z', seg=6))
    return [weighted(d)] + [text('sel', t, 5.0, (-237 + 11.6 * cos(radians(a)), 11.6 * sin(radians(a)), -65.36), RZ(a - 90), c, .03) for t, a, c in (('S', 0, PA), ('1', -90, 'redplug'), ('A', 90, 'redplug'))]


def rounds():
    c = lathe('case', [(0, 0), (0, 3.7), (.3, 3.95), (1.1, 3.95), (1.4, 3.3), (2.2, 3.3), (2.8, 3.95), (22.4, 3.93), (24.8, 3.2), (28.8, 3.18), (28.8, 2.85), (24, 2.8)], BR, seg=28, R=RZ(180)); return [weighted(c)]


# ── 앞부분 ─────────────────────────────────────────────
def barrel(d):
    P = [(d, 0), (d, 4.6), (d + .8, 5.4), (d + 1.8, 5.4)]
    for i in range(6): q = d + 2.2 + i * 1.8; P += [(q, 5.4), (q + .7, 4.8), (q + 1.4, 5.4)]
    P += [(d + 14.0, 5.4), (d + 14.2, 6.4), (d + 14.8, 7.0)] + ([(-124, 7.0), (-121, 8.6), (18, 8.6), (20, 9.6)] if d < -20 else [(max(20, d + 15), 7.0), (max(20, d + 15) + .4, 9.0)]) + [(60, 9.0), (60, 0)]; o = lathe('barrel', P, PH, seg=40)
    if d < -20:                                                                                    # 긴 총열의 세로 홈
        for i in range(6): c = lathe('c', [(-112, 1.4), (-110, 2.2), (14, 2.2), (16, 1.4)], PH, at=(0, 0, 9.6), seg=14); cut(o, turn(c, 60 * i))
    cut(o, lathe('c', [(d - 6, 2.9), (d + 70, 2.9)], PH, seg=22)); return weighted(o)


def front(d):
    """총열과 총열 너트, 그 밑의 짧은 레일"""
    L = [barrel(d)]; n = lathe('nut', [(27, 8), (27, 11.4), (28, 12.4), (40, 12.4), (40, 8)], PH, seg=48); [cut(n, turn(box('c', 20, 33, 11.4, 20, -1.6, 1.6, PH), 60 * i + 30)) for i in range(6)]; L.append(fin(n, .4, 1)); q = picatinny('urail', 34.6, 3, 28.6, PH, 180, base=9.0); fin(q, .3, 1, 30); L.append(q)
    for i in (0, 1): c = 34.6 + 4.777 + 10.007 * i + 2.6; L.append(weighted(lathe('rs', [(-22.4, 0), (-22.4, 2.2), (-25.2, 2.2), (-25.5, 1.9), (-25.5, 0)], ST, at=(-c, 0, 0), axis='z', seg=16)))
    return L


# ── 탄창 ───────────────────────────────────────────────
def magazine(n):
    F0, p, k = MR - 66 - 25 * 7.95, 7.95, n // 2; F = MR - 66 - k * p; o = plate('mag', [(F, -WM, 5), (F, WM, 5), (MR, WM, 13), (MR, -WM, 13)], OD, MB, MT); fin(o, 1.8, 3, 40); a, b = F + 9.0, F + 9 + (k + .5) * p + 1.6
    cut(o, plate('c', [(a, -17.6, 2), (a, 17.6, 2), (b, 17.6, 2), (b, -17.6, 2)], OD, MT - 1.1, 60)); [cut(o, prism('c', [(a, MB + 1.9, 1.4), (b, MB + 1.9, 1.4), (b, MT - 2.6, 1.4), (a, MT - 2.6, 1.4)], OD, e * (WM - .9), e * 40)) for e in (-1, 1)]; cut(o, lathe('c', [(MT - .8, 17.4), (MT + 3, 17.4), (MT + 3, 18.6), (MT - .8, 18.6), (MT - .8, 17.4)], OD, at=(-MR + 25, 0, 0), axis='z', seg=56)); L = [weighted(o)]
    zu = MT - .2 - 3.97; zl = MB + 1.9 + 3.6; U_ = [(a + .8 + p * (i + .5), zu) for i in range(k)]; D_ = [(a + .8 + p * (i + 1), zl) for i in range(k)]
    L.append(weighted(many('row', [(-17.4, 3.95), (-16.2, 3.95), (-15.9, 3.3), (-15.0, 3.3), (-14.5, 3.97), (5.0, 3.95), (7.4, 3.2), (11.2, 3.18)], U_, BR, 40, 140, 6))); L.append(weighted(many('rowb', [(11.2, 2.85), (13.6, 2.7), (15.8, 2.0), (17.4, 1.0)], U_, CO, 40, 140, 6)))
    L.append(weighted(many('head', [(-WM + 1.3, 3.95), (-WM + .5, 3.95), (-WM + .15, 3.6), (-WM + .15, 1.5), (-WM + .45, 1.4), (-WM + .45, .01)], [(q, min(z, MT - 6.2)) for q, z in U_] + D_, BR, k=10))); L.append(weighted(many('tipb', [(WM - 1.3, 3.95), (WM - .75, 3.1)], [(q, min(z, MT - 6.2)) for q, z in U_] + D_, BR, k=10))); L.append(weighted(many('tip', [(WM - .75, 2.85), (WM - .45, 2.3), (WM - .2, 1.0), (WM - .15, .01)], [(q, min(z, MT - 6.2)) for q, z in U_] + D_, CO, k=10)))
    t = prism('tab', [(MR - 4, MB + 9), (MR + 5, MB + 12, 2), (MR + 5.4, MT - .2, 1.6), (MR - 4, MT - .2)], OD, -11, 11); [cut(t, box('c', MR - 2.4 + 2.2 * i, MR - 1.5 + 2.2 * i, -9, 9, MT - .9, MT + 5, OD)) for i in range(3)]; L.append(fin(t, .8, 2)); L.append(fin(prism('nose', [(F0 - 5, MB + 2, 1), (F0 - 5, MB + 8, 1), (F + 4, MB + 8), (F + 4, MB + 1)], OD, -13, 13), .8, 2)); L.append(fin(lathe('feed', [(MB - 7, 13), (MB - 7, 17), (MB + 1, 19), (MB + 1, 13)], OD, at=(-MR + 25, 0, 0), axis='z', seg=48), .5, 1)); return L


def build():
    G = {}; G['body'] = dict(main=shell() + bridge() + irons(), topmount=topmount(), charge=charge(), trigger=(trigger(), (-222, 0, -14)), selector=(selector(), (-237, 0, -69)), rounds=rounds())
    G['front/std'] = dict(main=front(0)); G['front/long'] = dict(main=front(-144)); G['front/short'] = dict(main=front(12)); G['mag/50'] = dict(main=magazine(50)); G['mag/30'] = dict(main=magazine(30)); return G
