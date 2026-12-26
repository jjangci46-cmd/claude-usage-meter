"""새 장비: 방탄 조끼, 탄창 주머니, 가방, 허리띠, 권총집, 무릎 보호대, 체스트 리그, 투구, 목도리, 군화, 장갑, 옷의 붙임 주머니. 모양은 둥근 상자와 끈으로 짓고, 몰리 띠·박음질·쇠붙이는 그림판에 높이로 새긴다.
참고한 실물의 특징: 띠 간격 38mm, 탄창 주머니의 고무줄과 당김 꼬리, 가장자리를 감싼 띠, 어깨 끈의 삼각 고리, 무릎 보호대 위아래로 불룩한 바지, 군화의 두꺼운 밑창과 여섯 단 끈. 실제 회사의 표시는 없다"""
import sys, os, pickle, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(1, os.environ.get('ART', os.path.dirname(os.path.abspath(__file__))))
from mancloth import *; import mh, rig; from rig import B; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from soldier import M as KIND, NK, gweights
D = pi / 180; K = 1.83 / 2.205; WD = os.environ.get('WD', '.')


MMP = .88
class Dry:
    """첫 바퀴: 칸의 크기만 모은다"""
    def rect(s, w, h, at=None, sc=1.): return Pad(Sheet(8, MMP), 0, 0, 8, 8, 0)
def packing(size, S=2048, pad=5):
    """여러 차례로 놓아 보고 가장 낮게 들어가는 것을 고른다. 안 들어가면 한 픽셀을 조금 키운다"""
    global MMP
    from scipy.ndimage import maximum_filter1d
    for MMP in (.88, .92, .96, 1., 1.04, 1.08, 1.12):
        k = 1000 / MMP; R0 = [(int(ceil(h * k / c)) + 2 * pad, int(ceil(w * k / c)) + 2 * pad, n) for n, (w, h, c) in size.items()]; best = None; rs = np.random.RandomState(1)
        for tr in range(60):
            R = sorted(R0, key=[lambda r: -r[0], lambda r: -r[1], lambda r: -r[0] * r[1], lambda r: -r[0] - r[1]][tr] if tr < 4 else lambda r: -r[0] * rs.uniform(.6, 1.4)); sky = np.zeros(S, int); at = {}
            for h, w, n in R:
                m = maximum_filter1d(sky, w, origin=-(w // 2))[:S - w + 1] if w < S else np.array([sky.max()]); i = int(np.argmin(m)); y = int(sky[i:i + w].max()); at[n] = (i, y); sky[i:i + w] = y + h
            if best is None or sky.max() < best[0]: best = (sky.max(), at)
        if best[0] <= S: print('그림판 한 픽셀', MMP, 'mm 높이', best[0], '빈 칸', round(1 - sum(h * w for h, w, _ in R0) / S / S, 2)); return best[1]
    raise RuntimeError('그림판이 찼다')
class Gear:
    def __init__(s, plan=None): s.plan = plan; s.sh = Sheet(2048, MMP) if plan else Dry(); s.P = {}; s.pads = {}; s.size = {}
    def pad(s, name, w, h, paint=None, sc=1.):
        if name not in s.pads: s.size[name] = (w, h, sc); p = s.pads[name] = s.sh.rect(w, h, at=s.plan[name] if s.plan else None, sc=sc); paint and s.plan and paint(p)
        return s.pads[name]
    def raw(s, part, q, F):
        u, i = np.unique(F, return_inverse=True); s.P.setdefault(part, []).append({k: (v[u] if k != 'F' else i.reshape(-1, 3)) for k, v in q.items()})
    def add(s, part, kind, V, F, uv, pad, W, X=None, turn=True):
        """turn: 안을 보는 면이면 뒤집는다(가장 가까운 몸의 점에서 바깥 쪽)"""
        V = np.asarray(V, float); F0 = F; F = np.asarray(F)
        if turn and not isinstance(F0, TF): t = tris(F); c = V[t].mean(1); n = np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]); o = c - s.BP[s.BT.query(c)[1]]; o /= np.linalg.norm(o, axis=1, keepdims=True) + 1e-9; F = F[:, ::-1] if (n * o).sum() < 0 else F
        W = np.tile(np.eye(NK)[B[W]], (len(V), 1)) if isinstance(W, str) else W; T = tris(F); T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; U = pad.uv(uv[:, 0], uv[:, 1]); k = np.unique(np.round(V, 5), axis=0, return_inverse=True)[1].reshape(-1); n = nrm(V, T); n = np.stack([np.bincount(k, n[:, c]) for c in range(3)], 1)[k]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; s.P.setdefault(part, []).append(dict(V=V, N=n, F=T, U=U, W=W, K=np.full(len(V), KIND[kind]), X=np.zeros(len(V)) if X is None else X, L=np.full(len(V), 2)))
def frame_z(z, up=(0, 1, 0)): z = nz(z); x = nz(np.cross(up, z)); return np.stack([x, np.cross(z, x), z], 1)
def put(V, R, c): return V @ R.T + c
def hull_r(pts, n=180, off=0., c=(0, 0)):
    """평면 점들의 볼록 껍질을 각도마다의 반지름으로"""
    from scipy.spatial import ConvexHull; p = np.asarray(pts, float) - c; h = p[ConvexHull(p).vertices]; h = np.concatenate([h, h[:1]]); A = np.linspace(-pi, pi, n, endpoint=False); R = np.zeros(n)
    for i, a in enumerate(A):
        d = np.array([sin(a), cos(a)]); e = h[1:] - h[:-1]; q = h[:-1]; den = d[0] * e[:, 1] - d[1] * e[:, 0]; t = (q[:, 0] * e[:, 1] - q[:, 1] * e[:, 0]) / np.where(abs(den) < 1e-12, 1e-12, den); s = (q[:, 0] * d[1] - q[:, 1] * d[0]) / np.where(abs(den) < 1e-12, 1e-12, den); k = (s >= -1e-6) & (s <= 1 + 1e-6) & (t > 0); R[i] = t[k].max() if k.any() else .1
    R = gaussian_filter(R, n / 90, mode='wrap'); f = lambda a: np.interp((np.asarray(a) + pi) % (2 * pi), np.append(A, pi) + pi, np.append(R, R[0])) + off; return f
def arcpath(f, c, a0, a1, n=90):
    """반지름 함수 위의 길: (점(가로, 세로), 바깥 방향, 길이)"""
    A = np.linspace(a0, a1, n); r = f(A); p = np.stack([np.sin(A) * r + c[0], np.cos(A) * r + c[1]], 1); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); o = np.stack([-t[:, 1], t[:, 0]], 1); o *= np.sign((o * np.stack([np.sin(A), np.cos(A)], 1)).sum(1))[:, None]; return p, o, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
def onpath(V, p, o, L, axis='xz', y=0.):
    """V.x 를 길을 따라, V.z 를 바깥으로 보낸다. axis 'xz': 수평 띠(V.y 는 높이)"""
    s = V[:, 0] + L[-1] / 2; q = np.stack([np.interp(s, L, p[:, k]) for k in (0, 1)], 1); n = np.stack([np.interp(s, L, o[:, k]) for k in (0, 1)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); d = np.where(s < 0, s, np.where(s > L[-1], s - L[-1], 0)); t = np.stack([n[:, 1], -n[:, 0]], 1); q = q + n * V[:, 2:3]; return np.stack([q[:, 0], V[:, 1] + y, q[:, 1]], 1)


def build(cl, plan=None):
    G = Gear(plan); P = mh.male(.62, .6); P[:, 1] -= P[:, 1].min(); P *= K; r = rig.human(P, K * 1.02); J = r.J[:23]; W = gweights(P); FB, _, _, reg = mh.faces(); body = reg < 255; aw = W[:, [B[x + c] for x in ('arm', 'fore', 'hand') for c in 'LR']].sum(1); tor = body & (aw < .35) & (P[:, 1] > .9) & (P[:, 1] < 1.62); TP = P[tor]
    G.BP = P[body]; G.BT = cKDTree(G.BP); G.base = pickle.load(open(f'{WD}/base.pkl', 'rb'))
    c0 = cl[0]; G.cloth = c0; CV, CW, CK = c0['V'], c0['W'], c0['K']; CT = cKDTree(CV)
    tw = lambda V: (lambda a: (lambda g: (g.__setitem__((slice(None), B['chest']), a), g.__setitem__((slice(None), B['spine']), 1 - a), g)[2])(np.zeros((len(V), NK))))(ss(1.02, 1.22, V[:, 1]))
    def near(V, k=12, rigid=False): d, i = CT.query(V, k=k); w = 1 / (d + .01); g = np.einsum('vk,vkb->vb', w, CW[i]); g /= g.sum(1, keepdims=True); return np.tile(g.mean(0), (len(V), 1)) if rigid else g
    def add(part, kind, V, F, uv, pad, w, mir=False, X=None, turn=True):
        turn = turn and not isinstance(F, TF); G.add(part, kind, V, F, uv, pad, w, X, turn)
        if mir:
            V2 = V * [-1, 1, 1]; w2 = w if isinstance(w, str) else w[:, SW]
            if isinstance(w, str): w2 = w[:-1] + {'L': 'R', 'R': 'L'}[w[-1]] if w[-1] in 'LR' and w not in ('hips',) else w
            G.add(part, kind, V2, np.asarray(F)[:, ::-1], uv, pad, w2, X, turn)
    BN = rig.BONES[:23]; SW = [BN.index(n[:-1] + {'L': 'R', 'R': 'L'}[n[-1]]) if n[-1] in 'LR' and n[:-1] + 'L' in BN else i for i, n in enumerate(BN)]
    # ══ 방탄 조끼
    RP = .34
    def plane(sg, y0, y1, wd, off):
        """앞(또는 뒤) 몸에 닿는 휜 판의 깊이: z(x, y) = a + b (y - ym) - x²/2R"""
        q = TP[(TP[:, 1] > y0) & (TP[:, 1] < y1) & (np.abs(TP[:, 0]) < wd) & (TP[:, 2] * sg > 0)]; z = q[:, 2] * sg + q[:, 0] ** 2 / (2 * RP); ym = (y0 + y1) / 2; b = np.polyfit(q[:, 1] - ym, z, 1)[0] * .8; a = (z - b * (q[:, 1] - ym)).max() + off; return lambda x, y: a + b * (y - ym) - x * x / (2 * RP), b
    zF, bF = plane(1, 1.14, 1.46, .125, .010); zB, bB = plane(-1, 1.14, 1.47, .125, .009)
    def onF(V, x, y, off=0., sg=1, roll=0.):
        """앞판(뒤판) 겉에 물건을 붙인다"""
        zf = zF if sg > 0 else zB; b = bF if sg > 0 else bB; V = V @ np.array([[cos(roll), -sin(roll), 0], [sin(roll), cos(roll), 0], [0, 0, 1]]).T; n = nz(np.array([x / RP, -b, 1])); R = frame_z(n); c = np.array([x, y, zf(x, y)]) + n * off; Q = V @ R.T + c; return Q * [sg, 1, sg]
    def plate(sg, y, w, h, d, pad, part='pc'):
        V, F, uv, sz = pillow(w, h, d, .028, .008, 10, 12); t = np.clip((V[:, 1] - (h / 2 - .085)) / .085, 0, 1); V[:, 0] *= 1 - .27 * t ** 1.1; t = np.clip((-V[:, 1] - (h / 2 - .03)) / .03, 0, 1); V[:, 0] *= 1 - .06 * t; zf = zF if sg > 0 else zB; b = bF if sg > 0 else bB; n = np.stack([V[:, 0] / RP, np.full(len(V), -b), np.ones(len(V))], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); Q = np.stack([V[:, 0], V[:, 1] + y, zf(V[:, 0], V[:, 1] + y)], 1) + n * (V[:, 2:3] - .003); Q = Q * [sg, 1, sg]; add(part, 'vest', Q, F, uv, pad, tw(Q))
    BAR = [-.114 + .038 * i for i in range(7)]
    def p_front(p):
        p.cloth(.8, .5); p.bind(-.148, .148, -.178, .178, .03, .010, 1.5); p.velcro(-.078, .078, .074, .112); [p.web(-.128, .128, y - .0125, y + .0125, 1.6, bars=BAR) for y in (.052, .014, -.024, -.062, -.100)]
        for s in (1, -1): p.web(s * .092 - .019, s * .092 + .019, .085, .168, 1.6, vert=True, bars=[.092, .160]); p.tri(s * .092, .128, .046, .026)
        p.stitch([(-.13, -.128), (.13, -.128)]); p.web(-.018, .018, -.172, -.132, 1.4, vert=True, bars=[-.136])
    plate(1, 1.300, .290, .345, .026, G.pad('front', .345, .40, p_front))
    def p_back(p):
        p.cloth(.8, .5); p.bind(-.148, .148, -.183, .183, .03, .010, 1.5); [p.web(-.128, .128, y - .0125, y + .0125, 1.6, bars=BAR) for y in (.066, .028, -.010, -.048, -.086, -.124)]; p.velcro(-.07, .07, .092, .126); [p.web(s * .092 - .019, s * .092 + .019, .10, .175, 1.6, vert=True, bars=[.106, .165]) for s in (1, -1)]; p.web(-.024, .024, .134, .172, 2.2, vert=True, bars=[.138, .168])
    plate(-1, 1.302, .290, .355, .024, G.pad('back', .345, .41, p_back))
    # 옆 띠
    ci = (0, -.005); q = TP[(TP[:, 1] > 1.12) & (TP[:, 1] < 1.27)]; hf = hull_r(q[:, [0, 2]], off=.0125, c=ci); xe = .128; a0 = np.arctan2(xe, zF(xe, 1.19) + .010 - ci[1]); a1 = pi - np.arctan2(xe, zB(xe, 1.19) + .010 + ci[1]); p_, o_, L_ = arcpath(hf, ci, a0, a1); bl = lambda s, z: s; k0 = np.exp(-(L_ / .035) ** 2)[:, None]; k1 = np.exp(-((L_[-1] - L_) / .035) ** 2)[:, None]; tF = np.array([xe, zF(xe, 1.19) + .020]); tB = np.array([xe, -zB(xe, 1.19) - .018]); p_ = p_ + k0 * (tF - p_[0]) + k1 * (tB - p_[-1]); L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p_, axis=0), axis=1))]); Lc = L_[-1]; V, F, uv, sz = pillow(Lc + .012, .128, .013, .010, .004, 15, 3)
    def p_side(p): h = .064; p.cloth(.7, .6); p.bind(-.3, .3, -h - .006, h + .006, .004, .009, 1.3); bars = [-Lc / 2 + .02 + .038 * i for i in range(int(Lc / .038))]; [p.web(-Lc / 2, Lc / 2, y - .0125, y + .0125, 1.6, bars=bars) for y in (.038, 0, -.038)]; p.buckle(-Lc / 2 + .040, .019, .040, .034, False); p.buckle(-Lc / 2 + .040, -.019, .040, .034, False)
    # V.x + 쪽이 등 쪽(왼옆에서 볼 때 길은 앞 → 뒤)
    Q = onpath(V, p_, o_, L_, y=1.196); add('pc', 'vest', Q, F, uv, G.pad('side', *(np.array(sz) + .004), p_side), tw(Q), True)
    # 어깨끈
    SHB = BVHTree.FromPolygons(P.tolist(), [tuple(map(int, f)) for f in FB[(aw[FB] < .6).all(1) & body[FB].all(1)]]); topy = lambda x, z: (lambda h: h[0][1] if h[0] is not None else 1.4)(SHB.ray_cast(Vector((x, 1.62, z)), Vector((0, -1, 0)), .4)); slope = (topy(.072, -.02) - topy(.112, -.02)) / .040; print('어깨 기울기', round(slope, 2)); q = np.array([[x, topy(x, z), z] for z in np.linspace(-.13, .12, 60) for x in (.088, .092, .096)]); q = np.concatenate([q[q[:, 1] > 1.42], TP[(np.abs(np.abs(TP[:, 0]) - .092) < .012) & (TP[:, 1] > 1.36)]]); cs = (0., 1.40); hs = hull_r(q[:, [2, 1]] * [1, 1], off=.0105, c=cs); yT = 1.452; af, ab = np.arctan2(zF(.09, yT) + .022 - cs[0], yT - cs[1]), np.arctan2(-zB(.09, yT) - .020 - cs[0], yT - cs[1]); p2, o2, L2 = arcpath(hs, cs, af, ab); k0 = np.exp(-(L2 / .045) ** 2)[:, None]; k1 = np.exp(-((L2[-1] - L2) / .045) ** 2)[:, None]; p2 = p2 + k0 * (np.array([zF(.09, yT) + .0235, yT]) - p2[0]) + k1 * (np.array([-zB(.09, yT) - .0215, yT]) - p2[-1]); L2 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p2, axis=0), axis=1))]); Ls = L2[-1]
    def strapmap(V, x0=.090, lean=.0):
        """V.y 를 앞에서 뒤로 어깨를 넘는 길로, V.x 를 가로로"""
        s = V[:, 1] + Ls / 2; q = np.stack([np.interp(s, L2, p2[:, k]) for k in (0, 1)], 1); n = np.stack([np.interp(s, L2, o2[:, k]) for k in (0, 1)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); q = q + n * V[:, 2:3]; xx = x0 + V[:, 0] + lean * np.sin(np.clip(s / Ls, 0, 1) * pi); return np.stack([xx, q[:, 1] - slope * (xx - .092) * np.clip(n[:, 1] * 1.3 - .3, 0, 1), q[:, 0]], 1)
    V, F, uv, sz = pillow(.060, Ls + .02, .012, .006, .005, 4, 16, .004); Q = strapmap(V * [-1, 1, 1], lean=.006); F_ = F
    def p_strap(p): h = Ls / 2; p.cloth(.6, .7); p.bind(-.031, .031, -h - .02, h + .02, .004, .007, 1.); p.web(-.0125, .0125, -h, h, 1.5, vert=True, bars=[-h + .03 + .038 * i for i in range(int(Ls / .038))]); p.tri(0, -h + .040, .044, .026); p.velcro(-.026, .026, -.045, .045)
    add('pc', 'vest', Q, F, uv, G.pad('strap', *(np.array(sz) + .004), p_strap), 'chest', True)
    # 등의 손잡이
    a = np.linspace(-1, 1, 9); pt = onF(np.stack([a * .045, np.zeros(9), .004 + .014 * (1 - a ** 4)], 1), 0, 1.462, .024, -1); V, F, uv, sz = strip(pt, np.tile([0, 0, -1.], (9, 1)), .026, .003); add('pc', 'web', V, F, uv, G.pad('handle', *(np.array(sz) + .004), lambda p: p.web(-.013, .013, -.1, .1, 1., vert=True)), 'chest')
    # ══ 탄창 주머니
    def p_mag(p): p.cloth(.8, .7); p.bind(-.05, .05, -.09, .0625, .003, .010, 1.4); [p.web(-.036, .036, y - .0115, y + .0115, 1.7, bars=[-.033, 0, .033]) for y in (.030, -.008, -.046)]; p.H -= 1. * p.line([(0, .05), (0, -.06)], .0015); p.dome(.0, -.058, .003, 1., .5)
    def p_magb(p):
        """탄창: 세로 골과 바닥판"""
        p.T[...] = 1; p.H += .5 * p.nz(3) * .2
        for x in (-.018, 0, .018): p.H -= 1.4 * p.line([(x, -.05), (x, .022)], .004); p.A *= 1 - .35 * p.line([(x, -.05), (x, .022)], .004)
        p.H += 1.6 * p.box(-.04, .04, .026, .06, .001); p.A *= 1.25; p.A *= 1 - .3 * np.exp(-((p.Y - .026) / .001) ** 2); p.A *= 1 + .5 * np.exp(-((p.nz(5) - 2) / .5) ** 2)
    PM = pillow(.082, .128, .032, .006, .006, 4, 5, .003); MB = pillow(.062, .070, .022, .004, .004, 2, 2); MF = pillow(.067, .013, .027, .003, .003, 2, 1)
    pdM = G.pad('mag', *(np.array(PM[3]) + .004), p_mag); pdB = G.pad('magb', *(np.array(MB[3]) + .004), p_magb)
    def magset(part, xs, y0, place, tilt=0., mags=True):
        for x in xs:
            Q = place(PM[0], x, y0); add(part, 'pouch', Q, PM[1], PM[2], pdM, tw(Q))
            if mags:
                Q = place(MB[0] + [0, .070, .003], x, y0); add(part, 'mag', Q, MB[1], MB[2], pdB, tw(Q)); Q = place(MF[0] + [0, .105, .001], x, y0); add(part, 'mag', Q, MF[1], MF[2] * [.8, .3] + [0, .034], pdB, tw(Q))
                a = np.linspace(0, 1, 9); pt = np.stack([np.interp(a, [0, .25, .5, .75, 1], [-.026, -.020, 0, .020, .026]), np.interp(a, [0, .3, .5, .7, 1], [.040, .098, .1135, .098, .040]), np.interp(a, [0, .3, .5, .7, 1], [.034, .029, .016, .029, .034])], 1); V, F, uv, _ = tubeuv(pt, .0021, 5); Q = place(V, x, y0); add(part, 'web', Q, F, uv, G.pad('cord', .02, .30, lambda p: (p.T.__setitem__(slice(None), .5), p.H.__iadd__(.3 * np.sin((p.X * 1.2 + p.Y) / .0024 * 2 * pi)))), tw(Q))
                V, F, uv, _ = pillow(.014, .034, .004, .003, .002, 1, 2); Q = place(V + [0, .094, .029], x, y0); add(part, 'web', Q, F, uv, G.pad('tab', .024, .044, lambda p: p.web(-.007, .007, -.02, .02, 1., vert=True, bars=[-.010, .010])), tw(Q))
    magset('mags', (-.090, 0, .090), 1.196, lambda V, x, y: onF(V, x, y, .025))
    # 덮개 달린 주머니 셋(다른 병종)
    PF = pillow(.086, .150, .038, .010, .009, 4, 5, .006); FL = pillow(.092, .078, .014, .012, .005, 4, 3, .003)
    def p_pf(p): p.cloth(1., 1.1); p.stitch([(-.036, -.08), (-.036, .08)]); p.stitch([(.036, -.08), (.036, .08)]); [p.web(-.036, .036, y - .0115, y + .0115, 1.5, bars=[-.033, .033]) for y in (-.035,)]; p.dome(0, -.066, .003, 1., .5)
    def p_fl(p): p.cloth(.9, .9); p.bind(-.052, .052, -.046, .06, .012, .009, 1.4); p.web(-.012, .012, -.045, .02, 1.6, vert=True, bars=[.014, -.012]); p.dome(0, -.026, .0065, 2.2, 1.)
    for x in (-.094, 0, .094):
        Q = onF(PF[0], x, 1.192, .025); add('magf', 'pouch', Q, PF[1], PF[2], G.pad('pf', *(np.array(PF[3]) + .004), p_pf), tw(Q)); V = FL[0].copy(); t = np.clip((V[:, 1] - .018) / .022, 0, 1.3); V[:, 2] -= .022 * t ** 1.6; V[:, 1] -= .006 * t ** 2; V[:, 2] += .010 * np.clip(-V[:, 1] / .039, 0, 1) ** 2 * .4; Q = onF(V + [0, .043, .036], x, 1.192, .025); add('magf', 'pouch', Q, FL[1], FL[2], G.pad('fl', *(np.array(FL[3]) + .004), p_fl), tw(Q)); V, F, uv, _ = pillow(.022, .050, .003, .003, .0015, 1, 3); Q = onF(V + [0, -.012, .052], x, 1.192, .025); add('magf', 'web', Q, F, uv, G.pad('tail', .032, .060, lambda p: p.web(-.011, .011, -.03, .03, 1., vert=True, bars=[-.018, .02])), tw(Q))
    # ══ 가슴 주머니
    V, F, uv, sz = pillow(.135, .082, .018, .008, .006, 6, 4, .004)
    def p_admin(p): p.cloth(.8, .8); p.bind(-.075, .075, -.05, .05, .006, .008, 1.2); p.velcro(-.056, .056, -.014, .030); p.zip([(-.062, .036), (.062, .036)]); [p.web(x - .009, x + .009, -.044, -.016, 1., vert=True) for x in (-.045, -.02, .005, .03, .052)]
    Q = onF(bend(V, .33), 0, 1.372, .025); add('admin', 'pouch', Q, F, uv, G.pad('admin', *(np.array(sz) + .004), p_admin), tw(Q)); V, F, uv, sz = tubeuv([[-.048, -.052, .023], [-.048, -.01, .024], [-.048, .030, .023]], .0055, 7); Q = onF(V, 0, 1.372, .025); add('admin', 'plastic', Q, F, uv, G.pad('pen', *(np.array(sz) + .004), lambda p: (p.T.__setitem__(slice(None), 1.), p.A.__imul__(1.6))), tw(Q))
    # ══ 옆에 다는 것: 길 위의 자리 (s: 앞에서부터 잰 거리)
    def onS(V, s, y, off=.013, sg=1): q = np.array([np.interp(s, L_, p_[:, k]) for k in (0, 1)]); n = nz([np.interp(s, L_, o_[:, k]) for k in (0, 1)]); R = frame_z([n[0], .04, n[1]]); Q = V @ R.T + [q[0], y, q[1]] + R[:, 2] * off; return Q
    def pmir(part, kind, Q, F, uv, pad): add(part, kind, Q * [-1, 1, 1], np.asarray(F)[:, ::-1], uv, pad, tw(Q))
    V, F, uv, sz = pillow(.072, .128, .042, .010, .008, 3, 5, .003)
    def p_radio(p): p.cloth(.9, .9); p.bind(-.05, .05, -.09, .0615, .006, .010, 1.4); [p.web(-.034, .034, y - .0115, y + .0115, 1.6, bars=[-.03, .03]) for y in (-.034,)]; p.web(-.010, .010, -.066, .066, 1.8, vert=True, bars=[-.05, -.034]); p.buckle(0, .022, .030, .038)
    s0 = Lc * .70; Q = onS(V, s0, 1.205); add('radio', 'pouch', Q, F, uv, G.pad('radio', *(np.array(sz) + .004), p_radio), tw(Q)); V, F, uv, sz = pillow(.058, .062, .032, .006, .004, 2, 2)
    def p_rad(p): p.T[...] = 1; p.H -= 1.5 * p.box(-.018, .018, -.004, .016, .002); p.A *= 1.25; p.A *= 1 - .5 * p.box(-.018, .018, -.004, .016, .002); p.H += .8 * p.box(-.024, .024, .020, .024); [p.dome(x, -.012, .0028, 1.) for x in (-.012, 0, .012)]
    Q = onS(V + [0, .086, .004], s0, 1.205); add('radio', 'plastic', Q, F, uv, G.pad('rad', *(np.array(sz) + .004), p_rad), tw(Q)); blk = G.pad('blk', .06, .42, lambda p: (p.T.__setitem__(slice(None), 1.), p.A.__imul__(1.15), p.H.__iadd__(.10 * p.nz(1.5))))
    for x, h, rr_ in ((-.017, .018, .0075), (.004, .012, .006)): V, F, uv, _ = tubeuv([[x, .116, .020], [x, .116 + h * .6, .020], [x, .116 + h, .020], [x, .116 + h + .0005, .020]], [rr_, rr_, rr_ * .86, .0005], 8); Q = onS(V, s0, 1.205); add('radio', 'plastic', Q, F, uv, blk, tw(Q))
    V, F, uv, _ = tubeuv([[.019, .116, .020], [.019, .148, .021], [.020, .152, .021], [.022, .20, .023], [.026, .262, .028]], [.0052, .0050, .0027, .0023, .0019], 6); Q = onS(V, s0, 1.205); add('radio', 'plastic', Q, F, uv, blk, tw(Q))
    a0 = onS(np.array([[-.006, .130, .020]]), s0, 1.205)[0]; b0 = strapmap(np.array([[.012, -Ls / 2 + .075, .016]]))[0]; pt = np.concatenate([[a0, a0 + [-.010, .040, -.006]], strapmap(np.array([[.020, y, .015] for y in np.linspace(Ls / 2 - .045, -Ls / 2 + .11, 8)])), [b0 + [.004, .008, .004], b0]]); u_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pt, axis=0), axis=1))]); pt = np.stack([np.interp(np.linspace(0, u_[-1], 18), u_, pt[:, k]) for k in range(3)], 1); pt[1:-1] = (pt[:-2] + 2 * pt[1:-1] + pt[2:]) / 4; V, F, uv, sz = tubeuv(pt, .0042, 6); add('radio', 'plastic', V, F, uv, G.pad('coil', .036, sz[1] + .01, lambda p: (p.T.__setitem__(slice(None), 1.), p.H.__iadd__(1.3 * np.sin((p.Y + p.X * .12) / .0066 * 2 * pi)), p.A.__imul__(1 + .35 * np.sin((p.Y + p.X * .12) / .0066 * 2 * pi))), sc=1.25), 'chest'); V, F, uv, sz = pillow(.032, .046, .016, .008, .004, 2, 2, .002); Q = strapmap(V * [1, 1, 1] + [0, -Ls / 2 + .085, .012]); add('radio', 'plastic', Q, F[:, ::-1], uv, G.pad('ptt', *(np.array(sz) + .004), lambda p: (p.T.__setitem__(slice(None), 1.), p.dome(0, .004, .009, 2.4), p.A.__imul__(1.2))), 'chest')
    # 오른옆 큰 주머니(지퍼)와 구급 주머니
    V, F, uv, sz = pillow(.118, .150, .058, .018, .016, 4, 5, .008, bot=1.04)
    def p_util(p): p.cloth(1.2, 1.4); p.zip([(-.075, -.03), (-.066, .055), (-.045, .078), (.045, .078), (.066, .055), (.075, -.03)]); [p.web(-.046, .046, y - .0115, y + .0115, 1.6, bars=[-.038, 0, .038]) for y in (.014, -.024)]; p.velcro(-.034, .034, .034, .058); p.stitch([(-.056, -.055), (.056, -.055)])
    Q = onS(V, Lc * .47, 1.172); pmir('util', 'pouch', Q, F, uv, G.pad('util', *(np.array(sz) + .004), p_util)); V, F, uv, sz = pillow(.012, .036, .004, .003, .002, 1, 2); Q = onS(V + [.046, .050, .060], Lc * .47, 1.172); pmir('util', 'web', Q, F, uv, G.pads['tab'])
    # 등의 물주머니
    V, F, uv, sz = pillow(.205, .290, .046, .030, .018, 6, 8, .016, top=.94)
    def p_hyd(p): p.cloth(1.6, 1.5); p.bind(-.115, .115, -.16, .16, .034, .006, 1.); [p.web(-.09, .09, y - .0115, y + .0115, 1.5, bars=[-.076, -.038, 0, .038, .076]) for y in (.040, .002, -.036)]; [p.web(s * .080 - .008, s * .080 + .008, -.16, .16, 2., vert=True, bars=[.11, -.10]) for s in (1, -1)]; [p.buckle(s * .080, .082, .026, .034) for s in (1, -1)]; p.velcro(-.05, .05, .082, .112); p.stitch([(-.10, -.075), (.10, -.075)])
    Q = onF(bend(V, .42), 0, 1.318, .023, -1); add('hyd', 'pouch', Q, F, uv, G.pad('hyd', *(np.array(sz) + .004), p_hyd), tw(Q)); a = strapmap(np.array([[.018, y, .017] for y in np.linspace(Ls / 2, -Ls / 2 + .02, 9)])); a = np.concatenate([[a[0] + [-.02, -.05, -.02]], a, [a[-1] + [.004, -.05, .006], a[-1] + [.012, -.09, .010]]]); V, F, uv, sz = tubeuv(a, .0058, 7); add('hyd', 'plastic', V, F, uv, blk if sz[1] < .41 else G.pad('hose', .045, sz[1] + .01, lambda p: (p.T.__setitem__(slice(None), 1.), p.A.__imul__(1.3))), 'chest')
    # ══ 허리띠
    q = CV[(CV[:, 1] > .955) & (CV[:, 1] < 1.012) & (np.abs(CV[:, 0]) < .26)]; hb = hull_r(q[:, [0, 2]], off=.0035, c=(0, 0)); pb, ob, Lb = arcpath(hb, (0, 0), 0, 2 * pi, 181); BY = .982
    n = 44; V = []; uv = []; prof = [(-.0225, -.004), (-.0225, .003), (-.018, .0052), (.018, .0052), (.0225, .003), (.0225, -.004)]
    for i in range(n + 1): s = i / n * Lb[-1]; q = np.array([np.interp(s, Lb, pb[:, k]) for k in (0, 1)]); o = nz([np.interp(s, Lb, ob[:, k]) for k in (0, 1)]); V += [[q[0] + o[0] * z, BY + y, q[1] + o[1] * z] for y, z in prof]; uv += [(((s - Lb[-1] / 2) % .19) - .095 if False else 0, 0)] * 6
    V = np.array(V); m = 6; F = np.array([(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n) for j in range(5)]); PB = .19 * 2; pdL = G.pad('belt', PB + .02, .062, lambda p: (p.cloth(.4, .3), p.bind(-1, 1, -.029, .029, .001, .007, 1.), [p.web(-.3, .3, y - .008, y + .008, 1.1, bars=[-.19 + .0317 * i for i in range(13)]) for y in (.0085, -.0085)]))
    vy = [-.0285, -.0215, -.018, .018, .0215, .0285]; F2 = []; V2 = []; uv2 = []                      # 무늬가 되풀이되게 마디마다 점을 나눈다
    per = max(1, round(Lb[-1] / PB)); seg = n // per; n2 = seg * per
    for k in range(per):
        for i in range(seg + 1): s = (k * seg + i) / n2 * Lb[-1]; q = np.array([np.interp(s, Lb, pb[:, c]) for c in (0, 1)]); o = nz([np.interp(s, Lb, ob[:, c]) for c in (0, 1)]); V2 += [[q[0] + o[0] * z, BY + y, q[1] + o[1] * z] for y, z in prof]; uv2 += [(-PB / 2 + PB * i / seg, y) for y in vy]
        o_i = k * (seg + 1) * 6; F2 += [(o_i + i * m + j, o_i + (i + 1) * m + j, o_i + (i + 1) * m + j + 1, o_i + i * m + j + 1) for i in range(seg) for j in range(5)]
    V2, uv2 = np.array(V2), np.array(uv2); add('belt', 'web', V2, np.array(F2), uv2, pdL, near(V2, 40))
    def onB(V, a, off=.004, y=BY, tilt=0.):
        r_ = hb(a); q = np.array([sin(a) * r_, cos(a) * r_]); i = np.argmin(np.hypot(pb[:, 0] - q[0], pb[:, 1] - q[1])); o = nz(ob[i]); R = frame_z([o[0], tilt, o[1]]); return V @ R.T + [q[0], y, q[1]] + R[:, 2] * off
    V, F, uv, sz = pillow(.062, .044, .013, .006, .004, 3, 2, .001); 
    def p_cobra(p): p.T[...] = 1; p.H -= 1.2 * (p.line([(-.012, -.03), (-.012, .03)], .0014) + p.line([(.012, -.03), (.012, .03)], .0014)); p.A *= 1.35; p.H += 1.4 * p.box(-.022, -.016, -.008, .008, .002) + 1.4 * p.box(.016, .022, -.008, .008, .002); p.R -= .2
    Q = onB(V, 0, .004); add('belt', 'plastic', Q, F, uv, G.pad('cobra', *(np.array(sz) + .004), p_cobra), near(Q, 30, True))
    # 허리 주머니: 권총 탄창 둘, 섬광탄, 구급, 접은 자루
    def belt_item(part, a, V, F, uv, pad, kind='pouch', y=BY - .02, off=.006, tilt=0.): Q = onB(V, a * D, off, y, tilt); add(part, kind, Q, F, uv, pad, near(Q, 30, True))
    PI = pillow(.036, .092, .026, .005, .005, 2, 4, .002); pdI = G.pad('pist', *(np.array(PI[3]) + .004), lambda p: (p.cloth(.6, .5), p.bind(-.03, .03, -.07, .047, .003, .008, 1.2), p.web(-.010, .010, -.05, .06, 1.6, vert=True, bars=[-.03]), p.dome(0, .022, .005, 1.8)))
    for a in (33, 48): belt_item('beltp', a, PI[0], PI[1], PI[2], pdI); belt_item('beltp', a, MB[0] * [.42, .5, .8] + [0, .054, .003], MB[1], MB[2], pdB, 'mag')
    V, F, uv, sz = pillow(.070, .105, .050, .016, .013, 3, 4, .006); belt_item('beltp', 78, V, F, uv, G.pad('gren', *(np.array(sz) + .004), lambda p: (p.cloth(1., 1.), p.bind(-.05, .05, .012, .09, .012, .008, 1.2), p.web(-.0125, .0125, -.04, .05, 1.8, vert=True, bars=[.004]), p.buckle(0, -.014, .030, .036), p.web(-.036, .036, -.044, -.021, 1.4, bars=[-.03, .03]))), y=BY - .030)
    V, F, uv, sz = pillow(.150, .115, .060, .020, .018, 5, 4, .010); belt_item('beltp', 162, V, F, uv, G.pad('ifak', *(np.array(sz) + .004), lambda p: (p.cloth(1.2, 1.3), p.zip([(-.095, -.02), (-.082, .045), (-.06, .062), (.06, .062), (.082, .045), (.095, -.02)]), [p.web(-.062, .062, y - .0115, y + .0115, 1.6, bars=[-.057, -.019, .019, .057]) for y in (.012, -.026)], p.velcro(-.04, .04, .030, .048))), y=BY - .024)
    V, F, uv, sz = pillow(.105, .085, .036, .014, .012, 4, 3, .008); belt_item('beltp', 118, V, F, uv, G.pad('dump', *(np.array(sz) + .004), lambda p: (p.cloth(1.6, 2.), p.web(-.0125, .0125, -.08, .08, 1.8, vert=True, bars=[.03]), [p.H.__iadd__(2.2 * np.exp(-((p.Y - y - .003 * np.sin(p.X * 90 + y * 300)) / .006) ** 2)) for y in (.022, .0, -.022)])), y=BY - .022)
    # 상완 지혈대는 허리 앞 오른쪽에
    V, F, uv, sz = pillow(.040, .098, .022, .008, .008, 2, 4, .002); belt_item('beltp', -40, V, F, uv, G.pad('tq', *(np.array(sz) + .004), lambda p: (p.T.__setitem__(slice(None), .5), [p.H.__iadd__(1.2 * np.exp(-((p.X - x) / .003) ** 2)) for x in (-.012, 0, .012)], p.web(-.02, .02, -.012, .012, 1.6), p.plastic(p.box(-.004, .004, -.045, .045, .003), 2.5))))
    # ══ 허벅지 권총집(오른쪽)
    th, kn = J[B['thighR']], J[B['shinR']]; ax = nz(th - kn); cT = lambda y: kn + (th - kn) * ((np.asarray(y, float)[..., None] - kn[1]) / (th[1] - kn[1])); pan = CV[(CK == 1) & (CV[:, 0] < 0)]
    def thring(y, off, w=.03):
        c = cT(y); q = pan[np.abs(pan[:, 1] - y) < w]; q = q[q[:, 0] > c[0] - .2]; q = q[q[:, 0] < -.012]; return hull_r(q[:, [0, 2]], off=off, c=(c[0], c[2])), c
    YH = .800; f, c = thring(YH, .003, .07); A0 = -90 * D
    def onT(V, a, y, off=0.): f_, c_ = thring(YH, .003, .07); r_ = f_(a); o = np.array([sin(a), cos(a)]); R = frame_z([o[0], 0, o[1]]); cc = cT(y); return V @ R.T + [cc[0] + o[0] * r_, y, cc[2] + o[1] * r_] + R[:, 2] * off
    V, F, uv, sz = pillow(.120, .185, .010, .022, .004, 6, 6, .0); p_, o_2, Lh = arcpath(lambda a: f(a), (c[0], c[2]), A0 - 38 * D, A0 + 38 * D); Vq = onpath(V * [1, 1, 1], p_, o_2, Lh); Vq = np.stack([Vq[:, 0] + (cT(YH + V[:, 1]) - c)[:, 0], YH + V[:, 1], Vq[:, 2] + (cT(YH + V[:, 1]) - c)[:, 2]], 1); add('holster', 'pouch', Vq, F, uv, G.pad('drop', *(np.array(sz) + .004), lambda p: (p.cloth(.8, .6), p.bind(-.065, .065, -.097, .097, .024, .009, 1.4), [p.web(-.05, .05, y - .0115, y + .0115, 1.5, bars=[-.038, 0, .038]) for y in (.055, .017, -.021, -.059)])), near(Vq, 20))
    V, F, uv, sz = pillow(.056, .165, .036, .014, .009, 3, 6, .003, bot=.72)
    def p_hol(p): p.T[...] = 1; p.H += 1.2 * p.box(-.02, .02, -.075, .01, .006); p.H -= 1.6 * p.line([(-.022, .035), (.022, .05)], .003); p.A *= 1.3; [p.dome(x, y, .0035, 1.) for x, y in ((-.021, -.03), (.021, -.03), (-.017, -.075), (.017, -.075))]; p.H += .14 * p.nz(1.2)
    a = -8 * D; Rz = np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]]); Q = onT(V @ Rz.T, A0, YH - .008, .012); add('holster', 'plastic', Q, F, uv, G.pad('hol', *(np.array(sz) + .004), p_hol), near(Q, 30, True)); V, F, uv, sz = pillow(.034, .078, .028, .006, .006, 2, 4, .001)
    def p_grip(p): p.T[...] = 1; p.H += .5 * np.sin(p.X / .0034 * 2 * pi) * np.sin(p.Y / .0034 * 2 * pi) * p.box(-.016, .016, -.03, .028, .004); p.A *= 1.2; p.H += 1. * p.box(-.03, .03, .033, .06)
    a = 24 * D; Rz = np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]]); Q = onT(V @ Rz.T + [-.026, .100, .004], A0, YH - .008, .014); add('holster', 'mag', Q, F, uv, G.pad('grip', *(np.array(sz) + .004), p_grip), near(Q, 30, True)); V, F, uv, sz = pillow(.026, .050, .024, .004, .004, 2, 2); Q = onT(V + [.006, .092, .006], A0, YH - .008, .014); add('holster', 'metal', Q, F, uv, blk, near(Q, 30, True))
    def ring(part, y, w, th_, leg=None, src=None, pad=None, n=22, a0=None, a1=None, kind='web', kk=30, off=.0015):
        """다리를 두르는 끈. a0 a1 이 없으면 한 바퀴"""
        f_, c_ = src; A = np.linspace(-pi if a0 is None else a0, pi if a1 is None else a1, n + 1); r_ = f_(A); P_ = np.stack([c_[0] + np.sin(A) * r_, np.full(n + 1, y), c_[2] + np.cos(A) * r_], 1); N_ = np.stack([np.sin(A), 0 * A, np.cos(A)], 1); V, F, uv, sz = strip(P_, N_, w, th_, wd=(0, 1, 0)); uv = np.stack([(uv[:, 1] + .19) % .38 - .19 if False else uv[:, 1], uv[:, 0]], 1); return V, F[:, ::-1] if False else F, uv, sz
    def p_webr(p): p.web(-.5, .5, -.0125, .0125, 1., bars=[-.16, .16])
    for y in (YH + .052, YH - .056): f_, c_ = thring(y, .0025, .014); V, F, uv, sz = ring('holster', y, .025, .0028, src=(f_, c_)); add('holster', 'web', V, F, uv, G.pad('ringw', .60, .034, p_webr), near(V, 8)); V, F, uv, sz = pillow(.040, .034, .009, .004, .003, 2, 2); q = np.array([c_[0] + sin(.35) * f_(.35), y, c_[2] + cos(.35) * f_(.35)]); Q = V @ frame_z([sin(.35), 0, cos(.35)]).T + q + [0, 0, .002]; add('holster', 'plastic', Q, F, uv, G.pad('sbuck', *(np.array(sz) + .004), lambda p: p.buckle(0, 0, .040, .036, False)), near(Q, 20, True))
    # 허리띠에서 내려오는 끈
    q0 = onB(np.array([[0, -.02, .004]]), -88 * D)[0]; q1 = onT(np.array([[0, .090, .012]]), A0, YH)[0]; P_ = np.array([q0 + (q1 - q0) * t + [-.002 * sin(pi * t), 0, 0] for t in np.linspace(0, 1, 6)]); V, F, uv, sz = strip(P_, np.tile([-1., 0, 0], (6, 1)), .038, .003); add('holster', 'web', V, F, uv, G.pad('dropw', *(np.array(sz) + .004), lambda p: p.web(-.019, .019, -.2, .2, 1.2, vert=True, bars=[-.05, .05])), near(V, 20))
    # ══ 무릎 보호대
    for c_n, sg in (('L', 1), ('R', -1)):
        kj, fj, tj = J[B['shin' + c_n]], J[B['foot' + c_n]], J[B['thigh' + c_n]]; pl = CV[(CK == 1) & (CV[:, 0] * sg > 0)]; w_ = lambda V: (lambda g: (g.__setitem__((slice(None), B['thigh' + c_n]), ss(-.05, .05, V[:, 1] - kj[1]) * .8 + .1), g.__setitem__((slice(None), B['shin' + c_n]), 1 - (ss(-.05, .05, V[:, 1] - kj[1]) * .8 + .1)), g)[2])(np.zeros((len(V), NK)))
        cl_ = lambda y: tj + (kj - tj) * ((tj[1] - y) / (tj[1] - kj[1])) if y > kj[1] else kj + (fj - kj) * ((kj[1] - y) / (kj[1] - fj[1]))
        def kring(y, w=.02): c = cl_(y); q = pl[np.abs(pl[:, 1] - y) < w]; return hull_r(q[:, [0, 2]], off=.002, c=(c[0], c[2])), c
        fk, ck = kring(kj[1] + .005, .055); r0 = float(fk(sg * .12)); V, F, uv, sz = pillow(.142, .185, .020, .050, .010, 8, 9, .010, top=1.0, bot=.90); Y0 = kj[1] + .004; a = V[:, 0] / (r0 + .004); dz = -(V[:, 1] / .0925) ** 2 * .010; A_ = sg * .12 + a; c_ = np.array([cl_(Y0 + y) for y in V[:, 1]]); rr_ = np.maximum(r0 + dz, 0) + V[:, 2]; Q = np.stack([c_[:, 0] + np.sin(A_) * rr_, Y0 + V[:, 1], c_[:, 2] + np.cos(A_) * rr_], 1)
        def p_knee(p):
            p.cloth(.8, .6); p.bind(-.074, .074, -.096, .096, .052, .008, 1.2); m = p.box(-.054, .054, -.072, .074, .038); p.raise_(m, 3.4, tint=1., rough=-.2); p.A *= 1 + .35 * m; g = sum(np.exp(-((p.Y - y - (p.X / .054) ** 2 * .008) / .0022) ** 2) for y in (-.036, -.018, 0, .018, .036)) * p.box(-.042, .042, -.05, .054, .02); p.H -= 1.5 * g; p.A *= 1 - .4 * g; p.A *= 1 + m * (.10 * p.nz(6) + .35 * np.clip(p.nz(1.6) - 1.6, 0, 1)); [p.dome(x, y, .004, 1.2) for x, y in ((-.044, .05), (.044, .05), (-.040, -.05), (.040, -.05))]
        G.add('knee', 'pouch', Q, F, uv, G.pad('knee', *(np.array(sz) + .004), p_knee), w_(Q))
        for y in (kj[1] + .058, kj[1] - .062): f_, c__ = kring(y, .014); V, F, uv, sz = ring('knee', y, .028, .0028, src=(f_, c__), n=18, a0=sg * .12 + .75, a1=sg * .12 + 2 * pi - .75); G.add('knee', 'web', V, F, uv, G.pad('kneew', .42, .037, lambda p: p.web(-.3, .3, -.014, .014, 1.2, bars=[-.15, .15])), near(V, 8))
    G.J, G.near, G.tw, G.onB, G.zF, G.zB, G.Ls, G.hb = J, near, tw, onB, zF, zB, Ls, hb; G.ctx = dict(P=P, W=W, TP=TP, CV=CV, CK=CK, add=add, near=near, tw=tw, strapmap=strapmap, blk=blk, SW=SW, FB=FB, reg=reg, onF=onF, topy=topy, slope=slope, SHB=SHB); return G


def finish(G):
    S = G.sh; H = gaussian_filter(S.H, .55); gx = -(np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2 / S.M; gy = -(np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2 / S.M; l = np.hypot(gx, gy); k = 1.5 * np.tanh(l / 1.5) / np.maximum(l, 1e-6); cav = np.clip(1 + (H - gaussian_filter(H, 5)) * .16, .45, 1.15) * np.clip(1 + (H - gaussian_filter(H, 1.6)) * .22, .6, 1.2); e = lambda a: np.clip(a * 255 + .5, 0, 255).astype(np.uint8); return np.dstack([e(.5 + gx * k / 4), e(.5 + gy * k / 4), e(np.clip(cav, 0, 1) * S.O)]), np.dstack([e(np.clip(S.A * np.maximum(cav, 1), 0, 2) / 2), e(.5 + S.R / 2), e(S.T)])
def dress(ms, looks, G):
    """차림표를 새 부품으로 바꾸고 세 벌의 몸에 넣는다"""
    NEW = {p for p in G if p != 'base'}
    for me, P in zip(ms.values(), lods_of(G)):
        for p, L in P.items():
            if p in NEW: me.P[p] = []
            for q in L: me.P.setdefault(p, []).append(q)
def lods_of(G):
    import manbuild; m = manbuild.Mesh(); m.P = G; f, n = manbuild.lods(m, .34, .085); return [G, f.P, n.P]


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); cl = pickle.load(open(f'{WD}/cloth.pkl', 'rb')); 
    def run(plan):
        G = build(cl, plan)
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'manwear.py')): import manwear; manwear.more(G)
        return G
    G = run(packing(run(None).size))
    a, b = finish(G); from PIL import Image; Image.fromarray(a).save(f'{WD}/g0.png'); Image.fromarray(b).save(f'{WD}/g1.png'); pickle.dump(G.P, open(f'{WD}/gear.pkl', 'wb')); print('장비', {p: sum(len(q['F']) for q in L) for p, L in G.P.items()}, '칸', len(G.pads))
