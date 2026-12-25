"""병종마다 다른 차림. soldier.py 가 몸과 기본 장비를 지은 뒤 이것을 부른다. 부품마다 이름을 달고, 병종은 부품 이름의 묶음(OUT)이다.
참고한 특징: 폭발물 처리복은 목깃이 높아 투구와 겹치고 가슴·목·사타구니 판이 한 벌이다. 저격수 두건은 어깨까지 덮고 삼베 가닥을 묶는다. 방독면은 넓은 안경알, 코 앞 배기구, 볼의 정화통.
실제 회사나 나라의 표시는 넣지 않는다"""
import numpy as np, mh; from math import sin, cos, pi, radians
from rig import B, nz; from soldier import rbox, tube, decim, NK, M, K as KS; from scipy.spatial import cKDTree; from mathutils import Vector
D = pi / 180
BASE_ON = ['base', 'hip', 'bala']                                                    # 맨몸의 가림은 이것만 입고 잰다: 조끼가 없는 병종의 가슴이 까매지지 않게
BODY = ['base', 'pc', 'mags', 'admin', 'radio', 'util', 'hyd', 'belt', 'beltp', 'holster', 'knee']; HELM = ['helm', 'strap', 'ears']
OUT = dict(
    rifle=[BODY + HELM + ['bala', 'gogg'], BODY + HELM + ['slit', 'gup']],
    m4=[BODY + HELM + ['faceA', 'spec', 'scarf', 'bib'], BODY + HELM + ['faceB', 'beard', 'scarf', 'bib', 'gup']],
    smg=[['base', 'rig', 'belt', 'beltp', 'knee', 'faceB', 'gait', 'cap', 'phone'], ['base', 'rig', 'belt', 'holster', 'knee', 'faceA', 'gait', 'cap', 'phone', 'spec']],
    shot=[['base', 'pc', 'shells', 'pauld', 'fguard', 'belt', 'beltp', 'knee', 'bala', 'gas', 'helm', 'strap']],
    sniper=[['base', 'belt', 'holster', 'knee', 'cape', 'hood', 'slit']],
    heavy=[['base', 'htorso', 'collar', 'pauld', 'fguard', 'groin', 'thighp', 'shinp', 'knee', 'belt', 'bala', 'hhelm', 'visor']],
    shield=[['base', 'pc', 'admin', 'pauld', 'fguard', 'belt', 'holster', 'knee', 'shinp', 'bala', 'helm', 'strap', 'fvis']],
    boss=[['base', 'pc', 'mags', 'admin', 'coat', 'belt', 'rpack', 'holster', 'knee', 'bala', 'mask', 'helm', 'ears']],
    vip=[['base', 'coat', 'faceA', 'spec', 'scarf', 'hat']],                              # 표적: 갑옷도 투구도 없이 밝은 긴 외투에 중절모
    mate1=[BODY + HELM + ['faceA', 'scarf', 'bib', 'gup', 'band']],
    mate2=[['base', 'pc', 'mags', 'util', 'belt', 'beltp', 'knee', 'pack', 'faceB', 'beard', 'scarf', 'bib', 'band', 'helm', 'strap', 'ears', 'spec']],
    mate3=[['base', 'rig', 'belt', 'beltp', 'holster', 'knee', 'slit', 'helm', 'strap', 'ears', 'nvg', 'band']])

for L_ in OUT.values():
    for x_ in L_:
        x_ += ['hip'] + ([] if 'thighp' in x_ or 'coat' in x_ else ['cargo'])


def vn(P, f, seed=0):
    """부드러운 잡음 (-1~1)"""
    P = np.asarray(P, float) * f + seed * 7.31; i = np.floor(P).astype(int); u = P - i; u = u * u * (3 - 2 * u); h = lambda a: (lambda s: s - np.floor(s))(np.sin((a * [127.1, 311.7, 74.7]).sum(-1)) * 43758.5453); s = 0
    for k in range(8): d = np.array([k & 1, k >> 1 & 1, k >> 2 & 1]); s = s + h(i + d) * np.prod(np.where(d, u, 1 - u), -1)
    return s * 2 - 1
def quads(r, c, wrap=False): return [(i * c + j, i * c + (j + 1) % c, (i + 1) * c + (j + 1) % c, (i + 1) * c + j) for i in range(r - 1) for j in range(c if wrap else c - 1)]
def lathe(prof, seg=20, cap=True):
    """prof: (반지름, z) 목록을 z 축으로 돌린다"""
    V = [[r * cos(2 * pi * j / seg), r * sin(2 * pi * j / seg), z] for r, z in prof for j in range(seg)]; F = quads(len(prof), seg, True)
    if cap: F += [tuple(range(seg))[::-1], tuple(range((len(prof) - 1) * seg, len(prof) * seg))]
    return np.array(V), F
def aim(V, p, d, up=(0, 1, 0)): d = nz(np.array(d, float)); x = nz(np.cross(up, d)); return V @ np.stack([x, np.cross(d, x), d], 1).T + p
def one(*a):
    """뼈와 비율로 한 줄짜리 무게"""
    g = np.zeros(NK)
    for n, w in zip(a[::2], a[1::2]): g[B[n]] = w
    return g


def more(c):
    O, r, P, N, eye, SG, SV, ST, surf, patch, mount, shell, face, hpatch, ra, c0 = (getattr(c, k) for k in 'O r P N eye SG SV ST surf patch mount shell face hpatch ra c0'.split()); J = lambda n: r.J[B[n]]; TR = cKDTree(SV)
    def mod(n): O.mod = n
    def cloth(V, k=14):
        """가까운 옷의 무게를 고르게 물려받는다"""
        d, i = TR.query(V, k); w = 1 / (d + .012); w /= w.sum(1, keepdims=True); g = (SG[i] * w[..., None]).sum(1); return g / g.sum(1, keepdims=True)
    def grid(G, m, W, wrap=False, x=None, U=None):
        G = np.asarray(G, float); R, C_ = G.shape[:2]; V = G.reshape(-1, 3); O.add(V, quads(R, C_, wrap), m, np.tile(W, (len(V), 1)) if np.ndim(W) == 1 else W(V) if callable(W) else W, U, None, x)
    def thin(V, F, m, W, k): v, f, w = decim(V, F, W, k); O.add(v, f, m, w)
    def pipe(L, rad, m, W, seg=6, flat=1.): V, F = tube(L, rad, seg, flat); O.add(V, F, m, np.tile(W, (len(V), 1)) if np.ndim(W) == 1 else W if isinstance(W, str) else W(V))
    def limb(p0, p1, ref, t0, t1, a0, a1, th, m, W, nx=12, ny=8, rim=.18, rmax=.14, trim=None):
        """팔다리를 따라 붙는 휘어진 판"""
        ax = p1 - p0; L = np.linalg.norm(ax); ax = ax / L; u = nz(np.array(ref, float) - ax * (np.array(ref, float) @ ax)); v = np.cross(ax, u); G = []
        for b in range(ny + 2):
            t = t0 + (t1 - t0) * np.clip((b - 1) / (ny - 1), 0, 1); row = []
            for a in range(nx + 2):
                s = np.clip((a - 1) / (nx - 1), 0, 1); an = (a0 + (a1 - a0) * s) * D; d = u * cos(an) + v * sin(an); o = p0 + ax * L * t; h = ST.ray_cast(Vector(o + d * .24), Vector(-d), .24); rr = min(.24 - h[3] if h[0] is not None else .06, rmax); q = np.clip((t - t0) / (t1 - t0), 0, 1); k = min(1., min(s, 1 - s) * 2 / rim, min(q, 1 - q) * 2 / rim) if rim else 1.; e = a in (0, nx + 1) or b in (0, ny + 1); row.append(o + d * (rr + (0 if e else th * (.45 + .55 * np.sqrt(max(0, 1 - (1 - k) ** 2))))))
            G.append(row)
        G = np.array(G)
        for _ in range(2): G[1:-1, 1:-1] = G[1:-1, 1:-1] * .5 + (G[:-2, 1:-1] + G[2:, 1:-1] + G[1:-1, :-2] + G[1:-1, 2:]) * .125                                # 옷 주름을 따라 울지 않게 편다
        grid(G, m, W)
        if trim is None and m == 'plate': q = np.concatenate([G[1, 1:-1], G[1:-1, -2][1:], G[-2, 1:-1][::-1][1:], G[1:-1, 1][::-1][1:-1]]); pipe(list(q) + [q[0]], .0042, 'web', W, 4)
    # ── 얼굴
    FB, FU, uv, reg = mh.faces(); uv = uv.copy(); px = np.stack([(uv[:, 0] * 2048 - 1280) / 768, ((1 - uv[:, 1]) * 2048 - 340) / 1420], 1); head = np.asarray(c.hd) & (reg < 255); fin = ((px[FU] > .0) & (px[FU] < 1.)).all((1, 2)); FH = np.nonzero(head[FB].all(1) & fin & ~((P[FB][..., 1].max(1) < 1.650) & (P[FB].mean(1)[:, 2] < .072 + (1.622 - P[FB][..., 1].max(1)) * .5)))[0]; print('얼굴 면', len(FH), '빠진 머리 면', int((head[FB].all(1) & ~fin & (P[FB][..., 1].min(1) > 1.66)).sum()))   # 목은 목도리가 가린다
    def skinface(tag, mix, inner=None):
        Q = mh.male(.62, .6, mix); Q[:, 1] -= mh.male(.62, .6)[:, 1].min(); Q *= KS; Q = P + np.clip(Q - P, -.03, .03); j = mh.joints(Q); fs = FH if inner is None else np.array([f for f in FH if inner(Q[FB[f]]).all()]); key, inv = np.unique(np.stack([FB[fs].ravel(), FU[fs].ravel()], 1), axis=0, return_inverse=True); vi, ti = key[:, 0], key[:, 1]; U = np.stack([px[ti, 0], 1 - px[ti, 1]], 1); V = Q[vi]; bw = beard(V); O.add(V, inv.reshape(-1, 4), 'skin', c.W[vi], U, None, bw)
        for s in 'LR':                                                                             # 눈알: uv.x 는 눈동자 가운데에서 벌어진 각도
            e0, e1 = j['eye.' + s][0], j['eye.' + s][1]; R_ = .0137; cz = e0[2] + .0018; an = np.array([0, .12, .24, .36, .44, .52, .72, .95, 1.25, 1.6]); V = []; U = []
            for a in an:
                for i in range(18): t = 2 * pi * i / 18; V.append([sin(a) * cos(t), sin(a) * sin(t), cos(a)]); U.append([a / 2, 1 - i / 18])
            V = np.array(V) * R_; y = radians(4 if s == 'L' else -4); V = V @ np.array([[cos(y), 0, sin(y)], [0, 1, 0], [-sin(y), 0, cos(y)]]).T + [e0[0], e0[1] + .0002, cz]; O.add(V, quads(len(an), 18, True), 'eye', 'head', np.array(U))
        return Q, fs, vi, inv, bw
    ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    def beard(V):
        x, y, z = np.abs(V[:, 0]), V[:, 1], V[:, 2]; line = 1.644 + np.clip(x - .030, 0, 1) * .75; jaw = ss(line + .006, line - .006, y) * ss(1.584, 1.600, y) * ss(.026, .048, z); side = ss(.060, .066, x) * ss(.030, .040, z) * ss(.082, .070, z) * ss(1.728, 1.712, y) * ss(1.60, 1.62, y); el = lambda cy, rx, ry: np.hypot(x / rx, (y - cy) / ry); lip = ss(1.12, .92, el(1.6475, .0270, .0112)) * ss(.125, .135, z); mus = ss(1.10, .95, el(1.6480, .0400, .0225)) * ss(1.6735, 1.6695, y) * ss(.110, .125, z); return np.clip(np.maximum(np.maximum(jaw, side * .9), mus) * (1 - lip), 0, 1)
    LID = {f'expression/units/caucasian/{k}': w for s in ('left', 'right') for k, w in ((f'eye-{s}-slit', .10), (f'eye-{s}-closure', .10), (f'eyebrows-{s}-down', .60))}
    mod('faceA'); skinface('A', {**LID, 'nose/nose-hump-incr': .35, 'chin/chin-width-incr': .4, 'head/head-square': .4, 'cheek/l-cheek-volume-decr': .5, 'cheek/r-cheek-volume-decr': .5, 'nose/nose-scale-horiz-incr': .2, 'head/head-age-incr': .25})
    mod('faceB'); Q, fs, vi, inv, bw = skinface('B', {**LID, 'head/head-oval': .5, 'cheek/l-cheek-bones-incr': .5, 'cheek/r-cheek-bones-incr': .5, 'nose/nose-width2-incr': .5, 'nose/nose-scale-depth-decr': .3, 'eyes/l-eye-bag-incr': .4, 'eyes/r-eye-bag-incr': .4, 'chin/chin-height-incr': .3, 'mouth/mouth-scale-horiz-incr': .2})
    mod('beard'); hot = bw > .22; keep = hot[inv.reshape(-1, 4)].all(1); u, ix = np.unique(inv.reshape(-1, 4)[keep], return_inverse=True); n = N[vi][u]; V0 = Q[vi][u]; ln = (.007 + .013 * ss(1.640, 1.605, V0[:, 1]) * ss(.04, .10, V0[:, 2])) * (.35 + .65 * bw[u]); key = np.stack([np.arctan2(V0[:, 0], V0[:, 2] - .03) * .16 + .5, V0[:, 1] - 1.2], 1)
    for k in range(1, 5): h = k / 4; O.add(V0 + (n * .8 + np.array([0, -.75 * h, .12]))* (ln * h)[:, None], ix.reshape(-1, 4), 'hair', c.W[vi[u]], key, None, np.full(len(u), h))
    # 두건과 눈구멍: 살은 눈 둘레만
    box_ = lambda V, m: (np.abs(V[:, 0]) < .064 + m) & (V[:, 1] > eye[1] - .019 - m) & (V[:, 1] < eye[1] + .021 + m) & (V[:, 2] > .07); mod('slit'); skinface('A', LID, lambda V: box_(V, .016)); hv, hf = c.headV, c.headF; k = ~np.array([box_(hv[f], .0).any() for f in hf]) & (hv[hf][..., 1] < eye[1] + .074).all(1); u, ix = np.unique(hf[k], return_inverse=True); v_, f_, w_ = decim(hv[u], ix.reshape(-1, 4), c.W[c.u_head][u], .5); O.add(v_, f_, 'knit', w_)
    L = [face(t * D, eye[1] + y, .0050) for t, y in [(a, .0235 - .006 * (abs(a) / 40) ** 3) for a in np.linspace(-40, 40, 17)] + [(46, .006), (47, -.004)] + [(a, -.0225 + .010 * np.exp(-(a / 8) ** 2) + .004 * (abs(a) / 40) ** 3) for a in np.linspace(40, -40, 17)] + [(-47, -.004), (-46, .006)]]; pipe(L + [L[0]], .0042, 'knit', one('head', 1), 6, .7)
    # ── 목도리와 얼굴 가리개
    mod('scarf'); rs = np.random.RandomState(8)
    for y, ro, rad, tl in ((1.602, .074, .0165, .012), (1.578, .088, .021, .026), (1.553, .104, .021, .040)):
        L = []
        for i in range(29): t = 2 * pi * i / 28; L.append([sin(t) * ro, y - tl * max(0, cos(t)) + .006 * sin(3 * t + y * 90), .010 + cos(t) * (ro + .004)])
        V, F = tube(L, rad, 10); q = np.array([np.array(L)[k // 10] for k in range(len(V))]); V = q + (V - q) * (1 + .35 * vn(V, 60, 1)[:, None]); g = np.tile(one('neck', .55, 'chest', .45), (len(V), 1)); O.add(V, F, 'knit', g)
    mod('bib'); G = [[(lambda p: p + np.array([0, 0, .014 + .012 * vn(np.array([p]), 26, 3)[0] + .010 * sin(a * 9 + b)]))(surf(t * D, 1.555 - .125 * b / 7 * (1 - (abs(t) / 48) ** 1.6), .034 * min(1, b / 2))) for t, a in zip(np.linspace(-46, 46, 17), range(17))] for b in range(8)]; grid(G, 'knit', c.tw(np.array(G).reshape(-1, 3)))
    mod('gait'); ed = lambda V: eye[1] - .013 - np.clip(np.abs(V[:, 0]) - .012, 0, 1) * .16 - .010 * (np.abs(V[:, 0]) < .012); hvv = hv + 0; k = np.array([(hv[f][:, 1] < ed(hv[f]) + .004).all() for f in hf]); u, ix = np.unique(hf[k], return_inverse=True); v = hv[u]; n = nz_all(v - np.array([0, 1, 0]) * v[:, 1:2] - [0, 0, .035] * np.ones_like(v)); fo = ss(1.655, 1.60, v[:, 1]); v = v + n * (.004 + .004 * fo + (.0025 + .004 * fo) * np.sin(v[:, 1] * 210 + 1.6 * np.sin(np.arctan2(v[:, 0], v[:, 2]) * 2.5)))[:, None]; thin(v, ix.reshape(-1, 4), 'knit', c.W[c.u_head][u], .46)
    L = [face(t * D, eye[1] - .012 - .010 * np.exp(-(t / 9) ** 2) - np.clip(abs(sin(t * D)) * .085 - .012, 0, 1) * .16, .0075) for t in np.linspace(-100, 100, 29)]; pipe(L, .0040, 'knit', one('head', 1), 6, .8)
    for y, ro, rad in ((1.590, .078, .017), (1.563, .092, .020)):
        L = [[sin(t) * ro, y - .016 * max(0, cos(t)) + .005 * sin(2 * t + y * 70), .011 + cos(t) * (ro + .003)] for t in np.linspace(0, 2 * pi, 29)]; V, F = tube(L, rad, 9); q = np.array([L[k // 9] for k in range(len(V))]); O.add(q + (V - q) * (1 + .3 * vn(V, 55, 2)[:, None]), F, 'knit', np.tile(one('neck', .6, 'chest', .4), (len(V), 1)))
    # ── 모자(챙 달린 천 모자)와 귀마개
    mod('cap'); rc = ra - np.array([.021, .024, .015]) + np.array([.0085, .012, .0095]); H1 = one('head', 1)
    def cs(az, h, off=0.): a = min(h, 1.) * pi / 2; s_, c_ = sin(a) ** .86, cos(a) ** .92; f = max(0, cos(az)); return c0 + np.array([sin(az) * s_ * (rc[0] + off), c_ * (rc[1] + off + .006 * f) - max(0, h - 1) * .10, cos(az) * s_ * (rc[2] + off + .004 * f)])
    lowr = lambda az: 1.02 + .10 * (.5 - .5 * cos(az)); G = [[cs(2 * pi * j / 40, max(.001, lowr(2 * pi * j / 40) * b / 11), .0012 * (abs(sin(3 * (2 * pi * j / 40))) < .12) * -1) for j in range(40)] for b in range(12)]; grid(G, 'patch', H1, True); pipe([cs(2 * pi * j / 40, lowr(2 * pi * j / 40), .001) for j in range(41)], .0032, 'patch', H1); V, F = lathe([(.001, .004), (.006, .0035), (.0075, 0)], 10); O.add(aim(V, cs(0, .001) + [0, .001, 0], (0, 1, 0), (0, 0, 1)), F, 'patch', 'head')
    for e in (0, -.0035):
        G = []
        for b in range(7):
            s = b / 6; G.append([(lambda a, p: p + np.array([sin(a) * .55, 0, cos(a)]) * .064 * s * cos(a * .80) ** .5 + [0, -.006 * s - .012 * s * s - .026 * sin(a) ** 2 * (.30 + .70 * s) + .009 + e, 0])(az, cs(az, 1.0, .001)) for az in np.linspace(-58, 58, 17) * D])
        grid(G, 'patch', H1)
    pipe(G[-1] + np.array([0, .0018, 0]), .0024, 'patch', H1)
    # ── 중절모: 앞이 눌린 높은 통, 살짝 말린 챙, 어두운 띠 (표적)
    mod('hat'); hy = c0[1] + .012; tilt = lambda G: (np.asarray(G) - [0, hy, c0[2]]) @ np.array([[1, 0, 0], [0, cos(-.07), -sin(-.07)], [0, sin(-.07), cos(-.07)]]).T + [0, hy, c0[2]]; ell = lambda a, k, y: np.array([sin(a) * (rc[0] + .003) * k, y, c0[2] + cos(a) * (rc[2] + .004) * k]); A = [2 * pi * i / 36 for i in range(36)]
    def crown(a, t): k = 1 - .055 * t - .10 * max(0, cos(a)) ** 3 * t * t * .9 - .05 * max(0, t - .80) * 5; return ell(a, k, hy + .116 * t + .010 * t * cos(a))
    G = [[crown(a, t) for a in A] for t in np.linspace(0, .92, 7)] + [[(lambda p, d: p + [0, .006 - .030 * d, 0])(ell(a, .84 * s, hy + .110 + .010 * cos(a) * s), max(0, 1 - abs(sin(a)) * s * 1.7) * (1 - s ** 6)) for a in A] for s in (.96, .80, .60, .40, .20, .02)]; grid(tilt(G), 'patch', H1, True); grid(tilt([[ell(a, 1.012, hy + y) for a in A] for y in (.000, .004, .026, .029)]), 'web', H1, True)
    br = lambda a, s, e: ell(a, 1 + .60 * s, hy + .004 + .020 * s * s * abs(sin(a)) ** 1.5 - .012 * s * max(0, cos(a)) + e); grid(tilt([[br(a, s, .0014) for a in A] for s in np.linspace(-.02, 1, 5)]), 'patch', H1, True); grid(tilt([[br(a, s, -.0014) for a in A] for s in np.linspace(1, -.02, 5)]), 'patch', H1, True); pipe(tilt([br(a, 1, 0) for a in A + [A[0]]]), .0024, 'patch', H1, 5)
    mod('phone')
    for s in (1, -1):
        e = face(s * 92 * D, eye[1] - .012, .0); V, F = rbox(.036, .076, .062, .015, 3); O.add(V + [e[0] + s * .012, e[1], e[2]], F, 'plastic', 'head'); V, F = rbox(.007, .046, .036, .003, 1); O.add(V + [e[0] + s * .031, e[1], e[2]], F, 'patch', 'head')
    e = face(92 * D, eye[1] - .012, 0); L = [[cos(t) * (e[0] + .020), e[1] + .028 + sin(t) * (c0[1] + rc[1] + .012 - e[1] - .028), e[2] - .004] for t in np.linspace(0, pi, 21)]; pipe(L, .0075, 'plastic', H1, 6, .45); e = face(-92 * D, eye[1] - .03, .02); pipe([e, e + [.006, -.022, .05], [-.040, eye[1] - .088, .150], [-.014, eye[1] - .088, .172]], .0028, 'plastic', H1); V, F = rbox(.016, .010, .012, .004, 2); O.add(V + [-.012, eye[1] - .088, .174], F, 'plastic', 'head')
    # ── 색안경
    mod('spec'); G = [[face(t * D, eye[1] + .004 + y, .0) * [1.05, 1, 1] for t in np.linspace(-66, 66, 25)] for y in (0,)]; tt = np.linspace(-64, 64, 25) * D; zf = max(face(0, eye[1] + .014, 0)[2], face(20 * D, eye[1], 0)[2]) + .008; cur = lambda t: np.array([sin(t) * .079, 0, zf - .066 + cos(t) * .066]); G = [[cur(t) + [0, eye[1] + .001 + yy * (.0185 - .004 * abs(t / tt[-1]) ** 2) + (.0135 * np.exp(-(t / .13) ** 2) if yy < 0 else 0) * -yy, -.0025 * yy * yy] for t in tt] for yy in np.linspace(-1, 1, 6)]; grid(G, 'lens', H1); pipe([g + np.array([0, .0008, 0]) for g in G[-1]], .0021, 'plastic', H1)
    for s in (0, -1): a = np.array(G[3][s]); sg = np.sign(a[0]); pipe([a, a + [sg * .003, .002, -.03], [sg * .078, a[1] + .002, .030]], .0024, 'plastic', H1)
    # ── 방독면
    mod('gas'); az = lambda v: np.arctan2(v[:, 0], v[:, 2] - c0[2]); k = np.array([((np.abs(az(hv[f])) < 74 * D) & (hv[f][:, 1] > eye[1] - .118) & (hv[f][:, 1] < eye[1] + .046)).all() for f in hf]); u, ix = np.unique(hf[k], return_inverse=True); v = hv[u]; n = nz_all(v - [0, eye[1] - .03, c0[2] - .02]); thin(v + n * .0095, ix.reshape(-1, 4), 'boot', c.W[c.u_head][u], .34)
    rim_ = [face(t * D, eye[1] + .046 - .012 * (t / 74) ** 2, .010) for t in np.linspace(-72, 72, 21)] + [face(74 * D, y, .010) for y in np.linspace(eye[1] + .02, eye[1] - .07, 7)] + [face(t * D, eye[1] - .110 + .035 * (abs(t) / 74) ** 3, .010) for t in np.linspace(66, -66, 19)] + [face(-74 * D, y, .010) for y in np.linspace(eye[1] - .07, eye[1] + .02, 7)]; pipe(rim_ + [rim_[0]], .0065, 'boot', H1)
    for s in (1, -1):
        cn = np.array([s * .0335, eye[1] + .001, face(s * 14 * D, eye[1] + .012, 0)[2] + .012]); d = nz(np.array([s * .36, .03, 1.])); G = []; E = lambda t, k, z: aim(np.array([[cos(t) * .0285 * k * (1 + .10 * cos(t) * s), sin(t) * .0245 * k, z]]), cn, d)[0]
        G = [[E(t, k, .006 * (1 - k * k)) for t in np.linspace(0, 2 * pi, 25)[:-1]] for k in (.02, .35, .7, 1.)]; grid(G, 'lens', H1, True); pipe([E(t, 1.05, .0) for t in np.linspace(0, 2 * pi, 25)], .0048, 'metal', H1); V, F = lathe([(.030, -.020), (.032, -.004), (.030, .001)], 24, False); O.add(aim(V * [1, .86, 1], cn, d), F, 'boot', 'head')
        q = np.array([s * .050, eye[1] - .078, face(s * 32 * D, eye[1] - .075, 0)[2] + .002]); d = nz(np.array([s * .80, -.34, .62])); V, F = lathe([(.022, -.014), (.022, .008), (.034, .009), (.0415, .012), (.0415, .018), (.0400, .019), (.0400, .023), (.0415, .024), (.0415, .032), (.038, .036), (.030, .0365), (.029, .034), (.001, .034)], 20); O.add(aim(V, q, d), F, 'metal', 'head'); V, F = lathe([(.012, .0342), (.012, .037), (.001, .037)], 14); O.add(aim(V, q, d), F, 'plastic', 'head')
        for y in (eye[1] + .030, eye[1] - .035): pipe([face(s * t * D, y + .0006 * (t - 72) * (1 if y > eye[1] else .5), .008) for t in np.linspace(70, 176, 12)], .009, 'web', H1, 6, .25)
    q = np.array([0, eye[1] - .073, face(0, eye[1] - .070, 0)[2] - .002]); V, F = lathe([(.030, -.012), (.030, .010), (.026, .016), (.026, .024), (.0225, .027), (.0215, .025), (.001, .025)], 22); O.add(aim(V, q, (0, -.30, 1)), F, 'boot', 'head')
    for i in range(5): V, F = rbox(.034 if abs(i - 2) < 2 else .022, .0026, .004, .001, 1); O.add(aim(V + [0, (i - 2) * .0075, .0262], q, (0, -.30, 1)), F, 'metal', 'head')
    # ── 큰 투구와 쇠 가리개
    mod('hhelm'); r2 = ra + np.array([.016, .014, .020]); c2 = c0 + [0, .002, -.004]
    def big(az, h, off=0.): a = min(h, 1.) * pi / 2; s_, c_ = sin(a) ** .90, cos(a) ** .92; return c2 + np.array([sin(az) * s_ * (r2[0] + off), c_ * (r2[1] + off) - max(0, h - 1) * .16, cos(az) * s_ * (r2[2] + off)])
    rim2 = lambda a: np.interp(abs((a + pi) % (2 * pi) - pi) / D, [0, 52, 62, 72, 100, 180], [.86, .88, 1.15, 1.46, 1.50, 1.56]); na = 56; A = [2 * pi * i / na for i in range(na)]; grid([[big(a, max(.001, rim2(a) * b / 15)) for a in A] for b in range(16)] + [[big(a, rim2(a) - .02, -.012) for a in A]], 'helmet', H1, True); pipe([big(a, rim2(a), -.001) for a in A + [A[0]]], .0062, 'plastic', H1)
    for s in (1, -1): V, F = lathe([(.001, .012), (.013, .012), (.020, .010), (.023, .004), (.023, -.006)], 20); O.add(aim(V, big(s * 80 * D, 1.02, .004), (s, 0, .12)), F, 'metal', 'head'); V, F = lathe([(.001, .0145), (.006, .0145), (.0065, .011)], 8); O.add(aim(V, big(s * 80 * D, 1.02, .004), (s, 0, .12)), F, 'plastic', 'head')
    grid([[big(a, h, .006 if 0 < i < 4 else -.002) for a in np.linspace(-pi * .98, pi * .98, 45)] for i, h in enumerate((.52, .525, .56, .595, .60))], 'web', H1)
    mod('visor'); vs = lambda t, y, off=0.: np.array([sin(t) * (r2[0] + .015 + off), y, c2[2] + cos(t) * (r2[2] + .022 + off) - .10 * max(0, eye[1] - .04 - y)]); wy0, wy1, wt = eye[1] - .016, eye[1] + .020, 40 * D; yt, yb = eye[1] + .062, eye[1] - .150; ybf = lambda t: yb + .055 * (abs(t) / (68 * D)) ** 2.4; T1 = 68 * D
    def vp(t0, t1, y0, y1, m, nx, ny, off=0.): f0 = y0 if callable(y0) else (lambda t: y0); f1 = y1 if callable(y1) else (lambda t: y1); grid([[vs(t, f0(t) + (f1(t) - f0(t)) * b / ny, off) for t in np.linspace(t0, t1, nx + 1)] for b in range(ny + 1)], m, H1)
    vp(-T1, T1, wy1, yt, 'plate', 24, 3); vp(-T1, T1, ybf, wy0, 'plate', 24, 7); vp(-T1, -wt, wy0, wy1, 'plate', 5, 2); vp(wt, T1, wy0, wy1, 'plate', 5, 2); vp(-wt, wt, wy0, wy1, 'lens', 14, 2, -.007)
    W_ = [vs(t, wy1, .003) for t in np.linspace(-wt, wt, 15)] + [vs(t, wy0, .003) for t in np.linspace(wt, -wt, 15)]; pipe(W_ + [W_[0]], .0045, 'plate', H1); W_ = [vs(t, yt, .001) for t in np.linspace(-T1, T1, 21)] + [vs(T1, y, .001) for y in np.linspace(yt, ybf(T1), 6)[1:-1]] + [vs(t, ybf(t), .001) for t in np.linspace(T1, -T1, 21)] + [vs(-T1, y, .001) for y in np.linspace(ybf(T1), yt, 6)[1:-1]]; pipe(W_ + [W_[0]], .0055, 'plate', H1)
    for s in (1, -1):
        for y in (eye[1] - .055, eye[1] + .042): V, F = lathe([(.001, .004), (.004, .0035), (.0055, 0)], 8); O.add(aim(V, vs(s * 58 * D, y, .001), (s * .85, 0, .5)), F, 'metal', 'head')
        pipe([vs(s * 60 * D, eye[1] + .030, .004), big(s * 74 * D, 1.0, .010), big(s * 80 * D, 1.02, .012)], .011, 'metal', H1, 6, .4)
    V, F = rbox(.030, .010, .014, .004, 2); O.add(V + vs(0, ybf(0) + .012, .006), F, 'metal', 'head')
    # 넓고 투명한 얼굴 가리개 (방패병)
    mod('fvis'); fv = lambda t, y, o=0.: np.array([sin(t) * (ra[0] + .014 + o), y, c0[2] + cos(t) * (ra[2] + .026 + o) + .012 * sin((y - eye[1] + .05) * 9)]); y0, y1 = eye[1] - .112, eye[1] + .056; low = lambda t: y0 + .040 * (abs(t) / 1.25) ** 3; G = [[fv(t, low(t) + (y1 - low(t)) * b / 7) for t in np.linspace(-72, 72, 23) * D] for b in range(8)]; mod('glass'); grid(G, 'lens', H1); mod('fvis'); q = [g for g in G[0]] + [G[b][-1] for b in range(1, 7)] + G[-1][::-1] + [G[b][0] for b in range(6, 0, -1)]; pipe(q + [q[0]], .0042, 'plastic', H1); grid([[fv(t, y1 + dy, o) for t in np.linspace(-78, 78, 23) * D] for dy, o in ((-.016, .002), (-.014, .008), (.012, .008), (.016, -.012))], 'plastic', H1)
    for s in (1, -1): V, F = lathe([(.001, .010), (.014, .010), (.017, .006), (.017, -.010)], 16); O.add(aim(V, fv(s * 80 * D, y1 - .004, .002), (s, 0, .1)), F, 'plastic', 'head')
    grid([[c0 + np.array([sin(a) * (ra[0] - .004 + .016 * b / 5), -.030 - .105 * b / 5, cos(a) * (ra[2] - .006 + .018 * b / 5)]) for a in np.linspace(112, 248, 15) * D] for b in range(6)], 'vest', lambda V: np.stack([one('head', .7 - .4 * t, 'neck', .3 + .1 * t, 'chest', .3 * t) for t in np.clip((c0[1] - .03 - V[:, 1]) / .105, 0, 1)]))
    # ── 대장의 창백한 가면
    mod('mask'); k = np.array([((np.abs(az(hv[f])) < 70 * D) & (hv[f][:, 1] > eye[1] - .116) & (hv[f][:, 1] < eye[1] + .050)).all() for f in hf]); u, ix = np.unique(hf[k], return_inverse=True); v = hv[u]; n = nz_all(v - [0, eye[1] - .03, c0[2] - .02]); rid = .0045 * ss(.016, .0, np.abs(v[:, 1] - eye[1] - .022 - .10 * (np.abs(v[:, 0]) - .02))) + .004 * ss(.012, 0, np.abs(np.abs(v[:, 0]) - .046 + (eye[1] - .02 - v[:, 1]) * .28)) * ss(eye[1] - .01, eye[1] - .03, v[:, 1]); thin(v + n * (.0100 + rid)[:, None], ix.reshape(-1, 4), 'mask', c.W[c.u_head][u], .44)
    rim_ = [face(t * D, eye[1] + .049 - .010 * (t / 70) ** 2, .0095) for t in np.linspace(-69, 69, 21)] + [face(70 * D, y, .0095) for y in np.linspace(eye[1] + .03, eye[1] - .06, 7)] + [face(t * D, eye[1] - .110 + .035 * (abs(t) / 70) ** 3, .0095) for t in np.linspace(64, -64, 19)] + [face(-70 * D, y, .0095) for y in np.linspace(eye[1] - .06, eye[1] + .03, 7)]; pipe(rim_ + [rim_[0]], .0045, 'mask', H1)
    for s in (1, -1):
        G = [[face(s * t * D, eye[1] + .0015 + yy * (.0088 - .0045 * ((t - 17) / 13) ** 2) + .0018 * (t - 17) / 13, .0128 - .003 * yy * yy) for t in np.linspace(5, 29, 9)] for yy in np.linspace(-1, 1, 5)]; grid(G, 'lens', H1); q = [face(s * t * D, eye[1] + .0015 + yy * (.0100 - .0050 * ((t - 17) / 13) ** 2) + .0018 * (t - 17) / 13, .0135) for yy, L_ in ((1, np.linspace(3.5, 30.5, 9)), (-1, np.linspace(30.5, 3.5, 9))) for t in L_]; pipe(q + [q[0]], .0021, 'mask', H1); pipe([face(s * t * D, eye[1] + .012, .009) for t in np.linspace(68, 176, 12)], .010, 'web', H1, 6, .25)
        for t, y in ((24, -.052), (33, -.052), (42, -.050), (28.5, -.064), (37.5, -.063), (33, -.076), (5, -.074), (5, -.084)): V, F = lathe([(.0030, -.001), (.0030, .0012), (.001, .0012)], 9); O.add(aim(V, face(s * t * D, eye[1] + y, .0112), (s * sin(t * D), 0, cos(t * D))), F, 'plastic', 'head')
    # ── 머리 위로 올린 보안경, 야간투시경
    mod('gup')
    for v, f, w, m, x, u, g, n0 in zip(list(O.V), list(O.F), list(O.W), list(O.M), list(O.X), list(O.U), list(O.G), np.cumsum([0] + [len(v) for v in O.V])[:-1]):
        if g != 'gogg' or int(m[0]) == M['web']: continue
        q = np.array([0, eye[1] + .004, .150]); a = radians(-34); R = np.array([[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]]); O.add((v - q) @ R.T * [1.12, 1, 1.06] + q + [0, .084, .004], [tuple(t) for t in f - n0], [k for k, i in M.items() if i == int(m[0])][0], w)
    pipe([shell(t, .56, .008) for t in np.linspace(45, 315, 27) * D], .013, 'web', H1, 6, .22)
    mod('nvg'); b = shell(0, .70, .012); V, F = rbox(.034, .040, .022, .005, 2); O.add(V + b, F, 'plastic', 'head'); V, F = rbox(.020, .016, .050, .004, 2); O.add(aim(V, b + [0, .012, .026], (0, .5, 1)), F, 'plastic', 'head'); d = nz(np.array([0, .48, .88])); e = b + [0, .030, .036]; V, F = rbox(.074, .020, .022, .006, 2); O.add(aim(V, e, d), F, 'plastic', 'head')
    for s in (1, -1): V, F = lathe([(.001, -.034), (.0155, -.034), (.0175, -.029), (.0175, -.014), (.0155, -.012), (.0155, .010), (.0185, .013), (.0192, .026), (.0185, .029), (.0165, .029), (.0157, .026)], 18, False); O.add(aim(V, e + [s * .031, 0, 0], d), F, 'plastic', 'head'); V, F = lathe([(.0157, .026), (.011, .0275), (.001, .028)], 18, False); O.add(aim(V, e + [s * .031, 0, 0], d), F, 'lens', 'head')
    # ── 저격수: 두건과 어깨 덮개, 삼베 가닥
    Bk = np.array([0, 0, .012]); LN = lambda az: .235 + .085 * (.5 - .5 * cos(az)) + .05 * abs(sin(az)); na = 72; col = []
    for i in range(na):
        t = 2 * pi * i / na; d = np.array([sin(t), 0, cos(t)]); rho, y, L = .088, 1.602, 0.; C_ = [Bk + d * rho + [0, y, 0]]; full = LN(t) + .022 * sin(i * 2.7) + .016 * sin(i * 5.1 + 1)
        while L < full:
            a = rho + .0085; h = ST.ray_cast(Vector(Bk + d * a + [0, 1.75, 0]), Vector((0, -1, 0)), .75); top = h[0].z * 0 + h[0].y + .016 if h[0] is not None else -9; ny = max(top, y - .030); p = Bk + d * a + [0, ny, 0]; st = np.linalg.norm(p - C_[-1]); L += st; rho = a; y = ny; C_.append(p)
        C_ = np.array(C_); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=1))]); col.append(np.stack([np.interp(np.linspace(0, s[-1], 15), s, C_[:, k]) for k in range(3)], 1))
    G = np.array(col).transpose(1, 0, 2)
    for _ in range(3): G[1:-1] = G[1:-1] * .4 + (np.roll(G, 1, 1) + np.roll(G, -1, 1))[1:-1] * .2 + (G[:-2] + G[2:]) * .1
    s = np.linspace(0, 1, 15)[:, None]; th = np.linspace(0, 2 * pi, na, endpoint=False)[None]; fold = (np.sin(th * 11 + 1.7 * np.sin(th * 3)) * .5 + np.sin(th * 7 + 2 + s * 2) * .5) * .011 * s ** .8; rad = np.stack([np.sin(th[0]), np.zeros(na), np.cos(th[0])], 1)[None]; G = G + rad * (fold + .006)[..., None] + np.array([0, .004, 0]); GC = G; mod('cape'); grid(G, 'coat', cloth, True)
    mod('hood'); hr = ra - np.array([.021, .024, .015]) + np.array([.016, .018, .018])
    def hs(az_, h, off=0.): a = min(h, 1.) * pi / 2; s_, k_ = sin(a) ** .92, cos(a); bk = max(0, -cos(az_)); p = np.array([sin(az_) * s_ * (hr[0] + off), k_ * (hr[1] + off) + .010 * bk * sin(a), cos(az_) * s_ * (hr[2] + off) - .022 * bk * sin(a)]); q = c0 + p; k = max(0, h - 1); return q if k == 0 else q + (np.array([sin(az_) * .098, 1.596, .012 + cos(az_) * .100]) - q) * (3 * k * k - 2 * k ** 3 if k < 1 else 1)
    wh = lambda V: np.stack([one('head', 1 - .75 * t, 'neck', .45 * t, 'chest', .30 * t) for t in ss(1.70, 1.60, V[:, 1])]); wob = lambda G: G + nz_all((G - c0).reshape(-1, 3)).reshape(G.shape) * (.0065 * vn(G.reshape(-1, 3), 21, 4) + .003 * vn(G.reshape(-1, 3), 52, 5)).reshape(G.shape[:2])[..., None]
    of = 44; A = np.linspace(of, 360 - of, 41) * D; G1 = wob(np.array([[hs(a, max(.001, 2 * b / 20)) for a in A] for b in range(21)])); grid(G1, 'coat', wh); A2 = np.linspace(-of, of, 13) * D; G2 = wob(np.array([[hs(a, max(.001, .93 * b / 9), .003) for a in A2] for b in range(10)])); grid(G2, 'coat', wh); pipe(np.concatenate([G2[-1], G1[10:, 0][::1]]), .0055, 'coat', wh, 6, .7); pipe(np.concatenate([G2[-1][::-1][:1], G1[10:, -1][::1]]), .0055, 'coat', wh, 6, .7)
    rs = np.random.RandomState(12)
    def strand(p, n, w, L, wd):
        """삼베 한 가닥: 네 마디로 처지는 얇은 띠"""
        d = nz(n * rs.uniform(.15, .45) + np.array([rs.normal(0, .35), -1., rs.normal(0, .35)])); sd = nz(np.cross(d, n) + rs.normal(0, .3, 3)); V, X = [], []
        for i in range(4): t = i / 3; q = p + d * L * t + np.array([0, -1, 0]) * L * .35 * t * t + n * .010 * sin(t * 3) + sd * rs.normal(0, .004) * t; k = wd * (1 - .72 * t); V += [q - sd * k, q + sd * k]; X += [tone, tone]
        O.add(np.array(V), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)], 'ghil', np.tile(w, (8, 1)), np.array([[.0, 1 - i / 3] if j == 0 else [.05, 1 - i / 3] for i in range(4) for j in range(2)]), None, np.array(X))
    for G_, W_, n_, md in ((GC, cloth, 160, 'cape'), (G1, wh, 70, 'hood'), (G2, wh, 34, 'hood')):
        mod(md); R_, C2 = G_.shape[:2]
        for _ in range(n_): i, j = rs.randint(1 if md == 'cape' else 2, R_ - 1), rs.randint(0, C2 - 1); p = G_[i, j]; n = nz(np.cross(G_[i, (j + 1) % C2] - p, G_[i + 1, j] - p)); n = n if n @ (p - [0, 1.4 if md == 'cape' else 1.7, 0]) > 0 else -n; tone = rs.uniform(); front = md == 'cape' and p[2] > .05 and abs(p[0]) < .2; strand(p + n * .002, n, W_(p[None])[0], rs.uniform(.05, .13) * (.6 if front or G_ is G2 else 1), rs.uniform(.003, .0062))
    # ── 가벼운 가슴 띠 (기관단총)
    mod('rig'); patch(-70 * D, 70 * D, 1.150, 1.275, .011, 'molle', 20, 7, .10); patch(-pi, -66 * D, 1.185, 1.215, .008, 'web', 16, 2, 0); patch(66 * D, pi, 1.185, 1.215, .008, 'web', 16, 2, 0)
    for t in (-45, -21, 3, 27): V, F = rbox(.052, .120, .030, .007, 2, .003); mount(V, F, 'pouch', t * D, 1.205, .028); V, F = rbox(.034, .080, .022, .004, 1); mount(V, F, 'mag', t * D, 1.290, .026); V, F = rbox(.018, .112, .003, .001, 1); mount(V, F, 'web', t * D, 1.222, .0455)
    V, F = rbox(.070, .110, .036, .010, 2, .004); mount(V, F, 'pouch', 55 * D, 1.208, .030)
    def strap(s, wd, th, y0, y1, x0, x1, xt=.098, m='web'):
        a, b = surf(x0 * D * s, y0, th), surf(pi - x1 * D * s, y1, th); top = lambda z: next(np.array(h) for h in (ST.ray_cast(Vector((s * x_, 1.62, z)), Vector((0, -1, 0)), .4)[0] for x_ in (xt, xt - .012, xt - .024, xt - .036, xt - .05)) if h is not None) * [0, 1, 1] + [s * xt, th * .7, 0]; q = [a, (a + top(.03)) / 2, top(.018) + [0, .002, .008], top(-.035), top(-.085) + [0, .001, -.008], (b + top(-.085)) / 2, b]
        for i in (1, 5): z = q[i]; e = surf(np.arctan2(z[0], z[2]), z[1], th); q[i] = e if (e[2] - z[2]) * (1 if i == 1 else -1) > -.02 else z
        C_ = np.array([[np.interp(t, np.linspace(0, 1, 7), [p[k] for p in q]) for k in range(3)] for t in np.linspace(0, 1, 21)]); C_ = np.stack([np.convolve(np.pad(C_[:, k], 1, mode='edge'), [.25, .5, .25], 'valid') for k in range(3)], 1); V = []
        for i, p in enumerate(C_): d = nz(C_[min(i + 1, 20)] - C_[max(i - 1, 0)]); w = np.array([1., 0, 0]); w = nz(w - d * (w @ d)); n = nz(np.cross(d, w)); n = n if n @ (p - [0, 1.35, -.02]) > 0 else -n; V += [p - w * wd - n * .006, p - w * wd * .9 + n * .004, p + w * wd * .9 + n * .004, p + w * wd - n * .006]
        O.add(np.array(V), [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(20) for j in range(3)], m, 'chest')
    for s in (1, -1): strap(s, .019, .010, 1.27, 1.21, 34, 30)
    # ── 산탄총: 가슴의 탄 줄
    mod('shells')
    for y in (1.200, 1.292):
        patch(-37 * D, 37 * D, y - .017, y + .013, .0365, 'web', 14, 2, 0)
        for t in np.linspace(-33, 33, 9): V, F = lathe([(.0108, -.028), (.0108, .018)], 9); q = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); mount(V @ q.T, F, 'hull', t * D, y, .0445); V, F = lathe([(.0110, .018), (.0110, .029), (.0124, .029), (.0124, .031), (.001, .031)], 9); mount(V @ q.T, F, 'metal', t * D, y, .0445)
    V, F = rbox(.110, .060, .030, .010, 2, .005); mount(V, F, 'pouch', 0, 1.385, .046)
    # ── 어깨, 팔뚝, 허벅지, 정강이 판
    for s, k in ((1, 'L'), (-1, 'R')):
        a, f, h = J('arm' + k), J('fore' + k), J('hand' + k); mod('pauld'); ref = (s * .72, .72, 0); wa = one('arm' + k, .80, 'clav' + k, .20); limb(a, f, ref, -.20, .28, -88, 88, .030, 'plate', wa, 14, 8, .20, .125); limb(a, f, ref, .20, .52, -80, 80, .022, 'plate', one('arm' + k, 1), 13, 6, .22, .105); limb(a, f, ref, .46, .74, -72, 72, .015, 'plate', one('arm' + k, 1), 12, 5, .25, .095)
        mod('fguard'); limb(f, h, (s * .7, .7, -.35), .16, .80, -82, 82, .013, 'plate', one('fore' + k, 1), 12, 9, .22, .085); limb(f, h, (s * .7, .7, -.35), -.10, .13, -70, 70, .020, 'plate', one('fore' + k, .6, 'arm' + k, .4), 11, 6, .5, .085)
        for t in (.30, .66): q = f + (h - f) * t; limb(f, h, (s * .7, .7, -.35), t - .035, t + .035, 80, 280, .004, 'web', one('fore' + k, 1), 12, 2, 0, .08)
        t_, n_, o_ = J('thigh' + k), J('shin' + k), J('foot' + k); mod('thighp'); limb(t_, n_, (s * .62, 0, 1), .16, .46, -78, 70, .022, 'plate', one('thigh' + k, 1), 14, 7, .20, .13); limb(t_, n_, (s * .62, 0, 1), .40, .70, -70, 64, .016, 'plate', one('thigh' + k, 1), 13, 7, .20, .12); limb(t_, n_, (0, 0, -1), .30, .36, -110, 110, .004, 'web', one('thigh' + k, 1), 14, 2, 0, .12)
        mod('shinp'); limb(n_, o_, (0, 0, 1), .20, .84, -76, 76, .017, 'plate', one('shin' + k, 1), 12, 10, .20, .10); limb(n_, o_, (0, 0, -1), .34, .40, -112, 112, .004, 'web', one('shin' + k, 1), 12, 2, 0, .10); limb(n_, o_, (0, 0, -1), .66, .72, -112, 112, .004, 'web', one('shin' + k, 1), 12, 2, 0, .10)
        mod('band'); limb(a, f, ref, .30, .52, -180, 180, .0085, 'band', one('arm' + k, 1), 28, 5, .30, .10)
    for s, k in ((1, 'L'), (-1, 'R')):                                                              # 바지 옆주머니와 덮개
        t_, n_ = J('thigh' + k), J('shin' + k); mod('cargo'); limb(t_, n_, (s, 0, .10), .40, .70, -36, 36, .013, 'pants', one('thigh' + k, 1), 9, 7, .22, .12); limb(t_, n_, (s, 0, .10), .385, .485, -38, 38, .018, 'pants', one('thigh' + k, 1), 9, 4, .30, .12)
    mod('band'); hpatch(140 * D, 220 * D, .60, .72, .006, 'band', 9, 3); hpatch(-30 * D, 30 * D, .42, .50, .005, 'band', 8, 3)
    # ── 중장갑 몸통
    mod('htorso'); cut = lambda u: 1.500 - .080 * np.clip((abs(u) - .55) / .45, 0, 1) ** 1.3
    patch(-60 * D, 60 * D, 1.010, 1.165, .044, 'plate', 17, 8, .12); patch(-60 * D, 60 * D, 1.135, 1.310, .053, 'plate', 17, 8, .12); patch(-56 * D, 56 * D, 1.280, cut, .062, 'plate', 18, 11, .12); patch(122 * D, 238 * D, 1.030, 1.260, .044, 'plate', 17, 8, .12); patch(126 * D, 234 * D, 1.225, lambda u: 1.510 - .08 * np.clip((abs(u) - .55) / .45, 0, 1) ** 1.3, .056, 'plate', 18, 11, .12)
    for s in (1, -1):
        patch(s * 54 * D, s * 128 * D, 1.030, 1.300, .034, 'molle', 14, 9, .10); strap(s, .040, .030, 1.475, 1.485, 26, 26, .100, 'vest'); V, F = rbox(.110, .150, .070, .014, 3, .006); mount(V, F, 'pouch', s * 26 * D, 1.075, .078); V, F = rbox(.028, .160, .004, .001, 1); mount(V, F, 'web', s * 26 * D, 1.080, .1175)
        for y in (1.42, 1.355): V, F = lathe([(.001, .005), (.006, .004), (.008, 0)], 8); mount(V, F, 'metal', s * 44 * D, y, .063)
    V, F = rbox(.170, .052, .018, .006, 2, .003); mount(V, F, 'pouch', 0, 1.395, .070)
    mod('collar'); G = []
    for b, (v, o) in enumerate(((0, .0), (.05, .018), (.35, .022), (.70, .022), (.96, .017), (1., .008), (.96, -.002), (.5, -.004), (.0, -.004))):
        row = []
        for i in range(48): t = 2 * pi * i / 48; f = max(0, cos(t)); y0 = 1.500 - .030 * f ** 2 + .012 * abs(sin(t)); y1 = 1.652 - .072 * f ** 1.5; sg = 1 - .10 * (abs(((t / (2 * pi) * 6) % 1) - .5) > .465); rr = .118 + .026 * v; row.append([sin(t) * (rr + .012 + o * sg), y0 + (y1 - y0) * v, -.004 + cos(t) * (rr + .006 + o * sg)])
        G.append(row)
    grid(G, 'vest', one('chest', .85, 'neck', .15), True); pipe([[sin(t) * .158, 1.652 - .072 * max(0, cos(t)) ** 1.5, -.004 + cos(t) * .152] for t in np.linspace(0, 2 * pi, 37)], .0065, 'web', one('chest', .85, 'neck', .15))
    mod('groin'); wg = lambda V: np.stack([one('hips', 1 - .5 * t, 'thighL', .25 * t, 'thighR', .25 * t) for t in np.clip((.96 - V[:, 1]) / .24, 0, 1)])
    for e in (0, 1): zf = surf(0, .965)[2]; G = [[[u * (.108 - .045 * v ** 1.6), .985 - .245 * v, zf + .026 + .030 * v - .040 * u * u + (.018 * np.sqrt(max(0, 1 - max(abs(u), abs(2 * v - 1)) ** 8)) if e else 0)] for u in np.linspace(-1, 1, 11)] for v in np.linspace(0, 1, 9)]; grid(G, 'plate' if e else 'vest', wg)
    # ── 배낭, 무전 배낭과 안테나
    wp = one('chest', .75, 'spine', .25); bz = min(surf(pi, 1.18)[2], surf(pi, 1.38)[2]) - .036; mod('pack')
    for w_, h_, d_, q, R_, pf in ((.290, .400, .150, (0, 1.275, bz - .078), .045, .014), (.270, .090, .165, (0, 1.480, bz - .076), .036, .010), (.200, .200, .050, (0, 1.200, bz - .172), .020, .010), (.060, .220, .110, (.170, 1.215, bz - .070), .020, .008), (.060, .220, .110, (-.170, 1.215, bz - .070), .020, .008)): V, F = rbox(w_, h_, d_, R_, 3, pf); V = V + V * .02 * vn(V, 18, 6)[:, None]; O.add(V @ np.diag([-1, 1, -1]) + q, F, 'pouch', np.tile(wp, (len(V), 1)), np.clip(V[:, :2] / [w_, h_] + .5, .01, .99))
    for s in (1, -1): strap(s, .024, .034, 1.33, 1.40, 40, 28, .112, 'vest'); V, F = rbox(.022, .46, .004, .0015, 1); O.add(V + [s * .085, 1.30, bz - .166], F, 'web', np.tile(wp, (len(V), 1)))
    mod('rpack'); V, F = rbox(.240, .300, .105, .018, 3, .003); O.add(V @ np.diag([-1, 1, -1]) + [0, 1.285, bz - .055], F, 'pouch', np.tile(wp, (len(V), 1)), np.clip(V[:, :2] / [.24, .3] + .5, .01, .99)); V, F = rbox(.225, .050, .095, .008, 2); O.add(V + [0, 1.452, bz - .055], F, 'plastic', np.tile(wp, (len(V), 1)))
    for x in (-.07, -.03, .02): V, F = lathe([(.012, 0), (.012, .012), (.009, .016), (.001, .016)], 12); O.add(aim(V, np.array([x, 1.476, bz - .050]), (0, 1, 0), (0, 0, 1)), F, 'metal', np.tile(wp, (len(V), 1)))
    a0 = np.array([.085, 1.478, bz - .060]); V, F = lathe([(.011, 0), (.011, .030), (.007, .036), (.007, .060)], 12); O.add(aim(V, a0, (0, 1, 0), (0, 0, 1)), F, 'plastic', np.tile(wp, (len(V), 1))); L = [a0 + [.10 * t * t, .06 + .92 * t, -.10 * t * t] for t in np.linspace(0, 1, 9)]; V, F = tube(L, .0042, 6); O.add(V, F, 'plastic', np.tile(wp, (len(V), 1)))
    L = [a0 + [-.16 + .012 * sin(k * 1.9), -.01 + .012 * cos(k * 1.9), .01 + k * .0065] for k in range(18)]; pipe(L, .0036, 'plastic', wp);
    for s in (1, -1): strap(s, .022, .034, 1.33, 1.40, 40, 28, .112, 'web')
    # ── 대장의 긴 겉옷: 치마 자락, 세운 깃, 접은 소매
    mod('coat'); op = 15; na = 57; A = np.linspace(op, 360 - op, na) * D; nb = 14; G = np.zeros((nb, na, 3))
    for b in range(nb):
        v = b / (nb - 1); y = 1.030 - .545 * v
        for i, t in enumerate(A):
            d = np.array([sin(t), 0, cos(t)]); w0 = surf(t, max(y, .90), .0); k = min(1., v * 2.6); w = np.linalg.norm((w0 - [0, w0[1], 0])[[0, 2]]); hc = ST.ray_cast(Vector([d[0] * .5, min(y, 1.0), -.004 + d[2] * .5]), Vector(-d), .5); w = max(w, .5 - hc[3] if hc[0] is not None else 0) if y > .72 else w; hem = np.hypot(sin(t) * .315, cos(t) * (.235 if cos(t) > 0 else .270)); base = max(w + .026 + .016 * v + .022 * ss(.05, .25, v) * ss(-.3, .4, cos(t)), w + (hem - w) * v ** .8); base += (.016 * sin(7 * t + 1.2) + .010 * sin(13 * t + .4)) * v ** 1.1 + .004 * vn(np.array([[t * 3, y * 8, 0]]), 1, 9)[0] * k; G[b, i] = d * base + [0, y + .012 * v * sin(3 * t), -.004]
    def wc(V):
        v = np.clip((1.03 - V[:, 1]) / .545, 0, 1); sl = ss(-.13, .13, V[:, 0]); fr = .62 + .38 * ss(-.10, .04, V[:, 2]); k = ss(0, .34, v) * .92 * fr; g = np.zeros((len(V), NK)); g[:, B['hips']] = 1 - k; g[:, B['thighL']] = k * sl; g[:, B['thighR']] = k * (1 - sl); t = ss(.30, .62, v)[:, None]; return cloth(V, 20) * (1 - t) + g * t                      # 허리와 엉덩이에서는 바지와 똑같이 움직인다
    grid(G, 'coat', wc); pipe(G[-1], .0042, 'coat', wc, 5); [pipe(G[:, j], .0042, 'coat', wc, 5) for j in (0, -1)]; patch(-pi, pi, .992, 1.040, .030, 'coat', 44, 4, .3, mode='belt')
    G = []                                                                                         # 세워 접은 깃
    for v, o, up in ((0, .0, 0), (.4, .004, 0), (1., .012, 0), (1.06, .020, 0), (.75, .030, 0), (.35, .036, 0)):
        G.append([[sin(t) * (.086 + .020 * v + o), 1.520 + .098 * v * (1 - .30 * max(0, cos(t))) - .030 * max(0, cos(t)), .004 + cos(t) * (.080 + .022 * v + o)] for t in np.linspace(24, 336, 41) * D])
    grid(G, 'coat', one('chest', .7, 'neck', .3))
    for s, k in ((1, 'L'), (-1, 'R')): f, h = J('fore' + k), J('hand' + k); limb(f, h, (s, 0, 0), .52, .84, -180, 180, .011, 'coat', one('fore' + k, 1), 22, 5, .25, .075)


def nz_all(V): return V / np.maximum(np.linalg.norm(V, axis=-1, keepdims=True), 1e-9)
