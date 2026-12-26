"""펌프 산탄총 (게임용 겉모습만). 공개 사진에서 잰 비율. m 은 기본 총열 끝(어깨)에서 뒤로 잰 mm, 총열 축이 z=0"""
from kit import *
from mathutils.geometry import delaunay_2d_cdt
NAME = '펌프 산탄총'; DEFAULT = dict(front='std', stock='poly', mag='5')
PH, AN, PO, PT, ST, RU, WD, BR, BL = 'phos', 'anod', 'poly', 'polytex', 'steel', 'rubber', 'wood', 'brass', 'blued'
RX = lambda d: Matrix.Rotation(radians(d), 4, 'X'); RY = lambda d: Matrix.Rotation(radians(d), 4, 'Y'); TR = lambda m, y, z: Matrix.Translation((-m, y, z))
RF, RB, TZ, TR0 = 450., 648., -30.0, 13.2                                                             # 몸통 앞면, 뒷면, 탄창관 축 높이, 관 반지름
TOP, BOT, HW = 15.2, -44.2, 15.9; RIB = 17.5; RAIL = TOP + 7.4; SIGHT = 21.5; TUBE = dict(std=195., short=234., rail=195.); MUZ = dict(std=0., short=114.3, rail=0.); TRAVEL = 92.; PMP = dict(std=(225., 355.), short=(262., 355.), rail=(226., 355.))


# 끼우는 자리: 이름 = (m, y, z). 앞손잡이에 붙은 자리(hold, under, left, right)는 pump 를 따라 움직인다
SOCKETS = {'optic': (523, 0, RAIL), 'optic0': (482, 0, RAIL), 'optic1': (566, 0, RAIL), 'irons': (612, 0, SIGHT), 'eject': (RF + 52, -16, -5), 'trigger': (622.4, 0, -58), 'port': (RF + 58, 0, BOT), 'maggrab': (RF + 58, 0, BOT), 'butt': (943, 0, -95),
           'stock/wood:grip': (672, 0, -35), 'stock/wood:gripend': (724, 0, -56), 'stock/wood:butt': (978, 0, -101), 'stock/poly:grip': (665, 0, -62), 'stock/poly:gripend': (686, 0, -144), 'stock/poly:butt': (943, 0, -95), 'stock/grip:grip': (668, 0, -62), 'stock/grip:gripend': (692, 0, -142), 'stock/grip:butt': (694, 0, -152)}
for _k in TUBE: SOCKETS[f'front/{_k}:muzzle'] = (MUZ[_k], 0, 0); SOCKETS[f'front/{_k}:tube'] = (TUBE[_k], 0, TZ)
SOCKETS.update({'front/std:hold': (290, 0, -51.6), 'front/short:hold': (309, 0, -51.6), 'front/rail:hold': (290, 0, -53.4), 'front/rail:under': (290.5, 0, -53.4), 'front/rail:left': (290.5, 23.4, TZ), 'front/rail:right': (290.5, -23.4, TZ)})


def fin(o, w=.4, seg=2, ang=32): return weighted(bevel(o, w, seg, ang))
def moved(o, M_): o.data.transform(M_); return o
def ahead(o): o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); o.data.flip_normals(); return o                  # 앞(+x)으로 뒤집는다. 면의 방향도 함께 되돌린다


def sdf(X, Q):
    """점 X(N, 2) 에서 다각형 Q 까지의 거리. 안쪽이 양수"""
    A = np.asarray(Q, float); B = np.roll(A, -1, 0); X = np.asarray(X, float); D = np.full(len(X), 1e9); c = np.zeros(len(X), bool)
    for a, b in zip(A, B):
        e = b - a; l = e @ e
        if l < 1e-12: continue
        t = np.clip(((X - a) @ e) / l, 0, 1); D = np.minimum(D, np.hypot(*(X - a - t[:, None] * e).T)); u = (a[1] > X[:, 1]) != (b[1] > X[:, 1]); c ^= u & (X[:, 0] < a[0] + (X[:, 1] - a[1]) * (e[0] / e[1] if e[1] else 0))
    return np.where(c, D, -D)


def spl(*P, n=8):
    """점들을 지나는 매끈한 곡선"""
    A = np.array(P, float); A = np.concatenate([[2 * A[0] - A[1]], A, [2 * A[-1] - A[-2]]]); O = []
    for i in range(1, len(A) - 2):
        p = A[i - 1:i + 3]; t = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T) ** .5)])
        for u in np.linspace(t[1], t[2], n, endpoint=False): a = [p[j] + (p[j + 1] - p[j]) * (u - t[j]) / (t[j + 1] - t[j]) for j in range(3)]; b = [a[j] + (a[j + 1] - a[j]) * (u - t[j]) / (t[j + 2] - t[j]) for j in range(2)]; O.append(tuple(b[0] + (b[1] - b[0]) * (u - t[1]) / (t[2] - t[1])))
    return O + [tuple(P[-1][:2])]


def slab(o, m0, m1):
    """m0..m1 사이만 남기고 단면을 막는다"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for m, s in ((m0, 1), (m1, -1)):
        if m is None: continue
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-4, plane_co=(-m, 0, 0), plane_no=(s, 0, 0), clear_outer=True); E = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]; bmesh.ops.holes_fill(bm, edges=E, sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o


def copy(o, m=None):
    q = bpy.data.objects.new(o.name, o.data.copy()); bpy.context.scene.collection.objects.link(q)
    if m: q.data.materials.clear(); q.data.materials.append(mat(m))
    return q


def puff(n, P, m, W, r, seg=6, step=6., grid=9., k=6, zones=()):
    """옆모습 (m, z[, r]) 을 반폭 W 로 두껍게 하고 가장자리를 반지름 r 로 둥글린다. W 와 r 은 수나 함수(m 배열, z 배열). zones 는 (다각형, 재질, 돋움) 으로 무늬 구역"""
    fW = W if callable(W) else (lambda a, b: np.full(len(a), float(W))); fr = r if callable(r) else (lambda a, b: np.full(len(a), float(r))); Q0 = fillet(P, seg); Q = []
    for i, p in enumerate(Q0):
        a, b = np.array(p), np.array(Q0[(i + 1) % len(Q0)]); l = np.hypot(*(b - a))
        if l < 1e-3: continue
        c = max(1, int(np.ceil(l / step))); Q += [a + (b - a) * j / c for j in range(c)]
    Q = np.array(Q); N = len(Q); e = np.roll(Q, -1, 0) - Q; e /= np.hypot(*e.T)[:, None]; ar = np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1]); nn = np.stack([-e[:, 1], e[:, 0]], 1) * (1 if ar > 0 else -1); nv = nn + np.roll(nn, 1, 0); nv /= np.maximum(.35, np.sum(nv * nn, 1))[:, None]
    R = lambda X: np.minimum(fr(X[:, 0], X[:, 1]), fW(X[:, 0], X[:, 1])); V = [Q]; rr = R(Q)
    for j in range(1, k + 1):
        d = rr * (1 - np.cos(j / k * pi / 2)); X = Q + nv * d[:, None]; X = X[np.abs(sdf(X, Q) - d) < .12 * d + .02]; gap = step * .5 * j / k; o = []
        for x in X:                                                                                # 오목한 곳에 점이 몰리지 않게
            if not o or min(np.hypot(*(np.array(o) - x).T)) > gap: o.append(x)
        V.append(np.array(o)) if o else None
    lo, hi = Q.min(0), Q.max(0); g = np.array([(x + (grid / 2 if iy % 2 else 0), y) for iy, y in enumerate(np.arange(lo[1], hi[1], grid * .866)) for x in np.arange(lo[0], hi[0] + grid, grid)]); s = sdf(g, Q); A = np.concatenate(V); g = g[s > R(g) * .98]; g = np.array([x for x in g if np.min(np.hypot(*(A - x).T)) > grid * .5]) if len(g) else g; X = np.concatenate([A, g]) if len(g) else A; E_ = [(i, (i + 1) % N) for i in range(N)]; Z = []
    for zp, zm, zh in zones:
        z = fillet(zp, 5); z = np.array([np.array(z[i]) + (np.array(z[(i + 1) % len(z)]) - np.array(z[i])) * j / c for i in range(len(z)) for c in [max(1, int(np.hypot(*(np.array(z[(i + 1) % len(z)]) - np.array(z[i]))) / step))] for j in range(c)]); z = z[sdf(z, Q) > .3]; Z.append((z, zm, zh)); X = np.array([x for i, x in enumerate(X) if i < N or np.min(np.hypot(*(z - x).T)) > step * .3]); b = len(X); X = np.concatenate([X, z]); E_ += [(b + i, b + (i + 1) % len(z)) for i in range(len(z))]
    T = delaunay_2d_cdt([Vector(p) for p in X], E_, [], 1, 1e-5); X = np.array([tuple(p) for p in T[0]]); F = T[2]; d = np.maximum(sdf(X, Q), 0); d[d < 1e-3] = 0; r_ = R(X); w = fW(X[:, 0], X[:, 1]); y = w - r_ + np.sqrt(np.maximum(0, r_ ** 2 - np.maximum(0, r_ - d) ** 2)); K = len(X); v = [(-a, h, b) for (a, b), h in zip(X, y)] + [(-a, -h, b) for (a, b), h in zip(X, y)]; f = [tuple(t) for t in F] + [tuple(i + K for i in reversed(t)) for t in F]; E = {}
    for t in F:
        for i in range(len(t)): q = (t[i], t[(i + 1) % len(t)]); E[q] = E.get(q, 0) + 1
    o = obj(n, v, f + [(b, a, a + K, b + K) for a, b in E if (b, a) not in E and y[a] + y[b] > .02], m)
    for z, zm, zh in Z:                                                                            # 무늬 구역의 재질과 높이
        o.data.materials.append(mat(zm)); i = len(o.data.materials) - 1; C = np.array([(-p.center.x, p.center.z) for p in o.data.polygons]); I = sdf(C, z) > 0; V_ = np.array([(-q.co.x, q.co.z) for q in o.data.vertices]); D = sdf(V_, z)
        for p, q in zip(o.data.polygons, I):
            if q: p.material_index = i
        for q, d_ in zip(o.data.vertices, D):
            if d_ > .4: q.co.y += zh * np.sign(q.co.y)
    # 계산으로 구한 매끈한 법선을 점마다 적어 둔다 (settle 이 쓴다)
    V_ = np.array([(-q.co.x, q.co.z) for q in o.data.vertices]); h = 1.6; g = lambda f_: np.stack([(f_(V_ + [h, 0]) - f_(V_ - [h, 0])) / (2 * h), (f_(V_ + [0, h]) - f_(V_ - [0, h])) / (2 * h)], 1); gd = g(lambda X: sdf(X, Q)); gd /= np.maximum(.3, np.hypot(*gd.T))[:, None]; gw = g(lambda X: fW(X[:, 0], X[:, 1])); r_ = R(V_); c = np.clip(1 - np.maximum(sdf(V_, Q), 0) / r_, 0, 1); s_ = np.sqrt(1 - c * c); sg = np.sign([q.co.y for q in o.data.vertices]); A_ = o.data.attributes.new('an', 'FLOAT_VECTOR', 'POINT'); A_.data.foreach_set('vector', np.stack([gd[:, 0] * c + gw[:, 0] * s_, s_ * sg, -gd[:, 1] * c - gw[:, 1] * s_], 1).astype(np.float32).ravel()); return o


def settle(o, ang=40):
    """puff 로 만든 면에 매끈한 법선을 넣는다. 잘린 면처럼 많이 다른 곳은 면의 법선을 쓴다"""
    me = o.data; smooth(o, 60); n = len(me.vertices); A = np.empty(n * 3, np.float32); me.attributes['an'].data.foreach_get('vector', A); A = A.reshape(-1, 3); A /= np.maximum(1e-6, np.linalg.norm(A, axis=1))[:, None]; L = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', L); F = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', F); F = F.reshape(-1, 3); P = np.concatenate([np.repeat([tuple(p.normal)], p.loop_total, 0) for p in me.polygons]); a = A[L]; ok = np.sum(a * P, 1) > cos(radians(ang)); me.normals_split_custom_set(np.where(ok[:, None], a, F).tolist()); me.attributes.remove(me.attributes['an']); return o


def round_x(o, ang=40, at=(0, 0)):
    """총열 축을 두른 얇은 판의 법선을 축에서 뻗는 방향으로 곧게 편다"""
    me = o.data; V_ = np.array([(0, v.co.y - at[0], v.co.z - at[1]) for v in me.vertices], np.float32); V_ /= np.maximum(1e-6, np.linalg.norm(V_, axis=1))[:, None]; me.attributes.new('an', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', V_.ravel()); return settle(o, ang)


def lump(n, L, m):
    """서로 떨어진 깎는 덩어리들을 한 물체로 (불리언을 한 번만 돌린다)"""
    v, f = [], []
    for o in L: k = len(v); v += [tuple(p.co) for p in o.data.vertices]; f += [tuple(i + k for i in q.vertices) for q in o.data.polygons]; bpy.data.objects.remove(o, do_unlink=True)
    return obj(n, v, f, m)


def pin(m0, z0, r, h, mt=ST, head=.35, slot=False):
    """옆면을 가로지르는 핀"""
    o = lathe('pin', [(-h, 0), (-h, r - head), (-h + head, r), (h - head, r), (h, r - head), (h, 0)], mt, at=(-m0, 0, z0), axis='y', seg=28)
    if slot: cut(o, box('c', m0 - r - 1, m0 + r + 1, -h - 1, -h + .7, z0 - .5, z0 + .5, mt), box('c', m0 - r - 1, m0 + r + 1, h - .7, h + 1, z0 - .5, z0 + .5, mt))
    return weighted(o)


# ------------------------------------------------------------------ 몸통
def rtop(m):
    """몸통 윗선. 방아쇠 위부터 개머리판 쪽으로 둥글게 내려간다"""
    from scipy.interpolate import PchipInterpolator as PC
    return float(PC([-999, RF + 143, RF + 150, RF + 156, RF + 165.6, RF + 175, RF + 184, RF + 193, RF + 198, RF + 240], [TOP, TOP, TOP - .3, TOP - 1.0, TOP - 3.0, TOP - 5.5, TOP - 8.7, TOP - 13.0, TOP - 15.6, TOP - 32])(m))


def ring(m, T, B, W, h=16.0, rb=2.2, e=2.35, K=12):
    H = [(W - rb + rb * sin(a), B + rb - rb * cos(a)) for a in [k * pi / 2 / 4 for k in range(5)]] + [(W * cos(t) ** (2 / e), T - h + h * sin(t) ** (2 / e)) for t in [k * pi / 2 / K for k in range(K)]] + [(0, T)]; return [(-m, y, z) for y, z in H] + [(-m, -y, z) for y, z in H[-2::-1]]


def matted(m0, m1, w, top, mt=PH, pitch=1.15, deep=.30, up=.45, foot=1.2, shoulder=1.0):
    """눈부심을 막는 톱니 띠. 윗선 top(m) 을 따라가며 가로로 잘게 골이 지고, 양 가장자리는 매끈한 턱이다"""
    n = int((m1 - m0) / (pitch / 2)); R_ = []; a = w / 2
    for i in range(n + 1): m = m0 + (m1 - m0) * i / n; z = top(m) + up; g = z - deep * (i % 2); e = -.35 if i in (0, n) else 0; R_.append([(-m, y, h + e) for y, h in ((-a, z - foot), (-a, z - .18), (-a + .2, z), (-a + shoulder, z), (-a + shoulder + .15, g), (a - shoulder - .15, g), (a - shoulder, z), (a - .2, z), (a, z - .18), (a, z - foot))])
    return weighted(loft('mat', R_, mt))


SCR = [6 + 7.392 + 10.007 * k for k in (1, 5, 8, 11)]


def receiver():
    M_ = [RF, RF + 1.2] + list(np.linspace(RF + 36, RF + 143, 4)) + [RF + q for q in (147, 151, 156, 161, 166, 171, 176, 181, 186, 190, 194)] + [RB]; o = loft('recv', [ring(m, rtop(m) - (.9 if m == RF else 0), BOT + (.9 if m == RF else 0), HW - (.9 if m == RF else 0)) for m in M_], PH); join(o, prism('lip', [(RF + .4, BOT + 3), (RF + .4, BOT - 3.0, 1), (RF + 13, BOT - 3.0, 3), (RF + 21, BOT + 1), (RF + 21, BOT + 3)], PH, -12.2, 12.2))
    cut(o, bar('c', [(-12.9, -52), (12.9, -52), (12.9, -1, 8), (8.4, 12.4, 4), (-8.4, 12.4, 4), (-12.9, -1, 8)], PH, RF + 21, RF + 140)); cut(o, box('c', RF + 130, RF + 188, -12.8, 12.8, -52, -20, PH)); cut(o, lathe('c', [(RF - 5, 13.0), (RF + 25, 13.0)], PH, seg=48)); cut(o, lathe('c', [(RF - 5, TR0 + .25), (RF + 25, TR0 + .25)], PH, at=(0, 0, TZ), seg=48))
    cut(o, prism('c', [(RF + 15, -16.4, 9), (RF + 88, -16.4, 9), (RF + 88, 6.4, 9), (RF + 15, 6.4, 9)], PH, -30, -6, 9))                                      # 배출구
    fin(o, .6, 3, 30); L = [o]; L += [pin(RF + 127, -33.3, 2.6, HW + .25), pin(RF + 177.6, -33.3, 2.6, HW + .25)]; L.append(weighted(lathe('ext', [(RF + 2, 12.8), (RF + 14, 12.8), (RF + 15.2, 11.6), (RF + 15.2, 9.6), (RF + 5, 9.4)], ST, seg=48)))
    E = [RF + 2.0] + [x for q in SCR for x in (RF + q - 4.2, RF + q + 4.2)] + [RF + 183]; L += [matted(a, b, 9.4, rtop) for a, b in zip(E[::2], E[1::2])]
    for q in SCR:                                                                                  # 레일을 떼었을 때 보이는 막음 나사
        c = lathe('fs', [(TOP - 3, 0), (TOP - 3, 2.4), (TOP - .1, 2.4), (TOP + .1, 2.1), (TOP + .1, 0)], ST, at=(-(RF + q), 0, 0), axis='z', seg=20); L.append(weighted(cut(c, box('c', RF - 3 + q, RF + 3 + q, -.4, .4, TOP - .6, TOP + 2, ST))))
    return L


def plate():
    """방아쇠 뭉치: 앞에서 비스듬히 흘러내리는 방아쇠울, 안전 단추"""
    P = [(RF + 91, BOT + 4), (RF + 91, BOT - .6, 1), *spl((RF + 100, -47.2), (RF + 112, -51.2), (RF + 122, -55.8), (RF + 133, -62.6), (RF + 143, -69.0), (RF + 154, -73.0), (RF + 165, -74.2), (RF + 176, -72.8), (RF + 184, -68.4), (RF + 189, -61.6), (RF + 191.4, -54.0)), (RF + 192.6, -48.0, 2), (RF + 197.4, -46.4, 1), (RF + 197.4, BOT + 4)]; W = lambda m, z: np.interp(-z, [44, 47, 54, 63], [12.7, 12.5, 7.4, 6.0])
    I = [(RF + 148, -46.4, 4), *spl((RF + 140.4, -50.0), (RF + 137.0, -57.0), (RF + 140.6, -64.4), (RF + 149, -69.0), (RF + 162, -70.8), (RF + 173, -69.4), (RF + 180, -65.0), (RF + 183.4, -57.6)), (RF + 182.8, -50.4, 3), (RF + 176, -46.4, 3)]
    o = puff('guard', P, AN, W, 1.8, step=4., grid=6., k=3); cut(o, prism('c', I, AN, -30, 30, 8), box('c', RF + 158, RF + 184, -4.6, 4.6, -52, -30, AN)); settle(o); L = [o]; z0 = -50.2; m0 = RF + 188
    L += [weighted(lathe('sfb', [(-9.4, 0), (-9.4, 4.4), (-8.8, 5.0), (8.8, 5.0), (9.4, 4.4), (9.4, 0)], AN, at=(-m0, 0, z0), axis='y', seg=36)), weighted(lathe('safe', [(-11.8, 0), (-11.8, 2.7), (-11.2, 3.3), (11.2, 3.3), (11.8, 2.7), (11.8, 0)], ST, at=(-m0, 0, z0), axis='y', seg=28))]
    lk = prism('lock', [(RF + 112, BOT + 1, 1), (RF + 113, -52, 2), (RF + 119, -57.6, 1.6), (RF + 122, -56.4, 1), (RF + 121, BOT + 1)], PH, 9.4, 12.2); L.append(fin(lk, .5, 2)); return L


def saddle():
    """몸통 왼쪽에 나사로 붙인 탄 걸이. 세워 꽂은 산탄 여섯 발"""
    y0 = HW + .2; pl = prism('sp', [(RF + 9, -33, 4), (RF + 139, -33, 4), (RF + 139, 3.5, 3), (RF + 9, 3.5, 3)], AN, y0 - 1.2, y0 + 2.2); fin(pl, .5, 2); yc, r = y0 + 2.2 + 10.9, 10.25; M_ = [RF + 18.5 + 22.2 * i for i in range(6)]; L = [pl]
    b = box('holder', M_[0] - r - 2, M_[-1] + r + 2, y0 + 1.6, y0 + 7.0, -29, -9, RU); join(b, *[lathe('c', [(-29, r + 2.0), (-9, r + 2.0)], RU, at=(-m, yc, 0), axis='z', seg=36) for m in M_]); [cut(b, lathe('c', [(-40, r - .15), (2, r - .15)], RU, at=(-m, yc, 0), axis='z', seg=28)) for m in M_]; L.append(fin(b, .7, 2, 40))      # 물결처럼 이어진 여섯 고리
    for i, m in enumerate(M_):
        z = 13.4 + (.0, .7, -.4, .3, -.8, .5)[i]; h = lathe('sh', [(z - 1.5, 0), (z - 1.5, 2.6), (z - .1, 2.8), (z, 3.4), (z, 10.4), (z - .5, 11.0), (z - 1.5, 11.0), (z - 1.9, 10.3), (z - 2.3, 10.1), (z - 17, 10.1), (z - 17.4, 9.8)], BR, at=(-m, yc, 0), axis='z', seg=32); u = lathe('su', [(z - 17, 9.85), (z - 56, 9.85), (z - 58, 9.3), (z - 58.8, 8.0), (z - 58.4, 6.6), (z - 56.8, 5.2), (z - 56.6, 0)], 'redshell', at=(-m, yc, 0), axis='z', seg=32); L += [weighted(h), weighted(u), weighted(lathe('pr', [(z - 1.6, 2.6), (z - 1.3, 2.4), (z - 1.3, 0)], ST, at=(-m, yc, 0), axis='z', seg=16))]
    for m in (RF + 22, RF + 126): L.append(pin(m, -.6, 3.0, 1.4, ST)); L[-1].data.transform(TR(0, y0 + 2.0, 0))
    return L


def trigger():
    P = [(RF + 167, -40), *spl((RF + 168.6, -47), (RF + 171.6, -52.4), (RF + 172.4, -58.0), (RF + 170.6, -63.6)), (RF + 168.4, -67.6, 1), (RF + 170.4, -69.0, 1), *spl((RF + 175.6, -64.0), (RF + 177.6, -58.0), (RF + 177.2, -51.6), (RF + 176.0, -46)), (RF + 177, -40)]; return [settle(puff('trig', P, ST, 4.0, 2.3, step=2., grid=3., k=4))]


def topmount():
    r = picatinny('top', RF + 6, 14, RAIL, AN, 0, base=1.4); cut(r, loft('c', [ring(m, TOP - .02, -20, HW, e=2.35) for m in (RF - 5, RF + 142)], AN)); fin(r, .28, 1, 30); L = [r]
    for q in SCR: L.append(weighted(lathe('ts', [(TOP + 1.0, 2.6), (TOP + 4.2, 2.6), (TOP + 4.5, 2.3), (TOP + 4.5, 0)], ST, at=(-(RF + q), 0, 0), axis='z', seg=20)))
    return L


def bolt():
    u = RF + 16; b = lathe('blt', [(u, 0), (u, 10.6), (u + .8, 12.2), (u + 74, 12.2), (u + 75, 11.4), (u + 75, 0)], 'stainless', seg=56); cut(b, prism('c', [(u - 2, -2.4), (u + 24, -2.4, 1), (u + 24, 4.6, 1), (u - 2, 4.6)], ST, -20, -10.4)); M_ = np.linspace(u + 34, u + 78, 11); cut(b, prism('c', [(m, min(12.4, rtop(m + TRAVEL) - 2.6 - 3.4 * min(1, max(0, (m - u - 40) / 14)))) for m in M_] + [(u + 78, 20), (u + 34, 20)], ST, -20, 20)); fin(b, .3, 2, 30); e = prism('ext', [(u + 1, -1.8, 1), (u + 23.4, -1.8, .6), (u + 23.4, 4.0, .6), (u + 1, 4.0, 1)], PH, -12.0, -10.0); fin(e, .4, 2); c = box('car', u + 6, u + 82, -11.6, 11.6, -19, -10.6, PH); return [b, e, fin(c, 1.0, 2)]


def lifter():
    """아래 장전구를 막는 올림판. 앞쪽이 위로 들린다. 축은 뒤쪽"""
    a, b = RF + 24, RF + 95; o = loft('lift', [[(-m, y, z + dz) for y, z in ((-10.6, 0), (-7, -1.6), (0, -2.4), (7, -1.6), (10.6, 0), (10.6, 1.5), (7, -.1), (0, -.9), (-7, -.1), (-10.6, 1.5))] for m, dz in ((a, BOT + 6.5), (a + 8, BOT + 5.0), (a + 40, BOT + 3.8), (b, BOT + 3.4))], ST); return [fin(o, .35, 2, 35)], (-b, 0, BOT + 4)


def rounds():
    """산탄 한 발. 밑동이 x=0, 앞이 +x"""
    h = weighted(ahead(lathe('head', [(1.6, 0), (1.6, 2.6), (.2, 2.8), (0, 3.4), (0, 10.6), (.4, 11.2), (1.5, 11.2), (1.9, 10.5), (2.3, 10.2), (17.0, 10.2), (17.5, 9.9), (17.5, 8)], BR, seg=40))); b = lathe('hull', [(17, 9.9), (56.6, 9.9), (58.6, 9.3), (59.4, 8.0), (59.2, 6.8), (57.4, 5.4), (56.9, 0)], 'redshell', seg=40)
    for i in range(6): cut(b, moved(box('c', 57.6, 62, -.35, .35, 0, 9.0, 'redshell'), RX(60 * i)))
    return [h, weighted(ahead(b)), weighted(ahead(lathe('prim', [(1.7, 0), (1.3, 1.6), (1.4, 2.5), (1.7, 2.6)], ST, seg=20)))]


# ------------------------------------------------------------------ 앞쪽
def barrel(m0, t0, bead=True):
    """맨 총열, 고리, 탄창관. m0 총구 어깨, t0 탄창관 끝"""
    br = lathe('barrel', [(m0 - 13, 9.25), (m0 - 13, 9.8), (m0 - 12.5, 10.2), (m0 - .3, 10.2), (m0, 10.95), (m0 + 170, 11.1), (RF - 60, 12.2), (RF - 8, 12.8), (RF + 13, 12.8)], PH, seg=72); cut(br, lathe('c', [(m0 - 20, 9.3), (m0 + 90, 9.3), (m0 + 90, 0)], PH, seg=48)); weighted(br); L = [br]
    tb = lathe('tube', [(t0, 11.4), (t0, TR0 - .7), (t0 + .7, TR0), (RF + 16, TR0)], PH, at=(0, 0, TZ), seg=64); L.append(weighted(tb)); g = lathe('gr', [(t0 + 9, 0), (t0 + 9, 14.8), (t0 + 10, 15.6), (t0 + 25, 15.6), (t0 + 26, 14.8), (t0 + 26, 0)], PH, at=(0, 0, TZ), seg=56)
    w = prism('web', [(t0 + 9.6, TZ + 15, 2), (t0 + 9.6, -7), (t0 + 44, -7), (t0 + 27, TZ + 15.4, 4), (t0 + 25.4, TZ + 13)], PH, -5.6, 5.6); join(g, w); cut(g, lathe('c', [(t0, TR0 - .15), (t0 + 60, TR0 - .15)], PH, at=(0, 0, TZ), seg=52)); cut(g, lathe('c', [(t0 - 9, 10.6), (t0 + 90, 10.6)], PH, seg=48)); L.append(fin(g, .5, 2))
    if bead:
        top = lambda m: RIB; a_, b_ = m0 + 8.0, RF + .6; L.append(matted(a_, b_, 7.8, top, up=0., foot=2.5, shoulder=1.05)); n = int(round((b_ - a_) / 38.)); R0 = lambda m: float(np.interp(m, [m0, m0 + 170, RF - 60, RF], [10.95, 11.1, 12.2, 12.8]))
        for i in range(n + 1): m = a_ + 6 + (b_ - a_ - 10) * i / n; h = 2.6 if 0 < i < n else 5.0; p = prism('rp', [(m - h - 1.6, R0(m) - 1.2), (m - h, RIB - 2.3, 1.2), (m + h, RIB - 2.3, 1.2), (m + h + 1.6, R0(m) - 1.2)], PH, -2.0, 2.0); L.append(fin(p, .3, 1))
        q = m0 + 15.5; L += [weighted(lathe('bb', [(RIB - .4, 0), (RIB - .4, 2.3), (RIB + .5, 2.3), (RIB + 1.6, 1.25), (SIGHT - 1.2, 1.15)], PH, at=(-q, 0, 0), axis='z', seg=24)), weighted(lathe('bead', [(-2.1 * cos(a), 2.1 * sin(a)) for a in [k * pi / 12 for k in range(13)]], BR, at=(-q, 0, SIGHT - .2), axis='z', seg=24)), weighted(lathe('mb', [(RIB - .4, 0), (RIB - .4, 1.5), (RIB + .3, 1.5)] + [(RIB + .5 + 1.15 * sin(t), 1.15 * cos(t)) for t in [k * pi / 12 for k in range(7)]], 'stainless', at=(-(RF - 150), 0, 0), axis='z', seg=20))]
    return L


def bars(p1):
    """앞손잡이 뒤로 나온 고리와 두 줄 작동봉"""
    c = lathe('coll', [(p1 - 4, 13.6), (p1 - 4, 15.2), (p1 + 1.4, 15.2), (p1 + 2.0, 14.6), (p1 + 2.0, 13.6), (p1 - 4, 13.6)], PH, at=(0, 0, TZ), seg=56); L = [weighted(c)]
    for e in (-1, 1): L.append(fin(prism('bar', [(p1 - 2, TZ + 2.0), (RF + 60, TZ + 2.0, 1), (RF + 60, TZ + 14.0, 1), (p1 - 2, TZ + 14.0)], PH, e * 13.3, e * 14.8), .3, 2))
    return L


def sect(w, zt, zb, K=22, e=2.7, cut_=0.):
    """앞손잡이 단면: 위가 열린 U 모양의 겉면. 위쪽 두 모서리에서 시작해 아래로 돈다"""
    zc = (zt + zb) / 2 + 2; O = []
    for k in range(K + 1):
        t = -pi * (k / K); O.append((w * np.sign(cos(t)) * abs(cos(t)) ** (2 / e), zc + (zc - zb) * np.sign(sin(t)) * abs(sin(t)) ** (2 / e)))
    return [(w * .93, zt), (w * .985, zt - 3)] + O + [(-w * .985, zt - 3), (-w * .93, zt)]


def pump(p0, p1, n):
    """골이 진 앞손잡이"""
    R_ = []; W, ZT = 21.0, -7.6; pit = (p1 - p0 - 34) / n
    ZB = lambda m: -50.0 - 3.4 * (m - p0) / (p1 - p0)
    def add(m, d, e=1.):
        A, B_ = (sect(W * e - q, ZT - (1 - e) * 20, ZB(m) + (1 - e) * 26 + q) for q in (0, d)); k = lambda z: max(0, min(1, (-17 - z) / 9)); R_.append([(-m, y0 + (y1 - y0) * k(z0), z0 + (z1 - z0) * k(z0)) for (y0, z0), (y1, z1) in zip(A, B_)] if 0 < e == 1 and p0 + 5 < m < p1 - 5 else [(-m, y, z) for y, z in B_])
    add(p0, 1.6, .93); add(p0 + 1.4, .4, .95); add(p0 + 5, 0, .97); add(p0 + 14, 0)
    for i in range(n):
        a = p0 + 17 + pit * i
        for u, d in ((.10, 0), (.20, .35), (.30, 1.7), (.42, 2.1), (.58, 2.1), (.70, 1.7), (.80, .35), (.90, 0)): add(a + pit * u, d)
    add(p1 - 14, 0); add(p1 - 5, 0, .98); add(p1 - 1.2, .4, .97); add(p1, 1.6, .95); o = loft('pump', R_, PO); cut(o, lathe('c', [(p0 - 9, 14.4), (p1 + 9, 14.4)], PO, seg=48)); cut(o, lathe('c', [(p0 - 9, TR0 + .5), (p1 + 9, TR0 + .5)], PO, at=(0, 0, TZ), seg=48)); return [weighted(o)] + bars(p1)


def railpump(p0, p1):
    """세 면에 레일이 달린 앞손잡이"""
    P = [(-15.4, -7.6, 1.5), (-17.6, -13, 2), (-17.6, TZ - 10, 3), (-10, TZ - 17.6, 3), (10, TZ - 17.6, 3), (17.6, TZ - 10, 3), (17.6, -13, 2), (15.4, -7.6, 1.5)]; o = bar('rpump', P, AN, p0, p1); cut(o, lathe('c', [(p0 - 9, 14.4), (p1 + 9, 14.4)], AN, seg=48)); cut(o, lathe('c', [(p0 - 9, TR0 + .5), (p1 + 9, TR0 + .5)], AN, at=(0, 0, TZ), seg=48)); H = []
    for e in (-1, 1):
        for i in range(5): c = prism('c', [(-7, -2.2, 2.1), (7, -2.2, 2.1), (7, 2.2, 2.1), (-7, 2.2, 2.1)], AN, 12, 40, 4); c.data.transform(TR(p0 + 19 + 27.0 * i, 0, TZ) @ RX(-45 if e > 0 else -135)); H.append(c)
    cut(o, lump('c', H, AN)); L = [fin(o, .6, 1, 28)]; n = int((p1 - p0 - 8 - 4.777) / 10.007) + 1; L0 = (n - 1) * 10.007 + 4.777; s = (p0 + p1 - L0) / 2
    for t in (90, 180, 270): r = picatinny('prail', s, n, 23.4, AN, 0, base=0.6); r.data.transform(TR(0, 0, TZ) @ RX(t)); L.append(fin(r, .28, 1, 30))
    return L + bars(p1)


def shield(a, b):
    """총열 위 구멍 뚫린 방열판"""
    R0, R1, A = 15.6, 16.8, radians(118); K = 32; T_ = [-A + 2 * A * k / K for k in range(K + 1)]; S_ = [(R1 * sin(t), R1 * cos(t)) for t in T_] + [(R0 * sin(t), R0 * cos(t)) for t in reversed(T_)]; o = bar('shield', S_, PH, a, b); H = []; n = int((b - a - 20) / 19.0)
    for r, t in enumerate((-78, -39, 0, 39, 78)):
        for i in range(n - (r % 2)): c = lathe('c', [(10, 4.9), (24, 4.9)], PH, axis='z', seg=18); c.data.transform(TR(a + 16 + 19.0 * i + (9.5 if r % 2 else 0), 0, 0) @ RX(t)); H.append(c)
    cut(o, lump('c', H, PH)); L = [round_x(fin(o, .3, 1, 38), 24)]
    for m in (a + 5, b - 5):
        c = lathe('band', [(m - 4.2, 12.0), (m - 4.2, 17.0), (m - 3.8, 17.4), (m + 3.8, 17.4), (m + 4.2, 17.0), (m + 4.2, 12.0)], PH, seg=48); cut(c, box('c', m - 9, m + 9, -30, 30, -40, -9.0, PH)); L.append(fin(c, .3, 1, 50))
    return L


def ghost(m):
    """고리형 가늠쇠"""
    b = prism('gb', [(m - 11, 15.2), (m - 11, 17.0, 1), (m - 7, 18.4, 1), (m + 9, 18.4, 1), (m + 14, 17.0, 1), (m + 14, 15.2)], PH, -7.6, 7.6); join(b, lathe('gh', [(m - 6, 8.4), (m - 6, 10.6), (m + 7, 10.6), (m + 7, 8.4), (m - 6, 8.4)], PH, at=(0, 0, SIGHT + 3.2), seg=44)); cut(b, lathe('c', [(m - 20, 8.4), (m + 20, 8.4)], PH, at=(0, 0, SIGHT + 3.2), seg=44)); return [fin(b, .4, 2), fin(prism('gpst', [(m - 1.5, 15), (m - 1.5, SIGHT, .4), (m + 2.0, SIGHT, .4), (m + 4.0, 15)], PH, -1.0, 1.0), .2)]


# ------------------------------------------------------------------ 탄창관 끝 (원점이 관 끝의 가운데)
def cap():
    a = lathe('cap', [(9.0, 13.4), (9.0, 15.0), (8.2, 15.8), (-9.0, 15.8), (-11.4, 14.6), (-13.4, 11.4), (-14.2, 7.0), (-14.4, 0), ], PH, seg=72); H = []
    for i in range(24): H.append(lathe('c', [(-6.6, 1.05), (9.6, 1.05)], PH, at=(0, 16.1 * cos(i * pi / 12), 16.1 * sin(i * pi / 12)), seg=6))
    cut(a, lump('c', H, PH)); fin(a, .3, 1, 30); s = lathe('stud', [(-22.0, 0), (-22.0, 3.4), (-21, 4.2), (-17.4, 4.2), (-16.4, 3.0), (-14, 3.0), (-13.8, 4.4), (-12, 4.4)], PH, seg=28); cut(s, lathe('c', [(-9, 1.3), (9, 1.3)], PH, at=(19.4, 0, 0), axis='y', seg=16)); return [a, fin(s, .25, 2)]


def extension():
    e0 = -132.; t = lathe('xt', [(-10, TR0), (e0 + 16, TR0)], PH, seg=64); n = lathe('xn', [(12, 13.4), (12, 14.6), (11.2, 15.4), (-11.2, 15.4), (-12, 14.6), (-12, 13.0)], PH, seg=72); H = [lathe('c', [(-9, .95), (9.6, .95)], PH, at=(0, 15.7 * cos(i * pi / 14), 15.7 * sin(i * pi / 14)), seg=8) for i in range(28)]; cut(n, lump('c', H, PH)); fin(n, .3, 1, 30)
    c = lathe('xc', [(e0 + 18, 13.0), (e0 + 18, 14.8), (e0 + 17, 15.4), (e0 + 4, 15.4), (e0 + 1.4, 14.2), (e0, 11.4), (e0, 0)], PH, seg=64); H = [lathe('c', [(e0 + 5.6, .9), (e0 + 15.6, .9)], PH, at=(0, 15.6 * cos(i * pi / 12), 15.6 * sin(i * pi / 12)), seg=8) for i in range(24)]; cut(c, lump('c', H, PH)); fin(c, .3, 1, 30); return [weighted(t), n, c] + clamp(-64, -38)


def clamp(a, b):
    """관과 총열을 함께 무는 고리"""
    u = -TZ; o = lathe('cl', [(a, 16.6), (b, 16.6)], AN, seg=56); join(o, lathe('cl2', [(a, 14.6), (b, 14.6)], AN, at=(0, 0, u), seg=56)); join(o, prism('cw', [(a, 6), (a, u - 4), (b, u - 4), (b, 6)], AN, -12.4, 12.4)); cut(o, lathe('c', [(a - 5, TR0 + .02), (b + 5, TR0 + .02)], AN, seg=56)); cut(o, lathe('c', [(a - 5, 11.05), (b + 5, 11.05)], AN, at=(0, 0, u), seg=56)); m = (a + b) / 2
    fin(o, .6, 2, 30); return [o] + [weighted(lathe('cs', [(-13.6, 0), (-13.6, 3.0), (-12.9, 3.6), (12.9, 3.6), (13.6, 3.0), (13.6, 0)], ST, at=(-m, 0, 15.4), axis='y', seg=28))]


# ------------------------------------------------------------------ 개머리판
def ribs(o, z0, z1, n, m=RU, w=11.0, d=1.3, h=1.7):
    """고무 받침 뒷면에 가로 홈을 판다"""
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); H = []
    for z in np.linspace(z0, z1, n):
        q = t.ray_cast(Vector((-3000, 0, z)), Vector((1, 0, 0)))[0]
        if q: H.append(prism('c', [(-q.x - d, z - h / 2), (-q.x + 9, z - h / 2), (-q.x + 9, z + h / 2), (-q.x - d, z + h / 2)], m, -w, w))
    return cut(o, lump('c', H, m))


def stud(m0, z0, tilt=0., mt=PH):
    """멜빵 고리 꼭지. 아래로 나온다"""
    o = lathe('stud', [(1, 0), (1, 4.6), (-.8, 4.6), (-1.4, 3.0), (-4.4, 3.0), (-5.4, 4.2), (-9.4, 4.2), (-10.4, 3.4), (-10.4, 0)], mt, axis='z', seg=24); cut(o, lathe('c', [(-9, 1.4), (9, 1.4)], mt, at=(0, 0, -7.2), axis='y', seg=14)); o.data.transform(TR(m0, 0, z0) @ RY(tilt)); return fin(o, .25, 1)


def butt(o, top, bot, thick=18., wood=False):
    """개머리판 뒤를 비스듬히 잘라 고무 받침을 만든다. top, bot 은 뒷면 위아래 (m, z)"""
    pv = (top[0] + bot[0]) / 2 - thick, (top[1] + bot[1]) / 2; t = TR(pv[0], 0, pv[1]) @ RY(-math.degrees(math.atan2(top[0] - bot[0], top[1] - bot[1]))) @ TR(pv[0], 0, pv[1]).inverted(); q = t.inverted(); m0 = pv[0]; moved(o, q); p = ribs(slab(copy(o, RU), m0 + (1.6 if wood else .5), None), top[1] - 22, bot[1] + 18, 10); L = [p] + ([slab(copy(o, PO), m0 + .25, m0 + 1.35)] if wood else []); slab(o, None, m0)
    for x in [o] + L: settle(moved(x, t))
    return [o] + L


def seat(o, m):
    """몸통 뒷면에 맞닿게 앞을 잘라 낸다"""
    return cut(o, box('c', RF + 100, RB - .3, -40, 40, -46.6, 40, m))


def square(m, z, r, q):
    """몸통과 맞닿는 아래 모서리는 덜 둥글게 해서 틈이 보이지 않게"""
    t = np.clip((RB + 16 - m) / 13, 0, 1) * np.clip((z + 62) / 11, 0, 1) * np.clip((-z - 12) / 14, 0, 1); return r + t * (np.minimum(r, q) - r)


def st_wood():
    """나무 개머리판"""
    b = RB; T_, B_ = (b + 334, -41.0), (b + 326, -162.0); P = [(b - 20, 0), (b, -.6), *spl((b + 9, -4.0), (b + 26, -11.4), (b + 46, -17.8), (b + 70, -21.0), (b + 100, -22.4), (b + 180, -28.4), (b + 326, -40.6)), (*T_, 7), (*B_, 9), *spl((b + 312, -157.6), (b + 215, -128), (b + 120, -98.0), (b + 84, -88.6), (b + 62, -83.0), (b + 46, -73.0), (b + 34, -60.0), (b + 20, -50.4), (b + 6, -46.0)), (b - 20, -44.4)]
    rear = lambda z: T_[0] + (B_[0] - T_[0]) * (z - T_[1]) / (B_[1] - T_[1]); W = lambda m, z: np.interp(m - b, [0, 30, 62, 110, 200, 330], [15.9, 16.4, 17.0, 19.4, 21.6, 22.2]); R = lambda m, z: square(m, z, np.minimum(np.interp(m - b, [0, 26, 60, 130, 330], [14.4, 16, 16.8, 18.6, 18.0]), np.interp(rear(z) - m, [0, 8, 22], [7, 12, 19])), 7.); o = seat(puff('wstock', P, WD, W, R, step=7., grid=11., k=7), WD); return butt(o, T_, B_, 19, True) + [stud(b + 280, -147.9, 16.6)]


def st_poly():
    """권총손잡이가 달린 플라스틱 개머리판"""
    b = RF; T_, B_ = (b + 504, -41.4), (b + 481.6, -149.4); P = [(b + 178, 0), (b + 198, -.6), *spl((b + 203, -3.0), (b + 211.6, -6.6), (b + 230, -12.3), (b + 248, -16.4), (b + 267, -18.9), (b + 294, -21.9), (b + 340, -26.2), (b + 386, -30.4), (b + 480, -39.4)), (*T_, 9), (*B_, 9), *spl((b + 469, -146.0), (b + 432, -132.0), (b + 386, -113.6), (b + 340, -93.6), (b + 294, -71.4), (b + 267, -57.8), (b + 252, -52.2), (b + 242, -52.6), (b + 235, -57.6), (b + 231.6, -66.0), (b + 232, -75.6), (b + 235.5, -88.5), (b + 243, -105.6), (b + 252, -124.0), (b + 260, -140.0)), (b + 264, -148.6, 4), (b + 212, -157.4, 4), (b + 208, -151.4, 2), *spl((b + 212.4, -146.0), (b + 213.6, -138.0), (b + 213.0, -128.0), (b + 210, -112.4), (b + 204, -94.6), (b + 197.4, -84.0), (b + 194, -76.0), (b + 194.6, -68.0), (b + 196.6, -60.0), (b + 195.8, -52.6)), (b + 193.4, -46.0), (b + 178, -46.0)]; rear = lambda z: T_[0] + (B_[0] - T_[0]) * (z - T_[1]) / (B_[1] - T_[1])
    G_ = lambda m, z: np.clip((-z - 50) / 26, 0, 1) * np.clip((b + 262 - m) / 26 + np.clip((-z - 90) / 30, 0, 1), 0, 1) * (m < b + 275)
    def W(m, z): g = G_(m, z); w = np.interp(m - b, [198, 230, 262, 310, 400, 500], [15.9, 16.0, 16.8, 18.4, 20.6, 21.4]); return w + g * (np.interp(-z, [60, 84, 120, 146, 157], [15.6, 14.2, 14.8, 16.4, 18.0]) - w)
    def R(m, z): g = G_(m, z); r = np.interp(m - b, [198, 224, 260, 330, 500], [14.4, 15.0, 15.0, 14.0, 13.6]); r = r + g * (13.0 - r); r = square(m, z, np.minimum(r, np.interp(rear(z) - m, [0, 8, 22], [6, 11, 16])), 3.); return np.where((z < -140) & (m < b + 270), np.minimum(r, np.interp(-z, [140, 153], [13, 5])), r)
    Z = [([(b + 200, -66, 5), (b + 222, -62, 6), (b + 226, -78, 6), (b + 238, -110, 6), (b + 250, -136, 5), (b + 220, -141, 5), (b + 217, -114, 8), (b + 208, -90, 6)], 'checker', .35)]; o = seat(puff('pstock', P, PT, W, R, step=6., grid=9.5, k=7, zones=Z), PT); return butt(o, T_, B_, 20) + [stud(b + 436, -133.2, 22)]


def st_grip():
    """권총손잡이만"""
    b = RB; P = [(b - 20, 0), (b, -.6), *spl((b + 6, -3.6), (b + 18, -10.6), (b + 29, -21.6), (b + 37, -37.0), (b + 42, -56.0), (b + 47, -78.0), (b + 55, -104.0), (b + 63, -128.0), (b + 67, -142.0)), (b + 68.6, -149.0, 9), (b + 25, -157.6, 8), *spl((b + 22.6, -147.0), (b + 18.4, -133.6), (b + 13.0, -124.6), (b + 13.4, -112.0), (b + 7.0, -102.6), (b + 7.0, -90.0), (b + 1.0, -79.6), (b + .6, -67.0), (b - 1.6, -56.0)), (b - 4.6, -46.0), (b - 20, -46.0)]
    W = lambda m, z: np.interp(-z, [0, 40, 60, 90, 120, 150], [15.9, 15.9, 15.0, 15.8, 16.4, 17.6]); R = lambda m, z: square(m, z, np.interp(-z, [0, 40, 70, 140, 158], [14.4, 14.6, 14.0, 13.6, 6.5]), 3.); Z = [([(b + 8, -62, 6), (b + 31, -54, 6), (b + 39, -74, 6), (b + 55, -118, 6), (b + 61, -138, 5), (b + 30, -144, 5), (b + 22, -121, 6), (b + 12, -88, 6)], 'checker', .35)]; o = settle(seat(puff('pgrip', P, RU, W, R, step=5., grid=8., k=7, zones=Z), RU)); c = lathe('sc', [(0, 0), (0, 4.0), (-1.2, 4.6), (-2.2, 4.6), (-2.2, 0)], ST, axis='z', seg=28); c.data.transform(TR(b + 47, 0, -152.4) @ RY(11.2)); return [o, weighted(c)]


def build():
    G = {}; G['body'] = dict(main=receiver() + plate() + saddle(), topmount=topmount(), bolt=bolt(), trigger=(trigger(), (-(RF + 173), 0, -42)), lifter=lifter(), rounds=rounds())
    G['front/std'] = dict(main=barrel(0, TUBE['std']), pump=pump(*PMP['std'], 11)); G['front/short'] = dict(main=barrel(114.3, TUBE['short']), pump=pump(*PMP['short'], 7)); G['front/rail'] = dict(main=barrel(0, TUBE['rail'], False) + shield(62, RF - 3) + ghost(74), pump=railpump(*PMP['rail']))
    G['stock/wood'] = dict(main=st_wood()); G['stock/poly'] = dict(main=st_poly()); G['stock/grip'] = dict(main=st_grip()); G['mag/5'] = dict(main=cap()); G['mag/7'] = dict(main=extension()); return G
