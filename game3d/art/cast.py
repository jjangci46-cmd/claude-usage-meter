"""등장인물. 실제 인체 위에 옷과 갑옷을 표면에서 띄워 만들어 입힌다. python cast.py 출력폴더 이름..."""
import sys, os, numpy as np, people, mh, rig, forge
from numpy import sin, cos, pi, radians
from forge import M, Mesh, shell, lathe, tube, loft, ball, box, move, top4, one, grid
from rig import B, NB, nz, V, axis, frame, rx, ry, rz
from PIL import Image
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


class Figure:
    def __init__(s, **k):
        s.r, s.b, s.P, s.W = people.body(**k); s.m = Mesh(); s.J = s.r.p
    def put(s, v, f, mat, uv=None, bone=None, w=None, **k):
        """bone: 한 뼈에 단단히 / w: 직접 준 무게 / 없으면 몸의 무게를 물려받는다"""
        v = np.asarray(v, float); W = w if w is not None else None
        sk = one(len(v), B[bone]) if bone else top4(W if W is not None else s.b.skin(v)); s.m.add(v, f, mat, uv=uv, skin=sk, **k); return s
    def limb(s, a, b, t, off, mat, th=(0, 360), front=(0, 0, 1), bone=None, nt=7, nth=16, **k):
        q = {x: k.pop(x) for x in ('crease', 'col') if x in k}; v, f, uv = shell(s.b, s.J(a), s.J(b), t, th, off, front, nt, nth, **k); return s.put(v, f, mat, uv, bone, **q)

    # ── 몸 ──
    def under(s, mats, puff=0.008, tris=5200):
        """몸에 붙는 속옷·바지·장갑: 몸 표면을 부풀리고 매끈하게. mats: 뼈 묶음별 재질"""
        P = s.b.P.copy(); tri = s.b.tri; own = np.argmax(s.b.W, 1); keep = ~np.isin(own, [B['head']]); t = tri[keep[tri].all(1)]; nb = [[] for _ in P]
        from scipy.sparse import coo_matrix
        e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); A = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(P),) * 2).tocsr(); A.data[:] = 1; deg = np.maximum(np.asarray(A.sum(1)).ravel(), 1)
        Q = P + s.b.N * puff; hand = np.isin(own, [B['handL'], B['handR']])
        for _ in range(9): Q = np.where((hand | ~np.isin(np.arange(len(P)), t))[:, None], Q, Q * 0.4 + (A @ Q) / deg[:, None] * 0.6)
        u = np.unique(t); mp = np.zeros(len(P), int); mp[u] = np.arange(len(u)); d = dict(v=Q[u], f=mp[t], w=s.b.W[u]); d = forge.simplify(d, tris); ow = np.argmax(d['w'], 1)
        for names, mat in mats:
            m = np.isin(ow, [B[n] for n in names]); f = d['f'][m[d['f']].any(1) & (m[d['f']].sum(1) >= 2)]; s.put(d['v'], f, mat, w=d['w']) if len(f) else None
            # 쓰지 않는 정점은 저장할 때 정리된다
        return s

    def head(s, skin='young_caucasian_male', iris='eyes_blue', brow='#d8d4cc', tris=4600, tint=(1, 1, 1), lid=True):
        F, FU, uv, reg = mh.faces(); own = np.argmax(s.W, 1); ok = np.isin(own, [B['head'], B['neck']]) & (reg < 255); f = F[ok[F].all(1)]; fu = FU[ok[F].all(1)]; im = np.asarray(Image.open(f'{mh.DATA}/textures/skin_{skin}_bare.jpg').convert('RGB'), float) / 255
        k = f.ravel() * 100000 + fu.ravel(); u, inv = np.unique(k, return_inverse=True); vi, ui = u // 100000, u % 100000; q = inv.reshape(-1, 4); t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); h, w = im.shape[:2]; c = np.zeros((len(u), 3)); r = 5
        for dx in range(-r, r + 1, 2):
            for dy in range(-r, r + 1, 2): c += im[np.clip(((1 - uv[ui, 1]) * h + dy).astype(int), 0, h - 1), np.clip((uv[ui, 0] * w + dx).astype(int), 0, w - 1)]
        c /= len(range(-r, r + 1, 2)) ** 2; c = c * np.array(tint); n = np.zeros_like(s.P); tr = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); fn = np.cross(s.P[tr[:, 1]] - s.P[tr[:, 0]], s.P[tr[:, 2]] - s.P[tr[:, 0]]); [np.add.at(n, tr[:, i], fn) for i in range(3)]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
        d = dict(v=s.P[vi], n=n[vi], c=c, w=s.W[vi], f=t); d = forge.simplify(d, tris); s.m.add(d['v'], d['f'], M('#ffffff', 0.52, 0, 'plain', tile=8), uv=d['v'][:, [0, 1]], n=d['n'], col=d['c'], skin=top4(d['w']))
        # 눈
        _, V_, F_, U_, uu, _, _ = mh.proxy('eyes_low-poly', s.P); e = np.asarray(Image.open(f'{mh.DATA}/textures/{iris}.png').convert('RGB'), float) / 255; h, w = e.shape[:2]; F_ = np.asarray(F_); k = F_.ravel() * 10000 + U_.ravel(); u, inv = np.unique(k, return_inverse=True); vi, ui = u // 10000, u % 10000; q = inv.reshape(-1, 4); v = V_[vi]; t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); q2, uv2 = v, uu[ui]
        for _ in range(2):                                                                      # 눈동자가 또렷하게 면을 나눈다
            e_ = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); ue, iv = np.unique(e_, axis=0, return_inverse=True); iv = iv.ravel(); mid = len(q2) + iv.reshape(3, -1); q2 = np.vstack([q2, q2[ue].mean(1)]); uv2 = np.vstack([uv2, uv2[ue].mean(1)]); a, b_, c_ = t.T; m0, m1, m2 = mid; t = np.concatenate([np.stack(x, 1) for x in ((a, m0, m2), (m0, b_, m1), (m2, m1, c_), (m0, m1, m2))])
        col = e[np.clip(((1 - uv2[:, 1]) * h).astype(int), 0, h - 1), np.clip((uv2[:, 0] * w).astype(int), 0, w - 1)]; s.m.add(q2, t, M('#ffffff', 0.12, 0), uv=q2[:, :2], col=col * 0.92, skin=one(len(q2), B['head']))
        # 눈썹: 짧은 털 묶음
        if brow:
            eye = {c: s.r_eye(c) for c in 'LR'}
            for c, sg in (('L', 1), ('R', -1)):
                pts = [eye[c] + V(sg * x, y, 0.05) for x, y in ((-0.017, 0.017), (-0.004, 0.0215), (0.010, 0.022), (0.024, 0.0155))]; pts = [V(*(p[:2]), s.surf(p) + 0.0008) for p in pts]; v, f, u = tube(pts, [0.0035, 0.0046, 0.004, 0.0015], 6, flat=(1.0, 0.42), up=(0, 0, 1)); s.put(v, f, M(brow, 0.7, 0, 'hair', tile=20), u, 'head')
        return s
    def r_eye(s, c): return mh.joints(s.P)[f'eye.{c}'][0]
    def surf(s, p): r = s.b.hit((p[0], p[1], 0.4), (0, 0, -1), 0.6); return 0.4 - r if r else p[2]

    # ── 옷 ──
    def torso(s, mat, y=(0.93, 1.50), off=0.014, th=(0, 360), nt=11, nth=28, wide=(0.17, 0.215), **k):
        """허리에서 가슴까지. 팔 쪽으로 새어 나가지 않게 너비를 막는다"""
        a, b = V(0, s.J('hips')[1], 0.0), V(0, s.J('neck')[1], 0.0); L = b[1] - a[1]; t = ((y[0] - a[1]) / L, (y[1] - a[1]) / L); T = np.linspace(*t, nt); q = {x: k.pop(x) for x in ('crease', 'col', 'bone') if x in k}
        v, f, uv = shell(s.b, a, b, t, th, off, (0, 0, 1), nt, nth, rmax=np.interp(T, [0, 0.5, 0.85, 1], [0.2, wide[1] - 0.02, wide[1], 0.15]), **k); return s.put(v, f, mat, uv, **q)

    def skirt(s, mat, y=(1.02, 0.5), rad=(0.165, 0.135), flare=0.13, th=(0, 360), nt=9, nth=30, fold=0.012, folds=9, thick=0.006, z0=0.0, hem=None, col=None):
        """허리에서 늘어지는 자락. 아래로 갈수록 자락 뼈를 따라 흔들린다"""
        full = abs(th[1] - th[0]) >= 359.9; T = np.linspace(0, 1, nt); H = np.radians(np.linspace(th[0], th[1], nth)); v, uv, W = [], [], []
        for i, t in enumerate(T):
            for j, h in enumerate(H):
                f = 1 + flare * t ** 0.8 / 0.15; wob = fold * sin(h * folds + 0.7) * t; yy = y[0] + (y[1] - y[0]) * t + (hem(np.degrees(h)) * t if hem else 0); v.append((sin(h) * (rad[0] * f + wob), yy, z0 + cos(h) * (rad[1] * f + wob))); uv.append((h * 0.19, t * abs(y[1] - y[0]))); k = sm(0.02, 0.42, t); w = np.zeros(NB); w[B['hips']] = 1 - k; a = np.array([max(0, cos(h)), max(0, -cos(h)), max(0, sin(h)), max(0, -sin(h))]) ** 1.6; a /= a.sum(); w[[B['skF'], B['skB'], B['skL'], B['skR']]] = a * k; W.append(w)
        v, uv, W = map(np.array, (v, uv, W)); n = len(v); inn = v.copy(); c = V(0, 0, z0); d = inn - c; d[:, 1] = 0; inn -= d / np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None] * thick; F = grid(nt, nth); E = []
        for j in range(nth - 1): a, b = (nt - 1) * nth + j, (nt - 1) * nth + j + 1; E += [(a, b, b + n), (a, b + n, a + n)]
        if not full:
            for i in range(nt - 1):
                for a, b in ((i * nth, (i + 1) * nth), ((i + 1) * nth + nth - 1, i * nth + nth - 1)): E += [(a, b, b + n), (a, b + n, a + n)]
        F = np.vstack([F, F[:, ::-1] + n, E]); s.put(np.vstack([v, inn]), F, mat, np.vstack([uv, uv]), w=np.vstack([W, W]), col=None if col is None else np.vstack([col(v)] * 2)); return s

    def cape(s, mat, top=1.5, bot=0.34, w0=0.17, w1=0.36, nt=14, nu=17, fold=0.022, z0=-0.135, th=0.005, trim=None):
        """등 뒤 망토"""
        v, uv, W = [], [], []
        for i in range(nt):
            t = i / (nt - 1); y = top + (bot - top) * t
            for j in range(nu):
                u = j / (nu - 1) * 2 - 1; w = w0 + (w1 - w0) * t ** 0.7; z = z0 - 0.10 * t + (1 - t) ** 3 * abs(u) ** 2.4 * 0.13 + fold * sin(u * 9.5 + 0.4) * sm(0, 0.5, t) + 0.05 * abs(u) ** 2 * t; v.append((u * w, y + (1 - abs(u) ** 2) * -0.015 * t, z)); uv.append((u * w, y)); q = np.zeros(NB); a = sm(0, 0.22, t); b = sm(0.25, 0.62, t); c = sm(0.6, 0.95, t); q[B['chest']] = 1 - a; q[B['cape1']] = a * (1 - b); q[B['cape2']] = b * (1 - c); q[B['cape3']] = c; W.append(q)
        v, uv, W = map(np.array, (v, uv, W)); n = len(v); F = grid(nt, nu)[:, ::-1]; E = []
        for a, b in [((nt - 1) * nu + j + 1, (nt - 1) * nu + j) for j in range(nu - 1)] + [(i * nu + nu + 0, i * nu) for i in range(nt - 1)] + [(i * nu + nu - 1, i * nu + 2 * nu - 1) for i in range(nt - 1)]: E += [(a, b, b + n), (a, b + n, a + n)]
        col = np.tile(mat.col, (n, 1));
        if trim is not None: e = np.array([(i >= nt - 1) or j in (0, nu - 1) for i in range(nt) for j in range(nu)]); col[e] = forge.rgb(trim)
        m2 = mat.but(col='#ffffff'); s.put(np.vstack([v, v + V(0, 0, th)]), np.vstack([F, F[:, ::-1] + n, E]), m2, np.vstack([uv, uv]), w=np.vstack([W, W]), col=np.vstack([col, col * 0.7])); return s

    def scarf(s, mat):
        """목에 두른 붉은 목도리와 등 뒤로 날리는 두 자락"""
        n = s.J('neck'); r = np.random.RandomState(4)
        for k, (y, rad, t) in enumerate(((0.012, 0.098, 0.040), (-0.030, 0.112, 0.043), (0.050, 0.090, 0.030))): v, f, u = tube([(sin(h) * rad * 1.05, n[1] + y + 0.012 * cos(h + k) - 0.018 * max(0, cos(h)), n[2] + 0.012 + cos(h) * rad) for h in np.linspace(0, 2 * pi, 29)], [t * (1 + 0.12 * sin(i * 1.9 + k)) for i in range(29)], 10, False, flat=(1.0, 0.72)); s.put(v, f, mat, u, w=s.mix([('chest', 0.6), ('neck', 0.4)], len(v)))
        for sg, L, w0 in ((1, 0.98, 0.075), (-1, 0.80, 0.068)):
            nt, nu = 16, 7; v, uv, W = [], [], []
            for i in range(nt):
                t = i / (nt - 1); y = n[1] - 0.02 - L * t; w = w0 * (0.72 + 0.55 * t)
                for j in range(nu): u = j / (nu - 1) * 2 - 1; v.append((sg * (0.035 + 0.055 * t) + u * w, y, -0.150 - 0.060 * t + 0.016 * sin(u * 5 + sg) * (0.4 + t) + 0.010 * sin(t * 9 + sg))); uv.append((u * w, y)); q = np.zeros(NB); a, b, c = sm(0, 0.16, t), sm(0.22, 0.55, t), sm(0.52, 0.9, t); q[B['chest']] = 1 - a; q[B['cape1']] = a * (1 - b); q[B['cape2']] = b * (1 - c); q[B['cape3']] = c; W.append(q)
            v, uv, W = map(np.array, (v, uv, W)); q = len(v); F = grid(nt, nu)[:, ::-1]; s.put(np.vstack([v, v + V(0, 0, 0.007)]), np.vstack([F, F[:, ::-1] + q]), mat, np.vstack([uv, uv]), w=np.vstack([W, W]))
        return s

    def boots(s, mat, sole, top=0.42, cuff=None, plate=None):
        for c, sg in (('L', 1), ('R', -1)):
            a, t = s.J('foot' + c), s.J('toe' + c); d = nz(V(t[0] - a[0], 0, t[2] - a[2])); x = np.cross(V(0, 1, 0), d); R = []
            for z, w, h, y in ((-0.072, 0.012, 0.03, 0.035), (-0.066, 0.030, 0.075, 0.05), (-0.03, 0.040, 0.115, 0.062), (0.03, 0.043, 0.105, 0.058), (0.09, 0.047, 0.072, 0.040), (0.15, 0.052, 0.054, 0.031), (0.195, 0.047, 0.044, 0.026), (0.225, 0.034, 0.034, 0.022), (0.242, 0.010, 0.016, 0.018)):
                ring = []
                for k in range(14): h_ = 2 * pi * k / 14; cy, sx = cos(h_), sin(h_); yy = y + (h * cy if cy > 0 else y * 0.98 * cy); ring.append(V(a[0], 0, a[2]) + d * z + x * w * np.sign(sx) * abs(sx) ** 0.75 + V(0, max(yy, 0.004), 0))
                R.append(ring)
            v, f = loft(R); w = np.zeros((len(v), NB)); z = (v - a) @ d; k = sm(0.09, 0.15, z); w[:, B['toe' + c]] = k; w[:, B['foot' + c]] = 1 - k; s.put(v, f, mat, w=w, crease=50)
            v2 = v.copy(); v2[:, 1] = np.minimum(v2[:, 1], 0.012); s.put(v2 + V(0, 0, 0), f, sole, w=w, crease=30)
            y0, y1 = s.J('foot' + c)[1], s.J('shin' + c)[1]; T = lambda y: (y1 - y) / (y1 - y0); s.limb('shin' + c, 'foot' + c, (T(top), T(0.075)), lambda t, h: 0.012 + 0.012 * max(0, 1 - abs(t - T(top)) * 9), mat, nt=9, nth=16, far=0.16)
            if cuff: s.limb('shin' + c, 'foot' + c, (T(top + 0.012), T(top - 0.055)), 0.026, cuff, nt=3, nth=16, far=0.16)
            if plate: s.limb('shin' + c, 'foot' + c, (T(0.45), T(0.13)), lambda t, h: 0.024 + 0.010 * max(0, cos(radians(h))) ** 6 + 0.008 * (t < T(0.44)), plate, th=(-98, 98), nt=8, nth=13, far=0.16, front=d, bone='shin' + c, crease=45)
        return s

    def cuirass(s, mat, trim=None, ridge=0.016, y=(1.06, 1.475), back=True, belly=0.022):
        off = lambda t, h: 0.022 + ridge * max(0, cos(radians(h))) ** 10 + belly * np.exp(-((t - 0.33) / 0.16) ** 2) * max(0, cos(radians(h))) ** 1.5; s.torso(mat, y, off, (-100, 100), 10, 23, bone='chest', smooth=3, crease=55, thick=0.008)
        if back: s.torso(mat, y, 0.022, (84, 276), 9, 19, bone='chest', smooth=3, crease=55, thick=0.008)
        if trim: s.torso(trim, (y[1] - 0.022, y[1]), lambda t, h: 0.031 + ridge * max(0, cos(radians(h))) ** 10 * 0.6, (0, 360), 3, 34, bone='chest'); s.torso(trim, (y[0], y[0] + 0.02), 0.032, (0, 360), 3, 34, bone='chest')
        return s

    def pauldron(s, c, mat, trim=None, lames=3, size=1.0, spike=None):
        sg = 1 if c == 'L' else -1; a, e = s.J('arm' + c), s.J('fore' + c); d = nz(e - a); up = nz(V(sg * 0.75, 0.9, 0)); up = nz(up - d * (up @ d) * 0.4)
        for i in range(lames):
            r = (0.108 - 0.008 * i) * size; at = a + d * (0.012 + 0.045 * i) + up * 0.008; ax = nz(up * (1 - 0.18 * i) + d * 0.22 * i); pr = [(r * sin(q), r * cos(q) * 0.86) for q in np.radians(np.linspace(4 if i == 0 else 16, 88, 9))]; v, f, uv = lathe(pr, 22, lambda h, y: (1.0, 1.06)); X = nz(np.cross(ax, V(0, 0, 1))); Z = np.cross(X, ax); R = np.stack([X, ax, Z], 1); v = move(v, R, at); s.put(v, f, mat, uv, w=s.mix([('arm' + c, 0.55), ('clav' + c, 0.45)], len(v)), crease=60)
            q = np.linspace(0, 2 * pi, 23); p = [move([(r * sin(h) * 1.0, r * cos(radians(88)) * 0.86, r * 1.06 * cos(h))], R, at)[0] for h in q]; v, f, uv = tube(p, 0.0055 * size, 6, False); s.put(v, f, trim or mat, uv, w=s.mix([('arm' + c, 0.55), ('clav' + c, 0.45)], len(v)))
        if spike: v, f, uv = lathe([(0.03, 0), (0.018, 0.05), (0.001, 0.15)], 10); s.put(move(v, R, a + up * 0.09), f, spike, uv, w=s.mix([('arm' + c, 0.55), ('clav' + c, 0.45)], len(v)))
        return s
    def mix(s, parts, n): w = np.zeros((n, NB)); [w.__setitem__((slice(None), B[b]), k) for b, k in parts]; return w

    def arms(s, sleeve, brace=None, upper=None, elbow=None, cuffs=None, puff=0.014):
        for c in 'LR':
            s.limb('arm' + c, 'fore' + c, (-0.18, 1.06), lambda t, h: puff + 0.006 * sin(t * 17), sleeve, nt=9, nth=14, far=0.13); s.limb('fore' + c, 'hand' + c, (-0.06, 0.95), lambda t, h: puff * (1 - 0.35 * t) + 0.004 * sin(t * 21), sleeve, nt=8, nth=14, far=0.12)
            if upper: s.limb('arm' + c, 'fore' + c, (0.36, 0.84), 0.021, upper, nt=5, nth=16, far=0.13, bone='arm' + c, crease=50)
            if brace: s.limb('fore' + c, 'hand' + c, (0.16, 0.97), lambda t, h: 0.019 + 0.012 * max(0, t - 0.75) + (0.004 if t < 0.2 else 0), brace, nt=7, nth=16, far=0.12, bone='fore' + c, crease=50)
            if cuffs: s.limb('fore' + c, 'hand' + c, (0.80, 0.97), 0.024, cuffs, nt=3, nth=16, far=0.12, bone='fore' + c)
            if elbow: e = s.J('fore' + c); d = nz(nz(s.J('arm' + c) - e) + nz(s.J('hand' + c) - e)) * -1; v, f, uv = ball(0.058, seg=14); v = v * V(1, 1, 1); s.put(v + e + d * 0.004, f, elbow, uv, w=s.mix([('arm' + c, 0.5), ('fore' + c, 0.5)], len(v)))
        return s
    def legs(s, cuisse=None, knee=None):
        for c in 'LR':
            if cuisse: s.limb('thigh' + c, 'shin' + c, (0.30, 0.90), 0.024, cuisse, th=(-110, 110), nt=7, nth=15, far=0.2, bone='thigh' + c, crease=50)
            if knee: k = s.J('shin' + c); v, f, uv = lathe([(0.001, 0.052), (0.03, 0.045), (0.056, 0.022), (0.066, -0.012)], 16); s.put(move(v, frame(V(1, 0, 0), V(0, -1, 0)) , k + V(0, 0.0, 0.052)), f, knee, uv, w=s.mix([('thigh' + c, 0.5), ('shin' + c, 0.5)], len(v)), crease=60)
        return s
    def belt(s, y, mat, h=0.05, off=0.03, buckle=None, tilt=0.0):
        s.torso(mat, (y - h / 2, y + h / 2), off, (0, 360), 3, 30, bone='hips')
        if buckle: z = s.surf(V(0, y, 0)) + off + 0.004; v, f = box((h * 1.25, h * 1.15, 0.012), (0, y, z), 0.004); s.put(v, f, buckle, bone='hips'); v, f = box((h * 0.7, h * 0.6, 0.014), (0, y, z + 0.002), 0.003); s.put(v, f, mat, bone='hips')
        return s
    def pouch(s, x, y, z, mat, size=(0.075, 0.085, 0.045), yaw=0): v, f = box(size, (0, 0, 0), 0.012); s.put(move(v, ry(yaw), (x, y, z)), f, mat, bone='hips', crease=60); return s
    def strap(s, a, b, mat, w=0.036, off=0.026, back=False, n=15):
        """어깨에서 허리로 비스듬히 두르는 가죽끈"""
        a, b = V(*a), V(*b); L, R = [], []; sz = -1 if back else 1
        for i in range(n):
            t = i / (n - 1); y = a[1] + (b[1] - a[1]) * t; x = a[0] + (b[0] - a[0]) * t; d = nz(V(x, 0, sz * max(0.02, 0.17 * np.sqrt(max(0.02, 1 - (x / 0.19) ** 2))))); h = s.b.hit((0, y, 0), d, 0.4) or 0.14; h = min(h, 0.2); q = V(0, y, 0) + d * (h + off); tg = nz(b - a); wv = nz(np.cross(tg, d)) * w / 2; L.append((q + wv, d)); R.append((q - wv, d))
        v = [p + d * k for k in (0, -0.007) for row in (L, R) for p, d in row]; F = []
        for i in range(n - 1): A, B_, C, D = i, i + 1, n + i, n + i + 1; F += [(A, B_, D), (A, D, C), (2 * n + A, 2 * n + D, 2 * n + B_), (2 * n + A, 2 * n + C, 2 * n + D), (A, 2 * n + A, 2 * n + B_), (A, 2 * n + B_, B_), (C, D, 2 * n + D), (C, 2 * n + D, 2 * n + C)]
        uv = [(k * w, i * 0.04) for k in (0, 1, 0, 1) for i in range(n)]; s.put(v, F, mat, uv, crease=50); return s

    def save(s, path, lo=None):
        d = clean(s.m.join()); d['ao'] = shade(d); q, a = forge.encode(d); meta = dict(mesh=q, rest=[[round(float(x), 5) for x in p] for p in s.r.J])
        if lo: e = forge.simplify(d, lo); e['n'] = renormal(e); q2, b = forge.encode(e); meta['lo'] = q2; a.update({'lo_' + k: v for k, v in b.items()})      # 멀리 있을 때 쓰는 가벼운 모형
        n = forge.save(path, meta, a); print(os.path.basename(path), f'{q["verts"]}점 {q["tris"]}면', f'가벼운 쪽 {meta["lo"]["tris"]}면' if lo else '', f'{n // 1024}KB', flush=True)


def renormal(d):
    v, f = d['v'], d['f']; fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.zeros_like(v); [np.add.at(n, f[:, i], fn) for i in range(3)]; l = np.linalg.norm(n, axis=1, keepdims=True); return np.where(l > 1e-9, n / np.maximum(l, 1e-9), d['n'])


def clean(d):
    u, f = np.unique(d['f'], return_inverse=True); return {k: (f.reshape(-1, 3) if k == 'f' else x[u]) for k, x in d.items()}


def shade(d, rays=40, far=0.45, floor=0.32):
    """가려진 틈을 어둡게: 정점마다 반구로 빛줄기를 쏴 본다"""
    from mathutils import Vector; from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([tuple(p) for p in d['v']], [tuple(map(int, x)) for x in d['f']]); r = np.random.RandomState(1); D = r.normal(size=(rays, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; out = np.ones(len(d['v'])); key, idx, inv = np.unique(np.concatenate([np.round(d['v'] * 400), np.round(d['n'] * 3)], 1), axis=0, return_index=True, return_inverse=True); q = np.zeros(len(idx))
    for i, k in enumerate(idx):
        n = d['n'][k]; o = Vector(d['v'][k] + n * 0.006); E = D + n * 1.02; E /= np.linalg.norm(E, axis=1)[:, None]; s = 0
        for e in E: h = t.ray_cast(o, Vector(e), far); s += 1 if h[0] is None else min(1, h[3] / far) ** 0.7 * 0.8
        q[i] = s / rays
    out = q[inv.ravel()]; return floor + (1 - floor) * np.clip(out * 1.12, 0, 1) ** 1.25


# ── 무기: 손잡이 가운데가 원점, 칼끝 +x, 날 +y ──
def sword(length=0.92, wide=0.046, grip=0.20, guard=0.24, steel=M('#c9ced6', 0.24, 1.0, 'metal'), gold=M('#b98a3c', 0.3, 1.0, 'metal'), leather=M('#3a1f1a', 0.6, 0, 'leather', tile=6), core=None, notch=0):
    m = Mesh(); R = []; g = grip / 2
    for i in range(15):
        t = i / 14; x = g + 0.012 + length * t; w = wide / 2 * (1 - 0.32 * t) * (1 if t < 0.86 else np.sqrt(max(0, 1 - ((t - 0.86) / 0.14) ** 2)) * 0.98 + 0.02); k = 0.0055 * (1 - 0.45 * t); fu = 0.45 if t < 0.62 else 1.0; w2 = w * (1 + (0.12 * abs(sin(i * 2.7)) * notch)); R.append([(x, w2, 0), (x, w * 0.34, k), (x, 0, k * fu), (x, -w * 0.34, k), (x, -w2, 0), (x, -w * 0.34, -k), (x, 0, -k * fu), (x, w * 0.34, -k)])
    v, f = loft(R); m.add(v, f, steel, crease=22)
    if core: v, f = loft([[(x, y * 0.006 * (1 - t * 0.5), z * 0.0062) for y, z in ((1, 0), (0, 1), (-1, 0), (0, -1))] for t in np.linspace(0, 1, 6) for x in [g + 0.05 + length * 0.72 * t]]); m.add(v, f, core)
    v, f, uv = tube([(g + 0.004 + 0.012 * abs(a) ** 2, a * guard / 2, 0) for a in np.linspace(-1, 1, 9)], [0.011, 0.0085, 0.0075, 0.009, 0.012, 0.009, 0.0075, 0.0085, 0.011], 8); m.add(v, f, gold, uv); v, f = box((0.03, 0.05, 0.028), (g + 0.004, 0, 0), 0.006); m.add(v, f, gold, crease=40)
    v, f, uv = tube([(x, 0, 0) for x in np.linspace(-g, g, 13)], [0.0135 + 0.0014 * (i % 2) for i in range(13)], 10, flat=(1, 1.25)); m.add(v, f, leather, uv); v, f, uv = ball((0.021, 0.026, 0.017), (-g - 0.016, 0, 0), 14); m.add(v, f, gold, uv); return m


def curved(length, w, curve, steel, edge, n=17):
    """초승달처럼 휜 외날. 날은 -y 쪽"""
    m = Mesh(); R = []
    for i in range(n): t = i / (n - 1); x = .112 + length * t; y = curve * (t ** 1.8) - .02 * sin(t * pi); k = w * (1 - .15 * t) * np.sqrt(max(.0004, 1 - max(0, (t - .62) / .38) ** 2)); R.append([(x, y + k * .5, 0), (x, y + k * .28, .0052), (x, y - k * .1, .0046), (x, y - k * .5, 0), (x, y - k * .1, -.0046), (x, y + k * .28, -.0052)])
    v, f = loft(R); m.add(v, f, steel, crease=24); v, f, uv = tube([(q[3][0], q[3][1] + .002, 0) for q in R], .0022, 5); m.add(v, f, edge, uv); return m


def blades():
    """렌이 갈아 쥐는 검들. 손잡이 가운데가 원점, 칼날이 +x"""
    O = {}; dk = M('#6a6274', .30, .6, 'metal', tile=3); red = M('#ff3a2a', .4, 0, glow=.9); lea = M('#1c1416', .7, 0, 'leather', tile=6); go = M('#d9a441', .28, 1, 'metal', tile=3); iv = M('#efe6d2', .4, 0, 'rock', tile=4); ice = M('#9ae0ff', .1, .1, glow=.30); blu = M('#5ab8ff', .4, 0, glow=.9); fl = lambda *a: M(*a)
    def grip(m, g=.10, c=lea, pom=go, r=.0145): v, f, uv = tube([(x, 0, 0) for x in np.linspace(-g, g, 13)], [r + .0014 * (i % 2) for i in range(13)], 10, flat=(1, 1.25)); m.add(v, f, c, uv); v, f, uv = ball((.024, .028, .020), (-g - .018, 0, 0), 12); m.add(v, f, pom, uv); return m
    # 카르둔: 넓고 이 빠진 흑철 대검
    m = Mesh(); R_ = []; r = np.random.RandomState(4)
    for i in range(19): t = i / 18; x = .135 + 1.02 * t; w = (.062 + .010 * sin(t * 9)) * (1 if t < .82 else max(.03, 1 - ((t - .82) / .18) ** 1.4)); n1, n2 = r.uniform(.92, 1.06, 2); R_.append([(x, w * n1, 0), (x, w * .55, .010), (x, 0, .0065), (x, -w * .55, .010), (x, -w * n2, 0), (x, -w * .55, -.010), (x, 0, -.0065), (x, w * .55, -.010)])
    v, f = loft(R_); m.add(v, f, dk, crease=20); [m.add(*(lambda q: (q[0], q[1], red, q[2]))(tube([(x, .010 * (-1) ** i, z) for i, x in enumerate(np.linspace(.20, .92, 9))], .0035, 5))) for z in (-.008, .008)]; v, f = box((.05, .34, .034), (.115, 0, 0), .008); m.add(v, f, dk, crease=30)
    for e in (-1, 1): v, f, uv = tube([(.115, e * .16, 0), (.17, e * .20, 0), (.23, e * .19, 0)], [.016, .012, .002], 7); m.add(v, f, M('#4a4450', .3, 1, 'metal', tile=3), uv)
    O['black'] = grip(m, .13, lea, dk, .016)
    # 종지기의 검: 청동 날, 종 모양 코등이
    m = sword(.93, .056, .20, .10, M('#c8955a', .25, 1, 'metal', tile=2), go, M('#4a2a1a', .6, 0, 'leather', tile=6), M('#ffd87a', .4, 0, glow=.7)); v, f, uv = lathe([(.052, 0), (.050, .006), (.036, .030), (.026, .060), (.014, .074), (.001, .076)], 20); v = np.stack([.185 - v[:, 1], v[:, 0], v[:, 2]], 1); m.add(v, f[:, ::-1], go, uv, crease=50); v, f, uv = tube([(.108 + .004 * cos(a), .056 * sin(a), .056 * cos(a)) for a in np.linspace(0, 2 * pi, 21)], .005, 6, False); m.add(v, f, go, uv)
    for e in (-1, 1): v, f, uv = ball(.012, (.115, e * .075, 0), 10); m.add(v, f, M('#fff0b8', .3, 0, glow=.5), uv)
    O['bell'] = m
    # 늑대 송곳니: 휜 뼈 칼날과 검은 털
    m = curved(.90, .074, .15, iv, M('#ff5a4a', .3, 0, glow=.35)); 
    for i in range(26): a = 2 * pi * i / 26; b = V(.085, .020 * cos(a), .020 * sin(a)); d = V(.06 + .03 * (i % 3) / 2, .050 * cos(a), .050 * sin(a)); q = np.array([b + V(0, -.008 * sin(a), .008 * cos(a)), b - V(0, -.008 * sin(a), .008 * cos(a)), b + d]); m.add(np.vstack([q, q]), [(0, 1, 2), (3, 5, 4)], M('#1c2030', .9), crease=20)
    for i in range(3): v, f, uv = tube([(.16 + i * .10, .052 + .012 * i, 0), (.19 + i * .10, .085 + .014 * i, 0)], [.012, .001], 6); m.add(v, f, iv, uv)
    O['wolf'] = grip(m, .10, M('#5a1a1e', .8, 0, 'leather', tile=6), iv)
    # 흑일호의 닻: 닻가지 코등이와 번개 줄기
    m = sword(1.0, .058, .22, .06, M('#93a6d0', .25, .7, 'metal', tile=2), M('#6a7088', .35, .8, 'metal', tile=3), lea)
    for e in (-1, 1): v, f, uv = tube([(.11, 0, 0), (.10, e * .075, 0), (.135, e * .135, 0), (.20, e * .15, 0)], [.015, .014, .012, .003], 8); m.add(v, f, M('#6a7088', .35, .8, 'metal', tile=3), uv); v, f = box((.05, .032, .010), (.185, e * .150, 0), .003); m.add(v, f, M('#6a7088', .35, .8, 'metal', tile=3), crease=30)
    for z in (-.0062, .0062): v, f, uv = tube([(.17 + i * .062, (.010 if i % 2 else -.010), z) for i in range(12)], .0028, 5); m.add(v, f, blu, uv)
    for i in range(3): v, f, uv = tube([(-.135 - i * .036 + .020 * cos(a), .013 * sin(a) * (i % 2), .013 * sin(a) * (1 - i % 2)) for a in np.linspace(0, 2 * pi, 13)], .0045, 5, False); m.add(v, f, dk, uv)
    O['storm'] = m
    # 세리온의 발톱: 얼음 결정 칼날
    m = Mesh(); shard = lambda a, b, w, mt: m.add(*(lambda q: (q[0], q[1], mt))(loft([[tuple(np.array(a) + (np.array(b) - a) * t + V(0, w * k * cos(h), w * .30 * k * sin(h))) for h in np.linspace(0, 2 * pi, 7)[:-1]] for t, k in ((0, .5), (.18, 1), (.62, .8), (1, .01))])), crease=20); shard((.09, 0, 0), (1.10, .02, 0), .046, ice); shard((.12, .03, .004), (.62, .085, 0), .024, ice); shard((.12, -.03, -.004), (.48, -.075, 0), .021, ice); shard((.30, .015, 0), (.82, .060, 0), .018, M('#e4f8ff', .1, .1, glow=.45))
    for e in (-1, 1): shard((.10, 0, 0), (.16, e * .16, 0), .020, ice)
    v, f, uv = tube([(.09, .0, 0), (1.0, .015, 0)], [.006, .001], 5); m.add(v, f, M('#ffffff', .3, 0, glow=.8), uv); O['frost'] = grip(m, .10, M('#2a4a6a', .7, 0, 'leather', tile=6), ice)
    O['knight'] = sword()
    # 검은 태양의 조각: 불꽃처럼 물결치는 검은 날
    m = Mesh(); R_ = []
    for i in range(41): t = i / 40; x = .12 + 1.04 * t; c = .016 * sin(t * 22) * (1 - .4 * t); w = .036 * (1 - .35 * t) * (1 if t < .88 else max(.02, 1 - ((t - .88) / .12) ** 1.5)); R_.append([(x, c + w, 0), (x, c + w * .3, .006), (x, c - w * .3, .006), (x, c - w, 0), (x, c - w * .3, -.006), (x, c + w * .3, -.006)])
    v, f = loft(R_); m.add(v, f, M('#2a1c2c', .20, .6, 'metal', tile=2), crease=24)
    for k in (0, 3): v, f, uv = tube([q[k] for q in R_], .0026, 5); m.add(v, f, M('#ff2a4a', .4, 0, glow=1.0), uv)
    v, f, uv = lathe([(.040, -.010), (.044, 0), (.040, .010)], 20); v = np.stack([v[:, 0] + .108, v[:, 2], v[:, 1]], 1); m.add(v, f, M('#050308', .3), uv)
    for i in range(12): a = 2 * pi * i / 12; q = V(.108, 0, 0); d = V(cos(a), sin(a), 0); t = V(-sin(a), cos(a), 0); L = .10 if i % 3 == 0 else .070; w = np.array([q + d * .040 - t * .010, q + d * .040 + t * .010, q + d * L, q + d * .042 + V(0, 0, .009), q + d * .042 - V(0, 0, .009)]); abs(cos(a)) < .95 and m.add(w, [(0, 2, 3), (3, 2, 1), (1, 2, 4), (4, 2, 0)], go, crease=20)
    O['sun'] = grip(m, .11, lea, M('#ff2a4a', .4, 0, glow=.6)); return O


def ashka():
    """용골총 아슈카(왼손): 총열이 +x, 아래쪽이 +y. 뼈와 뿔로 된 외형 모형"""
    m = Mesh(); bone = M('#e8dcc2', 0.42, 0.0, 'rock', tile=5); dark = M('#5b4030', 0.6, 0, 'leather', tile=8); steel = M('#6e6672', 0.32, 1, 'metal', tile=4); hot = M('#ff7a2a', 0.5, 0, glow=0.75)
    v, f, uv = tube([(x, -0.028, 0) for x in np.linspace(0.02, 0.52, 9)], [0.021, 0.020, 0.0185, 0.018, 0.0175, 0.017, 0.0165, 0.0175, 0.021], 12); m.add(v, f, steel, uv); v, f, uv = tube([(0.515, -0.028, 0), (0.524, -0.028, 0)], 0.0115, 10); m.add(v, f, hot, uv)
    for i in range(7): x = 0.09 + i * 0.056; v, f, uv = tube([(x + 0.010 * sin(h), -0.028 + 0.0245 * cos(h) * (1.2 if cos(h) < 0 else 1.0), 0.0245 * sin(h)) for h in np.linspace(0.5, 2 * pi - 0.5, 13)], np.interp(np.linspace(0, 1, 13), [0, 0.5, 1], [0.003, 0.0068, 0.003]), 6); m.add(v, f, bone, uv)      # 갈비뼈가 총열을 감싼다
    v, f, uv = tube([(-0.10, 0.085, 0), (-0.045, 0.035, 0), (0.0, 0.0, 0), (0.08, -0.008, 0), (0.24, -0.006, 0), (0.36, -0.010, 0)], [0.017, 0.0205, 0.024, 0.021, 0.0165, 0.007], 10, flat=(0.8, 1.15)); m.add(v, f, dark, uv); v, f, uv = ball((0.024, 0.028, 0.02), (-0.112, 0.098, 0), 12); m.add(v, f, bone, uv)
    v, f = loft([[(x, -0.028 + y * h, z * w) for y, z in ((1, 0.55), (1, -0.55), (0.2, -1), (-0.7, -0.8), (-1, 0), (-0.7, 0.8), (0.2, 1))] for x, h, w in ((0.015, 0.020, 0.018), (0.05, 0.030, 0.027), (0.10, 0.033, 0.029), (0.15, 0.026, 0.024), (0.20, 0.022, 0.0215))]); m.add(v, f, bone, crease=50)     # 용머리 모양 몸통
    for s in (-1, 1): v, f, uv = tube([(0.06, -0.052, s * 0.018), (0.01, -0.078, s * 0.030), (-0.055, -0.086, s * 0.034), (-0.11, -0.070, s * 0.030)], [0.0095, 0.008, 0.005, 0.0012], 7); m.add(v, f, bone, uv); v, f, uv = ball((0.008, 0.006, 0.004), (0.115, -0.040, s * 0.0265), 8); m.add(v, f, hot, uv)
    v, f, uv = tube([(0.02, 0.03, 0), (0.05, 0.052, 0), (0.09, 0.05, 0), (0.105, 0.018, 0)], 0.0032, 6); m.add(v, f, steel, uv); v, f, uv = tube([(0.055, 0.012, 0), (0.052, 0.036, 0)], 0.003, 6); m.add(v, f, steel, uv); return m


def musket():
    m = Mesh(); wood = M('#5a3420', 0.5, 0, 'planks', tile=2.0); steel = M('#8d8a90', 0.32, 1, 'metal', tile=3); brass = M('#b98a3c', 0.35, 1, 'metal')
    v, f, uv = tube([(-0.40, 0.075, 0), (-0.30, 0.060, 0), (-0.14, 0.028, 0), (-0.04, 0.012, 0), (0.06, 0.0, 0), (0.4, -0.002, 0), (0.80, -0.004, 0)], [0.030, 0.029, 0.021, 0.0185, 0.022, 0.018, 0.015], 10, flat=(0.72, 1.35)); m.add(v, f, wood, uv); v, f = box((0.012, 0.09, 0.042), (-0.405, 0.077, 0), 0.004); m.add(v, f, brass)
    v, f, uv = tube([(0.05, -0.026, 0), (1.10, -0.026, 0)], [0.0145, 0.0105], 12); m.add(v, f, steel, uv); v, f = box((0.13, 0.034, 0.012), (0.03, -0.006, -0.020), 0.004); m.add(v, f, steel, crease=40); v, f, uv = tube([(0.0, -0.02, -0.024), (-0.018, -0.052, -0.024), (0.012, -0.062, -0.024)], [0.006, 0.006, 0.008], 6); m.add(v, f, steel, uv)
    for x in (0.3, 0.55, 0.78): v, f, uv = tube([(x + dx, -0.012 + 0.024 * cos(h), 0.0175 * sin(h)) for dx in (0,) for h in np.linspace(0, 2 * pi, 13)], 0.0042, 6, False); m.add(v, f, brass, uv)
    v, f, uv = tube([(-0.03, 0.03, 0), (0.0, 0.055, 0), (0.045, 0.052, 0), (0.06, 0.02, 0)], 0.0034, 6); m.add(v, f, brass, uv); R = [[(x, -0.026 + 0.018 + y * w, z * 0.004) for y, z in ((1, 0), (0, 1), (-1, 0), (0, -1))] for x, w in ((1.04, 0.012), (1.10, 0.014), (1.42, 0.010), (1.50, 0.001))]; v, f = loft(R); m.add(v, f, steel, crease=20); return m


def spear():
    m = Mesh(); v, f, uv = tube([(x, 0, 0) for x in np.linspace(-0.85, 1.05, 7)], 0.0145, 8); m.add(v, f, M('#4a2f22', 0.6, 0, 'planks', tile=3), uv); R = [[(1.03 + x, y * w, z * k) for y, z in ((1, 0), (0, 1), (-1, 0), (0, -1))] for x, w, k in ((0, 0.016, 0.016), (0.05, 0.018, 0.016), (0.09, 0.040, 0.010), (0.30, 0.020, 0.007), (0.38, 0.001, 0.001))]; v, f = loft(R); m.add(v, f, M('#c2c6cc', 0.28, 1, 'metal'), crease=22); return m


def shield(field='#5c1a1e', rim='#3b3a42'):
    """세워 든 큰 방패: +x가 위, +y가 앞(적 쪽)"""
    m = Mesh(); v, uv, c = [], [], []; n, k = 15, 13; f0, dk, gd = forge.rgb(field), forge.rgb('#0c090d'), forge.rgb('#c08a3a')
    def outline(t): return 0.27 if t < 0.55 else 0.27 * np.sqrt(max(0.0, 1 - ((t - 0.55) / 0.45) ** 1.7))
    for i in range(n):
        t = i / (n - 1); w = outline(t)
        for j in range(k): u = j / (k - 1) * 2 - 1; x, z = 0.44 - t * 1.0, u * w; v.append((x, 0.075 - 0.085 * (z / 0.27) ** 2 - 0.05 * (t - 0.4) ** 2, z)); uv.append((z, x)); r = np.hypot(z, x - 0.06); a = np.arctan2(z, x - 0.06); sun = r < 0.085 or (r < 0.15 + 0.035 * cos(a * 12) and r > 0.10); c.append(dk if r < 0.085 else gd if sun else f0)
    v, uv, c = map(np.array, (v, uv, c)); F = grid(n, k); q = len(v); m.add(np.vstack([v, v - V(0, 0.014, 0)]), np.vstack([F, F[:, ::-1] + q]), M('#ffffff', 0.5, 0.15, 'planks', tile=1.4), np.vstack([uv, uv]), col=np.vstack([c, c * 0.4]))
    e = [v[j] for j in range(k)] + [v[i * k + k - 1] for i in range(1, n)] + [v[(n - 1) * k + j] for j in range(k - 2, -1, -1)] + [v[i * k] for i in range(n - 2, -1, -1)]; t, f, u = tube(e, 0.0115, 7, False); m.add(t, f, M(rim, 0.35, 1, 'metal'), u); t, f, u = ball((0.05, 0.03, 0.05), (0.06, 0.072, 0), 16); m.add(t, f, M(rim, 0.3, 1, 'metal'), u); return m


def hold(fig, mesh, bone, k=1.0, R=None):
    """무기를 무기 뼈에 붙인다"""
    d = mesh.join(); at = fig.r.J[B[bone]]; v = move(d['v'], R, at, k); n = d['n'] @ np.asarray(R).T if R is not None else d['n']; fig.m.v.append(v); fig.m.n.append(n); fig.m.uv.append(d['uv']); fig.m.c.append(d['c']); fig.m.m.append(d['m']); j, w = one(len(v), B[bone]); fig.m.j.append(j); fig.m.w.append(w); fig.m.f.append(d['f'] + fig.m.N); fig.m.N += len(v); return fig


# ── 머리카락: 끝이 가늘어지는 다발 ──
def hair(s, mat, seed=3, n=130, length=(0.10, 0.19), back=1.0, wind=(0.0, 0.0, -0.4), fringe=True, w0=0.016, droop=0.9, lift=0.42):
    r = np.random.RandomState(seed); top = s.P[np.argmax(s.W, 1) == B['head']]; hy = top[:, 1].max(); c = V(0, hy - 0.105, top[:, 2].mean() - 0.012); dirs = []
    i = 0; g = (1 + 5 ** 0.5) / 2
    while len(dirs) < n and i < n * 6:
        k = (i + 0.5) / (n * 1.72); y = 1 - k * 1.5; i += 1
        if y < -0.62: break
        a = 2 * pi * i / g; q = np.sqrt(max(0, 1 - y * y)); d = V(sin(a) * q, y, cos(a) * q); front = d[2]
        if front > 0.28 and y < 0.50 + 0.12 * abs(d[0]): continue                                   # 얼굴은 비운다
        if abs(d[0]) > 0.62 and front > 0.02 and y < 0.12: continue                                  # 귀 앞
        dirs.append(d)
    cap = []                                                                                        # 두피를 덮는 바탕
    v, f, uv = ball(1.0, seg=26); keep = lambda d: d[1] > (0.52 if d[2] > 0.3 else 0.52 - (0.3 - d[2]) * 1.45); ok = np.array([keep(d) for d in v]); f = f[ok[f].all(1)]
    def scalp(d, o): h = s.b.hit(c, d, 0.3); return c + d * ((h or 0.1) + o)
    s.put(np.array([scalp(nz(d), 0.006) for d in v]), f, mat, uv * 1.0, 'head')
    for d in dirs:
        root = scalp(d, 0.0); L = r.uniform(*length) * (1.15 if d[2] < -0.2 else 0.85) * (back if d[2] < 0 else 1); down = V(0, -1, 0); flow = nz(d * 0.55 + V(d[0] * 0.35, 0.10 if d[1] > 0.6 else -0.35, -0.50 if d[1] > 0.35 and d[2] < 0.55 else 0.1) + r.normal(size=3) * 0.16); flow = nz(flow - d * (flow @ d) * 0.75); p = [root - d * 0.004]; q = nz(d * lift + flow * 0.9); st = L / 6
        if fringe and d[2] > 0.35: flow = nz(V(d[0] * 1.1 + r.normal() * 0.35, -0.1, 0.75)); q = nz(d * 0.55 + flow * 0.6)
        for k in range(6):
            p.append(p[-1] + q * st); q = nz(q + flow * 0.10 + down * droop * (0.30 + 0.07 * k) * (1.0 if d[2] < 0.35 else 0.95) + V(*wind) * 0.10 * k / 3); h = p[-1] - c; b = s.b.hit(c, nz(h), 0.4); mn = (b or 0.09) + 0.010
            if np.linalg.norm(h) < mn: p[-1] = c + nz(h) * mn
        w = w0 * r.uniform(0.8, 1.35); v, f, u = tube(p, [w * x for x in (0.55, 1.0, 1.05, 0.9, 0.62, 0.32, 0.02)], 6, False, flat=(1.0, 0.45), up=d); k = r.uniform(0.78, 1.12); s.put(v, f, mat.but(col=np.clip(mat.col * k, 0, 1)), u * 1.0, 'head')
    return s


def beard(s, mat, seed=5, n=46, L=0.05, full=1.0):
    r = np.random.RandomState(seed); e = (s.r_eye('L') + s.r_eye('R')) / 2; J = mh.joints(s.P); ch = V(0, e[1] - 0.095, 0)
    for i in range(n):
        a = r.uniform(-1.25, 1.25); y = e[1] - r.uniform(0.058, 0.118) * 1.0 + abs(a) * 0.022; c = V(0, y, e[2] - 0.075); d = nz(V(sin(a), -0.12, cos(a)))
        if abs(a) < 0.34 and y > e[1] - 0.088 and y < e[1] - 0.066: continue
        h = s.b.hit(c, d, 0.25)
        if not h: continue
        p0 = c + d * (h - 0.003); q = nz(d * 0.55 + V(0, -1, 0)); st = L * r.uniform(0.7, 1.3) * full / 4; p = [p0]
        for k in range(4): p.append(p[-1] + q * st); q = nz(q + V(-sin(a) * 0.12, -0.35, 0.02))
        w = 0.0095; v, f, u = tube(p, [w * x for x in (0.7, 1, 0.85, 0.5, 0.05)], 5, False, flat=(1, 0.5), up=d); s.put(v, f, mat.but(col=np.clip(mat.col * r.uniform(0.75, 1.1), 0, 1)), u, 'head')
    return s


# ── 투구 ──
def helm(s, mat, kind='sallet', trim=None, glow=None, plume=None, k=1.0):
    e = (s.r_eye('L') + s.r_eye('R')) / 2; c = V(0, e[1] + 0.005, e[2] - 0.090); put = lambda v, f, m, uv=None, **q: s.put(v * V(k, k, k) + c, f, m, uv, 'head', **q)
    if kind == 'sallet':
        pr = [(0.128, -0.115), (0.126, -0.06), (0.122, 0.0), (0.117, 0.05), (0.100, 0.095), (0.066, 0.127), (0.028, 0.141), (0.001, 0.143)]; back = lambda h, y: (0.86 + 0.0 * y, 1.02 + (0.40 * max(0, -cos(h)) ** 2.5 * sm(0.0, -0.115, y)) + 0.05 * max(0, cos(h)) ** 6); v, f, uv = lathe(pr, 34, back); f = f[~((v[f].mean(1)[:, 2] > 0.055) & (v[f].mean(1)[:, 1] < -0.022))]; put(v, f, mat, uv, crease=60)
        R = [(x, 0.001 + 0.002 * abs(cos(a)), z) for a in np.linspace(-1.35, 1.35, 15) for x, z in [(sin(a) * 0.112, cos(a) * 0.136)]]; v, f, uv = tube(R, 0.0075, 7); put(v, f, trim or mat, uv)                                        # 눈썹 테
        v, f, uv = lathe([(0.108, -0.135), (0.116, -0.10), (0.116, -0.055), (0.110, -0.026)], 30, lambda h, y: (0.90, 1.04 + 0.16 * max(0, cos(h)) ** 3)); f = f[v[f].mean(1)[:, 2] > -0.01]; put(v, f, mat, uv, crease=60)                    # 턱 가리개
        for t in np.linspace(-0.055, 0.055, 6): q, g, u = tube([(0.13 * sin(a) * 0.92, -0.026 * 0 + -0.072 + t * 0.0 - 0.02 * (abs(a) > .3), 0.0) for a in (0,)] * 2, 0.001, 4); break
        v, f, uv = ball((0.095, 0.02, 0.10), (0, -0.012, 0.012), 14); put(v, f, M('#050305', 0.9), uv)                                                                         # 틈 안쪽 어둠
        if glow:
            for x in (-0.034, 0.034): v, f, uv = ball((0.013, 0.0045, 0.006), (x, -0.012, 0.108), 8); put(v, f, glow, uv)
        v, f, uv = tube([(0, -0.02 + 0.158 * sin(a), 0.150 * cos(a) * (1.0 if cos(a) > 0 else 1.12)) for a in np.linspace(0.15, pi - 0.1, 15)], 0.006, 6); put(v, f, trim or mat, uv)                              # 볏
    if kind == 'great':
        pr = [(0.115, -0.165), (0.124, -0.12), (0.124, -0.02), (0.122, 0.03), (0.118, 0.085), (0.095, 0.125), (0.045, 0.148), (0.001, 0.150)]; v, f, uv = lathe(pr, 34, lambda h, y: (0.90, 1.04 + 0.13 * max(0, cos(h)) ** 8)); put(v, f, mat, uv, crease=40)
        for sg in (-1, 1): v, f = box((0.074, 0.014, 0.02), (0, 0, 0), 0.003); put(move(v, ry(sg * 26), (sg * 0.047, 0.004, 0.126)), f, glow or M('#050305')); v, f = box((0.088, 0.008, 0.02), (0, 0, 0), 0.002); put(move(v, ry(sg * 26), (sg * 0.047, 0.018, 0.129)), f, trim or mat); put(move(v, ry(sg * 26), (sg * 0.047, -0.011, 0.129)), f, trim or mat)
        v, f = box((0.016, 0.25, 0.016), (0, -0.03, 0.149), 0.004); put(v, f, trim or mat)
        for i in range(8): a = (i - 3.5) * 0.22; v, f = box((0.007, 0.030, 0.012), (0, 0, 0), 0.001); put(move(v, ry(np.degrees(a)), (sin(a) * 0.113, -0.085 + 0.02 * (i % 2), cos(a) * 0.129 + 0.004)), f, M('#040304', 0.9)) if abs(i - 3.5) > 0.6 else None
    if plume is not None:
        for i in range(16): t = i / 15; p = V(0, 0.135 * sin(0.5 + t * 1.9), 0.13 * cos(0.5 + t * 1.9)); d = nz(p); q = [p, p + d * 0.05 + V(0, 0, -0.03), p + d * 0.075 + V(0, -0.01, -0.09), p + d * 0.06 + V(0, -0.05, -0.15)]; v, f, uv = tube(q, [0.008, 0.014, 0.012, 0.002], 6, flat=(1.2, 0.8)); put(v, f, plume, uv)
    return s


# ── 인물 ─────────────────────────────────
STEEL = M('#9aa2ae', 0.34, 1.0, 'metal', tile=1.6); IRON = M('#3c3b45', 0.42, 1.0, 'metal', tile=1.6); BLACK = M('#24232b', 0.38, 1.0, 'metal', tile=1.6); GOLD = M('#c0913f', 0.32, 1.0, 'metal', tile=3); LEA = M('#4a2c20', 0.58, 0, 'leather', tile=2.5); LEB = M('#1f1714', 0.55, 0, 'leather', tile=2.5); MAIL = M('#6a6c76', 0.45, 0.9, 'mail', tile=3.2)
TOR, ARM, LEG, HAND = ['hips', 'spine', 'chest', 'neck', 'clavL', 'clavR'], ['armL', 'armR', 'foreL', 'foreR'], ['thighL', 'thighR', 'shinL', 'shinR', 'footL', 'footR', 'toeL', 'toeR'], ['handL', 'handR']


def hero():
    s = Figure(muscle=0.72, height=0.25, tall=1.80, extra={'macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions': 0.5}); navy = M('#26365e', 0.74, 0, 'cloth', tile=3); dk = M('#191e33', 0.76, 0, 'cloth', tile=3)
    s.under([(TOR + ARM, dk), (LEG, M('#2b2732', 0.72, 0, 'cloth', tile=3)), (HAND, LEB)], 0.007, 5600); s.head('young_caucasian_male', 'eyes_ice', '#b9b7bb', tint=(1.0, 0.97, 0.96)); hair(s, M('#dfe2ea', 0.42, 0.0, 'hair', tile=6), 3, 170, (0.085, 0.15), 1.15, droop=1.15, w0=0.0145, wind=(0.1, 0.05, -0.5))
    s.torso(navy, (0.95, 1.49), lambda t, h: 0.016 + 0.005 * sin(h * 0.09 + t * 7) * (abs(((h + 180) % 360) - 180) > 40), (0, 360), 13, 36)
    for sg in (1, -1): s.torso(GOLD, (1.02, 1.46), 0.0225, (sg * 13 - 2.2, sg * 13 + 2.2), 10, 3); [s.put(*(lambda b: (b[0] + V(sg * 0.03, y, s.surf(V(sg * 0.03, y, 0)) + 0.021), b[1]))(ball((0.008, 0.008, 0.005), seg=10)), GOLD, bone='chest' if y > 1.2 else 'spine') for y in np.linspace(1.06, 1.42, 6)]
    s.torso(dk, (1.02, 1.47), 0.0185, (-11, 11), 8, 5)
    # 깃
    n = s.J('neck'); v, uv = [], []; 
    for i in range(5):
        for j in range(29): h = radians(-150 + 300 * j / 28) + pi; t = i / 4; r = 0.088 + 0.030 * t * (1 + 0.5 * abs(sin(h / 1.0))) - 0.006 * (i == 4); v.append((sin(h) * r * 1.06, n[1] - 0.055 + 0.105 * t * (0.75 + 0.25 * -cos(h)), n[2] + 0.006 + cos(h) * r * 0.98)); uv.append((h * 0.1, t * 0.1))
    v = np.array(v); F = grid(5, 29); q = len(v); inn = v.copy(); c = V(0, 0, n[2]); inn[:, [0, 2]] = (v[:, [0, 2]] - c[[0, 2]]) * 0.94 + c[[0, 2]]; s.put(np.vstack([v, inn]), np.vstack([F, F[:, ::-1] + q]), navy, np.vstack([uv, uv]), w=s.mix([('chest', 0.75), ('neck', 0.25)], 2 * q)); e, f, u = tube(v[-29:], 0.0042, 6); s.put(e, f, GOLD, u, w=s.mix([('chest', 0.75), ('neck', 0.25)], len(e)))
    # 코트 자락: 앞은 트이고 뒤는 길게 갈라진다
    trim = lambda th: None; cut = lambda h: -0.05 * (1 - abs(cos(radians(h)))) 
    for a, b in ((26, 176), (184, 334)): s.skirt(navy, (1.03, 0.50), (0.168, 0.142), 0.135, (a, b), 11, 22, 0.012, 9, hem=lambda h: -0.09 * (1 - max(0, cos(radians(h))))); 
    for a, b in ((26, 176), (184, 334)):
        H = np.linspace(a, b, 22); p = []; W = []
        for h in H: f = 1 + 0.135 / 0.15; r_ = radians(h); wob = 0.012 * sin(r_ * 9 + 0.7); p.append((sin(r_) * (0.168 * f + wob), 0.50 - 0.09 * (1 - max(0, cos(r_))), cos(r_) * (0.142 * f + wob)))
        v, f, u = tube(p, 0.005, 6); w = np.zeros((len(v), NB)); hh = np.arctan2(v[:, 0], v[:, 2]); q = np.stack([np.maximum(0, cos(hh)), np.maximum(0, -cos(hh)), np.maximum(0, sin(hh)), np.maximum(0, -sin(hh))], 1) ** 1.6; w[:, [B['skF'], B['skB'], B['skL'], B['skR']]] = q / q.sum(1, keepdims=True); s.put(v, f, GOLD, u, w=w)
    s.arms(navy, brace=STEEL, cuffs=GOLD.but(rough=0.35), puff=0.014); s.pauldron('L', STEEL, GOLD, 3, 1.02); s.pauldron('R', LEA, GOLD, 2, 0.9)
    s.belt(1.035, LEA, 0.052, 0.027, GOLD); s.belt(0.985, LEB, 0.036, 0.034, STEEL); s.pouch(0.205, 0.955, 0.055, LEA, yaw=75); s.pouch(-0.205, 0.955, 0.05, LEA, yaw=-75); s.pouch(-0.115, 0.945, -0.185, LEB, (0.09, 0.07, 0.05), 205)
    s.strap((0.115, 1.49, 0.03), (-0.175, 1.03, 0.03), LEB, 0.034); s.strap((-0.175, 1.03, -0.03), (0.115, 1.49, -0.05), LEB, 0.034, back=True)
    s.boots(LEB, M('#120d0c', 0.8), 0.47, LEA, STEEL); s.legs(None, STEEL); s.scarf(M('#a8161e', 0.78, 0, 'cloth', tile=3.5)); hold(s, sword(), 'wpnR'); return s


HERO_GUN = lambda: ashka()


def soldier(kind='sword'):
    s = Figure(muscle=0.8, height=0.3, tall=1.84); red = M('#6e1a20', 0.76, 0, 'cloth', tile=3); coat = M('#3d2226', 0.74, 0, 'cloth', tile=3); eye = M('#ff3a1a', 0.5, 0, glow=0.8)
    if kind != 'rifle':
        s.under([(TOR + ARM, MAIL), (LEG, M('#1e1a20', 0.74, 0, 'cloth', tile=3)), (HAND, LEB)], 0.009, 2600); s.cuirass(BLACK, IRON); s.arms(MAIL, brace=BLACK, upper=BLACK, elbow=IRON, puff=0.012); [s.pauldron(c, BLACK, IRON, 2, 1.05) for c in 'LR']; s.skirt(MAIL, (1.04, 0.70), (0.170, 0.145), 0.055, (0, 360), 5, 26, 0.004)
        def emblem(v): c = np.tile(red.col, (len(v), 1)); r = np.hypot(v[:, 0], v[:, 1] - 0.80); a = np.arctan2(v[:, 0], v[:, 1] - 0.80); c[r < 0.05] = (0.03, 0.02, 0.03); c[(r > 0.06) & (r < 0.088 + 0.018 * cos(a * 10))] = forge.rgb('#b07a34'); return c
        s.skirt(red.but(col='#ffffff'), (1.05, 0.52), (0.176, 0.158), 0.075, (-32, 32), 12, 15, 0.006, 7, col=emblem); s.skirt(red, (1.05, 0.48), (0.176, 0.158), 0.085, (146, 214), 9, 13, 0.008, 8); s.belt(1.05, LEB, 0.05, 0.040, IRON); s.boots(LEB, M('#0e0a0a', 0.8), 0.44, None, BLACK); s.legs(BLACK, IRON); helm(s, BLACK, 'sallet', IRON, eye, red.but(rough=0.8) if kind == 'shield' else None)
        if kind == 'shield': hold(s, spear(), 'wpnR'); hold(s, shield(), 'wpnL')
        else: hold(s, sword(0.82, 0.05, 0.17, 0.20, M('#8b8f98', 0.32, 1, 'metal'), IRON, LEB, notch=0.4), 'wpnR')
    else:
        s.under([(TOR + ARM, coat), (LEG, M('#2a2024', 0.74, 0, 'cloth', tile=3)), (HAND, LEB)], 0.009, 3000); s.torso(coat, (0.95, 1.49), 0.018, (0, 360), 11, 30); [s.torso(GOLD.but(rough=0.45), (1.0, 1.46), 0.0245, (g * 12 - 2, g * 12 + 2), 8, 3) for g in (1, -1)]
        for a, b in ((14, 178), (182, 346)): s.skirt(coat, (1.03, 0.44), (0.172, 0.146), 0.13, (a, b), 9, 18, 0.012, 8)
        s.arms(coat, cuffs=M('#6e1a20', 0.75, 0, 'cloth', tile=3), puff=0.018); s.belt(1.04, LEA, 0.055, 0.030, GOLD); s.pouch(0.185, 0.965, 0.115, LEA, yaw=55); s.pouch(-0.185, 0.965, 0.115, LEA, yaw=-55); s.pouch(0, 0.965, -0.215, LEB, (0.12, 0.09, 0.05)); s.boots(LEB, M('#0e0a0a', 0.8), 0.46, LEA); s.pauldron('L', BLACK, IRON, 2, 0.95)
        s.strap((0.115, 1.49, 0.03), (-0.175, 1.03, 0.03), LEB, 0.04, 0.03)
        e = (s.r_eye('L') + s.r_eye('R')) / 2; s.head('middleage_caucasian_male', 'eyes_brown', '#2a1c16', 2200); c = V(0, e[1], e[2] - 0.085)
        v, f, uv = lathe([(0.112, -0.17), (0.104, -0.10), (0.106, -0.05), (0.101, -0.022)], 26, lambda h, y: (0.86, 1.03 + 0.10 * max(0, cos(h)) ** 4)); s.put(v + c, f, M('#5a1519', 0.78, 0, 'cloth', tile=4), uv, 'head')                                                   # 복면
        v, f, uv = lathe([(0.235, 0.062), (0.17, 0.047), (0.112, 0.044), (0.106, 0.075), (0.098, 0.118), (0.066, 0.136), (0.001, 0.140)], 36, lambda h, y: (0.95, 1.05)); hh = np.arctan2(v[:, 0], v[:, 2]); rr = np.hypot(v[:, 0], v[:, 2]); v[:, 1] += sm(0.12, 0.235, rr) * (0.075 * np.maximum(0, cos(hh * 1.5 + 0.0)) ** 2 * (rr > 0.115)); s.put(v + c + V(0, 0.012, -0.004), f, LEB, uv, 'head', crease=70); v, f, uv = lathe([(0.111, 0.052), (0.110, 0.078)], 26, lambda h, y: (0.95, 1.05)); s.put(v + c + V(0, 0.012, -0.004), f, red, uv, 'head')                                              # 삼각모
        hold(s, musket(), 'wpnR')
    return s


def knight():
    s = Figure(muscle=1.0, height=0.6, tall=1.90); red = M('#7a1418', 0.76, 0, 'cloth', tile=3); eye = M('#ff4a1c', 0.5, 0, glow=1.0); dk = M('#1a181f', 0.34, 1.0, 'metal', tile=1.6); tr = M('#7a5a2c', 0.34, 1.0, 'metal', tile=3)
    s.under([(TOR + ARM, MAIL), (LEG, MAIL), (HAND, dk)], 0.012, 2600); s.cuirass(dk, tr, 0.026, belly=0.034); s.arms(MAIL, brace=dk, upper=dk, elbow=tr, puff=0.014); [s.pauldron(c, dk, tr, 4, 1.42, tr) for c in 'LR']; s.skirt(dk, (1.10, 0.74), (0.182, 0.158), 0.075, (0, 360), 5, 34, 0.0, crease=None) if False else s.skirt(dk, (1.10, 0.76), (0.182, 0.158), 0.075, (0, 360), 6, 32, 0.004, 12)
    s.skirt(red, (1.06, 0.36), (0.190, 0.172), 0.10, (-30, 30), 12, 13, 0.010, 8); s.skirt(red, (1.06, 0.30), (0.190, 0.172), 0.12, (140, 220), 12, 15, 0.012, 8); s.belt(1.08, LEB, 0.06, 0.050, tr); s.boots(dk, M('#0e0a0a', 0.8), 0.46, None, dk); s.legs(dk, tr); s.cape(M('#5c1014', 0.8, 0, 'cloth', tile=2.4), 1.55, 0.16, 0.22, 0.50, trim='#8a6a34'); helm(s, dk, 'great', tr, eye, None, 1.08)
    for sg in (-1, 1): e = (s.r_eye('L') + s.r_eye('R')) / 2; v, f, uv = tube([(sg * 0.095, e[1] + 0.085, e[2] - 0.09), (sg * 0.17, e[1] + 0.12, e[2] - 0.10), (sg * 0.215, e[1] + 0.20, e[2] - 0.09), (sg * 0.20, e[1] + 0.31, e[2] - 0.05)], [0.027, 0.024, 0.016, 0.001], 10); s.put(v, f, M('#2c2622', 0.45, 0, 'rock', tile=5), uv, 'head', crease=80)                                              # 뿔
    hold(s, sword(1.35, 0.085, 0.42, 0.36, M('#5d5a64', 0.3, 1, 'metal'), tr, LEB, M('#ff4a1c', 0.5, 0, glow=0.55), 0.5), 'wpnR'); return s


def captain():
    s = Figure(muscle=0.95, height=0.4, tall=1.84); blue = M('#2b3f6e', 0.76, 0, 'cloth', tile=3)
    s.under([(TOR + ARM, MAIL), (LEG, M('#26222a', 0.74, 0, 'cloth', tile=3)), (HAND, LEB)], 0.009, 3200); s.head('middleage_caucasian_male', 'eyes_grey', '#8b8782', 4200); hair(s, M('#8f8d8c', 0.5, 0, 'hair', tile=6), 9, 110, (0.05, 0.09), 1.0, droop=0.7, w0=0.015); beard(s, M('#9a9794', 0.55, 0, 'hair', tile=6), 5, 60, 0.05)
    s.cuirass(STEEL, GOLD); s.arms(MAIL, brace=STEEL, upper=STEEL, elbow=STEEL, puff=0.012); [s.pauldron(c, STEEL, GOLD, 3, 1.1) for c in 'LR']; s.skirt(blue, (1.05, 0.55), (0.176, 0.152), 0.08, (0, 360), 9, 32, 0.010, 9); s.belt(1.05, LEA, 0.05, 0.042, GOLD); s.boots(LEB, M('#120d0c', 0.8), 0.46, None, STEEL); s.legs(STEEL, STEEL); s.cape(blue, 1.52, 0.30, 0.19, 0.38, trim='#a88238'); hold(s, sword(), 'wpnR'); return s


def king():
    s = Figure(muscle=0.5, height=0.1, tall=1.76); robe = M('#6a1626', 0.72, 0, 'cloth', tile=2.4); fur = M('#d8cfc0', 0.9, 0, 'hair', tile=3)
    s.under([(TOR + ARM, robe), (LEG, robe), (HAND, M('#c99a80', 0.55))], 0.008, 2600); s.head('old_caucasian_male', 'eyes_lightblue', '#d8d4cc', 4000); hair(s, M('#dcd8d0', 0.55, 0, 'hair', tile=6), 12, 100, (0.10, 0.15), 1.1, w0=0.015); beard(s, M('#e2ded6', 0.6, 0, 'hair', tile=6), 6, 80, 0.10, 1.2)
    s.torso(robe, (0.95, 1.49), 0.028, (0, 360), 11, 30); s.skirt(robe, (1.0, 0.10), (0.180, 0.155), 0.15, (0, 360), 11, 32, 0.016, 8); s.arms(robe, cuffs=fur, puff=0.03); s.belt(1.02, GOLD, 0.05, 0.040, GOLD); s.boots(LEB, M('#120d0c', 0.8), 0.3); s.cape(M('#4c1020', 0.75, 0, 'cloth', tile=2.4), 1.50, 0.06, 0.20, 0.42, trim='#d8cfc0')
    a, h = s.J('neck'), []; v, f, uv = tube([(sin(t) * 0.155, a[1] - 0.045 - 0.05 * max(0, cos(t)), a[2] + cos(t) * 0.125) for t in np.linspace(0, 2 * pi, 25)], 0.036, 9, False); s.put(v, f, fur, uv)
    e = (s.r_eye('L') + s.r_eye('R')) / 2; c = V(0, e[1] + 0.062, e[2] - 0.088); v, f, uv = lathe([(0.099, 0.0), (0.103, 0.034)], 30, lambda h, y: (0.86, 1.06)); s.put(v + c, f, GOLD, uv, 'head')
    for i in range(9): t = 2 * pi * i / 9; v, f, uv = lathe([(0.015, 0), (0.009, 0.026), (0.001, 0.055)], 6); s.put(v + c + V(sin(t) * 0.101 * 0.86, 0.030, cos(t) * 0.101 * 1.06), f, GOLD, uv, 'head'); v, f, uv = ball(0.0075, tuple(c + V(sin(t) * 0.106 * 0.86, 0.016, cos(t) * 0.106 * 1.06)), 8); s.put(v, f, M('#c01828', 0.15), uv, 'head')
    return s


def props():
    """통, 상자, 돌조각, 나뭇조각, 총을 한 묶음으로"""
    out = {}; W, D, I = M('#6a4630', 0.7, 0, 'planks', tile=1.4), M('#3c281c', 0.75, 0, 'planks', tile=1.2), M('#3c383e', 0.45, 1, 'metal', tile=1.5)
    m = Mesh(); v, f, u = lathe([(.001, .02), (.27, .02), (.29, .04), (.335, .28), (.35, .45), (.335, .62), (.29, .86), (.27, .88), (.25, .86), (.001, .85)], 18); m.add(v, f, W, u, crease=40); [m.add(*(lambda q: (q[0], q[1], I, q[2]))(lathe([(r, y - .03), (r + .012, y - .03), (r + .012, y + .03), (r, y + .03)], 18)), crease=40) for r, y in ((.312, .14), (.349, .34), (.349, .56), (.312, .76))]; out['barrel'] = m
    # 화약통: 붉은 칠, 놋쇠 띠, 갈라진 틈의 불빛과 심지
    rd, bs = M('#a3241a', .55, 0, 'planks', tile=1.4), M('#c8963c', .32, 1, 'metal', tile=2); m = Mesh(); v, f, u = lathe([(.001, .02), (.27, .02), (.29, .04), (.335, .28), (.35, .45), (.335, .62), (.29, .86), (.27, .88), (.25, .86), (.001, .85)], 18); m.add(v, f, rd, u, crease=40); [m.add(*(lambda q: (q[0], q[1], bs, q[2]))(lathe([(r, y - .03), (r + .013, y - .03), (r + .013, y + .03), (r, y + .03)], 18)), crease=40) for r, y in ((.312, .14), (.349, .34), (.349, .56), (.312, .76))]
    for a0 in (0, 2.1, 4.2):
        v, f, u = tube([((.352 - .02 * abs(y - .45)) * sin(a0 + .10 * sin(y * 40)), y, (.352 - .02 * abs(y - .45)) * cos(a0 + .10 * sin(y * 40))) for y in np.linspace(.38, .53, 6)], .008, 5); m.add(v, f, M('#ff8a2a', .5, 0, glow=1), u)
    v, f, u = tube([(0, .85, 0), (.01, .93, .01), (.04, .99, 0)], .012, 6); m.add(v, f, M('#e8dcc2', .8), u); v, f, u = ball(.022, (.042, 1.0, 0), 8); m.add(v, f, M('#ffb84a', .5, 0, glow=1), u); out['keg'] = m
    m = Mesh(); v, f = box((.72, .72, .72), (0, .38, 0), .01); m.add(v, f, W, crease=30)
    for a in (-1, 1):
        for b in (-1, 1): [m.add(*box(sz, at, .008), D, crease=30) for sz, at in (((.80, .10, .10), (0, .38 + a * .35, b * .35)), ((.10, .80, .10), (a * .35, .40, b * .35)), ((.10, .10, .80), (a * .35, .38 + b * .35, 0)))]
    out['crate'] = m; r = np.random.RandomState(3); m = Mesh(); v, f, u = ball(.5, seg=10); v = v * (1 + r.normal(size=len(v)) * 0)[:, None]; k = np.round(v * 40).astype(int); h = np.array([np.sin(a * 1.7 + b * 2.9 + c * .7) for a, b, c in k / 7.0]); v = v * (1 + .22 * h)[:, None] * V(1, .8, 1.1); m.add(v, f, M('#6a5f66', .86, 0, 'rock', tile=1.2), crease=25); out['rock'] = m
    m = Mesh(); v, f = box((.07, .05, .62), (0, 0, 0), .008); m.add(v, f, W, crease=30); out['plank'] = m; out['gun'] = ashka()
    # 보물 상자와 뚜껑, 솟는 가시, 쇠공, 노
    g = M('#d9a441', .32, 1, 'metal', tile=3); w2 = M('#6a3a22', .6, 0, 'planks', tile=1.8); m = Mesh(); v, f = box((.92, .44, .56), (0, .22, 0), .02); m.add(v, f, w2, crease=30)
    for x in (-.36, 0, .36): v, f = box((.07, .46, .60), (x, .22, 0), .012); m.add(v, f, g, crease=30)
    v, f = box((.96, .05, .60), (0, .43, 0), .012); m.add(v, f, g, crease=30); v, f = box((.96, .05, .60), (0, .03, 0), .012); m.add(v, f, g, crease=30); v, f = box((.82, .02, .46), (0, .45, 0), 0); m.add(v, f, M('#ffd86a', .4, 0, glow=.7)); out['chest'] = m
    m = Mesh(); n = 9; R_ = [[(x, .02 + sin(pi * j / (n - 1)) * .22, .28 - cos(pi * j / (n - 1)) * .28) for j in range(n)] for x in (-.46, .46)]; v, f = loft(R_, True); m.add(v, f, w2, crease=40)
    for x in (-.36, 0, .36): R_ = [[(x + e, .02 + sin(pi * j / (n - 1)) * .238, .28 - cos(pi * j / (n - 1)) * .298) for j in range(n)] for e in (-.04, .04)]; v, f = loft(R_, True); m.add(v, f, g, crease=40)
    v, f = box((.14, .16, .05), (0, .01, .58), .012); m.add(v, f, g, crease=30); out['lid'] = m
    m = Mesh(); r = np.random.RandomState(5); bk = M('#ffffff', .8, 0, 'rock', tile=1.2)
    for i in range(6): a = 2 * pi * i / 6 + r.uniform(-.3, .3); L = 1.0 if i == 0 else r.uniform(.45, .8); d = V(sin(a), 0, cos(a)) * (.0 if i == 0 else .22); q = [d * .4 + V(0, -.3, 0), d + V(sin(a) * .05, L * .45, cos(a) * .05), d * 1.7 + V(sin(a) * .1, L, cos(a) * .1)]; v, f, u = tube(q, [.13, .085, .002], 7); m.add(v, f, bk, u, crease=60)
    out['spike'] = m; m = Mesh(); v, f, u = ball(.5, seg=14); m.add(v, f, M('#4a4650', .4, .9, 'metal', tile=1.5), u); out['ball'] = m
    # 종: 매다는 고리가 원점. 흔들 때는 원점을 축으로 돌린다
    bz = M('#b98a3e', .34, 1, 'metal', tile=1.6); dkb = M('#6e4c22', .45, 1, 'metal', tile=1.6); m = Mesh(); v, f, u = lathe([(.001, -.10), (.15, -.105), (.225, -.15), (.265, -.28), (.295, -.52), (.345, -.76), (.43, -.95), (.485, -1.03), (.47, -1.05), (.40, -.96), (.30, -.72), (.25, -.45), (.20, -.22), (.001, -.18)], 40); m.add(v, f, bz, u, crease=40)
    for y, r_ in ((-.30, .272), (-.34, .277), (-.84, .383), (-.88, .400)): v, f, u = lathe([(r_, y - .014), (r_ + .014, y), (r_, y + .014)], 40); m.add(v, f, dkb, u)
    v, f, u = tube([(.085 * sin(t), -.045 + .075 * cos(t), 0) for t in np.linspace(-2.6, 2.6, 12)], .030, 8); m.add(v, f, dkb, u); v, f, u = tube([(0, -.2, 0), (0, -.93, 0)], .020, 6); m.add(v, f, dkb, u); v, f, u = ball(.085, (0, -.98, 0), 12); m.add(v, f, dkb, u); out['bell'] = m; out.update({'sw' + k: q for k, q in blades().items()}); return out


CAST = dict(hero=(hero, 15000), soldier=(lambda: soldier('sword'), 5200), rifle=(lambda: soldier('rifle'), 5200), shield=(lambda: soldier('shield'), 5600), knight=(knight, 6500), captain=(captain, None), king=(king, None))
if __name__ == '__main__':
    out = sys.argv[1]
    for n in sys.argv[2:] or list(CAST) + ['props']:
        if n == 'props':
            meta, A = {}, {}
            for k, m in props().items(): d = clean(m.join()); d['ao'] = shade(d, far=0.12 if k == 'gun' else 0.3); meta[k], a = forge.encode(d); A.update({f'{k}_{x}': y for x, y in a.items()})
            print('props', forge.save(f'{out}/props.json', meta, A) // 1024, 'KB'); continue
        f, t = CAST[n]; f().save(f'{out}/{n}.json', t)
