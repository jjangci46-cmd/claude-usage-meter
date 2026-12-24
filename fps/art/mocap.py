"""사람이 실제로 움직인 녹화(CMU Mocap)를 게임 뼈대로 옮긴다. 관절 위치로 방향을 잡고, 걸음은 한 바퀴만 떼어 이음매 없이 돌린다."""
import os, numpy as np, rig
from rig import B, NB, KEYED, PAR, nz, V, frame, to_q, from_q, ry, rx, axis
_F = None


def raw(k):
    global _F
    if _F is None: import h5py; _F = h5py.File(os.environ['CMU'], 'r')
    w = _F['CMU_' + k]['walkers']['walker_0']; return w['body_positions'][()].T.reshape(-1, 31, 3).astype(float)


HIP = 1.04


def poses(r, k, a, b, face=None, pitch0=None):
    """a~b 장면을 뼈 회전으로. face: 앞방향(라디안)을 고정할 때"""
    P = raw(k); a0, b0 = max(0, a), min(len(P), b); P = P[a0:b0]; d = P[:, 1] - P[:, 6]; yaw = np.unwrap(np.arctan2(d[:, 1], d[:, 0]) - np.pi / 2); h = face if face is not None else np.mean(yaw); f, l = np.array([np.cos(h), np.sin(h), 0]), np.array([-np.sin(h), np.cos(h), 0]); Q = np.stack([P @ l, P[..., 2], P @ f], -1); Q[..., [0, 2]] -= Q[0, 0, [0, 2]]; sc = r.hip_h / HIP; Q *= sc
    toe = Q[:, [4, 9]] - Q[:, [3, 8]]; an = np.arctan2(-toe[..., 1], np.hypot(toe[..., 0], toe[..., 2])); low = Q[:, [3, 8], 1]; p0 = pitch0 if pitch0 is not None else np.median(an[low < np.percentile(low, 30)]); R = np.tile(np.eye(3), (len(Q), NB, 1, 1)); H = Q[:, 0].copy(); last = {}
    for i, q in enumerate(Q):
        bas = lambda lat, up: (lambda x, y: np.stack([x, y, np.cross(x, y)], 1))(*(lambda u: (nz(lat - u * (lat @ u)), u))(nz(up)))
        hp = bas(q[1] - q[6], nz(q[11] - q[0]) + V(0, .6, 0)); ch = bas(q[18] - q[25], nz(q[14] - q[11]) + V(0, .15, 0)); R[i, 0] = hp; R[i, 2] = ch; m = to_q(hp); n = to_q(ch); n = n if m @ n > 0 else -n; R[i, 1] = from_q(nz(m + n)); hd = nz(to_q(ch) * (1 if to_q(ch)[3] > 0 else -1) * .3 + V(0, 0, 0, 1) * .7); R[i, 4] = from_q(hd); R[i, 3] = from_q(nz(hd + n * (1 if n @ hd > 0 else -1)))
        for c, s, e, w, hi, kn, ak, to in (('L', 18, 19, 20, 1, 2, 3, 4), ('R', 25, 26, 27, 6, 7, 8, 9)):
            R[i, B['clav' + c]] = ch; u, lo = nz(q[e] - q[s]), nz(q[w] - q[e]); x = np.cross(u, lo); pn = last.get('a' + c, None); n = nz(x + (pn * .12 if pn is not None else 0)); last['a' + c] = n; R[i, B['arm' + c]] = frame(u, n) @ r.F['arm' + c].T; F0 = frame(lo, n) @ r.F['fore' + c].T; R[i, B['fore' + c]] = F0; R[i, B['hand' + c]] = F0; R[i, B['wpn' + c]] = F0 @ r.F['hand' + c] @ np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1.]])
            u, lo = nz(q[kn] - q[hi]), nz(q[ak] - q[kn]); x = np.cross(u, lo) + nz(hp[:, 0]) * .22; x = nz(x); R[i, B['thigh' + c]] = frame(u, x) @ r.F['thigh' + c].T; R[i, B['shin' + c]] = frame(lo, x) @ r.F['shin' + c].T; t = q[to] - q[ak]; yw = np.degrees(np.arctan2(t[0], t[2])); pt = np.degrees(np.arctan2(-t[1], np.hypot(t[0], t[2])) - p0); g = ry(np.clip(yw, -40, 40)) @ rx(np.clip(pt, -30, 75)) @ frame(V(0, 0, 1), V(1, 0, 0)) @ r.F['foot' + c].T; R[i, B['foot' + c]] = g; R[i, B['toe' + c]] = ry(np.clip(yw, -40, 40)) @ rx(np.clip(pt * .4, -15, 25)) @ frame(V(0, 0, 1), V(1, 0, 0)) @ r.F['foot' + c].T
        for j in range(23, NB): R[i, j] = R[i, PAR[j]]
    return R, H


def ground(r, R, H, pct=4):
    y = np.array([min(r.fk(R[i], H[i])[B['foot' + c]][1] for c in 'LR') for i in range(len(R))]); H = H.copy(); H[:, 1] -= np.percentile(y, pct) - r.ank; return H


def leg(r, R, H, ank, c):
    """발목이 가야 할 곳에 맞춰 다리를 다시 접는다"""
    P = r.fk(R, H); hp = P[B['thigh' + c]]; L = np.linalg.norm(ank - hp); mx = (r.lt + r.ls) * .996
    if L > mx: ank = hp + (ank - hp) * mx / L; L = mx
    d = nz(ank - hp); k0 = R[B['thigh' + c]] @ V(1, 0, 0); o = P[B['shin' + c]] - hp; o = o - d * (o @ d); q = np.cross(d, k0) * -1; q = q - d * (q @ d); pole = nz(o + nz(q) * (.04 if q @ np.cross(k0, d) >= 0 else -.04) * 1.0) if np.linalg.norm(o) > .02 else nz(np.cross(k0, d)); ca = np.clip((r.lt ** 2 + L * L - r.ls ** 2) / (2 * r.lt * L), -1, 1); kn = hp + (d * ca + pole * np.sqrt(1 - ca * ca)) * r.lt; u, l = nz(kn - hp), nz(ank - kn); n = nz(np.cross(pole, d)); R[B['thigh' + c]] = frame(u, n) @ r.F['thigh' + c].T; R[B['shin' + c]] = frame(l, n) @ r.F['shin' + c].T


def cycle(r, k, i, L, face=None, stride=1.0, blend=6, bob=1.0, lean=0.0, mirror=False, head=True):
    """걸음 한 바퀴: 제자리에서 돌고, 실제로 나아가던 빠르기를 v 로 남긴다"""
    P = raw(k); post = i + L + blend <= len(P); a = i if post else i - blend; R, H = poses(r, k, a, a + L + blend, face); Q = np.array([[to_q(R[j, b]) for b in range(NB)] for j in range(len(R))])
    for j in range(1, len(Q)): Q[j][np.sum(Q[j] * Q[j - 1], 1) < 0] *= -1
    v = (H[L] - H[0]) / L if post else (H[blend + L - 1] - H[blend - 1]) / L; n = len(H); H = H - np.outer(np.arange(n), v * [1, 0, 1]); out, hh = [], []
    for t in range(L + 1):
        t_ = t % L; o = 0 if post else blend; q, h = Q[o + t_].copy(), H[o + t_].copy()
        w = 1 - t_ / blend if post and t_ < blend else (t_ - (L - blend)) / blend if not post and t_ > L - blend else 0
        if w > 0: j = t_ + L if post else t_; q2 = Q[j] * np.where(np.sum(Q[j] * q, 1) < 0, -1, 1)[:, None]; q = q * (1 - w) + q2 * w; q /= np.linalg.norm(q, axis=1, keepdims=True); h = h * (1 - w) + H[j] * w
        out.append(q); hh.append(h)
    Q, H = np.array(out), np.array(hh); H[:, [0, 2]] -= H[:-1, [0, 2]].mean(0); H[:, 1] = H[:-1, 1].mean() + (H[:, 1] - H[:-1, 1].mean()) * bob; R = np.array([[from_q(q) for q in f] for f in Q])
    if lean:
        A = rx(lean)
        for b in ('spine', 'chest', 'clavL', 'clavR', 'armL', 'armR', 'foreL', 'foreR', 'handL', 'handR', 'wpnL', 'wpnR'): R[:, B[b]] = A @ R[:, B[b]]
    H = ground(r, R, H)
    if stride != 1:
        for t in range(len(R)):
            p = r.fk(R[t], H[t]); an = {c: p[B['foot' + c]] * [stride if abs(v[0]) > abs(v[2]) else 1, 1, stride if abs(v[2]) >= abs(v[0]) else 1] for c in 'LR'}; [leg(r, R[t], H[t], an[c], c) for c in 'LR']
    if mirror: R, H = flip(R, H); v = v * [-1, 1, 1]
    return (R, H, 30), dict(loop=1, v=round(float(np.hypot(v[0], v[2]) * stride / .0333), 2))


SWAP = [B[(n[:-1] + ('R' if n[-1] == 'L' else 'L'))] if n[-1] in 'LR' and n not in ('skL', 'skR') else B[n] for n in rig.BONES]
def flip(R, H): S = np.diag([-1., 1, 1]); return (S @ R[:, SWAP] @ S), H * [-1, 1, 1]


def carry(r, clip, pose, arms='R', keep=.25, lift=0.0):
    """달릴 때 칼 든 팔은 정한 자세로, 원래 흔들림은 조금만 남긴다"""
    (R, H, fps), info = clip; R = R.copy(); S, _ = r.solve({**rig.REST, **pose}); C0 = S[B['chest']]
    for t in range(len(R)):
        C = R[t, B['chest']]
        for c in arms:
            for b in ('arm', 'fore', 'hand', 'wpn'): i = B[b + c]; a, q = to_q(C @ C0.T @ S[i]), to_q(R[t, i]); q = q if a @ q > 0 else -q; R[t, i] = from_q(nz(a * (1 - keep) + q * keep)) if b in ('arm', 'fore') else C @ C0.T @ S[i]
    return (R, H, fps), info


CARRY = dict(spine=(0, 8, 0), rh=(-0.44, 0.86, -0.12), wR=((-0.10, -0.22, -0.96), (0, -0.96, 0.22)), lh=(0.34, 1.0, 0.2))
def walks(r):
    C = {}; c = lambda *a, **k: cycle(r, *a, **k)
    C['walk'] = c('035_05', 22, 39, stride=1.08); C['run'] = c('009_07', 6, 25, stride=1.22, lean=6); C['sprint'] = c('016_46', 8, 22, stride=1.34, lean=12, bob=1.15, blend=5)
    C['runB'] = c('143_39', 76, 21, stride=1.6); C['runL'] = c('006_09', 21, 22, stride=1.55); C['runR'] = c('006_09', 21, 22, stride=1.55, mirror=True)
    for n in ('walk', 'run', 'sprint'): C[n + 'S'] = carry(r, C[n], CARRY, keep=.3 if n != 'walk' else .5)
    return C
