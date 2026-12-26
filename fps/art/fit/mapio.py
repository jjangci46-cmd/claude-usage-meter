"""맵 자료(data/map/이름.json)를 읽어 삼각형, 소품, 걷는 자리를 돌려준다. 좌표는 게임 그대로(y 가 위, 북쪽이 -z)"""
import json, gzip, base64, os, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); D = ROOT + '/data/map/'
SOFT = ('yfol', 'ydec', 'ysign', 'lampglow', 'floodglow', 'glass', 'skyglass', 'strap')          # 부딪힘이 없는 것
class Map:
    def __init__(s, n):
        s.n = n; s.j = json.load(open(D + n + '.json')); s.b = bytearray(gzip.decompress(base64.b64decode(s.j['gz']))); a = s.a = s.j['arch']; g = s.g = lambda q, t: np.frombuffer(bytes(s.b[q[0]:q[0] + q[1] * np.dtype(t).itemsize]), t).copy()
        s.P = g(a['pf'], '<f4').reshape(-1, 3); s.I = g(a['ix'], '<u4' if a['w'] == 4 else '<u2').astype(np.int64).reshape(-1, 3); s.N = g(a['n'], '<i2').reshape(-1, 3) / 32767; s.U2 = g(a['u2'], '<u2').reshape(-1, 2) / 65535.; s.U = g(a['uv'], '<u2').reshape(-1, 2) / 65535. * a['uk'] + np.array(a['ul'])
        s.names = [q[0] for q in a['groups']]; s.G = np.zeros(len(s.I), int)
        for k, q in enumerate(a['groups']): s.G[q[1] // 3:(q[1] + q[2]) // 3] = k
        s.mat = np.array(s.names)[s.G]; n = s.j['nav']; s.nd, s.nt, s.ng = [g(n[k], 'u1').reshape(n['h'], n['w']) if k in n else None for k in ('d', 'top', 'gnd')]; s.nav = n; s.hide = {}
    def cut(s, L):
        """상자 안에 온전히 든 삼각형을 한 점으로 오므려 감춘다. L: [{lo, hi, mat}]"""
        c = s.P[s.I]; n = 0
        for q in L: k = ((c >= np.array(q['lo'])) & (c <= np.array(q['hi']))).all((1, 2)) & np.isin(s.mat, q['mat']); s.I[k] = s.I[k][:, :1]; n += int(k.sum())
        return n
    def prop(s, n, lod=False):
        m = s.j['props'][n]; m = m['lod'] if lod and m.get('lod') else m; P = s.g(m['p'], '<u2').reshape(-1, 3) / 65535. * m['k'] + np.array(m['lo']); I = s.g(m['ix'], '<u2' if m['w'] == 2 else '<u4').astype(np.int64).reshape(-1, 3); N = s.g(m['n'], '<i2').reshape(-1, 3) / 32767; U = s.g(m['uv'], '<u2').reshape(-1, 2) / 65535. * m['uk'] + np.array(m['ul']); return P, I, N, U
    def ats(s, n): return np.array(s.j['props'][n]['at']).reshape(-1, 4, 4).transpose(0, 2, 1)
    def hidden(s, n): return set(s.j.get('parts', {}).get('hide', {}).get(n, [])) | set(s.hide.get(n, []))
    def solid(s, props=True, lod=True):
        """벽과 소품을 한 덩어리 삼각형으로"""
        k = ~np.isin(s.mat, SOFT); V = [s.P]; F = [s.I[k]]; o = len(s.P)
        if props:
            for n in s.j['props']:
                P, I, _, _ = s.prop(n, lod); h = s.hidden(n)
                for i, M in enumerate(s.ats(n)):
                    if i in h: continue
                    V.append(P @ M[:3, :3].T + M[:3, 3]); F.append(I + o); o += len(P)
        return np.concatenate(V), np.concatenate(F)
    # 걷는 자리의 칸 번호. x, z 는 게임 좌표
    def cell(s, x, z): n = s.nav; return (x - n['x0']) / n['st'] - .5, (-z + n['z0']) / n['st'] - .5
    def free(s, x, z): u, v = s.cell(x, z); i, j = int(round(u)), int(round(v)); return s.nd[j, i] / 100 if 0 <= i < s.nav['w'] and 0 <= j < s.nav['h'] else 0
    def ground(s, x, z): u, v = s.cell(x, z); return s.ng[int(np.clip(round(v), 0, s.nav['h'] - 1)), int(np.clip(round(u), 0, s.nav['w'] - 1))] / s.nav.get('gk', 200)
    def write(s, blobs={}, raw=None):
        """blobs: {(시작, 개수): 배열} 을 제자리에 다시 쓴다"""
        for q, arr in blobs.items(): bb = arr.tobytes(); s.b[q[0]:q[0] + len(bb)] = bb
        s.j['gz'] = base64.b64encode(gzip.compress(bytes(s.b), 9)).decode(); open(D + s.n + '.json.tmp', 'w').write(json.dumps(s.j, separators=(',', ':'))); os.replace(D + s.n + '.json.tmp', D + s.n + '.json'); print('씀', s.n, os.path.getsize(D + s.n + '.json'))
class Rays:
    """embree 광선"""
    def __init__(s, V, F):
        import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
        s.m = trimesh.Trimesh(V, F, process=False, validate=False); s.r = RayMeshIntersector(s.m, scale_to_box=False); s.V, s.F = V, F
    def cast(s, O, D):
        """돌려주는 것: 거리(없으면 inf), 삼각형 번호(-1)"""
        O = np.atleast_2d(np.asarray(O, float)); D = np.broadcast_to(np.asarray(D, float), O.shape); t = s.r.intersects_first(O, D); d = np.full(len(O), np.inf); k = t >= 0
        if k.any():
            T = s.V[s.F[t[k]]]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); den = (n * D[k]).sum(1); den = np.where(np.abs(den) < 1e-12, 1e-12, den); d[k] = ((T[:, 0] - O[k]) * n).sum(1) / den
        return d, t
    def normal(s, t): T = s.V[s.F[t]]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
