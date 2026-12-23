"""게임 뼈대와 동작. 뼈의 쉬는 자세는 회전이 없고(위치만), 동작은 뼈마다 '쉬는 자세에서 돌아간 만큼'의 전체 회전으로 적는다.
좌표: y 위, 인물은 +z를 본다. 인물의 왼쪽이 +x."""
import json, numpy as np, mh
from numpy import sin, cos, radians
BONES = ['hips', 'spine', 'chest', 'neck', 'head', 'clavL', 'armL', 'foreL', 'handL', 'clavR', 'armR', 'foreR', 'handR',
         'thighL', 'shinL', 'footL', 'toeL', 'thighR', 'shinR', 'footR', 'toeR', 'wpnR', 'wpnL', 'skF', 'skB', 'skL', 'skR', 'cape1', 'cape2', 'cape3']
PAR = [-1, 0, 1, 2, 3, 2, 5, 6, 7, 2, 9, 10, 11, 0, 13, 14, 15, 0, 17, 18, 19, 12, 8, 0, 0, 0, 0, 2, 27, 28]
B = {n: i for i, n in enumerate(BONES)}; NB = len(BONES); KEYED = 23
V = lambda *a: np.array(a, float)


def nz(v, e=1e-9): return v / max(np.linalg.norm(v), e)
def rx(a): c, s = cos(radians(a)), sin(radians(a)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = cos(radians(a)), sin(radians(a)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = cos(radians(a)), sin(radians(a)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def ypr(y, p=0, r=0): return ry(y) @ rx(p) @ rz(r)          # yaw(왼쪽 +), pitch(숙임 +), roll
def frame(x, z): x = nz(x); y = nz(np.cross(z, x)); return np.stack([x, y, np.cross(x, y)], 1)
def axis(a, t): a = nz(a); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + sin(t) * K + (1 - cos(t)) * K @ K


def to_q(m):
    t = np.trace(m)
    if t > 0: s = np.sqrt(t + 1) * 2; q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = np.sqrt(max(1e-9, m[i, i] - m[j, j] - m[k, k] + 1)) * 2; q = [0] * 4
        q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s; q[3] = (m[k, j] - m[j, k]) / s
    return nz(np.array(q))


def from_q(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


class Rig:
    """J: 뼈 이름 → 쉬는 위치. 손과 발의 방향 기준도 함께 갖는다."""
    def __init__(s, J, hands, feet):
        s.J = np.array([J[n] for n in BONES], float); s.hand, s.foot = hands, feet; p = s.p; s.F = {}
        for c in 'LR':
            u, l = nz(p('fore' + c) - p('arm' + c)), nz(p('hand' + c) - p('fore' + c)); n = nz(np.cross(u, l)); s.F['arm' + c] = frame(u, n); s.F['fore' + c] = frame(l, n)
            f, t = hands[c]; s.F['hand' + c] = frame(f, np.cross(f, t))                                   # x: 손가락 쪽, y: 엄지 쪽
            u, l = nz(p('shin' + c) - p('thigh' + c)), nz(p('foot' + c) - p('shin' + c)); k = V(1, 0, 0); s.F['thigh' + c] = frame(u, k); s.F['shin' + c] = frame(l, k)
            s.F['foot' + c] = frame(V(feet[c][0], 0, feet[c][2]), V(1, 0, 0))
        s.la = np.linalg.norm(p('foreL') - p('armL')); s.lf = np.linalg.norm(p('handL') - p('foreL')); s.lt = np.linalg.norm(p('shinL') - p('thighL')); s.ls = np.linalg.norm(p('footL') - p('shinL')); s.hip_h = p('hips')[1]; s.ank = p('footL')[1]
    def p(s, n): return s.J[B[n]]

    def fk(s, R, hip):
        P = np.zeros((NB, 3)); P[0] = hip
        for i in range(1, NB): P[i] = P[PAR[i]] + R[PAR[i]] @ (s.J[i] - s.J[PAR[i]])
        return P

    def solve(s, k):
        """자세 하나를 뼈 회전으로. k: 사람이 적은 자세(아래 REST 참고)"""
        R = np.stack([np.eye(3)] * NB); hip = V(0, s.hip_h, 0) + V(*k['hip']) * s.k; H = ypr(*k['hrot']); R[0] = H
        S = ypr(*k['spine']); q = to_q(S); half = from_q(nz(q + V(0, 0, 0, 1))); R[1] = H @ half; R[2] = H @ S; hd = ypr(*k['head']); hq = to_q(hd); cq = to_q(R[2]); hq = hq if hq @ cq > 0 else -hq; R[4] = hd; R[3] = from_q(nz(hq + cq))
        P = s.fk(R, hip)
        for c, sg in (('L', 1), ('R', -1)):
            ci, a, f, h = (B[x + c] for x in ('clav', 'arm', 'fore', 'hand')); g = k[c.lower() + 'h']; w = k.get('w' + c); C = R[2]
            tgt = V(*g) * s.k
            if k.get('space', 'root') == 'chest' or k.get(c.lower() + 'chest'): tgt = P[2] + C @ (tgt - V(0, 0, 0))
            if w is not None: d, e = nz(V(*w[0])), V(*w[1]); e = nz(e - d * (e @ d)); hf = frame(e, np.cross(e, d)); wr = tgt - e * s.grip
            else: hf = None; wr = tgt
            sh0 = P[ci] + C @ (s.J[a] - s.J[ci]); lift = k.get(c.lower() + 'sh'); v = nz(wr - sh0); rest = nz(C @ (s.J[a] - s.J[ci])); reach = np.linalg.norm(wr - sh0) / (s.la + s.lf)
            m = np.clip((reach - 0.55) * 0.55, 0, 0.26) + (0.12 if v[1] > 0.2 else 0); ax = np.cross(rest, v); R[ci] = axis(ax, m * min(1, np.linalg.norm(ax))) @ C if np.linalg.norm(ax) > 1e-4 else C
            sh = P[ci] + R[ci] @ (s.J[a] - s.J[ci]); L = np.linalg.norm(wr - sh); mx = (s.la + s.lf) * 0.985
            if L > mx: wr = sh + (wr - sh) * mx / L; L = mx
            L = max(L, abs(s.la - s.lf) + 0.03); d = nz(wr - sh); pole = V(*k.get(c.lower() + 'el', (0.75 * sg, -0.85, -0.45))); pole = C @ pole; pole = nz(pole - d * (pole @ d)); ca = np.clip((s.la ** 2 + L * L - s.lf ** 2) / (2 * s.la * L), -1, 1); el = sh + (d * ca + pole * np.sqrt(1 - ca * ca)) * s.la
            u, l = nz(el - sh), nz(wr - el); n = np.cross(u, l); n = nz(n) if np.linalg.norm(n) > 1e-3 else nz(np.cross(u, -pole)); R[a] = frame(u, n) @ s.F['arm' + c].T; F0 = frame(l, n) @ s.F['fore' + c].T
            if hf is not None:
                Rh = hf @ s.F['hand' + c].T; t0 = F0 @ s.hand[c][1]; t1 = Rh @ s.hand[c][1]; t0, t1 = [nz(x - l * (x @ l)) for x in (t0, t1)]; tw = np.arctan2(np.cross(t0, t1) @ l, t0 @ t1); R[f] = axis(l, tw * 0.55) @ F0; R[h] = Rh
                R[B['wpn' + c]] = frame(d := nz(V(*w[0])), np.cross(d, e))                                    # 무기 뼈: x=칼끝, y=날
            else: R[f] = F0; R[h] = F0 @ rx(0); R[B['wpn' + c]] = R[h] @ s.F['hand' + c] @ np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1.]])
        for c, sg in (('L', 1), ('R', -1)):
            t, sh, ft, to = (B[x + c] for x in ('thigh', 'shin', 'foot', 'toe')); x, y, z, yaw, pit = k[c.lower() + 'f']; FR = ry(yaw) @ rx(pit); toe = V(0, 0, 0.13) * s.k; base = V(x, y, z) * s.k
            an = base + ry(yaw) @ (toe + rx(pit) @ (V(0, s.ank, 0) - toe)) if pit > 0 else base + FR @ V(0, s.ank, 0)
            hp = P[t]; L = np.linalg.norm(an - hp); mx = (s.lt + s.ls) * 0.995
            if L > mx: an = hp + (an - hp) * mx / L; L = mx
            d = nz(an - hp); pole = ry(yaw * 0.7) @ V(0.12 * sg, 0.1, 1); pole = nz(pole - d * (pole @ d)); ca = np.clip((s.lt ** 2 + L * L - s.ls ** 2) / (2 * s.lt * L), -1, 1); kn = hp + (d * ca + pole * np.sqrt(1 - ca * ca)) * s.lt; u, l = nz(kn - hp), nz(an - kn); n = nz(np.cross(pole, -d)); n = nz(np.cross(d, pole)) * -1
            R[t] = frame(u, -n) @ s.F['thigh' + c].T; R[sh] = frame(l, -n) @ s.F['shin' + c].T; R[ft] = FR @ frame(V(0, 0, 1), V(1, 0, 0)) @ s.F['foot' + c].T; R[to] = ry(yaw) @ frame(V(0, 0, 1), V(1, 0, 0)) @ s.F['foot' + c].T if pit > 0 else R[ft]
        for i in range(23, NB): R[i] = R[PAR[i]]
        return R, hip


REST = dict(hip=(0, 0, 0), hrot=(0, 0, 0), spine=(0, 0, 0), head=(0, 0, 0), lh=(0.3, 0.95, 0.12), rh=(-0.3, 0.95, 0.12), lf=(0.12, 0, 0, 8, 0), rf=(-0.12, 0, 0, -8, 0))


def human(P, k=1.0):
    """MakeHuman 몸에서 게임 뼈대를 만든다. P는 발바닥이 y=0인 정점"""
    j = mh.joints(P); h = lambda n: j[n][0]; J = dict(hips=h('spine05'), spine=h('spine04'), chest=h('spine02'), neck=h('neck01'), head=h('head'))
    hands, feet = {}, {}
    for c in 'LR':
        J['clav' + c] = h(f'clavicle.{c}'); J['arm' + c] = h(f'upperarm01.{c}'); J['fore' + c] = h(f'lowerarm01.{c}'); J['hand' + c] = h(f'wrist.{c}'); J['thigh' + c] = h(f'upperleg01.{c}'); J['shin' + c] = h(f'lowerleg01.{c}'); J['foot' + c] = h(f'foot.{c}')
        toes = np.mean([h(f'toe{i}-1.{c}') for i in range(1, 6)], 0); J['toe' + c] = toes; feet[c] = toes - J['foot' + c]
        k1, k4 = h(f'finger2-1.{c}'), h(f'finger5-1.{c}'); f = nz((k1 + k4) / 2 - J['hand' + c]); t = nz(k1 - k4); t = nz(t - f * (t @ f)); hands[c] = (f, t); J['wpn' + c] = J['hand' + c] + f * 0.085 * k
    H = J['hips']; J.update(skF=H + V(0, 0.02, 0.1), skB=H + V(0, 0.02, -0.1), skL=H + V(0.14, 0.02, 0), skR=H + V(-0.14, 0.02, 0)); C = J['chest']; J.update(cape1=V(0, J['neck'][1] - 0.03, C[2] - 0.11), cape2=V(0, J['hips'][1] + 0.1, C[2] - 0.16), cape3=V(0, J['shinL'][1] + 0.12, C[2] - 0.2))
    r = Rig(J, hands, feet); r.k = k; r.grip = 0.085 * k; return r


# ── 가져온 동작 옮기기 ─────────────────────────
SRC = dict(hips='Hips', spine='Abdomen', chest='Chest', neck='Neck', head='Head', clavL='Shoulder.L', armL='UpperArm.L', foreL='LowerArm.L', handL='Wrist.L', clavR='Shoulder.R', armR='UpperArm.R', foreR='LowerArm.R', handR='Wrist.R', thighL='UpperLeg.L', shinL='LowerLeg.L', footL='Foot.L', thighR='UpperLeg.R', shinR='LowerLeg.R', footR='Foot.R')


class Source:
    def __init__(s, path):
        s.d = json.load(open(path)); N = s.d['nodes']; s.n = {n['name']: i for i, n in enumerate(N)}; s.ibm = {j: np.array(s.d['ibm'][i * 16:i * 16 + 16]).reshape(4, 4).T for i, j in enumerate(s.d['joints'])}
        C = rx(-90); s.C = C; pos = lambda n: C @ np.linalg.inv(s.ibm[s.n[n]])[:3, 3]; s.bind = {b: pos(a) for b, a in SRC.items()}; b = s.bind; s.F = {}
        for c, sg in (('L', 1), ('R', -1)):
            u, l = nz(b['fore' + c] - b['arm' + c]), nz(b['hand' + c] - b['fore' + c]); hx = nz(pos(f'Middle1.{c}') - b['hand' + c]); th = nz(pos(f'Index1.{c}') - pos(f'Pinky1.{c}')); th = nz(th - hx * (th @ hx)); n = nz(np.cross(u, V(0, 0, 1)))
            s.F['arm' + c] = frame(u, n); s.F['fore' + c] = frame(l, n); s.F['hand' + c] = frame(hx, np.cross(hx, th)); k = V(1, 0, 0)
            s.F['thigh' + c] = frame(b['shin' + c] - b['thigh' + c], k); s.F['shin' + c] = frame(b['foot' + c] - b['shin' + c], k); s.F['foot' + c] = frame(V(0, 0, 1), k)
        s.h = b['hips'][1]

    def glob(s, clip, t):
        N = s.d['nodes']; T = [[list(n['t']), list(n['r']), list(n['s'])] for n in N]
        for c in s.d['clips'][clip]:
            ts, v, n = c['t'], c['v'], c['n']; i = int(np.clip(np.searchsorted(ts, t, 'right') - 1, 0, len(ts) - 2)) if len(ts) > 1 else 0; j = min(i + 1, len(ts) - 1); f = 0 if j == i else np.clip((t - ts[i]) / (ts[j] - ts[i]), 0, 1); a, b = np.array(v[i * n:i * n + n]), np.array(v[j * n:j * n + n])
            if c['path'] == 'rotation' and a @ b < 0: b = -b
            q = a + (b - a) * f; T[c['node']][{'translation': 0, 'rotation': 1, 'scale': 2}[c['path']]] = list(nz(q) if c['path'] == 'rotation' else q)
        G = [None] * len(N)
        for i, n in enumerate(N):
            M = np.eye(4); M[:3, :3] = from_q(np.array(T[i][1])) @ np.diag(T[i][2]); M[:3, 3] = T[i][0]; G[i] = M if n['p'] < 0 else G[n['p']] @ M
        return G

    def length(s, clip): return max(c['t'][-1] for c in s.d['clips'][clip])


def retarget(src, clip, rig, fps=30, t0=0, t1=None, speed=1.0, loop=False):
    L = (t1 or src.length(clip)) - t0; n = max(2, round(L / speed * fps) + 1); out, hips = [], []; M0 = src.glob(clip, t0)[src.n['Hips']] @ src.ibm[src.n['Hips']]; k = rig.hip_h / (src.h * np.cbrt(np.linalg.det(M0[:3, :3])))
    for i in range(n):
        G = src.glob(clip, t0 + L * i / (n - 1)); R = np.stack([np.eye(3)] * NB)
        for b, a in SRC.items():
            M = G[src.n[a]] @ src.ibm[src.n[a]]; D = M[:3, :3]; D = D / np.cbrt(np.linalg.det(D)) @ src.C.T; R[B[b]] = D @ (src.F[b] @ rig.F[b].T if b in rig.F else np.eye(3))
        for c in 'LR': R[B['toe' + c]] = R[B['foot' + c]]; R[B['wpn' + c]] = R[B['hand' + c]] @ rig.F['hand' + c] @ np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1.]])
        hp = (G[src.n['Hips']] @ src.ibm[src.n['Hips']] @ np.append(src.C.T @ src.bind['hips'], 1))[:3]
        for j in range(23, NB): R[j] = R[PAR[j]]
        out.append(R); hips.append(hp * k)
    return np.array(out), np.array(hips), fps


# ── 직접 짠 동작 ─────────────────────────────
def author(rig, keys, fps=30, loop=False):
    """keys: [(초, 자세), ...]. 자세는 앞 자세에서 바뀐 것만 적는다."""
    T, K, cur = [], [], dict(REST)
    for t, k in keys: cur = {**cur, **k}; T.append(t); K.append(cur)
    names = set().union(*[set(k) for k in K]); flat = {}
    for n in names:
        a = [k.get(n) for k in K]
        if any(x is None for x in a): f = next(x for x in a if x is not None); a = [x if x is not None else f for x in a]
        flat[n] = np.array([np.ravel(x) if not isinstance(x, (bool, str)) else [0.0] for x in a], float) if not isinstance(a[0], (bool, str)) else a
    T = np.array(T); N = round(T[-1] * fps) + 1; out, hips = [], []

    def at(A, t):
        i = int(np.clip(np.searchsorted(T, t, 'right') - 1, 0, len(T) - 2)); h = T[i + 1] - T[i]; f = np.clip((t - T[i]) / h, 0, 1)
        def slope(j):
            if loop and j in (0, len(T) - 1): a, b, c = A[-2], A[0], A[1]; d0, d1 = T[-1] - T[-2], T[1] - T[0]
            elif j in (0, len(T) - 1): return np.zeros_like(A[0])
            else: a, b, c = A[j - 1], A[j], A[j + 1]; d0, d1 = T[j] - T[j - 1], T[j + 1] - T[j]
            m0, m1 = (b - a) / d0, (c - b) / d1; return np.where(m0 * m1 <= 0, 0, 2 * m0 * m1 / np.where(m0 + m1 == 0, 1, m0 + m1))   # 넘치지 않는 곡선
        m0, m1 = slope(i), slope(i + 1); f2, f3 = f * f, f ** 3
        return A[i] * (2 * f3 - 3 * f2 + 1) + m0 * h * (f3 - 2 * f2 + f) + A[i + 1] * (3 * f2 - 2 * f3) + m1 * h * (f3 - f2)
    for i in range(N):
        t = i / fps; k = {}
        for n, A in flat.items():
            if isinstance(A, list): k[n] = A[int(np.clip(np.searchsorted(T, t, 'right') - 1, 0, len(T) - 1))]; continue
            v = at(A, t); k[n] = (v[:3], v[3:]) if n in ('wR', 'wL') else tuple(v)
        R, h = rig.solve(k); out.append(R); hips.append(h)
    return np.array(out), np.array(hips), fps


def pack_clip(c):
    R, H, fps = c; Q = np.array([[to_q(R[i, b]) for b in range(KEYED)] for i in range(len(R))])
    for i in range(1, len(Q)): f = np.sum(Q[i] * Q[i - 1], 1) < 0; Q[i][f] *= -1
    return (np.clip(np.round(Q * 32767), -32767, 32767)).astype('<i2'), (H * 1000).round().clip(-32767, 32767).astype('<i2'), fps
