"""산업단지와 폐창고에 채워 넣는 것들. stage.py 의 네모 도구로 짓는다. 그림은 yardsigns.py 의 세 장에서 오려 쓴다"""
import numpy as np; from math import sin, cos, pi, radians, hypot; import stage as S; from stage import quad, box, beam, hbeam, tube, put; from yardsigns import R as CUT, uv
asp = lambda a, n: CUT[a][n][3] / CUT[a][n][2]                                                      # 세로 / 가로


def place(i0, x, y, r=0, z=0.):
    """i0 번째 뒤에 만든 면을 돌려 옮긴다"""
    c, s = cos(radians(r)), sin(radians(r))
    for i in range(i0, len(S.Q)): m, P, d, u = S.Q[i]; S.Q[i] = (m, [np.array([p[0] * c - p[1] * s + x, p[0] * s + p[1] * c + y, p[2] + z]) for p in P], d, u)


def disc(m, p, d, r, N=12, den=.3):
    """관 끝을 막는 동그라미. d 는 바라보는 쪽"""
    p, d = np.array(p, float), np.array(d, float); d /= np.linalg.norm(d); u = np.cross(d, (0, 0, 1)); u = u / np.linalg.norm(u) if np.linalg.norm(u) > 1e-6 else np.array([1., 0, 0]); v = np.cross(d, u); c = [p + r * (cos(2 * pi * i / N) * u + sin(2 * pi * i / N) * v) for i in range(N)]
    for i in range(0, N - 2, 2): quad(m, c[0], c[i + 1], c[i + 2], c[min(i + 3, N - 1)] if i + 3 < N else c[i + 2], den=den)


# ───────── 그림 붙이기 ─────────
def sign(n, x, y, z, face, w, off=.02, board=None, m='ysign', den=.55, h=None):
    """벽의 (x, y), 높이 z(가운데)에 붙이는 표지. face: 바라보는 쪽(도). board 가 있으면 뒤에 두께 있는 판을 댄다"""
    a = radians(face); nx, ny = cos(a), sin(a); dx, dy = -ny, nx; h = h or w * asp(m, n); t = off + (.03 if board else 0); f = lambda s, k: (x + dx * s * w / 2 + nx * t, y + dy * s * w / 2 + ny * t, z + k * h / 2); quad(m, f(-1, -1), f(1, -1), f(1, 1), f(-1, 1), den=den, uv=uv(m, n))
    if board:
        g = lambda s, k, o: (x + dx * s * (w / 2 + .03) + nx * o, y + dy * s * (w / 2 + .03) + ny * o, z + k * (h / 2 + .03)); o1, o0 = t - .004, max(.0, off - .02)
        quad(board, g(-1, -1, o1), g(1, -1, o1), g(1, 1, o1), g(-1, 1, o1), den=.3); quad(board, g(1, -1, o0), g(-1, -1, o0), g(-1, 1, o0), g(1, 1, o0), den=.05); quad(board, g(-1, 1, o1), g(1, 1, o1), g(1, 1, o0), g(-1, 1, o0), den=.2); quad(board, g(1, -1, o1), g(-1, -1, o1), g(-1, -1, o0), g(1, -1, o0), den=.2); quad(board, g(1, -1, o1), g(1, -1, o0), g(1, 1, o0), g(1, 1, o1), den=.2); quad(board, g(-1, -1, o0), g(-1, -1, o1), g(-1, 1, o1), g(-1, 1, o0), den=.2)
def stain(n, x, y, r, w, h=None, z=.007, den=.14):
    """바닥의 얼룩이나 글자"""
    h = h or w * asp('ydec', n); c, s = cos(radians(r)), sin(radians(r)); f = lambda a, b: (x + a * w / 2 * c - b * h / 2 * s, y + a * w / 2 * s + b * h / 2 * c, z); quad('ydec', f(-1, -1), f(1, -1), f(1, 1), f(-1, 1), den=den, uv=uv('ydec', n))
def streak(n, x, y, z, face, w, h=None, off=.012, den=.2): sign(n, x, y, z, face, w, off, None, 'ydec', den, h)


# ───────── 풀과 나무 ─────────
def card(n, x, y, r, w, h=None, z=0., den=.25, sub=None, lean=0.):
    """세로로 선 그림 한 장. r 은 그림이 펼쳐진 방향(도)"""
    h = h or w * asp('yfol', n); c, s = cos(radians(r)) * w / 2, sin(radians(r)) * w / 2; lx, ly = -sin(radians(r)) * lean, cos(radians(r)) * lean; quad('yfol', (x - c, y - s, z), (x + c, y + s, z), (x + c + lx, y + s + ly, z + h), (x - c + lx, y - s + ly, z + h), den=den, uv=uv('yfol', n, *(sub or ())))
def tuft(q, x, y, s=1., n=None, z=0.):
    """풀 한 포기: 두 장을 엇갈려 세운다"""
    n = n or f'k{q.randint(1, 9)}'; a = q.uniform(0, 180); w = s * q.uniform(.30, .55); [card(n, x, y, a + k * q.uniform(70, 110), w, w * q.uniform(.75, 1.05), z=z - .01, den=.3, lean=q.uniform(-.05, .05)) for k in range(2)]
def weeds(q, p0, p1, side, h=(.16, .34), fill=.75, off=(.05, .16)):
    """벽 밑을 따라 난 풀 띠. side: p0→p1 의 왼쪽(1)인지 오른쪽(-1)인지. fill 만큼만 군데군데 채운다"""
    p0, p1 = np.array(p0, float), np.array(p1, float); L = np.linalg.norm(p1 - p0); d = (p1 - p0) / L; o = np.array([-d[1], d[0]]) * side; t = q.uniform(0, 1.)
    while t < L - .5:
        w = min(q.uniform(1.1, 2.6), L - t)
        if q.rand() < fill: g = 'g1' if q.rand() < .6 else 'g2'; hh = q.uniform(*h); u0 = q.uniform(0, .45); du = min(.55, w * .32); a = p0 + d * t + o * q.uniform(*off); b = p0 + d * (t + w) + o * q.uniform(*off); A = uv('yfol', g, u0, u0 + du); quad('yfol', (*a, -.01), (*b, -.01), (*(b + o * .03), hh), (*(a + o * .03), hh), den=.3, uv=A); q.rand() < .4 and tuft(q, *(a + d * w * q.rand() + o * q.uniform(.05, .3)), .8)
        t += w * q.uniform(.7, 1.15)
def tree(n, x, y, h, r, z=0.): card(n, x, y, r, h / asp('yfol', n), h, z, den=.05); card(n, x, y, r + 80, h / asp('yfol', n), h, z, den=.05)
def planter(q, x0, x1, y0, y1, h=.42, hedge='hedge2', top=.55):
    """화단: 콘크리트 턱, 흙, 떨기나무"""
    t = .14; [box('block', *b, 0, h, .6, 'b') for b in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1), (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t))]; quad('roof', (x0 + t, y0 + t, h - .07), (x1 - t, y0 + t, h - .07), (x1 - t, y1 - t, h - .07), (x0 + t, y1 - t, h - .07), den=.4); lx = x1 - x0 >= y1 - y0; n = max(1, int((y1 - y0 if lx else x1 - x0) / .45))
    for k in range(n):
        o = (k + .5) / n; L = (x1 - x0 if lx else y1 - y0) - .3; m = max(1, int(round(L / 2.2)))
        for i in range(m): w = L / m; c = -L / 2 + (i + .5) * w; u0 = q.uniform(0, .3); cx, cy = ((x0 + x1) / 2 + c, y0 + (y1 - y0) * o) if lx else (x0 + (x1 - x0) * o, (y0 + y1) / 2 + c); card(hedge if q.rand() < .7 else 'hedge', cx, cy, 0 if lx else 90, w * 1.06, top * q.uniform(.8, 1.1), h - .09, .3, (u0, u0 + .7), q.uniform(-.06, .06))
    for i in range(int((x1 - x0) * (y1 - y0) * 1.3)): tuft(q, q.uniform(x0 + .3, x1 - .3), q.uniform(y0 + .25, y1 - .25), .9, z=h - .07)


# ───────── 담과 하늘의 선 ─────────
def razor(p0, p1, z, q):
    """담 위의 철조망: 기운 쇠막대 사이에 둥글게 만 가시줄"""
    p0, p1 = np.array(p0, float), np.array(p1, float); L = np.linalg.norm(p1 - p0); d = (p1 - p0) / L; n = max(1, int(round(L / 3.2)))
    for i in range(n + 1): a = p0 + d * L * i / n; beam('steel', (*a, z - .02), (*a, z + .52), .035, .035, .2, up=(d[1], -d[0], 0))
    for i in range(n): a, b = p0 + d * L * i / n, p0 + d * L * (i + 1) / n; quad('yfol', (*a, z + .02), (*b, z + .02), (*b, z + .46), (*a, z + .46), den=.12, uv=uv('yfol', 'barb'))
def wire(a, b, sag, r=.011, n=9, m='pipe'):
    """늘어진 전선"""
    a, b = np.array(a, float), np.array(b, float); tube(m, [a + (b - a) * t - np.array([0, 0, sag * 4 * t * (1 - t)]) for t in np.linspace(0, 1, n)], r, 3, .06)
def pole(x, y, h=8.4, r=0, trans=False):
    """콘크리트 전봇대. 돌려주는 것: 전선이 걸리는 세 자리"""
    N = 10; tube('block', [(x, y, 0), (x, y, h * .5)], .165, N, .2); tube('block', [(x, y, h * .5), (x, y, h)], .13, N, .12); c, s = cos(radians(r)), sin(radians(r)); T = []
    for z, w in ((h - .35, .95), (h - 1.2, .7)): beam('steel', (x - c * w, y - s * w, z), (x + c * w, y + s * w, z), .09, .09, .2)
    for k in (-.85, .1, .85): a = (x + c * k, y + s * k); tube('white', [(*a, h - .30), (*a, h - .10)], .045, 7, .2); T.append((*a, h - .10))
    if trans: [(tube('shutter', [(x + c * k, y + s * k, h - 2.7), (x + c * k, y + s * k, h - 1.75)], .24, 12, .25), disc('shutter', (x + c * k, y + s * k, h - 2.7), (0, 0, -1), .24), quad('shutter', *[(x + c * k + a * .17, y + s * k + b * .17, h - 1.75) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], den=.2)) for k in (-.42, .42)]; beam('steel', (x - c * .8, y - s * .8, h - 2.75), (x + c * .8, y + s * .8, h - 2.75), .10, .08, .2)
    return T
def lattice(x, y, h, w0, w1, r=0, n='lat', arms=(), den=.03):
    """송전탑, 크레인 기둥: 네 면에 철망 그림을 붙인다"""
    q = [(cos(radians(r + 45 + 90 * k)) * .7071, sin(radians(r + 45 + 90 * k)) * .7071) for k in range(4)]; m = max(1, int(round(h / ((w0 + w1) * 2.2)))); u = uv('yfol', n)
    for i in range(m):
        z0, z1 = h * i / m, h * (i + 1) / m; a, b = w0 + (w1 - w0) * i / m, w0 + (w1 - w0) * (i + 1) / m
        for k in range(4): p, g = q[k], q[(k + 1) % 4]; S.Q.append(('yfol', [np.array(v, float) for v in ((x + p[0] * a, y + p[1] * a, z0), (x + p[0] * b, y + p[1] * b, z1), (x + g[0] * b, y + g[1] * b, z1), (x + g[0] * a, y + g[1] * a, z0))], den, u))
    for z, l, hh in arms:
        c, s = cos(radians(r)), sin(radians(r))
        for e in (-1, 1): quad('yfol', (x, y, z), (x + c * l * e, y + s * l * e, z + hh * .3), (x + c * l * e, y + s * l * e, z + hh * .4), (x, y, z + hh), den=den, uv=uv('yfol', n, 0, .5))


# ───────── 마당에 놓는 큰 것 ─────────
def ringpipe(x0, x1, y, z, ro, ri, m='block', N=26, den=.6):
    """속이 빈 관 하나 (x 방향)"""
    A = [2 * pi * i / N for i in range(N)]; p = lambda a, r, x: (x, y + r * cos(a), z + r * sin(a))
    for i in range(N): a, b = A[i], A[(i + 1) % N]; quad(m, p(a, ro, x1), p(a, ro, x0), p(b, ro, x0), p(b, ro, x1), den=den); quad(m, p(a, ri, x0), p(a, ri, x1), p(b, ri, x1), p(b, ri, x0), den=den * .6); quad(m, p(a, ro, x0), p(a, ri, x0), p(b, ri, x0), p(b, ro, x0), den=den * .5); quad(m, p(a, ri, x1), p(a, ro, x1), p(b, ro, x1), p(b, ri, x1), den=den * .5)
def culverts(x, y, r, n=2, l=2.4, ro=.60, top=True):
    """흄관 더미: 아래 n 개, 위에 n-1 개. 굴림 방지 나무를 괸다"""
    i0 = len(S.Q); w = ro * 2 + .02; [ringpipe(-l / 2, l / 2, (i - (n - 1) / 2) * w, ro, ro, ro - .10) for i in range(n)]
    if top: [ringpipe(-l / 2, l / 2, (i - (n - 2) / 2) * w, ro + w * .866, ro, ro - .10) for i in range(n - 1)]
    for e in (-1, 1): [box('wood', e * l * .3 - .06, e * l * .3 + .06, *sorted((k * (n / 2 * w + .0), k * (n / 2 * w - .20))), 0, .12, .4) for k in (-1, 1)]
    place(i0, x, y, r)
def beams(x, y, r, n=5, rows=2, l=6., s=.24):
    """H형강 더미. 나무 받침 위에 층층이"""
    i0 = len(S.Q); z = .10
    for j in range(rows):
        [box('wood', e * l * .34 - .05, e * l * .34 + .05, -n * (s + .03) / 2, n * (s + .03) / 2, z - .10, z, .4) for e in (-1, 0, 1)]
        for i in range(n - (j % 2)):
            yy = (i - (n - 1 - (j % 2)) / 2) * (s + .03); X0, X1 = -l / 2 + .1 * ((i * 7 + j * 3) % 3), l / 2; M_ = 'steel' if (i + j) % 3 else 'containr'
            for X, e in ((X0, -1), (X1, 1)): [quad(M_, *(g if e > 0 else g[::-1]), den=.3) for g in ([(X, yy - a, z + b), (X, yy + a, z + b), (X, yy + a, z + c), (X, yy - a, z + c)] for a, b, c in ((s / 2, 0, .016), (s / 2, s - .016, s), (.008, .016, s - .016)))]
            hbeam(M_, (X0, yy, z + s / 2), (X1, yy, z + s / 2), s, s, .016, .45)
        z += s + .10
    place(i0, x, y, r)
def wheel(x, y, z, r, w, N=22):
    """트레일러 바퀴 (y 방향 축)"""
    A = [2 * pi * i / N for i in range(N)]; p = lambda a, q, yy: (x + q * cos(a), yy, z + q * sin(a))
    for i in range(N):
        a, b = A[i], A[(i + 1) % N]; g = w / 2 - .035; quad('dark', p(b, r, y - g), p(a, r, y - g), p(a, r, y + g), p(b, r, y + g), den=.35)
        for e in (-1, 1): Y = y + e * w / 2; s = r - .035; f = [p(a, r, y + e * g), p(b, r, y + e * g), p(b, s, Y), p(a, s, Y)]; quad('dark', *(f if e < 0 else f[::-1]), den=.3); f = [p(a, s, Y), p(b, s, Y), p(b, r * .56, Y), p(a, r * .56, Y)]; quad('dark', *(f if e < 0 else f[::-1]), den=.4); Y2 = Y - e * .05; f = [p(a, r * .56, Y2), p(b, r * .56, Y2), (x, Y2, z), (x, Y2, z)]; quad('steel', *(f if e < 0 else [f[1], f[0], f[2], f[3]]), den=.4); f = [p(a, r * .56, Y), p(b, r * .56, Y), p(b, r * .56, Y2), p(a, r * .56, Y2)]; quad('steel', *(f if e < 0 else f[::-1]), den=.3)
    for e in (-1, 1): c = y + e * (w / 2 - .05); tube('pipe', [(x, c, z), (x, c + e * .065, z)], r * .22, 10, .25); disc('pipe', (x, c + e * .065, z), (0, e, 0), r * .22, 10, .25)
def trailer(x, y, r, load='box'):
    """세워 둔 평판 트레일러 9.6m. load: 'box' 컨테이너, 'coil' 쇠 두루마리, None"""
    i0 = len(S.Q); h = 1.12; [hbeam('steel', (-4.8, e * .45, h - .22), (4.8, e * .45, h - .22), .12, .32, .014, .4) for e in (-1, 1)]; [box('steel', *sorted((f * 4.80, f * 4.815)), e * .45 - .062, e * .45 + .062, h - .382, h - .06, .3) for e in (-1, 1) for f in (-1, 1)]; [beam('steel', (a, -1.2, h - .07), (a, 1.2, h - .07), .08, .10, .3) for a in np.linspace(-4.7, 4.7, 11)]; box('wood', -4.8, 4.8, -1.22, 1.22, h - .02, h + .03, .5); [box('containr', -4.8, 4.8, *sorted((e * 1.22, e * 1.27)), h - .12, h + .04, .4) for e in (-1, 1)]; box('containr', -4.86, -4.8, -1.27, 1.27, h - .30, h + .04, .4); box('containr', 4.8, 4.86, -1.27, 1.27, h - .12, h + .04, .4)
    for a in (-3.9, -2.7): [(wheel(a, e * .98, .50, .50, .26), wheel(a, e * .70, .50, .50, .24)) for e in (-1, 1)]; beam('steel', (a, -.9, .50), (a, .9, .50), .10, .10, .3)
    for e in (-1, 1): beam('steel', (2.9, e * .75, .02), (2.9, e * .75, h - .1), .12, .12, .4, up=(1, 0, 0)); box('steel', 2.72, 3.08, e * .75 - .14, e * .75 + .14, 0, .03, .3)
    quad('ysign', (-4.875, 1.0, h - .27), (-4.875, -1.0, h - .27), (-4.875, -1.0, h - .15), (-4.875, 1.0, h - .15), den=.3, uv=uv('ysign', 'haz'))
    if load == 'coil':
        for a in (-2.2, .4, 2.8): j0 = len(S.Q); ringpipe(-.62, .62, 0, h + .03 + .62, .62, .26, 'shutter', 20, .5); [box('wood', -.7, .7, *sorted((e * .30, e * .46)), h + .03, h + .14, .3) for e in (-1, 1)]; place(j0, a, 0, 90)
    place(i0, x, y, r); return h + .03
def skip(q, x, y, r, m='containg'):
    """고철 통: 앞뒤가 기운 열린 상자. 높이 1.25"""
    i0 = len(S.Q); L, W, H = 2.0, 1.0, 1.25; f = lambda X, Y, Z: (X, Y, Z)
    for e in (-1, 1):
        a, b, c, d = f(-L + .5, e * W, .12), f(L - .5, e * W, .12), f(L, e * W, H), f(-L, e * W, H); quad(m, *((a, b, c, d) if e < 0 else (b, a, d, c)), den=.5); g = [(p[0] * .98, e * (W - .04), p[2]) for p in (a, b, c, d)]; quad(m, *((g[1], g[0], g[3], g[2]) if e < 0 else g), den=.4); a, b, c, d = f(e * (L - .5), -W, .12), f(e * (L - .5), W, .12), f(e * L, W, H), f(e * L, -W, H); quad(m, *((a, b, c, d) if e > 0 else (b, a, d, c)), den=.5); g = [(p[0] - e * .05, p[1] * .96, p[2]) for p in (a, b, c, d)]; quad(m, *((g[1], g[0], g[3], g[2]) if e > 0 else g), den=.4)
        beam(m, (-L, e * W, H), (L, e * W, H), .09, .09, .3); beam(m, (e * L, -W, H), (e * L, W, H), .09, .09, .3); [beam(m, (X, e * (W + .03), .12), (X, e * (W + .03), H), .07, .07, .3, up=(1, 0, 0)) for X in (-.9, 0, .9)]
    quad('dark', (-L + .5, W, .12), (L - .5, W, .12), (L - .5, -W, .12), (-L + .5, -W, .12), den=.2); quad('trim', (-L + .15, -W + .05, .80), (L - .15, -W + .05, .80), (L - .15, W - .05, .80), (-L + .15, W - .05, .80), den=.4)
    for i in range(13): a = q.uniform(0, pi); c = np.array([q.uniform(-1.3, 1.3), q.uniform(-.5, .5), q.uniform(.86, 1.08)]); l = q.uniform(.25, .75); d = np.array([cos(a) * l, sin(a) * l * .5, q.uniform(-.12, .16)]); beam(('steel', 'pipe', 'containr', 'iron')[q.randint(4)], c - d, c + d, q.uniform(.04, .22), q.uniform(.02, .09), .3)
    [box('steel', e * 1.1 - .08, e * 1.1 + .08, -W * .9, W * .9, 0, .12, .3) for e in (-1, 1)]; place(i0, x, y, r)
def gantry(x0, x1, y, h=9.2):
    """컨테이너 마당을 가로지르는 문형 크레인"""
    for x in (x0, x1):
        for e in (-1, 1): beam('containw', (x, y + e * 2.4, .45), (x, y + e * .55, h - .2), .34, .34, .4); box('steel', x - .26, x + .26, y + e * 2.4 - .62, y + e * 2.4 + .62, .10, .50, .4)
        beam('containw', (x, y - 2.4, .62), (x, y + 2.4, .62), .22, .26, .4); beam('containw', (x, y - 1.55, h * .5), (x, y + 1.55, h * .5), .18, .22, .3); box('dark', x - .09, x + .09, y - 4.6, y + 4.6, .0, .05, .3)
    for e in (-1, 1): box('containw', x0 - .9, x1 + .9, *sorted((y + e * .42, y + e * .62)), h - .2, h + .75, .3)
    [box('steel', x - .05, x + .05, y - .42, y + .42, h - .1, h, .2) for x in np.arange(x0 + 1.5, x1, 3.)]; xt = x0 + (x1 - x0) * .38; box('containr', xt - .9, xt + .9, y - .66, y + .66, h + .76, h + 1.35, .4); [tube('pipe', [(xt + a, y + b, h + .8), (xt + a * .4, y + b * .4, 6.65)], .012, 4, .1) for a in (-.3, .3) for b in (-.2, .2)]; box('containr', xt - .24, xt + .24, y - .14, y + .14, 6.15, 6.65, .5); tube('pipe', [(xt, y, 6.15), (xt, y, 5.85), (xt + .12, y, 5.72), (xt + .02, y, 5.62), (xt - .10, y, 5.70)], .035, 7, .3)
    box('containg', x1 - 1.9, x1 - .5, y + .72, y + 1.9, h - 2.2, h - .3, .5); quad('dark', (x1 - 1.915, y + 1.8, h - 1.5), (x1 - 1.915, y + .82, h - 1.5), (x1 - 1.915, y + .82, h - .7), (x1 - 1.915, y + 1.8, h - .7), den=.2)
    for e in (-1, 1): Y = y + e * .635; q = [(x0 + 5, Y, h - .02), (x0 + 12.2, Y, h - .02), (x0 + 12.2, Y, h + .62), (x0 + 5, Y, h + .62)]; q = q if e < 0 else [q[1], q[0], q[3], q[2]]; quad('ysign', *q, den=.2, uv=uv('ysign', 'name', 0, .72))
def shelter(x, y, r, w=3.6):
    """쉼터: 기둥 넷, 기운 지붕, 등받이 판, 긴 의자"""
    i0 = len(S.Q); d = 1.7; [beam('steel', (a, b, 0), (a, b, 2.25 + (.18 if b < 0 else 0)), .07, .07, .5, up=(0, 1, 0)) for a in (-w / 2, w / 2) for b in (-d / 2, d / 2)]
    for z, f in ((2.30, 1), (2.26, -1)): q = [(-w / 2 - .25, -d / 2 - .3, z + .21), (w / 2 + .25, -d / 2 - .3, z + .21), (w / 2 + .25, d / 2 + .15, z - .02), (-w / 2 - .25, d / 2 + .15, z - .02)]; quad('iron', *(q if f > 0 else q[::-1]), den=.5)
    E = [(-w / 2 - .25, -d / 2 - .3, .21), (w / 2 + .25, -d / 2 - .3, .21), (w / 2 + .25, d / 2 + .15, -.02), (-w / 2 - .25, d / 2 + .15, -.02)]; [quad('iron', (*a[:2], a[2] + 2.26), (*b[:2], b[2] + 2.26), (*b[:2], b[2] + 2.30), (*a[:2], a[2] + 2.30), den=.2) for a, b in zip(E, E[1:] + E[:1])]
    box('shutter', -w / 2, w / 2, d / 2 - .02, d / 2 + .02, .35, 2.0, .6); box('wood', -w / 2 + .15, w / 2 - .15, d / 2 - .50, d / 2 - .12, .42, .46, .6); [box('steel', a - .04, a + .04, d / 2 - .46, d / 2 - .16, 0, .42, .4) for a in (-w / 2 + .4, 0, w / 2 - .4)]; tube('pipe', [(w / 2 - .3, -.45, 0), (w / 2 - .3, -.45, .72)], .10, 12, .5); quad('dark', *[(w / 2 - .3 + a * .07, -.45 + b * .07, .721) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], den=.3); place(i0, x, y, r)
def bump(x0, x1, y, w=.44):
    """과속방지턱 (x 방향으로 길다)"""
    z = .055; A = [(-w / 2, .004), (-w * .26, z), (w * .26, z), (w / 2, .004)]
    for (a, za), (b, zb) in zip(A[:-1], A[1:]): quad('trim', (x0, y + a, za), (x1, y + a, za), (x1, y + b, zb), (x0, y + b, zb), den=.4)
    n = max(1, int(round((x1 - x0) / 3.4))); [quad('ysign', (x0 + (x1 - x0) * i / n, y - w * .25, z + .005), (x0 + (x1 - x0) * (i + 1) / n, y - w * .25, z + .005), (x0 + (x1 - x0) * (i + 1) / n, y + w * .25, z + .005), (x0 + (x1 - x0) * i / n, y + w * .25, z + .005), den=.25, uv=uv('ysign', 'haz')) for i in range(n)]
def drain(p0, p1, w=.30):
    """길가 배수구의 쇠창살"""
    p0, p1 = np.array(p0, float), np.array(p1, float); L = np.linalg.norm(p1 - p0); d = (p1 - p0) / L; o = np.array([-d[1], d[0]]) * w / 2; n = max(1, int(round(L / 2.4)))
    for i in range(n): a, b = p0 + d * L * i / n, p0 + d * L * (i + 1) / n; quad('yfol', (*(a - o), .011), (*(b - o), .011), (*(b + o), .011), (*(a + o), .011), den=.2, uv=uv('yfol', 'grate'))


# ───────── 건물에 붙는 것 ─────────
def downpipe(x, y, face, h, off=.09, r=.05):
    """빗물받이에서 내려오는 홈통"""
    a = radians(face); X, Y = x + cos(a) * off, y + sin(a) * off; tube('pipe', [(x + cos(a) * .22, y + sin(a) * .22, h), (X, Y, h - .35), (X, Y, .28), (x + cos(a) * .30, y + sin(a) * .30, .12)], r, 8, .4); [box('steel', X - .075, X + .075, Y - .075, Y + .075, z, z + .04, .3) for z in (1.1, 2.6, 4.1) if z < h - .4]
def gutter(p0, p1, z): beam('pipe', (*p0, z), (*p1, z), .13, .11, .25)
def ventilator(x, y, z, s=1.):
    """지붕의 회전 환기통"""
    tube('pipe', [(x, y, z - .05), (x, y, z + .28 * s)], .20 * s, 12, .25); N = 14; P = [(.22, .26), (.40, .40), (.44, .58), (.36, .76), (.0, .86)]
    for (r0, z0), (r1, z1) in zip(P[:-1], P[1:]):
        for i in range(N): a, b = 2 * pi * i / N, 2 * pi * (i + 1) / N; f = lambda r, t, zz: (x + r * s * cos(t), y + r * s * sin(t), z + zz * s); quad('shutter', f(r0, a, z0), f(r0, b, z0), f(r1, b, z1), f(r1, a, z1), den=.2)
def louver(x, y, z, face, w, h):
    """벽 환기구: 비늘판"""
    a = radians(face); nx, ny = cos(a), sin(a); dx, dy = -ny, nx; f = lambda s, k, o: (x + dx * s * w / 2 + nx * o, y + dy * s * w / 2 + ny * o, z + k); n = max(3, int(h / .13))
    for i in range(n): k = -h / 2 + h * i / n; quad('shutter', f(-1, k, .09), f(1, k, .09), f(1, k + h / n, .02), f(-1, k + h / n, .02), den=.35); quad('dark', f(-1, k, .012), f(1, k, .012), f(1, k, .09), f(-1, k, .09), den=.1)
    for s in (-1, 1): p = [f(s, -h / 2 - .04, 0), f(s, h / 2 + .04, 0)]; beam('steel', p[0], p[1], .10, .07, .3, up=(nx, ny, 0))
    for k in (-h / 2 - .03, h / 2 + .03): beam('steel', f(-1.05, k, .05), f(1.05, k, .05), .10, .06, .3)
def conduit(P, r=.018, m='pipe'): tube(m, P, r, 6, .15)
def cabinet(x, y, face, w=.7, h=.9, d=.22, z=.75, m='containr', label='hyd'):
    """벽에 붙은 쇠 상자(소화전, 분전함)"""
    a = radians(face); i0 = len(S.Q); box(m, 0, d, -w / 2, w / 2, z, z + h, .6, 'w'); box('steel', d, d + .02, w * .34, w * .40, z + h * .4, z + h * .55, .3); place(i0, x, y, face); label and sign(label, x + cos(a) * d, y + sin(a) * d, z + h * .72, face, w * .82, .006)


# ───────── 기계 ─────────
def press(x, y, r):
    """유압 프레스 (몸 1.9 x 1.5, 높이 3.1)"""
    i0 = len(S.Q); G = 'containg'; box(G, -.95, .95, -.75, .75, 0, .80, .7); [box(G, e * .95 - .16 * (e + 1), e * .95 - .16 * (e - 1), -.62, .62, .80, 2.35, .7) for e in (-1, 1)]; box(G, -1.0, 1.0, -.70, .70, 2.35, 3.05, .7); box('shutter', -.55, .55, -.45, .45, .80, .90, .6); tube('pipe', [(0, 0, 2.35), (0, 0, 1.75)], .16, 16, .5); box('steel', -.45, .45, -.38, .38, 1.55, 1.75, .6); [tube('pipe', [(e * .38, .25, 2.35), (e * .38, .25, 1.72)], .035, 8, .4) for e in (-1, 1)]
    quad('ysign', (-.95, -.758, .10), (.95, -.758, .10), (.95, -.758, .26), (-.95, -.758, .26), den=.5, uv=uv('ysign', 'haz')); quad('ysign', (-.26, -.708, 2.50), (.26, -.708, 2.50), (.26, -.708, 2.90), (-.26, -.708, 2.90), den=.6, uv=uv('ysign', 'plate'))
    box('white', 1.06, 1.36, -.55, -.10, 0, 1.45, .6); quad('ysign', (1.07, -.556, 1.02), (1.35, -.556, 1.02), (1.35, -.556, 1.21), (1.07, -.556, 1.21), den=.7, uv=uv('ysign', 'panel')); tube('pipe', [(1.2, 0, 1.2), (1.2, .3, 2.6), (.98, .3, 2.7)], .03, 7, .3); tube('pipe', [(-.7, .72, .5), (-.7, .95, .5), (-.7, .95, 2.7), (-.7, .70, 2.7)], .035, 7, .3); place(i0, x, y, r)
def lathe_(x, y, r):
    """선반: 긴 받침, 주축대, 심압대"""
    i0 = len(S.Q); G = 'containg'; box(G, -1.35, -.55, -.35, .35, 0, .62, .6); box(G, .75, 1.35, -.32, .32, 0, .62, .6); box('trim', -.55, .75, -.40, .30, .16, .24, .4); box('steel', -1.35, 1.45, -.26, .26, .62, .84, .6); box(G, -1.35, -.70, -.34, .34, .84, 1.42, .6); tube('pipe', [(-.70, 0, 1.12), (-.52, 0, 1.12)], .17, 16, .4); disc('pipe', (-.52, 0, 1.12), (1, 0, 0), .17, 16); tube('pipe', [(-.52, 0, 1.12), (.62, 0, 1.12)], .038, 10, .4); box(G, .62, .98, -.16, .16, .84, 1.24, .5); box('steel', -.10, .22, -.34, .30, .84, 1.00, .5); box('steel', .02, .12, -.12, .02, 1.00, 1.16, .4); tube('pipe', [(.06, -.34, .78), (.06, -.42, .78)], .09, 12, .4); disc('pipe', (.06, -.42, .78), (0, -1, 0), .09); quad('ysign', (-1.26, -.346, 1.02), (-.80, -.346, 1.02), (-.80, -.346, 1.33), (-1.26, -.346, 1.33), den=.7, uv=uv('ysign', 'panel')); place(i0, x, y, r)
def conveyor(x, y, r, L=8., h=.86):
    """롤러 컨베이어: 높이 .9. 뛰어넘을 수 있다"""
    i0 = len(S.Q); [box('containw', 0, L, *sorted((e * .36, e * .42)), h - .13, h + .03, .5) for e in (-1, 1)]; n = int(L / .16)
    for i in range(n): X = .1 + i * .16; tube('pipe', [(X, -.36, h - .04), (X, .36, h - .04)], .036, 6, .25)
    m = int(L / 1.9) + 1
    for i in range(m):
        X = .25 + (L - .5) * i / (m - 1); [beam('steel', (X, e * .38, 0), (X, e * .38, h - .12), .06, .06, .4, up=(1, 0, 0)) for e in (-1, 1)]; beam('steel', (X, -.38, .22), (X, .38, .22), .05, .05, .3)
    [beam('steel', (.25, e * .38, .22), (L - .25, e * .38, .22), .04, .04, .2) for e in (-1, 1)]; quad('dark', (.04, -.34, h - .11), (L - .04, -.34, h - .11), (L - .04, .34, h - .11), (.04, .34, h - .11), den=.2); box('containr', L * .42, L * .42 + .5, -.72, -.44, .25, .62, .5); place(i0, x, y, r)
def dock(x0, x1, y0, y1, h=.60, stairs=()):
    """하역 단. stairs: (변 'x0'|'x1'|'y0'|'y1', 가운데 자리, 폭) 마다 세 칸 계단"""
    box('floor', x0, x1, y0, y1, 0, h, .9, 'b'); n = 3
    for side, c, w in stairs:
        for i in range(n - 1):
            z = h * (n - 1 - i) / n; d0, d1 = i * .30, (i + 1) * .30; b = dict(x0=(x0 - d1, x0 - d0, c - w / 2, c + w / 2), x1=(x1 + d0, x1 + d1, c - w / 2, c + w / 2), y0=(c - w / 2, c + w / 2, y0 - d1, y0 - d0), y1=(c - w / 2, c + w / 2, y1 + d0, y1 + d1))[side]; box('block', *b, 0, z, .7, 'b')


# ───────── 담 너머 ─────────
def factory(x0, x1, y0, y1, h, n, ridge=1.2, den=.03, k=1.):
    """멀리서만 보는 공장. n 은 겉 그림, k 는 그림을 몇 번 되풀이하나"""
    def side(p, q):
        for i in range(max(1, int(round(k)))): m = max(1, int(round(k))); a = [p[j] + (q[j] - p[j]) * i / m for j in (0, 1)]; b = [p[j] + (q[j] - p[j]) * (i + 1) / m for j in (0, 1)]; quad('ysign', (*a, 0), (*b, 0), (*b, h), (*a, h), den=den, uv=uv('ysign', n))
    side((x0, y0), (x1, y0)); side((x1, y0), (x1, y1)); side((x1, y1), (x0, y1)); side((x0, y1), (x0, y0)); lx = x1 - x0 >= y1 - y0; R_ = uv('ysign', 'roof'); W = uv('ysign', 'silo')
    if lx: ym = (y0 + y1) / 2; quad('ysign', (x0, y0, h), (x1, y0, h), (x1, ym, h + ridge), (x0, ym, h + ridge), den=den, uv=R_); quad('ysign', (x1, y1, h), (x0, y1, h), (x0, ym, h + ridge), (x1, ym, h + ridge), den=den, uv=R_); quad('ysign', (x1, y0, h), (x1, y1, h), (x1, ym, h + ridge), (x1, ym, h + ridge), den=den, uv=W); quad('ysign', (x0, y1, h), (x0, y0, h), (x0, ym, h + ridge), (x0, ym, h + ridge), den=den, uv=W)
    else: xm = (x0 + x1) / 2; quad('ysign', (x1, y0, h), (x1, y1, h), (xm, y1, h + ridge), (xm, y0, h + ridge), den=den, uv=R_); quad('ysign', (x0, y1, h), (x0, y0, h), (xm, y0, h + ridge), (xm, y1, h + ridge), den=den, uv=R_); quad('ysign', (x0, y0, h), (x1, y0, h), (xm, y0, h + ridge), (xm, y0, h + ridge), den=den, uv=W); quad('ysign', (x1, y1, h), (x0, y1, h), (xm, y1, h + ridge), (xm, y1, h + ridge), den=den, uv=W)
def block(x, y, w, d, h, n, r=0, den=.03):
    """네모난 높은 건물"""
    i0 = len(S.Q); f = lambda a, b: quad('ysign', (*a, 0), (*b, 0), (*b, h), (*a, h), den=den, uv=uv('ysign', n)); P = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]; [f(P[i], P[(i + 1) % 4]) for i in range(4)]; quad('ysign', *[(*p, h) for p in P], den=den, uv=uv('ysign', 'roof')); place(i0, x, y, r)
def drum(x, y, r0, r1, h, n, N=14, cap=True, z=0., den=.04):
    """둥근 것: 굴뚝, 저장 탑"""
    for i in range(N): a, b = 2 * pi * i / N, 2 * pi * (i + 1) / N; f = lambda r, t, zz: (x + r * cos(t), y + r * sin(t), z + zz); quad('ysign', f(r0, a, 0), f(r0, b, 0), f(r1, b, h), f(r1, a, h), den=den, uv=uv('ysign', n, (i % 7) / 7, (i % 7 + 1) / 7)); cap and quad('ysign', f(r1, a, h), f(r1, b, h), f(0, 0, h + r1 * .35), f(0, 0, h + r1 * .35), den=den, uv=uv('ysign', 'roof', .1, .3, .1, .3)); z and quad('ysign', f(r0, b, 0), f(r0, a, 0), f(0, 0, 0), f(0, 0, 0), den=den, uv=uv('ysign', 'roof', .1, .3, .1, .3))
def beacon(x, y, z, s=.22): box('redlamp', x - s, x + s, y - s, y + s, z, z + s * 2, .1)
def crane(x, y, h, jib, r):
    """먼 타워 크레인"""
    lattice(x, y, h, 1.5, 1.5, r, 'jib', den=.03); c, s = cos(radians(r)), sin(radians(r)); f = lambda t, z, o=0.: (x + c * t - s * o, y + s * t + c * o, z)
    for o in (-.5, .5): quad('yfol', f(-jib * .32, h, o), f(jib, h, o), f(jib, h + .9, o), f(-jib * .32, h + 1.2, o), den=.03, uv=uv('yfol', 'jib'))
    [tube('containr', [f(0, h + 4.2), f(t, h + 1.)], .05, 3, .02) for t in (jib * .62, -jib * .28)]; tube('containr', [f(0, h), f(0, h + 4.2)], .22, 4, .03); i0 = len(S.Q); box('trim', -jib * .34, -jib * .24, -.8, .8, h - 1.6, h, .03); place(i0, x, y, r)
