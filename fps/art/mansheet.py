"""사람 다시 짓기에 쓰는 연장: uv 칸에 삼각형 칠하기, 장비 그림판(높이·색·거칠기·물감), 둥근 주머니 틀"""
import numpy as np; from math import pi, sin, cos, sqrt, ceil; from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
nz = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def raster(uv, F, S, H=None):
    """uv: 점마다 픽셀 자리(x, y). 픽셀마다 (삼각형 번호, 무게 셋). 빈 곳은 -1"""
    H = H or S; T = np.full((H, S), -1, np.int32); B = np.zeros((H, S, 3), np.float32); A = uv[F].astype(np.float64); lo = np.floor(A.min(1)).astype(int); hi = np.ceil(A.max(1)).astype(int); sz = (hi - lo).max(1) + 1; prev = 0
    for c in (6, 10, 16, 28, 48, 90, 180, 400, 900, 2048):
        k = np.nonzero((sz > prev) & (sz <= c))[0]; prev = c; n = max(1, int(3e6 // (c * c)))
        for s in range(0, len(k), n):
            q = k[s:s + n]; a = A[q]; yy, xx = np.mgrid[0:c, 0:c]; px = lo[q, 0][:, None, None] + xx; py = lo[q, 1][:, None, None] + yy; cx, cy = px + .5, py + .5; e = lambda i, j: (a[:, j, 0] - a[:, i, 0])[:, None, None] * (cy - a[:, i, 1][:, None, None]) - (a[:, j, 1] - a[:, i, 1])[:, None, None] * (cx - a[:, i, 0][:, None, None])
            w0, w1, w2 = e(1, 2), e(2, 0), e(0, 1); ar = w0 + w1 + w2; g = np.abs(ar) > 1e-9; ar = np.where(g, ar, 1); w = np.stack([w0, w1, w2], -1) / ar[..., None]; m = g & (w.min(-1) >= -1e-4) & (px >= 0) & (px < S) & (py >= 0) & (py < H); t = np.broadcast_to(q[:, None, None], m.shape); T[py[m], px[m]] = t[m]; B[py[m], px[m]] = w[m]
    return T, B
def grow(T, *A, r=12):
    """빈 칸을 가까운 칸의 값으로 r 픽셀까지 채운다"""
    d, (iy, ix) = distance_transform_edt(T < 0, return_indices=True); return [np.where((d <= r)[(...,) + (None,) * (a.ndim - 2)], a[iy, ix], a) for a in A]
def noise(sh, s, seed, wrap=False): n = gaussian_filter(np.random.RandomState(seed).normal(size=sh), s if np.ndim(s) == 0 else tuple(x / 4 for x in s), mode='wrap' if wrap else 'reflect'); return n / n.std()


class Sheet:
    """장비 그림판. 한 픽셀이 MM 밀리미터. H 높이(mm) A 밝기 배수 R 거칠기(더하기) T 물감(0 제 색, .5 띠 색, 1 검은 플라스틱)"""
    def __init__(s, S=2048, MM=.85): s.M = np.full((S, S), MM, np.float32); s.O = np.ones((S, S), np.float32); s.S, s.MM = S, MM; s.H = np.zeros((S, S), np.float32); s.A = np.ones((S, S), np.float32); s.R = np.zeros((S, S), np.float32); s.T = np.zeros((S, S), np.float32); s.S = S
    def rect(s, w, h, at, pad=5, sc=1.): k = 1000 / s.MM / sc; p = Pad(s, at[0], at[1], int(ceil(w * k)) + 2 * pad, int(ceil(h * k)) + 2 * pad, pad, s.MM * sc); s.M[p.sl] = s.MM * sc; return p
class Pad:
    """그림판의 한 칸. 가운데가 원점인 미터 좌표(x 오른쪽, y 위)로 그린다"""
    def __init__(p, s, x, y, W, H, pad, mm=None): p.mm = mm or s.MM; p.s, p.x, p.y, p.W, p.H_ = s, x, y, W, H; p.sl = (slice(y, y + H), slice(x, x + W)); m = p.mm / 1000; p.X = (np.arange(W) + .5 - W / 2) * m; p.Y = (H / 2 - np.arange(H) - .5) * m; p.X, p.Y = np.meshgrid(p.X, p.Y); p.H, p.A, p.R, p.T, p.O = (a[p.sl] for a in (s.H, s.A, s.R, s.T, s.O)); p.seed = x * 7 + y * 13 + 1; p.n = 0
    def uv(p, u, v): m = p.mm / 1000; return np.stack([(p.x + p.W / 2 + np.asarray(u) / m) / p.s.S, (p.y + p.H_ / 2 - np.asarray(v) / m) / p.s.S], -1)
    def nz(p, mm): p.n += 1; return noise(p.X.shape, mm / p.mm, p.seed + p.n)
    # ── 모양: 모두 0~1 의 마스크. 좌표는 미터
    def box(p, x0, x1, y0, y1, r=.0, e=.0006): cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2; dx, dy = np.abs(p.X - cx) - hx + r, np.abs(p.Y - cy) - hy + r; d = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r; p.d = d; return ss(e, -e, d)
    def line(p, pts, w): d = p.dist(pts); return ss(w / 2 + .0005, w / 2 - .0005, d)
    def dist(p, pts):
        d = np.full(p.X.shape, 9.); L = 0; p.t = np.zeros(p.X.shape)
        for a, b in zip(pts[:-1], pts[1:]):
            a, b = np.array(a, float), np.array(b, float); u = b - a; n = np.hypot(*u); t = np.clip(((p.X - a[0]) * u[0] + (p.Y - a[1]) * u[1]) / (n * n + 1e-12), 0, 1); q = np.hypot(p.X - a[0] - t * u[0], p.Y - a[1] - t * u[1]); m = q < d; d = np.where(m, q, d); p.t = np.where(m, L + t * n, p.t); L += n
        return d
    def stitch(p, pts, k=1., col=1.25, step=.0034):
        """박음질: 눌린 홈 위에 실 땀"""
        d = p.dist(pts); g = np.exp(-(d / .0016) ** 2); th = np.exp(-(d / .0008) ** 2) * (np.sin(p.t / step * 2 * pi) > -.35); p.H -= g * .35 * k; p.H += th * .28 * k; p.A *= 1 + (col - 1) * th - .10 * g * (1 - th)
    def frame(p, x0, x1, y0, y1, r=.004, **k):
        q = []; 
        for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)): q += [(cx + r * cos((a0 + a) * pi / 180), cy + r * sin((a0 + a) * pi / 180)) for a in (0, 30, 60, 90)]
        p.stitch(q + q[:1], **k)
    def raise_(p, m, h, edge=0., tint=None, a=1., rough=0.):
        """마스크 m 자리를 h mm 돋운다. 둘레에는 그늘"""
        p.H += m * h; sh = gaussian_filter(m.astype(float), abs(h) * .9 / p.mm + .6); p.A *= 1 - .55 * np.clip(sh * 2 * (1 - m), 0, 1) * min(1, abs(h) / 1.6 + .25) * (h > 0); p.A *= 1 + (a - 1) * m; p.R += rough * m
        if tint is not None: p.T[...] = p.T * (1 - m) + tint * m
        return m
    def web(p, x0, x1, y0, y1, h=1.4, tint=.5, a=1.06, bars=None, vert=False):
        """나일론 띠. bars 는 박아 누른 자리들"""
        m = p.box(x0, x1, y0, y1); X, Y = (p.X, p.Y) if not vert else (p.Y, p.X); lo, hi = (y0, y1) if not vert else (x0, x1); c, w = (lo + hi) / 2, (hi - lo) / 2; e = np.abs(Y - c) / w; B = np.zeros(p.X.shape)
        for b in (bars or []): B = np.maximum(B, np.exp(-((X - b) / .0030) ** 2))
        p.raise_(m, h * 1., tint=tint, a=a); p.H += m * (.8 * h * .5 * (1 - B) - .9 * h * B * .6) + m * .10 * np.sin(Y / .0016 * 2 * pi) + m * .25 * np.exp(-((e - .86) / .07) ** 2); p.A *= 1 - m * .30 * B; p.A *= 1 + m * (.10 * np.sin(X / .0021 * 2 * pi) * np.sin(Y / .0021 * 2 * pi))
        for b in (bars or []): p.A *= 1 + m * .45 * np.exp(-((X - b) / .0009) ** 2) * (np.sin(Y / .0024 * 2 * pi) > -.2)
        return m
    def cloth(p, k=1., crease=1.):
        """장비 겉감: 굵은 나일론 올, 넓은 우그러짐, 잔금"""
        m = p.mm; q = p.nz(28); w = np.abs(p.nz(20)) ** .8; w2 = np.abs(p.nz(9)) ** .8; h = (q * .9 - (w * 1.5 + w2 * .45) * crease) * k; p.H += h; p.A *= 1 + .05 * p.nz(1.2) + .07 * p.nz(16) + .10 * np.clip(gaussian_filter(h, 1.) - gaussian_filter(h, 9), -1, 1)
    def bind(p, x0, x1, y0, y1, r, w=.009, h=1.3, tint=.5):
        """가장자리를 감싼 띠"""
        p.box(x0, x1, y0, y1, r); d = p.d; m = ss(-w - .0005, -w + .0005, d) * ss(.003, .001, d); p.raise_(m, h, tint=tint, a=.97); p.H += m * .10 * np.sin((p.X + p.Y) / .0018 * 2 * pi); g = np.exp(-((d + w - .0018) / .0011) ** 2); p.A *= 1 - .25 * g
    def velcro(p, x0, x1, y0, y1, r=.003, a=.86):
        m = p.box(x0, x1, y0, y1, r); p.raise_(m, .8, a=a, rough=.06); f = p.nz(.9); p.H += m * f * .13; p.A *= 1 + m * f * .12; p.frame(x0 + .002, x1 - .002, y0 + .002, y1 - .002, r, col=1.15)
    def plastic(p, m, h=2.5, a=1.): p.raise_(m, h, tint=1., a=a, rough=-.35)
    def buckle(p, x, y, w=.030, h=.040, vert=True):
        """끼움 쇠: 가운데 몸통과 두 갈래"""
        if not vert: p.X, p.Y, x, y = p.Y, p.X, y, x
        m = p.box(x - w / 2, x + w / 2, y - h / 2, y + h / 2, .004); p.plastic(m, 3.2); p.H -= 1.6 * (p.box(x - w * .5, x - w * .34, y - h * .10, y + h * .30) + p.box(x + w * .34, x + w * .5, y - h * .10, y + h * .30)); p.H += .9 * p.box(x - w * .20, x + w * .20, y - h * .02, y + h * .36, .003); p.H -= 1.2 * p.box(x - w * .42, x + w * .42, y - h * .38, y - h * .28); p.A *= 1 - .45 * p.box(x - w * .42, x + w * .42, y - h * .38, y - h * .28)
        if not vert: p.X, p.Y = p.Y, p.X
    def tri(p, x, y, w=.030, h=.022): m = p.box(x - w / 2, x + w / 2, y - h / 2, y + h / 2, .003); p.plastic(m, 2.4); g = p.box(x - w * .38, x + w * .38, y - h * .30, y - h * .10) + p.box(x - w * .38, x + w * .38, y + h * .10, y + h * .30); p.H -= g * 1.8; p.A *= 1 - .5 * g
    def zip(p, pts, w=.007):
        d = p.dist(pts); t = p.t; tape = ss(w + .0005, w - .0005, d); p.raise_(tape, .5, tint=.5, a=.8); g = np.exp(-(d / .0022) ** 2); p.H += g * (1.0 + .5 * np.sign(np.sin(t / .0022 * 2 * pi))); p.A *= 1 - .45 * g * (np.sin(t / .0022 * 2 * pi) > 0); p.R -= .2 * g
    def dome(p, x, y, r, h=2., tint=1.): d = np.hypot(p.X - x, p.Y - y) / r; m = ss(1.05, .95, d); p.raise_(m, .4, tint=tint, rough=-.3); p.H += h * np.sqrt(np.clip(1 - d * d, 0, 1))


def pillow(w, h, d, rc=.008, re=.006, nx=4, ny=5, puff=0., top=1., bot=1., walls=1, skew=0.):
    """둥근 모서리 상자(뒤는 없음). 돌려주는 것: V(가운데 원점, z=0 이 붙는 면), F, UV(미터, 펼친 길이), 전체 펼친 크기"""
    re = min(re, d * .98); arc = re * pi / 2; wl = d - re
    def ax(L, n): f = L / 2 - re; q = list(np.linspace(0, f, max(1, n // 2) + 1)[1:]) if n > 1 else [f]; q += [f + arc * .5, f + arc]; q += [f + arc + wl * (i + 1) / walls for i in range(walls)]; return np.array([-x for x in q[::-1]] + ([0.] if n % 2 == 0 else []) + q) if n > 1 else np.array([-x for x in q[::-1]] + q)
    A, B = ax(w, nx), ax(h, ny); U, V_ = np.meshgrid(A, B)
    def pos(a, L): f = L / 2 - re; s = np.sign(a); a = np.abs(a); ph = np.clip((a - f) / re, 0, pi / 2); return s * (np.minimum(a, f) + re * np.sin(ph)), re * (1 - np.cos(ph)) + np.maximum(0, a - f - arc)
    x, dx = pos(U, w); y, dy = pos(V_, h); dr = np.maximum(dx, dy); both = np.sqrt(np.minimum(dx, dy) * np.maximum(dx, dy)); qx, qy = np.clip(x, -(w / 2 - rc), w / 2 - rc), np.clip(y, -(h / 2 - rc), h / 2 - rc); vx, vy = x - qx, y - qy; m = np.maximum(np.abs(vx), np.abs(vy)); l = np.hypot(vx, vy); k = np.where(l > 1e-9, m / np.maximum(l, 1e-9), 1); x, y = qx + vx * k, qy + vy * k
    z = d - dr + puff * np.clip(1 - (2 * x / w) ** 2, 0, 1) * np.clip(1 - (2 * y / h) ** 2, 0, 1); t = y / h + .5; x = x * (bot + (top - bot) * t) + skew * y; n = len(A); F = np.array([(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(B) - 1) for i in range(n - 1)]); return np.stack([x, y, z], -1).reshape(-1, 3), F, np.stack([U, V_], -1).reshape(-1, 2), (2 * A[-1], 2 * B[-1])
def bend(V, R, axis=0):
    """원통에 감는다: x(또는 y) 방향으로 반지름 R"""
    V = V.copy(); a = V[:, axis] / R; r = R + V[:, 2]; V[:, axis] = np.sin(a) * r; V[:, 2] = np.cos(a) * r - R; return V
class TF(np.ndarray): pass                                                                             # 관의 면: 방향이 정해져 있어 뒤집지 않는다
def tubeuv(P, r, seg=8, flat=1., up=(0, 1, .13), cap=True):
    """관. UV: (둘레, 길이) 미터"""
    P = np.array(P, float); n = len(P); r = np.broadcast_to(r, (n,)); V = []; U = []; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); a0 = None
    for i, p in enumerate(P):
        d = nz(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); a = nz(np.cross(d, up)) if a0 is None else nz(a0 - d * (a0 @ d)); a0 = a; b = np.cross(a, d)
        for j in range(seg + 1): t = 2 * pi * j / seg; V.append(p + (a * cos(t) + b * sin(t) * flat) * r[i]); U.append(((j / seg - .5) * 2 * pi * r.max(), L[i] - L[-1] / 2))
    F = [(i * (seg + 1) + j, (i + 1) * (seg + 1) + j, (i + 1) * (seg + 1) + j + 1, i * (seg + 1) + j + 1) for i in range(n - 1) for j in range(seg)]; return np.array(V), np.array(F).view(TF), np.array(U), (2 * pi * r.max(), L[-1])
def strip(P, N, w, th=.0025, nw=2, wd=None):
    """납작한 끈: 길 P(점들), 바깥 방향 N, 너비 w. 겉면과 옆면만. UV 미터(가로, 길이)"""
    P, N = np.array(P, float), np.array(N, float); n = len(P); V = []; U = []; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); cols = [(-1, 0), (-1, 1)] + [(-1 + 2 * k / nw, 1) for k in range(1, nw)] + [(1, 1), (1, 0)]
    for i in range(n):
        d = nz(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); o = nz(N[i] - d * (N[i] @ d)); s = nz(np.cross(o, d)) if wd is None else nz(np.asarray(wd, float) - o * (np.asarray(wd, float) @ o))
        for c, (x, z) in enumerate(cols): V.append(P[i] + s * x * w / 2 + o * th * z); U.append((x * (w / 2) + (0 if 0 < c < len(cols) - 1 else np.sign(x) * th), L[i] - L[-1] / 2))
    m = len(cols); F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]; return np.array(V), np.array(F), np.array(U), (w + 2 * th, L[-1])
