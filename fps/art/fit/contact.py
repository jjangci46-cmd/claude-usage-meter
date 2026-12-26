"""세간이 닿는 벽과 바닥의 그늘을 빛 지도에 더한다. python contact.py 맵 작업폴더. 처음 빛 지도는 작업폴더/orig 에 남겨 두고 늘 거기서 다시 셈한다"""
import sys, os, json, shutil, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mapio import *; from PIL import Image
name, W = sys.argv[1:3]; m = Map(name); d = np.load(f'{W}/{name}.npz'); J = json.load(open(f'{W}/{name}_box.json')); m.cut(J.get('cut', [])); P, I = d['P'].astype(float), d['I']; DM = 1.0; R = Rays(P, I)
ims = {}
for t in ('day', 'night'):
    f = f'{D}{name}_{t}.webp'; o = f'{W}/orig/{name}_{t}.webp'; os.makedirs(W + '/orig', exist_ok=True); os.path.exists(o) or shutil.copy(f, o); ims[t] = np.asarray(Image.open(o).convert('RGB')).copy()
H, Wd = ims['day'].shape[:2]; T = m.P[m.I]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(n, axis=1); n /= ar[:, None] + 1e-15; n = np.where(((n * m.N[m.I[:, 0]]).sum(1) < 0)[:, None], -n, n); ok = (ar > 1e-6) & ~np.isin(m.mat, SOFT + ('hid',))
# 세간이 있는 칸(50cm)만 본다
key = lambda p: np.floor(p / .5).astype(int); c = P[I].mean(1); cells = set(map(tuple, np.unique(np.concatenate([key(c), key(P)]), axis=0))); near = set((a + i, b + j, e + k) for a, b, e in cells for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2) for k in (-2, -1, 0, 1, 2)); print(name, '칸', len(near), '빛 지도', (Wd, H))
mn, mx = key(T.min(1)), key(T.max(1)); A3 = np.array(list(near)); lo = A3.min(0) - 1; sz = A3.max(0) - lo + 2; G = np.zeros(sz, bool); G[tuple((A3 - lo).T)] = True; IG = np.pad(G.cumsum(0).cumsum(1).cumsum(2), ((1, 0),) * 3); a = np.clip(mn - lo, 0, sz - 1); b = np.clip(mx - lo + 1, 0, sz); b = np.maximum(b, a); f = lambda x, y, z: IG[x, y, z]; cnt = f(b[:, 0], b[:, 1], b[:, 2]) - f(a[:, 0], b[:, 1], b[:, 2]) - f(b[:, 0], a[:, 1], b[:, 2]) - f(b[:, 0], b[:, 1], a[:, 2]) + f(a[:, 0], a[:, 1], b[:, 2]) + f(a[:, 0], b[:, 1], a[:, 2]) + f(b[:, 0], a[:, 1], a[:, 2]) - f(a[:, 0], a[:, 1], a[:, 2]); q = np.where(ok & (cnt > 0))[0]
UV = m.U2[m.I] * [Wd, H] - .5; X, Pw, Nw = [], [], []
for t in q:
    u = UV[t]; x0, y0 = np.floor(u.min(0)).astype(int) - 1; x1, y1 = np.ceil(u.max(0)).astype(int) + 1; e1, e2 = u[1] - u[0], u[2] - u[0]; det = e1[0] * e2[1] - e1[1] * e2[0]
    if abs(det) < 1e-9 or (x1 - x0) * (y1 - y0) > 4e6: continue
    gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); px, py = gx - u[0, 0], gy - u[0, 1]; s = (px * e2[1] - py * e2[0]) / det; w = (py * e1[0] - px * e1[1]) / det; e = 1.2 / max(1., np.sqrt(abs(det))) + 1e-6; k = (s > -e) & (w > -e) & (s + w < 1 + e) & (gx >= 0) & (gy >= 0) & (gx < Wd) & (gy < H)
    if not k.any(): continue
    s, w = np.clip(s[k], 0, 1), np.clip(w[k], 0, 1); p = T[t][0] + s[:, None] * (T[t][1] - T[t][0]) + w[:, None] * (T[t][2] - T[t][0]); z = key(p) - lo; g = ((z >= 0) & (z < sz)).all(1); g[g] = G[tuple(z[g].T)]
    if g.any(): X.append((gy[k][g] * Wd + gx[k][g])); Pw.append(p[g]); Nw.append(np.tile(n[t], (g.sum(), 1)))
X, Pw, Nw = np.concatenate(X), np.concatenate(Pw), np.concatenate(Nw); print('빛 지도의 점', len(X)); occ = np.zeros(len(X)); rs = np.random.RandomState(1); up = np.where(np.abs(Nw[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]]); tx = np.cross(up, Nw); tx /= np.linalg.norm(tx, axis=1)[:, None]; ty = np.cross(Nw, tx); K = 20
for i in range(K):
    r1 = (i + rs.rand(len(X))) / K; r2 = rs.rand(len(X)) * 6.2832 if i % 2 else (i * 2.39996 + rs.rand(len(X)) * .6); r = np.sqrt(r1); dr = tx * (r * np.cos(r2))[:, None] + ty * (r * np.sin(r2))[:, None] + Nw * np.sqrt(1 - r1)[:, None]; dist, _ = R.cast(Pw + Nw * .004, dr); occ += np.clip(1 - dist / DM, 0, 1) ** .8
fac = np.ones(H * Wd); np.minimum.at(fac, X, 1 - .92 * np.clip(occ / K, 0, 1)); fac = fac.reshape(H, Wd); hit = fac < .97; from_ = fac
from scipy.ndimage import gaussian_filter; bl = gaussian_filter(np.where(np.isfinite(fac), fac, 1), .7); fac = np.where(fac < .999, bl, fac)
for t, im in ims.items(): v = im.astype(np.float64) / 255; v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); v = v * np.sqrt(fac)[..., None]; v = np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - .055); f = f'{D}{name}_{t}.webp'; was = os.path.getsize(f'{W}/orig/{name}_{t}.webp'); Image.fromarray((np.clip(v, 0, 1) * 255).round().astype(np.uint8)).save(f + '.tmp', 'WEBP', quality=96, method=6); os.replace(f + '.tmp', f); print(t, was, '→', os.path.getsize(f), '어두워진 점', int(hit.sum()), '평균', round(float(fac[hit].mean()), 2))
