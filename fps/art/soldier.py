"""적 병사: MakeHuman(CC0) 몸과 옷본 위에 장비를 직접 만들어 얹는다. python soldier.py 총_uv.blend 폴더 data폴더
좌표는 게임과 같다: y 위, 얼굴은 +z, 왼쪽이 +x. 단위 m"""
import bpy, sys, os, json, gzip, base64, numpy as np; from math import sin, cos, pi, radians
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mh, rig, mocap; from rig import B, NB, nz; from scipy.ndimage import gaussian_filter, map_coordinates
from mathutils import Vector; from mathutils.bvhtree import BVHTree; from PIL import Image
K = 1.83 / 2.205; NK = 23
MAP = {'root': 'hips', 'spine05': 'hips', 'spine04': 'spine', 'spine03': 'spine', 'spine02': 'chest', 'spine01': 'chest', 'neck01': 'neck', 'neck02': 'neck', 'neck03': 'neck', 'head': 'head', 'breast': 'chest', 'pelvis': 'hips', 'clavicle': 'clav', 'shoulder01': 'clav', 'upperarm01': 'arm', 'upperarm02': 'arm', 'lowerarm01': 'fore', 'lowerarm02': 'fore', 'wrist': 'hand', 'upperleg01': 'thigh', 'upperleg02': 'thigh', 'lowerleg01': 'shin', 'lowerleg02': 'shin', 'foot': 'foot', 'toe1-1': 'toe'}
M = {n: i for i, n in enumerate(['shirt', 'pants', 'boot', 'knit', 'glove', 'helmet', 'vest', 'web', 'plastic', 'lens', 'mag', 'patch'])}


def gweights(P):
    nm, wo, wb, wv = mh.weights(); m, _ = mh.base(); par = {b['name']: b['parent'] for b in m['bones']}; T = []
    for n in nm:
        q = n
        while True:
            s, c = (q[:-2], q[-1]) if q[-2:] in ('.L', '.R') else (q, '')
            if s in MAP: t = MAP[s]; T.append(B[t] if t in B else B[t + c]); break
            if s.startswith('toe'): T.append(B['toe' + c]); break
            if s.startswith(('finger', 'metacarpal')): T.append(B['hand' + c]); break
            q = par[q]
            if not q: T.append(0); break
    W = np.zeros((len(P), NK)); T = np.array(T)
    for i in range(len(P)): s = slice(wo[i], wo[i + 1]); np.add.at(W[i], T[wb[s]], wv[s])
    return W / np.maximum(W.sum(1, keepdims=True), 1e-6)


class Build:
    def __init__(s): s.V, s.F, s.U, s.W, s.M = [], [], [], [], []; s.n = 0
    def add(s, V, F, m, W, U=None, um=None):
        """W: (n, NK) 또는 뼈 이름. U: 면마다 uv 가 다르면 (점번호로 나눠진) 것"""
        V = np.asarray(V, float); W = np.tile(np.eye(NK)[B[W]], (len(V), 1)) if isinstance(W, str) else W; T = []
        for f in F: T += [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)]
        T = np.array([t for t in T if len(set(t)) == 3]); s.V.append(V); s.F.append(T + s.n); s.U.append(np.zeros((len(V), 2)) if U is None else U); s.W.append(W); s.M.append(np.full(len(V), M[m] if isinstance(m, str) else 0) if isinstance(m, str) else m); s.n += len(V)
    def done(s): return [np.concatenate(x) for x in (s.V, s.F, s.U, s.W, s.M)]


def rbox(w, h, d, r=.006, seg=2, puff=0.):
    """모서리가 둥근 상자 (가운데 원점). puff: 가운데가 부푼 정도"""
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.); [setattr(v, 'co', Vector((v.co.x * w, v.co.y * h, v.co.z * d))) for v in bm.verts]; bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=seg, affect='EDGES', profile=.5)
    if puff: bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > min(w, h) * .5], cuts=3, use_grid_fill=True)
    V = np.array([v.co for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
    if puff: q = np.clip(1 - (2 * V[:, 0] / w) ** 2, 0, 1) * np.clip(1 - (2 * V[:, 1] / h) ** 2, 0, 1); V[:, 2] += np.sign(V[:, 2]) * puff * np.sqrt(q)
    return V, F
def decim(V, F, W, k):
    from scipy.spatial import cKDTree
    me = bpy.data.meshes.new('d'); me.from_pydata([tuple(p) for p in V], [], [tuple(map(int, f)) for f in F]); o = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(o); q = o.modifiers.new('d', 'DECIMATE'); q.ratio = k; m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); v = np.array([p.co for p in m.vertices]); f = [tuple(p.vertices) for p in m.polygons]; bpy.data.objects.remove(o); return v, f, W[cKDTree(V).query(v)[1]]
def tube(P, r, seg=8, flat=1.):
    P = np.array(P, float); V, F = [], []; up = np.array([0, 1., .13])
    for i, p in enumerate(P):
        d = nz(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); a = nz(np.cross(d, up)); b = np.cross(a, d); V += [p + (a * cos(t) + b * sin(t) * flat) * r for t in [2 * pi * j / seg for j in range(seg)]]
    F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(P) - 1) for j in range(seg)]; return np.array(V), F + [tuple(range(seg))[::-1], tuple(range((len(P) - 1) * seg, len(P) * seg))]


def soldier(gun, tmp):
    P = mh.male(.62, .6); lo = P[:, 1].min(); P[:, 1] -= lo; P *= K; mh_j = mh.joints; W = gweights(P); r = rig.human(P, K * 1.02); O = Build(); FB, _, _, reg = mh.faces()
    # 옷과 군화
    for n, pick in (('outfit_male_casualsuit03', None), ('shoes_shoes03', 'boot')):
        m, V, F, U, uv, rf, w = mh.proxy(n, P); F = np.asarray(F); U = np.asarray(U); G = (W[rf] * w[..., None]).sum(1); G /= G.sum(1, keepdims=True); key, inv = np.unique(np.stack([F.ravel(), U.ravel()], 1), axis=0, return_inverse=True); V2, U2, G2 = V[key[:, 0]], uv[key[:, 1]], G[key[:, 0]]; F2 = inv.reshape(-1, 4)
        if pick: O.add(V2 * [1, 1, 1], F2, pick, G2, U2)
        else:
            # 바지는 다리·엉덩이 무게가 큰 덩어리
            par = np.arange(len(V)); 
            def find(i):
                while par[i] != i: par[i] = par[par[i]]; i = par[i]
                return i
            for f in F:
                a = find(f[0])
                for b in f[1:]: par[find(b)] = a
            root = np.array([find(i) for i in range(len(V))]); leg = G[:, [B[x + c] for x in ('thigh', 'shin') for c in 'LR']].sum(1); pants = {q for q in np.unique(root) if leg[root == q].mean() > .35}; ip = np.array([x in pants for x in root])[key[:, 0]]; N = np.zeros_like(V); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); [np.add.at(N, F[:, k], fn) for k in range(4)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
            V2 = V2 + N[key[:, 0]] * np.where(ip, .006, .004)[:, None]; O.add(V2, F2, np.where(ip, M['pants'], M['shirt']), G2, U2); SV, SF, SG = V2, F2, G2
    # 복면과 장갑: 몸의 살을 부풀려 쓴다
    N = np.zeros_like(P); f = FB; fn = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]); [np.add.at(N, f[:, k], fn) for k in range(4)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; hd = W[:, [B['head'], B['neck']]].sum(1) > .5; HV = P.copy(); nb = [[] for _ in range(len(P))]
    for q in FB[hd[FB].all(1)]:
        for i in range(4): nb[q[i]] += [q[(i + 1) % 4], q[i - 1]]
    eye = (mh.joints(P)['eye.L'][0] + mh.joints(P)['eye.R'][0]) / 2; idx = [i for i in np.nonzero(hd)[0] if nb[i]]
    for _ in range(9):                                                                                # 얼굴의 자잘한 굴곡을 천이 덮은 듯 편다
        Q = HV.copy()
        for i in idx: Q[i] = HV[i] * .45 + HV[nb[i]].mean(0) * .55
        HV = Q
    HV += N * .0045; f = FB[(hd & (reg < 255))[FB].all(1)]; u, ix = np.unique(f, return_inverse=True); headV, headF = HV[u], ix.reshape(-1, 4); g = headF[(headV[headF][..., 1] < eye[1] + .074).all(1)]; u2, i2 = np.unique(g, return_inverse=True); O.add(*(lambda v, f, w: (v, f, 'knit', w))(*decim(headV[u2], i2.reshape(-1, 4), W[u][u2], .42)))
    ch = (P[:, 1] > 1.24) & (np.abs(P[:, 0]) < .115) & ((P[:, 2] > -.02) | (P[:, 1] > 1.44)) & (reg < 255) & (W[:, [B['chest'], B['neck'], B['clavL'], B['clavR'], B['spine']]].sum(1) > .5); f = FB[ch[FB].all(1)]; u, ix = np.unique(f, return_inverse=True); O.add(*(lambda v, f, w: (v, f, 'knit', w))(*decim(P[u] + N[u] * .001, ix.reshape(-1, 4), W[u], .5)))
    import hand; hit = hand.gun_distance(gun); hp = {}
    for c, h in (('R', hand.right(hit)), ('L', hand.left(hit))):
        if c == 'R': h.ang[h.bones.index('finger2-1')] = (radians(10), 0, 0); hand.fire(h, hit)
        w = h.bones.index('wrist'); X = h.fk(); R0, T0 = X[w]; hp[c] = (R0, R0 @ h.head[w] + T0); h.arm = R0 @ nz(h.head[0] - h.head[w]); V = (h.skin() - T0) @ R0; own = h.W[:, 1:].sum(1); J = r.J[B['hand' + c]]; V = (V - h.head[w]) / hand.S * K + J; q = V * 0; fn = np.cross(V[h.F[:, 1]] - V[h.F[:, 0]], V[h.F[:, 2]] - V[h.F[:, 0]]); [np.add.at(q, h.F[:, k], fn) for k in range(4)]; q /= np.linalg.norm(q, axis=1, keepdims=True) + 1e-9; g = np.zeros((len(V), NK)); g[:, B['hand' + c]] = own; g[:, B['fore' + c]] = 1 - own; O.add(*(lambda v, f, w: (v, f, 'glove', w))(*decim(V + q * .0022, h.F, g, .40)))
        if c == 'L':
            h.ang[:] = 0; h.place((-452, 44, -196), (.42, -.10, .90), (.05, -1., -.10), (-.62, .36, -.70)); R1, T1 = h.fk()[w]; hp['M'] = (R1, R1 @ h.head[w] + T1)
    # 몸통 겉면을 각도와 높이로 재 둔다
    tor = SG[:, [B[x] for x in ('hips', 'spine', 'chest', 'clavL', 'clavR', 'neck')]].sum(1) > .55; T = BVHTree.FromPolygons([tuple(p) for p in SV], [tuple(map(int, q)) for q in SF if tor[q].all()]); ys = np.linspace(.80, 1.60, 50); TH = np.linspace(-pi, pi, 91); cz = lambda y: np.interp(y, [.85, 1.1, 1.35, 1.55], [-.005, .005, -.012, -.03]); RR = np.zeros((50, 91))
    for i, y in enumerate(ys):
        for j, t in enumerate(TH): d = np.array([sin(t), 0, cos(t)]); o = np.array([0, y, cz(y)]); h = T.ray_cast(Vector(o + d * .6), Vector(-d), .6); RR[i, j] = .6 - h[3] if h[0] is not None else np.nan
    for i in range(50): q = np.isnan(RR[i]); RR[i, q] = np.interp(TH[q], TH[~q], RR[i, ~q]) if (~q).any() else .15
    RR = np.minimum(RR, .215); RR = np.concatenate([RR[:, :-1]] * 3, 1); RR = np.maximum(gaussian_filter(RR, (1.6, 2.2)), RR * .97)[:, 90:181]
    def surf(t, y, off=0.):
        one = np.ndim(t) == 0 and np.ndim(y) == 0; t, y = np.broadcast_arrays(np.atleast_1d(np.asarray(t, float)), np.atleast_1d(np.asarray(y, float))); t = (t + pi) % (2 * pi) - pi; q = map_coordinates(RR, [np.clip((y - ys[0]) / (ys[1] - ys[0]), 0, 49), (t + pi) / (TH[1] - TH[0])], order=1, mode='nearest') + off; p = np.stack([np.sin(t) * q, y, cz(y) + np.cos(t) * q], -1); return p[0] if one else p
    def tw(V, mode='chest'):
        """몸통 장비의 무게: 가슴판은 가슴뼈, 아래로 갈수록 허리"""
        g = np.zeros((len(V), NK)); y = V[:, 1]; a = np.clip((y - 1.02) / .20, 0, 1); a = a * a * (3 - 2 * a); g[:, B['chest']] = a if mode == 'chest' else 0; g[:, B['spine']] = (1 - a) if mode == 'chest' else 0
        if mode == 'belt': g[:, B['hips']] = 1
        return g
    def patch(t0, t1, y0, y1, th, m, nx=14, ny=12, rim=.12, base=.001, mode='chest', puff=0.):
        """몸에 붙은 판. y0, y1 은 각도 비율(-1~1)의 함수도 된다"""
        f0 = y0 if callable(y0) else lambda u: y0 + 0 * u; f1 = y1 if callable(y1) else lambda u: y1 + 0 * u; us = np.concatenate([[-1], np.linspace(-1, 1, nx), [1]]); vs = np.concatenate([[0], np.linspace(0, 1, ny), [1]]); V = []
        for b, v in enumerate(vs):
            for a, u in enumerate(us): e = 0. if a in (0, nx + 1) or b in (0, ny + 1) else 1.; k = min(1., min((1 - abs(u)) / rim, min(v, 1 - v) * 2 / rim) if rim else 1.); k = e * (.55 + .45 * np.sqrt(max(0, 1 - (1 - k) ** 2))); t = t0 + (t1 - t0) * (u + 1) / 2; y = f0(u) + (f1(u) - f0(u)) * v; V.append(surf(t, y, base * e + th * k + puff * e * (1 - u * u) * 4 * v * (1 - v) - (.004 if not e else 0)))
        n = nx + 2; V = np.array(V); F = [(b * n + a, b * n + a + 1, (b + 1) * n + a + 1, (b + 1) * n + a) for b in range(ny + 1) for a in range(n - 1)]; O.add(V, F, m, tw(V, mode))
    def mount(V, F, m, t, y, off, tilt=0., mode='chest', roll=0.):
        """물건을 몸 겉면에 바깥쪽을 보게 단다"""
        c = surf(t, y, off); z = nz(np.array([sin(t), 0, cos(t)]) + 0); e = 1e-2; z = nz(np.cross(surf(t, y + e) - surf(t, y - e), surf(t + e, y) - surf(t - e, y))) * 1.; z = z if z @ [sin(t), 0, cos(t)] > 0 else -z; z = nz(z * .7 + np.array([sin(t), 0, cos(t)]) * .3); x = nz(np.cross([0, 1, 0], z)); y_ = np.cross(z, x); R = np.stack([x, y_, z], 1); cr, sr = cos(roll), sin(roll); V = V @ np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]]).T; V = V @ R.T + c; O.add(V, F, m, tw(V, mode)); return R, c
    D = pi / 180
    ST = BVHTree.FromPolygons([tuple(p) for p in SV], [tuple(map(int, q)) for q in SF])
    # 방탄판 조끼: 앞판, 뒤판, 옆띠, 어깨끈
    cut = lambda u: 1.480 - .085 * np.clip((abs(u) - .55) / .45, 0, 1) ** 1.3; patch(-50 * D, 50 * D, 1.135, cut, .030, 'vest', 18, 16, .10); patch(130 * D, 230 * D, 1.120, lambda u: 1.490 - .09 * np.clip((abs(u) - .55) / .45, 0, 1) ** 1.3, .030, 'vest', 18, 16, .10)
    for s in (1, -1): patch(s * 44 * D, s * 136 * D, 1.13, 1.265, .013, 'vest', 14, 6, .10); [patch(s * 48 * D, s * 132 * D, y, y + .025, .0165, 'web', 14, 2, 0) for y in (1.142, 1.180, 1.218)]
    for y in (1.300, 1.338, 1.376, 1.414): patch(-36 * D, 36 * D, y, y + .023, .0335, 'web', 12, 2, 0); patch(146 * D, 214 * D, y - .03, y - .007, .0335, 'web', 12, 2, 0)
    for s in (1, -1):
        a, b = surf(s * 27 * D, 1.462, .029), surf(pi - s * 27 * D, 1.472, .029); k = ST.ray_cast(Vector((s * .098, 1.62, -.035)), Vector((0, -1, 0)), .4)[0]; top = np.array(k) + [0, .010, 0]; k2 = [np.array(ST.ray_cast(Vector((s * .097, 1.62, z)), Vector((0, -1, 0)), .4)[0]) + [0, .011, 0] for z in (.018, -.085)]; q = [a, k2[0] + [0, .002, .010], top, k2[1] + [0, .002, -.008], b]; C = np.array([[np.interp(t, [0, .25, .5, .75, 1], [p[k] for p in q]) for k in range(3)] for t in np.linspace(0, 1, 13)]); C = np.stack([np.convolve(np.pad(C[:, k], 1, mode='edge'), [.25, .5, .25], 'valid') for k in range(3)], 1); V = []; wd = np.array([1., 0, 0]) * .031
        for i, p in enumerate(C): d = nz(C[min(i + 1, 12)] - C[max(i - 1, 0)]); n = nz(np.cross(d, wd)); n = n if n @ (p - [0, 1.35, -.02]) > 0 else -n; V += [p - wd - n * .008, p - wd * .86 + n * .007, p + wd * .86 + n * .007, p + wd - n * .008]
        O.add(np.array(V), [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(12) for j in range(3)], 'vest', 'chest')
    # 탄창 주머니 셋과 삐져나온 탄창
    for i, t in enumerate((-29, 0, 29)): V, F = rbox(.078, .135, .034, .008, 2, .004); mount(V, F, 'vest', t * D, 1.205, .046); V, F = rbox(.064, .075, .023, .004, 1); mount(V, F, 'mag', t * D, 1.295, .044); V, F = rbox(.026, .150, .003, .001, 1); mount(V, F, 'web', t * D, 1.215, .0665); V, F = rbox(.079, .012, .036, .003, 1); mount(V, F, 'web', t * D, 1.265, .0475)
    V, F = rbox(.115, .070, .022, .007, 2, .003); mount(V, F, 'vest', 0, 1.385, .046); V, F = rbox(.080, .045, .003, .001, 1); mount(V, F, 'patch', 0, 1.390, .0605)
    V, F = rbox(.066, .150, .042, .008, 2, .003); mount(V, F, 'vest', 74 * D, 1.20, .036); V, F = rbox(.056, .070, .034, .005, 2); mount(V, F, 'plastic', 74 * D, 1.297, .034); c = surf(74 * D, 1.325, .034); O.add(*tube([c + [.012, 0, 0], c + [.016, .10, -.012], c + [.012, .20, -.035], c + [.0, .27, -.06]], .004, 6), 'plastic', 'chest'); V, F = rbox(.120, .150, .055, .012, 2, .006); mount(V, F, 'vest', -80 * D, 1.19, .040); V, F = rbox(.190, .170, .050, .014, 2, .008); mount(V, F, 'vest', pi, 1.22, .055); V, F = rbox(.045, .045, .002, .0006, 1); mount(V, F, 'patch', -80 * D, 1.205, .0745)
    # 허리띠와 주머니
    patch(-pi, pi, .955, 1.000, .010, 'web', 44, 2, 0, mode='belt')
    for t, w_, h_, d_, y in ((62, .085, .110, .045, .945), (100, .070, .090, .040, .95), (-150, .140, .130, .060, .930), (150, .080, .100, .040, .95)): V, F = rbox(w_, h_, d_, .009, 2, .004); mount(V, F, 'vest', t * D, y, .030, mode='belt')
    V, F = rbox(.044, .034, .010, .003, 1); mount(V, F, 'plastic', 0, .978, .014, mode='belt')
    # 허벅지 권총집
    th = r.J[B['thighR']]; kn = r.J[B['shinR']]; q = th * .62 + kn * .38; V, F = rbox(.036, .170, .062, .010, 2); O.add(V + q + [-.098, .0, .004], F, 'plastic', 'thighR'); V, F = rbox(.030, .085, .040, .009, 2); a = radians(-16); O.add(V @ np.array([[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]]).T + q + [-.100, .115, -.018], F, 'mag', 'thighR')
    LT = BVHTree.FromPolygons([tuple(p) for p in SV], [tuple(map(int, q)) for q in SF])
    def ring(c, ax, y0, th_, h, m, bone, n=20, a0=0., a1=2 * pi, rim=0., rows=2, wt=None):
        """다리를 두르는 띠나 무릎 보호대"""
        V = []; full = a1 - a0 > 6.2
        for b in range(rows + 2):
            v = 0 if b == 0 else 1 if b == rows + 1 else (b - 1) / (rows - 1); p = c + ax * (y0 + h * v)
            for i in range(n): u = i / (n if full else n - 1); t = a0 + (a1 - a0) * u; d = np.array([sin(t), 0, cos(t)]); d = nz(d - ax * (d @ ax)); k = LT.ray_cast(Vector(p + d * .16), Vector(-d), .16); r0 = .16 - k[3] if k[0] is not None else .07; e = 0. if b in (0, rows + 1) or (not full and i in (0, n - 1)) else 1.; g = min(1., min(v, 1 - v) * 2 / rim, (1 - abs(2 * u - 1)) / rim) if rim else 1.; V.append(p + d * (min(r0, .105) + (th_ * (.5 + .5 * np.sqrt(max(0, 1 - (1 - g) ** 2))) if e else -.003)))
        V = np.array(V); F = [(b * n + i, b * n + (i + 1) % n, (b + 1) * n + (i + 1) % n, (b + 1) * n + i) for b in range(rows + 1) for i in range(n if full else n - 1)]
        if ax[1] < 0: F = [f[::-1] for f in F]
        g = np.zeros((len(V), NK))
        if wt: g[:, B[wt[0]]] = .5; g[:, B[wt[1]]] = .5
        else: g[:, B[bone]] = 1
        O.add(V, F, m, g)
    for c in 'LR':
        t0, k0, f0 = (r.J[B[x + c]] for x in ('thigh', 'shin', 'foot')); up = nz(t0 - f0); ring(k0, up, -.085, .024, .165, 'plastic', None, 13, -1.05, 1.05, .30, 9, ('thigh' + c, 'shin' + c)); ring(k0, up, .045, .005, .026, 'web', None, 20, wt=('thigh' + c, 'shin' + c)); ring(k0, up, -.075, .005, .026, 'web', None, 20, wt=('thigh' + c, 'shin' + c))
    ring(q, nz(th - kn), .050, .005, .032, 'web', 'thighR'); ring(q, nz(th - kn), -.050, .005, .032, 'web', 'thighR')
    # 방탄모
    hv = headV[headV[:, 1] > eye[1] - .02]; c0 = np.array([0, eye[1] + .020, (hv[:, 2].min() + hv[:, 2].max()) / 2 - .002]); ra = np.array([np.abs(hv[:, 0]).max() + .021, hv[:, 1].max() - c0[1] + .024, (hv[:, 2].max() - hv[:, 2].min()) / 2 + .015]); print('머리 반지름', ra.round(3), '눈', eye.round(3))
    def shell(az, h, off=0.):
        """az 앞이 0, h: 0 꼭대기 ~ 1 테두리 높이 0. 살짝 각진 타원"""
        e = 2.25; a = h * pi / 2; s_, c_ = abs(sin(a)) ** (2 / e), np.sign(cos(a)) * abs(cos(a)) ** (2 / e); x, z = np.sign(sin(az)) * abs(sin(az)) ** (2 / 2.15), np.sign(cos(az)) * abs(cos(az)) ** (2 / 2.15); return c0 + np.array([x * s_ * (ra[0] + off), c_ * (ra[1] + off), z * s_ * (ra[2] + off)])
    rimh = lambda az: np.interp(abs((az + pi) % (2 * pi) - pi) / D, [0, 28, 48, 62, 80, 104, 122, 140, 180], [.945, .945, .95, .87, .73, .72, .90, 1.10, 1.17]); na, nh = 60, 15; V = []
    for j in range(nh + 3):
        for i in range(na): az = 2 * pi * i / na; h = rimh(az); V.append(shell(az, max(.001, h * j / nh)) if j <= nh else shell(az, h + .012, -.004) if j == nh + 1 else shell(az, h - .02, -.011))
    F = [(j * na + i, (j + 1) * na + i, (j + 1) * na + (i + 1) % na, j * na + (i + 1) % na) for j in range(nh + 2) for i in range(na)]; O.add(np.array(V), F, 'helmet', 'head')
    V, F = tube([shell(2 * pi * i / 48, rimh(2 * pi * i / 48) + .005, -.002) for i in range(49)], .0042, 6); O.add(V, F, 'plastic', 'head')
    def hpatch(a0, a1, h0, h1, off, m, nx=8, ny=4):
        V = []
        for b in range(ny + 2):
            for a in range(nx + 2): e = a in (0, nx + 1) or b in (0, ny + 1); u, v = np.clip((a - 1) / (nx - 1), 0, 1), np.clip((b - 1) / (ny - 1), 0, 1); V.append(shell(a0 + (a1 - a0) * u, h0 + (h1 - h0) * v, -.004 if e else off))
        O.add(np.array(V), [(b * (nx + 2) + a, (b + 1) * (nx + 2) + a, (b + 1) * (nx + 2) + a + 1, b * (nx + 2) + a + 1) for b in range(ny + 1) for a in range(nx + 1)], m, 'head')
    for s in (1, -1): a0, a1 = sorted((s * 64 * D, s * 106 * D)); hpatch(a0, a1, .60, .69, .010, 'plastic', 8, 2); a0, a1 = sorted((s * 40 * D, s * 100 * D)); hpatch(a0, a1, .30, .50, .003, 'patch', 9, 3)
    hpatch(-16 * D, 16 * D, .60, .80, .010, 'plastic', 6, 4); hpatch(-9 * D, 9 * D, .54, .84, .016, 'plastic', 4, 4); hpatch(150 * D, 210 * D, .55, .85, .004, 'patch', 8, 4); a = .16; hpatch(-2.6, 2.6, .10, .20, .002, 'patch', 14, 3)
    # 귀 덮개, 고글, 턱끈
    HT = BVHTree.FromPolygons([tuple(p) for p in headV], [tuple(map(int, q)) for q in headF]); hc = np.array([0, 0, c0[2]])
    def face(t, y, off): d = np.array([sin(t), 0, cos(t)]); o = np.array([0, y, c0[2]]); k = HT.ray_cast(Vector(o + d * .3), Vector(-d), .3); return o + d * ((.3 - k[3] if k[0] is not None else .08) + off)
    for s in (1, -1):
        e = face(s * 92 * D, eye[1] - .012, .0); V, F = rbox(.044, .078, .066, .016, 3); O.add(V + [e[0] + s * .010, e[1], e[2]], F, 'plastic', 'head'); V, F = rbox(.008, .050, .040, .003, 1); O.add(V + [e[0] + s * .034, e[1], e[2]], F, 'patch', 'head'); V, F = tube([[e[0] + s * .024, e[1] + .035, e[2]], [e[0] + s * .026, e[1] + .062, e[2] + .004], shell(s * 86 * D, .66, .004)], .005, 6); O.add(V, F, 'plastic', 'head')
        ch = np.array([0, eye[1] - .118, headV[np.abs(headV[:, 1] - eye[1] + .112) < .012][:, 2].max() - .012]); V = []; Q = [shell(s * 62 * D, rimh(62 * D) - .02, -.006), face(s * 66 * D, eye[1] - .045, .004), face(s * 52 * D, eye[1] - .088, .005), ch + [s * .018, -.006, 0]]
        C = np.array([[np.interp(t, [0, .35, .72, 1], [p[k] for p in Q]) for k in range(3)] for t in np.linspace(0, 1, 9)]); V, F = tube(C, .0085, 6, .28); O.add(V, F, 'web', 'head')
    V, F = rbox(.050, .022, .020, .007, 2); O.add(V + ch + [0, -.006, -.002], F, 'plastic', 'head')
    gy = eye[1] + .004; n = 21; tt = np.linspace(-58, 58, n) * D; top = lambda u: .030 - .010 * abs(u) ** 3; bot = lambda u: -.031 + .016 * np.exp(-(u / .16) ** 2) + .006 * abs(u) ** 3; rad = lambda t: np.array([sin(t) * .088, 0, cos(t) * .070 + .034])                                             # 고글 면은 얼굴 앞을 감싼 매끈한 곡면
    zf = max(face(0, gy + .012, 0)[2], face(0, gy + .028, 0)[2]); of = np.array([0, gy, zf - .104 + .024]); G = lambda t, y, k: of + rad(t) * [1 + k * 11, 1, 1] + [0, y, k]; V = []
    for t in tt: u = t / (58 * D); V += [G(t, bot(u) + (top(u) - bot(u)) * v, .0015 * (1 - (2 * v - 1) ** 2)) for v in np.linspace(.08, .92, 5)]
    O.add(np.array(V), [(i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1) for i in range(n - 1) for j in range(4)], 'lens', 'head')
    loop = [(t, top(t / (58 * D))) for t in tt] + [(tt[-1] * 1.045, .012), (tt[-1] * 1.045, -.014)] + [(t, bot(t / (58 * D))) for t in tt[::-1]] + [(tt[0] * 1.045, -.014), (tt[0] * 1.045, .012)]; m_ = len(loop); V = []
    for t, y in loop: s_ = 1 if y > 0 else -1; V += [G(t, y - s_ * .004, .002), G(t, y, .0045), G(t, y + s_ * .0045, .001), G(t, y + s_ * .002, -.026)]
    F = [(i * 4 + j, i * 4 + j + 1, ((i + 1) % m_) * 4 + j + 1, ((i + 1) % m_) * 4 + j) for i in range(m_) for j in range(3)]; O.add(np.array(V), F, 'plastic', 'head'); V = []
    for i in range(26): t = (60 + 240 * i / 25) * D; y = gy + .004 + .030 * sin(pi * i / 25); p = [shell(t, .74, .004), shell(t, .86, .004)] if 14 < 0 else None; q0 = [np.array([sin(t) * (ra[0] + .004), y + e, c0[2] + cos(t) * (ra[2] + .004)]) for e in (-.014, .014)]; V += q0
    O.add(np.array(V), [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(25)], 'web', 'head'); return O, r, hp, P


def finish(O):
    """바깥을 보게 면을 맞추고, 법선과 가림을 잰다"""
    V, F, U, W, MI = O.done(); at = 0; fl = 0
    for v, f in zip(O.V, O.F):                                                                         # 조각마다: 안쪽을 보는 면이 많으면 뒤집는다
        c = v.mean(0); a, b, d = V[f[:, 0]], V[f[:, 1]], V[f[:, 2]]; n = np.cross(b - a, d - a); vol = (np.cross(a - c, b - c) * (d - c)).sum(); ax = np.array([0, 1.2, -.01]); k = ((a + b + d) / 3 - np.array([0, 0, -.01])); k[:, 1] = 0; out = (n * k).sum() if len(np.unique(f)) > 2 else 1
        s = vol if abs(vol) > abs(out) * .05 else out
        if s < 0: f[:] = f[:, ::-1]; fl += 1
    F = np.concatenate(O.F); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); key = np.round(V, 4); _, ix = np.unique(np.concatenate([key, MI[:, None]], 1), axis=0, return_inverse=True); ix = ix.reshape(-1); N = np.zeros((ix.max() + 1, 3)); [np.add.at(N, ix[F[:, k]], fn) for k in range(3)]; N = N[ix]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    T = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(map(int, f)) for f in F]); rs = np.random.RandomState(5); D = rs.normal(size=(36, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); ao = np.zeros(len(V))
    for i in range(len(V)):
        e = D + N[i] * 1.03; e /= np.linalg.norm(e, axis=1, keepdims=True); p = Vector(V[i] + N[i] * .0015); ao[i] = np.mean([1. if (h := T.ray_cast(p, Vector(x), .35))[0] is None else min(1., h[3] / .35) ** .6 for x in e])
    print('점', len(V), '삼각형', len(F), '뒤집은 조각', fl, '가림', ao.mean().round(2)); return V, F, U, W, MI, N, ao


if __name__ == '__main__':
    gun, tmp, out = sys.argv[1:4]; O, r, hp, P = soldier(gun, tmp); V, F, U, W, MI, N, ao = finish(O); np.savez(f'{tmp}/soldier.npz', V=V, F=F, U=U, W=W, M=MI, N=N, ao=ao); import pickle
    L = Build()                                                                                    # 멀리 있을 때 쓰는 가벼운 몸
    for v, f, w, m, u, k0 in zip(O.V, O.F, O.W, O.M, O.U, np.cumsum([0] + [len(v) for v in O.V])):
        f = f - k0; k = {M['boot']: .22, M['knit']: .25, M['glove']: .30}.get(int(m[0]), .45)
        if int(m.max()) <= 1 or len(f) < 40: L.add(v, f, m, w, u); continue
        v2, f2, w2 = decim(v, f, w, k); from scipy.spatial import cKDTree; i = cKDTree(v).query(v2)[1]; L.add(v2, f2, m[i], w2, u[i])
    V, F, U, W, MI, N, ao = finish(L); np.savez(f'{tmp}/soldier_lo.npz', V=V, F=F, U=U, W=W, M=MI, N=N, ao=ao)
    pickle.dump(dict(J=r.J, F=r.F, hp=hp, hip_h=r.hip_h), open(f'{tmp}/soldier.pkl', 'wb'))
