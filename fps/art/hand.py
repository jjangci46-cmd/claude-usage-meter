"""1인칭 손. MakeHuman(CC0) 손의 뼈대와 살을 쓰고, 손가락을 총 표면에 닿을 때까지 굽힌다. 단위 mm, 좌표는 kit.py 와 같다(x 앞, y 왼쪽, z 위)"""
import numpy as np, mh, os, sys
from math import radians, cos, sin, pi
S = .87 * 1000; FI = ['finger1', 'finger2', 'finger3', 'finger4', 'finger5']
nz = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def rot(a, t):
    a = nz(np.asarray(a, float)); c, s = cos(t), sin(t); x, y, z = a; return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s], [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


class Hand:
    """side: 'L' 이면 왼손. 오른손은 왼손을 거울로 뒤집는다"""
    def __init__(s, side):
        P = mh.male(.62, .6); J = mh.joints(P); nm, wo, wb, wv = mh.weights(); F, _, _, _ = mh.faces(); W = np.zeros((len(P), len(nm)))
        for i in range(len(P)): W[i, wb[wo[i]:wo[i + 1]]] = wv[wo[i]:wo[i + 1]]
        s.bones = ['lowerarm02', 'wrist', 'metacarpal1', 'metacarpal2', 'metacarpal3', 'metacarpal4'] + [f'{f}-{k}' for f in FI for k in (1, 2, 3)]; B = [nm.index(b + '.L') for b in s.bones]; m = W[:, B].sum(1) > .5; f = m[F].all(1); u, ix = np.unique(F[f], return_inverse=True); s.V = P[u] * S; s.F = ix.reshape(-1, 4); w = W[u][:, B]; s.W = w / w.sum(1, keepdims=True); s.head = np.array([J[b + '.L'][0] for b in s.bones]) * S; s.tail = np.array([J[b + '.L'][1] for b in s.bones]) * S; par = [J[b + '.L'][2] for b in s.bones]; s.par = [s.bones.index(p[:-2]) if p[:-2] in s.bones else -1 for p in par]; s.side = side
        if side == 'R': s.V[:, 0] *= -1; s.head[:, 0] *= -1; s.tail[:, 0] *= -1; s.F = s.F[:, ::-1]
        # 손의 기준 축: d 손목→가운데 마디, k 새끼→검지, n 손바닥이 바라보는 쪽
        b = s.bones.index; mid = s.head[b('finger3-1')]; s.o = s.head[b('wrist')].copy(); d = nz(mid - s.o); k = nz(s.head[b('finger2-1')] - s.head[b('finger5-1')]); k = nz(k - d * (k @ d)); n = np.cross(d, k); tip = s.tail[b('finger3-3')]; n = n if (tip - mid) @ n > 0 else -n; s.d, s.k, s.n = d, k, n
        # 마디마다 굽히는 축: 굽히면 끝이 손바닥 쪽으로 온다
        s.ax = []
        for i, q in enumerate(s.bones):
            v = nz(s.tail[i] - s.head[i]); nn = s.n
            if q.startswith('finger1'): nn = nz(s.n * .45 + (s.head[b('finger3-1')] - s.tail[b('finger1-2')]) / 60 * .9)
            s.ax.append(nz(np.cross(v, nn)))
        s.ang = np.zeros((len(s.bones), 3))                                                       # 굽힘, 벌림, 비틀림(라디안)
        s.Rg, s.Tg = np.eye(3), np.zeros(3)
    def place(s, at, d, n, arm):
        """손목을 at 에, 손가락 방향 d, 손바닥 방향 n 으로"""
        d = nz(np.array(d, float)); n = np.array(n, float); n = nz(n - d * (n @ d)); A = np.stack([s.d, s.n, np.cross(s.d, s.n)], 1); C = np.stack([d, n, np.cross(d, n)], 1); s.Rg = C @ A.T; s.Tg = np.array(at, float) - s.Rg @ s.o; s.arm = nz(np.array(arm, float))
    def fk(s):
        """뼈마다 (회전, 이동): 쉬는 자세의 점 → 놓인 자리. 손을 먼저 놓고 팔뚝은 손목에서 뒤로 뻗는다"""
        M = [None] * len(s.bones); w = s.bones.index('wrist')
        for i, q in enumerate(s.bones):
            a = s.ang[i]; v = nz(s.tail[i] - s.head[i]); L = rot(s.ax[i], a[0]) @ rot(np.cross(s.ax[i], v), a[1]) @ rot(v, a[2]); h = s.head[i]
            if q == 'wrist': M[i] = (s.Rg, s.Tg); continue
            if q == 'lowerarm02': M[i] = None; continue
            R0, T0 = M[s.par[i]]; R1 = R0 @ L; M[i] = (R1, R0 @ h + T0 - R1 @ h)
        v = s.Rg @ nz(s.head[0] - s.head[w]); c = np.cross(v, s.arm); t = np.arctan2(np.linalg.norm(c), v @ s.arm); R1 = (rot(c, min(t, .95)) if t > 1e-4 else np.eye(3)) @ s.Rg; h = s.head[w]; M[0] = (R1, s.Rg @ h + s.Tg - R1 @ h); return M
    def pad(s, f):
        """손가락 끝마디의 가운데와 뻗은 방향"""
        i = s.bones.index(f'finger{f}-3'); R, T = s.fk()[i]; m = s.head[i] * .35 + s.tail[i] * .65; return R @ m + T, R @ nz(s.tail[i] - s.head[i])
    def reach(s, f, at, way, hit, gap=1.0, x0=(.5, .9, .4, 0.), hi=(1.4, 1.7, 1.0, .3), k=16.):
        """끝마디를 at 에, way 방향으로. 총을 뚫지 않게"""
        from scipy.optimize import minimize
        b = [s.bones.index(f'finger{f}-{j}') for j in (1, 2, 3)]; mine = np.isin(np.argmax(s.W, 1), b); at = np.array(at, float); way = nz(np.array(way, float))
        def put(x): x = np.clip(x, (-.15, 0, 0, -.35), hi); s.ang[b[0], :2] = x[0], x[3]; s.ang[b[1], 0] = x[1]; s.ang[b[2], 0] = x[2]
        def cost(x): put(x); p, v = s.pad(f); q = hit(s.skin()[mine]); return ((p - at) ** 2).sum() * .35 + k * (1 - v @ way) * 6 + (np.minimum(q - gap, 0) ** 2).sum() * .45 + 40 * (np.clip(np.abs(x) - 1.9, 0, None) ** 2).sum()
        o = minimize(cost, x0, method='Nelder-Mead', options=dict(maxiter=150, xatol=.004, fatol=.05, initial_simplex=np.array([x0] + [[v + (.3 if i == j else 0) for i, v in enumerate(x0)] for j in range(4)]))); put(o.x); return o.fun
    def skin(s, V=None, W=None):
        V = s.V if V is None else V; W = s.W if W is None else W; o = np.zeros_like(V)
        for i, (R, T) in enumerate(s.fk()): o += W[:, i:i + 1] * (V @ R.T + T)
        return o
    def close(s, hit, fingers, gap, lim=((1.45, 1.75, 1.15),) * 5, step=radians(1.5)):
        """hit(점들) → 총 표면까지의 거리(안쪽이면 음수). 마디마다 닿을 때까지 굽힌다"""
        b = s.bones.index
        for f in fingers:
            for k in (1, 2, 3):
                i = b(f'finger{f}-{k}'); own = [b(f'finger{f}-{j}') for j in range(k, 4)]; mine = np.argmax(s.W, 1) == i; both = np.isin(np.argmax(s.W, 1), own) if k == 3 else mine
                for _ in range(80):
                    if s.ang[i, 0] >= lim[f - 1][k - 1]: break
                    s.ang[i, 0] += step; q = s.skin()[both]
                    if hit(q).min() < gap: s.ang[i, 0] -= step; break
        return s


def gun_distance(path, skip=('GEO-case', 'GEO-dust')):
    """총 모형까지의 부호 있는 거리"""
    import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=path); v, f, n = [], [], 0
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name in skip: continue
        q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', q); v.append(q.reshape(-1, 3)); f += [[i + n for i in p.vertices] for p in o.data.polygons]; n += len(v[-1])
    T = BVHTree.FromPolygons([tuple(p) for p in np.concatenate(v)], f)
    def hit(P):
        o = np.empty(len(P))
        for i, p in enumerate(P): c, nn, _, d = T.find_nearest(Vector(p)); o[i] = d if (Vector(p) - c).dot(nn) >= 0 else -d
        return o
    return hit


POSES = {}


GA = nz(np.array([.368, 0, .93]))                                                                  # 권총손잡이의 축


def right(hit, at=(-640, -15.5, -53), turn=-9, roll=4):
    h = Hand('R'); q = rot(GA, radians(turn)); f0 = q @ nz(np.array([.93, 0, -.368])); n0 = rot(f0, radians(roll)) @ (q @ np.array([0, 1., 0])); h.place(at, f0, n0, (-.80, -.36, -.48)); b = h.bones.index; h.close(hit, (3, 4, 5), 1.5); h.reach(1, (-548, 19.5, -45), (.93, .05, -.05), hit, x0=(.1, .1, .2, 0.), hi=(.7, .7, .7, .5), k=10.); return h


def fire(h, hit): c = h.reach(2, (-505.5, 1.5, -61.5), (.12, .98, -.05), hit, gap=.6); return c


def left(hit, at=(-352, 66, -86), d=(.93, -.36, .06), n=(-.36, -.93, .02)):
    h = Hand('L'); h.place(at, d, n, (-.74, .42, -.52)); h.close(hit, (2, 3, 4, 5), 1.5); h.reach(1, (-262, 24, -36), (.95, -.1, .25), hit, x0=(.1, .1, .2, 0.), hi=(.8, .8, .8, .6), k=8.); return h


if __name__ == '__main__':
    import bpy; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); hit = gun_distance(sys.argv[1]); from kit import obj, smooth
    R_ = right(hit); print('방아쇠', round(fire(R_, hit), 1))
    for h in (R_, left(hit)):
        V = h.skin(); d = hit(V); print(h.side, '가장 깊이 파고든 곳', round(d.min(), 1), '굽힘', {q: int(np.degrees(h.ang[i, 0])) for i, q in enumerate(h.bones) if q.startswith('f')}); o = obj('hand' + h.side, V, [tuple(f) for f in h.F], 'skin' + h.side); m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = 2; smooth(o, 180)
    bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
