"""공성 거인: 바위 몸에 쇠띠를 두르고 가슴에 화로를 품은 20m 거인. python giant.py 출력.json"""
import sys, numpy as np, forge, rig, cast
from numpy import sin, cos, pi
from forge import M, Mesh, tube, box, lathe, ball, move, one
from rig import B, NB, nz, V, frame, ry, rx, rz
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates, gaussian_filter
K = 11.0                                   # 사람 단위 → 거인
H = lambda x, y, z=0.0: V(x, y, z) * K
J = {'hips': H(0, .80), 'spine': H(0, .92), 'chest': H(0, 1.10), 'neck': H(0, 1.50, .05), 'head': H(0, 1.56, .10)}
for c, s in (('L', 1), ('R', -1)):
    J.update({'clav' + c: H(s * .10, 1.40), 'arm' + c: H(s * .40, 1.40, .0), 'fore' + c: H(s * .62, .98, .02), 'hand' + c: H(s * .76, .47, .10), 'thigh' + c: H(s * .17, .76), 'shin' + c: H(s * .21, .42, .02), 'foot' + c: H(s * .23, .10), 'toe' + c: H(s * .23, .04, .16), 'wpn' + c: H(s * .79, .345, .12)})
J.update(skF=H(0, 1.20, .33), skB=H(0, .8, -.1), skL=H(.17, 1.20, .335), skR=H(-.17, 1.20, .335), cape1=H(0, 1.4, -.2), cape2=H(0, 1.0, -.2), cape3=H(0, .6, -.2))
r = np.random.RandomState(5); NZ = [gaussian_filter(r.rand(40, 40, 40), 0.7, mode='wrap') for _ in range(3)]; NZ = [(n - n.mean()) / n.std() for n in NZ]


def noise(p, f, i=0): return map_coordinates(NZ[i], (p * f).T % 40, order=1, mode='grid-wrap')
def smin(a, b, k): h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def cap(p, a, b, ra, rb): ab = b - a; t = np.clip((p - a) @ ab / (ab @ ab), 0, 1); return np.linalg.norm(p - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t)
def rock(p, c, s, R=None): q = (p - c) @ R if R is not None else p - c; d = np.abs(q) - np.array(s) * 0.78; return np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(1), 0) - min(s) * 0.22


def stone(parts, res, amp=0.35, tris=1500, seed=0, blend=0.35):
    """캡슐과 돌덩이를 이어 붙이고 거칠게 깎는다. parts: ('c', a, b, ra, rb) / ('b', 중심, 반크기, 회전)"""
    P = np.concatenate([np.array([q[1] - q[3], q[1] + q[3], q[2] - q[4], q[2] + q[4]]) if q[0] == 'c' else np.array([q[1] - np.linalg.norm(q[2]), q[1] + np.linalg.norm(q[2])]) for q in parts]); lo, hi = P.min(0) - 0.8, P.max(0) + 0.8; n = np.ceil((hi - lo) / res).astype(int) + 1; g = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * res for i in range(3)], indexing='ij'), -1).reshape(-1, 3); d = None
    for q in parts: e = cap(g, *q[1:]) if q[0] == 'c' else rock(g, *q[1:]); d = e if d is None else smin(d, e, blend)
    big, mid, fin = noise(g + seed * 7.7, 1.1), noise(g + seed * 3.1, 2.9, 1), noise(g + seed, 6.5, 2); ter = np.abs(((g[:, 1] + big * 0.25) * 0.9) % 1 - 0.5); d = d + amp * (0.45 * big + 0.30 * np.abs(mid) + 0.12 * fin) + 0.16 * amp / 0.35 * np.maximum(0, 0.12 - ter) * 6; v, f, _, _ = marching_cubes(d.reshape(n), 0, spacing=(res,) * 3); v = v + lo; import fast_simplification as fs; v, f = fs.simplify(v.astype(np.float32), f[:, ::-1].astype(np.uint32), target_count=tris) if len(f) > tris else (v, f[:, ::-1]); return v.astype(float), f.astype(int)


def crack(v, k, seed=0):
    """불씨가 비치는 금: 세기"""
    n = np.abs(noise(v + seed, 0.62, 1)) + 0.35 * np.abs(noise(v + seed, 1.9, 2)); return np.clip(1 - n / k, 0, 1) if k else np.zeros(len(v))


def build(god=False):
    m = Mesh(); base = forge.rgb('#2c2436' if god else '#5e5560'); dark = forge.rgb('#1a1424' if god else '#3a343f'); iron = M('#c89a4a' if god else '#3b3438', 0.34 if god else 0.45, 1.0, 'metal', tile=0.35); rust = M('#6a3a26', 0.6, 0.8, 'metal', tile=0.35); hot = M('#ff2a3a' if god else '#ff6a1c', 0.6, 0, glow=1.0); rk = M('#ffffff', 0.86, 0, 'rock', tile=0.24)
    def add(bone, parts, tris, glow=0.0, amp=0.35, res=0.30, seed=0, blend=0.35):
        v, f = stone(parts, res, amp, tris, seed, blend); n = noise(v, 0.5)[:, None]; hgt = np.clip((v[:, 1:2] - v[:, 1].min()) / max(1e-6, np.ptp(v[:, 1])), 0, 1); c = base * (0.80 + 0.22 * n) * (0.75 + 0.35 * hgt) + dark * 0.1; k0 = m.N; m.add(v, f, rk, col=np.clip(c, 0.05, 1), skin=one(len(v), B[bone]), crease=42)
        if glow:                                                                                  # 금 간 곳은 용암빛
            vv = m.v[-1]; g = crack(vv, glow, seed) ** 1.5; m.m[-1][:, 3] = g * 0.75; hc = forge.rgb('#ff1f3a' if god else '#ff5a14'); m.c[-1] = m.c[-1] * (1 - g[:, None]) + hc * g[:, None]
    bx = lambda x, y, z, a, b, c, ro=None: ('b', H(x, y, z), V(a, b, c) * K, ro); p = lambda n: J[n]
    add('chest', [bx(0, 1.24, .02, .30, .22, .21), bx(0, 1.40, -.04, .36, .13, .19), bx(.27, 1.40, .02, .13, .15, .17, rz(18)), bx(-.27, 1.40, .02, .13, .15, .17, rz(-18)), bx(.16, 1.13, .13, .12, .10, .12), bx(-.16, 1.13, .13, .12, .10, .12), bx(0, 1.46, .10, .20, .07, .10)], 5200, 0.42, 0.42, 0.33, 1, 0.5)
    add('spine', [bx(0, .97, .01, .20, .12, .155), bx(.10, .93, .06, .10, .08, .10), bx(-.10, .93, .06, .10, .08, .10)], 1500, 0.40, 0.35, 0.32, 2); add('hips', [bx(0, .80, 0, .23, .10, .16), bx(0, .72, .08, .10, .10, .09)], 1400, 0, 0.35, 0.32, 3)
    # 머리: 성벽 같은 이마와 턱
    add('head', [bx(0, 1.67, .13, .135, .115, .13), bx(.055, 1.715, .245, .085, .026, .06, rz(16)), bx(-.055, 1.715, .245, .085, .026, .06, rz(-16)), bx(0, 1.555, .20, .100, .050, .10), bx(0, 1.650, .270, .022, .050, .03), bx(.095, 1.625, .19, .040, .06, .07), bx(-.095, 1.625, .19, .040, .06, .07)], 3000, 0.0, 0.16, 0.17, 4, 0.14)
    for s in (-1, 1): v, f, u = ball((0.027 * K, 0.0125 * K, 0.018 * K), (0, 0, 0), 12); v = move(v, rz(s * 20), H(s * .054, 1.674, .262)); m.add(v, f, hot, u, skin=one(len(v), B['head']))
    for i in range(-3, 4): v, f = box((0.024 * K, 0.04 * K, 0.03 * K), (0, 0, 0), 0.05); m.add(move(v, ry(i * 4), H(i * .040, 1.80, .205 - abs(i) * .014)), f, M('#5a525c', 0.86, 0, 'rock', tile=.3), skin=one(len(v), B['head']), crease=30)   # 총안 모양 볏
    for i in range(5): v, f = box((0.020 * K, 0.028 * K, 0.02 * K), (0, 0, 0), 0.05); m.add(move(v, None, H((i - 2) * .034, 1.592 + .004 * (i % 2), .298 - abs(i - 2) * .008)), f, M('#8a8088', 0.7, 0, 'rock', tile=.4), skin=one(len(v), B['head']), crease=30)
    for c, s in (('L', 1), ('R', -1)):
        a, e, h, w = p('arm' + c), p('fore' + c), p('hand' + c), p('wpn' + c); d = nz(e - a); q = nz(h - e); Ra, Rf = frame(d, V(0, 0, 1)), frame(q, V(0, 0, 1))
        add('arm' + c, [('b', a + d * 0.35 * K * .3, V(.17, .135, .135) * K, Ra), ('b', a + V(s * .02, .055, 0) * K, V(.13, .12, .14) * K, rz(s * 24)), ('c', a, e, .115 * K, .085 * K), ('b', a + d * .30 * K, V(.10, .095, .09) * K, Ra)], 2300, 0.34, 0.36, 0.32, 10 + s)
        add('fore' + c, [('c', e, h, .095 * K, .115 * K), ('b', e + q * .16 * K, V(.13, .12, .12) * K, Rf), ('b', e + q * .34 * K, V(.13, .145, .14) * K, Rf), ('b', e + q * .46 * K, V(.10, .13, .13) * K, Rf), ('b', e, V(.09, .09, .10) * K, Ra)], 2600, 0.40, 0.36, 0.32, 20 + s)
        fw = nz(w - h); Rh = frame(fw, V(0, 0, 1)); parts = [('b', h + fw * .085 * K, V(.105, .125, .13) * K, Rh)]                                 # 주먹
        for i in range(4): parts.append(('b', h + fw * (.175 + .008 * (i % 2)) * K + V(0, 0, (i - 1.5) * .076) * K, V(.055, .10, .031) * K, Rh))
        parts.append(('b', h + fw * .12 * K + V(-s * .11, 0, .06) * K, V(.075, .04, .045) * K, Rh)); add('hand' + c, parts, 2800, 0.30, 0.15, 0.18, 30 + s, 0.05)
        for at, ax, rad, bone in ((e + q * .47 * K, q, .150, 'fore' + c), (e + q * .30 * K, q, .150, 'fore' + c), (a + d * .20 * K, d, .150, 'arm' + c)):                                             # 쇠띠
            X = nz(np.cross(ax, V(0, 0, 1))); Y = np.cross(ax, X); v, f, u = lathe([(rad * K, -.020 * K), (rad * 1.05 * K, -.020 * K), (rad * 1.05 * K, .020 * K), (rad * K, .020 * K)], 20, lambda h_, y: (1 + .05 * cos(3 * h_), 1 + .04 * sin(2 * h_))); m.add(move(v, np.stack([X, ax, Y], 1), at), f, iron, u, skin=one(len(v), B[bone]), crease=35)
            for i in range(8): t = 2 * pi * i / 8; v, f, u = ball(.012 * K, seg=8); m.add(v + at + (X * sin(t) + Y * cos(t)) * rad * 1.06 * K, f, rust, u, skin=one(len(v), B[bone]))
        t, k, fo, to = p('thigh' + c), p('shin' + c), p('foot' + c), p('toe' + c); add('thigh' + c, [('c', t, k, .115 * K, .09 * K), ('b', (t + k) / 2 + V(s * .02, .03, .02) * K, V(.10, .13, .11) * K, None)], 1300, 0, 0.35, 0.34, 40 + s); add('shin' + c, [('c', k, fo, .09 * K, .105 * K), ('b', (k + fo) / 2 + V(0, -.02, .02) * K, V(.10, .15, .11) * K, None), ('b', k + V(0, .0, .06) * K, V(.07, .07, .05) * K, None)], 1500, 0, 0.35, 0.34, 50 + s); add('foot' + c, [('b', fo + V(0, -.045, .05) * K, V(.115, .055, .16) * K, None), ('b', fo + V(.05, -.055, .19) * K, V(.045, .042, .06) * K, None), ('b', fo + V(-.05, -.055, .19) * K, V(.045, .042, .06) * K, None)], 1100, 0, 0.25, 0.30, 60 + s)
    # 가슴의 화로: 쇠테, 창살, 안쪽의 불
    c0 = H(0, 1.215, .20); R = np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1); on = lambda v, f, mt, b='chest', **k: m.add(v, f, mt, skin=one(len(v), B[b]), **k)
    v, f, u = lathe([(.132 * K, -.02 * K), (.132 * K, .125 * K), (.140 * K, .150 * K), (.168 * K, .150 * K), (.172 * K, .11 * K), (.172 * K, -.02 * K)], 28); on(move(v, R, c0), f, iron, uv=u, crease=35); v, f, u = lathe([(.130 * K, .0), (.09 * K, .012 * K), (.001, .03 * K)], 24); on(move(v, R, c0), f, hot, uv=u)
    for i in range(12): t = 2 * pi * i / 12; v, f, u = ball(.013 * K, seg=8); on(v + c0 + R @ V(sin(t) * .154 * K, .152 * K, cos(t) * .154 * K), f, rust, uv=u)
    for s, bn in ((1, 'skL'), (-1, 'skR')):                                                          # 좌우로 열리는 화로 문
        th = np.linspace(-pi / 2, pi / 2, 13); ring = [c0 + R @ V(s * cos(t) * .134 * K, .150 * K, sin(t) * .134 * K) for t in th]; v, f, u = tube(ring, .0085 * K, 7); on(v, f, iron, bn, uv=u)
        for x in (.004, .034, .064, .094, .120): y = np.sqrt(max(0, .134 ** 2 - x * x)); v, f, u = tube([c0 + R @ V(s * x * K, .150 * K, -y * K), c0 + R @ V(s * x * K, .156 * K, 0), c0 + R @ V(s * x * K, .150 * K, y * K)], .0085 * K, 6); on(v, f, iron, bn, uv=u)
        for y in (-.05, .05): v, f, u = tube([c0 + R @ V(0.002 * s * K, .158 * K, y * K), c0 + R @ V(s * np.sqrt(.134 ** 2 - y * y) * K, .152 * K, y * K)], .010 * K, 6); on(v, f, iron, bn, uv=u)
    # 목과 어깨에 걸린 쇠사슬, 박힌 창과 부러진 탑 조각
    def chain(a, b, sag, n, bone):
        for i in range(n):
            t = (i + .5) / n; q = a + (b - a) * t + V(0, -sag * 4 * t * (1 - t), .10 * K * sin(pi * t)); q1 = a + (b - a) * (t + .02) + V(0, -sag * 4 * (t + .02) * (1 - t - .02), .10 * K * sin(pi * (t + .02))); d = nz(q1 - q); sd = nz(np.cross(d, V(0, 0, 1))) if i % 2 else nz(np.cross(d, np.cross(d, V(0, 0, 1)))); v, f, u = tube([q + d * cos(h) * .030 * K + sd * sin(h) * .017 * K for h in np.linspace(0, 2 * pi, 11)], .0062 * K, 6, False); m.add(v, f, iron, u, skin=one(len(v), B[bone]))
    chain(H(.33, 1.52, .14), H(-.27, 1.03, .22), .02 * K, 15, 'chest'); chain(H(-.33, 1.52, .14), H(.02, 1.42, .24), .04 * K, 9, 'chest')
    for i in range(9): x, y, z = r.uniform(-.34, .34), r.uniform(1.35, 1.52), r.uniform(-.16, .02); d = nz(V(x * 1.5, .9, z - .3 + r.normal() * .2)); a = H(x, y, z); v, f, u = tube([a, a + d * r.uniform(1.6, 2.6)], .05, 6); on(v, f, M('#4a3020', 0.7, 0, 'planks', tile=1), uv=u); on(v * 0 + v, f[:0], iron) if False else None
    for x, s in ((.36, 1), (-.36, -1)):
        for i in range(5): v, f = box((.045 * K, .07 * K, .045 * K), (0, 0, 0), 0.06); on(move(v, ry(i * 31) @ rz(s * -10), H(x + .055 * cos(i * 1.3) * 1.0, 1.565, -.03 + .075 * sin(i * 1.3))), f, M('#6a606a', 0.85, 0, 'ashlar', tile=.3), 'arm' + ('L' if s > 0 else 'R'), crease=30)
    if god:                                                                                       # 검은 해의 후광, 왕관, 금빛 견갑, 찢어진 망토
        gd = M('#e0b050', 0.28, 1.0, 'metal', tile=.4); bk = M('#050308', .35); C_ = H(0, 1.72, -.16); v, f, u = lathe([(.30 * K, -.12), (.30 * K, .12), (.001, .16)], 48); on(move(v, rx(90), C_), f, bk, 'head', uv=u); v, f, u = tube([C_ + V(sin(a) * .315 * K, cos(a) * .315 * K, 0) for a in np.linspace(0, 2 * pi, 49)], .020 * K, 8, False); on(v, f, hot, 'head', uv=u); v, f, u = tube([C_ + V(sin(a) * .345 * K, cos(a) * .345 * K, 0) for a in np.linspace(0, 2 * pi, 49)], .011 * K, 8, False); on(v, f, gd, 'head', uv=u)
        for i in range(24): a = 2 * pi * i / 24; L = (.20 if i % 2 else .34) * K; d = V(sin(a), cos(a), 0); t = V(cos(a), -sin(a), 0); q = C_ + d * .355 * K; v = np.array([q - t * .022 * K, q + t * .022 * K, q + d * L, q + V(0, 0, .02 * K), q - V(0, 0, .02 * K)]); on(v, [(0, 2, 3), (3, 2, 1), (1, 2, 4), (4, 2, 0)], gd, 'head', crease=20)
        for i in range(9): a = np.radians(-80 + 20 * i); q = H(sin(a) * .115, 1.785, .13 + cos(a) * .115); L = (.13 if i % 2 else .20) * K * (1.3 if i == 4 else 1); v, f, u = tube([q, q + V(sin(a) * .25 * L, L * .6, cos(a) * .1 * L), q + V(sin(a) * .35 * L, L, 0)], [.022 * K, .016 * K, .001], 6); on(v, f, gd, 'head', uv=u, crease=50)
        for s in (-1, 1):
            for k in range(4): v, f = forge.loft([[H(s * (.33 + .05 * k + .10 * sin(a)), 1.62 - .055 * k + .07 * cos(a * .9), .015 + .18 * a) for a in np.linspace(-.9, .9, 9)], [H(s * (.40 + .055 * k + .12 * sin(a * .2)), 1.53 - .06 * k + .05 * cos(a * .9), .015 + .21 * a) for a in np.linspace(-.9, .9, 9)]], False, (False, False)); on(v, np.vstack([f, f[:, ::-1]]), gd, 'arm' + ('L' if s > 0 else 'R'), crease=60)
            v, f, u = tube([H(s * .42, 1.62, .0), H(s * .52, 1.80, -.03), H(s * .55, 2.02, .02)], [.05 * K, .03 * K, .002], 8); on(v, f, gd, 'arm' + ('L' if s > 0 else 'R'), uv=u)
        nu, nv = 15, 13; W_ = np.zeros((nu * nv, 4)); J_ = np.zeros((nu * nv, 4), int); v = []; bn = ['chest', 'cape1', 'cape2', 'cape3']
        for i in range(nu):
            for j in range(nv): x = -1 + 2 * i / (nu - 1); t = j / (nv - 1); v.append(H(x * (.30 + .26 * t), 1.50 - 1.42 * t - (.10 * (i % 2) if j == nv - 1 else 0), -.17 - .16 * sin(t * 1.6) - .02 * cos(x * 9))); k = j * nu
        v = np.array(v); f = forge.grid(nu, nv); on(v, np.vstack([f, f[:, ::-1]]), M('#4a0a16', .9, 0, 'cloth', tile=.2), 'chest', crease=70)
    return m


def spots(d):
    """기어오를 때 매달릴 곳: 바깥에서 몸 쪽으로 빛줄기를 쏴 표면을 찾는다. [뼈, 뼈 기준 위치, 바깥 방향]"""
    from mathutils import Vector; from mathutils.bvhtree import BVHTree
    own = d['j'][:, 0].astype(int); T = {}; out = {}
    for c in 'LR':
        a, e, h, L = J['arm' + c], J['fore' + c], J['hand' + c], []
        for bone, p, n in (('fore' + c, e + (h - e) * .80, (0, .1, 1)), ('fore' + c, e + (h - e) * .30, (0, .15, 1)), ('arm' + c, a + (e - a) * .72, (0, .25, 1)), ('arm' + c, a + (e - a) * .10, (0, .45, 1)), ('chest', V(0, 1.215 * K, .2 * K), (0, 0, 1))):
            n = nz(V(*n)); b = B[bone]
            if b not in T: f = d['f'][(own[d['f']] == b).all(1)]; T[b] = BVHTree.FromPolygons([tuple(x) for x in d['v']], [tuple(map(int, x)) for x in f])
            r = T[b].ray_cast(Vector(p + n * 9), Vector(-n), 12) if bone != 'chest' else (Vector(V(0, 1.215 * K, .2 * K + .150 * K)),); q = np.array(r[0]) if r[0] is not None else p + n * 1.6; L.append([bone, (q - J[bone]).round(3).tolist(), n.round(3).tolist()])
        out[c] = L
    return out


if __name__ == '__main__':
    d = cast.clean(build(len(sys.argv) > 2).join()); d['ao'] = cast.shade(d, 32, 5.0, 0.30); q, a = forge.encode(d); n = forge.save(sys.argv[1], dict(mesh=q, rest=[[round(float(x), 4) for x in J[b]] for b in rig.BONES], spots=spots(d)), a); print('거인', q['verts'], q['tris'], n // 1024, 'KB', d['v'].min(0).round(1), d['v'].max(0).round(1))
