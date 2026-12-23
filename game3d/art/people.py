"""사람 몸 준비: 비율, 주먹 쥐기, 게임 뼈대 무게"""
import numpy as np, mh, rig, forge
from rig import nz, V, axis, B, NB
MAP = {'root': 'hips', 'spine05': 'hips', 'spine04': 'spine', 'spine03': 'spine', 'spine02': 'chest', 'spine01': 'chest', 'neck01': 'neck', 'neck02': 'neck', 'neck03': 'neck', 'head': 'head', 'breast': 'chest', 'clavicle': 'clav', 'shoulder01': 'clav', 'upperarm01': 'arm', 'upperarm02': 'arm', 'lowerarm01': 'fore', 'lowerarm02': 'fore', 'wrist': 'hand', 'pelvis': 'hips', 'upperleg01': 'thigh', 'upperleg02': 'thigh', 'lowerleg01': 'shin', 'lowerleg02': 'shin', 'foot': 'foot'}


def bone_map():
    m, _ = mh.base(); par = {b['name']: b['parent'] for b in m['bones']}; out = []
    for b in m['bones']:
        n = b['name']
        while True:
            s, _, c = n.partition('.'); c = c if c in 'LR' and c else ''
            if s.startswith('toe'): out.append(B['toe' + c]); break
            if s in MAP: t = MAP[s]; out.append(B[t] if t in B else B[t + c]); break
            n = par[n]
    return np.array(out)


def fist(P, curl=(58, 82, 48), thumb=(28, 30, 20), side='LR'):
    """손가락 뼈를 굽혀 쥔 손을 만든다"""
    m, a = mh.base(); J = mh.joints(P); names, off, wb, wv = mh.weights(); T = {n: np.eye(4) for n in names}; order = []
    def visit(n):
        if n in order: return
        if J[n][2]: visit(J[n][2])
        order.append(n)
    [visit(n) for n in names]
    for c in side:
        k1, k4, w = J[f'finger2-1.{c}'][0], J[f'finger5-1.{c}'][0], J[f'wrist.{c}'][0]; f = nz((k1 + k4) / 2 - w); t = nz(k1 - k4); t = nz(t - f * (t @ f)); palm = np.cross(f, t) * (1 if c == 'L' else -1); ax = np.cross(f, palm)
        for i in range(1, 6):
            for q in range(1, 4):
                n = f'finger{i}-{q}.{c}'; h = J[n][0]; an, a0 = (curl[q - 1], ax) if i > 1 else (thumb[q - 1], nz(ax * 0.55 + f * (0.9 if c == 'L' else -0.9) * 1.0 + t * 0)); R = np.eye(4); R3 = axis(a0, np.radians(an)); R[:3, :3] = R3; R[:3, 3] = h - R3 @ h; T[n] = R
    G = {}
    for n in order: p = J[n][2]; G[n] = (G[p] if p else np.eye(4)) @ T[n]
    M = np.array([G[n] for n in names]); idx = np.repeat(np.arange(len(P)), np.diff(off)); H = np.concatenate([P, np.ones((len(P), 1))], 1); moved = np.zeros((len(P), 4)); np.add.at(moved, idx, np.einsum('nij,nj->ni', M[wb], H[idx]) * wv[:, None]); s = np.zeros(len(P)); np.add.at(s, idx, wv); out = P.copy(); ok = s > 0.5; out[ok] = moved[ok, :3] / s[ok, None]; return out


def body(muscle=0.8, height=0.3, tall=1.82, extra=None, grip=True):
    """(뼈대, 감쌀 몸, 전체 정점, 정점별 뼈 무게)"""
    P = mh.male(muscle, height, extra); F, FU, uv, reg = mh.faces(); q = P[reg < 255]; k = tall / np.ptp(q[:, 1]); P = (P - [0, q[:, 1].min(), 0]) * k; r = rig.human(P); P2 = fist(P) if grip else P
    names, off, wb, wv = mh.weights(); mp = bone_map(); W = np.zeros((len(P), NB)); np.add.at(W, (np.repeat(np.arange(len(P)), np.diff(off)), mp[wb]), wv); W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    tri = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]; keep = (reg[tri] < 255).all(1); tri = tri[keep]
    return r, forge.Body(P2, tri, r, W), P, W
