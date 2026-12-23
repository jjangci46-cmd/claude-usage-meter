"""모형 만들기 도구: 표면 감싸기(갑옷·옷), 회전체, 띠, 합치기, 저장. 단위 m, y 위, 정면 +z."""
import json, gzip, struct, base64, os, numpy as np, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from numpy import sin, cos, pi, radians
from rig import nz, V, axis

LAYER = dict(plain=0, cobble=1, ashlar=2, planks=3, rock=4, metal=5, cloth=6, leather=7, mail=8, dirt=9, roof=10, hair=11)


def rgb(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


class M:
    """재질: 색, 거칠기, 금속, 질감 층, 빛남, 질감 반복(1m에 몇 번)"""
    def __init__(s, col, rough=0.7, metal=0.0, tex='plain', glow=0.0, tile=1.0): s.col = rgb(col) if isinstance(col, str) else np.array(col, float); s.rough, s.metal, s.tex, s.glow, s.tile = rough, metal, LAYER[tex], glow, tile
    def but(s, **k): n = M(s.col, s.rough, s.metal, 'plain', s.glow, s.tile); n.tex = s.tex; [setattr(n, a, rgb(b) if a == 'col' and isinstance(b, str) else LAYER[b] if a == 'tex' else b) for a, b in k.items()]; return n


class Mesh:
    def __init__(s): s.v, s.n, s.uv, s.c, s.m, s.j, s.w, s.f, s.N = [], [], [], [], [], [], [], [], 0

    def add(s, v, f, mat, uv=None, n=None, col=None, skin=None, smooth=True, crease=None):
        """f: 삼각형 배열. crease(도)보다 꺾인 모서리는 각지게 나눈다."""
        v = np.asarray(v, float); f = np.asarray(f, int).reshape(-1, 3)
        e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]; fn = np.cross(e1, e2); ar = np.linalg.norm(fn, axis=1); ok = ar > 1e-12; f, fn, ar = f[ok], fn[ok], ar[ok]
        if uv is None: uv = boxuv(v, f, fn); v, f, uv, src = uv; col = col[src] if col is not None else None; skin = (skin[0][src], skin[1][src]) if skin is not None else None; n = None if n is None else n[src]
        if n is None: v, f, uv, n, src = normals(v, f, uv, 180 if smooth and crease is None else crease if smooth else 1); col = col[src] if col is not None else None; skin = (skin[0][src], skin[1][src]) if skin is not None else None
        k = len(v); s.v.append(v); s.n.append(n); s.uv.append(np.asarray(uv) * mat.tile); s.c.append(np.tile(mat.col, (k, 1)) if col is None else col * (mat.col if len(col.shape) > 1 else 1)); s.m.append(np.tile([mat.rough, mat.metal, mat.tex / 255, mat.glow], (k, 1)))
        if skin is not None: s.j.append(skin[0]); s.w.append(skin[1])
        s.f.append(f + s.N); s.N += k; return s

    def join(s): return dict(v=np.concatenate(s.v), n=np.concatenate(s.n), uv=np.concatenate(s.uv), c=np.concatenate(s.c), m=np.concatenate(s.m), f=np.concatenate(s.f), **(dict(j=np.concatenate(s.j), w=np.concatenate(s.w)) if s.j else {}))


def boxuv(v, f, fn):
    """면이 보는 방향의 두 축으로 질감 좌표를 만든다"""
    a = np.argmax(np.abs(fn), 1); key = f.ravel() * 3 + np.repeat(a, 3); u, inv = np.unique(key, return_inverse=True); src, ax = u // 3, u % 3; p = v[src]
    uv = np.where((ax == 0)[:, None], p[:, [2, 1]], np.where((ax == 1)[:, None], p[:, [0, 2]], p[:, [0, 1]])); return p, inv.reshape(-1, 3), uv, src


def normals(v, f, uv, crease):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); un = fn / np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    _, pid = np.unique(np.round(v * 20000).astype(np.int64), axis=0, return_inverse=True); pid = pid.ravel()
    if crease >= 179:
        N = np.zeros((pid.max() + 1, 3)); [np.add.at(N, pid[f[:, i]], fn) for i in range(3)]; n = N[pid]; return v, f, uv, n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None], np.arange(len(v))
    cp = pid[f].ravel(); cf = np.repeat(np.arange(len(f)), 3); order = np.argsort(cp, kind='stable'); start = np.concatenate([[0], np.flatnonzero(np.diff(cp[order])) + 1, [len(cp)]]); cn = np.zeros((len(cp), 3)); lim = cos(radians(crease))
    for a, b in zip(start[:-1], start[1:]): c = order[a:b]; F = cf[c]; D = un[F] @ un[F].T >= lim; cn[c] = D @ fn[F]
    cn /= np.maximum(np.linalg.norm(cn, axis=1), 1e-12)[:, None]; key = np.concatenate([f.ravel()[:, None], np.round(cn * 60).astype(int)], 1); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); src = f.ravel()[idx]
    return v[src], inv.reshape(-1, 3), np.asarray(uv)[src], cn[idx], src


def grid(nu, nv, close=False):
    """nu×nv 격자의 삼각형. 첫 축이 u."""
    F = []
    for i in range(nu - 1):
        for j in range(nv - (0 if close else 1)): a, b = i * nv + j, i * nv + (j + 1) % nv; c, d = a + nv, b + nv; F += [(a, b, d), (a, d, c)]
    return np.array(F)


class Body:
    """감쌀 대상이 되는 몸"""
    def __init__(s, P, tri, J, W): s.P, s.tri, s.J = P, tri, J; s.W = W; s.t = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(map(int, t)) for t in tri]); s.N = np.zeros_like(P); fn = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]); [np.add.at(s.N, tri[:, i], fn) for i in range(3)]; s.N /= np.maximum(np.linalg.norm(s.N, axis=1), 1e-12)[:, None]
    def hit(s, o, d, far=1.0): r = s.t.ray_cast(Vector(o), Vector(d), far); return r[3] if r[0] is not None else None
    def skin(s, v):
        """가까운 몸 표면의 뼈 무게를 물려받는다"""
        W = np.zeros((len(v), s.W.shape[1]))
        for i, p in enumerate(v):
            q, _, fi, _ = s.t.find_nearest(Vector(p)); t = s.tri[fi]; a, b, c = s.P[t]; q = np.array(q); m = np.stack([a, b, c], 1); bc = np.clip(np.linalg.lstsq(np.vstack([m, np.ones(3) * 10]), np.append(q, 10), rcond=None)[0], 0, 1); W[i] = bc @ s.W[t]
        return W


def top4(W):
    W = np.where(W < 0.02, 0, W); j = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, j, 1); return j, w / np.maximum(w.sum(1, keepdims=True), 1e-9)


def one(n, b): return np.tile([b, 0, 0, 0], (n, 1)), np.tile([1.0, 0, 0, 0], (n, 1))


def shell(body, A, B, t, th, off, front, nt=8, nth=16, far=0.4, smooth=2, rmax=None, both=True, thick=0.006, squash=None):
    """뼈 A→B 둘레를 감싼 판. t=(시작, 끝) 길이 비율, th=(각도 시작, 끝), off(t,θ)는 몸에서 띄울 거리. 결과: 정점, 삼각형, uv"""
    A, B = np.array(A, float), np.array(B, float); ax = nz(B - A); L = np.linalg.norm(B - A); f = nz(np.array(front, float) - ax * (np.array(front, float) @ ax)); s = np.cross(ax, f); full = abs(th[1] - th[0]) >= 359.9
    T = np.linspace(t[0], t[1], nt); TH = np.radians(np.linspace(th[0], th[1], nth + (1 if full else 0)))[:nth]; R = np.zeros((nt, nth))
    for i, a in enumerate(T):
        o = A + ax * L * a
        for j, h in enumerate(TH): r = body.hit(o, f * cos(h) + s * sin(h), far); R[i, j] = r if r is not None else np.nan
    for j in range(nth):
        c = R[:, j]; bad = np.isnan(c)
        if bad.all(): R[:, j] = np.nanmean(R) if not np.isnan(R).all() else 0.06
        elif bad.any(): R[:, j] = np.interp(T, T[~bad], c[~bad])
    if rmax is not None: R = np.minimum(R, rmax if np.isscalar(rmax) else np.array(rmax)[:, None])
    for _ in range(smooth):
        q = np.pad(R, ((1, 1), (0, 0)), 'edge'); R = R * 0.5 + (q[:-2] + q[2:]) * 0.25; q = np.concatenate([R[:, -1:], R, R[:, :1]], 1) if full else np.pad(R, ((0, 0), (1, 1)), 'edge'); R = R * 0.5 + (q[:, :-2] + q[:, 2:]) * 0.25
    O = np.array([[off(a, h) if callable(off) else off for h in np.degrees(TH)] for a in T]); D = f[None] * cos(TH)[:, None] + s[None] * sin(TH)[:, None]; C = A + ax * (T[:, None] * L)
    outer = (C[:, None] + D[None] * (R + O)[..., None]).reshape(-1, 3); inner = (C[:, None] + D[None] * (R + O - thick)[..., None]).reshape(-1, 3)
    cu = R.mean() * TH; uv = np.stack([np.tile(cu, nt), np.repeat(T * L, nth)], 1); F = grid(nt, nth, full)[:, ::-1]; n = nt * nth
    if not both: return outer, F, uv
    E = []
    def edge(a, b): E.extend([(a, b, b + n), (a, b + n, a + n)])
    for j in range(nth - (0 if full else 1)): k = (j + 1) % nth; edge(k, j); edge((nt - 1) * nth + j, (nt - 1) * nth + k)
    if not full:
        for i in range(nt - 1): edge(i * nth, (i + 1) * nth); edge((i + 1) * nth + nth - 1, i * nth + nth - 1)
    return np.vstack([outer, inner]), np.vstack([F, F[:, ::-1] + n, np.array(E)]), np.vstack([uv, uv])


def lathe(prof, seg=20, shape=None, axis_y=True):
    """prof: [(반지름, 높이)], shape(θ, 높이)로 반지름에 곱할 값"""
    P = np.array(prof, float); th = np.linspace(0, 2 * pi, seg + 1); v = []; uv = []; d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); rm = max(P[:, 0].max(), 1e-3)
    for (r, y), l in zip(P, d):
        for h in th: k = shape(h, y) if shape else (1, 1); k = k if hasattr(k, '__len__') else (k, k); v.append((r * sin(h) * k[0], y, r * cos(h) * k[1])); uv.append((h * rm, l))
    return np.array(v), grid(len(P), seg + 1)[:, ::-1] if P[-1, 1] < P[0, 1] else grid(len(P), seg + 1), np.array(uv)


def box(size, at=(0, 0, 0), bevel=0.0):
    x, y, z = [a / 2 for a in size]; b = min(bevel, x * 0.9, y * 0.9, z * 0.9)
    if b <= 0:
        v = np.array([(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]) + at; q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; return v, np.array([t for a, b_, c, d in q for t in ((a, b_, c), (a, c, d))])
    v = []; idx = {}
    for i in (-1, 1):
        for j in (-1, 1):
            for k in (-1, 1):
                for a in range(3): p = np.array([i * x, j * y, k * z]) - b * np.array([i, j, k]) * (np.arange(3) != a); idx[i, j, k, a] = len(v); v.append(p)
    F = []
    def quad(p, n):
        c = np.mean([v[i] for i in p], 0); 
        if np.cross(v[p[1]] - v[p[0]], v[p[2]] - v[p[0]]) @ n < 0: p = p[::-1]
        F.extend([(p[0], p[1], p[2]), (p[0], p[2], p[3])] if len(p) == 4 else [tuple(p)])
    for a in range(3):
        o = [q for q in range(3) if q != a]
        for s in (-1, 1):
            r = []
            for m, n in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k = [0] * 3; k[a] = s; k[o[0]] = m; k[o[1]] = n; r.append(idx[(*k, a)])
            nn = np.zeros(3); nn[a] = s; quad(r, nn)
        for m in (-1, 1):
            for n in (-1, 1):
                k0 = [0] * 3; k0[o[0]] = m; k0[o[1]] = n; k1 = list(k0); k0[a] = -1; k1[a] = 1; nn = np.zeros(3); nn[o[0]] = m; nn[o[1]] = n; quad([idx[(*k0, o[0])], idx[(*k1, o[0])], idx[(*k1, o[1])], idx[(*k0, o[1])]], nn)
    for i in (-1, 1):
        for j in (-1, 1):
            for k in (-1, 1): quad([idx[i, j, k, a] for a in range(3)], np.array([i, j, k]))
    return np.array(v) + at, np.array(F)


def tube(pts, rad, seg=8, cap=True, flat=None, up=(0, 1, 0.01)):
    """길을 따라가는 관. rad: 값 또는 목록. flat=(가로, 세로) 배율로 납작하게"""
    P = np.array(pts, float); n = len(P); rad = np.broadcast_to(rad, n) if np.isscalar(rad) else np.array(rad); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; u = nz(np.cross(T[0], np.array(up, float))); v, uv = [], []; l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); fx, fy = flat or (1, 1)
    for i in range(n):
        u = nz(u - T[i] * (u @ T[i])); w = np.cross(T[i], u)
        for k in range(seg + 1): h = 2 * pi * k / seg; v.append(P[i] + (u * cos(h) * fx + w * sin(h) * fy) * rad[i]); uv.append((k / seg * 2 * pi * rad.max(), l[i]))
    F = list(map(tuple, grid(n, seg + 1)))
    if cap:
        for i, r in ((0, 0), (n - 1, 1)): c = len(v); v.append(P[i]); uv.append((0, l[i])); b = i * (seg + 1); F += [(c, b + k, b + k + 1) if r else (c, b + k + 1, b + k) for k in range(seg)]
    return np.array(v), np.array(F), np.array(uv)


def loft(rings, close=True, caps=(True, True)):
    """같은 점 수의 단면들을 이어 붙인다"""
    R = np.array(rings, float); n, m = R.shape[:2]; v = R.reshape(-1, 3); F = list(map(tuple, grid(n, m, close)))
    for i, r in ((0, 0), (n - 1, 1)):
        if caps[r]: c = len(v); v = np.vstack([v, R[i].mean(0)]); b = i * m; F += [(c, b + k, b + (k + 1) % m) if r else (c, b + (k + 1) % m, b + k) for k in range(m if close else m - 1)]
    return v, np.array(F)


def ball(r, at=(0, 0, 0), seg=14, half=None):
    r = np.broadcast_to(r, 3); n = seg // 2; pr = [(sin(pi * i / n), -cos(pi * i / n)) for i in range(n + 1)]
    if half: pr = [p for p in pr if p[1] >= half]
    v, f, uv = lathe(pr, seg); return v * r + at, f, uv * r.max()


def move(v, R=None, at=(0, 0, 0), s=1.0): v = np.asarray(v) * s; return (v @ np.asarray(R).T if R is not None else v) + np.asarray(at)


def simplify(d, tris):
    """삼각형 수를 줄인다. 속성은 가까운 원래 정점에서 가져온다"""
    import fast_simplification as fs; from scipy.spatial import cKDTree
    if len(d['f']) <= tris: return d
    v, f = fs.simplify(d['v'].astype(np.float32), d['f'].astype(np.uint32), target_count=tris); _, i = cKDTree(d['v']).query(v); return {k: (v.astype(float) if k == 'v' else f if k == 'f' else x[i]) for k, x in d.items()}


# ── 저장 ────────────────────────────────
def reorder(f, n):
    """그래픽카드가 정점을 다시 쓰기 좋게 순서를 바꾼다"""
    import meshoptimizer as mo
    f = np.ascontiguousarray(f.astype(np.uint32).ravel()); o = np.zeros_like(f); mo.optimize_vertex_cache(o, f, vertex_count=n) if 'vertex_count' in mo.optimize_vertex_cache.__code__.co_varnames else mo.optimize_vertex_cache(o, f, len(f), n)
    u, first = np.unique(o, return_index=True); order = u[np.argsort(first)]; back = np.zeros(n, np.int64); back[order] = np.arange(len(order)); return back[o].reshape(-1, 3), order


def u8(x): return np.clip(np.round(x * 255), 0, 255).astype(np.uint8)


def encode(d, scale=None):
    """정점을 작은 정수로 바꾼다. 색은 제곱근으로 담는다."""
    f, o = reorder(d['f'], len(d['v'])); g = {k: x[o] for k, x in d.items() if k != 'f'}; v = g['v']; lo, hi = v.min(0), v.max(0); c, h = (lo + hi) / 2, max((hi - lo).max() / 2, 1e-6); n = len(v)
    a = dict(pos=np.concatenate([np.round((v - c) / h * 32767), np.zeros((n, 1))], 1).astype('<i2'), nrm=np.concatenate([np.round(g['n'] * 127), np.zeros((n, 1))], 1).astype('i1'), uv=np.clip(np.round(g['uv'] * 512), -32768, 32767).astype('<i2'), col=np.concatenate([u8(np.sqrt(np.clip(g['c'], 0, 1) ** 2.2)), np.full((n, 1), 255, np.uint8)], 1), mat=np.concatenate([u8(g['m'][:, :2]), np.round(g['m'][:, 2:3] * 255).astype(np.uint8), u8(g['m'][:, 3:4])], 1))
    if 'ao' in g: a['col'][:, 3] = u8(g['ao'])
    if 'l' in g: a['lit'] = g['l']
    if 'j' in g:
        w = u8(g['w']); w[:, 0] = np.clip(255 - w[:, 1:].astype(int).sum(1), 0, 255); a['jnt'] = g['j'].astype(np.uint8); a['wgt'] = w
    a['idx'] = f.ravel().astype('<u2' if n < 65536 else '<u4'); return dict(center=c.tolist(), half=float(h), verts=n, tris=len(f)), a


def save(path, meta, arrays):
    """작은 머리말 + 배열들. 이웃 값의 차이로 바꾸고 바이트별로 모은 뒤 압축한다."""
    out, info, at = [], [], 0
    for name, a in arrays.items():
        a = np.ascontiguousarray(a); w = a.shape[1] if a.ndim > 1 else 1; q = a.reshape(-1, w); size = a.dtype.itemsize; u = q.astype(q.dtype.str.replace('i', 'u')) if size > 1 or q.dtype != np.uint8 else q; dl = u.copy(); dl[1:] = u[1:] - u[:-1]; b = np.frombuffer(np.ascontiguousarray(dl.T).tobytes(), np.uint8).reshape(-1, size).T.tobytes(); info.append(dict(n=name, t=a.dtype.str[1:], w=w, c=len(q), o=at)); at += len(b); out.append(b)
    h = json.dumps(dict(meta=meta, arrays=info), ensure_ascii=False, separators=(',', ':')).encode(); raw = struct.pack('<I', len(h)) + h + b''.join(out); z = gzip.compress(raw, 9, mtime=0); json.dump(dict(about='게임 모형·동작 자료. gz 는 숫자 배열을 gzip으로 줄여 base64로 적은 것 (js/assets.js 의 pack 이 읽는다)', gz=base64.b64encode(z).decode()), open(path, 'w'), ensure_ascii=False); return os.path.getsize(path)
