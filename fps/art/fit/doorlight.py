"""문짝이 받는 빛: 여닫이문은 움직이므로 빛 지도가 없다. 문 양옆 벽이 받는 빛을 앞뒤로 재어 두고 js/doors.js 가 문의 밝기를 거기에 맞춘다
(재 둔 빛이 없으면 어두운 방의 문이 벽 너머 밝은 방의 빛으로 환해진다)"""
import re, json, subprocess, numpy as np; from mapio import *; from PIL import Image
def doors(name):
    s = open(f'{ROOT}/js/doors.js').read(); i = s.index('const O = '); k = s.index('};', i) + 2; t = s[i:k].replace('export const', 'const'); return json.loads(subprocess.check_output(['node', '-e', t + 'console.log(JSON.stringify(DOORS))'])).get(name, [])
def light(name, W):
    m = Map(name); R = Rays(m.P, m.I); out = {}
    for t in ('day', 'night'):
        im = np.asarray(Image.open(f'{W}/orig/{name}_{t}.webp').convert('RGB')).astype(float) / 255; im = np.where(im <= .04045, im / 12.92, ((im + .055) / 1.055) ** 2.4) ** 2; H, Wd = im.shape[:2]; L = []
        for q in doors(name):
            h, e = np.array([q[0], q[4], -q[1]]), np.array([q[2], q[4], -q[3]]); u = (e - h) / np.linalg.norm(e - h); w = np.linalg.norm(e - h); c = (h + e) / 2; n = np.array([-u[2], 0, u[0]]); row = []
            for s in (1, -1):
                v = []
                for g in (-1, 1):
                    for y in (.5, 1.1, 1.7):
                        o = c + n * s * .9 + u * g * (w / 2 + .24) + [0, y, 0]; d, i = R.cast(o, -n * s); d, i = d[0], i[0]
                        if i < 0 or d > 1.2: continue
                        T = m.P[m.I[i]]; p = o - n * s * d; a, b_ = T[1] - T[0], T[2] - T[0]; M = np.array([[a @ a, a @ b_], [a @ b_, b_ @ b_]])
                        if abs(np.linalg.det(M)) < 1e-12 or m.N[m.I[i][0]] @ (n * s) < .5: continue
                        x, z = np.linalg.solve(M, [a @ (p - T[0]), b_ @ (p - T[0])]); U = m.U2[m.I[i]]; r = U[0] + x * (U[1] - U[0]) + z * (U[2] - U[0]); v.append(im[min(H - 1, max(0, int(r[1] * H))), min(Wd - 1, max(0, int(r[0] * Wd)))])
                row += [float(f'{x:.4g}') for x in np.mean(v, 0)] if v else [-1, -1, -1]
            L.append(row)
        out[t] = L
    return out
if __name__ == '__main__': import sys; [print(sys.argv[1], t, *v, sep='\n') for t, v in light(*sys.argv[1:3]).items()]
