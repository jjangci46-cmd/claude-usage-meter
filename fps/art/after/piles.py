"""산업단지의 밋밋한 상자 더미 넷을 시멘트 블록, 시멘트 포대, 붉은 벽돌 더미로 바꾼다.
상자 면은 부딪힘만 남기고(hid 조각) 보이는 모양은 js/parts.js 의 piles 가 세운다. 한 번만 돌린다"""
import numpy as np
from mvsign import M
m = M('yard'); G = m.a['groups']; gi = {g[0]: g for g in G}; assert G[-1][0] == 'hid' and 'pile' not in m.j['parts']
n, o, c = gi['trim'][:3]; T = m.I[o:o + c].reshape(-1, 3); lo, hi = m.P[T].min(1), m.P[T].max(1); D = [(-10.6, -40.3, 1, 0, 0), (9.7, -24.4, 0, -1, 0), (7.4, -68.3, 1, 0, 1), (-21.6, -68.8, 1, 0, 2)]; ok = np.zeros(len(T), bool)
for x, z, dx, dz, k in D:
    a, b = ((x - .02, z - .02), (x + 3.24, z + .62)) if dx else ((x - .02, z - 3.24), (x + .62, z + .02)); ok |= (lo[:, 0] >= a[0]) & (hi[:, 0] <= b[0]) & (lo[:, 2] >= a[1]) & (hi[:, 2] <= b[1]) & (lo[:, 1] >= -.01) & (hi[:, 1] <= 1.26)
print('옮길 삼각형', ok.sum(), '(336 이어야 한다)'); assert ok.sum() == 336
I = []; at = 0; mv = T[ok].ravel()
for g in G:
    q = m.I[g[1]:g[1] + g[2]]
    if g[0] == 'trim': q = T[~ok].ravel()
    if g[0] == 'hid': q = np.concatenate([q, mv])
    g[1], g[2] = at, len(q); at += len(q); I.append(q)
I = np.concatenate(I); assert len(I) == len(m.I); m.I = I; m.j['parts']['pile'] = [list(d) for d in D]; m.save({'ix': I.astype('<u4')})
