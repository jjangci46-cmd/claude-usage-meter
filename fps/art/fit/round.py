"""여덟 모, 열두 모로 깎인 관과 기둥, 통이 각져 보이지 않게 이웃한 면의 법선을 넓이대로 섞는다(되풀이해도 같다). python round.py 맵..."""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mapio import *; from math import cos, radians
MAT = ('pipe', 'pipered', 'steel', 'tankw', 'duct', 'stain', 'panel', 'sdoor', 'conc', 'gran', 'trim', 'rubber', 'dsteel', 'white', 'timber', 'cer', 'containr', 'block', 'iron')
for n in sys.argv[1:]:
    m = Map(n); k = np.isin(m.mat, MAT); I = m.I[k]; P = m.P; f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); a = np.linalg.norm(f, axis=1); ok = a > 1e-9; I, f, a = I[ok], f[ok], a[ok]; u = f / a[:, None]; fl = (u * m.N[I[:, 0]]).sum(1) < 0; u[fl] *= -1; f[fl] *= -1; c = I.reshape(-1); fc = np.repeat(np.arange(len(I)), 3); gm = m.G[k][ok][fc]; key = np.unique(np.concatenate([np.round(P[c] * 2000).astype(np.int64), gm[:, None]], 1), axis=0, return_inverse=True)[1].reshape(-1); od = np.argsort(key, kind='stable'); st = np.searchsorted(key[od], np.arange(key.max() + 2)); N = m.N.copy(); cs = cos(radians(48)); ch = 0
    for q in range(key.max() + 1):
        s = od[st[q]:st[q + 1]]
        if len(s) < 2: continue
        g = np.unique(fc[s]); U = u[g]
        if (U @ U.T).min() > .9995: continue
        vs = np.unique(c[s]); W = U @ m.N[vs].T; pick = W > cs                                       # 점의 법선과 48도 안쪽인 면만
        nn = (pick[..., None] * f[g][:, None, :]).sum(0); l = np.linalg.norm(nn, axis=1); g2 = l > 1e-12; r = nn[g2] / l[g2][:, None]; ch += int((np.abs(r - N[vs[g2]]).max(1) > .02).sum()); N[vs[g2]] = r
    print(n, '법선을 고친 점', ch, '/', len(np.unique(c))); m.write({tuple(m.a['n']): np.clip(np.round(N * 32767), -32767, 32767).astype('<i2')})
