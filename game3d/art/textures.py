"""이어 붙여도 티 나지 않는 질감 12종. 한 줄에 [밝기 | 가로 기울기 | 세로 기울기 | 거칠기]"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates
from scipy.spatial import cKDTree
S = 512; Y, X = np.mgrid[0:S, 0:S] / S
rs = np.random.RandomState(7); blur = lambda a, s: gf(a, s, mode='wrap')


def fbm(f0=4, octs=6, gain=0.5, seed=0, stretch=(1, 1)):
    r = np.random.RandomState(seed); out = np.zeros((S, S)); a = 1; t = 0
    for o in range(octs):
        fy, fx = max(1, int(f0 * stretch[0] * 2 ** o)), max(1, int(f0 * stretch[1] * 2 ** o))
        if max(fy, fx) > S / 2: break
        g = r.rand(fy, fx); out += a * map_coordinates(g, [Y * fy, X * fx], order=3, mode='grid-wrap'); t += a; a *= gain
    out /= t; return (out - out.mean()) / out.std()


def cells(pts, k=2):
    P = np.concatenate([pts + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); d, i = cKDTree(P).query(np.stack([Y, X], -1).reshape(-1, 2), k=k); return d.reshape(S, S, k), (i % len(pts)).reshape(S, S, k)


def warp(a, n1, n2, k): return map_coordinates(a, [(Y + n1 * k) * S, (X + n2 * k) * S], order=1, mode='grid-wrap')


def bricks(rows, cols, gap, seed, jitter=0.25, offset=0.5):
    """줄마다 벽돌 너비가 다른 돌벽: (가장자리까지 거리, 벽돌 번호)"""
    r = np.random.RandomState(seed); E = np.zeros((S, S)); I = np.zeros((S, S), int); hs = 1 + (r.rand(rows) - 0.5) * 0.35; hs = np.cumsum(np.concatenate([[0], hs / hs.sum()])); n = 0
    for q in range(rows):
        y0, y1 = hs[q], hs[q + 1]; m = (Y >= y0) & (Y < y1); w = 1 + (r.rand(cols) - 0.5) * 2 * jitter; w = np.concatenate([[0], np.cumsum(w / w.sum())]); x = (X + (q % 2) * offset / cols + r.rand() * 0.1) % 1
        for c in range(cols): a, b = w[c], w[c + 1]; k = m & (x >= a) & (x < b); E[k] = np.minimum(np.minimum(x[k] - a, b - x[k]), np.minimum(Y[k] - y0, y1 - Y[k])); I[k] = n; n += 1
    return E / gap, I


def finish(h, lum, rough, bumpy, ao=0.5):
    """높이 → 기울기, 오목한 곳은 어둡게"""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * S / 2 * bumpy; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * S / 2 * bumpy; k = np.sqrt(1 + gx * gx + gy * gy); cav = np.clip((blur(h, 10) - h) / (h.std() + 1e-9), -1, 2); lum = lum * (1 - ao * 0.3 * np.clip(cav, 0, 2)) * (1 + 0.06 * np.clip(-cav, 0, 1))
    lum = lum / lum.mean() * 0.34; return np.sqrt(np.clip(lum, 0.01, 1)), -gx / k * 0.5 + 0.5, -gy / k * 0.5 + 0.5, np.clip(rough, 0, 1)


def make():
    T = []; n = [fbm(4, 7, 0.55, i) for i in range(12)]; fine = fbm(32, 4, 0.6, 50)
    T.append(finish(fine * 0.0006 + n[0] * 0.0008, 1 + n[0] * 0.05 + fine * 0.04, 0.5 + fine * 0.05, 1))                                    # 0 민무늬
    r = np.random.RandomState(3); g = np.array([[(i + 0.5 + (r.rand() - 0.5) * 0.55) / 9, (j + 0.5 + (i % 2) * 0.5 + (r.rand() - 0.5) * 0.55) / 9] for i in range(9) for j in range(9)]) % 1
    d, i = cells(g); e = d[..., 1] - d[..., 0]; e = np.clip(e / 0.034, 0, 1); dome = (1 - (1 - e) ** 2.4); tone = r.rand(81)[i[..., 0]]; tilt = (r.rand(81)[i[..., 0]] - 0.5) * 0.006; h = dome * 0.021 + tilt * dome + n[1] * 0.0011 * dome + fine * 0.0005; T.append(finish(h, (0.55 + 0.75 * tone + n[1] * 0.06 + fine * 0.05) * (0.4 + 0.6 * e), 0.62 - 0.22 * e + 0.05 * n[2] + 0.12 * tone, 2.1, 0.8))   # 1 자갈 포장
    e, i = bricks(5, 4, 0.011, 5); e = np.clip(e + n[3] * 0.10, 0, 1); r = np.random.RandomState(8); tone = r.rand(40)[i]; chip = np.clip(fbm(7, 5, 0.6, 61) - 1.35, 0, 1); h = np.minimum(e, 1) ** 0.6 * 0.016 + n[4] * 0.0016 + fine * 0.0007 - chip * 0.008 + (r.rand(40)[i] - 0.5) * 0.006; T.append(finish(h, (0.72 + 0.42 * tone + n[5] * 0.09 + fine * 0.05) * (0.5 + 0.5 * e) * (1 - chip * 0.2), 0.58 + n[5] * 0.05, 2.0, 0.8))   # 2 성벽 돌
    w = 6; c = (X * w).astype(int); u = X * w - c; ed = np.clip(np.minimum(u, 1 - u) / 0.045, 0, 1); gr = fbm(3, 6, 0.62, 70, (0.35, 9)); gr2 = np.sin((X * 90 + fbm(3, 3, 0.5, 71, (0.5, 1)) * 1.1) * 2 * np.pi * 0.35); r = np.random.RandomState(9); tone = r.rand(w)[c]; h = ed ** 0.5 * 0.010 + gr * 0.0011 + gr2 * 0.0005 + (r.rand(w)[c] - 0.5) * 0.004; T.append(finish(h, (0.7 + 0.5 * tone + gr * 0.13 + gr2 * 0.05) * (0.45 + 0.55 * ed), 0.62 - gr * 0.05, 2.0, 0.5))   # 3 널빤지
    a = fbm(3, 8, 0.56, 80); rid = 1 - np.abs(fbm(3, 7, 0.55, 81)); rid = (rid - rid.mean()) / rid.std(); h = a * 0.010 + rid * 0.006; T.append(finish(h, 1 + a * 0.22 + rid * 0.10 + fine * 0.05, 0.62 + a * 0.05, 1.6, 0.6))   # 4 거친 바위 (불꽃·연기 무늬로도 쓴다)
    r = np.random.RandomState(12); sc = np.zeros((S, S))
    for _ in range(170):
        x, y, th, L = r.rand(), r.rand(), r.rand() * np.pi, r.rand() * 0.22 + 0.03; k = np.arange(int(L * S)); sc[((y * S + k * np.sin(th)).astype(int)) % S, ((x * S + k * np.cos(th)).astype(int)) % S] = r.rand()
    sc = blur(sc, 0.7); dent = blur((r.rand(S, S) > 0.9991).astype(float), 6); dent /= dent.max(); T.append(finish(n[6] * 0.0009 - sc * 0.0016 - dent * 0.004, 1 + n[6] * 0.07 + sc * 0.7 - np.clip(n[7] - 0.9, 0, 1) * 0.28, 0.46 + n[7] * 0.10 + sc * 0.3 + np.clip(n[7] - 0.9, 0, 1) * 0.3, 1.8, 0.3))   # 5 쇠
    q = 48; wv = np.maximum(np.sin(X * 2 * np.pi * q) * (((Y * q).astype(int) % 2) * 2 - 1), np.sin(Y * 2 * np.pi * q) * (((X * q).astype(int) % 2) * 2 - 1)); T.append(finish(wv * 0.0009 + n[8] * 0.0016 + fbm(2, 3, 0.5, 90) * 0.004, 1 + wv * 0.09 + n[8] * 0.08, 0.72 + n[8] * 0.03, 1.4, 0.3))   # 6 천
    d, i = cells(np.random.RandomState(14).rand(1500, 2)); e = np.clip((d[..., 1] - d[..., 0]) / 0.008, 0, 1); T.append(finish(e * 0.0016 + n[9] * 0.0022, 1 + n[9] * 0.13 + (e - 0.5) * 0.16 + np.clip(fbm(6, 4, 0.6, 91) - 1, 0, 1) * 0.22, 0.52 + n[9] * 0.07 - e * 0.05, 1.7, 0.4))   # 7 가죽
    q = 20; h = np.zeros((S, S)) - 0.004
    for row in range(2):
        for col in range(1):
            u = (X * q + row * 0.5) % 1 - 0.5; v = (Y * q * 1.0 + row * 0.5) % 1 - 0.5; rr = np.hypot(u, v * 0.86); ring = np.sqrt(np.clip(1 - ((rr - 0.36) / 0.125) ** 2, 0, 1)); h = np.maximum(h, ring * 0.0042 + (u * (1 if row else -1)) * 0.003 * (ring > 0) - (ring <= 0) * 1)
    h = np.maximum(h, -0.004); T.append(finish(h, 0.25 + 0.9 * (h > -0.0039) + n[6] * 0.05, 0.42 + 0.3 * (h <= -0.0039), 2.2, 0.9))   # 8 사슬 갑옷
    d, i = cells(np.random.RandomState(16).rand(420, 2)); pb = np.clip(1 - d[..., 0] / (0.006 + 0.012 * np.random.RandomState(17).rand(420)[i[..., 0]]), 0, 1) ** 0.5; T.append(finish(n[10] * 0.005 + pb * 0.006 + fine * 0.001, 1 + n[10] * 0.2 + pb * 0.35 + fine * 0.07, 0.68 - pb * 0.12 - np.clip(-n[10] - 0.6, 0, 1) * 0.35, 1.9, 0.6))   # 9 흙
    rows, cols = 8, 6; ry = (Y * rows) % 1; rw = (Y * rows).astype(int); rx = (X * cols + (rw % 2) * 0.5) % 1; k = (rw * 7 + ((X * cols + (rw % 2) * 0.5).astype(int) % cols) * 13) % 48; r = np.random.RandomState(19); ed = np.clip(np.minimum(rx, 1 - rx) / 0.05, 0, 1); T.append(finish(ry * 0.013 * ed + n[11] * 0.0012 + r.rand(48)[k] * 0.003, (0.7 + 0.5 * r.rand(48)[k] + n[11] * 0.08) * (0.5 + 0.5 * ed) * (0.55 + 0.45 * np.clip(ry / 0.12, 0, 1)), 0.55 + n[11] * 0.05, 1.8, 0.4))   # 10 지붕
    s1 = fbm(2, 6, 0.75, 95, (0.5, 14)); s2 = fbm(3, 4, 0.6, 96, (0.4, 5)); T.append(finish(s1 * 0.0016 + s2 * 0.0022, 1 + s1 * 0.17 + s2 * 0.14, 0.45 + s1 * 0.05, 2.0, 0.5))   # 11 머리카락
    return T


if __name__ == '__main__':
    T = make(); im = np.vstack([np.hstack(t) for t in T]); Image.fromarray((im * 255).round().clip(0, 255).astype(np.uint8)).convert('RGB').save(sys.argv[1], quality=84, method=6)
    if len(sys.argv) > 2: Image.fromarray((np.vstack([np.hstack([t[0] for t in T[i:i + 4]]) for i in (0, 4, 8)]) * 255).astype(np.uint8)).resize((1024, 768)).save(sys.argv[2])
