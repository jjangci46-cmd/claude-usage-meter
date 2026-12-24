"""사막 마을. 80 x 80m: 남문, 가운데 시장 광장, 흙집과 회벽 집, 좁은 골목, 안뜰, 옥상 셋. python village.py props.blend 출력.blend
벽은 네모 조각 대신 촘촘한 판(patch)으로 만든다: 모서리가 둥글고, 면이 울퉁불퉁하고, 창과 문 둘레가 닳아 있다. 판 하나가 빛 지도의 한 자리를 쓴다"""
import bpy, sys, os, json, numpy as np; from math import sin, cos, pi, radians, hypot; from mathutils import Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import stage as S; from stage import quad, box, beam, tube
NEW = ['sand', 'adobe', 'stucco', 'limew', 'ochre', 'clay', 'mudroof', 'flag', 'timber', 'doorb', 'doorg', 'reed', 'cloth', 'clothr', 'clothb', 'rug', 'fstone', 'tankb', 'bark', 'mud']; S.MATS += [m for m in NEW if m not in S.MATS]
X0, X1, Y0, Y1 = -40., 40., 0., 80.; PT, ZONES, PUT = [], [['out', X0, X1, Y0, Y1, 40, .5, 38.6]], []; RS = np.random.RandomState(5)
# ── 부드러운 잡음
def h2(i, j, s): v = np.sin(i * 127.1 + j * 311.7 + s * 74.7) * 43758.5453; return v - np.floor(v)
def vn(x, y, s=0): x, y = np.asarray(x, float), np.asarray(y, float); i, j = np.floor(x), np.floor(y); f, g = x - i, y - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g); return (h2(i, j, s) * (1 - f) + h2(i + 1, j, s) * f) * (1 - g) + (h2(i, j + 1, s) * (1 - f) + h2(i + 1, j + 1, s) * f) * g
def fb(x, y, s=0): return (vn(x, y, s) * .55 + vn(np.asarray(x) * 2.1 + 7, np.asarray(y) * 2.1 + 3, s) * .3 + vn(np.asarray(x) * 4.3 + 1, np.asarray(y) * 4.3 + 9, s) * .15) * 2 - 1
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def patch(m, G, mask=None, den=1., keep=None):
    """점 격자 G[행][열] 로 된 판. mask[행][열] 이 참인 칸은 뚫는다"""
    G = np.array(G, float); PT.append([m, G, mask, den]); return G
def turn(i0, q0, l0, p0, cx, cy, r):
    """(cx, cy) 를 가운데로 r 도 돌린다"""
    if not r: return
    c, s = cos(radians(r)), sin(radians(r)); T = lambda p: np.stack([(p[..., 0] - cx) * c - (p[..., 1] - cy) * s + cx, (p[..., 0] - cx) * s + (p[..., 1] - cy) * c + cy, p[..., 2]], -1)
    for k in range(i0, len(PT)): PT[k][1] = T(PT[k][1])
    for k in range(q0, len(S.Q)): m, P, d, uv = S.Q[k]; S.Q[k] = (m, [T(p) for p in P], d, uv)
    for k in range(l0, len(S.LIGHTS)):
        n, v = S.LIGHTS[k]; S.LIGHTS[k] = (n, [T(np.array(p, float)).tolist() for p in v] if n == 'port' else T(np.array(v[:3], float)).tolist() + list(v[3:]))
    for k in range(p0, len(PUT)): n, x, y, z, a, sc = PUT[k]; q = T(np.array([x, y, z], float)); PUT[k] = (n, *q, a + r, sc)
def P(n, x, y, z=0., r=0., s=1.): PUT.append((n, x, y, z, r, s))


class Loop:
    """네모 둘레를 도는 벽면. inner 면 방 안쪽을 본다. holes: {번호: (변, a0, a1, z0, z1, 아치)}"""
    def __init__(L, x0, x1, y0, y1, r, holes, inner=False, step=1.25, seed=0):
        L.b = (x0, x1, y0, y1); L.inner = inner; L.holes = holes; L.seed = seed; C = []; w, l = x1 - x0, y1 - y0; L.h = {}
        E = dict(S=(x0, y0, 1, 0, w, 0, -1), E=(x1, y0, 0, 1, l, 1, 0), N=(x1, y1, -1, 0, w, 0, 1), W=(x0, y1, 0, -1, l, -1, 0)); s = 0.
        for k in 'SENW':
            ox, oy, dx, dy, n, nx, ny = E[k]; T = {r: None, n - r: None}
            for i, (sd, a0, a1, z0, z1, ar) in holes.items():
                if sd != k: continue
                t0, t1 = sorted((((a - ox) * dx if dx else (a - oy) * dy) for a in (a0, a1))); N = (8 if t1 - t0 < 2.2 else 16) if ar else 1
                for u, q in [(t0 - .06, None), (t1 + .06, None)] + [(t0 + (t1 - t0) * j / N, (i, j / N)) for j in range(N + 1)]: T[round(u, 5)] = q
            ts = sorted(T); out = []
            for a, b in zip(ts[:-1], ts[1:]):
                hole = T[a] is not None and T[b] is not None and T[a][0] == T[b][0]; n_ = 1 if hole else max(1, int(np.ceil((b - a) / step))); out += [(a + (b - a) * j / n_, T[a] if j == 0 else None) for j in range(n_)]
            out.append((ts[-1], T[ts[-1]]))
            for t, q in out: C.append([ox + dx * t, oy + dy * t, nx, ny, s + t, q, k, (ox + dx * t) if dx else (oy + dy * t)])
            cx, cy = ox + dx * (n - r) - nx * r, oy + dy * (n - r) - ny * r; s += n                       # 모서리는 네 토막으로 둥글린다
            for j in (1, 2, 3): a = pi / 2 * j / 4; u, v = nx * cos(a) + dx * sin(a), ny * cos(a) + dy * sin(a); C.append([cx + u * r, cy + v * r, u, v, s - r + r * a - (0 if j else 0), None, k + 'c', None])
        q = list(C[0]); q[4] = s; C.append(q); L.C = C[::-1] if inner else C; L.len = s
        for i, c in enumerate(L.C):
            if c[5]: L.h.setdefault(c[5][0], []).append(i)
        for k in L.h: L.h[k].sort(key=lambda i: L.C[i][5][1]) if False else None
    def at(L, c, z, off):
        """벽면의 한 점. off 만큼 밖으로"""
        e = -1 if L.inner else 1; return np.array([c[0] + c[2] * off * e, c[1] + c[3] * off * e, z])
    def near(L, c, z):
        """가장 가까운 구멍까지의 거리(면 위에서)"""
        d = 9.
        for i, (sd, a0, a1, z0, z1, ar) in L.holes.items():
            if c[7] is None or c[6] != sd: continue
            u = max(min(a0, a1) - c[7], c[7] - max(a0, a1), 0); v = max(z0 - z, z - z1 - ar, 0); d = min(d, hypot(u, v))
        return d


def zrows(holes, z0, z1, step=1.25):
    """높이 줄. 구멍의 위아래 모서리를 지난다"""
    T = {z0, z1, .35}
    for sd, a0, a1, a, b, ar in holes: T |= {v for v in ((a - .06, a) if a > .01 else ()) + ((b, b + ar + .07) if ar else (b, b + .06)) if z0 < v < z1}
    T = sorted(T); T = [t for i, t in enumerate(T) if i == 0 or t - T[i - 1] > .012]; o = []
    for a, b in zip(T[:-1], T[1:]): n = max(1, int(np.ceil((b - a) / step))); o += [a + (b - a) * j / n for j in range(n)]
    return o + [T[-1]]


def face(m, L, Z, off, zt=None, cope=None, den=1., grow=None):
    """Loop 둘레와 높이 줄로 판을 만든다. off(열, 높이) = 밖으로 나온 정도, zt(열) = 꼭대기, cope = [(꼭대기에서 아래로, 안으로)...]"""
    G = []; M = []; nz = len(Z); x0, x1, y0, y1 = L.b
    for z in Z:
        row = []
        for c in L.C:
            zz = z; o = 0.
            if c[5]:
                i, u = c[5]; sd, a0, a1, h0, h1, ar = L.holes[i]; a_ = h1 + ar * (1 - (2 * u - 1) ** 2) ** .5 if ar else h1
                if abs(z - h1) < 1e-6: zz = a_
                elif z > h1 and ar: zz = max(z, a_ + .012 + (z - h1) * .02)
                if (h0 > .01 and abs(z - h0) < 1e-6) or abs(z - h1) < 1e-6 or (u in (0., 1.) and (h0 < .1 or h0 - 1e-6 <= z) and z <= h1 + 1e-6): o = -.045  # 닳아서 둥근 모서리
            t = zt(c) if zt else 1e9; row.append(L.at(c, min(zz, t - .07), off(c, z) + o))
        G.append(row)
    for a, b in zip(Z[:-1], Z[1:]):
        r = []
        for c, d in zip(L.C[:-1], L.C[1:]): i = c[5] and d[5] and c[5][0] == d[5][0] and c[5][0]; r.append(bool(i is not None and i is not False and L.holes[i][3] - 1e-6 <= (a + b) / 2 <= L.holes[i][4] + 1e-6 and c[5] and d[5]))
        M.append(r)
    for dz, d in cope or []:
        row = []
        for c in L.C: t = zt(c); q = L.at(c, (t - dz) if dz < 9 else (dz - 10), off(c, t)); k = min(1, d / .1); q[0] = np.clip(q[0], x0 + d, x1 - d) if d else q[0]; q[1] = np.clip(q[1], y0 + d, y1 - d) if d else q[1]; row.append(q)
        G.append(row); M.append([False] * (len(L.C) - 1))
    patch(m, G, np.array(M), den); return np.array(G)


def jamb(m, A, B, i, oa, ob, Za, Zb, door):
    """벽 두께가 보이는 문틀, 창틀 면"""
    sd, a0, a1, z0, z1, ar = A.holes[i]; Z = [z for z in Za if z0 - (.2 if z0 < .1 else 1e-6) <= z <= z1 + 1e-6]; Ca = sorted([A.C[k] for k in A.h[i]], key=lambda c: c[7]); Cb = sorted([B.C[k] for k in B.h[i]], key=lambda c: c[7]); zz = lambda c, z: z + ar * (1 - (2 * c[5][1] - 1) ** 2) ** .5 if ar and abs(z - z1) < 1e-6 else z
    cen = np.array([(Ca[0][0] + Cb[-1][0]) / 2, (Ca[0][1] + Cb[-1][1]) / 2, (z0 + z1) / 2])
    def strip(La, Lb):
        G = np.array([La, [(p + q) / 2 for p, q in zip(La, Lb)], Lb]); n = np.cross(G[0][1] - G[0][0], G[2][0] - G[0][0])
        patch(m, G if n @ (cen - G.reshape(-1, 3).mean(0)) > 0 else G[:, ::-1], None, .8)
    for e in (0, -1): strip([A.at(Ca[e], z, oa(Ca[e], z) - .045) for z in Z], [B.at(Cb[e], z, ob(Cb[e], z) - .045) for z in Z])
    strip([A.at(c, zz(c, z1), oa(c, z1) - .045) for c in Ca], [B.at(c, zz(c, z1), ob(c, z1) - .045) for c in Cb])
    if z0 > .01: strip([A.at(c, z0, oa(c, z0) - .045) for c in Ca], [B.at(c, z0, ob(c, z0) - .045) for c in Cb])


def sheet(m, x0, x1, y0, y1, z, cell=1.4, amp=.0, den=1., down=False, seed=0, f=None):
    """바닥, 천장, 지붕"""
    nx, ny = max(1, int(np.ceil((x1 - x0) / cell))), max(1, int(np.ceil((y1 - y0) / cell))); X, Y = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1)); Z = z + (fb(X * .5, Y * .5, seed) * amp if amp else 0 * X); Z = Z + f(X, Y) if f else Z; G = np.stack([X, Y, Z], -1); patch(m, G[::-1] if down else G, None, den)
def pole(m, a, b, r, seg=8, den=.4, cap=True):
    """양 끝이 막힌 둥근 나무"""
    tube(m, [a, b], r, seg, den)
    if not cap: return
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); s = np.cross(d, (0, 0, 1)); s = s / np.linalg.norm(s) if np.linalg.norm(s) > 1e-6 else np.array([1., 0, 0]); u = np.cross(s, d); R = [r * (cos(t) * s + sin(t) * u) for t in [2 * pi * i / seg for i in range(seg)]]
    for c, e in ((a, 1), (b, -1)):
        for i in range(seg): p, q = c + R[i], c + R[(i + 1) % seg]; quad(m, *((p, q, c, c) if e > 0 else (q, p, c, c)), den=.3)


def leaf(m, x, y, a, w, h, z=.05, t=.035):
    """판자 문짝. (x, y) 돌쩌귀에서 a 도 쪽으로 열려 있다"""
    i0 = len(S.Q); n = max(2, round(w / .16))
    for k in range(n): box(m, w * k / n + .003, w * (k + 1) / n - .003, -t / 2, t / 2, z, z + h - .01 * ((k * 7) % 3), .6)
    for zz in (z + .22, z + h * .5, z + h - .34): box(m, .02, w - .02, t / 2, t / 2 + .022, zz, zz + .11, .5); box('steel', .0, w * .7, -t / 2 - .006, -t / 2, zz + .03, zz + .075, .4)
    c, s = cos(radians(a)), sin(radians(a))
    for k in range(i0, len(S.Q)): q, V, d, uv = S.Q[k]; S.Q[k] = (q, [np.array([p[0] * c - p[1] * s + x, p[0] * s + p[1] * c + y, p[2]]) for p in V], d, uv)


SIDE = dict(S=(0, -1), N=(0, 1), E=(1, 0), W=(-1, 0)); OPP = dict(S='N', N='S', E='W', W='E')
uu = lambda c: c[0] + c[1]                                                                      # 벽을 따라 이어지는 값. 한 바퀴 돌아도 맞물린다
def house(name, R, h=3.1, mat='stucco', imat='clay', rooms=(), ops=(), rot=0., ph=.55, floor='mud', seed=1, vigas=None, plinth=None, gaps=(), batter=.09, ceil=2.72, rough=.035, zone=None, doorm='doorb', lift=0., horn=0.):
    """집 한 채. R = (x0, x1, y0, y1). ops: (방|'o', 변, a0, a1, z0, z1, 아치, 맞은편 방, 꾸밈). 방이 없으면 속이 찬 건물"""
    i0, q0, l0, p0 = len(PT), len(S.Q), len(S.LIGHTS), len(PUT); x0, x1, y0, y1 = R; H = {k: o for k, o in enumerate(ops)}; oh = {k: (o[1], *o[2:7]) for k, o in H.items() if o[0] == 'o'}; A = Loop(*R, .16, oh, seed=seed); AZ = zrows([(o[1], *o[2:7]) for o in ops if o[0] == 'o'], -.12, h + .02)
    def off(c, z): k = float(ss(0, .3, A.near(c, z))); return batter * max(0, 1 - z / h) ** 1.3 + rough * float(fb(uu(c) * .55, z * .7, seed)) * k + .05 * max(0, 1 - z / .5) ** 2 * (.5 + float(vn(uu(c) * .8, 0, seed))) * k
    def zt(c):
        t = h + ph + .05 * float(fb(uu(c) * .35, 3.3, seed + 5))
        if horn: u = min(abs(c[0] - x0) + abs(c[1] - y0), abs(c[0] - x1) + abs(c[1] - y0), abs(c[0] - x0) + abs(c[1] - y1), abs(c[0] - x1) + abs(c[1] - y1)); t += horn * (1 - float(ss(.55, .95, u)))       # 모서리마다 솟은 뿔
        for sd, a, b in gaps:
            if c[7] is not None and c[6] == sd and a - .01 <= c[7] <= b + .01: t = h + .09
        return t
    pt = .30
    if gaps:                                                                                       # 옥상으로 드나드는 틈: 둘레에 세로 줄을 넣는다
        for sd, a, b in gaps:
            for v in (a - .10, a, b, b + .10):
                k = next(i for i, c in enumerate(A.C) if c[6] == sd and c[7] is not None and i + 1 < len(A.C) and A.C[i + 1][7] is not None and A.C[i + 1][6] == sd and min(c[7], A.C[i + 1][7]) - 1e-9 <= v <= max(c[7], A.C[i + 1][7]) + 1e-9); c, d = A.C[k], A.C[k + 1]; t = (v - c[7]) / ((d[7] - c[7]) or 1); A.C.insert(k + 1, [c[0] + (d[0] - c[0]) * t, c[1] + (d[1] - c[1]) * t, c[2], c[3], c[4] + (d[4] - c[4]) * t, None, sd, v])
        A.h = {}; [A.h.setdefault(c[5][0], []).append(i) for i, c in enumerate(A.C) if c[5]]
    face(mat, A, AZ + [h + ph * .55], off, zt, [(.055, .0), (.012, .035), (0., .10), (0., pt - .10), (.012, pt - .035), (.055, pt), (10 + h - .05, pt)]); sheet('mudroof', x0 + pt - .08, x1 - pt + .08, y0 + pt - .08, y1 - pt + .08, h, 1.6, .03, .55, seed=seed)
    RL = []
    for k, r in enumerate(rooms):
        rh = {i: ((o[1], *o[2:7]) if o[0] == k else (OPP[o[1]] if o[0] != 'o' else o[1], *o[2:7])) for i, o in H.items() if o[0] == k or o[7] == k}; B = Loop(*r, .05, rh, True, 1.6, seed + k + 1); BZ = zrows([v for v in rh.values()], -.02, ceil, 1.6)
        ob = lambda c, z, B=B, k=k: -.0 + .014 * float(fb(uu(c) * .7, z * .8, seed + k + 9)) * float(ss(0, .3, B.near(c, z))) + .03 * max(0, 1 - z / .25) ** 2; face(imat if isinstance(imat, str) else imat[k], B, BZ, ob, den=.95); RL.append((B, BZ, ob)); sheet(floor if isinstance(floor, str) else floor[k], r[0] - .22, r[1] + .22, r[2] - .22, r[3] + .22, .035, 1.5, .008, .95, seed=seed + k); sheet('reed', r[0] - .1, r[1] + .1, r[2] - .1, r[3] + .1, ceil - .02, 3., .0, .7, True); w, l = r[1] - r[0], r[3] - r[2]; n = int(max(w, l) / .62)
        for i in range(n):                                                                         # 천장의 통나무 들보
            v = (i + .5) / n + RS.uniform(-.012, .012); q = RS.uniform(.055, .075); a, b = ((r[0] - .1, r[2] + l * v), (r[1] + .1, r[2] + l * v)) if w <= l else ((r[0] + w * v, r[2] - .1), (r[0] + w * v, r[3] + .1)); tube('timber', [(*a, ceil - .09), (*b, ceil - .09 + RS.uniform(-.02, .02))], q, 6, .5)
        S.LIGHTS.append(('room', [float((r[0] + r[1]) / 2), float((r[2] + r[3]) / 2), 1.95, float((r[1] - r[0]) * (r[3] - r[2]))]))
        if zone is not False and k == (zone or 0): ZONES.append([name, x0 + .4, x1 - .4, y0 + .4, y1 - .4, h, (r[0] + r[1]) / 2, (r[2] + r[3]) / 2])
    for i, o in H.items():
        a0, a1, z0, z1, ar, tgt = o[2:8]; dec = o[8] if len(o) > 8 else ''; LA = (A, AZ, off) if o[0] == 'o' else RL[o[0]]; LB = RL[tgt]; jamb(mat if o[0] == 'o' and not isinstance(mat, list) else 'clay', LA[0], LB[0], i, LA[2], LB[2], LA[1], LB[1], z0 < .1)
        nx, ny = SIDE[o[1]]; ca = min(LA[0].holes[i][1:3]), max(LA[0].holes[i][1:3]); bw = LA[0].b; wp = dict(S=bw[2], N=bw[3], W=bw[0], E=bw[1])[o[1]]; bi = LB[0].b; wi = dict(S=bi[2], N=bi[3], W=bi[0], E=bi[1])[LB[0].holes[i][0]]; at = lambda a, d: (a, d) if ny else (d, a); out = 1 if (nx + ny) > 0 else -1; dpt = abs(wp - wi)
        if not ar: pa, pb = at(ca[0] - .22, wp + out * -.05), at(ca[1] + .22, wp + out * -.05); beam('timber', (*pa, z1 + .06), (*pb, z1 + .06), .17, .15, .7); pa, pb = at(ca[0] - .18, wi + out * .03), at(ca[1] + .18, wi + out * .03); beam('timber', (*pa, z1 + .05), (*pb, z1 + .05), .12, .13, .6)
        if z0 > .1:
            mid = wp - out * dpt * .45
            if 'b' in dec:                                                                         # 쇠창살
                n = max(3, round((ca[1] - ca[0]) / .17))
                for j in range(1, n): v = ca[0] + (ca[1] - ca[0]) * j / n; beam('steel', (*at(v, mid), z0), (*at(v, mid), z1), .016, .016, .3, up=(ny, nx, 0))
                for zz in (z0 + (z1 - z0) * .33, z0 + (z1 - z0) * .67): beam('steel', (*at(ca[0], mid), zz), (*at(ca[1], mid), zz), .03, .012, .3)
            if 's' in dec:                                                                         # 바깥으로 젖힌 덧문
                w = (ca[1] - ca[0]) / 2; base = dict(S=0, N=180, E=90, W=270)[o[1]]
                for e in (-1, 1): p_ = at(ca[0] - .02 if (e < 0) == (o[1] in 'SE') else ca[1] + .02, wp + out * .06); a = base + (180 + 14 if e < 0 else -14) + RS.uniform(-9, 9); leaf(doorm, *p_, a, w, z1 - z0 - .02, z0 + .01, .03)
            for z_ in (z0 - .04,): pa, pb = at(ca[0] - .1, wp + out * .02), at(ca[1] + .1, wp + out * .02); beam('timber', (*pa, z_), (*pb, z_), .13, .05, .6)
        elif 'd' in dec:                                                                           # 열린 문짝
            w = ca[1] - ca[0] - .06; base = dict(S=90, N=270, E=180, W=0)[o[1]]; e = 1 if 'l' in dec else -1; p_ = at(ca[0] + .03 if e < 0 else ca[1] - .03, wi - out * .02); inn = np.array([-nx, -ny]); al = np.array(at(1, 0)) * (1 if e < 0 else -1); a = np.degrees(np.arctan2(*(inn * .96 - al * (.28 + RS.uniform(-.15, .3)))[::-1])); leaf(doorm, *p_, a, w, z1 - .08)
        if o[0] == 'o': z_ = z1 + ar; q = [(*at(ca[0], wi), z0 + .02), (*at(ca[1], wi), z0 + .02), (*at(ca[1], wi), z_), (*at(ca[0], wi), z_)]; S.LIGHTS.append(('port', [list(map(float, v)) for v in q] + [[float(v) for v in (*at((ca[0] + ca[1]) / 2, wi - out * 1.5), 1.4)]]))
    # 벽 밖으로 나온 들보 끝, 물받이
    v = vigas if vigas is not None else ('EW' if y1 - y0 > x1 - x0 else 'NS')
    for sd in v:
        nx, ny = SIDE[sd]; a, b = (x0, x1) if ny else (y0, y1); n = int((b - a - .8) / .95); e = dict(S=y0, N=y1, W=x0, E=x1)[sd]
        for i in range(n + 1):
            u = a + .4 + (b - a - .8) * i / n + RS.uniform(-.06, .06); l = RS.uniform(.20, .42); z = h - .22 + RS.uniform(-.02, .02)
            if RS.rand() < .08: continue
            p, q = ((u, e - ny * .1), (u, e + ny * l)) if ny else ((e - nx * .1, u), (e + nx * l, u)); pole('timber', (*p, z), (*q, z - .01), RS.uniform(.055, .075), 6, .5)
    if lift:
        for k in range(i0, len(PT)): PT[k][1] = PT[k][1] + [0, 0, lift]
        for k in range(q0, len(S.Q)): m, V_, d, uv = S.Q[k]; S.Q[k] = (m, [p + [0, 0, lift] for p in V_], d, uv)
    turn(i0, q0, l0, p0, (x0 + x1) / 2, (y0 + y1) / 2, rot)


def freewall(x0, y0, x1, y1, h=2.4, t=.42, mat='adobe', ops=(), ruin=0., seed=3, prof=None, rough=.04, den=1.):
    """홀로 선 흙담. ruin 이 크면 윗부분이 무너져 있다. prof(거리) = 높이"""
    i0, q0, l0, p0 = len(PT), len(S.Q), len(S.LIGHTS), len(PUT); n = hypot(x1 - x0, y1 - y0); a = np.degrees(np.arctan2(y1 - y0, x1 - x0)); H = {}
    for k, (a0, a1, z0, z1, ar) in enumerate(ops): H[2 * k] = ('S', a0, a1, z0, z1, ar); H[2 * k + 1] = ('N', a0, a1, z0, z1, ar)
    L = Loop(0, n, -t / 2, t / 2, .12, H, step=.95, seed=seed); Z = zrows(list(H.values()), -.12, h * .92, 1.)
    def zt(c): u = c[7] if c[6] in 'SN' and c[7] is not None else (0 if 'W' in c[6] or 'N' in c[6] and c[0] < n / 2 else n); u = float(np.clip(c[0], 0, n)); v = prof(u) if prof else h; return max(.28, v - ruin * h * float(ss(.45, .75, vn(u * .42, 1.7, seed))) - (.10 + ruin * .22) * float(vn(u * 1.9, 5.1, seed)))
    off = lambda c, z: .07 * max(0, 1 - z / h) + rough * float(fb(uu(c) * .6, z * .8, seed)) * float(ss(0, .25, L.near(c, z))) + .06 * max(0, 1 - z / .4) ** 2 * float(vn(uu(c), 0, seed)); face(mat, L, Z, off, zt, [(.06, 0.), (.02, .05), (0., t * .32), (.0, t * .5)], den)
    for k in range(len(ops)):
        sd, a0, a1, z0, z1, ar = H[2 * k]; Ca = sorted([L.C[j] for j in L.h[2 * k]], key=lambda c: c[7]); Cb = sorted([L.C[j] for j in L.h[2 * k + 1]], key=lambda c: c[7]); zz = lambda c, z: z + ar * (1 - (2 * c[5][1] - 1) ** 2) ** .5 if ar and abs(z - z1) < 1e-6 else z; cen = np.array([(a0 + a1) / 2, 0, (z0 + z1) / 2]); ZZ = [z for z in Z if z0 - (.2 if z0 < .1 else 1e-6) <= z <= z1 + 1e-6]
        def strip(La, Lb):
            G = np.array([La, Lb]); m_ = np.cross(G[0][1] - G[0][0], G[1][0] - G[0][0]); patch(mat, G if m_ @ (cen - G.reshape(-1, 3).mean(0)) > 0 else G[:, ::-1], None, .8)
        for e in (0, -1): strip([L.at(Ca[e], z, off(Ca[e], z) - .045) for z in ZZ], [L.at(Cb[e], z, off(Cb[e], z) - .045) for z in ZZ])
        strip([L.at(c, zz(c, z1), off(c, z1) - .045) for c in Ca], [L.at(c, zz(c, z1), off(c, z1) - .045) for c in Cb]); z0 > .1 and strip([L.at(c, z0, off(c, z0) - .045) for c in Ca], [L.at(c, z0, off(c, z0) - .045) for c in Cb])
        not ar and beam('timber', (a0 - .2, 0, z1 + .035), (a1 + .2, 0, z1 + .035), t * .9, .12, .6)
    c, s = cos(radians(a)), sin(radians(a)); T = lambda p: np.stack([p[..., 0] * c - p[..., 1] * s + x0, p[..., 0] * s + p[..., 1] * c + y0, p[..., 2]], -1)
    for k in range(i0, len(PT)): PT[k][1] = T(PT[k][1])
    for k in range(q0, len(S.Q)): m, V, d, uv = S.Q[k]; S.Q[k] = (m, [T(p) for p in V], d, uv)


def stairs(x, y, dx, dy, w, top, mat='adobe', run=.29):
    """바깥 계단: (x, y) 에서 (dx, dy) 쪽으로 오른다. 벽 쪽은 왼쪽 w 폭. 끝에 참"""
    n = int(np.ceil(top / .205)); r = top / n; sx, sy = -dy, dx
    for i in range(n):
        L = run if i < n - 1 else 1.5; a = np.array([x + dx * run * i, y + dy * run * i]); b = a + [dx * L, dy * L]; c = np.array([sx * w, sy * w]); z = r * (i + 1); e = .03; V = lambda p, z: (*p, z); f = a + [dx * e, dy * e]
        q = lambda m, *p, den=.8: quad(m, *p, den=den); flip = (dx * sy - dy * sx) > 0; O = (lambda *p: p) if flip else (lambda *p: p[::-1])
        q(mat, *O(V(f, z), V(b, z), V(b + c, z), V(f + c, z))); q(mat, *O(V(a, z - .03), V(f, z), V(f + c, z), V(a + c, z - .03)), den=.6); q(mat, *O(V(a, z - r - .02), V(a, z - .03), V(a + c, z - .03), V(a + c, z - r - .02)), den=.8); q(mat, *O(V(b, -.1), V(b, z), V(f, z), V(f, -.1))); q(mat, *O(V(f, -.1), V(f, z), V(a, z - .03), V(a, -.1)), den=.6); q(mat, *O(V(f + c, -.1), V(f + c, z), V(b + c, z), V(b + c, -.1))); q(mat, *O(V(a + c, -.1), V(a + c, z - .03), V(f + c, z), V(f + c, -.1)), den=.6)
        if i == n - 1: q(mat, *O(V(b, z), V(b, -.1), V(b + c, -.1), V(b + c, z)))


def awning(x0, x1, y0, y1, z, m='clothr', sag=.28, slope=0., r=0., poles=True, seed=1, fringe=.22):
    """천막: 네 기둥에 매단 천이 가운데로 처진다"""
    i0, q0, l0, p0 = len(PT), len(S.Q), len(S.LIGHTS), len(PUT); N = 7; X, Y = np.meshgrid(np.linspace(x0, x1, N + 1), np.linspace(y0, y1, N + 1)); u, v = (X - x0) / (x1 - x0), (Y - y0) / (y1 - y0); e = sag * (4 * u * (1 - u)) * .55 + sag * (4 * v * (1 - v)) * .45; ins = .10; Xp = X + (.5 - u) * ins * 4 * v * (1 - v); Yp = Y + (.5 - v) * ins * 4 * u * (1 - u); Z = z + slope * v - e + .015 * fb(X * 2.4, Y * 2.4, seed); G = np.stack([Xp, Yp, Z], -1); patch(m, G, None, .9); patch(m, (G - [0, 0, .008])[::-1], None, .8)
    if fringe:
        for k, E in enumerate((G[0], G[-1][::-1], G[:, 0][::-1], G[:, -1])): d = np.array([[0, 0, -fringe * (.8 + .4 * vn(i * .9, k, seed))] for i in range(N + 1)]); F = np.array([E + d, E]); o = np.array(((0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0))[k], float) * .008; patch(m, F, None, .6); patch(m, F[:, ::-1] + o, None, .5)
    if poles:
        for a, b, i, j in ((x0, y0, 0, 0), (x1, y0, 0, -1), (x0, y1, -1, 0), (x1, y1, -1, -1)): t = G[i, j]; pole('timber', (a + RS.uniform(-.05, .05), b + RS.uniform(-.05, .05), -.1), (t[0], t[1], t[2] + .16), .042, 8, .6)
    turn(i0, q0, l0, p0, (x0 + x1) / 2, (y0 + y1) / 2, r)


def mound(x, y, rx, ry, h, m='adobe', r=0., seed=1, n=14, p=1.4, rough=.35, flat=0.):
    """흙더미, 모래 언덕"""
    U, V = np.meshgrid(np.linspace(-1, 1, n + 1), np.linspace(-1, 1, n + 1)); d = np.sqrt(U ** 2 + V ** 2); k = np.clip(1 - d, 0, 1) ** p; Z = h * k * (1 - rough + rough * 2 * vn(U * 3 + x, V * 3 + y, seed)) - .03 * (d >= .98); c, s = cos(radians(r)), sin(radians(r)); X, Y = U * rx, V * ry; patch(m, np.stack([X * c - Y * s + x, X * s + Y * c + y, np.maximum(Z, -.04)], -1), None, .9)


def revolve(m, x, y, pro, seg=20, den=.8, inside=False, sy=1., amp=0., seed=0):
    """돌려 만든 그릇, 우물, 화덕. pro: [(반지름, 높이)...] 아래에서 위로"""
    T = np.linspace(0, 2 * pi, seg + 1); G = np.array([[(x + r * cos(t) * (1 + amp * float(fb(cos(t) * 1.6, sin(t) * 1.6 + z, seed))), y + r * sin(t) * sy * (1 + amp * float(fb(cos(t) * 1.6, sin(t) * 1.6 + z, seed))), z) for t in T] for r, z in pro]); G[:, -1] = G[:, 0]; patch(m, G[:, ::-1] if inside else G, None, den)


def rug(x, y, w, l, r=0., z=.05, m='rug'): i0 = len(S.Q); box(m, -w / 2, w / 2, -l / 2, l / 2, z - .02, z + .008, 1., 'b'); S_move(i0, x, y, r)
def S_move(i0, x, y, r):
    c, s = cos(radians(r)), sin(radians(r))
    for i in range(i0, len(S.Q)): m, V, d, uv = S.Q[i]; S.Q[i] = (m, [np.array([p[0] * c - p[1] * s + x, p[0] * s + p[1] * c + y, p[2]]) for p in V], d, uv)
def wire(a, b, sag=.5, r=.009, n=9):
    a, b = np.array(a, float), np.array(b, float); T = np.linspace(0, 1, n + 1); L = [a + (b - a) * t - [0, 0, sag * 4 * t * (1 - t)] for t in T]; tube('dark', L, r, 4, .12); return L
def post(x, y, h=6.2, r=0.):
    """나무 전봇대"""
    pole('timber', (x, y, -.2), (x + .04, y - .03, h), .105, 10, .5); c, s = cos(radians(r)), sin(radians(r))
    for z in (h - .35, h - .95): beam('timber', (x - c * .75, y - s * .75, z), (x + c * .75, y + s * .75, z), .09, .11, .4)
    T = []
    for z in (h - .35, h - .95):
        for e in (-.65, .65): p = (x + c * e, y + s * e, z + .05); revolve('limew', p[0], p[1], [(.012, z + .05), (.035, z + .07), (.045, z + .12), (.03, z + .15), (.0, z + .17)], 8, .3); T.append((p[0], p[1], z + .13))
    return T
def watertank(x, y, z, r=.55, l=1.25, m='tankb'):
    """옥상 물탱크"""
    for e in (-1, 1): box('timber', x + e * .34 - .05, x + e * .34 + .05, y - .5, y + .5, z, z + .32, .5); box('timber', x + e * .34 - .04, x + e * .34 + .04, y + e * .44 - .05, y + e * .44 + .05, z, z + .30, .5)
    revolve(m, x, y, [(0., z + .32), (r - .04, z + .32), (r, z + .36), (r, z + .36 + l * .33), (r - .02, z + .38 + l * .33), (r, z + .40 + l * .33), (r, z + .36 + l * .66), (r - .02, z + .38 + l * .66), (r, z + .40 + l * .66), (r, z + .3 + l), (r * .75, z + .42 + l), (.2, z + .5 + l), (.18, z + .56 + l), (0., z + .57 + l)], 18, .7)
def dish(x, y, z, a, r=.42):
    """위성 접시"""
    i0 = len(PT); n = 6; T = np.linspace(0, 2 * pi, 19); G = np.array([[(r * k / n * cos(t), r * k / n * sin(t), .14 * (k / n) ** 2) for t in T] for k in range(n + 1)]); patch('white', G, None, .7); patch('white', (G - [0, 0, .006])[:, ::-1], None, .6); c, s = cos(radians(a)), sin(radians(a)); e = radians(48)
    for k in range(i0, len(PT)): g = PT[k][1]; q = np.stack([g[..., 0], g[..., 1] * sin(e) + g[..., 2] * cos(e), -g[..., 1] * cos(e) + g[..., 2] * sin(e)], -1); PT[k][1] = np.stack([q[..., 0] * c - q[..., 1] * s + x, q[..., 0] * s + q[..., 1] * c + y, q[..., 2] + z + .75], -1)
    tube('steel', [(x, y, z), (x, y, z + .72)], .022, 7, .4); d = np.array([-s, c, .9]); d /= np.linalg.norm(d); beam('steel', (x, y, z + .5), (x + d[0] * .5, y + d[1] * .5, z + .5 + d[2] * .28), .015, .015, .3)


# ── 배치
def building():
    D = lambda f, sd, a, w=1.1, t=None, dec='d', z=2.08, ar=0.: (f, sd, a, a + w, -.02 if f == 'o' else -.02, z, ar, t, dec)
    W = lambda sd, a, w, t, dec='b', z0=.95, z1=2.05, ar=0.: ('o', sd, a, a + w, z0, z1, ar, t, dec)
    # 남서: 가게, 옥상 집, 안뜰 집, 찻집
    house('shop', (-14., -4., 3.5, 13.), 3.35, 'stucco', 'clay', [(-9.6, -4.38, 3.88, 12.62), (-13.62, -9.9, 3.88, 12.62)], [D('o', 'E', 5.6, 1.7, 0, '', 2.0, .42), W('E', 9.2, 1.7, 0, 's', .9), W('S', -8., 1.1, 0, 'b'), D(0, 'W', 10., 1.05, 1, 'd'), D('o', 'N', -12.7, 1.05, 1, 'dl'), W('W', 6., 1.1, 1, 's')], 0., seed=2)
    house('roofsw', (-14.4, -4.6, 15.6, 25.2), 3.4, 'adobe', ph=.80, gaps=[('N', -9.1, -7.8)], rot=0, seed=11, vigas='EW'); stairs(-13.9, 25.1, 1, 0, 1.3, 3.4)
    house('yardhouse', (-31., -17.5, 3.5, 13.), 3.1, 'ochre', ['clay', 'limew', 'clay'], [(-30.62, -24.6, 3.88, 12.62), (-24.3, -17.88, 3.88, 8.4), (-24.3, -17.88, 8.7, 12.62)], [D('o', 'E', 5.3, 1.1, 1), D(1, 'W', 6.2, 1.05, 0, ''), D(1, 'N', -20.6, 1.05, 2, 'd'), D('o', 'N', -28.2, 1.15, 0, 'dl'), D('o', 'N', -23.4, 1.1, 2, 'd'), W('S', -28.6, 1.3, 0, 's'), W('W', 7., 1.2, 0, 'b'), W('S', -22., 1.2, 1, 'b'), W('E', 10., 1.1, 2, 's'), W('N', -25.9, .9, 0, 'b')], 0., seed=3, floor=['clay_f', 'mud', 'mud'] if False else 'mud')
    freewall(-31., 13., -31., 22., 2.3, seed=21); freewall(-31., 22., -17.5, 22., 2.3, ops=[(4.6, 6.0, -.02, 2.0, 0.)] if False else [], prof=lambda u: 2.3 if not 4.4 < u < 6.0 else .2, seed=22); freewall(-17.5, 22., -17.5, 13., 2.45, ops=[(3.7, 5.0, -.02, 1.75, .36)], seed=23)
    house('west', (-37., -27., 25., 35.), 3.0, 'adobe', 'clay', [(-36.62, -27.38, 25.38, 30.), (-36.62, -27.38, 30.3, 34.62)], [D('o', 'E', 26.6, 1.15, 0), D(0, 'N', -33.6, 1.1, 1, ''), D('o', 'N', -30.6, 1.15, 1, 'dl'), W('W', 27., 1.2, 0, 'b'), W('S', -33., 1.2, 0, 's'), W('E', 31.8, 1.3, 1, 's'), W('N', -35.2, 1.1, 1, 'b')], 1.5, seed=4)
    house('tea', (-23.5, -13., 27.5, 37.5), 3.5, 'limew', ['limew', 'clay'], [(-19.6, -13.38, 27.88, 37.12), (-23.12, -19.9, 27.88, 37.12)], [D('o', 'E', 28.7, 1.6, 0, '', 1.95, .6), D('o', 'E', 31.7, 1.6, 0, '', 1.95, .6), D('o', 'E', 34.7, 1.6, 0, '', 1.95, .6), D(0, 'W', 31.4, 1.05, 1, 'd'), D('o', 'W', 34., 1.1, 1, 'd'), W('N', -17.4, 1.2, 0, 's'), W('S', -17., 1.2, 0, 'b'), W('W', 29.2, .9, 1, 'b')], 0., seed=5, ceil=3.05, doorm='doorg')
    # 남동
    house('blue', (4.2, 14.2, 4., 13.5), 3.05, 'limew', ['clay', 'limew'], [(4.58, 13.82, 4.38, 8.6), (4.58, 13.82, 8.9, 13.12)], [D('o', 'W', 5.4, 1.15, 0), D(0, 'N', 8., 1.1, 1, ''), D('o', 'E', 10.4, 1.15, 1, 'dl'), W('W', 10.1, 1.3, 1, 's'), W('N', 6.2, 1.2, 1, 'b'), W('S', 9.6, 1.2, 0, 's'), W('E', 5.6, 1.1, 0, 'b')], 1.8, seed=6, horn=.28, doorm='doorg')
    house('corner', (4.4, 14., 17., 27.5), 3.2, 'stucco', ['clay', 'clay', 'limew'], [(4.78, 13.62, 17.38, 22.), (4.78, 9., 22.3, 27.12), (9.3, 13.62, 22.3, 27.12)], [D('o', 'W', 23.9, 1.15, 1), D(0, 'N', 5.9, 1.05, 1, ''), D(0, 'N', 10.9, 1.05, 2, 'd'), D('o', 'N', 10.4, 1.2, 2, 'd'), D('o', 'E', 18.8, 1.15, 0, 'dl'), W('W', 18.8, 1.4, 0, 's'), W('N', 6.3, 1.2, 1, 'b'), W('E', 24.4, 1.1, 2, 's'), W('S', 8.4, 1.3, 0, 'b')], 0., seed=7)
    house('roofse', (18., 28., 18., 27.5), 3.3, 'stucco', ph=.75, gaps=[('E', 21., 22.3)], seed=12, vigas='NS'); stairs(27.9, 27., 0, -1, 1.3, 3.3, 'stucco')
    house('east', (32., 39., 17., 31.), 3.0, 'ochre', 'clay', [(32.38, 38.62, 17.38, 23.5), (32.38, 38.62, 23.8, 30.62)], [D('o', 'W', 18.9, 1.15, 0), D(0, 'N', 34., 1.1, 1, ''), D('o', 'W', 27., 1.15, 1, 'd'), D('o', 'N', 36., 1.15, 1, 'dl'), W('W', 21.4, 1.2, 0, 's'), W('S', 35., 1.2, 0, 'b'), W('N', 33.4, 1.2, 1, 'b'), W('W', 24.6, 1.1, 1, 'b')], -1.5, seed=8)
    # 북서: 짐꾼 여관(큰 방, 기둥), 집, 옥상 집
    house('inn', (-34., -16., 47., 59.), 4.3, 'stucco', 'clay', [(-33.6, -21., 47.4, 58.6), (-20.7, -16.4, 47.4, 58.6)], [D('o', 'S', -31.6, 1.9, 0, '', 2.2, .75), D('o', 'S', -28.4, 1.9, 0, '', 2.2, .75), D('o', 'S', -25.2, 1.9, 0, '', 2.2, .75), D('o', 'E', 51.8, 1.5, 1, '', 2.1, .5), D(0, 'E', 55., 1.15, 1, ''), D('o', 'N', -27.6, 1.25, 0, 'd'), W('N', -32., 1.2, 0, 'b', 1.2, 2.3), W('N', -24., 1.2, 0, 'b', 1.2, 2.3), W('W', 50., 1.2, 0, 'b', 1.2, 2.3), W('W', 54.4, 1.2, 0, 'b', 1.2, 2.3), W('E', 55.6, 1.3, 1, 's'), W('S', -19.4, 1.3, 1, 's')], 0., seed=9, ceil=3.75, ph=.7, floor='flag')
    for x, y in ((-29.5, 53.), (-25.2, 53.)): revolve('clay', x, y, [(.42, -.02), (.42, .16), (.38, .20), (.27, .28), (.255, 1.5), (.24, 2.9), (.28, 3.05), (.40, 3.22), (.40, 3.62), (.40, 3.8)], 18, 1., amp=.02)
    house('north', (-13.5, -3.5, 57., 67.), 3.1, 'ochre', ['limew', 'clay'], [(-13.12, -3.88, 57.38, 62.), (-13.12, -3.88, 62.3, 66.62)], [D('o', 'S', -7.4, 1.2, 0, 'd'), D('o', 'E', 64., 1.15, 1), D(0, 'N', -12., 1.1, 1, ''), D('o', 'W', 58.6, 1.1, 0, 'dl'), W('S', -11.6, 1.4, 0, 's'), W('E', 59., 1.3, 0, 's'), W('N', -9., 1.2, 1, 'b'), W('W', 64., 1.1, 1, 'b')], 0., seed=10, doorm='doorg')
    house('roofnw', (-31., -21., 65., 74.5), 3.3, 'limew', ph=.78, gaps=[('S', -27.4, -26.1)], seed=13, vigas='EW'); stairs(-21.4, 65.1, -1, 0, 1.3, 3.3, 'limew')
    # 북동
    house('tower', (13.5, 22., 45.5, 54.), 6.4, 'stucco', ph=.7, seed=14, vigas='NSEW', batter=.16, rot=3., horn=.4)
    house('bake', (5., 14.5, 59., 68.), 3.1, 'adobe', 'clay', [(5.38, 14.12, 59.38, 64.), (5.38, 14.12, 64.3, 67.62)], [D('o', 'W', 60.8, 1.2, 0, '', 1.9, .4), D(0, 'N', 11.4, 1.1, 1, ''), D('o', 'E', 65.4, 1.15, 1, 'd'), W('S', 7., 1.5, 0, 's'), W('S', 11., 1.2, 0, 'b'), W('E', 61., 1.1, 0, 'b'), W('N', 7., 1.2, 1, 'b'), W('W', 65.4, 1., 1, 's')], -2., seed=15)
    house('rich', (25., 38., 46., 57.5), 3.3, 'limew', ['limew', 'clay', 'limew'], [(25.38, 31.2, 46.38, 57.12), (31.5, 37.62, 46.38, 51.4), (31.5, 37.62, 51.7, 57.12)], [D('o', 'S', 27., 1.25, 0, 'd'), D(0, 'E', 48., 1.05, 1, ''), D(0, 'E', 54., 1.05, 2, 'd'), D('o', 'W', 53., 1.15, 0, 'dl'), D('o', 'N', 34., 1.15, 2), W('S', 29., 1.3, 0, 's'), W('S', 33.4, 1.3, 1, 's'), W('E', 48.4, 1.2, 1, 'b'), W('E', 53.8, 1.2, 2, 'b'), W('N', 27.4, 1.3, 0, 'b'), W('W', 48.4, 1.2, 0, 's')], -1.2, seed=16, horn=.3, ceil=2.9, floor='flag', doorm='doorg')
    house('store', (19., 29.5, 62., 71.), 3.6, 'adobe', ph=.5, seed=17, rot=3.)
    upper(); ruins(); walls(); ground(); market(); details(); outside()


def upper():
    """옥상 위의 방, 헛간, 큰길의 아치 문"""
    for n, R, h, m, b, ph, rot, sd in (('u1', (-30.9, -24.2, 3.6, 9.4), 2.5, 'ochre', 3.05, .4, 0, 71), ('u2', (-33.9, -26., 53.4, 58.9), 2.6, 'stucco', 4.25, .5, 0, 72), ('u3', (4.5, 9.8, 17.1, 22.2), 2.5, 'stucco', 3.15, .45, 0, 73), ('u4', (31.2, 37.7, 46.4, 51.8), 2.7, 'limew', 3.25, .5, -1.2, 75), ('u5', (-9.4, -3.6, 62., 66.9), 2.4, 'ochre', 3.05, .4, 0, 75), ('u6', (-20., -13.1, 27.6, 32.2), 2.4, 'limew', 3.45, .4, 0, 76), ('u7', (14., 18.2, 49.2, 53.4), 2.3, 'stucco', 6.35, .4, 3, 78), ('u8', (32.1, 38.9, 25.2, 30.9), 2.4, 'adobe', 2.95, .4, -1.5, 78)): house(n, R, h, m, ph=ph, seed=sd, vigas='SE' if sd % 2 else 'NW', batter=.04, lift=b, rot=rot, horn=.22 if sd % 3 == 0 else 0)
    for n, R, h, m, rot, sd in (('s1', (-39.3, -35.9, 50.2, 53.4), 2.3, 'adobe', 4, 81), ('s2', (23.6, 27., 34.4, 37.4), 2.4, 'adobe', -8, 82), ('s3', (8., 12., 73., 76.4), 2.5, 'ochre', 6, 83), ('s4', (-12.6, -8.8, 70.6, 73.4), 2.2, 'adobe', -5, 84), ('s5', (32.6, 36.2, 8.8, 12.4), 2.3, 'stucco', 7, 85), ('s6', (-20.4, -17.4, 42.6, 45.), 2.2, 'stucco', 0, 86)): house(n, R, h, m, ph=.22, seed=sd, vigas='NS' if sd % 2 else 'EW', batter=.10, rot=rot)
    freewall(-4.7, 30.4, 4.5, 30.0, 4.7, .75, 'stucco', [(2.5, 6.6, -.02, 2.5, 1.15)], prof=lambda u: 4.75 + .5 * float(ss(1.2, .6, abs(u - 4.55) - 1.6)), seed=91); freewall(-3.6, 56.4, 5.1, 58.9, 4.3, .7, 'adobe', [(3.1, 6.7, -.02, 2.4, 1.05)], prof=lambda u: 4.4 + .3 * float(vn(u * 1.1, 0, 4)), seed=92); freewall(-13., 44.8, -13.2, 38.4, 4.2, .7, 'limew', [(1.4, 5., -.02, 2.3, 1.05)], prof=lambda u: 4.25 + .35 * float(ss(1.2, .5, abs(u - 3.2) - 1.2)), seed=93)


def ruins():
    pr = lambda *L: (lambda u: float(np.interp(u, *zip(*L)))); w = dict(t=.44)
    # 남서 구석
    freewall(-38., 5., -32.6, 5., 2.9, prof=pr((0, 2.8), (2, 2.6), (3.2, 1.2), (5.4, .5)), seed=31, **w); freewall(-38., 5., -38., 16., 2.9, ops=[(6., 7.2, .9, 2., 0.)], prof=pr((0, 2.9), (4, 2.8), (8, 2.7), (11, 1.4)), seed=32, **w); freewall(-38., 16., -32.6, 16., 2.6, prof=pr((0, 1.4), (1.6, .8), (3.4, 1.9), (5.4, 2.4)), seed=33, **w); freewall(-32.6, 16., -32.6, 11., 2.6, prof=pr((0, 2.4), (2.6, 1.7), (5, .4)), seed=34, **w); mound(-34.4, 8.4, 2.4, 1.9, .75, 'adobe', 20, 5); mound(-36.6, 13.4, 1.6, 1.3, .5, 'adobe', 60, 6)
    # 남동 큰 폐허: 층 바닥이 무너진 집
    freewall(18., 4., 30., 4., 3.2, ops=[(2.2, 3.4, 1., 2.1, 0.), (7.2, 8.4, 1., 2.1, 0.)], prof=pr((0, 3.1), (5, 3.3), (9, 3.1), (10.6, 1.8), (12, 1.)), seed=35, mat='stucco', **w); freewall(18., 15., 18., 4., 3.2, ops=[(3., 4.2, -.02, 2.05, 0.)], prof=pr((0, 2.1), (2, 2.8), (6, 3.2), (11, 3.1)), seed=36, mat='stucco', **w); freewall(30., 4., 30., 15., 3.2, prof=pr((0, 1.), (2, .7), (3.4, .35), (5.5, .5), (8, 2.4), (11, 2.9)), seed=37, mat='stucco', **w); freewall(30., 15., 18., 15., 3., prof=pr((0, 2.9), (2.4, 2.5), (3.6, .9), (6.2, .4), (8, 1.6), (12, 2.1)), seed=38, mat='stucco', **w)
    freewall(24., 4.2, 24., 10.4, 2.8, prof=pr((0, 2.9), (2.6, 2.4), (4, 1.3), (6.2, .5)), seed=39, mat='clay', **w); mound(27.6, 7.6, 3.2, 2.4, 1.15, 'adobe', 30, 7); mound(21., 12.6, 2.6, 1.7, .7, 'adobe', -20, 8); mound(30.9, 9.4, 1.8, 2.2, .55, 'adobe', 0, 9)
    for a, b in (((18.3, 6.4, 2.7), (22.4, 7.9, .15)), ((24.3, 8.2, 2.1), (28.4, 9.6, .7)), ((26.2, 4.2, 2.9), (27.2, 8.6, .8))): pole('timber', a, b, .075, 8, .6)
    # 북동 폐허
    freewall(32., 62., 39.4, 62., 3., ops=[(2.6, 3.9, -.02, 2.05, 0.)], prof=pr((0, 2.4), (2, 2.9), (5, 2.8), (7.4, 2.9)), seed=41, **w); freewall(39.4, 62., 39.4, 76., 3., prof=pr((0, 2.9), (6, 2.6), (9, 1.2), (14, 2.2)), seed=42, **w); freewall(39.4, 76., 32., 76., 3., prof=pr((0, 2.2), (3, 1.1), (4.6, .4), (7.4, 1.9)), seed=43, **w); freewall(32., 76., 32., 62., 3., ops=[(9.4, 10.6, .9, 2., 0.)], prof=pr((0, 1.9), (2.4, .6), (4.4, .35), (7, 2.3), (14, 2.6)), seed=44, **w); mound(35.4, 72.6, 2.6, 2.1, .9, 'adobe', 0, 10); mound(33.8, 65.4, 1.5, 1.2, .45, 'adobe', 0, 11)
    # 골목의 낮은 담과 뜰
    freewall(-39.6, 38.2, -31., 38.2, 1.25, seed=45, ruin=.15); freewall(-20.6, 41.2, -14.6, 41.2, 1.15, prof=pr((0, 1.1), (3, 1.25), (4.4, .55), (6, 1.)), seed=46); freewall(-39.6, 62., -33.6, 62., 2.2, prof=pr((0, 2.3), (3.6, 2.2), (4.6, .5), (6, .4)), seed=47); freewall(-18., 62.5, -18., 76., 1.9, prof=pr((0, 2.), (4, 1.9), (5, .3), (6.6, .3), (7.6, 1.8), (13.5, 2.)), seed=48); freewall(16.4, 57.5, 16.4, 66., 2.2, prof=pr((0, .5), (1.6, .4), (3, 2.1), (8.5, 2.2)), seed=49); freewall(22.4, 33., 30., 33., 1.2, prof=pr((0, 1.2), (4, 1.15), (5.4, .6), (7.6, 1.2)), seed=50); freewall(16., 28.5, 16., 32.6, 2., seed=51, prof=pr((0, 2.1), (3, 2.), (4.1, 1.))); freewall(-3.4, 68.4, -3.4, 79.6, 2.2, prof=pr((0, 2.2), (4, 2.3), (5, .3), (6.4, .3), (7.4, 2.1), (11.2, 2.3)), seed=52)


def walls():
    """마을 담: 군데군데 무너져 밖의 모래벌판이 보인다"""
    g = lambda a, b, lo=.75: (lambda u: 2.9 - (2.9 - lo) * float(ss(0, 1.6, min(u - a, b - u))) if a < u < b else 2.9); t = dict(t=.5, den=.8)
    freewall(-40., .1, -3.2, .1, 2.9, prof=g(9., 17.), seed=61, **t); freewall(3.2, .1, 40., .1, 2.9, prof=g(12., 20.), seed=62, **t); freewall(39.9, 0., 39.9, 35.4, 2.9, prof=g(4., 11.), seed=63, **t); freewall(39.9, 42.6, 39.9, 80., 2.9, prof=g(1.5, 3.5, 1.6), seed=64, **t); freewall(40., 79.9, 4.6, 79.9, 2.9, prof=g(10., 19.), seed=65, **t); freewall(-2.6, 79.9, -40., 79.9, 2.9, prof=g(13., 21.), seed=66, **t); freewall(-39.9, 80., -39.9, 45.4, 2.9, prof=g(6., 13.), seed=67, **t); freewall(-39.9, 38.6, -39.9, 0., 2.9, prof=g(1.2, 4., 1.5), seed=68, **t)
    # 네 문: 기둥과 막아 둔 것
    for x, y in ((-3.3, .1), (3.3, .1), (4.7, 79.9), (-2.7, 79.9), (39.9, 35.3), (39.9, 42.7), (-39.9, 45.5), (-39.9, 38.5)): house('gate', (x - .55, x + .55, y - .55, y + .55), 3.1, 'adobe', ph=.32, seed=int(x + y) % 17, vigas='', batter=.12)
    for a, b in (((-3.3, .1, 3.02), (3.3, .1, 3.02)), ((-2.7, 79.9, 3.02), (4.7, 79.9, 3.02))): beam('timber', a, b, .30, .22, .5); beam('timber', (a[0], a[1], 3.28), (b[0], b[1], 3.28), .5, .06, .4)
    for e, x in ((1, -2.7), (-1, 2.7)): leaf('doorb', x, .0, 90 - e * 86, 2.62, 2.7, .05, .06)
    for e, x in ((1, -2.1), (-1, 4.1)): leaf('doorg', x, 80.0, 90 - e * 87, 3.02, 2.7, .05, .06)


def drift(x0, y0, x1, y1, w, h, seed=1):
    """벽 밑에 쌓인 모래. (x0, y0) → (x1, y1) 의 왼쪽으로 퍼진다"""
    n = hypot(x1 - x0, y1 - y0); N = max(2, int(n / .7)); d = np.array([(x1 - x0) / n, (y1 - y0) / n]); o = np.array([-d[1], d[0]]); G = []
    for k, (a, z) in enumerate(((-.06, 1.), (.18, .82), (.5, .38), (1., -.12))):
        r = []
        for i in range(N + 1): u = n * i / N; v = float(ss(.25, .8, vn(u * .33, 2.2, seed))) * min(1, i / 1.5, (N - i) / 1.5); p = np.array([x0, y0]) + d * u + o * (a * w * (.55 + v * .6)); r.append((p[0], p[1], max(-.03, z * h * v) if a < 1 else -.03))
        G.append(r)
    patch('sand', np.array(G)[:, ::-1] if False else np.array(G), None, .8)


def ground():
    FP = [(-14, -4, 3.5, 13), (-14.4, -4.6, 15.6, 25.2), (-31, -17.5, 3.5, 13), (-37, -27, 25, 35), (-23.5, -13, 27.5, 37.5), (4.2, 14.2, 4, 13.5), (4.4, 14, 17, 27.5), (18, 28, 18, 27.5), (32, 39, 17, 31), (-34, -16, 47, 59), (-13.5, -3.5, 57, 67), (-31, -21, 65, 74.5), (13.5, 22, 45.5, 54), (5, 14.5, 59, 68), (25, 38, 46, 57.5), (19, 29.5, 62, 71)]; plz = (-10.5, 11.5, 32.5, 54.5)
    f = lambda X, Y: -.02 + .028 * fb(X * .22, Y * .22, 3) + .016 * fb(X * .9, Y * .9, 4) + .0 * X
    for i in range(4):
        for j in range(4):                                                                         # 20m 씩 나눈 땅. 집 밑은 뚫는다
            a, c = X0 + 20 * i, Y0 + 20 * j; n = 20; X, Y = np.meshgrid(np.linspace(a, a + 20, n + 1), np.linspace(c, c + 20, n + 1)); Z = f(X, Y); G = np.stack([X, Y, Z], -1); cx, cy = X[:-1, :-1] + .5, Y[:-1, :-1] + .5; M = np.zeros(cx.shape, bool)
            for q in FP: M |= (cx - .5 > q[0] + .3) & (cx + .5 < q[1] - .3) & (cy - .5 > q[2] + .3) & (cy + .5 < q[3] - .3)
            M |= (cx - .5 >= plz[0] + .6) & (cx + .5 <= plz[1] - .6) & (cy - .5 >= plz[2] + .6) & (cy + .5 <= plz[3] - .6); patch('sand', G, M, 1.)
    # 광장의 넓적돌: 가장자리는 모래에 묻힌다
    for i in range(2):
        for j in range(2): x0, y0 = plz[0] + 11 * i, plz[2] + 11 * j; sheet('flag', x0, x0 + 11, y0, y0 + 11, .022, 1.1, 0., 1., f=lambda X, Y: .012 * fb(X * .5, Y * .5, 8) - .07 * (1 - ss(0, 1.6, np.minimum(np.minimum(X - plz[0], plz[1] - X), np.minimum(Y - plz[2], plz[3] - Y)) - .5 + .6 * fb(X * .6, Y * .6, 9))))
    for k, (x0, x1, y0, y1) in enumerate(FP):
        e = .06
        for s, q in enumerate(((x1 + e, y0 - e, x0 - e, y0 - e), (x0 - e, y0, x0 - e, y1), (x0 - e, y1 + e, x1 + e, y1 + e), (x1 + e, y1, x1 + e, y0))): q = q[2:] + q[:2]; drift(*q[2:], *q[:2], 1.0, .21, k * 7 + s) if False else drift(*q, 1.0, .21, k * 7 + s)
    for q in ((-39.6, .3, -4., .3), (4., .3, 39.6, .3)): drift(*q, 1.5, .22, 71)
    for q in ((39.7, .4, 39.7, 35.), (39.7, 43.2, 39.7, 79.6)): drift(*q, 1.5, .22, 72)
    for q in ((39.6, 79.7, 5.4, 79.7), (-3.4, 79.7, -39.6, 79.7)): drift(*q, 1.5, .22, 73)
    for q in ((-39.7, 79.6, -39.7, 46.2), (-39.7, 38., -39.7, .4)): drift(*q, 1.5, .22, 74)


def market():
    A = awning; A(-9.4, -5.6, 34., 37.2, 2.45, 'clothr', seed=1, r=3); A(-9., -5.4, 40.4, 43.6, 2.5, 'cloth', seed=2, r=-4); A(-8.6, -5., 47.4, 50.6, 2.45, 'clothb', seed=3, r=2); A(5.6, 9.4, 34.4, 37.6, 2.5, 'clothb', seed=4, r=-3); A(6., 9.8, 41., 44.4, 2.45, 'clothr', seed=5, r=4); A(4.6, 8.4, 48.6, 51.8, 2.5, 'cloth', seed=6, r=-2)
    # 벽에서 내민 차양
    for x0, x1, y0, y1, z, sl, m, r in ((-4.1, -2., 5.2, 7.8, 2.75, 0, 'clothr', 0), (-12.95, -10.6, 28.2, 36.8, 2.95, 0, 'cloth', 0), (2.2, 4.3, 23.4, 25.7, 2.6, 0, 'clothb', 0), (-32., -23., 45.2, 46.95, 3.35, 0, 'clothr', 0), (3.2, 4.95, 60.2, 62.8, 2.6, 0, 'cloth', 0)): A(x0, x1, y0, y1, z, m, .16, sl, r, True, int(x0 * 3 + y0) % 50, .16)
    # 골목 위에 친 천
    for x0, x1, y0, y1, z, m in ((-13.6, -9.4, 13.02, 15.6, 3.05, 'cloth'), (-17.4, -14.1, 6.2, 9.8, 3.0, 'clothr'), (14.1, 17.9, 19.4, 23.2, 3.1, 'clothb'), (-20.8, -16.2, 59.1, 62.4, 3.2, 'clothr')): A(x0, x1, y0, y1, z, m, .42, 0, 0, False, int(x0 + y0) % 40, 0)
    # 광장 가운데 우물과 낮은 둘레담
    revolve('fstone', .4, 43.2, [(1.32, -.06), (1.30, .4), (1.27, .72), (1.24, .80), (1.12, .84), (1.02, .80), (1., .70), (1., -.3)], 26, 1., amp=.02); revolve('dark', .4, 43.2, [(1.05, -.2), (0., -.2)], 26, .3)
    for e in (-1, 1): pole('timber', (.4 + e * 1.18, 43.2, .7), (.4 + e * 1.14, 43.2, 2.35), .065, 8, .7)
    pole('timber', (-1.1, 43.2, 2.3), (1.9, 43.2, 2.3), .055, 8, .7); wire((.35, 43.2, 2.25), (.38, 43.22, .95), 0., .012, 2)
    # 화덕, 안뜰 우물, 야자수 밑 돌 테두리
    revolve('adobe', 13.2, 60.3, [(.62, .0), (.64, .5), (.60, .9), (.46, 1.05), (.28, 1.1), (.26, 1.0), (.3, .5)], 18, 1., amp=.03); revolve('fstone', -24.2, 18.4, [(.85, -.06), (.84, .55), (.80, .62), (.66, .64), (.62, .56), (.62, -.2)], 20, 1., amp=.03); revolve('dark', -24.2, 18.4, [(.66, -.1), (0., -.1)], 20, .3)
    for x, y, r in PALM[:3]: revolve('fstone', x, y, [(r + .24, -.06), (r + .22, .30), (r + .12, .35), (r, .33), (r - .02, .10)], 18, .9, amp=.04); revolve('sand', x, y, [(r, .24), (0., .27)], 18, .6)


PALM = [(-4.6, 44.6, .75), (5.2, 39.8, .75), (3.2, 53.6, .8), (-15.6, 64.4, .6), (-14.8, 72.6, .6), (-36.2, 66.2, .6), (-35.2, 73.4, .6), (-28.6, 15.6, .6), (-20.2, 20.2, .6), (24.8, 37.4, .6), (35., 40.8, .6), (-25.6, 40.2, .6), (30.4, 75.4, .6), (9.4, 73.8, .6), (20.6, 57.8, .6), (-36.6, 21.6, .6)]


def details():
    T1, T2, T3, T4 = post(-3.9, 14.2, 6.3, 20), post(-12.2, 38.6, 6.4, 60), post(4.2, 56.6, 6.3, -10), post(15.4, 43.6, 6.4, 80); T5, T6, T7 = post(-15.2, 60.6, 6.2, 40), post(16.2, 16.2, 6.2, 90), post(30.8, 42.4, 6.3, 90)
    for a, b, s in ((T1, T2, .9), (T2, T3, .9), (T3, T4, .7), (T3, T5, .8), (T1, T6, .8), (T4, T7, .7)):
        for i in (0, 1, 3): wire(a[i], b[i], s + i * .07)
    for a, b in ((T1[2], (-4.6, 12.4, 3.)), (T1[1], (4.2, 13., 2.9)), (T2[0], (-13., 36.6, 3.2)), (T2[2], (-12.6, 25.2, 3.2)), (T3[0], (-3.5, 58., 2.9)), (T3[2], (5., 60., 2.9)), (T4[3], (22., 46., 4.4)), (T5[1], (-16., 57.8, 4.0)), (T6[1], (14., 18.4, 3.)), (T6[2], (18., 18.6, 3.1)), (T7[0], (30., 46., 3.1)), (T7[2], (33., 31., 2.9))): wire(a, b, .22, .008, 6)
    # 전깃줄에 매단 알전구: 밤 시장
    for a, b, n in (((-7.4, 37.4, 3.3), (6.2, 38.2, 3.3), 6), ((-7.2, 44., 3.2), (7.8, 45., 3.2), 6), ((-6.6, 50.8, 3.2), (6.6, 48.4, 3.2), 5)):
        pole('timber', (a[0], a[1], -.1), (a[0], a[1], 3.4), .045, 7, .5); pole('timber', (b[0], b[1], -.1), (b[0], b[1], 3.4), .045, 7, .5); L = wire(a, b, .55, .009, n * 2)
        for k in range(1, n * 2, 2): p = L[k]; revolve('limew', p[0], p[1], [(.0, p[2] - .16), (.028, p[2] - .145), (.034, p[2] - .11), (.016, p[2] - .06), (.016, p[2] - .01)], 8, .3); k % 4 == 1 and S.LIGHTS.append(('bulb', [float(p[0]), float(p[1]), float(p[2] - .26)]))
    # 옥상의 물탱크와 접시, 실외기
    for x, y, z in ((-6.2, 23.6, 3.42), (20., 20., 3.32), (-23., 72.6, 3.32), (-12.4, 11.2, 3.22), (12.4, 25.8, 3.22), (36., 55.4, 3.32), (-32., 57.2, 4.32), (15.4, 52.2, 6.42), (-5.4, 65.2, 3.12), (37.4, 19.2, 3.02)): watertank(x, y, z, .55 if int(x) % 2 else .48, 1.2, 'tankb' if int(abs(x)) % 3 else 'white')
    for x, y, z, a in ((-13., 24., 3.42, 20), (-8., 5., 3.22, 10), (26.4, 19.4, 3.32, -15), (9., 12.4, 3.07, 25), (-15., 28.6, 3.52, 5), (30., 47.4, 3.32, -10), (-29., 73., 3.32, 15), (20.4, 47., 6.42, 0), (6.4, 66.8, 3.12, 10)): dish(x, y, z, a)
    for x, y, z, r in ((-3.9, 11.9, 2.35, 90), (14.25, 21.8, 2.3, 90), (-12.9, 37.9 - 1.2, 2.55, 90), (24.9, 55.6, 2.35, -90), (4.1, 12.3, 2.3, -90), (13.4, 48.4, 3.4, -90), (13.4, 51.6, 3.4, -90)):
        i0 = len(S.Q); box('white', -.42, .42, -.30, -.02, 0, .56, .6); box('shutter', -.38, .16, -.306, -.30, .05, .51, .5, 'news'.replace('s', '')); [beam('steel', (e * .3, -.28, -.02), (e * .3, 0, -.02), .03, .03, .3) for e in (-1, 1)]; S_move(i0, x, y, r)
        for k in range(i0, len(S.Q)): m, V, d, uv = S.Q[k]; S.Q[k] = (m, [p + [0, 0, z] for p in V], d, uv)
    # 닫힌 덧문: 들어갈 수 없는 집에도 창이 있어 보인다
    for sd, x0, x1, y0, y1, L in (('S', 18, 28, 18, 0, ((20.4, 1.), (24.4, 1.))), ('W', 18, 0, 18, 27.5, ((20.6, 1.), (24.6, 1.))), ('E', 0, -4.6, 15.6, 0, ((17.4, 1.), (21.4, 1.))), ('W', -14.4, 0, 0, 0, ((18.4, 1.), (22., 1.))), ('S', 0, 0, 45.5, 0, ((15.2, 1.1), (18.8, 1.1), (15.2, 4.1), (18.8, 4.1))), ('W', 13.5, 0, 0, 0, ((47., 4.1), (50.6, 4.1), (50.6, 1.1))), ('E', 0, 22., 0, 0, ((47.6, 4.1), (51., 4.1), (47.6, 1.1))), ('N', 0, 0, 0, 74.5, ((-28.6, 1.), (-24.4, 1.))), ('W', -31., 0, 0, 0, ((67.4, 1.), (71., 1.))), ('E', 0, -21., 0, 0, ((68., 1.), (71.6, 1.)))):
        for a, z in L:
            nx, ny = SIDE[sd]; w = 1.05; h = 1.15; d = dict(S=y0, N=y1, W=x0, E=x1)[sd] ; r = dict(S=0, N=180, E=90, W=270)[sd]; i0 = len(S.Q); bat = .05
            for e in (0, 1):
                for k in range(4): u = -w / 2 + e * w / 2 + k * w / 8; box('doorb' if int(abs(a) * 10) % 3 else 'doorg', u + .004, u + w / 8 - .004, -.07 - bat, -.02, z, z + h, .7)
                for zz in (.14, .9): box('doorb' if int(abs(a) * 10) % 3 else 'doorg', -w / 2 + e * w / 2 + .02, -w / 2 + (e + 1) * w / 2 - .02, -.09 - bat, -.07 - bat, z + zz, z + zz + .09, .5)
            for q in ((-w / 2 - .09, -w / 2, z - .08, z + h + .08), (w / 2, w / 2 + .09, z - .08, z + h + .08), (-w / 2, w / 2, z + h, z + h + .09), (-w / 2, w / 2, z - .09, z)): box('timber', q[0], q[1], -.10 - bat, .02, q[2], q[3], .6)
            S_move(i0, *((a, d) if ny else (d, a)), r)
    # 깔개, 벽걸이, 모래주머니 초소의 바닥
    for x, y, w, l, r in ((-27.6, 8.2, 2.2, 3.4, 4), (-21., 6.2, 1.8, 2.8, 88), (-31.8, 27.6, 2., 3., 6), (-16.4, 32.4, 2.4, 3.6, 0), (-16.6, 36., 1.4, 2.2, 92), (9., 6.4, 2.2, 3.2, 90), (7., 24.8, 1.8, 2.6, 0), (35.4, 26.8, 2.2, 3.2, 4), (28.2, 51.6, 2.6, 4., 0), (34.6, 49., 2., 2.8, 92), (-8.6, 59.6, 2., 3., 88), (-7.6, 48.8, 1.6, 2.4, 80), (7.6, 36., 1.6, 2.4, 6)): rug(x, y, w, l, r)
    # 빨랫줄과 널어 둔 천, 장터에 걸어 놓은 깔개
    def hang(m, a, b, z, h, n=5, k=0):
        """a 에서 b 까지 늘어뜨린 천"""
        a, b = np.array(a, float), np.array(b, float); d = b - a; o = np.array([-d[1], d[0]]) / np.linalg.norm(d); G = np.array([[(*(a + d * i / n + o * (.05 * sin(i * 2.1 + k) * j / 3)), z - h * (1 - j / 3) * (1 + .05 * sin(i * 1.7 + k)) - .03 * sin(pi * i / n)) for i in range(n + 1)] for j in range(4)]); patch(m, G, None, .8); patch(m, (G + [*(o * .008), 0])[:, ::-1], None, .8)
    for (x0, y0, z0), (x1, y1, z1), L in (((-17.4, 11.6, 2.9), (-14.1, 11.2, 3.), 'arc'), ((14.2, 6.4, 2.8), (17.9, 5.4, 2.7), 'cba'), ((-26., 25.6, 2.7), (-23.5, 29.2, 2.9), 'ba'), ((-20.6, 60.6, 3.1), (-13.6, 63., 2.8), 'acbrc'), ((-13.3, 17., 4.9), (-13.3, 23.2, 4.9), 'rbac'), ((19., 27., 4.8), (26., 27., 4.8), 'cab'), ((-29.6, 73.6, 4.8), (-22.6, 73.6, 4.8), 'abr'), ((14.6, 62.6, 2.9), (19.1, 64.2, 3.1), 'bca')):
        w = wire((x0, y0, z0), (x1, y1, z1), .16, .006, 6); n = len(L); a, b = np.array([x0, y0]), np.array([x1, y1]); l = np.linalg.norm(b - a)
        if z0 > 4: [pole('timber', (x, y, 3.3), (x, y, z0 + .06), .035, 7, .5) for x, y in ((x0, y0), (x1, y1))]
        for i, c in enumerate(L): t = (i + .6) / (n + .2); q = min(.75, .34 * l / n) / l; z = z0 + (z1 - z0) * t - .16 * 4 * t * (1 - t); hang(dict(a='cloth', b='clothb', c='clothr', r='cloth')[c], a + (b - a) * (t - q), a + (b - a) * (t + q), z, .75 + .25 * ((i * 3 + n) % 3), k=i)
    for x, y, z, w, h, r in ((-9.52, 35.6, 2.2, 1.5, 1.9, 93), (-9.12, 42., 2.25, 1.4, 1.8, 86), (9.52, 36., 2.2, 1.5, 1.9, -93)):
        i0 = len(S.Q); quad('rug', (-w / 2, 0, z - h), (w / 2, 0, z - h), (w / 2, 0, z), (-w / 2, 0, z), den=.9); quad('rug', (w / 2, .012, z - h), (-w / 2, .012, z - h), (-w / 2, .012, z), (w / 2, .012, z), den=.7); S_move(i0, x, y, r)
    # 흩어진 흙벽돌
    R = np.random.RandomState(12)
    for cx, cy, n, s in ((-34., 9., 26, 2.6), (-36.6, 13., 12, 1.6), (27.4, 8., 34, 3.4), (21., 12.4, 18, 2.4), (31.6, 9., 14, 1.8), (35.2, 72., 24, 2.8), (33.6, 65.6, 12, 1.6), (24.6, 13.8, 14, 1.8), (-36., 62.6, 10, 1.6), (-3.2, 73.4, 9, 1.2), (28.6, 32.6, 8, 1.2)):
        for _ in range(n): i0 = len(S.Q); l, w, h = R.uniform(.2, .36), R.uniform(.13, .18), R.uniform(.08, .12); box('adobe' if R.rand() < .7 else 'fstone', -l / 2, l / 2, -w / 2, w / 2, 0, h, .8, 'b'); x, y = cx + R.normal() * s * .5, cy + R.normal() * s * .5; S_move(i0, x, y, R.uniform(0, 360)); t = R.uniform(-.25, .25); [S.Q.__setitem__(k, (S.Q[k][0], [p + [0, 0, (p[0] - x) * t + .02] for p in S.Q[k][1]], S.Q[k][2], S.Q[k][3])) for k in range(i0, len(S.Q))]
    # 밤에 켜는 등: 문간의 등과 방 안의 전구
    for x, y, z in ((-3.75, 8.4, 2.45), (4.0, 7.1, 2.4), (-12.75, 33.4, 2.7), (-22.6, 46.8, 3.0), (-8.6, 56.75, 2.45), (26.2, 45.75, 2.5), (31.7, 18.4, 2.4), (-26.8, 26., 2.35), (4.75, 60.2, 2.45), (-16.9, 5., 2.4), (13.3, 47.8, 2.9), (3.6, 1.1, 2.7), (39.2, 42.2, 2.7), (-39.2, 45.0, 2.7), (4.4, 79.0, 2.7), (4.15, 26.4, 2.4), (-22.4, 13.25, 2.4)): S.LIGHTS.append(('wall', [x, y, z])); box('dark', x - .05, x + .05, y - .05, y + .05, z + .04, z + .10, .3)
    for x, y, z in ((-7., 8.4, 2.45), (-27.6, 8.2, 2.4), (-16.4, 32.4, 2.75), (-27.4, 53., 3.4), (9., 6.4, 2.4), (28.2, 51.6, 2.6), (35.4, 27., 2.4), (9.6, 61.6, 2.4), (-8.6, 59.8, 2.4), (7., 24.8, 2.4)): S.LIGHTS.append(('bulb', [x, y, z])); wire((x, y, z + .32), (x, y, z + .02), 0, .007, 1); revolve('limew', x, y, [(.0, z - .06), (.028, z - .045), (.034, z - .01), (.016, z + .03), (.016, z + .07)], 8, .3)


def outside():
    """담 밖: 모래벌판과 멀리 보이는 집들"""
    N = 24; R0 = [(0, 0)]; g = lambda X, Y: np.maximum(0, np.hypot(np.maximum(np.abs(X) - 40, 0), np.maximum(np.abs(Y - 40) - 40, 0)))
    for i in range(N):
        a0, a1 = 2 * pi * i / N, 2 * pi * (i + 1) / N; A, D = np.meshgrid(np.linspace(a0, a1, 4), np.linspace(0, 1, 15)); u, v = np.cos(A), np.sin(A); m = np.maximum(np.abs(u), np.abs(v)); Rr = 40 / m * (1 - D ** 1.7) + D ** 1.7 * 230 ; X, Y = u * Rr, v * Rr + 40; d = g(X, Y); Z = -.03 + ss(4, 40, d) * (1.2 * fb(X * .035, Y * .035, 5) + .4) + ss(60, 170, d) * (9 + 11 * vn(X * .013, Y * .013, 6)); patch('sand', np.stack([X, Y, Z], -1)[:, ::-1], None, .07)
    R = np.random.RandomState(9); n = 0
    for x, y, w, l, h, m, r in ((-58, 12, 11, 9, 3.4, 'adobe', 8), (-54, 30, 9, 10, 4.8, 'stucco', -5), (-60, 52, 12, 10, 3.2, 'limew', 12), (-56, 72, 9, 9, 3.6, 'adobe', -8), (58, 10, 10, 9, 3.4, 'stucco', 6), (56, 28, 9, 11, 5.4, 'adobe', -6), (60, 50, 11, 9, 3.3, 'ochre', 4), (55, 70, 9, 10, 3.6, 'stucco', -10), (-24, -14, 12, 9, 3.4, 'ochre', 5), (-6, -24, 10, 9, 3.2, 'adobe', -8), (22, -15, 11, 9, 4.9, 'stucco', 7), (40, -20, 9, 9, 3.3, 'limew', 0), (-30, 95, 11, 9, 3.4, 'limew', -4), (-8, 100, 9, 9, 5.2, 'stucco', 6), (20, 94, 11, 9, 3.3, 'adobe', 3), (40, 99, 10, 9, 3.6, 'ochre', -7), (-78, 40, 12, 10, 4., 'stucco', 3), (80, 38, 12, 10, 4., 'adobe', 0), (0, 124, 13, 10, 4.2, 'adobe', 2), (-40, -38, 12, 10, 4., 'stucco', 0)):
        far(x, y, w, l, h, m, r, n); n += 1


def far(x, y, w, l, h, m, r, k):
    """먼 집. 겉만 있다"""
    i0, q0, l0, p0 = len(PT), len(S.Q), len(S.LIGHTS), len(PUT); L = Loop(x - w / 2, x + w / 2, y - l / 2, y + l / 2, .25, {}, step=3., seed=k); zt = lambda c: h + .5 + .08 * float(fb(uu(c) * .4, 1., k)); face(m, L, [-.3, h * .5, h], lambda c, z: .1 * (1 - z / h), zt, [(.05, 0.), (0., .1), (0., .25), (.4, .3)], .16); sheet('mudroof', x - w / 2 + .2, x + w / 2 - .2, y - l / 2 + .2, y + l / 2 - .2, h + .05, 5., 0, .12)
    for i in range(3):
        for sd in 'SNEW':
            nx, ny = SIDE[sd]; a = -.3 + .3 * i; e = .07; c = (x + nx * (w / 2 + e) + (a * w if ny else 0), y + ny * (l / 2 + e) + (a * l if nx else 0)); z = 1.1 if (i + k) % 3 else 0.; hh = 1.1 if z else 2.1; u = np.array([-ny, nx]) * .5; quad('dark', (c[0] - u[0], c[1] - u[1], z), (c[0] + u[0], c[1] + u[1], z), (c[0] + u[0], c[1] + u[1], z + hh), (c[0] - u[0], c[1] - u[1], z + hh), den=.15)
    turn(i0, q0, l0, p0, x, y, r)


def bags(x, y, r, n=5, rows=6, curve=0.):
    """모래주머니 쌓기. curve 는 한 칸마다 꺾이는 각도"""
    R = np.random.RandomState(int(abs(x * 7 + y * 3)))
    for j in range(rows):
        k = n - (j % 2) - (1 if j > rows - 2 else 0); a = radians(r); px, py = x, y; st = .50
        for i in range(k):
            th = a + radians(curve) * (i + .5 * (j % 2)); u = (i + .5 * (j % 2) - (n - 1) / 2) * st
            if curve: rr = st / radians(curve); t0 = radians(curve) * (i + .5 * (j % 2) - (n - 1) / 2); qx, qy = x + rr * sin(t0) * cos(a) - (rr - rr * cos(t0)) * -sin(a) * -1, y + rr * sin(t0) * sin(a) + (rr - rr * cos(t0)) * cos(a); ang = r + np.degrees(t0)
            else: qx, qy, ang = x + cos(a) * u, y + sin(a) * u, r
            P('sandbag_01', qx + R.uniform(-.015, .015), qy + R.uniform(-.015, .015), j * .112, ang + R.uniform(-5, 5) + (180 if R.rand() < .5 else 0), R.uniform(.96, 1.04))


def dress():
    R = np.random.RandomState(23); L = lambda *q: [P(*a) for a in q]
    for i, (x, y, r) in enumerate(PALM): P('palm_01' if i % 2 == 0 else 'palm_02', x, y, .2 if i < 3 else -.05, R.uniform(0, 360), R.uniform(.92, 1.12))
    # 시장 좌판: 상, 광주리, 항아리
    def stall(x, y, r, k):
        c, s = cos(radians(r)), sin(radians(r)); at = lambda u, v: (x + u * c - v * s, y + u * s + v * c); t, h = (('painted_wooden_table', .96), ('wooden_table_02', .80), ('WoodenTable_01', .55))[k % 3]; P(t, *at(0, 0), .03, r); w = {0: 1.0, 1: .42, 2: .7}[k % 3]
        for u in np.linspace(-w, w, 4 if w > .5 else 2): q = R.choice(['wicker_basket_01', 'wicker_basket_02', 'plastic_crate_01', 'brass_pot_01', 'ceramic_vase_01', 'jug_01']); P(q, *at(u, R.uniform(-.12, .12)), h + .03, r + R.uniform(-30, 30))
        for _ in range(3): q = R.choice(['wooden_crate_01', 'plastic_crate_02', 'wicker_basket_02', 'antique_ceramic_vase_01', 'wooden_bucket_01', 'planter_pot_clay', 'plastic_crate_01']); u = R.uniform(-1.3, 1.3); P(q, *at(u, R.uniform(.85, 1.15)), .03, r + R.uniform(-60, 60))
    for k, (x, y, r) in enumerate(((-7.5, 35.4, 3), (-7.2, 42., -94), (-6.8, 49.2, 88), (7.6, 36., -176), (7.9, 42.6, 92), (6.5, 50.2, -92), (-3., 6.6, 90), (-11.9, 30.6, 90), (-11.8, 34.8, 88), (4.0, 64.2, 90))): stall(x, y, r, k if k not in (6, 9) else 1)
    # 엄폐물: 모래주머니, 나무 상자, 통, 차
    bags(.2, 9.6, 4, 5, 6); bags(-1.6, 21.6, -8, 4, 7); bags(1.7, 29., 6, 4, 6); bags(-1.4, 56.4, 3, 5, 6); bags(1.6, 68.6, -6, 5, 7); bags(-24.8, 41.6, 86, 5, 6); bags(22.6, 39.4, 88, 5, 6); bags(33.6, 37.4, 94, 4, 6); bags(-34.4, 42.8, 80, 4, 6); bags(1.6, 33.6, 178, 4, 5)
    bags(-12.6, 17., 0, 4, 5) if False else None
    for x, y, z, r in ((-13.6, 16.6, 3.43, 90), (-5.7, 18.4, 3.43, 90), (19.1, 23.6, 3.33, 90), (24., 26.4, 3.33, 0), (-29.8, 70., 3.33, 90), (-24.6, 66.2, 3.33, 0)): [P('sandbag_01', x + (i - 1.5) * .5 * cos(radians(r)), y + (i - 1.5) * .5 * sin(radians(r)), z + j * .112, r + R.uniform(-5, 5)) for j in range(2) for i in range(4 - j)]
    for x, y, r in ((-1.9, 15.4, 96), (-22., 45.2, 4), (17.2, 38.4, 12), (30.4, 39.8, 80), (1.8, 75.4, 4), (16.6, 12., 84), (-15.9, 24.2, 88)): P('concrete_road_barrier', x, y, -.02, r)
    for x, y, r in ((-33.8, 21.2, 78), (12.2, 56.6, 96), (26.4, 41.6, 8) if False else (27.2, 36.4, 92), (31.2, 59.8, 90), (-9.6, 74.4, 22), (35.6, 7.2, 12), (-15.6, 44.4, 100) if False else (-36.6, 58.4, 4)): P('covered_car', x, y, -.02, r)
    for x, y, z, r, q in ((2.4, 14.4, 0, 90, 'wooden_crate_02'), (2.4, 15.6, 0, 92, 'wooden_crate_02'), (2.4, 15., .46, 84, 'wooden_crate_02'), (-2.3, 26.4, 0, 6, 'wooden_crate_02'), (-2.2, 26.4, .46, 14, 'wooden_crate_01'), (3.2, 38.2, 0, 30, 'wooden_crate_02'), (3.8, 38.6, 0, 26, 'wooden_crate_02'), (3.5, 38.4, .46, 40, 'wooden_crate_02'), (-3.6, 40.6, 0, 80, 'old_military_crate'), (-3.6, 40.6, .3, 88, 'old_military_crate'), (-2.8, 40.9, 0, 60, 'old_military_crate'), (-9.6, 53.2, 0, 4, 'wooden_crate_02'), (-9.6, 53.9, 0, 8, 'wooden_crate_02'), (-9.6, 53.5, .46, 0, 'wooden_crate_02'), (10.4, 53.4, 0, 96, 'wooden_crate_02'), (10.4, 53.4, .46, 90, 'wooden_crate_01'), (-28.4, 43.6, 0, 88, 'wooden_crate_02'), (-29.1, 43.6, 0, 92, 'wooden_crate_02'), (-28.7, 43.6, .46, 86, 'wooden_crate_02'), (-18.6, 39.6, 0, 0, 'wooden_crate_02'), (13., 40.6, 0, 86, 'wooden_crate_02'), (13., 41.4, 0, 90, 'wooden_crate_02'), (13., 41., .46, 80, 'wooden_crate_02'), (25.2, 36., 0, 5, 'old_military_crate') if False else (36.6, 41., 0, 5, 'old_military_crate'), (36.6, 41., .3, 12, 'old_military_crate'), (-1.6, 63.4, 0, 86, 'wooden_crate_02'), (-1.6, 64.2, 0, 90, 'wooden_crate_02'), (-1.6, 63.8, .46, 84, 'wooden_crate_02'), (3.4, 71.8, 0, 0, 'wooden_crate_02'), (-15.4, 8.2, 0, 4, 'wooden_crate_02'), (-15.4, 8.2, .46, 10, 'wooden_crate_01'), (16.6, 21., 0, 84, 'wooden_crate_02'), (16.4, 26.4, 0, 94, 'wooden_crate_02'), (29.8, 24.4, 0, 88, 'wooden_crate_02'), (29.8, 25.2, 0, 84, 'wooden_crate_02'), (-20., 25., 0, 0, 'wooden_crate_02'), (-19.4, 25.1, 0, 8, 'wooden_crate_02'), (-19.7, 25., .46, 4, 'wooden_crate_02'), (-24.6, 61.6, 0, 88, 'wooden_crate_02'), (-24.6, 62.4, 0, 94, 'wooden_crate_02'), (24.2, 59.8, 0, 0, 'wooden_crate_02'), (12.2, 71.4, 0, 0, 'old_military_crate'), (12.2, 71.4, .3, 9, 'old_military_crate'), (17.6, 70., 0, 80, 'wooden_crate_02'), (8.6, 1.9, 0, 4, 'wooden_crate_02'), (-8.6, 1.8, 0, 90, 'wooden_crate_02')): P(q, x, y, z, r)
    for x, y, q in ((3.6, 28.4, 'Barrel_01'), (3.1, 28.9, 'barrel_03'), (-15.6, 14.4, 'Barrel_01'), (-15.2, 13.9, 'Barrel_02'), (-12.2, 53.6, 'Barrel_02'), (12.4, 45.2, 'Barrel_01'), (12.7, 45.8, 'Barrel_01'), (24., 34.2, 'Barrel_01'), (23.4, 34.4, 'barrel_03'), (30.6, 20., 'Barrel_02'), (31., 29.6, 'Barrel_01'), (-25.8, 28.2, 'barrel_03'), (-25.6, 33.4, 'Barrel_01'), (-14.6, 55.6, 'Barrel_01'), (-19.4, 66.2, 'Barrel_02'), (-19.6, 66.9, 'Barrel_01'), (4.2, 66.8, 'Barrel_01') if False else (3.6, 66.9, 'Barrel_01'), (17.8, 60.6, 'barrel_03'), (30.8, 70.4, 'Barrel_01'), (24.2, 73.4, 'Barrel_02'), (37.6, 35.2, 'Barrel_01'), (-37.8, 39.6, 'Barrel_01'), (17., 5.6, 'Barrel_02'), (31.8, 13.6, 'Barrel_01')): P(q, x, y, -.01, R.uniform(0, 360))
    for x, y, q in ((-13.2, 26.8, 'wine_barrel_01'), (-24.6, 36.2, 'wine_barrel_01'), (3.7, 58.4, 'wine_barrel_01'), (15.2, 58.2, 'wine_barrel_01'), (-17.2, 60.4, 'wine_barrel_01')): P(q, x, y, 0, R.uniform(0, 360))
    for x, y, n in ((-19.2, 14.2, 3), (14.8, 15.4, 4), (-32., 60.4, 3), (22.8, 72.4, 2)):
        for i in range(n): P('old_tyre', x, y, .085 + .17 * i, R.uniform(0, 90))
    # 방 안
    L(('GothicBed_01', -29.4, 5.4, .04, 0), ('painted_wooden_cabinet', -25.2, 5.4, .04, 270), ('Ottoman_01', -28.6, 10.2, .04, 12), ('Ottoman_01', -26.4, 9.9, .04, 80), ('tea_set_01', -27.6, 8.2, .055, 20), ('wooden_display_shelves_01', -30.3, 11.2, .04, 0), ('painted_wooden_table', -21.8, 5.2, .04, 90) if False else ('WoodenTable_01', -21., 6.2, .055, 88), ('painted_wooden_stool', -22.4, 5.6, .04, 30), ('painted_wooden_stool', -19.8, 7., .04, 10), ('painted_wooden_shelves', -18.4, 4.4, .04, 270), ('wooden_table_02', -19., 11.8, .04, 0), ('Television_01', -19., 11.9, .84, 170), ('wicker_basket_01', -23.4, 9.4, .04, 40), ('jug_01', -21., 6.3, .60, 60))
    L(('painted_wooden_table', -7.4, 11.4, .04, 0), ('painted_wooden_shelves', -9.2, 6.2, .04, 90), ('painted_wooden_shelves', -9.2, 5.5, .04, 90), ('wooden_display_shelves_01', -9.2, 7.4, .04, 0), ('brass_pot_01', -7.9, 11.4, 1., 0), ('ceramic_vase_01', -7., 11.3, 1., 40), ('antique_ceramic_vase_01', -5., 4.6, .04, 0), ('antique_ceramic_vase_01', -5.4, 4.5, .04, 80), ('antique_ceramic_vase_01', -5.1, 5.0, .04, 200), ('wooden_crate_02', -12.7, 5., .04, 90), ('wooden_crate_02', -12.7, 5.7, .04, 84), ('wooden_crate_02', -12.7, 5.3, .5, 88), ('cardboard_box_01', -10.6, 4.6, .04, 20), ('cardboard_box_01', -10.6, 4.6, .38, 35), ('cardboard_box_01', -11.2, 12., .04, 80), ('hand_truck', -13.1, 9.2, .04, 90), ('cement_bag', -10.6, 7.2, .04, 0), ('cement_bag', -10.6, 7.25, .21, 6))
    L(('GothicBed_01', -35.6, 32.9, .04, 0), ('painted_wooden_cabinet', -28., 28.9, .04, 270) if False else ('painted_wooden_cabinet', -35.8, 26.2, .04, 90), ('Ottoman_01', -32.6, 26.4, .04, 170), ('Ottoman_01', -30.8, 28.9, .04, 200), ('tea_set_01', -31.8, 27.6, .055, 0), ('wooden_display_shelves_01', -28., 32.4, .04, 180) if False else ('painted_wooden_shelves', -27.9, 33.6, .04, 270), ('wooden_ladder', -32., 34., .04, 0), ('wooden_bucket_01', -34.2, 30.9, .04, 0))
    # 찻집
    for x, y in ((-15.4, 29.8), (-17.8, 33.8), (-15.2, 35.4), (-17.9, 29.4)):
        P('wooden_table_02', x, y, .04, R.uniform(0, 90)); P('jug_01', x, y, .84, R.uniform(0, 360))
        for k in range(3): a = k * 2.1 + R.uniform(0, 1); P(R.choice(['wooden_stool_01', 'painted_wooden_stool']), x + cos(a) * .85, y + sin(a) * .85, .04, R.uniform(0, 360))
    L(('painted_wooden_table', -21.4, 36.2, .04, 0), ('brass_pot_01', -21.9, 36.2, 1., 0), ('brass_pot_01', -21.2, 36.1, 1., 90), ('brass_vase_03', -20.8, 36.3, 1., 0), ('propane_tank', -22.7, 33.2, .04, 0), ('painted_wooden_shelves', -22.8, 31.2, .04, 90), ('plastic_crate_02', -20.4, 29.4, .04, 10), ('plastic_crate_02', -20.4, 29.4, .29, 20), ('wooden_display_shelves_01', -19.2, 35., .04, 0))
    # 파란 집, 모퉁이 집, 동쪽 집
    L(('Ottoman_01', 8., 5.2, .04, 175), ('Ottoman_01', 10.4, 5.1, .04, 185), ('tea_set_01', 9., 6.4, .055, 95), ('Television_01', 13.2, 6.9, .84, 270) if False else ('Television_01', 13.1, 7.6, .84, 270), ('wooden_table_02', 13.2, 7.6, .04, 90), ('painted_wooden_cabinet', 5.2, 8., .04, 90) if False else ('wooden_display_shelves_01', 5.0, 7.7, .04, 0), ('GothicBed_01', 5.7, 11.9, .04, 90) if False else ('GothicBed_01', 11.6, 11.9, .04, 0), ('painted_wooden_cabinet', 6.8, 9.4, .04, 180), ('antique_ceramic_vase_01', 13.3, 9.4, .04, 0),
      ('painted_wooden_table', 9.4, 18.6, .04, 0), ('painted_wooden_chair_01', 8.6, 19.5, .04, 180), ('painted_wooden_chair_01', 10.2, 19.6, .04, 170), ('painted_wooden_shelves', 13.2, 20.9, .04, 270), ('barrel_03', 5.4, 21.2, .04, 0), ('wooden_crate_02', 5.4, 18., .04, 0), ('Ottoman_01', 6., 26.2, .04, 0), ('tea_set_01', 7., 24.8, .055, 10), ('wooden_display_shelves_01', 8.6, 23.4, .04, 180), ('GothicBed_01', 12.6, 25.9, .04, 0) if False else ('painted_wooden_cabinet', 12.9, 23.3, .04, 270), ('jug_01', 9.9, 18.6, 1., 0), ('wicker_basket_01', 9., 18.7, 1., 30),
      ('GothicBed_01', 37.6, 18.8, .04, 0) if False else ('GothicBed_01', 37.6, 21.8, .04, 180), ('painted_wooden_cabinet', 34.6, 17.9, .04, 0), ('wooden_ladder', 32.9, 22.6, .04, 90), ('Ottoman_01', 34.2, 29., .04, 0), ('Ottoman_01', 36.6, 24.8, .04, 180), ('tea_set_01', 35.4, 26.8, .055, 90), ('wooden_display_shelves_01', 38.2, 27.6, .04, 180), ('Television_01', 38., 25., .84, 230), ('wooden_table_02', 38., 25., .04, 90))
    # 여관: 짐과 통
    L(('wooden_crate_02', -31.8, 56.4, .04, 88), ('wooden_crate_02', -31.8, 57.1, .04, 92), ('wooden_crate_02', -31.8, 56.7, .5, 84), ('old_military_crate', -28.6, 50.2, .04, 10), ('old_military_crate', -28.6, 50.2, .34, 18), ('wine_barrel_01', -22., 57.6, .04, 0), ('wine_barrel_01', -22.1, 56.7, .04, 50), ('painted_wooden_table', -27., 55.4, .04, 8), ('painted_wooden_chair_01', -27.8, 56.4, .04, 190), ('painted_wooden_chair_01', -26.2, 54.4, .04, 10), ('wooden_ladder', -33., 52.2, .04, 90), ('hand_truck', -22., 48.4, .04, 200), ('Barrel_01', -32.8, 48.2, .04, 0), ('barrel_03', -32.2, 48.1, .04, 70), ('cement_bag', -24.4, 50.4, .04, 88), ('cement_bag', -24.4, 50.45, .21, 94), ('cement_bag', -23.6, 50.4, .04, 85), ('GothicBed_01', -17.6, 57.2, .04, 180) if False else ('painted_wooden_cabinet', -20., 53.2, .04, 90), ('wooden_display_shelves_01', -20.3, 50., .04, 0), ('Ottoman_01', -17.6, 49., .04, 20), ('Ottoman_01', -18.8, 57.6, .04, 180))
    # 북쪽 집, 빵집, 부잣집
    L(('Ottoman_01', -9.6, 61., .04, 0), ('Ottoman_01', -7.2, 61.2, .04, 10), ('tea_set_01', -8.4, 59.6, .055, 5), ('painted_wooden_cabinet', -12.4, 60.9, .04, 90), ('Television_01', -4.6, 61.2, .84, 220), ('wooden_table_02', -4.6, 61.2, .04, 90), ('GothicBed_01', -7.2, 65.4, .04, 180), ('painted_wooden_shelves', -12.8, 65.6, .04, 90), ('wooden_bucket_01', -4.6, 66., .04, 0),
      ('painted_wooden_table', 8.3, 63.2, .04, -2), ('painted_wooden_table', 10.4, 60.6, .04, 2), ('wicker_basket_01', 7.9, 63.2, 1., 0), ('wicker_basket_02', 8.7, 63.1, 1., 20), ('wicker_basket_01', 10.2, 60.6, 1., 90), ('cement_bag', 13., 66.6, .04, 0), ('cement_bag', 13., 66.6, .21, 10), ('cement_bag', 12.4, 67., .04, 80), ('wooden_crate_02', 6.2, 66.8, .04, 0), ('wooden_crate_02', 6.2, 66.8, .5, 9), ('painted_wooden_shelves', 5.7, 63.3, .04, 90), ('wooden_bucket_01', 13.6, 64.8, .04, 0) if False else ('wooden_bucket_01', 13.4, 62.6, .04, 0),
      ('Ottoman_01', 26.4, 50.4, .04, 90), ('Ottoman_01', 26.4, 52.4 - 1.0, .04, 88) if False else ('Ottoman_01', 30.2, 51., .04, 270), ('Ottoman_01', 30.2, 52.6, .04, 266), ('tea_set_01', 28.2, 51.6, .055, 0), ('painted_wooden_cabinet', 28.4, 56.6, .04, 180), ('wooden_display_shelves_01', 25.8, 55.4, .04, 0), ('antique_ceramic_vase_01', 30.7, 46.9, .04, 0), ('GothicBed_01', 36.6, 47.8, .04, 0), ('painted_wooden_shelves', 32., 50.8, .04, 180), ('GothicBed_01', 36.6, 56., .04, 180) if False else ('painted_wooden_table', 34.4, 53.4, .04, 0), ('painted_wooden_chair_01', 33.6, 54.3, .04, 170), ('painted_wooden_chair_01', 35.2, 52.4, .04, 10), ('jug_01', 34.4, 53.4, 1., 0), ('Television_01', 36.9, 56.7, 1.22, 180), ('painted_wooden_cabinet', 36.9, 56.6, .04, 180))
    # 옥상과 뜰
    L(('wooden_crate_02', -11., 17.2, 3.42, 0), ('old_military_crate', -7., 21.2, 3.42, 20), ('old_military_crate', 22.4, 22.2, 3.32, 80), ('old_military_crate', 22.4, 22.2, 3.62, 86), ('wooden_crate_02', -26., 71.4, 3.32, 88), ('Barrel_02', 26.8, 26., 3.32, 0), ('wicker_basket_01', -11.4, 23.6, 3.42, 30), ('wooden_bucket_01', -23.2, 17.8, 0, 0), ('watering_can_metal_01', -23., 19.2, 0, 40), ('planter_pot_clay', -29.8, 14., 0, 0), ('planter_pot_clay', -29.4, 14.2, 0, 60), ('planter_pot_clay', -18.4, 20.9, 0, 0), ('antique_ceramic_vase_01', -27., 21.3, 0, 0), ('painted_wooden_bench', -21.4, 13.9, 0, 180), ('painted_wooden_bench', -12.4 + 24.2, 29., 0, 0) if False else ('painted_wooden_bench', 8., 28.4, 0, 180), ('dead_tree_trunk_02', -36.6, 47., 0, 14) if False else ('dead_tree_trunk_02', -24., 77., 0, 14), ('dead_tree_trunk_02', 34.4, 78., 0, -20) if False else ('dead_tree_trunk_02', 23.6, 77.6, 0, -8), ('wooden_ladder', 30.9, 47.6 - 2.4, 0, 0) if False else ('wooden_ladder', 24.2, 50.6, 0, 270), ('metal_jerrycan', -.8, 44.9, .03, 30), ('wooden_bucket_01', 1.9, 42., .03, 0), ('quiver_tree_02', -37.8, 76.6, 0, 0), ('quiver_tree_02', 37.8, 77.6, 0, 120), ('quiver_tree_02', 36.4, 2.4, 0, 60), ('quiver_tree_02', -36., 1.9, 0, 200))
    for x, y, r in ((-21.8, 24.2, 60), (15.6, 34.8, 10), (-17., 78., 30), (28.4, 77.8, 0), (-38.4, 24.2, 80), (20.8, 30.8, 140), (12.6, 77.6, 200), (-14.8, 1.6, 0), (33., 45. - 1.2, 20) if False else (37.8, 44.6, 20)): P('dry_branches_medium_01', x, y, 0, r)
    for _ in range(46):
        x, y = R.uniform(-39, 39), R.uniform(1, 79); P(R.choice(['rock_07', 'stone_01', 'rock_07']), x, y, -.03, R.uniform(0, 360), R.uniform(.8, 1.7))
    for x, y, r, s in ((-37.4, 68.8, 30, 1.), (33.6, 5., 80, 1.1), (27.6, 78., 0, .9), (-17.8, 41. - 1., 0, .7) if False else (-37., 41.6, 0, .8)): P('namaqualand_boulder_02', x, y, -.15, r, s)
    # 담 밖
    for x, y, s in ((-48, 20, 1.2), (-52, 60, 1.), (50, 22, 1.1), (52, 60, 1.25), (-14, -9, 1.1), (12, -10, 1.), (30, -12, 1.2), (-20, 89, 1.1), (6, 90, 1.2), (30, 90, 1.), (-46, 42, 1.), (47, 40, 1.1), (-66, 44, 1.3), (66, 34, 1.3)): P('palm_01' if x % 2 == 0 else 'palm_02', x, y, 0, R.uniform(0, 360), s)


def assemble(lib_path, out_path, size=4096):
    bpy.ops.wm.open_mainfile(filepath=lib_path); lib = {o.name: o for o in bpy.data.objects}; building(); dress(); R = []                                        # (폭, 높이, 종류, 번호)
    for i, (m, V, den, uv) in enumerate(S.Q): a, b, c, d = V; R.append([max(np.linalg.norm(b - a), np.linalg.norm(c - d)) * den, max(np.linalg.norm(d - a), np.linalg.norm(c - b)) * den, 'q', i])
    CU = []
    for i, (m, G, M, den) in enumerate(PT): du = np.linalg.norm(np.diff(G, axis=1), axis=2).max(0); dv = np.linalg.norm(np.diff(G, axis=0), axis=2).max(1); u, v = np.r_[0, np.cumsum(du)], np.r_[0, np.cumsum(dv)]; CU.append((u / max(u[-1], 1e-6), v / max(v[-1], 1e-6))); R.append([u[-1] * den, v[-1] * den, 'p', i])
    def fit(k, pad=2):
        B = []
        for w, h, q, i in R:
            w, h = min(size - 4, max(3, round(w * k))), min(size - 4, max(3, round(h * k))); B.append((h, w, q, i, True) if h > w else (w, h, q, i, False))
        B.sort(key=lambda r: (-r[1], -r[0])); x = y = row = 0; at = {}; F = []                      # 줄 채우기: 남은 자투리에도 넣는다
        for w, h, q, i, t in B:
            for f in F:
                if f[2] >= h + pad and size - f[0] >= w + pad: at[q, i] = (f[0] + pad / 2, f[1] + pad / 2, w, h, t); f[0] += w + pad; break
            else:
                if y + h + pad > size: return None
                at[q, i] = (pad / 2, y + pad / 2, w, h, t); F.append([w + pad, y, h + pad]); y += h + pad
        return at
    lo, hi = 3., 60.
    for _ in range(12): mid = (lo + hi) / 2; lo, hi = (mid, hi) if fit(mid) else (lo, mid)
    at = fit(lo); print('마을 네모', len(S.Q), '판', len(PT), '칸', sum((g.shape[0] - 1) * (g.shape[1] - 1) for _, g, _, _ in PT), '소품', len(PUT), '빛', len(S.LIGHTS), '구역', len(ZONES), '빛 지도 1m 당 칸', round(lo, 1), flush=True)
    BIG = {'sand', 'adobe', 'stucco', 'limew', 'ochre', 'clay', 'mudroof', 'flag', 'fstone', 'mud', 'reed', 'cloth', 'clothr', 'clothb', 'white', 'tankb'}; V, F, MI, U0, U1, IS, N0 = [], [], [], [], [], [], []
    def world(p, ax): return (p[0], p[1]) if ax == 2 else (p[1], p[2]) if ax == 0 else (p[0], p[2])
    lm = lambda r, u, v: ((r[0] + .5 + (v if r[4] else u) * (r[2] - 1)) / size, (r[1] + .5 + (u if r[4] else v) * (r[3] - 1)) / size)
    for i, (m, q, den, uv) in enumerate(S.Q):
        k = len(V); tri = np.linalg.norm(q[2] - q[3]) < 1e-6; n = np.cross(q[1] - q[0], q[2] - q[0]); n = n / (np.linalg.norm(n) + 1e-12); a = q[1] - q[0]; e = a / (np.linalg.norm(a) + 1e-12); r = 3 if tri else 4; V += [tuple(p) for p in q[:r]]; F.append(tuple(range(k, k + r))); MI.append(S.MATS.index(m)); IS.append(i); N0 += [n] * r; ax = int(np.argmax(np.abs(n)))
        U0 += ([world(p, ax) for p in q] if m in BIG else [((p - q[0]) @ e + (0 if m == 'rug' else (i * .37) % 3), (p - q[0]) @ np.cross(n, e) + (0 if m == 'rug' else (i * .73) % 3)) for p in q])[:r]; U1 += [lm(at['q', i], u, v) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))][:r]
    nq = len(S.Q)
    for i, (m, G, M, den) in enumerate(PT):
        cu, cv = CU[i]; r = at['p', i]; mi = S.MATS.index(m)
        for a in range(G.shape[0] - 1):
            for b in range(G.shape[1] - 1):
                if M is not None and M[a][b]: continue
                q = [G[a, b], G[a, b + 1], G[a + 1, b + 1], G[a + 1, b]]; uv = [(cu[b], cv[a]), (cu[b + 1], cv[a]), (cu[b + 1], cv[a + 1]), (cu[b], cv[a + 1])]; keep = [j for j in range(4) if np.linalg.norm(q[j] - q[j - 1]) > 2e-4]
                if len(keep) < 3: continue
                n = np.cross(q[2] - q[0], q[3] - q[1]); l = np.linalg.norm(n)
                if l < 1e-7: continue
                n = n / l; ax = int(np.argmax(np.abs(n))); k = len(V); V += [tuple(q[j]) for j in keep]; F.append(tuple(range(k, k + len(keep)))); MI.append(mi); IS.append(nq + i); N0 += [n * min(l, 1.)] * len(keep); U0 += [world(q[j], ax) for j in keep]; U1 += [lm(r, *uv[j]) for j in keep]
    # 매끈한 음영: 같은 자리에서 만나는 면끼리, 꺾임이 53도 아래면 법선을 섞는다
    V_, N0 = np.array(V), np.array(N0); key = np.round(V_ * 800).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1); od = np.argsort(inv, kind='stable'); cut = np.r_[0, np.nonzero(np.diff(inv[od]))[0] + 1, len(od)]; un = N0 / (np.linalg.norm(N0, axis=1, keepdims=True) + 1e-12); NS = un.copy()
    for a, b in zip(cut[:-1], cut[1:]):
        if b - a < 2 or b - a > 60: continue
        g = od[a:b]; w = (un[g] @ un[g].T) > .6; s = w @ N0[g]; NS[g] = s / (np.linalg.norm(s, axis=1, keepdims=True) + 1e-12)
    me = bpy.data.meshes.new('arch'); me.from_pydata(V, [], F); o = bpy.data.objects.new('arch', me); bpy.context.scene.collection.objects.link(o); [me.materials.append(bpy.data.materials.new('ARC-' + m)) for m in S.MATS]; me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', [True] * len(F)); a = me.uv_layers.new(name='UVMap'); a.data.foreach_set('uv', np.array(U0, np.float32).ravel()); a = me.uv_layers.new(name='LM'); a.data.foreach_set('uv', np.array(U1, np.float32).ravel()); a = me.attributes.new('isl', 'INT', 'FACE'); a.data.foreach_set('value', IS); me.normals_split_custom_set([tuple(n) for n in NS])
    for i, (n, x, y, z, r, s) in enumerate(PUT):
        b = lib[n]; q = bpy.data.objects.new(f'P{i:03d}-{n}', b.data); bpy.context.scene.collection.objects.link(q); c = Matrix.Rotation(radians(90), 4, 'X') @ Matrix.Translation((0, 0, -max(v[2] for v in b.bound_box) / 2)) if n == 'old_tyre' else Matrix.Identity(4); q.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(r), 4, 'Z') @ Matrix.Scale(s, 4) @ c
    for b in lib.values(): b.hide_render = True; b.hide_set(True); b.location = (0, 0, -500)
    sc = bpy.context.scene; sc['lights'] = json.dumps(S.LIGHTS); sc['zones'] = json.dumps(ZONES); sc['map'] = 'village'; sc['flood'] = json.dumps([.6, 2.]); bpy.ops.wm.save_as_mainfile(filepath=out_path); print('삼각형', sum(len(f) - 2 for f in F), '+ 소품', sum(sum(len(p.vertices) - 2 for p in lib[n].data.polygons) for n, *_ in PUT), '점', len(V))


if __name__ == '__main__': assemble(*sys.argv[1:3])
