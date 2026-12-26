"""세간을 게임 자료로 묶고 걷는 자리를 고친다. python pack.py 맵 작업폴더 → data/map/맵_fit.json, 맵.json 의 nav
처음 걷는 자리는 작업폴더/orig/맵.json 에 남겨 두고 늘 거기서 다시 셈한다"""
import sys, os, json, gzip, base64, shutil, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mapio import *; from scipy.ndimage import distance_transform_edt as edt
name, W = sys.argv[1:3]; d = np.load(f'{W}/{name}.npz'); bx = json.load(open(f'{W}/{name}_box.json')); LMK = {'day': 10., 'night': 1.}; A = []; off = 0
def put(a):
    global off
    q = a.tobytes(); pad = (4 - len(q) % 4) % 4; A.append(q + b'\0' * pad); o = off; off += len(q) + pad; return [o, int(a.size)]
srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055); P = d['P']; Lt = {}
for t in ('day', 'night'):
    f = f'{W}/{name}_{t}.npy'; L = np.load(f) if os.path.exists(f) and len(np.load(f, mmap_mode='r')) == len(P) else np.full((len(P), 3), .08 if t == 'day' else .002); os.path.exists(f) or print('빛이 없다', t); Lt[t] = np.round(srgb(np.clip(L / LMK[t], 0, 1) ** .5) * 255).astype(np.uint8)
CH = []; X = np.zeros((len(P), 4), np.uint16); I = d['I']; IX = []; io = 0
for t, sh, v0, vn, i0, in_ in bx['chunk']:
    p = P[v0:v0 + vn]; lo = p.min(0); k = float((p.max(0) - lo).max()) or 1.; X[v0:v0 + vn, :3] = np.round((p - lo) / k * 65535); X[v0:v0 + vn, 3] = d['Q'][v0:v0 + vn]; q = (I[i0:i0 + in_] - v0).reshape(-1); wd = 2 if vn < 65536 else 4; CH.append([t, sh, v0, vn, put(q.astype(np.uint16 if wd == 2 else np.uint32)), wd, lo.round(4).tolist(), round(k, 5)])
enc = lambda c: np.round(np.sqrt(np.clip(c, 0, 1)) * 255).astype(np.uint8); N = np.zeros((len(P), 4), np.int8); N[:, :3] = np.round(d['N'] / (np.linalg.norm(d['N'], axis=1)[:, None] + 1e-9) * 127); N[:, 3] = np.round(d['K'][:, 1] * 127); C = np.concatenate([enc(d['C']), np.round(np.clip(d['K'][:, :1], 0, 1) * 255).astype(np.uint8)], 1); j = dict(n=len(P), chunk=CH, lmk=LMK, foot=bx['foot'], box=[[*q['c'], *np.concatenate(np.array(q['R']).T).round(4).tolist(), *q['h'], q['mat']] for q in bx['box']], **{k: v for k, v in bx['extra'].items()})
j['p'] = put(X); j['nr'] = put(N); j['uv'] = put(np.round(np.clip(d['U'], 0, 1) * 65535).astype(np.uint16)); j['c'] = put(C); q8 = (d['Q'].astype(int) * 64).clip(0, 255).astype(np.uint8); j['day'] = put(np.column_stack([Lt['day'], q8])); j['night'] = put(np.column_stack([Lt['night'], q8]))
dc = f'{W}/{name}_dec.npz'                                                                          # 벽과 바닥에 붙은 얼룩, 금, 벗겨진 자리
if os.path.exists(dc):
    q = np.load(dc); D = {'chunk': json.loads(str(q['chunk'])), 'n': len(q['P'])}; lo = q['P'].min(0); k = float((q['P'].max(0) - lo).max()); D['lo'], D['k'] = lo.round(4).tolist(), k; D['p'] = put(q['P'].astype(np.float32)); D['nr'] = put(np.column_stack([np.round(q['N'] * 127), np.zeros(len(q['N']))]).astype(np.int8)); D['uv'] = put(np.round(np.clip(q['U'], 0, 1) * 65535).astype(np.uint16)); D['u2'] = put(np.round(np.clip(q['V'], 0, 1) * 65535).astype(np.uint16)); D['c'] = put(np.round(np.clip(q['C'], 0, 1) * 255).astype(np.uint8)); D['ix'] = put(q['I'].astype(np.uint32)); j['dec'] = D
import doorlight; j['door'] = doorlight.light(name, W)                                              # 문 앞뒤가 받는 빛
j['gz'] = base64.b64encode(gzip.compress(b''.join(A), 9)).decode(); f = D_ = f'{ROOT}/data/map/{name}_fit.json'; open(f + '.tmp', 'w').write(json.dumps(j, separators=(',', ':'))); os.replace(f + '.tmp', f); print(name, '세간', os.path.getsize(f), '바이트, 점', len(P))
# 걷는 자리
os.makedirs(W + '/orig', exist_ok=True); o = f'{W}/orig/{name}.npz'; m = Map(name)
if not os.path.exists(o): np.savez_compressed(o, d=m.nd, t=m.nt)
q = np.load(o); nd, nt = q['d'].astype(float) / 100, q['t'].astype(float); P_ = m.j.setdefault('parts', {}); H = P_.setdefault('hide', {}); [H.__setitem__(k, sorted(set(H.get(k, [])) | set(v))) for k, v in bx['hide'].items()]; m.cut(bx.get('cut', [])); n = m.nav; st = n['st']; X_, Z_ = np.meshgrid(n['x0'] + (np.arange(n['w']) + .5) * st, n['z0'] - (np.arange(n['h']) + .5) * st); g = m.ng / n.get('gk', 200) if m.ng is not None else 0 * X_; hit = np.zeros(X_.shape, bool); tk = n.get('tk', 100)
for b in bx['box']:
    if not b['walk']: continue
    c, R, h = np.array(b['c']), np.array(b['R']), np.array(b['h']); k = np.linalg.norm(R[:, 0]); R = R / k; h = h * k; e = np.abs(R) @ h; i = np.where((np.abs(X_[0] - c[0]) < e[0] + .1))[0]; jj = np.where(np.abs(Z_[:, 0] - c[2]) < e[2] + .1)[0]
    if not len(i) or not len(jj): continue
    s = np.s_[jj[0]:jj[-1] + 1, i[0]:i[-1] + 1]; dx, dz = X_[s] - c[0], Z_[s] - c[2]; u = np.abs(R[0, 0] * dx + R[2, 0] * dz); v = np.abs(R[0, 2] * dx + R[2, 2] * dz); q = (u < h[0] + .02) & (v < h[2] + .02) & (c[1] - e[1] < g[s] + 1.6) & (c[1] + e[1] > g[s] + .24); hit[s] |= q; nt[s] = np.where(q, np.maximum(nt[s], np.clip((c[1] + e[1]) * tk, 0, 255)), nt[s])
nd2 = np.minimum(nd, edt(~hit) * st) if hit.any() else nd; m.write({tuple(m.a['ix']): m.I.reshape(-1).astype('<u4' if m.a['w'] == 4 else '<u2'), tuple(n['d']): np.round(np.clip(nd2 * 100, 0, 255)).astype(np.uint8), tuple(n['top']): np.clip(nt, 0, 255).astype(np.uint8)}); print('걷는 넓이', round(float((nd > .34).sum() * st * st), 1), '→', round(float((nd2 > .34).sum() * st * st), 1), 'm²')
from scipy.ndimage import label
a, b_ = label(nd > .34)[1], label(nd2 > .34); sz = np.bincount(b_[0].ravel())[1:]; print('이어진 덩어리', a, '→', b_[1], sorted((sz * st * st).round(1).tolist())[::-1][:12])
