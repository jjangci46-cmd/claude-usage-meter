"""천 풀이(mansim) 결과 → 게임용 옷(윗옷, 바지)과 옷 그림. 자리는 총을 든 자세에서 맞추고, 뼈 무게를 거꾸로 풀어 쉬는 자세로 되돌려 둔다"""
import sys, os, bpy, numpy as np; from mansheet import *; from scipy.spatial import cKDTree
from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
S = 2048


def nrm(V, F):
    F = np.asarray(F); N = np.zeros_like(V); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if F.shape[1] == 4: fn = fn + np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 0]])
    for k in range(F.shape[1]): N += np.stack([np.bincount(F[:, k], fn[:, c], len(V)) for c in range(3)], 1)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
def tris(F): F = np.asarray(F); return np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]) if F.shape[1] == 4 else F
def top4(G):
    b = np.argsort(-G, 1)[:, :4]; w = np.take_along_axis(G, b, 1); w = np.round(w / w.sum(1, keepdims=True) * 255); w[:, 0] += 255 - w.sum(1); o = np.zeros_like(G); np.put_along_axis(o, b, w / 255, 1); return o
def mats(G, M): return np.einsum('vb,bij->vij', G, M)
def pose(V, G, M): A = mats(G, M); return np.einsum('vij,vj->vi', A[:, :, :3], V) + A[:, :, 3]
def posen(N, G, M): A = mats(G, M); N = np.einsum('vij,vj->vi', A[:, :, :3], N); return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
def unpose(V, G, M): A = mats(G, M); return np.linalg.solve(A[:, :, :3], (V - A[:, :, 3])[..., None])[..., 0]
def unposen(N, G, M): A = mats(G, M); N = np.linalg.solve(A[:, :, :3], N[..., None])[..., 0]; return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
_rd = {}
def dirs(n, seed=5):
    if n not in _rd: i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = pi * (1 + 5 ** .5) * i; _rd[n] = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    return _rd[n]
class Caster:
    def __init__(s, V, F): s.sc = rtcs.EmbreeScene(); TriangleMesh(s.sc, np.ascontiguousarray(V[tris(F)], dtype=np.float32))
    def ao(s, P, N, R=.35, n=40, eps=.0015, pw=.6):
        """가림(1 이 트임). R 미터 안에 걸리는 것만"""
        D = dirs(n); out = np.zeros(len(P)); 
        for a in range(0, len(P), 40000):
            p, m = P[a:a + 40000], N[a:a + 40000]; e = D[None] + m[:, None] * 1.03; e /= np.linalg.norm(e, axis=2, keepdims=True); o = np.repeat(p + m * eps, n, 0); r = s.sc.run(o.astype(np.float32), e.reshape(-1, 3).astype(np.float32), dists=np.full(len(o), R, np.float32), query='DISTANCE'); r = np.minimum(np.where(r < 0, R, r), R) / R; out[a:a + 40000] = (r ** pw).reshape(-1, n).mean(1)
        return out
def subdiv_uv(UV):
    """면 모서리마다의 uv(면, 4, 2) 를 Catmull-Clark 의 면 차례대로 한 번 나눈다"""
    c = UV.mean(1); e = (UV + np.roll(UV, -1, 1)) / 2; return np.stack([np.stack([UV[:, k], e[:, k], c, e[:, k - 1]], 1) for k in range(4)], 1).reshape(-1, 4, 2)
def subdiv_f(F, nV):
    """gsim 의 나누기와 똑같은 점 번호로 면만 다시 만든다"""
    E = {}; n = 0
    for q in F.tolist():
        for a, b in zip(q, q[1:] + q[:1]):
            k = (a, b) if a < b else (b, a)
            if k not in E: E[k] = n; n += 1
    out = []
    for i, q in enumerate(F.tolist()): e = [nV + E[(a, b) if a < b else (b, a)] for a, b in zip(q, q[1:] + q[:1])]; out += [(q[k], e[k], nV + n + i, e[k - 1]) for k in range(4)]
    return np.array(out), nV + n + len(F)
def bmesh_obj(V, F, UV=None):
    me = bpy.data.meshes.new('m'); me.from_pydata(V.tolist(), [], [list(map(int, f)) for f in F])
    if UV is not None: l = me.uv_layers.new(name='u'); l.data.foreach_set('uv', np.asarray(UV, float).reshape(-1))
    o = bpy.data.objects.new('m', me); bpy.context.scene.collection.objects.link(o); return o
def decim_uv(V, F, UV, ratio):
    """uv 를 지키며 줄인다. UV: 면 모서리마다. 돌려주는 것: 점, 삼각형, 모서리 uv"""
    o = bmesh_obj(V, F, UV); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.calc_loop_triangles(); n = len(me.vertices); v = np.zeros(n * 3); me.vertices.foreach_get('co', v); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('loops', t); vi = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); u = np.zeros(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', u); bpy.data.objects.remove(o); return v.reshape(-1, 3), vi[t].reshape(-1, 3), u.reshape(-1, 2)[t].reshape(-1, 3, 2)
def split(F, UV, *A):
    """모서리 uv 가 다르면 점을 나눈다. 돌려주는 것: 면, 점 uv, 원래 점 번호"""
    k = np.concatenate([F.reshape(-1, 1), np.round(UV.reshape(-1, 2) * 1e6)], 1); u, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); return inv.reshape(F.shape), UV.reshape(-1, 2)[i], F.reshape(-1)[i]


def panels(d):
    """옷본을 판으로 가르고 펼친다. 돌려주는 것: 처음 면마다 모서리 uv(0~1, y 아래로)"""
    V, F, R, G, J, ip = d['V0'], d['F0'], d['R0'], d['G0'], d['J'], None; from rig import B; c = V[F].mean(1); aw = G[:, [B[x + k] for x in ('arm', 'fore', 'hand') for k in 'LR']].sum(1)[F].mean(1); comp = d['ip0'][F[:, 0]]; pid = np.zeros(len(F), int); th = np.zeros(len(F)); L = c[:, 0] > 0
    sl = ~comp & (aw > .5); pid[~comp & ~sl & (c[:, 2] > -.012)] = 1; pid[~comp & ~sl & (c[:, 2] <= -.012)] = 2; pid[sl & L] = 3; pid[sl & ~L] = 4
    for k, sg in (('L', 1), ('R', -1)):
        a, e, h = J[B['arm' + k]], J[B['fore' + k]], J[B['hand' + k]]; m = sl & (L == (sg > 0)); d1 = nz(e - a); d2 = nz(h - e); t = ((c - e) @ d2); ax = np.where((t > 0)[:, None], e + np.clip(t, 0, 9)[:, None] * d2, a + ((c - a) @ d1)[:, None] * d1); D = c - ax; up = nz(np.array([sg * .75, .66, 0])); up = up - d1 * (up @ d1); th[m] = np.arctan2(D[m, 2], D[m] @ nz(up)); jt, jk, jf = J[B['thigh' + k]], J[B['shin' + k]], J[B['foot' + k]]; y = c[:, 1]; az = np.where(y > jk[1], np.interp(y, [jk[1], jt[1]], [jk[2], jt[2]]), np.interp(y, [jf[1], jk[1]], [jf[2] - .01, jk[2]])); p = comp & (L == (sg > 0)); pid[p & (c[:, 2] > az)] = 5 if sg > 0 else 6; pid[p & (c[:, 2] <= az)] = 7 if sg > 0 else 8
    E = {}
    for i, q in enumerate(F.tolist()):
        for a, b in zip(q, q[1:] + q[:1]): E.setdefault((min(a, b), max(a, b)), []).append(i)
    seam = {k for k, v in E.items() if len(v) == 2 and (pid[v[0]] != pid[v[1]] or (pid[v[0]] in (3, 4) and abs(th[v[0]] - th[v[1]]) > pi))}
    o = bmesh_obj(R, F, np.zeros((len(F), 4, 2))); me = o.data
    for e in me.edges: e.use_seam = (min(e.vertices), max(e.vertices)) in seam
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.004); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.006); bpy.ops.object.mode_set(mode='OBJECT'); u = np.zeros(len(me.loops) * 2); o.data.uv_layers[0].data.foreach_get('uv', u); bpy.data.objects.remove(o); u = u.reshape(-1, 4, 2); print('펼침', u.min((0, 1)).round(3), u.max((0, 1)).round(3), '판', np.bincount(pid)); u[..., 1] = 1 - u[..., 1]; return u, pid


def loosen(X, G, M, J, ip, B0):
    """군복 바지답게 통을 넓히고 가랑이를 내린다. 풀이가 만든 주름은 그대로 둔 채 다리 축에서 바깥으로 민다"""
    from rig import B; at = G[:, [B[x + c] for x in ('arm', 'fore', 'hand') for c in 'LR']].sum(1); sh = ~ip & (at < .3) & (B0[:, 0] < 1.19); V = unpose(X[sh], G[sh], M); D = (V - [0, 0, -.005]) * [1, 0, 1]; r = np.linalg.norm(D, axis=1) + 1e-6; V = V + D / r[:, None] * np.interp(B0[sh, 0], [.995, 1.03, 1.09, 1.17], [0, .015, .012, 0.])[:, None]; V[:, 1] -= .008 * np.interp(B0[sh, 0], [.995, 1.03, 1.10], [0, 1, 0]); X = X.copy(); X[sh] = pose(V, G[sh], M)   # 허리띠 위로 살짝 늘어지는 윗옷
    V = unpose(X[ip], G[ip], M); b = B0[ip]; sg = np.where(b[:, 1] >= 0, 1., -1.); P_ = lambda n: np.where(sg[:, None] > 0, J[B[n + 'L']], J[B[n + 'R']]); jt, jk, jf = P_('thigh'), P_('shin'), P_('foot'); y = V[:, 1]; t = np.clip((jt[:, 1] - y) / (jt[:, 1] - jk[:, 1]), 0, 9)[:, None]; u = np.clip((jk[:, 1] - y) / (jk[:, 1] - jf[:, 1]), 0, 1)[:, None]; a = np.where(y[:, None] > jk[:, 1:2], jt + (jk - jt) * t, jk + (jf - jk) * u)
    D = (V - a) * [1, 0, 1]; r = np.linalg.norm(D, axis=1) + 1e-6; ex = np.interp(y, [.20, .34, .50, .60, .75, .88, .97], [.012, .017, .012, .013, .018, .013, 0.]); V = V + D / r[:, None] * ex[:, None]
    w = np.exp(-((b[:, 1]) / .055) ** 2) * ss(.985, .90, b[:, 0]) * ss(.66, .80, b[:, 0]); V[:, 1] -= .062 * w; V[:, 0] = np.where(b[:, 0] > .6, sg * np.maximum(V[:, 0] * sg, np.minimum(.004, np.abs(b[:, 1]))), V[:, 0]); X = X.copy(); X[ip] = pose(V, G[ip], M); return X
def blouse(X, G, M, J, ip, B0, F2, civ=False):
    """바짓단: 군화 목 위에서 오므려 불룩하게 접힌 모양으로 다듬는다(쉬는 자세에서 고친다)"""
    from rig import B; E = np.concatenate([F2[:, [0, 1]], F2[:, [1, 2]], F2[:, [2, 3]], F2[:, [3, 0]]]); m = ip & (B0[:, 0] < .50); E = E[m[E].all(1)]; cn = np.maximum(np.bincount(E.ravel(), minlength=len(X)), 1).astype(float); wt = ss(.49, .40, B0[:, 0]) * m; X = X.copy()
    for _ in range(220): S_ = np.stack([np.bincount(E[:, 0], X[E[:, 1], c], len(X)) + np.bincount(E[:, 1], X[E[:, 0], c], len(X)) for c in range(3)], 1) / cn[:, None]; X += (S_ - X) * (wt * .5)[:, None]
    k = ip & (B0[:, 0] < .62); V = unpose(X[k], G[k], M); b = B0[k]; s = np.clip((b[:, 0] - .130) / .132, 0, 1); o = np.zeros_like(V); sg = np.sign(b[:, 1]); jf = np.where(sg[:, None] > 0, J[B['footL']], J[B['footR']]); jk = np.where(sg[:, None] > 0, J[B['shinL']], J[B['shinR']]); a = jk + (jf - jk) * ((jk[:, 1] - b[:, 0]) / (jk[:, 1] - jf[:, 1]))[:, None]; th = np.arctan2(b[:, 1] - a[:, 0], b[:, 2] - a[:, 2]); sp = [0, .18, .36, .55, .78, 1.]; r = np.interp(s, sp, [.0440, .0480, .0640, .0715, .0720, .0695]); y = np.interp(s, sp, [.198, .176, .160, .157, .170, .188]); f = lambda n, p: np.sin(n * th + p + sg * 1.3)
    if civ: sp = [0, .06, .25, .5, .75, 1.]; r = np.interp(s, sp, [.0705, .0740, .0735, .0730, .0720, .0705]); y = np.interp(s, sp, [.062, .053, .084, .119, .154, .188]) + .024 * np.maximum(np.cos(th), 0) * ss(1., 0, s)                        # 사복 바지: 구두 위로 곧게 떨어진다
    for q in (1, -1):                                                                              # 윗부분은 풀이한 바지통의 높이와 둘레에 맞춰 잇는다
        jn = (b[:, 0] > .355) & (sg == q); Hm = lambda t: np.stack([np.ones_like(t), np.sin(t), np.cos(t), np.sin(2 * t), np.cos(2 * t)], 1); d = V[jn] - a[jn]; tn = np.arctan2(d[:, 0], d[:, 2]); A_ = Hm(th[jn]); ky = np.linalg.lstsq(np.concatenate([A_, A_ * (b[jn, 0] - .375)[:, None] * 30], 1), V[jn, 1], rcond=None)[0][:5]; cxz = np.stack([V[jn, 0].mean(), V[jn, 2].mean()]); kr = np.linalg.lstsq(Hm(np.arctan2(V[jn, 0] - cxz[0], V[jn, 2] - cxz[1])), np.hypot(V[jn, 0] - cxz[0], V[jn, 2] - cxz[1]), rcond=None)[0]; m_ = (b[:, 0] > .262) & (sg == q); u_ = np.clip((b[m_, 0] - .262) / .113, 0, 1.3); y[m_] = .188 + (Hm(th[m_]) @ ky - .188) * u_; r[m_] = .0690 + (Hm(th[m_]) @ kr - .0690) * np.clip(u_, 0, 1); a[m_, 0] = a[m_, 0] + (cxz[0] - a[m_, 0]) * np.clip(u_, 0, 1); a[m_, 2] = a[m_, 2] + (cxz[1] - a[m_, 2]) * np.clip(u_, 0, 1); print('바짓단 잇는 높이', ky[:3].round(3), '둘레', kr[:3].round(3))
    r = r + np.sin(np.pi * np.clip(s * 1.1, 0, 1)) * ss(.20, .50, s) * (.0032 * f(7, 0) + .0028 * f(12, 2. + 3 * s) + .0018 * f(19, 1.)) * (.45 if civ else 1); y = y + (np.sin(np.pi * np.clip(s, 0, 1)) * (.006 * f(3, 1.) + .004 * f(5, .4)) - .006 * np.cos(th) * (1 - s)) * (0 if civ else 1); c = jf + np.stack([sg * .002, 0 * r, 0 * r + (.016 if civ else .010)], 1); c = c + (a - c) * np.array([1, 0, 1]) * ss(.5, 1., s)[:, None]; T = np.stack([c[:, 0] + np.sin(th) * r, y, c[:, 2] + np.cos(th) * r * (1.06 + (.10 * ss(1., .4, s) if civ else 0))], 1); hw = (b[:, 0] < .372)[:, None].astype(float)
    for q in (1, -1):                                                                              # 잇는 자리의 어긋남을 위쪽 풀이로 서서히 퍼뜨린다. 그래야 단 위에 찢긴 자락이 안 생긴다
        jn = (b[:, 0] > .352) & (b[:, 0] < .388) & (sg == q); bi = np.linspace(-pi, pi, 25); w_ = np.exp(-((th[jn][:, None] - bi[None] + pi) % (2 * pi) - pi) ** 2 / .06); De = (w_[:, :, None] * (T - V)[jn][:, None]).sum(0) / w_.sum(0)[:, None]; up = (b[:, 0] >= .372) & (sg == q); f_ = ss(.60, .372, b[up, 0])[:, None]; V[up] += np.stack([np.interp(th[up], bi, De[:, c]) for c in range(3)], 1) * f_
    X[k] = pose(V * (1 - hw) + T * hw, G[k], M); wj = np.exp(-((B0[:, 0] - .372) / .035) ** 2) * ip
    for _ in range(14): S_ = np.stack([np.bincount(E[:, 0], X[E[:, 1], c], len(X)) + np.bincount(E[:, 1], X[E[:, 0], c], len(X)) for c in range(3)], 1) / cn[:, None]; X += (S_ - X) * (wj * .6)[:, None]
    return X
def unflip(v, t):
    """줄이다 뒤집히거나 접힌 삼각형 둘레를 펴 준다. 검은 세모 점으로 보이던 것"""
    E = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0); cn = np.maximum(np.bincount(E.ravel(), minlength=len(v)), 1)[:, None]; v = v.copy(); n0 = None
    for it in range(16):
        fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12; vn = np.stack([np.bincount(t.ravel(), np.repeat(fn[:, c], 3), len(v)) for c in range(3)], 1); vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-9; bad = (fn * vn[t].mean(1)).sum(1) < .05; n0 = n0 if n0 is not None else int(bad.sum())
        if not bad.any(): break
        w = np.zeros(len(v)); w[t[bad].ravel()] = .5; S_ = np.stack([np.bincount(E[:, 0], v[E[:, 1], c], len(v)) + np.bincount(E[:, 1], v[E[:, 0], c], len(v)) for c in range(3)], 1) / cn; v += (S_ - v) * w[:, None]
    print('접힌 세모', n0, '→', int(bad.sum())); return v
def openx(V, K):
    """윤 박사의 겉옷 앞자락이 덮는 너비: 높이들, 안쪽 끝, 바깥 끝"""
    y = np.linspace(.98, 1.56, 16); sh = V[K == 0]; w = np.array([min(.150, .80 * np.abs(sh[(np.abs(sh[:, 1] - max(t, 1.03)) < .02) & (np.abs(sh[:, 0]) < (.19 if t < 1.42 else .16)), 0]).max()) for t in y]); return y, np.interp(y, [.99, 1.15, 1.28, 1.40, 1.50, 1.56], [.016, .018, .024, .040, .060, .074]), gaussian_filter(w, 1.)
def lowc(X1, ip2, f1, u1, n1, X, G, Nh, tri_s, tri_p, B0):
    """한 번 나눈 그물에서 옷을 줄인다. 돌려주는 것: 점, 삼각형, uv, 종류(0 윗옷 1 바지), 무게, 법선"""
    ip1 = ip2[:n1]; out = []
    for p, n in ((0, tri_s), (1, tri_p)):
        k = (ip1[f1[:, 0]] == bool(p)) & ((B0[f1][:, :, 0].min(1) < 1.004) | (p == 0)); f = f1[k]; q, i = np.unique(f, return_inverse=True); v, t, uv = decim_uv(X1[q], i.reshape(-1, 4), u1[k], n / (k.sum() * 2)); v = unflip(v, t); t, uvv, src = split(t, uv); out.append((v[src], t, uvv, np.full(len(src), p), v)); print('낮은 옷', p, len(v), len(t))
    V = np.concatenate([a[0] for a in out]); T = np.concatenate([a[1] + (len(out[0][0]) if i else 0) for i, a in enumerate(out)]); UV = np.concatenate([a[2] for a in out]); K = np.concatenate([a[3] for a in out])
    c_ = f1.ravel(); i = c_[cKDTree(np.concatenate([X[c_], ip2[c_, None] * 5., u1.reshape(-1, 2) * .6], 1)).query(np.concatenate([V, K[:, None] * 5., UV * .6], 1))[1]]; GL = G[i];   # uv 도 함께 견준다: 맞닿은 소매와 몸통이 서로의 무게를 가져가면 팔을 들 때 천이 찢어진다
    key = np.round(np.concatenate([V, K[:, None]], 1), 6); _, w = np.unique(key, axis=0, return_inverse=True); w = w.reshape(-1); GL = np.stack([np.bincount(w, GL[:, c]) for c in range(GL.shape[1])], 1)[w] / np.bincount(w)[w][:, None]; fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros((w.max() + 1, 3)); [np.add.at(N, w[T[:, c]], fn) for c in range(3)]; N = N[w]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    s = np.sign((N * Nh[i]).sum(1).mean()); assert s > 0; return V, T, UV, K, GL, N


def bake(d, u0, pid, tri_s=5200, tri_p=4300, more=((1500, 1300), (330, 300)), geo=False):
    """돌려주는 것: 낮은 옷(dict)과 그림 두 장(법선+가림, 밝기+거칠기+물감). geo: 그림 없이 모양만(다른 자세로 풀이한 사복. uv 가 같아 그림은 군복 것을 함께 쓴다)"""
    from rig import B; n0 = len(d['V0']); X = d['X']; G = d['G'].copy(); lg = d['ip'] & (d['B0'][:, 0] < .52); wl = ss(.51, .37, d['B0'][lg, 0])[:, None]; SHN = np.zeros((lg.sum(), G.shape[1])); SHN[np.arange(lg.sum()), np.where(d['B0'][lg, 1] >= 0, B['shinL'], B['shinR'])] = 1; G[lg] = G[lg] * (1 - wl) + SHN * wl   # 바짓단은 정강이만 따라간다. 발목 무게가 섞이면 단이 찢어진다
    G = top4(G); M = d['M']; J = d['J']; F2 = d['F']; f1, n1 = subdiv_f(d['F0'], n0); u1 = subdiv_uv(u0); u2 = subdiv_uv(u1); ip2 = d['ip']; B0 = d['B0']
    X = loosen(X, G, M, J, ip2, B0); X = blouse(X, G, M, J, ip2, B0, F2, geo)
    E = np.concatenate([F2[:, [0, 1]], F2[:, [1, 2]], F2[:, [2, 3]], F2[:, [3, 0]]]); E = np.unique(np.sort(E, 1), axis=0); cnt = np.bincount(E.ravel(), minlength=len(X)).astype(float)
    def sm(A, it, k=.5):
        for _ in range(it): S_ = np.stack([np.bincount(E[:, 0], A[E[:, 1], c], len(A)) + np.bincount(E[:, 1], A[E[:, 0], c], len(A)) for c in range(A.shape[1])], 1); A = A + (S_ / cnt[:, None] - A) * k
        return A
    ae = np.zeros(len(X))                                                                         # 팔꿈치 끝의 겹친 자잘한 접힘을 편다
    for k_, sg_ in (('L', 1), ('R', -1)): q_ = np.stack([B0[:, 1], B0[:, 0], B0[:, 2]], 1); ae = np.maximum(ae, np.exp(-(np.linalg.norm(q_ - J[B['fore' + k_]], axis=1) / .062) ** 2))
    for _ in range(26): X = X + (sm(X, 1, .5) - X) * np.clip(ae * 1.5 - .25, 0, 1)[:, None]
    Xs = sm(X, 1, .5); Nh = nrm(Xs, F2); low = sm(Xs, 5); cur = ((Xs - low) * Nh).sum(1) * 1000                     # 볼록(+)과 골(-), mm
    ao = Caster(Xs, F2).ao(Xs, Nh, R=.07, n=48, eps=.0012, pw=.8); ao = .30 + .70 * ss(.12, .95, ao); print('천 가림', ao.mean().round(2), '볼록', np.percentile(cur, [5, 50, 95]).round(2))
    # 낮은 옷: 한 번 나눈 그물에서 줄인다(총 든 자세의 모양을 지킨다)
    def low_cloth(tri_s, tri_p, it=2): return lowc(sm(X, it, .5)[:n1], ip2, f1, u1, n1, X, G, Nh, tri_s, tri_p, B0)
    V, T, UV, K, GL, N = low_cloth(tri_s, tri_p); lods = [low_cloth(*q, 4) for q in more]
    fin = lambda V, T, UV, K, GL, N: dict(V=unpose(V, GL, M), N=unposen(N, GL, M), F=T, U=UV, W=GL, K=K)
    if geo: return [fin(V, T, UV, K, GL, N)] + [fin(*q) for q in lods]

    # 굽기: 높은 옷과 낮은 옷을 같은 칸에 펼쳐 법선의 차이를 적는다
    fh = tris(F2); uh = np.concatenate([u2[:, [0, 1, 2]], u2[:, [0, 2, 3]]]); pu = (uh.reshape(-1, 2) * S); Th, Bh = raster(pu, np.arange(len(pu)).reshape(-1, 3), S); Tl, Bl = raster(UV * S, T, S); Tl0 = Tl < 0; Tl, Bl = grow(Tl, Tl, Bl, r=24) if False else grow(Tl, Tl, Bl, r=16); m = (Th >= 0); m2 = m & (Tl >= 0); iy, ix = np.nonzero(m2)
    H = lambda A: np.einsum('pc,pck->pk', Bh[iy, ix], (A if A.ndim > 1 else A[:, None])[fh[Th[iy, ix]]]); nh = H(Nh); nh /= np.linalg.norm(nh, axis=1, keepdims=True) + 1e-9; tl = Tl[iy, ix]; nl = np.einsum('pc,pck->pk', Bl[iy, ix], N[T[tl]]); nl /= np.linalg.norm(nl, axis=1, keepdims=True) + 1e-9
    e1, e2 = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]; a, b = (UV[T[:, 1]] - UV[T[:, 0]]) * S, (UV[T[:, 2]] - UV[T[:, 0]]) * S; dt = a[:, 0] * b[:, 1] - b[:, 0] * a[:, 1]; dt = np.where(np.abs(dt) < 1e-9, 1e-9, dt)[:, None]; dU = (e1 * b[:, 1:2] - e2 * a[:, 1:2]) / dt; dV = (e2 * a[:, 0:1] - e1 * b[:, 0:1]) / dt; mm = np.sqrt(np.linalg.norm(np.cross(dU, dV), axis=1)) * 1000; print('한 픽셀(mm)', np.percentile(mm, [5, 50, 95]).round(2)); tu, tv = (q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-12) for q in (dU, dV)); A_ = np.stack([nl, tu[tl], tv[tl]], 2); g = np.linalg.solve(A_ + np.eye(3) * 1e-6, nh[..., None])[..., 0]; g = g[:, 1:] / np.maximum(g[:, :1], .30); ga = np.linalg.norm(g, axis=1, keepdims=True); g = g * (1.05 * np.tanh(ga / 1.05) / np.maximum(ga, 1e-6)) * ss(4.5, 1.6, ga)
    im = np.zeros((S, S, 2), np.float32); im[iy, ix] = g; mg = gaussian_filter(m2.astype(np.float32), 1.1); im = np.dstack([gaussian_filter(im[..., c], 1.1) / np.maximum(mg, .05) for c in (0, 1)]) * m2[..., None]; f_ = lambda A, z=0.: (lambda q: (q.__setitem__((iy, ix), A), q)[1])(np.full((S, S), z, np.float32)); AO, CU = f_(H(ao)[:, 0], 1), f_(H(cur)[:, 0]); y, x, z = (f_(H(B0[:, c])[:, 0]) for c in range(3)); P_ = f_(H(ip2.astype(float))[:, 0]) > .5; Gm = [f_(H(d['G'][:, B[n]])[:, 0]) for n in ('armL', 'armR', 'foreL', 'foreR', 'handL', 'handR')]; mmp = float(np.median(mm)); nx_, ny_, nz_ = (f_(nh[:, c]) for c in range(3)); print('구움')
    pa = Paint(S, mmp, seed=11); details(pa, x, y, z, P_, Gm, J, m2, nz_)
    H_ = pa.H; gx = -(np.roll(H_, -1, 1) - np.roll(H_, 1, 1)) / 2 / mmp; gy = -(np.roll(H_, -1, 0) - np.roll(H_, 1, 0)) / 2 / mmp; ed = ~(m2 & np.roll(m2, 1, 0) & np.roll(m2, -1, 0) & np.roll(m2, 1, 1) & np.roll(m2, -1, 1)); gx[ed] = gy[ed] = 0; im[..., 0] += np.clip(gx, -1.2, 1.2); im[..., 1] += np.clip(gy, -1.2, 1.2)
    alb = pa.A * (1 + np.clip(CU, -4, 4) * .035) * (1 + .05 * noise((S, S), 40, 3) + .04 * noise((S, S), 9, 4)); AO = AO * pa.O
    q = np.where(m2, 1, -1); im, alb, AO, R, T_ = grow(q, im, alb, AO, pa.R, pa.T, r=14); e = lambda a: np.clip(a * 255 + .5, 0, 255).astype(np.uint8); L0 = np.dstack([e(.5 + im[..., 0] / 4), e(.5 + im[..., 1] / 4), e(AO)]); L1 = np.dstack([e(alb / 2), e(.5 + R / 2), e(T_)])
    return [fin(V, T, UV, K, GL, N)] + [fin(*q) for q in lods], L0, L1


class Paint:
    """3차원 자리에서 옷에 그린다: 거리(mm)를 넘겨 박음질과 돋움을 새긴다"""
    def __init__(p, S, mm, seed=1): p.S, p.mm = S, mm; z = lambda v: np.full((S, S), v, np.float32); p.H, p.A, p.O, p.R, p.T = z(0), z(1), z(1), z(0), z(0); p.sd = seed
    def seam(p, d, m, s=None, deep=.9, two=6., col=1.16):
        """d: 솔기 선까지의 거리(부호 있는 mm). 눌린 솔기 한 줄과 그 옆의 박음질 두 줄. s: 솔기를 따라 잰 길이(mm)"""
        w = np.exp(-(d / 1.3) ** 2) * m; p.H -= w * deep; p.O *= 1 - .45 * w; pk = np.exp(-((d - two / 2) / 4.5) ** 2) * m; p.H += pk * .5
        if s is not None: p.H += pk * .35 * np.sin(s / 9. * 2 * pi + 2 * np.sin(s / 41.)) ; [p.thread(d - o, s, m, col) for o in (1.8, two + 1.)]
    def thread(p, d, s, m, col=1.16): g = np.exp(-(d / 1.1) ** 2) * m; t = g * (np.sin(s / 2.8 * 2 * pi) > -.3); p.H -= g * .30; p.H += t * .22; p.A *= 1 + t * (col - 1) - g * .10
    def patch(p, d, m, h=.9, a=.94, s=None, e=1.2):
        """d<0 이 안쪽. 덧댄 천"""
        k = ss(e, -e, d) * m; p.H += k * h; p.A *= 1 + (a - 1) * k; p.O *= 1 - .35 * np.exp(-((d - 1.6) / 2.) ** 2) * m
        if s is not None: p.thread(d + 3.2, s, m); p.thread(d + 8.5, s, m)
        return k
    def crease(p, a, b, m, amp=2.2, la=42., lb=115., seed=0):
        """풀이가 놓친 잔주름: a 는 주름을 가로지르는 쪽(mm), b 는 주름이 뻗는 쪽. 마루는 좁고 골은 넓다"""
        n = 512; h = 0.
        for k, (f, w) in enumerate(((1., 1.), (2.7, .30))):
            q = noise((n, n), (n / 32, n / 32), p.sd + seed + k, True); q2 = noise((n, n), (n / 14, n / 14), p.sd + seed + 7 + k, True); c = lambda A, u, v: map_coordinates(A, [np.mod(u, n), np.mod(v, n)], order=1, mode='grid-wrap'); u, v = a / la * f * 27., b / lb * f * 27.; wu = c(q2, u * .35, v * .35) * 7; r = c(q, u + wu, v + wu * .7); rg = np.clip(1 - np.abs(r) * 1.1, 0, 1) ** 1.7; h = h + w * (rg - .33)
        g = np.clip(.55 + .45 * c(noise((n, n), (n / 9, n / 9), p.sd + seed + 31, True), a * .55, b * .55), .15, 1.3); h = gaussian_filter(h * g, 1.5) * m; p.H += h * amp * 1.75; p.A *= 1 + .07 * np.clip(h, -.4, 1.2); p.O *= 1 - .26 * np.clip(-h * 2.2, 0, 1) * m
def rr(a, b, w, h, r):
    """둥근 네모까지의 거리(안쪽이 음수). a, b: 가운데에서 잰 mm"""
    q, t = np.abs(a) - w + r, np.abs(b) - h + r; return np.hypot(np.maximum(q, 0), np.maximum(t, 0)) + np.minimum(np.maximum(q, t), 0) - r
def details(p, x, y, z, P_, Gm, J, m, nzn):
    from rig import B; X, Y, Z = x * 1000, y * 1000, z * 1000; sh = m & ~P_; pt = m & P_; aw = {'L': Gm[0] + Gm[2] + Gm[4], 'R': Gm[1] + Gm[3] + Gm[5]}; at = aw['L'] + aw['R']
    # ── 잔주름
    fl = 1.
    # ── 윗옷
    tor = sh & (at < .55); fr = tor & (Z > 0); p.seam(Z + 12, tor * (np.abs(Z) < 90) * ss(1470, 1440, Y), Y)                                   # 옆 솔기
    d = np.abs(X) ; m1 = fr * ss(1236, 1242, Y); w = ss(13, 11, d) * m1; p.H += w * 1.1; p.A *= 1 - .05 * w; p.O *= 1 - .4 * np.exp(-((d - 13) / 1.6) ** 2) * m1; p.thread(d - 10.5, Y, m1); g = np.exp(-(d / 2.6) ** 2) * m1; p.H += g * (.8 + .45 * np.sign(np.sin(Y / 2.4 * 2 * pi))); p.T = np.maximum(p.T, ss(.4, .7, g)); p.A *= 1 - .3 * g   # 앞 지퍼와 덧단
    p.seam(Y - 1452 + (np.abs(X) - 90) * .22, fr * (np.abs(X) > 14) * 1., X); p.seam(Y - 1478 + np.abs(X) * .02, (tor & (Z < -20)) * 1., X)                          # 어깨 이음
    p.crease(Y * .9 + np.abs(X) * .45, X - Y * .3, ss(.6, .3, at) * sh, 1.8, 48, 130, 1); p.seam(1008 - Y, tor * 1., X + Z, deep=.4)
    for k, sg in (('L', 1), ('R', -1)):
        a, e, h = (J[B[n + k]] for n in ('arm', 'fore', 'hand')); d1, d2 = nz(e - a), nz(h - e); L1, L2 = np.linalg.norm(e - a) * 1000, np.linalg.norm(h - e) * 1000; q = np.stack([x, y, z], -1); on = sh & (aw[k] > .30) & (X * sg > 0); t1 = ((q - a) @ d1) * 1000; t2 = ((q - e) @ d2) * 1000; t = np.where(t2 > 0, L1 + t2, np.minimum(t1, L1)); ax = np.where((t2 > 0)[..., None], e + d2 * t2[..., None] / 1000, a + d1 * t1[..., None] / 1000); D = (q - ax) * 1000; o = nz([sg * .75, .66, 0]); rad = 52.
        th = np.arctan2(D @ o, -D[..., 2])                                                             # 0 은 팔꿈치 뒤쪽, + 는 바깥 위
        p.crease(t + .55 * th * rad, th * rad - .3 * t, on * ss(.30, .55, aw[k]) * (.55 + .9 * np.exp(-((t - L1) / 70) ** 2) + .5 * ss(L1 + 90, L1 + L2 - 60, t)) * ss(L1 + L2 - 50, L1 + L2 - 62, t), 2.3, 40, 100, 5 if sg > 0 else 9); n_ = nz(d1 + np.array([sg * .55, .25, 0])); dA = ((q - (a + d1 * .022)) @ n_) * 1000; p.seam(-dA, (sh & (at > .03) & (at < .97) & (X * sg > 100)) * 1., D[..., 2] * 1.3, two=7)     # 소매 붙인 솔기
        lat = (th - .25) * rad; dd = rr(t - (L1 + 22), lat, 92, 50, 26); kk = p.patch(dd, on * 1., h=1.1, a=.90, s=t + lat); p.H -= kk * .5 * np.exp(-((np.abs(lat) - 18) / 1.4) ** 2)               # 팔꿈치 덧댐
        p.seam(((th + 1.55 + pi) % (2 * pi) - pi) * rad, on * (t > 60), t); tt = L1 + L2; dc = t - (tt - 52); p.seam(-dc, on * 1., lat, two=6); band = ss(-1, 1, dc) * on; p.H += band * .7; p.A *= 1 - .05 * band; dt = rr(t - (tt - 30), (th - 1.1) * rad, 14, 38, 5); p.patch(dt, on * 1., h=1.6, a=1.05, s=lat + t)                                                                  # 소맷부리와 조임 덮개
    # ── 바지
    jt, jk, jf = ((J[B[n + 'L']] + J[B[n + 'R']] * [-1, 1, 1]) / 2 for n in ('thigh', 'shin', 'foot')); az = np.where(y > jk[1], np.interp(y, [jk[1], jt[1]], [jk[2], jt[2]]), np.interp(y, [jf[1], jk[1]], [jf[2] - .01, jk[2]])); cx = np.where(y > jk[1], np.interp(y, [jk[1], jt[1]], [jk[0], jt[0]]), np.interp(y, [jf[1], jk[1]], [jf[0], jk[0]])); dz = (z - az) * 1000; ox = (np.abs(x) - cx) * 1000; ft = pt & (dz > 0); bk = pt & (dz <= 0)
    la_ = np.arctan2(ox, dz) * 85; kn_ = jk[1] * 1000; p.crease(Y - .45 * la_ * np.sign(ox + .1) * 0 + .38 * np.abs(la_), la_ + .3 * Y, pt * ss(1000, 960, Y) * (.75 + .5 * np.exp(-((Y - kn_) / 60) ** 2) + .55 * np.exp(-((Y - 850) / 60) ** 2) * ss(40, -10, ox)), 2.6, 52, 125, 13); p.seam(dz, pt * (ox > 0) * ss(1010, 985, Y), Y, two=7); p.seam(-dz, pt * (ox < 0) * ss(915, 890, Y), Y, two=7); p.seam(X, pt * (Y > 850) * 1., Y + Z, two=6)                  # 옆 솔기, 안 솔기, 가운데 솔기
    fly = np.where(Y > 905, X - 34, np.hypot(X + 6, Y - 905) - 40); p.thread(fly, Y + X, ft * (X > 0) * (Y > 855)); p.thread(fly + 5, Y + X, ft * (X > 0) * (Y > 855)); p.H += .6 * ss(2, -2, fly) * ft * (X > 0) * (Y > 855)
    s_ = np.abs(X); dp = (s_ - 105) * .88 + (Y - 975) * .47; pm = ft * ss(845, 855, Y) * (Y < 990) * (s_ > 60); p.seam(dp, pm * 1., Y, deep=1.4, two=6)                          # 비스듬한 앞주머니
    dbk = rr(s_ - 82, Y - 925, 58, 24, 8); p.patch(dbk + 8 * 0, bk * 1., h=1.8, a=.97, s=X + Y); dbk = rr(s_ - 82, Y - 868, 54, 72, 10); p.patch(dbk, bk * 1., h=.9, a=1., s=X + Y); bt = np.hypot(s_ - 82, Y - 911); g = ss(7, 6, bt) * bk; p.T = np.maximum(p.T, g); p.H += g * 1.5   # 뒷주머니와 단추
    ky = jk[1] * 1000; dk = rr(ox - 2, Y - ky - 8, 74, 128, 22); kk = p.patch(dk, ft * 1., h=1.0, a=.92, s=X + Y); [p.seam(Y - ky - o, ft * (np.abs(ox) < 74) * (np.abs(ox) > 40) * 1., X, deep=.6, two=4) for o in (26, -34)]                                                                 # 무릎 덧댐
    dy = Y - 128 * 0 - (jf[1] * 1000 + 78); p.seam(-dy, pt * 1., X + Z, two=6)
    w = p.O; f = noise((p.S, p.S), 1.0, 5); p.H += .06 * f * m
