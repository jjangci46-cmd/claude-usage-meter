"""가방에 쓰는 검 그림 일곱. 실제 모형을 직접 그려(정사영, 깊이 버퍼) 한 장에 세로로 잇는다. python icons.py 출력.webp"""
import sys, numpy as np; from PIL import Image, ImageFilter; import cast
W, H, SS = 360, 96, 3; ORDER = ['knight', 'black', 'bell', 'wolf', 'storm', 'frost', 'sun']


def draw(d):
    v, n, c, m, f = [np.asarray(d[k], float) for k in 'vncm'] + [np.asarray(d['f'], int)]; a, b = np.radians(-9), np.radians(24); Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); R = Rz @ Rx
    p, q = v @ R.T, n @ R.T; lo, hi = p.min(0), p.max(0); w, h = W * SS, H * SS; s = min((w - 24 * SS) / (hi[0] - lo[0]), (h - 14 * SS) / (hi[1] - lo[1])); X = (p[:, 0] - (lo[0] + hi[0]) / 2) * s + w / 2; Y = h / 2 - (p[:, 1] - (lo[1] + hi[1]) / 2) * s; Z = p[:, 2]; zb = np.full((h, w), -1e9); im = np.zeros((h, w, 4)); L = np.array([-.45, .62, .64]); L /= np.linalg.norm(L); V = np.array([0, 0, 1.]); Hv = (L + V) / np.linalg.norm(L + V)
    for t in f:
        x, y = X[t], Y[t]; A = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
        if abs(A) < 1e-6: continue
        x0, x1, y0, y1 = int(max(0, x.min())), int(min(w - 1, x.max() + 1)), int(max(0, y.min())), int(min(h - 1, y.max() + 1)); gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); u = ((x[1] - gx) * (y[2] - gy) - (x[2] - gx) * (y[1] - gy)) / A; k = ((x[2] - gx) * (y[0] - gy) - (x[0] - gx) * (y[2] - gy)) / A; r = 1 - u - k; on = (u >= -1e-6) & (k >= -1e-6) & (r >= -1e-6); z = u * Z[t[0]] + k * Z[t[1]] + r * Z[t[2]]; S = zb[y0:y1 + 1, x0:x1 + 1]; on &= z > S
        if not on.any(): continue
        S[on] = z[on]; N = u[..., None] * q[t[0]] + k[..., None] * q[t[1]] + r[..., None] * q[t[2]]; N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; N = np.where(N[..., 2:] < 0, -N, N); C = c[t].mean(0); mt, gl = m[t[0]][1], m[t[0]][3]; df = np.clip(N @ L, 0, 1)[..., None]; sp = np.clip(N @ Hv, 0, 1)[..., None] ** 26; en = np.clip(N[..., 1:2] * .5 + .5, 0, 1); o = C * (.22 + .85 * df + .25 * en) + (C * .6 + .4) * sp * (.25 + .9 * mt) + C * en ** 3 * mt * .5; o = o * (1 - gl) + C * gl * 1.5; im[y0:y1 + 1, x0:x1 + 1][on] = np.concatenate([np.clip(o, 0, 1), np.ones(o.shape[:2] + (1,))], -1)[on]
    rgb = np.clip(im[..., :3], 0, 1) ** (1 / 2.0); im8 = Image.fromarray((np.dstack([rgb, im[..., 3]]) * 255).astype(np.uint8), 'RGBA').resize((W, H), Image.LANCZOS); al = im8.split()[3]; glow = Image.new('RGBA', (W, H), (255, 176, 96, 0)); glow.putalpha(al.filter(ImageFilter.GaussianBlur(7)).point(lambda a: int(a * .42))); line = Image.new('RGBA', (W, H), (12, 7, 12, 0)); line.putalpha(al.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.8))); return Image.alpha_composite(Image.alpha_composite(glow, line), im8)


if __name__ == '__main__':
    B = cast.blades(); S = Image.new('RGBA', (W, H * len(ORDER)));
    for i, k in enumerate(ORDER): d = cast.clean(B[k].join()); S.paste(draw(d), (0, i * H))
    S.save(sys.argv[1], quality=88, method=6); print(S.size)
