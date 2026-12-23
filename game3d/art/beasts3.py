"""네발짐승: Quaternius 동물(CC0)의 뼈대와 동작을 가져와 겉모습을 새로 빚는다. python beasts3.py 출력폴더 wolf stag horse
BEAST: glb.mjs 로 푼 wolf.json, stag.json 이 있는 폴더"""
import sys, os, json, numpy as np, forge, cast, rig
from numpy import sin, cos, pi, radians
from forge import M, Mesh, tube, ball, box, lathe, loft, move, rgb, grid
from rig import V, nz, to_q, from_q, ry, rx, rz, frame, axis
KEEP = ['Back', 'Torso', 'Torso2', 'Torso3', 'Neck1', 'Neck2', 'Neck3', 'Head'] + [a + c for c in ('.L', '.R') for a in ('Ear1', 'FrontShoulder', 'FrontUpperLeg', 'FrontLowerLeg', 'FF', 'BackLeg', 'BackUpperLeg', 'BackLowerLeg', 'FFB')] + ['Tail1', 'Tail3', 'Tail5', 'Tail7']
TO = {'Body': 'Back', 'BackShoulder.L': 'BackLeg.L', 'BackShoulder.R': 'BackLeg.R', 'Tail2': 'Tail1', 'Tail4': 'Tail3', 'Tail6': 'Tail5', 'Tail8': 'Tail7', 'Stag_Horns': 'Head', **{f'{a}.{c}': f'{b}.{c}' for c in 'LR' for a, b in (('Ear2', 'Ear1'), ('Ear3', 'Ear1'), ('Ear4', 'Ear1'), ('IKFrontLeg', 'FF'), ('IKBackLeg', 'FFB'))}}


class Src:
    def __init__(s, name):
        s.d = json.load(open(f"{os.environ['BEAST']}/{name}.json")); s.N = s.d['nodes']; s.nm = [n['name'] for n in s.N]; s.id = {n: i for i, n in enumerate(s.nm)}; s.ibm = {j: np.array(s.d['ibm'][i * 16:i * 16 + 16]).reshape(4, 4).T for i, j in enumerate(s.d['joints'])}
        s.G0 = s.glob(None, 0); v, w, f, mat, n0 = [], [], [], [], 0; B_ = [b for b in KEEP if b in s.id]; s.B = B_; ix = {b: i for i, b in enumerate(B_)}
        for p in s.d['prims']:
            q = np.array(p['v']).reshape(-1, 3); h = np.concatenate([q, np.ones((len(q), 1))], 1); W = np.zeros((len(q), len(B_)))
            if len(p['j']):
                J = np.array(p['j']).reshape(-1, 4).astype(int); wt = np.array(p['w']).reshape(-1, 4); wt = wt / np.maximum(wt.sum(1, keepdims=True), 1e-9); P = np.zeros((len(q), 3))
                for k in range(4):
                    for j in np.unique(J[:, k]):
                        m = J[:, k] == j; nd = s.d['joints'][j]; P[m] += wt[m, k:k + 1] * (h[m] @ (s.G0[nd] @ s.ibm[nd]).T)[:, :3]; n = s.nm[nd]; n = n if n in ix else TO.get(n, 'Back'); W[m, ix[n if n in ix else 'Back']] += wt[m, k]
            else: P = (h @ s.G0[p['node']].T)[:, :3]; W[:, ix['Head']] = 1
            v.append(P); w.append(W); f.append(np.array(p['f']).reshape(-1, 3) + n0); mat += [p['mat'] if len(p['j']) else 'horn'] * (len(p['f']) // 3); n0 += len(q)
        s.v, s.w, s.f, s.mat = np.concatenate(v), np.concatenate(w), np.concatenate(f), np.array(mat)
    def glob(s, clip, t):
        T = [[list(n['t']), list(n['r']), list(n['s'])] for n in s.N]
        for c in (s.d['clips'][clip] if clip else []):
            ts, v, n = c['t'], c['v'], c['n']; i = int(np.clip(np.searchsorted(ts, t, 'right') - 1, 0, max(0, len(ts) - 2))); j = min(i + 1, len(ts) - 1); f = 0 if j == i else np.clip((t - ts[i]) / (ts[j] - ts[i]), 0, 1); a, b = np.array(v[i * n:i * n + n]), np.array(v[j * n:j * n + n])
            if c['path'] == 'rotation' and a @ b < 0: b = -b
            q = a + (b - a) * f; T[c['node']][{'translation': 0, 'rotation': 1, 'scale': 2}[c['path']]] = list(nz(q) if c['path'] == 'rotation' else q)
        G = [None] * len(s.N)
        for i, n in enumerate(s.N): M_ = np.eye(4); M_[:3, :3] = from_q(np.array(T[i][1])) @ np.diag(T[i][2]); M_[:3, 3] = T[i][0]; G[i] = M_ if n['p'] < 0 else G[n['p']] @ M_
        return G
    def length(s, c): return max(q['t'][-1] for q in s.d['clips'][c])


def turned(s, height):
    """앞을 +z로, 발바닥을 y=0으로, 등 높이를 height로 맞추는 변환"""
    hd, bk = s.G0[s.id['Head']][:3, 3], s.G0[s.id['Back']][:3, 3]; d = hd - bk; d[1] = 0; d = nz(d); A = np.stack([np.cross(V(0, 1, 0), d), V(0, 1, 0), d]); y0 = (s.v @ A.T)[:, 1].min(); top = (A @ bk)[1] - y0; k = height / top; return A, k, y0


def convert(name, height, clips, subdiv=1):
    s = Src(name); A, k, y0 = turned(s, height); F = lambda p: (np.asarray(p) @ A.T - [0, y0, 0]) * k; v = F(s.v); piv = np.array([F(s.G0[s.id[b]][:3, 3]) for b in s.B]); inv = {b: np.linalg.inv(s.G0[s.id[b]]) for b in s.B}; arr, meta = {}, {}
    for out, (c, a, b, info) in clips.items():
        L = s.length(c); a, b = a * L, b * L; n = max(2, int(round((b - a) * 30)) + 1); Q, P = [], []
        for i in range(n):
            G = s.glob(c, a + (b - a) * i / (n - 1)); q, p = [], []
            for j, bn in enumerate(s.B): D = G[s.id[bn]] @ inv[bn]; R = D[:3, :3]; R = R / np.cbrt(np.linalg.det(R)); q.append(to_q(A @ R @ A.T)); p.append(F((D @ np.append(s.G0[s.id[bn]][:3, 3], 1))[:3]))
            Q.append(q); P.append(p)
        Q, P = np.array(Q), np.array(P); r = P[:, 0, [0, 2]].copy(); 
        if info.get('loop'): P[..., 0] -= P[:, 0, 0].mean(); P[..., 2] -= P[:, 0, 2].mean() - piv[0, 2]
        for i in range(1, len(Q)): m = np.sum(Q[i] * Q[i - 1], 1) < 0; Q[i][m] *= -1
        arr['bq_' + out] = np.clip(np.round(Q * 32767), -32767, 32767).astype('<i2').reshape(n, -1); arr['bp_' + out] = np.round(P * 1000).clip(-32767, 32767).astype('<i2').reshape(n, -1); meta[out] = dict(n=n, **info)
    # 이어진 겉면을 부드럽게 나눈다
    _, ia, ib = np.unique(np.round(v * 2000).astype(int), axis=0, return_index=True, return_inverse=True); v, w, f = v[ia], s.w[ia], ib.ravel()[s.f]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, mat = f[ok], s.mat[ok]
    return s, v, w, f, mat, piv, arr, meta


def smooth(v, w, f, mat, n=1):
    """면을 넷으로 나누고 살짝 고르게 (무게도 함께)"""
    for _ in range(n):
        e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel(); m = len(v); mid = (inv + m).reshape(3, -1); a, b, c = f.T; m0, m1, m2 = mid; f2 = np.concatenate([np.stack(x, 1) for x in ((a, m0, m2), (m0, b, m1), (m2, m1, c), (m0, m1, m2))]); mat = np.tile(mat, 4); v2 = np.vstack([v, (v[u[:, 0]] + v[u[:, 1]]) / 2]); w = np.vstack([w, (w[u[:, 0]] + w[u[:, 1]]) / 2])
        E = np.concatenate([f2[:, [0, 1]], f2[:, [1, 2]], f2[:, [2, 0]]]); cnt = np.zeros(len(v2)); s_ = np.zeros_like(v2)
        for x, y in ((0, 1), (1, 0)): np.add.at(s_, E[:, x], v2[E[:, y]]); np.add.at(cnt, E[:, x], 1)
        v = v2 * .5 + s_ / np.maximum(cnt, 1)[:, None] * .5; f = f2
    return v, w, f, mat


def top4(W): j = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, j, 1); return j, w / np.maximum(w.sum(1, keepdims=True), 1e-9)


class Animal:
    def __init__(s, name, height, clips, n=1): s.src, v, w, f, mat, s.piv, s.arr, s.clips = convert(name, height, clips); keep = s.pick(v, f, mat) if hasattr(s, 'pick') else np.ones(len(f), bool); s.v, s.w, s.f, s.mat = smooth(v, w, f[keep], mat[keep], n); s.B = s.src.B; s.m = Mesh(); s.h = height; fn = np.cross(s.v[s.f[:, 1]] - s.v[s.f[:, 0]], s.v[s.f[:, 2]] - s.v[s.f[:, 0]]); s.fn = fn; s.n = np.zeros_like(s.v); [np.add.at(s.n, s.f[:, i], fn) for i in range(3)]; s.n /= np.maximum(np.linalg.norm(s.n, axis=1), 1e-12)[:, None]; s.t = forge.BVHTree.FromPolygons([tuple(p) for p in s.v], [tuple(map(int, t)) for t in s.f])
    def J(s, b): return s.piv[s.B.index(b)]
    def near(s, v): from scipy.spatial import cKDTree; s.kd = getattr(s, 'kd', None) or cKDTree(s.v); return s.kd.query(v)[1]
    def put(s, v, f, mat, uv=None, bone=None, w=None, **k):
        v = np.asarray(v, float); W = np.zeros((len(v), len(s.B))); 
        if bone: W[:, s.B.index(bone)] = 1
        elif w is not None: W = w
        else: W = s.w[s.near(v)]
        s.m.add(v, f, mat, uv, skin=top4(W), **k); return s
    def body(s, colfn, rough=.85, glowfn=None, tex='plain'):
        c = colfn(s.v, s.n); s.m.add(s.v, s.f, M('#ffffff', rough, 0, tex, tile=2), s.v[:, [2, 1]], n=s.n, col=c, skin=top4(s.w))
        if glowfn is not None: g = glowfn(s.v, s.n); s.m.m[-1][:, 3] = g
        return s
    def tuft(s, n, size, where, col, tip, back=V(0, .25, -1), up=.55, seed=1, width=.24):
        """갈기와 털: 뒤로 뉘인 뾰족한 조각"""
        rs = np.random.RandomState(seed); ar = np.linalg.norm(s.fn, axis=1); c = s.v[s.f].mean(1); k = where(c) * ar; k = k / k.sum(); i = rs.choice(len(s.f), n, p=k); b = rs.dirichlet((1, 1, 1), n); P = (s.v[s.f[i]] * b[..., None]).sum(1); N_ = s.fn[i] / ar[i][:, None]; D = N_ * up + np.array(back) + rs.normal(size=(n, 3)) * .14; D /= np.linalg.norm(D, axis=1)[:, None]; T_ = np.cross(D, N_); T_ /= np.maximum(np.linalg.norm(T_, axis=1), 1e-6)[:, None]; L = (size * rs.uniform(.6, 1.35, n))[:, None]; W_ = L * width; A = P - T_ * W_ - N_ * L * .10; B_ = P + T_ * W_ - N_ * L * .10; Cc = P + N_ * W_ * .7 + D * L * .3; Tp = P + D * L; v = np.stack([A, B_, Cc, Tp], 1).reshape(-1, 3); f = (np.arange(n)[:, None] * 4 + np.array([[0, 2, 3, 2, 1, 3, 1, 0, 3]])).reshape(-1, 3); w = np.repeat(s.w[s.f[i][:, 0]], 4, 0); cc = np.tile(np.array([rgb(col), rgb(col), rgb(col) * 1.2, rgb(tip)]), (n, 1)); nn = np.repeat(N_ * .8 + D * .2, 4, 0); nn /= np.linalg.norm(nn, axis=1)[:, None]; s.m.add(v, f, M('#ffffff', .9), v[:, [2, 1]], n=nn, col=cc, skin=top4(w)); return s
    def save(s, path, extra=None, slim=None, lo=None):
        d = cast.clean(s.m.join())
        if slim and len(d['f']) > slim: d = forge.simplify(d, slim); d['n'] = cast.renormal(d)
        d['ao'] = cast.shade(d, far=.45 * s.h); q, a = forge.encode(d); piv = np.zeros((30, 3)); piv[:len(s.piv)] = s.piv; meta = dict(mesh=q, rest=piv.round(5).tolist(), beast=dict(bones=s.B, clips=s.clips, h=s.h), **(extra or {})); a.update(s.arr)
        if lo: e = forge.simplify(d, lo); e['n'] = cast.renormal(e); q2, b2 = forge.encode(e); meta['lo'] = q2; a.update({'lo_' + k: v for k, v in b2.items()})
        n = forge.save(path, meta, a); print(os.path.basename(path), q['tris'], f'{n // 1024}KB', len(s.B), '뼈', flush=True)


def noise3(v, s, seed=0):
    r = np.random.RandomState(seed); y = np.zeros(len(v))
    for i in range(3):
        for _ in range(3): d = r.normal(size=3); y += np.sin(v @ (d / np.linalg.norm(d)) * s * 2 ** i + r.rand() * 6.28) / 3 * .5 ** i
    return y


WC = dict(idle=('Idle', 0, 1, dict(loop=1)), idle2=('Idle_2_HeadLow', 0, 1, dict(loop=1)), walk=('Walk', 0, 1, dict(loop=1, v=1.5)), run=('Gallop', 0, 1, dict(loop=1, v=8.5)), leap=('Gallop_Jump', 0, 1, {}), bite=('Attack', 0, 1, dict(hit=[.42, .62], warn=.18)), hitL=('Idle_HitReact_Left', 0, 1, {}), hitR=('Idle_HitReact_Right', 0, 1, {}), die=('Death', 0, 1, {}))
SC = dict(idle=('Idle', 0, 1, dict(loop=1)), idle2=('Idle_Headlow', 0, 1, dict(loop=1)), walk=('Walk', 0, 1, dict(loop=1, v=1.7)), run=('Gallop', 0, 1, dict(loop=1, v=9.5)), leap=('Gallop_Jump', 0, 1, {}), butt=('Attack_Headbutt', 0, 1, dict(hit=[.42, .62], warn=.18)), kick=('Attack_Kick', 0, 1, dict(hit=[.42, .66], warn=.18)), hitL=('Idle_HitReact_Left', 0, 1, {}), hitR=('Idle_HitReact_Right', 0, 1, {}), die=('Death', 0, 1, {}), eat=('Eating', 0, 1, dict(loop=1)))


def eyes(s, col, r, lift=0.0):
    k = np.isin(s.mat, ['Eyes_Black', 'Material.011']); 
    for sg in (-1, 1):
        q = s.v[np.unique(s.f[k])]; q = q[q[:, 0] * sg > 0]
        if len(q): c = q.mean(0); v, f, u = ball((r * .55, r * .62, r), (0, 0, 0), 10); s.put(v + c + V(sg * r * .1, lift, 0), f, M(col, .3, 0, glow=1.0), u, 'Head')


def wolf(out):
    s = Animal('wolf', 1.02, WC, 1); z = s.v[:, 2]; y = s.v[:, 1]; top = lambda v: np.clip((v[:, 1] - .55) / .5, 0, 1); crack = lambda v, n: np.where((np.abs(noise3(v, 5.2, 3)) < .045) & (v[:, 1] > .35), .55, 0)
    s.body(lambda v, n: rgb('#23283a') * (1 - .55 * top(v)[:, None]) + rgb('#0e1018') * .55 * top(v)[:, None] + rgb('#3a4860') * (np.clip(-n[:, 1], 0, 1) * .5)[:, None], .85, None); g = crack(s.v, s.n); s.m.c[0][g > 0] = rgb('#35e8d0'); s.m.m[0][:, 3] = g
    s.tuft(560, .19, lambda c: np.clip((c[:, 1] - .62) / .3, 0, 1) ** 1.2 * (1 + 2.2 * np.clip((c[:, 2] - .10) / .5, 0, 1)) + .02, '#151926', '#46587a', seed=1); s.tuft(130, .26, lambda c: np.clip((c[:, 1] - .78) / .2, 0, 1) * np.clip((c[:, 2] - .05) / .4, 0, 1) * (np.abs(c[:, 0]) < .12), '#10131e', '#5cf0e0', up=1.0, seed=2); s.tuft(90, .22, lambda c: (c[:, 2] < s.J('Tail1')[2]) * 1.0, '#151926', '#5cf0e0', up=.5, seed=3); eyes(s, '#7affea', .034)
    for c in ('.L', '.R'):
        for b in ('FF', 'FFB'): p = s.J(b + c); [s.put(*(lambda q: (q[0], q[1], M('#d8e8e4', .4), q[2]))(tube([p + V(dx, -p[1] + .05, .06), p + V(dx * 1.2, -p[1] + .012, .15)], [.014, .002], 5)), bone=b + c) for dx in (-.035, 0, .035)]
    s.save(f'{out}/wolf.json', lo=2400)


def stag(out):
    s = Animal('stag', 2.55, SC, 1); H = s.J('Head'); top = lambda v: np.clip((v[:, 1] - 1.4) / 1.3, 0, 1); s.body(lambda v, n: rgb('#1c2430') * (1 - .6 * top(v)[:, None]) + rgb('#0c1016') * .6 * top(v)[:, None] + rgb('#31465a') * (np.clip(-n[:, 1], 0, 1) * .5)[:, None]); g = np.where((np.abs(noise3(s.v, 2.0, 5)) < .040) & (s.v[:, 1] > .8), .6, 0); s.m.c[0][g > 0] = rgb('#8affe0'); s.m.m[0][:, 3] = g
    s.tuft(900, .42, lambda c: np.clip((c[:, 1] - 1.5) / .9, 0, 1) * (1 + 2.5 * np.clip((c[:, 2] - .3) / 1.0, 0, 1)) * (c[:, 1] < H[1] + .1) + .015, '#10161f', '#3f6078', seed=1); s.tuft(240, .70, lambda c: ((c[:, 2] > .55) & (c[:, 1] > 1.55) & (c[:, 1] < H[1] - .1) & (c[:, 1] < 2.9)) * 1.0, '#0e141c', '#8affe0', back=V(0, -.9, .1), up=.6, seed=2); eyes(s, '#caffef', .085)
    bone = M('#cfd8c8', .6, 0, 'rock', tile=.8); gl = M('#8affe0', .4, 0, glow=.85); rs = np.random.RandomState(4)
    for sg in (-1, 1):                                                                  # 나뭇가지처럼 갈라진 거대한 뿔
        base = H + V(sg * .13, .30, .02); P = [base, base + V(sg * .35, .55, -.20), base + V(sg * .95, 1.05, -.35), base + V(sg * 1.35, 1.75, -.20), base + V(sg * 1.35, 2.45, .15)]; v, f, u = tube(P, [.11, .10, .085, .06, .012], 9); s.put(v, f, bone, u, 'Head')
        for t, d, L in ((1, V(sg * .1, .75, .75), .95), (1.5, V(sg * .2, .9, .55), .85), (2, V(-sg * .15, 1, .35), 1.05), (2.4, V(sg * .95, .6, .1), .85), (2.8, V(-sg * .35, 1, -.1), .95), (3.2, V(sg * .8, .75, -.2), .75), (3.5, V(-sg * .5, .8, .4), .6)):
            i = int(t); q = P[i] + (P[min(4, i + 1)] - P[i]) * (t - i); e = q + nz(d) * L; m = (q + e) / 2 + V(0, -.08, .10); v, f, u = tube([q, m, e], [.060, .046, .004], 7); s.put(v, f, bone, u, 'Head'); 
            if rs.rand() < .8: v, f, u = tube([m, m + V(rs.uniform(-.2, .2), .35, rs.uniform(-.2, .2))], [.032, .003], 6); s.put(v, f, bone, u, 'Head')
            for _ in range(2): p = q + (e - q) * rs.uniform(.3, .95); [s.put(*(lambda w: (w[0], w[1], gl, w[2]))(ball(.034, tuple(p + rs.normal(size=3) * .05), 7)), bone='Head')]
        for i in range(5): p = P[1] + (P[3] - P[1]) * (i / 4); q = p + V(rs.uniform(-.1, .1), -rs.uniform(.5, 1.1), rs.uniform(-.1, .1)); v, f, u = tube([p, (p + q) / 2 + V(.05, 0, .04), q], [.012, .010, .003], 5); s.put(v, f, M('#2f6a58', .9), u, 'Head'); v, f, u = ball(.045, tuple(q), 7); s.put(v, f, gl, u, 'Head')
    s.save(f'{out}/stag.json')


def horse(out, dark=False):
    """전투마: 뿔을 떼고 갈기, 안장, 굴레, 마갑을 얹는다"""
    Animal.pick = lambda s, v, f, mat: ~np.isin(mat, ['horn']); s = Animal('stag', 1.62, SC, 1); del Animal.pick; H, N1 = s.J('Head'), s.J('Neck1'); q = s.v; k = np.clip((q[:, 1] - 1.0) / .5, 0, 1); col = rgb('#1d1a22' if dark else '#5a3a28'); cc = M('#3a0f16' if dark else '#22335f', .85, 0, 'plain', tile=2); tr = M('#c8283a' if dark else '#d9a441', .4, 1, 'metal', tile=2)
    # 목과 몸통을 말답게 굵힌다
    ax = np.array([s.J(b) for b in ('Torso2', 'Torso3', 'Neck1', 'Neck2', 'Neck3')]); from scipy.spatial import cKDTree; line = np.concatenate([a + (b - a) * np.linspace(0, 1, 12)[:, None] for a, b in zip(ax[:-1], ax[1:])]); dd, i = cKDTree(line).query(s.v); m = np.clip(1 - dd / .55, 0, 1) * (s.v[:, 1] > .75); s.v = s.v + (s.v - line[i]) * V(.62, .34, .30) * m[:, None]; bz = np.clip((s.v[:, 1] - .70) / .3, 0, 1) * np.clip((s.J('Neck1')[2] + .1 - s.v[:, 2]) / .3, 0, 1); s.v[:, 0] *= 1 + .16 * bz; mz = (s.v[:, 2] > H[2] + .02) & (s.v[:, 1] < H[1] + .15); s.v[mz] += (s.v[mz] - H) * V(.25, .10, .22)
    s.t = None; s.kd = None; s.body(lambda v, n: col * (1 - .35 * np.clip(-n[:, 1], 0, 1))[:, None] * np.where(v[:, 1:2] < .30, .35, 1.0)); eyes(s, '#ff4a3a' if dark else '#1a1210', .030); mane = '#0c0a0e' if dark else '#2a1a14'
    s.tuft(260, .34, lambda c: ((c[:, 1] > N1[1] - .02) & (c[:, 2] > N1[2] - .1) & (np.abs(c[:, 0]) < .07) & (c[:, 1] > np.interp(c[:, 2], [N1[2], H[2]], [N1[1] + .05, H[1] + .05]))) * 1.0, mane, '#6a2a30' if dark else '#6a4a34', back=V(.5, -.7, -.5), up=.5, seed=2, width=.16); T_ = s.J('Tail1')
    for i in range(16): a = V((i % 4 - 1.5) * .02, 0, -.02 * (i // 4)); v, f, u = tube([T_ + a, T_ + a + V(0, -.05, -.18), T_ + a * 2 + V(0, -.45, -.28), T_ + a * 3 + V(0, -.92 - .03 * i % .1, -.24)], [.030, .038, .030, .003], 6); W = np.zeros((len(v), len(s.B))); t = np.clip((T_[1] - v[:, 1]) / .9, 0, 1); W[:, s.B.index('Tail1')] = 1 - t; W[:, s.B.index([b for b in s.B if b.startswith('Tail')][-1])] = t; s.put(v, f, M(mane, .8, 0, 'hair', tile=4), u, w=W)
    # 마갑 천: 앞가슴에서 엉덩이까지 몸을 감싼다
    z0, z1 = s.J('Back')[2] - .30, s.J('Torso3')[2] + .02; nt, nh = 15, 25; sp = np.array([s.J(b) for b in ('Back', 'Torso', 'Torso2', 'Torso3', 'Neck1')]); sp = sp[np.argsort(sp[:, 2])]; v, uv, W = [], [], []
    for i in range(nt):
        z = z0 + (z1 - z0) * i / (nt - 1); y = np.interp(z, sp[:, 2], sp[:, 1]); sl = s.v[np.abs(s.v[:, 2] - z) < .10]; sl = sl[sl[:, 1] > .62 * 1.0]; wd = np.abs(sl[:, 0]).max() if len(sl) else .28; tp = sl[:, 1].max() if len(sl) else y + .15; tp = min(tp, y + .32)
        for j in range(nh): a = (-1 + 2 * j / (nh - 1)); b = abs(a); x = np.sign(a) * (wd + .055) * min(1, b * 1.9) ** .8; h = tp + .03 - .10 * (b * 1.9) ** 2 if b < .5 else tp - .10 - (b - .5) * 1.60; v.append((x * (1 + .10 * max(0, b - .5) * 2 + .03 * sin(z * 14 + b * 5) * (b > .5)), h, z)); uv.append((z, h)); g = s.w[s.near(np.array([[np.sign(a) * wd * min(1, b * 2), max(h, .85), z]]))[0]] if hasattr(s, 'v') else 0; W.append(g)
    v, W = np.array(v), np.array(W); body_ = [s.B.index(b) for b in ('Back', 'Torso', 'Torso2', 'Torso3', 'Neck1')]; W2 = np.zeros_like(W); near_ = np.array([s.J(s.B[b]) for b in body_])[:, 2]; 
    for r, p in enumerate(v): d_ = np.exp(-((near_ - p[2]) / .16) ** 2); W2[r, body_] = d_ / d_.sum()
    F = grid(nt, nh); s.put(v, np.vstack([F, F[:, ::-1]]), cc, np.array(uv), w=W2, crease=70)
    for row in (0, nh - 1): p = v[row::nh]; q_, f, u = tube(p, .014, 6); s.put(q_, f, tr, u, w=np.repeat(W2[row::nh], 7, 0)[:len(q_)] if len(np.repeat(W2[row::nh], 7, 0)) >= len(q_) else np.vstack([np.repeat(W2[row::nh], 7, 0), W2[[row, -1]]])[:len(q_)])
    c = s.J('Torso2') * .5 + s.J('Torso3') * .5; top_ = s.v[(np.abs(s.v[:, 2] - c[2]) < .12) & (np.abs(s.v[:, 0]) < .1)][:, 1].max(); s.seat = V(0, top_ + .06, c[2] - .10); lt = M('#4a2a1c', .55, 0, 'leather', tile=2.5)
    v, f, u = ball((.20, .065, .28), tuple(s.seat), 14); s.put(v, f, lt, u, 'Torso2'); [s.put(*(lambda w: (w[0], w[1], lt, w[2]))(ball((.13, .085, .045), tuple(s.seat + V(0, .055, e)), 12)), bone='Torso2') for e in (-.26, .25)]
    for e in (-1, 1): v, f, u = tube([s.seat + V(e * .19, 0, .05), s.seat + V(e * .30, -.55, .08)], .014, 5); s.put(v, f, lt, u, 'Torso2'); v, f, u = tube([s.seat + V(e * .30 + .06 * cos(a), -.60 + .06 * sin(a), .08) for a in np.linspace(0, 6.28, 11)], .010, 5, False); s.put(v, f, tr, u, 'Torso2')
    # 이마 판과 굴레
    hz = s.v[(s.v[:, 2] > H[2] + .02) & (s.v[:, 1] > H[1] - .35)]; p0 = H + V(0, .16, .06); e_ = hz[np.argmax(hz[:, 2])]; v, f = loft([[p0 * (1 - t) + (e_ + V(0, .07, 0)) * t + V(x * (.085 - .03 * t), .035 + .02 * (1 - abs(x)), .0) for x in (-1, -.5, 0, .5, 1)] for t in np.linspace(0, .85, 7)], False, (False, False)); s.put(v, np.vstack([f, f[:, ::-1]]), M('#8a8f9e' if not dark else '#33313c', .3, 1, 'metal', tile=1.6), None, 'Head', crease=50); v, f, u = tube([p0 + V(0, .06, .02), p0 + V(0, .30, .14)], [.022, .002], 8); s.put(v, f, tr, u, 'Head')
    for e in (-1, 1): v, f, u = tube([e_ + V(e * .07, .0, -.08), (e_ + s.seat) / 2 + V(e * .20, -.02, .1), s.seat + V(e * .06, .22, .34)], .009, 5); W = np.zeros((len(v), len(s.B))); t = np.clip((v[:, 2] - s.seat[2]) / (e_[2] - s.seat[2]), 0, 1); W[:, s.B.index('Torso3')] = np.clip(1 - t * 2, 0, 1); W[:, s.B.index('Neck2')] = np.clip(1 - abs(t - .5) * 2, 0, 1); W[:, s.B.index('Head')] = np.clip(t * 2 - 1, 0, 1); s.put(v, f, lt, u, w=W)
    s.save(f'{out}/{"dhorse" if dark else "horse"}.json', dict(seat=s.seat.round(3).tolist()), lo=4000)


if __name__ == '__main__': [dict(wolf=wolf, stag=stag, horse=horse, dhorse=lambda o: horse(o, True))[n](sys.argv[1]) for n in sys.argv[2:]]
