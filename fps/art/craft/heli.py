# 수송 헬기: 중형 쌍발 다목적 헬기의 겉과 객실 안. 특정 기종의 이름이나 표식은 없다. 원점은 바퀴가 닿는 땅, 앞이 +z, 왼쪽이 +x
from ck import *
TINY[0] = .024
BODY = '#3c3e35'; P0 = mat(BODY, .72, .05, PAINT); SK = mat(BODY, .72, .05, SKIN); DK = mat('#2b2d28', .7, .1, PAINT); BK = mat('#141516', .7, 0, RUB); BL = mat('#26272a', .62, .1, PAINT); AL = mat('#8f9396', .38, .9, METAL); ST = mat('#55585b', .45, .85, METAL); CH = mat('#c4c8cc', .16, 1, METAL); TI = mat('#4a4640', .5, .8, METAL); RB = mat('#111213', .85, 0, RUB)
INN = '#979c95'; I0 = mat(INN, .58, .05, PAINT); I1 = mat('#858a84', .6, .05, PAINT); QL = mat('#8b8f84', .92, 0, QUILT); FL = mat('#5a5f60', .85, .1, GRIT); CL = mat('#737876', .92, 0, CLOTH); WB = mat('#8a8054', .9, 0, CLOTH); BKW = mat('#1b1c1d', .9, 0, CLOTH); IA = mat('#a2a6a8', .36, .85, METAL); PN = mat('#1f2123', .55, .1, PAINT); LM = FOAM
def pch(X, Y): # 넘치지 않는 부드러운 잇기
    X, Y = np.array(X, float), np.array(Y, float); o = np.argsort(X); X, Y = X[o], Y[o]; h = np.diff(X); d = np.diff(Y) / h; m = np.zeros(len(X)); w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; s = d[:-1] * d[1:] > 0; m[1:-1][s] = (w1 + w2)[s] / (w1[s] / d[:-1][s] + w2[s] / d[1:][s]); m[0], m[-1] = d[0], d[-1]
    def f(x): i = np.clip(np.searchsorted(X, x) - 1, 0, len(h) - 1); t = (x - X[i]) / h[i]; return (1 + 2 * t) * (1 - t) ** 2 * Y[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * Y[i + 1] + t * t * (t - 1) * h[i] * m[i + 1]
    return f
#        z     yb    yt    hw    rb    rt
HULL = [(4.96, 1.20, 1.30, .05, .05, .05), (4.93, 1.06, 1.44, .22, .18, .18), (4.84, .96, 1.56, .42, .28, .28), (4.62, .84, 1.69, .68, .36, .36), (4.25, .72, 1.82, .88, .38, .36), (3.95, .66, 1.92, .97, .38, .30), (3.55, .62, 2.26, 1.04, .38, .27), (3.15, .60, 2.56, 1.10, .38, .27), (2.75, .59, 2.67, 1.14, .37, .28), (2.30, .58, 2.71, 1.165, .36, .28), (1.4, .58, 2.74, 1.18, .35, .28), (0, .58, 2.75, 1.18, .35, .28), (-1.6, .58, 2.75, 1.18, .35, .28), (-2.3, .59, 2.73, 1.16, .36, .30), (-2.9, .66, 2.69, 1.08, .40, .34), (-3.6, .81, 2.61, .93, .42, .38), (-5.0, 1.10, 2.45, .63, .40, .38), (-6.4, 1.38, 2.31, .42, .34, .34), (-7.5, 1.57, 2.22, .30, .27, .27), (-8.3, 1.70, 2.14, .23, .20, .20), (-8.8, 1.78, 2.10, .16, .15, .15), (-9.02, 1.88, 2.02, .05, .05, .05)]
CAV = [(3.86, .97, 1.66, .84, .05, .16), (3.55, .97, 2.18, .96, .05, .22), (3.15, .97, 2.48, 1.02, .05, .22), (2.75, .97, 2.55, 1.06, .05, .22), (2.30, .97, 2.55, 1.085, .05, .22), (1.4, .97, 2.55, 1.10, .05, .22), (0, .97, 2.55, 1.10, .05, .22), (-2.06, .97, 2.55, 1.10, .05, .22)]
def fns(S): A = np.array(S); return [pch(A[:, 0], A[:, i]) for i in range(1, 6)]
def half(pr, N=(4, 7, 9, 7, 4), lean=.05):
    yb, yt, hw, rb, rt = [float(v) for v in pr]; h = yt - yb; rb, rt = min(rb, hw * .98, h * .49), min(rt, hw * .98, h * .49); P = [(x, yb) for x in np.linspace(0, hw - rb, N[0], endpoint=False)]; P += [(hw - rb + rb * math.sin(a), yb + rb - rb * math.cos(a)) for a in np.linspace(0, math.pi / 2, N[1], endpoint=False)]; P += [(hw, y) for y in np.linspace(yb + rb, yt - rt, N[2], endpoint=False)]; P += [(hw - rt + rt * math.cos(a), yt - rt + rt * math.sin(a)) for a in np.linspace(0, math.pi / 2, N[3], endpoint=False)]; P += [(x, yt) for x in np.linspace(hw - rt, 0, N[4])]; P = np.array(P); P[:, 0] *= 1 - lean * np.clip((P[:, 1] - yb) / h, 0, 1) ** 2; return P
def hullat(z): return half([f(z) for f in HF])
HF, CF = fns(HULL), fns(CAV)
def loft(F, Z, m, lean=.05, crown=0): # 고리를 이은 닫힌 덩어리. uv: (앞뒤, 배에서 등까지)
    V, U = [], []; n = None
    for z in Z:
        h = half([f(z) for f in F], lean=lean)
        if crown: h[:, 1] += crown * np.clip((h[:, 1] - h[:, 1].mean()) * 8, 0, 1) * (1 - (h[:, 0] / max(h[:, 0].max(), 1e-3)) ** 2)
        s = np.concatenate(((0,), np.cumsum(np.linalg.norm(np.diff(h, axis=0), axis=1)))); s /= s[-1]; u = (z + 8.4) / 13.5; r = np.vstack((h, h[-2:0:-1] * (-1, 1))); q = np.concatenate((s, s[-2:0:-1])); n = len(r); V.append(np.column_stack((r, np.full(n, z)))); U.append(np.column_stack((np.full(n, u), q)))
    T = []; k = len(Z)
    for i in range(k - 1):
        for j in range(n): a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j; T += [(a, b, c), (a, c, d)]
    V = np.vstack(V); U = np.vstack(U); up = Z[-1] > Z[0]
    if not up: T = [(a, c, b) for a, b, c in T]
    for e, i in ((0, 0), (1, k - 1)):
        c = len(V); V = np.vstack((V, V[i * n:(i + 1) * n].mean(0))); U = np.vstack((U, U[i * n:(i + 1) * n].mean(0))); T += [((c, i * n + (j + 1) % n, i * n + j) if (e == 0) == up else (c, i * n + j, i * n + (j + 1) % n)) for j in range(n)]
    return dict(v=V, t=np.array(T), uv=U)
def srf(L): # 매끈한 원래 면에서 법선과 uv 를 얻는다
    p = piece(L['v'], L['t'], SK, 50, uv=L['uv']); b = BVHTree.FromPolygons([tuple(v) for v in p['v']], [tuple(map(int, t)) for t in p['t']], all_triangles=True)
    def f(q):
        co, n, i, d = b.find_nearest(Vector(q)); t = p['t'][i]; A = p['v'][t]; e0, e1, e2 = A[1] - A[0], A[2] - A[0], np.array(co) - A[0]; d00, d01, d11, d20, d21 = e0 @ e0, e0 @ e1, e1 @ e1, e2 @ e0, e2 @ e1; D = max(d00 * d11 - d01 * d01, 1e-18); v = (d11 * d20 - d01 * d21) / D; w = (d00 * d21 - d01 * d20) / D; B = np.array((1 - v - w, v, w)); N = B @ p['n'][t]; return np.array(co), N / np.linalg.norm(N), B @ p['uv'][t], d
    f.bvh = b; return f
def fnp(L, F, m, skinuv=True): # L 의 점들을 원래 면 위의 법선으로
    v, t = L; o = [F(q) for q in v]; p = dict(v=v, n=np.array([q[1] for q in o]), t=t, c=np.tile(m[0], (len(v), 1)).astype(float), m=np.tile(m[1:], (len(v), 1)).astype(float), uv=np.array([q[2] for q in o]) if skinuv else np.zeros((len(v), 2))); f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); s = (f * p['n'][t].sum(1)).sum(1); p['t'] = np.where((s > 0)[:, None], t, t[:, ::-1]); return p
def compact(v, t): u, i = np.unique(t, return_inverse=True); return v[u], i.reshape(-1, 3)
# 창과 문의 자리 (z, y)
WIN = dict(door=rnd([(3.60, 1.72), (3.06, 2.40), (2.62, 2.44), (2.60, 1.62), (3.52, 1.62)], [.06, .10, .08, .08, .06]), gun=rnd([(2.36, 1.66), (2.36, 2.42), (1.46, 2.42), (1.46, 1.66)], .08), w1=rnd([(-1.16, 1.66), (-1.16, 2.40), (-1.74, 2.40), (-1.74, 1.66)], .13), chin=rnd([(4.62, 1.02), (4.20, 1.52), (3.92, 1.50), (3.94, .92), (4.30, .86)], [.10, .10, .08, .10, .10]))
DOOR = rnd([(1.16, .965), (1.16, 2.47), (-.96, 2.47), (-.96, .965)], [.02, .12, .12, .02])
WS = [([(.10, .06), (.80, .06), (.76, .80), (.10, .80)], 1), ([(-.10, .06), (-.80, .06), (-.76, .80), (-.10, .80)], 1), ([(-.055, .06), (.055, .06), (.055, .80), (-.055, .80)], 0)] # 앞유리 (옆, 비탈 위)
def wsm(): a, b = Vector((0, 1.92, 3.95)), Vector((0, 2.56, 3.15)); u = (b - a).normalized(); n = Vector((1, 0, 0)).cross(u); n = n if n.y > 0 else -n; return np.array([[1, 0, 0, 0], [0, u.y, n.y, a.y], [0, u.z, n.z, a.z], [0, 0, 0, 1.]])
def pane(poly, M, F, m, off=-.010, step=.12): # 겉면을 따라 휜 유리. M: 판의 좌표계(z 로 쏜다)
    P = np.array(poly); lo, hi = P.min(0), P.max(0); n = [max(2, int((hi[i] - lo[i]) / step)) for i in (0, 1)]; pts, T = [], []
    q = prism(poly, .01, m, 0); s = q['n'][:, 2] > .9; tri = [t for t in q['t'] if s[t].all()]; r = dice(dict(v=q['v'], n=q['n'], c=q['c'], m=q['m'], uv=q['uv'], t=np.array(tri)), step); v, t = compact(r['v'], r['t']); o = []
    for p in v:
        a = M @ np.array((p[0], p[1], 1.2, 1)); d = -M[:3, 2]; h = F.bvh.ray_cast(Vector(a[:3]), Vector(d), 2.4); co, N, _, _ = F(h[0] if h[0] is not None else a[:3] + d * 1.2); o.append((co + N * off, N))
    g = dict(v=np.array([x[0] for x in o]), n=np.array([x[1] for x in o]), t=t, c=np.tile(m[0], (len(v), 1)).astype(float), m=np.tile(m[1:], (len(v), 1)).astype(float), uv=np.zeros((len(v), 2))); f = np.cross(g['v'][t[:, 1]] - g['v'][t[:, 0]], g['v'][t[:, 2]] - g['v'][t[:, 0]]); g['t'] = np.where(((f * g['n'][t].sum(1)).sum(1) > 0)[:, None], t, t[:, ::-1]); return g
def rim(poly, M, F, m, w=.022, h=.010): # 유리 둘레의 테
    P = np.array(poly); out = []; q = []
    for p in P: a = M @ np.array((p[0], p[1], 1.2, 1)); d = -M[:3, 2]; r = F.bvh.ray_cast(Vector(a[:3]), Vector(d), 2.4); co, N, _, _ = F(r[0] if r[0] is not None else a[:3]); q.append((co, N))
    n = len(q); C = np.array([x[0] for x in q]); N = np.array([x[1] for x in q]); T = np.roll(C, -1, 0) - np.roll(C, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); W = np.cross(T, N); cen = C.mean(0); W *= np.sign(((C - cen) * W).sum(1))[:, None]; V, F2, k = [], [], 4
    for i in range(n): V += [C[i] - W[i] * w * .35 - N[i] * .012, C[i] - W[i] * w * .35 + N[i] * h * .8, C[i] + W[i] * w * .55 + N[i] * h, C[i] + W[i] * w + N[i] * .001]
    for i in range(n):
        for j in range(3): a, b, c, d = i * 4 + j, i * 4 + j + 1, (i + 1) % n * 4 + j + 1, (i + 1) % n * 4 + j; F2 += [(a, b, c), (a, c, d)]
    p = piece(V, F2, m, 40); f = p['n'][len(p['n']) // 2]; s = sum(p['n'][i] @ F(p['v'][i])[1] for i in range(0, len(p['v']), 7)); return p if s > 0 else {**p, 'n': -p['n'], 't': p['t'][:, ::-1]}
SIDE = {e: np.array([[0, 0, e, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.]]) for e in (-1, 1)}
def hull(c):
    Z = np.concatenate((np.array((4.96, 4.945, 4.93, 4.90, 4.84, 4.74, 4.62, 4.45, 4.25, 4.1, 3.95, 3.75, 3.55, 3.35, 3.15, 2.95, 2.75, 2.5)), np.linspace(2.3, -2.3, 12), np.linspace(-2.6, -8.3, 15), (-8.6, -8.85, -9.0))); H = loft(HF, Z[::-1], SK, crown=.05); F = c.F = srf(H); K = loft(CF, [-2.06, -1.4, -.7, 0, .7, 1.4, 2.3, 2.75, 3.15, 3.35, 3.55, 3.70, 3.86], I0, 0); FK = c.FK = srf(K); M = c.WM = wsm(); C = [((K['v'], K['t']), 1)]; pr = lambda P, d, ax='x', at=(0, 0, 0): weld(prism(P, d, SK, 0, ax=ax, at=at))
    C += [(pr(DOOR, 4), 2), (pr(WIN['door'], 4), 3), (pr(WIN['gun'], 4), 3), (pr(WIN['w1'], 4), 3)]
    for P, r in WS: q = prism(rnd(P, .06 if r else .03), .5, SK, 0); C.append((weld(xf(q, M)), 3))
    v, t, I = cut((H['v'], H['t']), C); print('겉', {i: int((I == i).sum()) for i in range(6)}, flush=True)
    skin = fnp(compact(v, t[I == 0]), F, SK); c.put('hull', skin); wall = compact(v, t[I == 1]); w = fnp(wall, FK, I0, False); w['n'] = -w['n']; w['t'] = w['t'][:, ::-1]; f = np.abs(w['n'][:, 1]) > .9; c.put('cabin', fine(w, .42)); [c.put('cabin' if i == 2 else 'hull', piece(*compact(v, t[I == i]), I1 if i == 2 else DK, 40)) for i in (2, 3) if (I == i).any()]
    # 유리와 테
    G = mat('#0c1210', .05, 0, PAINT)
    for e in (-1, 1):
        for k in ('door', 'w1'): c.put('glass', pane(WIN[k], SIDE[e], F, G)); c.put('hull', rim(WIN[k], SIDE[e], F, DK))
        c.put('chinglass', pane(WIN['chin'], SIDE[e], F, mat('#0a0d0e', .06, 0, PAINT), .003)); c.put('hull', rim(WIN['chin'], SIDE[e], F, DK), rim(WIN['gun'], SIDE[e], F, DK)); d = P0
        # 사수 창 앞쪽 붙박이 유리와 문틀, 조종석 문 이음과 손잡이
        g = rnd([(2.36, 1.66), (2.36, 2.42), (2.02, 2.42), (2.02, 1.66)], .08); c.put('glass', pane(g, SIDE[e], F, G, -.03)); c.put('hull', box(.03, .74, .035, (e * 1.125, 2.04, 2.02), DK), box(.03, .03, .012, (e * 1.18, 1.52, 2.66), ST), rod((e * 1.185, 1.50, 2.70), (e * 1.185, 1.50, 2.84), .010, DK))
    for P, r in WS: c.put('glass', pane(rnd(P, .06 if r else .03), M, F, G)); c.put('hull', rim(rnd(P, .06 if r else .03), M, F, DK, .02))
def at(F, x, y, z): return F((x, y, z))
def outside(c):
    P = []; F = c.F
    # 지붕 위 덮개: 회전축을 감싸고 꼬리로 흘러내린다
    D = [(3.02, 2.57, 2.61, .22, .02, .02), (2.85, 2.61, 2.72, .40, .04, .05), (2.45, 2.63, 2.92, .52, .05, .16), (1.9, 2.64, 3.12, .60, .05, .22), (1.2, 2.64, 3.27, .64, .05, .24), (.4, 2.64, 3.35, .66, .05, .25), (-.6, 2.64, 3.35, .66, .05, .25), (-1.6, 2.64, 3.27, .62, .05, .25), (-2.2, 2.62, 3.16, .56, .05, .25), (-2.6, 2.40, 3.06, .50, .1, .24), (-3.6, 2.20, 2.80, .36, .1, .2), (-4.6, 2.10, 2.58, .22, .1, .14), (-5.3, 2.10, 2.42, .10, .05, .06)]
    L = loft(fns(D), np.linspace(3.02, -5.3, 21)[::-1], P0, .10, .03); f = c.FD = srf(L); P.append(fnp((L['v'], L['t']), f, P0, False))
    for e in (-1, 1): # 엔진 덮개: 앞 흡기구, 둥근 몸, 뒤로 꺾이는 배기구
        ex, ey = e * .86, 2.98; prof = [(.20, .60), (.215, .86), (.235, 1.00), (.262, 1.04), (.288, 1.03), (.302, 1.00), (.318, .90), (.335, .72), (.345, .50), (.345, .49), (.349, .485), (.349, .475), (.345, .47), (.348, .1), (.348, -.30), (.352, -.305), (.352, -.33), (.348, -.335), (.342, -.62), (.325, -.80), (.30, -.92)]; n = lathe([(r, z) for r, z in prof], P0, 32, 'z', (0, 0, 0), 40); n['v'][:, 1] *= .95; P.append(mv(n, ex, ey, 0)); inn = lathe([(.0, .58), (.20, .60)], BK, 24, 'z', (0, 0, 0)); P += [mv(inn, ex, ey, 0), mv(lathe([(0, .96), (.05, .94), (.095, .84), (.105, .70), (.105, .58)], ST, 18, 'z'), ex, ey, 0)]
        for k in range(5): a = TAU * k / 5; P.append(bar((ex + .09 * math.cos(a), ey + .09 * math.sin(a), .80), (ex + .22 * math.cos(a), ey + .21 * math.sin(a), .80), .012, .05, ST))
        P.append(torus(.268, .020, (ex, ey, 1.028), TI, 'z', 32, 8)); q = rnd([(-.30, -.27), (.30, -.27), (.30, .27), (-.30, .27)], .12, 4); path = [(ex, ey, -.88), (ex + e * .02, ey + .01, -1.10), (ex + e * .10, ey + .03, -1.40), (ex + e * .22, ey + .05, -1.66)]
        P += [sweep(q, crv(path, 8), P0, up=(0, 1, 0), cap=False, sc=np.linspace(1.0, .84, 8)), sweep(list(np.array(q) * .88)[::-1], crv(path, 5)[1:], BK, up=(0, 1, 0), cap=False, sc=np.linspace(.97, .84, 4)), xf(prism(list(np.array(q) * .8), .01, BK, 0), np.array(Matrix.Translation(path[2]) @ Matrix.Rotation(-e * .4, 4, 'Y')))]
        for k in range(3): P.append(xf(bar((-.24, -.12 + k * .12, 0), (.24, -.12 + k * .12, 0), .05, .010, TI), np.array(Matrix.Translation((path[-1][0] - e * .02, path[-1][1], path[-1][2] + .05)) @ Matrix.Rotation(-e * .5, 4, 'Y'))))
        P += [sweep(rnd([(-.03, -.05), (.03, -.05), (.03, .05), (-.03, .05)], .02), [(e * .60, 2.90, .20), (e * .80, 2.94, .20)], P0), box(.30, .02, .50, (e * .40, 3.33, -.95), DK, .006), *rivets((e * .60, 3.315, .55), (e * .60, 3.315, -.35), (e * .4, 1, 0), .11, P0, .008)]
        # 미끄럼문: 뒤로 밀어 둔 문짝(옆판 바깥에 겹친다), 위아래 레일
        dz0, dz1 = -1.03, -2.86; g = lambda u, v, o=.050: F((e * 1.3, .93 + (2.50 - .93) * v, dz0 + (dz1 - dz0) * u)); w = [rnd([(-1.20, 1.62), (-1.20, 2.36), (-1.80, 2.36), (-1.80, 1.62)], .13), rnd([(-1.98, 1.62), (-1.98, 2.36), (-2.58, 2.36), (-2.58, 1.62)], .13)]; o = rnd([(dz0, .94), (dz0, 2.50), (dz1, 2.50), (dz1, 1.02), (dz1 + .06, .94)], .10); dr = dice(prism(o, .045, P0, .006, w, 'x'), .42); vv = dr['v'].copy(); nn = dr['n'].copy()
        for i, v in enumerate(vv): co, N, _, _ = F((e * 1.25, v[1], v[2])); s = v[0] * e; vv[i] = co + N * (.052 + s); nn[i] = N * np.sign(dr['n'][i, 0] * e) if abs(dr['n'][i, 0]) > .7 else dr['n'][i]
        dr['v'], dr['n'] = vv, nn; fa = np.cross(vv[dr['t'][:, 1]] - vv[dr['t'][:, 0]], vv[dr['t'][:, 2]] - vv[dr['t'][:, 0]]); s = (fa * nn[dr['t']].sum(1)).sum(1); dr['t'] = np.where((s > 0)[:, None], dr['t'], dr['t'][:, ::-1]); P.append(dr)
        for q in w: pn = pane(q, SIDE[e], F, mat('#0c1210', .05, 0, PAINT), .050); c.put('glass', pn); r = rim(q, SIDE[e], F, DK); r['v'] = r['v'] + r['n'] * 0 + np.array([F(p)[1] for p in r['v']]) * .074; P.append(r)
        rail = lambda y, z0, z1, o: [tuple(F((e * 1.3, y, z))[0] + F((e * 1.3, y, z))[1] * o) for z in np.linspace(z0, z1, 9)]; P += [sweep(rnd([(-.022, -.014), (.022, -.014), (.022, .014), (-.022, .014)], .005, 2), rail(2.56, 1.20, -2.98, .012), DK, up=(0, 1, 0)), sweep(rnd([(-.02, -.012), (.02, -.012), (.02, .012), (-.02, .012)], .005, 2), rail(.905, 1.20, -2.98, .012), DK, up=(0, 1, 0))]
        co, N, _, _ = F((e * 1.3, 1.45, -1.12)); P += [box(.03, .16, .07, tuple(co + N * .088), DK, .010), rod(tuple(co + N * .115 + (0, .06, 0)), tuple(co + N * .115 + (0, -.06, 0)), .010, ST)]
        # 주바퀴: 앞에서 뒤로 뻗은 팔(발판 겸), 완충기, 바퀴
        wx, wy, wz = e * 1.36, .335, 1.50; arm = crv([(e * 1.02, .80, 2.75), (e * 1.14, .74, 2.35), (e * 1.24, .60, 1.95), (e * 1.24, .40, 1.52)], 12); P += [sweep([(-.17, 0), (-.13, .035), (0, .05), (.13, .035), (.17, 0), (.13, -.035), (0, -.05), (-.13, -.035)], arm, P0, up=(e * .35, 1, .4), sc=np.concatenate((np.linspace(1.05, .95, 6), np.linspace(.85, .42, 6)))), rod((e * 1.20, .42, 1.52), (e * 1.20, 1.05, 1.42), .040, CH, 16), lathe([(.052, 0), (.062, .02), (.062, .60), (.052, .62), (.052, 0)], P0, 18, 'y', (e * 1.195, .92, 1.41)), box(.16, .50, .26, (e * 1.15, 1.58, 1.40), P0, .05), ball(.075, (e * 1.20, .44, 1.52), P0, 16), rod((e * 1.18, wy, wz), (e * 1.44, wy, wz), .035, ST, 12), tube([(e * 1.25, .48, 1.58), (e * 1.27, .75, 1.52), (e * 1.24, 1.0, 1.48), (e * 1.19, 1.2, 1.50)], .010, RB, 6, spline=10), rod((e * 1.23, .52, 1.44), (e * 1.23, .76, 1.36), .012, ST, 8), rod((e * 1.23, .76, 1.36), (e * 1.21, .95, 1.42), .012, ST, 8)]
        P += wheel(wx, wy, wz, .335, .235, e)
        # 수평 꼬리날개, 불빛, 안테나, 손잡이, 발판 구멍
        P += [cyl(.035, .03, (e * .90, 3.305, -.4), DK, 'y', 12), ball(.030, (e * .90, 3.322, -.4), mat('#8e1610' if e > 0 else '#126c34', .2, 0, RUB), 12, (1, .8, 1.5)), *[rod((e * 1.19, 1.25 + k * .33, 2.52), (e * 1.19, 1.25 + k * .33, 2.38), .012, DK, 8) for k in (0,)]]
        for z in (4.0, -3.4): co, N, _, _ = F((e * .9, 1.3, z)); M_, _ = seg(co, co + N * .02); P.append(xf(cyl(.035, .016, (0, 0, 0), DK, 'z', 14), M_))
    # 코: 불빛, 숨구멍, 피토관, 와이퍼
    for e in (-1, 1):
        co, N, _, _ = F((e * .62, 2.75, 2.86)); P += [prism(rnd([(-.05, -.02), (.04, -.02), (.03, .10), (-.02, .10)], .01), .020, DK, .004, ax='x', at=tuple(co)), rod(tuple(co + (0, .095, -.05)), tuple(co + (0, .095, .17)), .012, ST, 10), rod(tuple(co + (0, .095, .16)), tuple(co + (0, .095, .21)), .006, ST, 6)]
        a, b = c.WM @ (e * .14, .03, .035, 1), c.WM @ (e * .52, .52, .045, 1); P += [bar(a[:3], b[:3], .018, .010, BK), rod(a[:3] - (0, .02, 0), a[:3] + (0, .03, 0), .016, DK)]; a2, b2 = c.WM @ (e * .33, .22, .03, 1), c.WM @ (e * .62, .74, .035, 1); P.append(bar(a2[:3], b2[:3], .012, .022, BK))
    P += [ball(.10, (0, .60, 4.0), DK, 20, (1, .7, 1)), ball(.055, (0, .585, 4.0 + .06), mat('#d8dcd8', .08, .2, PAINT), 14, (1, .6, 1)), box(.34, .03, .22, (0, .57, 1.9), DK, .01), box(.16, .05, .55, (.35, .565, -.9), DK, .02), sweep([(-.004, -.12), (.004, -.12), (.003, .12), (-.003, .12)], [(0, .44, -1.35), (0, .59, -1.55)], DK, up=(0, 0, 1)), prism([(-2.45, 3.02), (-2.72, 2.96), (-2.84, 3.40), (-2.74, 3.42)], .014, DK, .003, ax='x'), prism(rnd([(2.62, 2.78), (2.34, 2.88), (2.26, 3.14), (2.34, 3.16)], .02), .014, DK, .004, ax='x')]
    P += [xf(prism(rnd([(-.05, -.16), (.05, -.16), (.05, .16), (-.05, .16)], .03), .02, BK, .004, ax='y'), np.array(Matrix.Translation((0, 3.335, .95)) @ Matrix.Rotation(.09, 4, 'X')))]
    # 꼬리 기둥, 톱니 상자
    af = lambda ch, th, n=9: [(th * .5 * 5 * (.2969 * math.sqrt(t) - .126 * t - .3516 * t * t + .2843 * t ** 3 - .1036 * t ** 4) * 2, ch * (.35 - t)) for t in (np.linspace(0, 1, n) ** 1.6)]
    def wing(st, m): # st: [(가운데 점, 위 방향 아님, 시위, 두께, 단면의 x축, 단면의 z축)]
        V, T = [], []; k = 0
        for p, ch, th, X, Zz in st: h = af(ch, th); s = h + [(-x, z) for x, z in h[-2:0:-1]]; k = len(s); V += [np.array(p) + np.array(X) * x + np.array(Zz) * z for x, z in s]
        for i in range(len(st) - 1):
            for j in range(k): a, b, d, e = i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j; T += [(a, b, d), (a, d, e)]
        n = len(V)
        for e in (0, len(st) - 1): V.append(np.mean(V[e * k:(e + 1) * k], 0)); T += [(n + (e > 0), e * k + (j + 1) % k, e * k + j) for j in range(k)]
        q = piece(V, T, m, 45); vol = np.einsum('ij,ij->', q['v'][q['t'][:, 0]] - np.mean(q['v'], 0), np.cross(q['v'][q['t'][:, 1]] - q['v'][q['t'][:, 0]], q['v'][q['t'][:, 2]] - q['v'][q['t'][:, 0]])); return q if vol > 0 else {**q, 'n': -q['n'], 't': q['t'][:, ::-1]}
    X, Zz = (1, 0, 0), (0, 0, 1); P.append(wing([((0, y, z), ch, th, X, Zz) for y, z, ch, th in ((1.66, -7.95, 1.9, .44), (2.0, -8.02, 1.75, .40), (2.35, -8.22, 1.45, .34), (3.0, -8.78, 1.16, .27), (3.7, -9.38, 1.02, .23), (4.25, -9.84, .92, .21), (4.45, -10.0, .72, .14))], P0))
    P += [ball(.26, (-.04, 4.28, -9.82), P0, 22, (.85, .75, 1.5)), box(.10, .05, .14, (0, 4.56, -10.0), DK, .02), ball(.035, (0, 4.60, -10.0), mat('#b01a12', .2, 0, RUB), 12)]
    for e in (-1, 1): P.append(wing([((e * x, 2.02, -9.05 - x * .06), ch, th, (0, 1, 0), Zz) for x, ch, th in ((.0, 1.02, .16), (.9, .98, .14), (1.9, .88, .11), (2.18, .84, .09), (2.24, .60, .03))], P0)); P += [rod((e * .10, 1.86, -8.6), (e * .62, 2.0, -8.9), .022, P0, 8)]
    P += [box(.40, .20, .72, (0, 2.03, -9.02), P0, .07), ball(.03, (0, 2.05, -9.62), mat('#e8e4d8', .2, 0, RUB), 10)]
    # 꼬리바퀴
    P += [sweep(rnd([(-.05, -.04), (.05, -.04), (.05, .04), (-.05, .04)], .02), crv([(0, 1.62, -7.6), (0, 1.05, -7.95), (0, .62, -8.18)], 6), P0, up=(1, 0, 0), sc=np.linspace(1.3, .9, 6)), rod((0, 1.72, -8.15), (0, .95, -8.05), .032, CH, 12), lathe([(.045, 0), (.05, .02), (.05, .42), (.045, .44)], P0, 14, 'y', (0, 1.30, -8.10)), box(.20, .06, .14, (0, .60, -8.20), P0, .02), *[prism(rnd([(-.05, 0), (.05, 0), (.03, .40), (-.03, .40)], .02), .018, P0, .004, ax='x', at=(e * .10, .20, -8.22)) for e in (-1, 1)], rod((-.12, .22, -8.22), (.12, .22, -8.22), .02, ST), *wheel(0, .22, -8.22, .22, .14, 1, 1)]
    c.put('hull', P)
def wheel(x, y, z, r, w, e, s=0):
    h = w / 2; t = lathe([(r * .55, -h * .72), (r * .60, -h * .92), (r * .74, -h), (r * .88, -h * .92), (r * .97, -h * .62), (r * .985, -h * .40), (r * .965, -h * .38), (r * .965, -h * .32), (r * .995, -h * .30), (r, -h * .06), (r * .975, -h * .05), (r * .975, h * .05), (r, h * .06), (r * .995, h * .30), (r * .965, h * .32), (r * .965, h * .38), (r * .985, h * .40), (r * .97, h * .62), (r * .88, h * .92), (r * .74, h), (r * .60, h * .92), (r * .55, h * .72)], RB, 20 if s else 30, 'x', (x, y, z), 40); o = [t]
    for q in (-1, 1): L = [(r * .57, q * h * .74), (r * .50, q * h * .66), (r * .40, q * h * .30), (r * .20, q * h * .34), (r * .16, q * h * .52), (0, q * h * .52)]; o += [lathe(L if q > 0 else L[::-1], P0, 16 if s else 24, 'x', (x, y, z), 40, keep=1)] + ([] if s else [bolt((x + q * h * .32, y + r * .30 * math.cos(a), z + r * .30 * math.sin(a)), (q, 0, 0), ST, .011, .010) for a in np.linspace(0, TAU, 8, endpoint=False)])
    return o
def rotor(c): # 돌개 머리. 원점은 축 위 (0, 3.98, .05)
    P = [lathe([(.17, -.72), (.15, -.60), (.115, -.50), (.115, -.16), (.16, -.12), (.17, -.07)], CH, 24, 'y'), lathe([(0, .16), (.06, .155), (.10, .12), (.20, .10), (.23, .07), (.23, -.06), (.20, -.09), (.1, -.10)], TI, 24, 'y', deg=35), lathe([(.20, -.33), (.27, -.32), (.29, -.29), (.29, -.25), (.26, -.22), (.17, -.21)], TI, 28, 'y', deg=35), lathe([(.19, -.42), (.25, -.41), (.27, -.38), (.26, -.345), (.18, -.34)], DK, 28, 'y', deg=35), torus(.075, .016, (0, .17, 0), DK, 'y', 16, 6)]
    for i in range(4):
        q = [prism(rnd([(.14, -.10), (.34, -.075), (.52, -.05), (.52, .05), (.34, .075), (.14, .10)], .03), .10, TI, .012, [circ(.035, 10, .24, 0)], 'y'), cyl(.058, .38, (.62, 0, 0), ST, 'x', 16), lathe([(.058, .46), (.085, .48), (.09, .52), (.09, .62), (.078, .66), (.062, .67)], DK, 18, 'x', deg=35), box(.24, .085, .13, (.86, 0, 0), TI, .02), prism(rnd([(.74, -.09), (1.06, -.10), (1.06, .10), (.74, .09)], .03), .018, ST, .004, ax='y', at=(0, .052, 0)), prism(rnd([(.74, -.09), (1.06, -.10), (1.06, .10), (.74, .09)], .03), .018, ST, .004, ax='y', at=(0, -.052, 0)), *[cyl(.017, .16, (x, 0, z), AL, 'y', 10) for x, z in ((.94, -.055), (.94, .055), (1.02, 0))], lathe([(.0, .0), (.024, .0), (.034, .02), (.034, .20), (.018, .21), (.018, .36), (0, .36)], ST, 12, 'z', (.50, .03, -.40)), rod((.26, .03, -.20), (.50, .03, -.20), .022, TI, 8) , bar((.62, 0, .02), (.60, -.02, .26), .05, .045, TI), rod((.58, -.02, .25), (.27, -.27, .10), .016, AL, 8), ball(.026, (.58, -.02, .25), ST, 10), tube([(.16, .12, .03), (.34, .16, .06), (.55, .12, .05), (.80, .07, .03)], .008, RB, 6, spline=10)]
        P.append(rot(flat(q), 'y', 90 * i))
    c.put('rotor', P)
def blade(c): # 날개 하나. 길이 쪽이 +x
    st = []; R0, R1 = 1.0, 8.18
    for r in (1.0, 1.12, 1.4, 1.75, 2.6, 3.6, 4.6, 5.6, 6.6, 7.5, 7.72, 7.95, 8.18): t = min(1, max(0, (r - 1.0) / .75)); ch = .24 + (.53 - .24) * t * t * (3 - 2 * t); th = .070 - .022 * t; sw = max(0, r - 7.68) * .36; ch *= 1 - max(0, r - 7.95) * .9; st.append((r, ch, th, sw, math.radians(9 - 16 * (r - 1) / 7.2) * (.2 + .8 * t)))
    V, T = [], []; k = 0
    for r, ch, th, sw, tw in st:
        s = [(ch * (.25 - t), th * .5 * 5 * (.2969 * math.sqrt(t) - .126 * t - .3516 * t * t + .2843 * t ** 3 - .1036 * t ** 4) * 2) for t in np.linspace(0, 1, 11) ** 1.7]; s = s + [(z, -y * .8) for z, y in s[-2:0:-1]]; k = len(s); a, b = math.cos(tw), math.sin(tw); V += [(r, y * a - z * -b * 0 + z * b, z * a - y * b - sw) for z, y in s]
    for i in range(len(st) - 1):
        for j in range(k): p, q, u, v = i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j; T += [(p, q, u), (p, u, v)]
    n = len(V)
    for e in (0, len(st) - 1): V.append(tuple(np.mean(V[e * k:(e + 1) * k], 0))); T += [(n + (e > 0), e * k + (j + 1) % k, e * k + j) for j in range(k)]
    p = piece(V, T, BL, 50); vol = np.einsum('ij,ij->', p['v'][p['t'][:, 0]], np.cross(p['v'][p['t'][:, 1]], p['v'][p['t'][:, 2]])); p = p if vol > 0 else {**p, 'n': -p['n'], 't': p['t'][:, ::-1]}; lead = (p['v'][:, 2] > .108) & (p['v'][:, 0] > 1.8); p['c'][lead] = hexc('#4a4c4e'); p['m'][lead, 0] = .45; p['c'][p['v'][:, 0] > 7.9] = hexc('#53512f'); c.put('blade', p, prism(rnd([(1.02, -.12), (1.36, -.14), (1.36, .10), (1.02, .10)], .02), .070, ST, .006, ax='y'))
def trotor(c): # 꼬리 돌개. 축이 x, 원점은 (-.36, 4.30, -9.86)
    P = [cyl(.075, .22, (0, 0, 0), TI, 'x', 16), cyl(.13, .05, (-.05, 0, 0), ST, 'x', 18), cyl(.10, .03, (.08, 0, 0), DK, 'x', 16)]
    for i in range(4):
        V, T = [], []; st = [(.14, .09, .05, 0), (.26, .11, .045, .1), (.40, .24, .030, .16), (.9, .245, .026, .12), (1.5, .245, .022, .06), (1.64, .24, .020, .05), (1.68, .19, .008, .05)]; k = 0
        for r, ch, th, tw in st: s = [(ch * (.3 - t), th * .5 * 5 * (.2969 * math.sqrt(t) - .126 * t - .3516 * t * t + .2843 * t ** 3 - .1036 * t ** 4) * 2) for t in np.linspace(0, 1, 7) ** 1.6]; s = s + [(z, -y) for z, y in s[-2:0:-1]]; k = len(s); a, b = math.cos(tw), math.sin(tw); V += [(y * a + z * b, r, z * a - y * b) for z, y in s]
        for a_ in range(len(st) - 1):
            for j in range(k): p, q, u, v = a_ * k + j, a_ * k + (j + 1) % k, (a_ + 1) * k + (j + 1) % k, (a_ + 1) * k + j; T += [(p, q, u), (p, u, v)]
        n = len(V); V.append(tuple(np.mean(V[-k:], 0))); T += [(n, n - k + (j + 1) % k, n - k + j) for j in range(k)]; p = piece(V, T, BL, 50); vol = np.einsum('ij,ij->', p['v'][p['t'][:, 0]], np.cross(p['v'][p['t'][:, 1]], p['v'][p['t'][:, 2]])); p = p if vol > 0 else {**p, 'n': -p['n'], 't': p['t'][:, ::-1]}; p['c'][p['v'][:, 1] > 1.45] = hexc('#8f8a6a'); P.append(rot([p, rod((.08, .16, .06), (-.05, .20, .07), .010, ST, 6)], 'x', 90 * i))
    c.put('tail', P)
def cabring(z, d=0, y0=None): # 객실 안쪽 벽의 둘레 점(바닥 왼쪽 → 천장 → 바닥 오른쪽), d 만큼 안으로
    h = half([f(z) for f in CF], lean=0); r = np.vstack((h[4:], (h[4:-1] * (-1, 1))[::-1])); r = r[(r[:, 1] > (y0 or .98))]; c = np.array((0, 1.75)); T = np.gradient(r, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.column_stack((-T[:, 1], T[:, 0])); N *= np.sign(((c - r) * N).sum(1))[:, None]; return r + N * d
def cabin(c):
    P = []; fl = .97
    # 갈비뼈 틀: 벽을 따라 도는 디귿자 살과 못 줄
    for z, w, full in ((1.25, .085, 1), (-1.04, .085, 1), (.45, .060, 0), (-.30, .060, 0), (-1.55, .060, 1), (2.42, .075, 1), (2.98, .06, 1), (1.82, .05, 2)):
        r = cabring(z, .0); r = r if full == 1 else r[r[:, 1] > 2.46] if full == 0 else r[r[:, 1] > 2.40]; path = np.column_stack((r, np.full(len(r), z))); P.append(sweep([(-w / 2 - .018, .0), (-w / 2 - .018, .004), (-w / 2, .005), (-w / 2, .040), (w / 2, .040), (w / 2, .005), (w / 2 + .018, .004), (w / 2 + .018, .0)][::-1], path, I0, up=None, cap=True) if 0 else frame(r, z, w, .040, I0))
        for i in range(len(r) - 1):
            a, b = r[i], r[i + 1]; l = np.linalg.norm(b - a); n = max(1, int(l / .10)); t = (b - a) / max(l, 1e-6); m = np.array((-t[1], t[0])); m = m * np.sign(((np.array((0, 1.75)) - a) * m).sum())
            for k in range(n):
                q = a + (b - a) * (k + .5) / n
                for e in (-1, 1): P.append(rivet((q[0] + m[0] * .004, q[1] + m[1] * .004, z + e * (w / 2 + .011)), (m[0], m[1], 0), IA, .0045, .5, 5))
    # 천장: 세로 들보 둘(가벼움 구멍), 관, 전선 다발, 등, 공기 통로
    top = 2.545
    for e in (-1, 1):
        P += [box(.055, .075, 4.4, (e * .46, top - .040, .15), I0, .006), box(.085, .008, 4.4, (e * .46, top - .078, .15), I0, .003)]
        for i in range(17): z = -1.85 + i * .25; P.append(rivet((e * .43, top - .0825, z), (0, -1, 0), IA, .005, .5, 5)); P.append(rivet((e * .49, top - .0825, z), (0, -1, 0), IA, .005, .5, 5))
    hoses = [((.30, top - .035), .013, mat('#b8b4a4', .5, 0, PAINT)), ((.265, top - .032), .010, mat('#9aa0a2', .3, .9, METAL)), ((.235, top - .032), .010, mat('#9aa0a2', .3, .9, METAL)), ((-.27, top - .040), .022, BKW), ((-.32, top - .034), .013, BK), ((-.225, top - .030), .008, mat('#7a2a1c', .5, 0, RUB)), ((.72, top - .045), .012, mat('#9aa0a2', .3, .9, METAL)), ((-.74, top - .045), .016, BKW)]
    for i, ((x, y), r, m) in enumerate(hoses): rng = np.random.default_rng(i); zz = np.linspace(-2.02, 2.55, 11); P.append(tube([(x + rng.normal(0, .0035 if r > .012 and m in (BKW, BK) else .0004), y + (rng.normal(0, .003) - (.004 if k % 2 else 0) if m in (BKW, BK) else 0), z) for k, z in enumerate(zz)], r, m, 6))
    for z in np.arange(-1.8, 2.5, .62): P += [box(.17, .010, .022, (.265, top - .050, z), IA, .002), box(.16, .010, .022, (-.275, top - .066, z), IA, .002), bolt((.33, top - .055, z), (0, -1, 0), ST, .006), bolt((-.35, top - .071, z), (0, -1, 0), ST, .006)]
    P += [prism(rnd([(-.115, -.05), (.115, -.05), (.115, .05), (-.115, .05)], .03), 3.2, I1, .004, at=(0, top - .045, -.2)), *[box(.24, .108, .025, (0, top - .045, z), I0, .004) for z in (-1.4, -.5, .4, 1.2)]]
    for z in (-.95, .85):
        for k in range(5): P.append(box(.15, .004, .010, (0, top - .096, z - .04 + k * .02), PN, .001))
    for z, on in ((-1.05, 1), (.15, 1), (1.55, 1)): P += [box(.13, .034, .22, (.60, top - .025, z), I1, .008), box(.10, .012, .18, (.60, top - .046, z), mat('#c9e4d0' , .020, 0, GLOW), .004), *[bolt((.60 + a * .055, top - .043, z + b * .10), (0, -1, 0), ST, .005) for a in (-1, 1) for b in (-1, 1)]]
    # 누빈 방음천: 천장 옆, 옆벽 뒤쪽, 뒤 칸막이
    for e in (-1, 1):
        for z0, z1 in ((-1.98, -1.10), (-.98, -.36), (-.24, .39), (.51, 1.18)): P.append(quilt(z0, z1, e, 2.40, .012 if 1 else 0) if z0 < -1.05 else ceilq(z0, z1, e, top))
    P += [ceilq(1.32, 2.36, e, top) for e in (-1, 1)]
    bk = -2.045; P += [prism(rnd([(-1.02, 1.0), (1.02, 1.0), (1.02, 2.30), (.86, 2.50), (-.86, 2.50), (-1.02, 2.30)], .06), .022, QL, .009, ax='z', at=(0, 0, bk)), *[box(.022, 1.5, .012, (x, 1.74, bk + .016), WB, .003) for x in (-.52, 0, .52)], *[rivet((x, y, bk + .013), (0, 0, 1), IA, .013, .4, 8) for x in (-.96, -.52, 0, .52, .96) for y in (1.06, 1.40, 1.74, 2.08, 2.40)]]
    # 바닥: 미끄럼 방지판과 나사, 고리 자리, 의자 레일
    zs = [-2.03, -1.35, -.45, .45, 1.35, 2.25]; xs = [-1.075, -.56, 0, .56, 1.075]
    for i in range(len(zs) - 1):
        for j in range(4):
            a, b = xs[j] + .004, xs[j + 1] - .004; u, v = zs[i] + .004, zs[i + 1] - .004; P += fine(box(b - a, .014, v - u, ((a + b) / 2, fl + .001, (u + v) / 2), FL, .003), .46)
            for q in np.arange(u + .05, v, .20): P += [rivet((a + .022, fl + .0082, q), (0, 1, 0), IA, .0075, .16, 6), rivet((b - .022, fl + .0082, q), (0, 1, 0), IA, .0075, .16, 6)]
    for x in (-.84, -.28, .28, .84):
        for z in (-1.0, .02, 1.0): P += [lathe([(.062, .008), (.062, .0115), (.052, .0118), (.044, .004), (0, .002)], IA, 20, 'y', (x, fl, z), 40), torus(.028, .0045, (x, fl + .010, z), ST, 'y', 16, 6), box(.075, .007, .014, (x, fl + .011, z), ST, .002)]
    for x in (-.56, .56): P += [box(.035, .010, 3.5, (x, fl + .009, .15), IA, .003), *[rivet((x, fl + .0142, z), (0, 1, 0), PN, .008, .05, 6) for z in np.arange(-1.5, 1.8, .10)]]
    # 문턱과 문틀, 손잡이 봉, 세로 잡이 띠
    for e in (-1, 1):
        P += [box(.115, .016, 2.10, (e * 1.115, fl + .006, .10), IA, .004), box(.028, .022, 2.10, (e * 1.150, fl + .014, .10), ST, .004), box(.028, .022, 2.10, (e * 1.095, fl + .014, .10), ST, .004), *[rivet((e * 1.123, fl + .0142, z), (0, 1, 0), ST, .009, .25, 6) for z in np.arange(-.88, 1.12, .16)], *rivets((e * 1.069, fl + .0145, -.90), (e * 1.069, fl + .0145, 1.10), (0, 1, 0), .10, ST, .005)]
        P += [tube([(e * 1.00, 2.44, -.88), (e * 1.00, 2.385, -.84), (e * 1.00, 2.385, 1.04), (e * 1.00, 2.44, 1.08)], .014, mat('#b4a23a', .55, 0, PAINT), 8, spline=16), *[box(.05, .05, .03, (e * 1.00, 2.42, z), I0, .006) for z in (-.86, 1.06, .1)]]
        for z in (1.17, -.97): P += [box(.05, 1.46, .035, (e * 1.105, 1.71, z), I1, .006), *rivets((e * 1.078, 1.03, z), (e * 1.078, 2.38, z), (-e, 0, 0), .09, IA, .0055)]
        P += [tube([(e * 1.07, 1.52, 1.225), (e * 1.02, 1.55, 1.225), (e * 1.02, 2.00, 1.225), (e * 1.07, 2.03, 1.225)], .013, mat('#b4a23a', .55, 0, PAINT), 8, spline=14)]
    # 천장의 손잡이 끈
    for x, z in ((.46, .75), (.46, .30), (-.46, -.55), (-.46, -1.0), (.46, -1.0), (.46, -.5)): P += strap(x, top - .078, z)
    # 뒤 의자 넷(앞을 본다), 앞 왼쪽 의자 둘(뒤를 본다)
    k = 0
    for x in (-.79, -.265, .265, .79): P += seat(x, -1.98, 1); c.at(f'seat{k}', x, fl + .44, -1.70); k += 1
    for x in (.79, .30): P += seat(x, 2.28, -1); c.at(f'seat{k}', x, fl + .44, 2.0); k += 1
    # 벽에 매단 것: 소화기, 구급낭, 탄약통, 이어폰과 꼬인 줄
    P += [cyl(.062, .30, (1.00, 1.42, -1.27), mat('#a01c12', .35, 0, PAINT), 'y', 20), ball(.062, (1.00, 1.57, -1.27), mat('#a01c12', .35, 0, PAINT), 20, (1, .6, 1)), cyl(.018, .05, (1.00, 1.625, -1.27), ST, 'y', 12), box(.03, .02, .11, (1.00, 1.655, -1.25), BK, .004), tube([(1.0, 1.63, -1.23), (.95, 1.60, -1.20), (.93, 1.45, -1.20)], .008, BK, 6, spline=8), *[lathe([(.0625, -.012), (.066, -.010), (.066, .010), (.0625, .012)], ST, 20, 'y', (1.0, y, -1.27), 50) for y in (1.36, 1.50)]]
    P += [prism(rnd([(-.13, -.16), (.13, -.16), (.13, .16), (-.13, .16)], .04), .12, mat('#4b5138', .9, 0, CLOTH), .03, ax='x', at=(-1.03, 1.95, -1.30)), box(.008, .07, .022, (-.966, 1.95, -1.30), mat('#d8d4c8', .8, 0, CLOTH), .002), box(.008, .022, .07, (-.966, 1.95, -1.30), mat('#d8d4c8', .8, 0, CLOTH), .002), box(.02, .34, .03, (-.970, 1.95, -1.22), WB, .004), box(.02, .34, .03, (-.970, 1.95, -1.38), WB, .004)]
    for x, z, r in ((.90, -.72, 4), (.72, -.74, -6)): P.append(rot([box(.14, .19, .28, (0, 0, 0), mat('#454a33', .6, .1, PAINT), .008), box(.148, .035, .288, (0, .085, 0), mat('#454a33', .6, .1, PAINT), .006), box(.02, .012, .13, (0, .110, 0), ST, .004), box(.06, .07, .012, (0, .04, .145), ST, .003), box(.002, .05, .16, (.071, -.01, 0), mat('#b5a64a', .7, 0, PAINT), .0004)], 'y', r)); P[-1] = mv(P[-1], x, fl + .105, z)
    P += [box(.06, .16, .12, (-1.045, 1.80, 1.55), PN, .008), *[cyl(.012, .02, (-1.012, 1.84 - .045 * i, 1.55 + .025), ST, 'x', 12) for i in range(3)], *[cyl(.008, .012, (-1.012, 1.84 - .045 * i, 1.51), mat('#c8a030', .5), 'x', 8) for i in range(3)]]
    coil = [(-.99 + .018 * math.cos(t), 1.72 - .0061 * t, 1.58 + .018 * math.sin(t)) for t in np.linspace(0, TAU * 11, 78)]; P += [tube(coil, .0042, BK, 4), ball(.035, (-1.00, 2.10, 1.53), PN, 14, (.6, 1, 1)), torus(.075, .008, (-1.00, 2.10, 1.60), PN, 'x', 18, 6, math.pi, -math.pi / 2), ball(.035, (-1.00, 2.10, 1.67), PN, 14, (.6, 1, 1))]
    c.put('cabin', P)
def frame(r, z, w, h, m): # 디귿자 살: 벽 점을 따라
    r = r[sorted({0, len(r) - 1, *range(0, len(r), 2)})] if len(r) > 24 else r
    c = np.array((0, 1.75)); T = np.gradient(r, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.column_stack((-T[:, 1], T[:, 0])); N *= np.sign(((c - r) * N).sum(1))[:, None]; sec = [(-w / 2 - .022, .0), (-w / 2 - .022, .004), (-w / 2, .005), (-w / 2 + .004, h), (w / 2 - .004, h), (w / 2, .005), (w / 2 + .022, .004), (w / 2 + .022, .0)]; V, F = [], []; k = len(sec); n = len(r)
    for i in range(n): V += [(*(r[i] + N[i] * b), z + a) for a, b in sec]
    for i in range(n - 1):
        for j in range(k - 1): a, b, d, e = i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j; F += [(a, b, d), (a, d, e)]
    for e in (0, n - 1): q = [e * k + j for j in (2, 3, 4, 5)]; F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    p = piece(V, F, m, 35); i = np.argmax(p['v'][:, 1]); s = p['n'][:, 1][p['v'][:, 1] > r[:, 1].max() - h - .002].mean() if len(p['v']) else 0; s = sum((p['n'][q][:2] @ (c - p['v'][q][:2])) for q in range(len(p['v']))); return p if s > 0 else {**p, 'n': -p['n'], 't': p['t'][:, ::-1]}
def quilt(z0, z1, e, ytop, o): # 옆벽 누빈 천(벽을 따라 살짝 부푼 판)
    r = cabring((z0 + z1) / 2, .010); r = r[r[:, 0] * e > 0]; r = r[np.argsort(r[:, 1])]; r = r[(r[:, 1] > 1.04) & (r[:, 1] < 2.45)]; f = lambda u, v: (np.interp(v, np.linspace(0, 1, len(r)), r[:, 0]) - e * .012 * math.sin(math.pi * u) ** .5, np.interp(v, np.linspace(0, 1, len(r)), r[:, 1]), z0 + (z1 - z0) * u)
    hole = lambda y, z: -1.80 < z < -1.10 and 1.60 < y < 2.46; p = grid(f, 8, 14, QL); s = p['n'][:, 0].mean() * e; p = p if s < 0 else {**p, 'n': -p['n'], 't': p['t'][:, ::-1]}; ce = p['v'][p['t']].mean(1); p['t'] = p['t'][[not hole(q[1], q[2]) for q in ce]]; return p
def ceilq(z0, z1, e, top): f = lambda u, v: (e * (.52 + .40 * v), top - .008 - .010 * (math.sin(math.pi * u) * math.sin(math.pi * v)) ** .5, z0 + (z1 - z0) * u); p = grid(f, 6, 4, QL); return p if p['n'][:, 1].mean() < 0 else {**p, 'n': -p['n'], 't': p['t'][:, ::-1]}
def ribbon(P, w, m, side, th=.0025): # 띠: 길을 따라 폭 w 의 얇은 천
    return sweep([(-w / 2, -th / 2), (w / 2, -th / 2), (w / 2, th / 2), (-w / 2, th / 2)], P, m, up=None if side is None else side, deg=30)
def strap(x, y, z): # 손잡이 끈: 들보에 볼트로 달린 고리
    q = crv([(x, y - .004, z - .012), (x, y - .085, z - .024), (x, y - .150, z - .032), (x, y - .172, z), (x, y - .150, z + .032), (x, y - .085, z + .024), (x, y - .004, z + .012)], 18); return [sweep([(-.0015, -.014), (.0015, -.014), (.0015, .014), (-.0015, .014)], q, WB, up=(1, 0, 0), deg=30), box(.045, .010, .045, (x, y - .004, z), ST, .003), bolt((x, y - .009, z), (0, -1, 0), ST, .007)]
def seat(x, z, d): # 접이식 천 의자. d=1 이면 앞(+z)을 본다. 등판은 z 에
    fl = .97; w = .235; ys = fl + .40; yb = fl + 1.18; Z = lambda q: z + d * q; tm = IA; r = .0115; P = []
    for e in (-1, 1): P += [tube([(x + e * w, ys + .01, Z(.10)), (x + e * w, ys, Z(.48))], r, tm, 6), tube([(x + e * w, fl + .012, Z(.40)), (x + e * w, ys + .003, Z(.16)), ], r, tm, 6), tube([(x + e * w, fl + .012, Z(.10)), (x + e * w, ys, Z(.40))], r, tm, 6), tube([(x + e * w, ys, Z(.09)), (x + e * w, yb, Z(.035))], r, tm, 6), rod((x + e * w, yb, Z(.035)), (x + e * w, 2.46, Z(.03)), .004, ST, 6), box(.05, .010, .06, (x + e * w, fl + .012, Z(.40)), ST, .003), box(.05, .010, .06, (x + e * w, fl + .012, Z(.10)), ST, .003), cyl(.017, .03, (x + e * w, ys - .125, Z(.262)), ST, 'x', 6)]
    P += [rod((x - w, ys, Z(.48)), (x + w, ys, Z(.48)), r, tm, 6), rod((x - w, ys + .01, Z(.10)), (x + w, ys + .01, Z(.10)), r, tm, 6), rod((x - w, yb, Z(.035)), (x + w, yb, Z(.035)), r, tm, 6), rod((x - w, fl + .02, Z(.40)), (x + w, fl + .02, Z(.40)), .009, tm, 6)]
    sag = lambda u, v: .030 * math.sin(math.pi * u) * math.sin(math.pi * v) ** .6; P += grid(lambda u, v: (x - w + 2 * w * u, ys + .012 - sag(u, v), Z(.09 + .395 * v)), 5, 5, CL, .003); P += grid(lambda u, v: (x - w + 2 * w * u, ys + .06 + (yb - ys - .055) * v, Z(.098 - .055 * v - .035 * math.sin(math.pi * u) * math.sin(math.pi * v) ** .6)), 5, 6, CL, .003)
    for v in (.33, .66): P.append(box(2 * w, .030, .003, (x, ys + .06 + (yb - ys) * v, Z(.098 - .055 * v - .028)), BKW, .001))
    # 어깨띠와 허리띠, 버클. 앉는 자리 위에 늘어져 있다
    for e in (-1, 1): P += [ribbon([(x + e * .10, yb + .02, Z(.045)), (x + e * .10, ys + .52, Z(.075)), (x + e * .085, ys + .22, Z(.105)), (x + e * .06, ys + .030, Z(.17)), (x + e * .03, ys + .012, Z(.30))], .042, BKW, (0, .2, d)), ribbon([(x + e * .225, ys + .02, Z(.12)), (x + e * .15, ys + .006, Z(.17)), (x + e * .05, ys + .004, Z(.26 + e * .03))], .042, BKW, (0, 1, 0))]
    P += [cyl(.030, .016, (x + .02, ys + .020, Z(.29)), ST, 'y', 16), box(.05, .010, .04, (x - .05, ys + .014, Z(.25)), ST, .003)]; return P
def cockpit(c):
    P = []; fl = .97
    for e in (-1, 1): # 방탄 의자(뒤에서 본다)와 조종사
        x = e * .52; z = 2.62; sh = rnd([(-.25, 1.06), (.25, 1.06), (.27, 1.30), (.27, 1.72), (.20, 1.92), (.13, 1.98), (-.13, 1.98), (-.20, 1.92), (-.27, 1.72), (-.27, 1.30)], .05); P += [prism(sh, .045, PN, .014, ax='z', at=(x, 0, z)), prism(rnd([(-.13, 1.94), (.13, 1.94), (.12, 2.14), (-.12, 2.14)], .05), .06, mat('#2a2c2a', .9, 0, LM), .02, ax='z', at=(x, 0, z + .02)), box(.36, .24, .012, (x, 1.45, z - .030), mat('#33362f', .9, 0, CLOTH), .004), box(.38, .025, .016, (x, 1.60, z - .032), WB, .003), *[bolt((x + a * .20, y, z - .024), (0, 0, -1), ST, .009) for a in (-1, 1) for y in (1.16, 1.38, 1.68)]]
        P += [prism(rnd([(2.60, 1.08), (3.12, 1.10), (3.14, 1.34), (3.05, 1.40), (2.60, 1.36)], .04), .03, PN, .008, ax='x', at=(x + .27, 0, 0)), prism(rnd([(2.60, 1.08), (3.12, 1.10), (3.14, 1.34), (3.05, 1.40), (2.60, 1.36)], .04), .03, PN, .008, ax='x', at=(x - .27, 0, 0)), box(.46, .10, .46, (x, 1.32, 2.90), mat('#3a3d34', .9, 0, CLOTH), .03), *[bar((x + a * .17, fl + .01, z + .05), (x + a * .17, 2.1, z - .04), .030, .040, ST) for a in (-1, 1)], box(.44, .04, .60, (x, fl + .02, 2.85), PN, .01)]
        P += pilot(x, z + .14)
        P += [tube([(x, fl, 3.22), (x, 1.22, 3.24), (x - .02, 1.42, 3.16), (x, 1.56, 3.15)], .016, BK, 8, spline=14), ball(.030, (x, 1.58, 3.15), BK, 12, (.8, 1.6, .9)), rod((x - e * -.30, fl + .10, 2.80), (x - e * -.30, 1.32, 3.06), .016, BK), cyl(.024, .13, (x - e * -.30, 1.34, 3.08), BK, 'z', 12)]
    # 가운데 콘솔과 계기판, 천장 콘솔
    P += [box(.30, .40, .95, (0, fl + .20, 2.98), PN, .02), box(.28, .012, .90, (0, fl + .405, 2.98), mat('#121314', .5, .1, PAINT), .004)]; rng = np.random.default_rng(3)
    for i in range(6):
        for j in range(3):
            if (i + j) % 3 == 0: P += [box(.066, .006, .022, (-.092 + j * .092, fl + .413, 2.62 + i * .145), mat('#58e08a' if (i * j) % 2 else '#b06a24', .016, 0, GLOW), .002)]
            else: P += [*[rivet((-.115 + j * .092 + a * .024, fl + .410, 2.60 + i * .145 + b * .03), (0, 1, 0), BK if (a + b) % 2 else ST, .009, 1.8, 5) for a in range(3) for b in range(2)]]
    hood = [(3.30, 1.78), (3.42, 1.83), (3.80, 1.80), (3.84, 1.70), (3.62, 1.68), (3.40, 1.70)]; P += [prism(rnd(hood, .03), 1.62, mat('#17181a', .95, 0, LM), .02, ax='x'), xf(box(1.56, .54, .05, m=PN, r=.01), np.array(Matrix.Translation((0, 1.46, 3.50)) @ Matrix.Rotation(-.12, 4, 'X')))]
    pm = np.array(Matrix.Translation((0, 1.46, 3.50)) @ Matrix.Rotation(-.12, 4, 'X')); g = lambda q: P.append(xf(q, pm)); zf = -.028
    for x, k in ((-.62, 0), (-.40, 1), (.40, 1), (.62, 0)): # 화면 넷: 자세계와 지도. 글자는 없다
        g(box(.200, .235, .018, (x, .10, zf), BK, .005)); w, h = .162, .182; b = zf - .0105
        if k == 0: g(quad(w, h / 2, (x, .10 + h / 4, b), mat('#2a78c0', .055, 0, GLOW))); g(quad(w, h / 2, (x, .10 - h / 4, b), mat('#6a4420', .045, 0, GLOW))); [g(quad(.02 + .03 * (i % 2), .0022, (x, .10 + (i - 3) * .020, b - .001), mat('#e8f4e8', .11, 0, GLOW))) for i in range(7)]; g(quad(.07, .004, (x, .10, b - .002), mat('#ffe060', .15, 0, GLOW)))
        else: g(quad(w, h, (x, .10, b), mat('#0a2a18', .035, 0, GLOW))); [g(torus(rr, .0011, (x, .085, b - .001), mat('#40ff90', .10, 0, GLOW), 'z', 16, 3)) for rr in (.022, .044, .066)]; [g(quad(.0018, .06, (x + dx, .085 + dy, b - .001), mat('#40ff90', .09, 0, GLOW))) for dx, dy in ((0, .02), (.03, -.01), (-.045, .01))]
        for i in range(5): g(box(.014, .008, .006, (x - .072 + i * .036, -.004, zf - .010), mat('#3a3d40', .6, 0, RUB), .002)); g(box(.014, .008, .006, (x - .072 + i * .036, .204, zf - .010), mat('#3a3d40', .6, 0, RUB), .002))
    for x in (-.14, 0, .14):
        for y in (.16, .03): g(cyl(.050, .014, (x, y, zf), BK, 'z', 14)); g(cyl(.042, .002, (x, y, zf - .008), mat('#0d1512', .02, 0, GLOW), 'z', 14, b=0)); a = (x * 13 + y * 7); g(bar((x, y, zf - .010), (x + .034 * math.cos(a), y + .034 * math.sin(a), zf - .010), .003, .001, mat('#f4f0e0', .12, 0, GLOW), .0002)); [g(quad(.0025, .0025, (x + .037 * math.cos(t), y + .037 * math.sin(t), zf - .0095), mat('#d8f0d8', .10, 0, GLOW))) for t in np.linspace(.6, TAU - .2, 10)]
    for i in range(12): x = -.33 + i * .06; g(box(.034, .016, .006, (x, .232, zf), mat(['#30241a', '#e0901c', '#1c3020', '#30e070'][i * 7 % 4], .06, 0, GLOW), .002)); g(cyl(.010, .022, (x, -.10, zf), BK, 'z', 10)); g(cyl(.008, .020, (x, -.16, zf), ST, 'z', 8))
    P += [box(.44, .11, .62, (0, 2.40, 2.92), PN, .02)]
    for i in range(5):
        for j in range(6): P.append(rivet((-.17 + j * .068, 2.345, 2.70 + i * .11), (0, -1, 0), ST if (i + j) % 4 else mat('#c02818', .5, 0, RUB), .007, 3, 5)); 
        P.append(box(.38, .003, .012, (0, 2.343, 2.74 + i * .11), mat('#6ce09a', .007, 0, GLOW), .0005))
    c.put('cabin', P)
def pilot(x, z): # 앉은 조종사: 뒤에서 보이는 것은 헬멧, 어깨, 팔
    S = mat('#5b5f48', .92, 0, CLOTH); H = mat('#565a4a', .45, 0, PAINT); V_ = mat('#3c4030', .92, 0, CLOTH); P = []; y = 1.40
    P += [mv(xf(lathe([(0, 0), (.15, .02), (.165, .12), (.155, .28), (.175, .42), (.15, .50), (.075, .555), (.055, .58), (.055, .66)], V_, 14, 'y', deg=70), np.diag((1.18, 1, .78, 1))), x, y, z)]
    for e in (-1, 1): P += [tube([(x + e * .165, y + .455, z), (x + e * .235, y + .40, z + .03), (x + e * .265, y + .22, z + .10), (x + e * .25, y + .12, z + .20)], .055, S, 8, spline=8), tube([(x + e * .25, y + .13, z + .19), (x + e * .20, y + .14, z + .32), (x + e * .10, y + .17, z + .42)], .043, S, 8, spline=6), ball(.045, (x + e * .09, y + .175, z + .44), mat('#3a3c34', .9, 0, CLOTH), 10), ball(.075, (x + e * .165, y + .44, z), S, 12, (1.1, .9, 1))]
    hy = y + .755; P += [ball(.137, (x, hy, z + .03), H, 18, (.95, 1.0, 1.10), 0, math.pi), lathe([(.112, -.10), (.128, -.085), (.132, -.06)], BK, 16, 'y', (x, hy, z + .02), 60), *[ball(.052, (x + e * .118, hy - .035, z + .025), H, 10, (.55, 1.1, 1)) for e in (-1, 1)], tube([(x + .125, hy - .06, z + .05), (x + .115, hy - .11, z + .13), (x + .04, hy - .115, z + .175)], .0045, BK, 6, spline=8), ball(.014, (x + .03, hy - .115, z + .178), BK, 8), ball(.128, (x, hy + .012, z + .052), mat('#0c0d0e', .12, .2, PAINT), 14, (.92, .72, 1.06)), box(.05, .045, .07, (x, hy + .125, z + .06), BK, .012)]
    return P
def build():
    c = Craft(); hull(c); outside(c); cabin(c); cockpit(c); rotor(c); blade(c); trotor(c)
    c.at('rotor', 0, 3.98, .05); c.at('tail', -.36, 4.30, -9.86); c.at('doorR', -1.15, 1.7, .10); c.at('doorL', 1.15, 1.7, .10); c.at('gunR', -.90, .97 + .483, .10); c.at('gunL', .90, .97 + .483, .10); c.at('seatGunner', -.12, 1.98, .10); c.at('seatDriver', .52, 1.44, 2.76); c.at('seatPilot', -.52, 1.44, 2.76); c.at('cam', .35, 2.12, -.55); c.at('lamp', .60, 2.45, .15); return c
if __name__ == '__main__':
    import time; t = time.time(); c = build(); print({k: v for k, v in c.tris().items()}, sum(c.tris().values()), round(time.time() - t), '초', flush=True); a = ['hull', 'cabin', 'glass_'] ; R = int(os.environ.get('R', 48)); c.light({'hull': ['hull', 'cabin'], 'cabin': ['hull', 'cabin'], 'glass': ['glass'], 'chinglass': ['chinglass']}, dict(rotor='rotor', tail='tail'), rays=R, L=dict(hull=.62, cabin=2.4, glass=9, chinglass=9, blade=2, rotor=.4, tail=.6)); print(round(time.time() - t), '초'); c.lod(dict(hull=.24, cabin=.16, rotor=.25)); c.save(sys.argv[1])
