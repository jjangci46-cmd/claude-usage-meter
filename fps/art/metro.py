"""폐쇄된 지하철역(지어낸 「새벽역」). 90 x 54m, 전부 실내. python metro.py props.blend 출력.blend [빛 지도 크기]
대합실(바닥 4.4m)과 승강장(1.1m), 선로(0m)는 위아래로 겹치지 않게 옆으로 펼치고 계단으로 잇는다. 사막 마을의 판(patch) 도구를 같이 쓴다"""
import bpy, sys, os, json, numpy as np; from math import sin, cos, pi, radians, hypot, atan2, degrees; from mathutils import Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import stage as S, village as V, yard as Y; from stage import quad, box, beam, tube; from village import patch, revolve, P, fb, vn; from metrosigns import UV
NEW = ['wtile', 'terr', 'gran', 'mosa', 'tact', 'stain', 'conc', 'ball', 'panel', 'sdoor', 'pipered', 'duct', 'lockm', 'seatc', 'body', 'trw', 'trfl', 'rubber', 'strap', 'sign', 'signon', 'signbat', 'tubeon', 'tubeoff', 'cartube', 'redlamp', 'cer', 'esc', 'tileb', 'dsteel', 'cpan', 'emlamp', 'mirr']; S.MATS += [m for m in NEW if m not in S.MATS]
U, PF, CH, CP, CT = 4.4, 1.1, 7.4, 4.1, 5.3; PT, PUT = V.PT, V.PUT; RS = np.random.RandomState(41)
ZONES = [['under', -45., 45., 0., 54., 9., 0., 18., U]]                                            # 이름, x0, x1, y0, y1, 높이, 재는 자리 x, y, 바닥
def zone(n, x0, x1, y0, y1, h, z0, px=None, py=None): ZONES.append([n, x0, x1, y0, y1, h, (x0 + x1) / 2 if px is None else px, (y0 + y1) / 2 if py is None else py, z0])
COOL, WARM, RED = (.86, .96, 1.), (1., .80, .55), (1., .105, .045)
def lamp(x, y, z, sx, sy, c, day, night=0., d=(0, 0, -1)): S.LIGHTS.append(('mt', [x, y, z, sx, sy, *c, day, night, *d]))


class At:
    """안에서 만든 것을 r 도 돌려 (x, y, z) 로 옮긴다"""
    def __init__(s, x, y, z=0., r=0.): s.a = (x, y, z, r)
    def __enter__(s): s.i = len(PT), len(S.Q), len(S.LIGHTS), len(PUT)
    def __exit__(s, *e):
        x, y, z, r = s.a; c, q = cos(radians(r)), sin(radians(r)); T = lambda p: np.stack([p[..., 0] * c - p[..., 1] * q + x, p[..., 0] * q + p[..., 1] * c + y, p[..., 2] + z], -1)
        for k in range(s.i[0], len(PT)): PT[k][1] = T(PT[k][1])
        for k in range(s.i[1], len(S.Q)): m, v, d, uv = S.Q[k]; S.Q[k] = (m, [T(p) for p in v], d, uv)
        for k in range(s.i[2], len(S.LIGHTS)): n, v = S.LIGHTS[k]; S.LIGHTS[k] = (n, [*T(np.array(v[:3], float)).tolist(), *((v[4], v[3]) if abs(q) > .7 else v[3:5]), *v[5:10], v[10] * c - v[11] * q, v[10] * q + v[11] * c, v[12]])
        for k in range(s.i[3], len(PUT)): n, a, b, h, w, sc = PUT[k]; t = T(np.array([a, b, h], float)); PUT[k] = (n, *map(float, t), w + r, sc)


def rbox(m, x0, x1, y0, y1, z0, z1, r=.03, b=None, seg=3, den=1., top=True, bottom=False, mt=None, dt=None):
    """모서리를 둥글린 상자. r 은 세로 모서리, b 는 윗모서리"""
    b = r * .6 if b is None else b; C = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)): C += [(cx, cy, radians(a + 90 * k / seg)) for k in range(seg + 1)]
    C.append(C[0]); row = lambda i, z: [(cx + cos(a) * (r - i), cy + sin(a) * (r - i), z) for cx, cy, a in C]; R = [row(0, z0)]
    if bottom: R = [row(b, z0), row(b * .3, z0 + b * .3), row(0, z0 + b)]
    R += [row(0, z1 - b), row(b * .3, z1 - b * .3), row(b, z1)] if top and b > 0 else [row(0, z1)]; patch(m, R, None, den); mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    def cap(z, up): e = row(b, z)[:-1]; n = len(e) // 4; A = [e[k * n:(k + 1) * n] for k in range(4)]; i, j = x1 - b, x0 + b; q = [(x0 + r, y0 + b, z), (x1 - r, y0 + b, z), (x1 - r, y1 - b, z), (x0 + r, y1 - b, z)]; f = (lambda *p: quad(mt or m, *p, den=dt or den)) if up else (lambda *p: quad(mt or m, *p[::-1], den=dt or den)); f(*q); f((x1 - r, y0 + b, z), (x1 - b, y0 + r, z), (x1 - b, y1 - r, z), (x1 - r, y1 - b, z)); f((x0 + r, y1 - b, z), (x0 + b, y1 - r, z), (x0 + b, y0 + r, z), (x0 + r, y0 + b, z))
    top and cap(z1, True); bottom and cap(z0, False)


def beamc(m, a, b, w, h, den=.35, up=(0, 0, 1)):
    """양 끝이 막힌 각재"""
    beam(m, a, b, w, h, den, up); a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); s = np.cross(d, up); s = s / np.linalg.norm(s) if np.linalg.norm(s) > 1e-6 else np.array([1., 0, 0]); u = np.cross(s, d); c = [s * w / 2 + u * h / 2, -s * w / 2 + u * h / 2, -s * w / 2 - u * h / 2, s * w / 2 - u * h / 2]
    quad(m, *(a + p for p in c), den=den); quad(m, *(b + p for p in c[::-1]), den=den)
def W(ml, mr, p0, p1, z0, z1, th=.2, holes=(), jamb='stain', **k):
    """두께 있는 벽. holes 는 세상 좌표 (시작, 끝, 아래, 위)"""
    i = 0 if abs(p1[0] - p0[0]) > abs(p1[1] - p0[1]) else 1; Y.wall2(ml, mr, p0, p1, z0, z1, th, [(*sorted((abs(a - p0[i]), abs(b - p0[i]))), c, d) for a, b, c, d in holes], jamb, **k)
def frame(ax, c, a, b, z, h, th=.2, m='stain', w=.055, d=.022):
    """문틀: 벽(ax='x' 면 x=c 인 벽)의 a~b 구멍 둘레에 두른다"""
    f = (lambda u0, u1, v0, v1: (v0, v1, u0, u1)) if ax == 'x' else (lambda u0, u1, v0, v1: (u0, u1, v0, v1)); e = th / 2 + d
    for u0, u1, z0, z1 in ((a - w, a + .012, z, z + h + w), (b - .012, b + w, z, z + h + w), (a, b, z + h - .012, z + h + w)): box(m, *f(u0, u1, c - e, c + e), z0, z1, .5)
def door(x, y, z, a, w=1.02, h=2.08, m='sdoor', win=True, label=None):
    """철문 한 짝. (x, y) 돌쩌귀에서 a 도 쪽으로 열려 있다"""
    with At(x, y, z, a):
        t = .022
        if win: q = [(.02, w, .01, 1.35), (.02, w * .32, 1.35, 1.80), (w * .68, w, 1.35, 1.80), (.02, w, 1.80, h)]; quad('glass', (w * .32, 0, 1.35), (w * .68, 0, 1.35), (w * .68, 0, 1.80), (w * .32, 0, 1.80), den=.3); [box('rubber', *v, -t - .005, t + .005, *u, .3) for v, u in (((w * .30, w * .32), (1.33, 1.82)), ((w * .68, w * .70), (1.33, 1.82)), ((w * .30, w * .70), (1.33, 1.355)), ((w * .30, w * .70), (1.795, 1.82)))]
        else: q = [(.02, w, .01, h)]
        for a0, a1, b0, b1 in q: box(m, a0, a1, -t, t, b0, b1, .8)
        for e in (-1, 1): tube('stain', [(w - .08, e * t, 1.02), (w - .08, e * (t + .055), 1.02), (w - .20, e * (t + .055), 1.02)], .010, 7, .4); box('stain', w - .13, w - .03, *sorted((e * t, e * (t + .006))), .92, 1.12, .4); box('stain', .06, w - .04, *sorted((e * t, e * (t + .003))), .05, .30, .5)
        box('stain', .12, .42, t, t + .05, h - .13, h - .06, .4)
        if label: sg(label, (w * .16, -t - .004), (w * .84, -t - .004), 1.05, 1.05 + w * .68 * .33)
def sg(n, p0, p1, z0, z1, m='sign', den=1.2): quad(m, (*p0, z0), (*p1, z0), (*p1, z1), (*p0, z1), den=den, uv=UV[n])
def board(n, x, y, z, w, r=0, m='signon', th=.13, both=True, hang=None, n2=None):
    """매단 안내판: 둥근 테의 상자와 앞뒤 그림. z 는 아래 끝"""
    u = UV[n]; h = w * (u[3] - u[1]) / (u[2] - u[0])
    with At(x, y, z, r):
        rbox('stain', -w / 2 - .035, w / 2 + .035, -th / 2, th / 2, -.03, h + .03, .02, .01, 2, .6, bottom=True); sg(n, (-w / 2, -th / 2 - .007), (w / 2, -th / 2 - .007), 0, h, m); both and sg(n2 or n, (w / 2, th / 2 + .007), (-w / 2, th / 2 + .007), 0, h, m)
        if hang: [(tube('stain', [(e * w * .36, 0, h), (e * w * .36, 0, hang - z)], .014, 8, .3), revolve('stain', e * w * .36, 0, [(.045, hang - z - .015), (.045, hang - z)], 10, .3)) for e in (-1, 1)]
        if m == 'signon': lamp(0, -th / 2 - .1, h / 2, w * .9, h * .8, COOL, w * h * 9, 0, (0, -1, 0)); both and lamp(0, th / 2 + .1, h / 2, w * .9, h * .8, COOL, w * h * 9, 0, (0, 1, 0))
def exitsign(x, y, z, r=0, n='run', both=False, hang=None):
    """피난 안내등: 정전 때도 켜져 있다"""
    with At(x, y, z, r):
        rbox('white', -.27, .27, -.045, .045, -.11, .11, .015, .008, 2, .6, bottom=True); sg(n, (-.25, -.051), (.25, -.051), -.094, .094, 'signbat'); lamp(0, -.10, 0, .4, .15, (.22, 1., .50), .25, 1.1, (0, -1, 0)); hang and tube('stain', [(0, 0, .11), (0, 0, hang - z)], .010, 7, .3)
        if both: sg('runl' if n == 'run' else 'run', (.25, .051), (-.25, .051), -.094, .094, 'signbat'); lamp(0, .10, 0, .4, .15, (.22, 1., .50), .25, 1.1, (0, 1, 0))
def red(x, y, z, r=0, k=1.):
    """비상등: 벽에 붙은 납작한 상자와 붉은 갓"""
    with At(x, y, z, r): rbox('white', -.13, .13, -.05, .0, -.07, .07, .012, .006, 2, .5, bottom=True); G = np.array([[(-.10 + .20 * u, -.05 - .045 * sin(pi * v) * (1 - (2 * u - 1) ** 4), -.05 + .10 * v) for u in np.linspace(0, 1, 7)] for v in np.linspace(0, 1, 5)]); patch('redlamp', G, None, .5); lamp(0, -.16, -.02, .16, .08, RED, 0, 6.5 * k, (0, -.8, -.6))
def emlamp(x, y, z, k=1.):
    """전지로 켜지는 비상 조명: 천장의 작고 둥근 등"""
    revolve('white', x, y, [(.0, z - .05), (.075, z - .045), (.095, z - .03), (.10, z)][::1], 14, .4); revolve('emlamp', x, y, [(.0, z - .062), (.04, z - .060), (.062, z - .050), (.066, z - .040)], 12, .4); lamp(x, y, z - .09, .10, .10, (1., .84, .62), 1., 4. * k)
def litter(x0, x1, y0, y1, z, n, seed=0):
    """바닥에 흩어진 전단과 종이. 살짝 휘어 있다"""
    R = np.random.RandomState(seed)
    for _ in range(n):
        x, y, w, k = R.uniform(x0, x1), R.uniform(y0, y1), R.uniform(.13, .21), ('p1', 'p3', 'p4', 'w2', 'w2', 'w2', 'p5')[R.randint(7)]; u = UV[k]; a = R.uniform(0, 6.28); c, s = cos(a), sin(a); b = R.uniform(.004, .028); l = w * 1.42; u = u if k != 'w2' else (u[0] + .03, u[1] + .03, u[0] + .09, u[3] - .03); N = 3
        P_ = lambda i, j: (x + c * (i / N - .5) * w - s * (j - .5) * l, y + s * (i / N - .5) * w + c * (j - .5) * l, z + .010 + b * abs(i / N - .5) * 2)
        for i in range(N): t = lambda q: u[0] + (u[2] - u[0]) * q / N; quad('sign', P_(i, 0), P_(i + 1, 0), P_(i + 1, 1), P_(i, 1), den=.6, uv=(t(i), u[1], t(i + 1), u[3])); D_ = np.array([0, 0, .0015]); u2 = UV['w2']; quad('sign', *(np.array(p) - D_ for p in (P_(i + 1, 0), P_(i, 0), P_(i, 1), P_(i + 1, 1))), den=.4, uv=(u2[0] + .03, u2[1] + .03, u2[0] + .09, u2[3] - .03))
def tubes(x, y, z, on, r=0, hang=0., broke=False, top=False):
    """형광등: 흰 틀, 안쪽 반사판, 관 둘"""
    with At(x, y, z, r):
        w, d, h = .62, .16, .055; box('white', -w, w, -d, -d + .018, -h, 0, .5, 't'); box('white', -w, w, d - .018, d, -h, 0, .5, 't'); box('white', -w, -w + .02, -d, d, -h, 0, .5, 't'); box('white', w - .02, w, -d, d, -h, 0, .5, 't'); quad('white', (-w, d, -.008), (w, d, -.008), (w, -d, -.008), (-w, -d, -.008), den=.8)
        for e in ((-1, 1) if not broke else (1,)): tube('tubeon' if on else 'tubeoff', [(-w + .03, e * .07, -.032), (w - .03, e * .07, -.032)], .0135, 8, .5)
        if hang or top: quad('white', (-w, -d, .0), (w, -d, .0), (w, d, .0), (-w, d, .0), den=.4)
        if hang: [tube('dsteel', [(e * .4, 0, 0), (e * .4, 0, hang)], .005, 5, .2) for e in (-1, 1)]
        on and lamp(0, 0, -h - .03, 1.12, .24, COOL, 40)


def ceiling(x0, x1, y0, y1, z, gone=lambda x, y: False, den=.7, m='cpan'):
    """60cm 천장판. gone(x, y) 이 참인 칸은 떨어져 나갔다. 가장자리는 맨 띠"""
    g = .6; a, b, c, d = np.ceil(x0 / g - 1e-6) * g, np.floor(x1 / g + 1e-6) * g, np.ceil(y0 / g - 1e-6) * g, np.floor(y1 / g + 1e-6) * g; nx, ny = round((b - a) / g), round((d - c) / g); X, Y_ = np.meshgrid(np.linspace(a, b, nx + 1), np.linspace(c, d, ny + 1)); M = np.array([[gone(a + g * (i + .5), c + g * (j + .5)) for i in range(nx)] for j in range(ny)])
    if M.any(): patch(m, np.stack([X, Y_, np.full_like(X, z)], -1)[::-1], M[::-1], den)
    else: quad(m, (a, d, z), (b, d, z), (b, c, z), (a, c, z), den=den)
    for q in ((x0, x1, y0, c), (x0, x1, d, y1), (x0, a, c, d), (b, x1, c, d)):
        if q[1] - q[0] > .01 and q[3] - q[2] > .01: quad('white', (q[0], q[3], z), (q[1], q[3], z), (q[1], q[2], z), (q[0], q[2], z), den=den)
    for j in range(ny):                                                                            # 뚫린 자리의 천장틀
        for i in range(nx):
            if M[j][i]: X_, Y0 = a + g * i, c + g * j; box('white', X_ - .012, X_ + .012, Y0, Y0 + g, z, z + .03, .25, 'ns'); box('white', X_, X_ + g, Y0 - .012, Y0 + .012, z, z + .03, .25, 'ew')
    return M


def column(x, y, z0, z1, r=.40, seg=24, poster=None):
    """둥근 기둥: 화강석 굽, 스테인리스 덮개, 법랑판"""
    revolve('gran', x, y, [(r + .06, z0 - .02), (r + .06, z0 + .10), (r + .045, z0 + .125), (r + .01, z0 + .13)], seg, .9); revolve('stain', x, y, [(r + .012, z0 + .12), (r + .012, z0 + 1.02), (r + .022, z0 + 1.03), (r + .022, z0 + 1.055), (r + .002, z0 + 1.065)], seg, .9); revolve('panel', x, y, [(r, z0 + 1.05), (r, z0 + 1.9), (r, z1 - .10)], seg, 1.); revolve('stain', x, y, [(r + .002, z1 - .13), (r + .035, z1 - .115), (r + .035, z1 + .02)], seg, .6)
    for k in range(4): a = pi / 4 + k * pi / 2; c, s = cos(a), sin(a); beam('rubber', (x + c * (r - .001), y + s * (r - .001), z0 + 1.07), (x + c * (r - .001), y + s * (r - .001), z1 - .12), .008, .008, .15, up=(c, s, 0))
    if poster is not None: a = radians(poster[1]); N = 8; w = poster[2]; G = [[(x + cos(a - w / 2 + w * i / N) * (r + .012), y + sin(a - w / 2 + w * i / N) * (r + .012), z0 + h) for i in range(N + 1)] for h in (1.25, 1.25 + w * r * 1.43)]; u = UV[poster[0]]; [quad('sign', G[0][i], G[0][i + 1], G[1][i + 1], G[1][i], den=1.2, uv=(u[0] + (u[2] - u[0]) * i / N, u[1], u[0] + (u[2] - u[0]) * (i + 1) / N, u[3])) for i in range(N)]


def tube(m, P, r, seg=10, den=.3):
    """둥근 관. 꺾이는 곳은 두 토막이 같은 단면을 나눠 가져 틈이 없다"""
    P = [np.array(p, float) for p in P]; P = [p for i, p in enumerate(P) if not i or np.linalg.norm(p - P[i - 1]) > 1e-6]; D = [(b - a) / np.linalg.norm(b - a) for a, b in zip(P[:-1], P[1:])]
    if any(np.dot(a, b) < .25 for a, b in zip(D[:-1], D[1:])): return S.tube(m, P, r, seg, den)
    d = D[0]; s = np.cross(d, (0, 0, 1)); s = s / np.linalg.norm(s) if np.linalg.norm(s) > 1e-6 else np.array([1., 0, 0]); u = np.cross(s, d); O = np.array([r * (cos(t) * s + sin(t) * u) for t in [2 * pi * i / seg for i in range(seg)]]); A = P[0] + O
    for i, d in enumerate(D):
        n = d + D[i + 1] if i + 1 < len(D) else d; n = n / np.linalg.norm(n); O = O - np.outer(O @ d, d); B = P[i + 1] + O - np.outer((O @ n) / (d @ n), d)
        for k in range(seg): j = (k + 1) % seg; quad(m, A[k], B[k], B[j], A[j], den=den)
        O, A = B - P[i + 1], B
def rail(L, r=.022, m='stain', seg=9, den=.4, ends=True):
    """손잡이: 꺾이는 곳을 공 모양으로 메운다"""
    tube(m, L, r, seg, den)
    for k, p in enumerate(L):
        if ends or 0 < k < len(L) - 1: V.revolve(m, p[0], p[1], [(0., p[2] - r), (r * .72, p[2] - r * .7), (r, p[2]), (r * .72, p[2] + r * .7), (0., p[2] + r)], 8, .2)
def fence(x0, y0, x1, y1, z, h=1.08):
    """스테인리스 울타리"""
    n = max(1, round(hypot(x1 - x0, y1 - y0) / 1.3)); T = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]; tube('stain', [(x0, y0, z + h), (x1, y1, z + h)], .028, 10, .5); [tube('stain', [(x0, y0, z + q), (x1, y1, z + q)], .011, 7, .3) for q in (.16, .34, .52, .70, .88)]
    for x, y in T: tube('stain', [(x, y, z), (x, y, z + h)], .022, 9, .5); revolve('stain', x, y, [(.05, z), (.05, z + .012), (.022, z + .02)], 12, .3)
def bench(x, y, z, r=0, n=4):
    """승강장 의자: 구멍 난 스테인리스 앉을판과 팔걸이"""
    with At(x, y, z, r):
        w = n * .56
        for i in range(n):
            a = -w / 2 + i * .56; pr = [(.24, .40), (.235, .425), (.20, .435), (.0, .42), (-.17, .425), (-.21, .45), (-.235, .52), (-.27, .78), (-.275, .80), (-.29, .80), (-.285, .78), (-.25, .50), (-.22, .42), (-.17, .40), (.0, .397), (.20, .405), (.24, .40)]
            patch('stain', np.array([[(a + .02 + u, -p, q) for u in (0, .52)] for p, q in pr]), None, .7)
            for u, f in ((a + .02, 1), (a + .54, -1)):                                              # 앉을판의 옆면
                for k in range(8): L = [(u, -pr[j][0], pr[j][1]) for j in (k, k + 1, 15 - k, 16 - k)]; quad('stain', *(L if f > 0 else L[::-1]), den=.4)
        for i in range(n + 1): a = -w / 2 + i * .56; rail([(a, -.20, .43), (a, -.20, .62), (a, .20, .62), (a, .23, .45)], .013, seg=7, den=.3)
        for a in (-w / 2 + .3, w / 2 - .3): tube('stain', [(a, 0, .0), (a, 0, .40)], .03, 10, .4); beam('stain', (a, -.24, .39), (a, .24, .39), .05, .025, .4); rbox('stain', a - .09, a + .09, -.16, .16, 0, .012, .02, .004, 2, .4)
        beam('stain', (-w / 2, 0, .385), (w / 2, 0, .385), .05, .035, .4)


def vending(x, y, z, r=0, n='vend'):
    with At(x, y, z, r): rbox('white' if n == 'vend' else 'pipered', -.5, .5, -.39, .39, .06, 1.86, .035, .02, 3, .8); box('rubber', -.46, .46, -.34, .36, 0, .06, .3); sg(n, (-.465, -.397), (.465, -.397), .10, 1.82, 'signbat', 1.6); [box('stain', *v, -.40, -.388, .09, 1.83, .4) for v in ((-.485, -.465), (.465, .485))]; lamp(0, -.50, 1.25, .8, .8, (.80, .92, 1.) if n == 'vend' else (1., .80, .62), 9, 4., (0, -1, 0))
def tvm(x, y, z, r=0):
    with At(x, y, z, r): rbox('stain', -.44, .44, -.36, .36, 0, 1.92, .03, .02, 3, .8); sg('tvm', (-.40, -.367), (.40, -.367), .18, 1.78, 'sign', 1.6); rbox('stain', -.40, .40, -.52, -.34, .80, .86, .03, .012, 2, .6, bottom=True); box('rubber', -.42, .42, -.33, .33, -.01, .03, .3)
def clock(x, y, z, r=0, hang=None):
    """양쪽에서 보이는 역 시계. 멈춰 있다"""
    with At(x, y, z, r): rbox('stain', -.26, .26, -.06, .06, -.26, .26, .05, .02, 4, .7, bottom=True); sg('clock', (-.22, -.067), (.22, -.067), -.22, .22, 'sign', 1.4); sg('clock', (.22, .067), (-.22, .067), -.22, .22, 'sign', 1.4); hang and tube('stain', [(0, 0, .26), (0, 0, hang - z)], .018, 8, .3)
def bin_(x, y, z, r=0):
    """분리수거함: 스테인리스 통 둘과 뚜껑의 구멍"""
    with At(x, y, z, r):
        for e, m in ((-.30, 'pipered'), (.30, 'sdoor')): rbox('stain', e - .27, e + .27, -.24, .24, .03, .84, .05, .03, 4, .9); revolve('rubber', e, 0, [(.115, .842), (0., .843)], 16, .3); revolve('stain', e, 0, [(.15, .84), (.145, .855), (.12, .858), (.115, .842)], 16, .4); box(m, e - .17, e + .17, -.243, -.239, .52, .66, .5); box('rubber', e - .24, e + .24, -.21, .21, 0, .04, .3)
def lockers(x, y, z, r=0, cols=5, seed=1):
    """물품 보관함: 문마다 틈과 열쇠. 몇 칸은 열려 있다"""
    q = np.random.RandomState(seed)
    with At(x, y, z, r):
        w = cols * .42; H = (.52, .40, .40, .52); box('lockm', -w / 2, w / 2, .02, .56, 0, 1.98, .8, 's'); box('rubber', -w / 2, w / 2, .0, .03, 0, .06, .3); [box('lockm', -w / 2 + i * .42 - .012, -w / 2 + i * .42 + .012, .0, .5, .06, 1.96, .4) for i in range(cols + 1)]; zz = .06
        for h in H:
            box('lockm', -w / 2, w / 2, .0, .5, zz - .012, zz + .012, .4); quad('lockm', (-w / 2, .5, zz), (w / 2, .5, zz), (w / 2, .5, zz + h), (-w / 2, .5, zz + h), den=.4)
            for i in range(cols):
                a = -w / 2 + i * .42 + .016; op = q.rand() < .16
                with At(a, .0, zz + .016, -q.uniform(50, 118) if op else 0): box('lockm', 0, .388, -.012, .006, 0, h - .032, .9); tube('stain', [(.345, -.03, h * .5), (.345, -.010, h * .5)], .016, 9, .3); box('pipered' if q.rand() < .5 else 'sdoor', .325, .365, -.036, -.03, h * .5 - .03, h * .5 + .008, .3)
            zz += h
        box('lockm', -w / 2, w / 2, .0, .5, 1.895, 1.98, .4)
def hydrant(x, y, z, r=0):
    with At(x, y, z, r): rbox('pipered', -.36, .36, -.20, 0, .12, 1.22, .015, .01, 2, .8, bottom=True); sg('hyd', (-.24, -.206), (.24, -.206), .55, 1.03); tube('stain', [(.29, -.215, .62), (.29, -.215, .74)], .010, 7, .3); revolve('redlamp', 0, -.10, [(.05, 1.22), (.05, 1.25), (.035, 1.28), (.0, 1.29)], 12, .4)
def poster(n, x, y, z, r=0, w=.95, lit=True):
    """벽 광고 틀. (x, y) 는 벽면"""
    u = UV[n]; h = w * (u[3] - u[1]) / (u[2] - u[0])
    with At(x, y, z, r):
        e = .05
        for a in ((-w / 2 - e, w / 2 + e, -e, 0), (-w / 2 - e, w / 2 + e, h, h + e), (-w / 2 - e, -w / 2, 0, h), (w / 2, w / 2 + e, 0, h)): box('stain', a[0], a[1], -.075, .0, a[2], a[3], .5, 'n')
        sg(n, (-w / 2, -.052), (w / 2, -.052), 0, h, 'signon' if lit else 'sign', 1.1); lit and lamp(0, -.16, h / 2, w * .9, h * .9, (.95, .97, 1.), w * h * 8, 0, (0, -1, 0))
def shutter(x0, x1, y, z, h, up=0., f=-1, bow=0., m='shutter'):
    """내린 셔터. up 만큼 들려 있다. f 는 앞쪽(-1 이면 -y)"""
    n = 10; G = np.array([[(x0 + (x1 - x0) * i / n, y + f * (bow * sin(pi * i / n) * (1 - j / 4) ** 1.5), z + up + (h - up) * j / 4 + bow * .5 * sin(pi * i / n) * (1 - j / 4)) for i in range(n + 1)] for j in range(5)]); patch(m, G if f < 0 else G[:, ::-1], None, .9); patch(m, (G - [0, f * .012, 0])[:, ::-1] if f < 0 else G - [0, f * .012, 0], None, .7)
    for e in (x0, x1): box('stain', e - .04, e + .04, y - .05, y + .05, z, z + h, .5)
    if up > .03: bow or box('stain', x0, x1, y - .03, y + .03, z + up - .05, z + up + .01, .5)
    box('stain', x0 - .04, x1 + .04, *sorted((y - f * .12, y + f * .22)), z + h, z + h + .34, .6)


def stair(x0, x1, y0, z0, dn, run=.30, land=1.4, side='wtile', mid=True, m='gran', n1=None, hr=True, lr=(1, 1)):
    """(y0, z0) 에서 +y 로 내려가는 계단. dn=(칸 수, 한 칸 높이). 끝나는 y 를 돌려준다"""
    n, r = dn; n1 = n1 or n // 2; y, z = y0, z0; E = [(y, z)]
    for i in range(n):
        q = run if i not in (n1 - 1,) else land; z -= r
        if i == n - 1: q = 0
        b = .018; quad(m, (x1, y, z), (x0, y, z), (x0, y, z + r - b), (x1, y, z + r - b), den=.9); quad(m, (x1, y, z + r - b), (x0, y, z + r - b), (x0, y - b, z + r), (x1, y - b, z + r), den=.5)
        if q: quad(m, (x0, y, z), (x1, y, z), (x1, y + q - (b if i < n - 1 else 0), z), (x0, y + q - (b if i < n - 1 else 0), z), den=.95); [box('rubber', x0 + .06, x1 - .06, y + q - .055 - .035 * k, y + q - .035 - .035 * k, z, z + .003, .25, 'b') for k in (0, 1)]
        y += q; E.append((y, z))
    # 비탈을 따라가는 손잡이
    f = lambda yy: float(np.interp(yy, [y0, y0 + run * (n1 - 1), y0 + run * (n1 - 1) + land, y], [z0, z0 - r * (n1 - 1) - 0 * r, z0 - r * n1, z0 - r * n])); K = [y0 - .25, y0, y0 + run * (n1 - 1), y0 + run * (n1 - 1) + land, y, y + .25]; X = [x for x, k in ((x0 + .09, lr[0]), (x1 - .09, lr[1])) if k] + ([(x0 + x1) / 2] if mid else [])
    for x in (X if hr else []):
        for h in ((.88, .62) if x != (x0 + x1) / 2 else (.90,)): rail([(x, k, f(k) + h) for k in K], .021)
        for k in np.arange(y0 + .1, y, 1.2): (tube('stain', [(x, k, f(k) - .1), (x, k, f(k) + .90)], .020, 8, .4) if x == (x0 + x1) / 2 else [beam('stain', (x + (.09 if x > (x0 + x1) / 2 else -.09), k, f(k) + h - .03), (x, k, f(k) + h - .03), .014, .014, .2) for h in (.88, .62)])
    return y, f


class Tilt(At):
    """아무 쪽으로나 기울인다: rx, ry, rz 도"""
    def __init__(s, x, y, z, rx=0, ry=0, rz=0): c, d = np.cos(np.radians([rx, ry, rz])), np.sin(np.radians([rx, ry, rz])); s.p = np.array([x, y, z], float); s.M = np.array([[c[2], -d[2], 0], [d[2], c[2], 0], [0, 0, 1]]) @ np.array([[c[1], 0, d[1]], [0, 1, 0], [-d[1], 0, c[1]]]) @ np.array([[1, 0, 0], [0, c[0], -d[0]], [0, d[0], c[0]]])
    def __exit__(s, *e):
        for k in range(s.i[0], len(PT)): PT[k][1] = PT[k][1] @ s.M.T + s.p
        for k in range(s.i[1], len(S.Q)): m, v, d, uv = S.Q[k]; S.Q[k] = (m, [p @ s.M.T + s.p for p in v], d, uv)
def E1(m, p0, p1, z0, z1, holes=(), den=1.):
    """한쪽만 보이는 바깥벽. 보는 쪽은 p0→p1 의 왼쪽"""
    i = 0 if abs(p1[0] - p0[0]) > abs(p1[1] - p0[1]) else 1; S.wall(m, *p0, *p1, z0, z1, [(*sorted((abs(a - p0[i]), abs(b - p0[i]))), c, d) for a, b, c, d in holes], den)
def soff(m, x0, x1, ya, za, yb, zb, den=.8): quad(m, (x0, yb, zb), (x1, yb, zb), (x1, ya, za), (x0, ya, za), den=den)
def down(m, x0, x1, y0, y1, z, den=.6): quad(m, (x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z), den=den)
def tact(x0, x1, y0, y1, z): quad('tact', (x0, y0, z + .006), (x1, y0, z + .006), (x1, y1, z + .006), (x0, y1, z + .006), den=.9); [box('tact', *q, z - .004, z + .006, .2, 'tb') for q in ((x0, x1, y0, y1),)]
def slab(x, y, z, w, l, rx=0, ry=0, rz=0, t=.014, m='white'):
    with Tilt(x, y, z, rx, ry, rz): box(m, -w / 2, w / 2, -l / 2, l / 2, 0, t, .7)
def rubble(cx, cy, z, n, s, mats=('conc', 'conc', 'white', 'gran'), big=.34, seed=0):
    """부서진 조각"""
    R = np.random.RandomState(seed)
    for _ in range(n):
        l, w, h = R.uniform(.06, big), R.uniform(.05, big * .7), R.uniform(.03, big * .4); k = len(S.Q)
        with Tilt(cx + R.normal() * s * .5, cy + R.normal() * s * .5, z + .01, R.uniform(-20, 20), R.uniform(-20, 20), R.uniform(0, 360)):
            box(mats[R.randint(len(mats))], -l / 2, l / 2, -w / 2, w / 2, 0, h, .7); D = {}
            for i in range(k, len(S.Q)):                                                           # 모서리를 조금씩 흩뜨려 깨진 모양을 만든다
                for p in S.Q[i][1]: p += D.setdefault(tuple(np.round(p, 4)), R.uniform(-.16, .16, 3) * [l, w, h])


def shard(x, y, z, r, t, R, tilt=22, m='conc', bars=0, sl=(0, 0)):
    """깨진 철근 콘크리트 판: 여덟모로 부서진 옆면과 삐져나온 철근"""
    A = np.sort(np.arange(8) * pi / 4 + R.uniform(-.28, .28, 8)); q = R.uniform(.62, 1.05, 8) * r; sx = R.uniform(.7, 1.25); ring = lambda k, h, w: [(cos(a) * p * k * sx + d[0], sin(a) * p * k + d[1], h + e) for a, p, d, e in zip(A, q, R.uniform(-w, w, (8, 2)), R.uniform(-t * .12, t * .12, 8) if w else np.zeros(8))]
    B, M, T = ring(.93, 0, 0), ring(1.05, t * .52, .05 * r), ring(.96, t, 0)
    with Tilt(x, y, z, sl[0], sl[1]), Tilt(0, 0, 0, R.uniform(-tilt, tilt), R.uniform(-tilt, tilt), R.uniform(0, 360)):
        for i in range(0, 8, 2): quad(m, (0, 0, t), T[i], T[i + 1], T[(i + 2) % 8], den=.8); quad(m, (0, 0, 0), B[(i + 2) % 8], B[i + 1], B[i], den=.5)
        for i in range(8): j = (i + 1) % 8; quad(m, B[i], B[j], M[j], M[i], den=.7); quad(m, M[i], M[j], T[j], T[i], den=.7)
        a0 = R.uniform(0, 2 * pi)
        for k in range(bars): a = a0 + (k - bars / 2) * .24; d = np.array([cos(a) * sx, sin(a), 0]); p = d * r * .8 + [0, 0, t * .5]; l = R.uniform(.12, .42); tube('dsteel', [p, p + d * (r * .2 + l * .5), p + d * (r * .2 + l) + [*R.uniform(-.07, .07, 2), R.uniform(-.16, .10)]], .0075, 5, .2)


def lit(x, y, s=0): return float(vn(x * .115 + 1.7 + s, y * .17 + .3, 9)) > .44 and RS.rand() > .10                # 켜진 등은 무리 지어 있다
HOLES = ((11., 18., 3.1, 1.), (-13.6, 11.6, 1.9, 1.), (-2.6, 22.8, 1.5, 1.), (20.4, 12., 1.6, 1.), (-20.8, 22.6, 1.4, 1.))
def gone(x, y): return any(hypot(x - a, (y - b) * 1.15) < r * (.72 + .55 * float(vn(x * .9, y * .9, 3))) for a, b, r, _ in HOLES) or RS.rand() < .012
SHOP = [(-17.8, -10.6), (-10.6, -3.5), (-3.5, 3.5), (3.5, 10.6), (10.6, 17.8)]
def hall():
    """대합실 48 x 19m"""
    Y.tiles('terr', -24.1, 24.1, 6.72, 26.582, [(-24.2, -17.8, 6.5, 6.9), (-10.6, 3.5, 6.5, 6.9), (17.8, 24.2, 6.5, 6.9)], cell=9.6, z=U); H = CH + .92
    W('wtile', 'plain', (-24.1, 26.1), (-24.1, 6.9), U, H, .2, [(24., 25.1, U, U + 2.12), (19., 22.6, U + 1., U + 2.2), (9.6, 10.7, U, U + 2.12)]); frame('x', -24.1, 24., 25.1, U, 2.12); frame('x', -24.1, 9.6, 10.7, U, 2.12); frame('x', -24.1, 19., 22.6, U + 1., 1.2)
    W('wtile', 'wtile', (24.1, 6.9), (24.1, 26.1), U, H, .2, [(8., 14., U, U + 2.7), (16., 17.1, U, U + 2.12), (24., 25.1, U, U + 2.12)]); frame('x', 24.1, 8., 14., U, 2.7); frame('x', 24.1, 16., 17.1, U, 2.12); frame('x', 24.1, 24., 25.1, U, 2.12)
    F = [(a + .22, b - .22, U, U + 2.55) for i, (a, b) in enumerate(SHOP) if i != 3]; W('wtile', 'plain', (-24.1, 6.9), (24.1, 6.9), U, H, .2, [(-23.9, -18.1, U, U + 2.8), *F, (18.1, 23.9, U, U + 2.8)])
    ST = [(-19., -14.6), (-1.95, 1.95), (14.6, 19.)]; W('wtile', 'wtile', (24.1, 26.1), (-24.1, 26.1), U, H, .2, [(a, b, U, U + 2.8) for a, b in ST]); [frame('y', 26.1, a, b, U, 2.8) for a, b in ST]; [frame('y', 6.9, a, b, U, 2.8) for a, b in ((-23.9, -18.1), (18.1, 23.9))]
    ceiling(-24., 24., 7., 26., CH, gone); down('conc', -24.1, 24.1, 6.9, 26.1, H, .3)
    # 천장 속: 덕트와 배관. 떨어진 천장판 사이로 보인다
    for y in (10.8, 17.6, 22.9): box('duct', -23.9, 23.9, y - .34, y + .34, 7.74, 8.08, .4); [box('duct', x - .02, x + .02, y - .37, y + .37, 7.71, 8.11, .3) for x in np.arange(-22, 23, 2.4)]
    for i, (y, r, m) in enumerate(((12.4, .055, 'pipered'), (12.75, .035, 'pipe'), (19.6, .07, 'pipe'), (19.9, .04, 'pipered'), (14.6, .03, 'pipe'))): tube(m, [(-24, y, 7.86 + .04 * (i % 3)), (24, y, 7.86 + .04 * (i % 3))], r, 9, .3)
    for x in np.arange(-20, 24, 8.): beam('conc', (x, 6.9, 8.18), (x, 26.1, 8.18), .5, .3, .3)
    P_ = {(-20, 11.5): ('p3', -90, 1.7), (-12, 11.5): ('p2', 90, 1.7), (12, 11.5): ('p1', -90, 1.7), (20, 21): ('p5', -90, 1.7), (-12, 21): ('p4', 200, 1.7), (4, 21): ('p3', -90, 1.7)}
    for x in (-20, -12, -4, 4, 12, 20):
        for y in (11.5, 21): column(x, y, U, CH, .42, poster=P_.get((x, y)))
    # 형광등: 절반은 꺼졌다. 떨어져 나간 자리의 등은 줄에 매달려 있다
    k = 0
    for y in (8.7, 12.9, 16.5, 19.5, 24.3):
        for x in np.arange(-21.9, 22.5, 3.6):
            k += 1; on = lit(x, y); h = any(hypot(x - a, y - b) < r + .3 for a, b, r, _ in HOLES)
            if h and k % 2:
                with Tilt(x, y, CH - .55, 0, 24 * (1 if k % 3 else -1), 10): tubes(0, 0, 0, False, top=True)
                [tube('rubber', [(x + e * .55, y, CH - .5 - e * .22), (x + e * .6, y + .05, 8.)], .006, 5, .2) for e in (-1, 1)]
            elif not h: tubes(float(x), y, CH, on, broke=k % 5 == 0)
    [emlamp(x, y, CH) for x, y in ((-3.3, 13.5), (9.3, 15.9), (-16.2, 12.9), (15.3, 21.9), (-8.7, 22.5))]; litter(-23., 23., 7.6, 25.4, U, 90, 1); litter(18.4, 23.6, 1.8, 7., U, 12, 2); gates(); desk(); shops(); hallkit(); [zone(*q) for q in (('hs', -24., 24., 6.9, 14.6, 3., U, 6., 11.), ('hn', -24., 24., 14.6, 26.2, 3., U, -6., 18.))]


def gates():
    """개집표기 열 대와 울타리"""
    y0, y1 = 13.72, 15.48; X = [-5.25 + 1.1 * i + (.0 if i < 9 else .25) for i in range(10)]
    for i, x in enumerate(X):
        rbox('stain', x - .13, x + .13, y0, y1, U, U + .98, .10, .025, 5, 1.); box('rubber', x - .10, x + .10, y0 + .12, y0 + .62, U + .98, U + .986, .5, 'b'); revolve('tubeoff', x, y0 + .36, [(.055, U + .985), (.055, U + .994), (0., U + .996)], 14, .3); box('rubber', x - .09, x + .09, y1 - .60, y1 - .12, U + .98, U + .986, .5, 'b'); box('trim', x - .15, x + .15, y0 - .02, y1 + .02, U, U + .03, .3, 'b'); rbox('gran', x - .16, x + .16, y0 - .04, y1 + .04, U - .01, U + .02, .1, .005, 4, .4)
        for e, yy, nm in ((-1, y0, 'okay' if i % 3 else 'nope'), (1, y1, 'nope' if i % 2 else 'okay')): a, b = ((x - .08, yy - .002), (x + .08, yy - .002)); sg(nm, *((a, b) if e < 0 else ((b[0], yy + .002), (a[0], yy + .002))), U + .72, U + .80, 'signbat')
        for e in (-1, 1):                                                                          # 날개문: 열린 것과 부러져 늘어진 것
            if (i == 0 and e < 0) or (i == 9 and e > 0): continue
            w = (.05, .05, .30, .07, .05, .05, .22, .05, .05, .05)[i] if e > 0 else .05
            with Tilt(x + e * .13, 14.6, U + .30, 0, 0 if (i, e) != (6, 1) else 38, 0): rbox('pipered', *sorted((0, e * w)), -.018, .018, 0, .56, .012, .006, 2, .5, bottom=True)
    for a, b in ((-24., -17.), (-15.3, -5.4), (5.2, 15.3), (17., 24.)): fence(a, 14.6, b, 14.6, U)
    with At(-17.05, 14.67, U, 68): fence(0, 0, 1.6, 0, 0)                                               # 열어 둔 비상문
    with At(17.03, 14.67, U, 118): fence(0, 0, 1.6, 0, 0)
    box('stain', -5.6, 5.6, 14.45, 14.75, CH - .75, CH - .69, .4); board('exit1', -8.6, 14.6, U + 2.32, 1.9, 180, hang=CH, n2='dirp'); board('dirp', 0, 14.55, U + 2.3, 2.6, 0, hang=CH, n2='exit2'); board('exit2', 8.6, 14.6, U + 2.32, 1.9, 180, hang=CH, n2='dirp')
    exitsign(-16.2, 14.6, CH - .5, 0, 'runl', True, CH); exitsign(16.2, 14.6, CH - .5, 0, 'run', True, CH)


def desk():
    """둥근 안내대"""
    x, y = 0., 10.2; r = 1.55; T = np.linspace(radians(-60), radians(240), 27)
    G = lambda pr, m, d=.9, f=False: patch(m, (lambda g: g[:, ::-1] if f else g)(np.array([[(x + cos(t) * q, y + sin(t) * q, U + z) for t in T] for q, z in pr])), None, d)
    G([(r - .04, 0), (r - .04, .10), (r, .11)], 'gran'); G([(r, .11), (r, 1.0), (r + .05, 1.02), (r + .055, 1.05), (r + .03, 1.075)], 'panel'); G([(r + .03, 1.075), (r - .38, 1.075), (r - .40, 1.06), (r - .40, 1.03)], 'gran'); G([(r - .40, 1.03), (r - .28, 1.02), (r - .28, 0.)], 'white')
    for t in (T[0], T[-1]): c, s = cos(t), sin(t); e = 1 if t == T[0] else -1; q = [(x + c * (r - .40), y + s * (r - .40), U), (x + c * (r - .004), y + s * (r - .004), U), (x + c * (r - .004), y + s * (r - .004), U + 1.07), (x + c * (r - .40), y + s * (r - .40), U + 1.07)]; quad('panel', *(q if e > 0 else q[::-1]), den=.6)
    board('info', 0, 10.2, U + 2.3, 1.1, 0, hang=CH); P('metal_stool_02', .3, 10.0, U, 40); P('Television_01', -.9, 10.9, U + 1.08, 140, .8); P('cardboard_box_01', .75, 9.95, U, 20); lamp(0, 10.2, U + 2.2, .5, .5, COOL, 12)


def band(n, x, w, r0, r1):
    """가게 간판: 셔터 집과 천장 사이 38cm 띠에 글자 줄만 넣는다. r0, r1 은 그림의 위와 아래를 자르는 자리"""
    u0, v0, u1, v1 = UV[n]; t, b = max(v0, v1), min(v0, v1); quad('signon', (x + w / 2, 7.012, U + 2.585), (x - w / 2, 7.012, U + 2.585), (x - w / 2, 7.012, U + 2.97), (x + w / 2, 7.012, U + 2.97), den=1.2, uv=(u0, t + (b - t) * r1, u1, t + (b - t) * r0))


def shops():
    """남쪽 가게 다섯 칸. 가운데 둘은 셔터가 들려 있고 사이 벽이 뚫려 있다"""
    for i, (a, b) in enumerate(SHOP):
        if i == 3: continue
        if i in (0, 4): shutter(a + .22, b - .22, 6.86, U, 2.2, 0, 1, .10 if i == 4 else 0); band('shop2', (a + b) / 2, 3.2, .24, .80) if i == 0 else sg('slip', ((a + b) / 2 + 1.3, 6.935), ((a + b) / 2 - 1.3, 6.935), U + 1.05, U + 1.607, 'sign'); continue
        E1('plain', (b - .1 if i == 2 else b, 1.4), (b - .1 if i == 2 else b, 6.8), U, U + 2.9, ()) if i == 2 else None; E1('plain', (a + .1, 6.8), (a + .1, 1.4), U, U + 2.9) if i == 1 else None; E1('plain', (a, 1.4), (b, 1.4), U, U + 2.9); down('cpan', a, b, 1.4, 6.8, U + 2.88, .7); Y.tiles('terr', a, b, 1.4, 6.9, cell=8, z=U)
        up = 2.2 if i == 1 else 2.35; shutter(a + .22, (a + 3.4) if i == 1 else b - .22, 6.86, U, 2.2, up - .16, 1); i == 1 and shutter(a + 3.5, b - .22, 6.86, U, 2.2, 0., 1, .05); band('shop1', (a + b) / 2, 2.76, .20, .85) if i == 1 else None
        tubes((a + b) / 2, 4.2, U + 2.88, i == 1, 90)
    # 두 가게 사이의 뚫린 벽
    x = -3.5; prof = [(1.4, 0), (3.0, 0), (3.05, .5), (3.09, .93), (3.17, 1.35), (3.19, 1.66), (3.38, 1.84), (3.52, 2.03), (3.88, 2.18), (4.21, 2.12), (4.38, 2.02), (4.72, 1.88), (4.83, 1.2), (4.94, .6), (5.0, 0), (6.8, 0)]; top = U + 2.9
    for (p, h0), (q, h1) in zip(prof[:-1], prof[1:]):
        z0, z1 = (U, U) if (p, q) in ((1.4, 3.0), (5.0, 6.8)) else (U + h0, U + h1)
        for e in (-1, 1): L = [(x + e * .09, p, z0), (x + e * .09, q, z1), (x + e * .09, q, top), (x + e * .09, p, top)]; quad('plain', *(L if e > 0 else L[::-1]), den=.8)
        if (p, q) not in ((1.4, 3.0), (5.0, 6.8)): L = [(x - .09, p, z0), (x + .09, p, z0), (x + .09, q, z1), (x - .09, q, z1)]; quad('brick', *(L[::-1]), den=.6)
    rubble(-3.5, 4.0, U, 26, 1.1, ('brick', 'brick', 'plain'), .22, 5)
    # 빵집: 진열대와 뒤 선반
    with At(-8., 3.6, U): rbox('white', -1.1, 1.1, -.35, .35, 0, .86, .03, .015, 3, .7); quad('glass', (-1.08, .33, .88), (.28, .33, .88), (.28, .2, 1.3), (-1.08, .2, 1.3), den=.4); box('stain', -1.1, .3, -.34, .22, 1.29, 1.32, .5); [box('stain', *u, -.34, .33, .86, 1.31, .4) for u in ((-1.1, -1.07), (.27, .30))]
    for q in (('steel_frame_shelves_01', -9.6, 1.85, 0, 0), ('steel_frame_shelves_01', -8.3, 1.85, 0, 0), ('plastic_crate_02', -9.7, 1.85, .73, 10), ('plastic_crate_02', -8.4, 1.85, .73, 80), ('cardboard_box_01', -9.4, 1.85, 1.32, 4), ('cardboard_box_01', -5.2, 1.9, 0, 20), ('cardboard_box_01', -5.2, 1.95, .34, 50), ('CashRegister_01', -7.32, 3.6, .87, 180), ('metal_stool_01', -6.4, 5.4, 0, 0), ('tool_cart', 2.6, 2.0, 0, 4), ('worn_metal_rack', -2.4, 1.9, 0, 0), ('worn_metal_rack', -.6, 1.9, 0, 0), ('cardboard_box_01', .9, 1.9, 0, 0), ('cardboard_box_01', 1.3, 2.3, 0, 40), ('old_military_crate', 1.6, 5.6, 0, 80), ('old_military_crate', 1.6, 5.6, .3, 86), ('trashbag', 2.8, 5.8, 0, 30), ('plastic_monobloc_chair_01', -1.4, 4.2, 0, 200)): P(q[0], q[1], q[2], U + q[3], q[4])
    zone('shop', -10.5, 3.4, 1.4, 6.8, 3., U, -4.5, 4.)
    # 나가는 곳 둘: 반쯤 들린 셔터와 거리로 오르는 계단
    for x0, x1, n in ((-24.1, -17.8, '1'), (17.8, 24.1, '2')):
        a, b = x0 + .1, x1 - .1; Y.tiles('terr', a - (.1 if n == '1' else 0), b, .5, 6.9, cell=8, z=U); E1('wtile', (a, 6.8 if n == '2' else 4.5), (a, -3.4), U, U + 5); E1('wtile', (b, -3.4), (b, 6.8), U, U + 5); down('cpan', a, b, 1.3, 6.8, U + 2.82); shutter(a, b, 1.35, U, 2.5, .85 if n == '2' else .62, 1, .0); quad('white', (b, 1.45, U + 2.8), (a, 1.45, U + 2.8), (a, 1.45, U + 2.9), (b, 1.45, U + 2.9), den=.3); stair(a, b, -2.2, U + 1.65, (10, .165), .30, .30, mid=False); quad('gran', (a, -3.4, U + 1.65), (b, -3.4, U + 1.65), (b, -2.218, U + 1.65), (a, -2.218, U + 1.65), den=.4); E1('wtile', (a, -3.4), (b, -3.4), U + 1.6, U + 5, den=.4); down('conc', a, b, -3.4, 1.4, U + 4.6, .3)
        lamp((a + b) / 2, -1.6, U + 4.4, 4., 2., (.62, .80, 1.), 150, .5); tubes((a + b) / 2 - 1.2, 4.2, U + 2.82, n == '2', 0); tubes((a + b) / 2 + 1.4, 4.2, U + 2.82, n == '1', 0); exitsign((a + b) / 2, 1.62, U + 2.68, 180, 'run'); board('exit' + n, (a + b) / 2, 7.16, U + 2.40, 2.2, 180, both=False, m='signon'); zone('exit' + n, a, b, .8, 6.9, 3., U)


def hallkit():
    """대합실의 세간"""
    for x in (4.3, 5.4, 6.5, 7.6, 8.7): tvm(x + .1, 7.38, U, 180)
    board('dirw', 21.4, 15.8, U + 2.32, 2.0, 90, hang=CH, n2='dirl'); board('dirl', -21.4, 16.4, U + 2.32, 2.0, -90, hang=CH, n2='dirw')
    for i, x in enumerate((-9.6, -8.5, -7.4, -6.3)): vending(x, 25.58, U, 0, 'vend' if i % 2 == 0 else 'vend2')
    lockers(8.6, 25.42, U, 0, 6, 3); lockers(11.2, 25.42, U, 0, 6, 4)
    for x, y, r in ((-8.2, 18.2, 0), (-8.2, 19.0, 180), (8.4, 19.6, 0), (-16.4, 9.6, 0), (-16.4, 10.4, 180), (14.6, 9.4, 0), (0., 18.4, 90), (.8, 18.4, 270)): bench(x, y, U, r)
    for a, n in ((-22.6, 'p1'), (-12.9, 'p4'), (-4.0, 'p2'), (4.0, 'p5'), (12.9, 'p3'), (22.4, 'p1')): poster(n, a, 25.998, U + .75, 0, 1.1)
    poster('w1', -24., 15.4, U + .9, 90, 2.4); poster('w2', 24., 20.4, U + .9, -90, 2.6); poster('p2', -24., 12.8, U + .75, 90, 1.1); hydrant(24.0, 22.9, U, -90); hydrant(-24., 8.2, U, 90)
    # 점자 블록: 나가는 곳에서 개찰구, 계단까지
    for q in ((20.85, 21.15, 6.9, 12.2), (4.62, 20.85, 12.55, 12.85), (20.85, 21.15, 12.2, 12.85), (-21.15, -20.85, 6.9, 12.85), (-20.85, -5.6, 12.55, 12.85), (-5.9, -5.6, 12.85, 13.1), (4.62, 4.92, 12.85, 13.4), (4.62, 4.92, 15.8, 23.6), (-16.95, 4.62, 23.6, 23.9), (4.92, 16.95, 23.6, 23.9), (-.15, .15, 23.9, 25.5), (-16.95, -16.65, 23.9, 25.5), (16.65, 16.95, 23.9, 25.5)): tact(*q, U)
    for a, b in ((-18.9, -14.7), (-1.85, 1.85), (14.7, 18.9)): tact(a, b, 25.5, 25.8, U)
    # 떨어진 천장판과 늘어진 전선
    R = np.random.RandomState(6)
    for cx, cy, r, _ in HOLES:
        for _ in range(int(r * 8)):
            x, y = cx + R.normal() * r * .6, cy + R.normal() * r * .55; h = R.rand() < .4
            if abs(y - 14.6) < 1.1 and abs(x) < 6: continue
            slab(x, y, U + .004 + R.uniform(0, .03), .58 * (1 if not h else R.uniform(.3, .7)), .58, R.uniform(-3, 3), R.uniform(-3, 3), R.uniform(0, 360))
        for _ in range(int(r * 2.4)):
            x, y = cx + R.uniform(-r, r) * .7, cy + R.uniform(-r, r) * .7; l = R.uniform(.4, 1.5); d = R.uniform(-.3, .3, 2); tube('rubber', [(x, y, 8.0), (x + d[0] * .3, y + d[1] * .3, 7.6), (x + d[0], y + d[1], 7.4 - l * .5), (x + d[0] * 1.1, y + d[1] * 1.3, 7.4 - l)], R.uniform(.005, .012), 5, .15)
        for k in range(3): a = k * 2.2 + cx; slab(cx + cos(a) * r * .86, cy + sin(a) * r * .78, CH - .26, .58, .58, 62 + 9 * k, 0, degrees(a) + 90)
        rubble(cx, cy, U, int(r * 9), r * 1.1, ('white', 'conc', 'white'), .16, int(cx * 3) % 50)
    box('duct', 9.2, 9.8, 16.2, 19.2, 7.0, 7.34, .4)
    with Tilt(12.4, 17.6, 6.55, 0, 33, 6): box('duct', -1.5, 1.5, -.33, .33, 0, .33, .5); box('duct', -1.52, -1.46, -.36, .36, -.03, .36, .3)
    for q in (('korean_fire_extinguisher_01', 23.6, 7.5, 0, 0), ('korean_fire_extinguisher_01', -5.9, 7.3, 0, 0), ('korean_fire_extinguisher_01', -13.8, 25.7, 0, 0), ('potted_plant_01', -23.4, 17.4, 0, 0), ('potted_plant_01', 23.4, 18.6, 0, 60), ('security_camera_01', -23.72, 25.62, 2.55, 100), ('security_camera_01', 23.72, 7.4, 2.55, 280), ('security_camera_02', -6., 25.80, 2.6, 0),
              ('concrete_road_barrier', 13.2, 22.6, 0, 6), ('concrete_road_barrier', -9.4, 16.9, 0, 88), ('concrete_road_barrier', 20.6, 17.4, 0, 94), ('wooden_crate_02', -14.4, 17.6, 0, 10), ('wooden_crate_02', -13.75, 17.7, 0, 4), ('wooden_crate_02', -14.1, 17.65, .46, 20), ('wooden_crate_02', 8.0, 10.6, 0, 88), ('wooden_crate_02', 8.0, 11.25, 0, 94), ('wooden_crate_02', 8.05, 10.9, .46, 80), ('old_military_crate', -21.4, 9.0, 0, 20), ('old_military_crate', -21.4, 9.0, .3, 30), ('hand_truck', 13.2, 7.5, 0, 180), ('cardboard_box_01', 12.2, 7.5, 0, 10), ('cardboard_box_01', 11.7, 7.55, 0, 50), ('cardboard_box_01', 12.2, 7.5, .34, 30), ('trashbag', -11.4, 10.3, 0, 20), ('trashbag', -22.9, 25.2, 0, 90), ('trashbag', -22.3, 25.4, 0, 200), ('vintage_suitcase', -7.6, 17.6, 0, 70), ('vintage_suitcase', .1, 20.4, 0, 20), ('Barrel_01', 22.8, 15.4, 0, 0)): P(q[0], q[1], q[2], U + q[3], q[4])
    clock(-8., 17.2, U + 2.45, 90, CH); clock(8., 12.6, U + 2.45, 90, CH); bin_(-10.6, 9.9, U); bin_(11.2, 9.5, U); bin_(-4.4, 25.7, U)
    V.bags(-17.6, 23., 4, 5, 6); V.bags(1.2, 22.7, -5, 4, 6); V.bags(-4.6, 17.2, 90, 4, 6)
    for k in range(len(PUT)):
        if PUT[k][0] == 'sandbag_01' and PUT[k][3] < 1.2: PUT[k] = (*PUT[k][:3], PUT[k][3] + U, *PUT[k][4:])
    for x, y, r in ((-23.98, 23.4, 90), (23.98, 15.4, -90), (23.98, 23.4, -90), (-23.98, 11.4, 90), (-10.4, 25.98, 0), (13.6, 25.98, 0), (-13.9, 25.98, 0), (-3.2, 7.02, 180), (11.2, 7.02, 180), (-17.95, 5.0, -90), (17.95, 5.0, 90)): red(x, y, U + 2.35, r)


def bags(x, y, z, r, n=5, rows=6):
    k = len(PUT); V.bags(x, y, r, n, rows); PUT[k:] = [(q[0], q[1], q[2], q[3] + z, *q[4:]) for q in PUT[k:]]
def props(z, *L): [P(q[0], q[1], q[2], z + q[3], q[4]) for q in L]


def cabinet(x, y, z, r=0, w=.8, h=2.0, d=.6, k=0):
    """배전반, 제어반"""
    with At(x, y, z, r):
        rbox('sdoor', -w / 2, w / 2, -d / 2, d / 2, .08, h, .015, .01, 2, .8); box('rubber', -w / 2, w / 2, -d / 2, d / 2, 0, .08, .3); box('sdoor', -w / 2 + .03, w / 2 - .03, -d / 2 - .014, -d / 2, .14, h - .05, .9); tube('stain', [(w / 2 - .09, -d / 2 - .03, h * .52), (w / 2 - .09, -d / 2 - .03, h * .62)], .011, 7, .3)
        for i in range(3): box('rubber', -w / 2 + .14 + i * .14, -w / 2 + .22 + i * .14, -d / 2 - .02, -d / 2 - .013, h - .30, h - .22, .3); revolve(('redlamp', 'tubeoff')[(i + k) % 2], -w / 2 + .18 + i * .14, -d / 2 - .02, [(.018, h - .38), (.018, h - .35), (0, h - .345)], 8, .2)
        for i in range(5): box('rubber', -w * .25, w * .25, -d / 2 - .017, -d / 2 - .013, .30 + i * .045, .32 + i * .045, .2)
        k % 2 == 0 and sg('high', (-.15, -d / 2 - .016), (.15, -d / 2 - .016), h * .66, h * .66 + .15)


def west():
    """역무실, 기계실, 뒤 복도"""
    H = U + 2.7; Y.tiles('lino', -36.1, -24.1, 15.9, 26.1, cell=6, z=U); Y.tiles('floor', -36.1, -24.1, 6.9, 15.9, cell=6, z=U); Y.tiles('lino', -39.1, -36.1, 4.5, 26.582, cell=8, z=U); Y.tiles('lino', -36.1, -24.1, 4.5, 6.9, cell=6, z=U)
    down('cpan', -36.1, -24.1, 15.9, 26.1, H); down('conc', -36.1, -24.1, 6.9, 15.9, U + 3.4, .4); down('cpan', -39.1, -36.1, 4.5, 26.4, H); down('cpan', -36.1, -24.1, 4.5, 6.9, H)
    W('plain', 'plain', (-36.1, 26.1), (-36.1, 6.9), U, U + 3.5, .16, [(18., 19.1, U, U + 2.12), (11.6, 12.7, U, U + 2.12)], both=(0, .08)); W('plain', 'plain', (-36.1, 6.9), (-24.1, 6.9), U, U + 3.5, .16, both=(.08, 0)); W('plain', 'plain', (-36.1, 15.9), (-24.1, 15.9), U, U + 3.5, .16, [(-33.8, -32.7, U, U + 2.12)])
    E1('plain', (-24.2, 26.02), (-36.02, 26.02), U, H); E1('plain', (-39., 26.4), (-39., 4.6), U, H); E1('plain', (-36.18, 26.05), (-36.18, 26.4), U, H); E1('plain', (-36.17, 26.4), (-36.6, 26.4), U, H + .05); E1('plain', (-39., 4.6), (-24.2, 4.6), U, H); W('plain', 'wtile', (-24.1, 4.5), (-24.1, 6.9), U, U + 3.4, .2, [(5.1, 6.2, U, U + 2.12)])
    for c, a, b in ((-36.1, 18., 19.1), (-36.1, 11.6, 12.7), (-24.1, 5.1, 6.2)): frame('x', c, a, b, U, 2.12, .16 if c < -30 else .2, 'sdoor')
    frame('y', 15.9, -33.8, -32.7, U, 2.12, .16, 'sdoor'); door(-24.24, 25.08, U, 188, label='staff'); door(-24.24, 9.62, U, 168, label='staff'); door(-36.22, 18.02, U, 172); door(-36.0, 12.68, U, 12, win=False); door(-24.24, 5.12, U, 170, win=False, label='staff'); sg('office', (-23.995, 23.9), (-23.995, 25.2), U + 2.24, U + 2.24 + 1.3 * .3125); sg('machine', (-23.995, 9.5), (-23.995, 10.8), U + 2.24, U + 2.24 + 1.3 * .3125)
    # 민원 창구: 유리와 턱
    for y in (19., 20.2, 21.4, 22.6): box('stain', -24.13, -24.07, y - .02, y + .02, U + 1., U + 2.2, .4)
    for a, b in ((19., 20.2), (21.4, 22.6)): quad('glass', (-24.1, a, U + 1.02), (-24.1, b, U + 1.02), (-24.1, b, U + 2.2), (-24.1, a, U + 2.2), den=.4)
    rbox('gran', -24.42, -23.78, 18.9, 22.7, U + .96, U + 1.0, .02, .01, 2, .8, bottom=True); board('info', -23.93, 20.8, U + 2.32, 1.3, 90, 'signon', .08, False)
    # 역무실 세간
    emlamp(-29.4, 20.4, H); emlamp(-37.6, 12.6, H, .6); litter(-35., -25., 17., 25., U, 40, 4)
    for x, y, r in ((-27.0, 20.6, 90), (-29.6, 21.6, 0), (-31.4, 21.6, 0)): P('metal_office_desk', x, y, U, r)
    props(U, ('GreenChair_01', -28.0, 20.4, 0, 80), ('GreenChair_01', -29.8, 22.7, 0, 200), ('SchoolChair_01', -31.6, 20.4, 0, 20), ('classic_laptop', -29.6, 21.5, .79, 180), ('desk_lamp_arm_01', -30.2, 21.7, .79, 40), ('steel_frame_shelves_01', -35.5, 23.6, 0, 90), ('steel_frame_shelves_01', -35.5, 24.8, 0, 90), ('cardboard_box_01', -35.5, 23.4, .73, 90), ('cardboard_box_01', -35.5, 24.6, .13, 84), ('cardboard_box_01', -35.5, 25.0, 1.32, 95), ('potted_plant_01', -32.6, 25.4, 0, 0), ('korean_fire_extinguisher_01', -24.7, 23.4, 0, 0), ('security_camera_01', -35.7, 16.3, 2.4, 45), ('plastic_monobloc_chair_01', -27.4, 17.4, 0, 150), ('trashbag', -34.8, 16.8, 0, 0), ('cardboard_box_01', -31.2, 21.7, .79, 12), ('metal_toolbox', -26.9, 21.3, .79, 80))
    box('stain', -31.4, -27.0, 25.60, 25.98, U + 1.2, U + 1.26, .5); [box('white', -31.3 + i * 1.08, -30.32 + i * 1.08, 25.78, 25.96, U + 1.32, U + 2.0, .5) for i in range(4)]
    for i in range(4): u = UV['cctv']; w = (u[2] - u[0]) / 4; a = -31.26 + i * 1.08; quad('signbat', (a, 25.775, U + 1.36), (a + .9, 25.775, U + 1.36), (a + .9, 25.775, U + 1.96), (a, 25.775, U + 1.96), den=.6, uv=(u[0] + w * i, u[1], u[0] + w * (i + 1), u[3]))
    lamp(-29.2, 25.5, U + 1.6, 3.8, .5, (.6, .9, 1.), 3, .5, (0, -1, 0)); rbox('sdoor', -31.4, -27.0, 25.1, 25.95, U, U + .82, .02, .01, 2, .7)
    for i in range(5): cabinet(-25.0 - i * .52, 16.32, U, 180, .5, 1.85, .5, 1)
    # 기계실: 배전반 두 줄과 배관
    for i in range(6): cabinet(-34.4 + i * .84, 7.42, U, 180, .8, 2.1, .7, i)
    for i in range(5): cabinet(-31.6 + i * .84, 11.0, U, 0, .8, 2.1, .7, i + 1)
    for i in range(3): cabinet(-29.9 + i * .84, 11.74, U, 180, .8, 2.1, .7, i)
    for i, (y, m, r) in enumerate(((13.4, 'pipe', .09), (13.75, 'pipered', .06), (14.05, 'pipe', .05), (14.4, 'duct', .16))): tube(m, [(-36., y, U + 2.9), (-24.2, y, U + 2.9)], r, 12, .4)
    for x in np.arange(-35, -24, 2.): beam('dsteel', (x, 13.2, U + 2.72), (x, 14.7, U + 2.72), .04, .04, .3); [tube('dsteel', [(x, y, U + 2.72), (x, y, U + 3.4)], .008, 5, .2) for y in (13.25, 14.65)]
    rbox('sdoor', -35.4, -33.6, 13.6, 15.0, U + .1, U + 1.5, .03, .02, 3, .7); [box('sdoor', -35.4 + .1 + i * .12, -35.4 + .13 + i * .12, 13.5, 15.1, U + .25, U + 1.35, .3) for i in range(14)]
    props(U, ('metal_tool_chest', -27.6, 15.3, 0, 180), ('metal_toolbox', -29.4, 14.9, 0, 30), ('utility_box_02', -24.6, 14.6, 0, 270), ('power_box_01', -24.22, 12.6, 1.3, 270), ('power_box_01', -24.22, 13.5, 1.3, 270), ('Barrel_02', -35.4, 9.6, 0, 0), ('barrel_03', -35.3, 10.3, 0, 90), ('korean_fire_extinguisher_01', -24.6, 11.2, 0, 0), ('steel_frame_shelves_01', -38.55, 8.4, 0, 90), ('cardboard_box_01', -38.55, 8.2, .73, 90), ('cardboard_box_01', -38.55, 8.6, .13, 94), ('hand_truck', -36.62, 14.6, 0, 270), ('trashbag', -38.4, 24.8, 0, 0), ('trashbag', -38.5, 24.2, 0, 120), ('wooden_crate_02', -31.6, 4.92, 0, 91), ('cardboard_box_01', -30.5, 4.95, 0, 20))
    tube('pipe', [(-38.86, 4.7, U + 2.45), (-38.86, 26.3, U + 2.45)], .05, 9, .3); tube('pipered', [(-38.84, 4.7, U + 2.28), (-38.84, 26.3, U + 2.28)], .035, 9, .3)
    for x, y, on, r in ((-27.2, 18.6, 1, 0), (-30.6, 18.6, 0, 0), (-34., 18.6, 1, 0), (-27.2, 23.2, 0, 0), (-30.6, 23.2, 1, 0), (-34., 23.2, 0, 0), (-37.6, 8.4, 1, 90), (-37.6, 14.4, 0, 90), (-37.6, 20.6, 1, 90), (-33.4, 5.75, 0, 0), (-28., 5.75, 1, 0)): tubes(x, y, H, bool(on), r)
    for x, y, on in ((-33., 9.2, 1), (-28., 9.2, 0), (-32.2, 13., 0), (-27.6, 13., 1)): tubes(x, y, U + 2.6, bool(on), 0, .8)
    for x, y, r in ((-35.98, 21.4, 90), (-24.24, 16.6, -90), (-30., 7.02, 180), (-38.96, 16., 90), (-38.96, 6., 90), (-36.22, 25.4, -90)): red(x, y, U + 2.3, r)
    exitsign(-37.6, 24.6, U + 2.45, 0, 'run'); exitsign(-25.4, 5.75, U + 2.45, 90, 'run', True); zone('office', -36., -24.2, 16., 26., 2.7, U, -28.4, 18.6); zone('machine', -36., -24.2, 7., 15.8, 3.3, U, -33., 12.6); zone('wcor', -39., -36.2, 4.6, 26.4, 2.7, U)


def toiletroom(x0, x1, y0, y1, man, flip):
    """화장실 한 칸. flip 이면 세면대가 위쪽"""
    H = U + 2.6; Y.tiles('mosa', x0 - .1, x1, y0 - .1, y1 + .1, cell=6, z=U); down('cpan', x0, x1, y0, y1, H)
    e = -1 if flip else 1; yb = y1 if flip else y0; Yd = lambda d: yb + e * d                       # 세면대 벽에서 잰 거리
    rbox('gran', x0 + 1.6, x0 + 4.8, *sorted((yb, Yd(.52))), U + .74, U + .84, .02, .012, 2, .9, bottom=True); box('stain', x0 + 1.58, x0 + 4.82, *sorted((yb, Yd(.014))), U + 1.03, U + 1.97, .4); box('mirr', x0 + 1.6, x0 + 4.8, *sorted((yb, Yd(.02))), U + 1.05, U + 1.95, .7)
    for i in range(3): x = x0 + 2.2 + i * 1.; P('metro_sink', x, Yd(.27), U + .955, 0 if flip else 180)
    # 칸막이 세 칸과 소변기
    n = 3; w = .98; xs = x1 - .12 - n * w; dep = 1.45; far = y0 if flip else y1; f2 = 1 if flip else -1; Z0, Z1 = U + .12, U + 2.0
    for i in range(n + 1): box('panel', xs + i * w - .015, xs + i * w + .015, *sorted((far + f2 * .02, far + f2 * dep)), Z0, Z1, .7); box('stain', xs + i * w - .02, xs + i * w + .02, *sorted((far + f2 * (dep - .02), far + f2 * (dep + .02))), U, Z1 + .03, .4)
    for i in range(n):
        a = (8, 74, 96)[i] if man else (92, 12, 60)[i]; P('metro_toilet', xs + (i + .5) * w, far + f2 * .42, U, 180 if flip else 0)
        with At(xs + i * w + .03, far + f2 * dep, 0, a if flip else -a): box('sdoor', 0, w - .32, -.015, .015, Z0, Z1, .8)
        box('panel', xs + (i + 1) * w - .27, xs + (i + 1) * w - .02, *sorted((far + f2 * (dep - .015), far + f2 * (dep + .015))), Z0, Z1, .6)
    box('stain', xs - .02, x1, *sorted((far + f2 * (dep - .02), far + f2 * (dep + .02))), Z1, Z1 + .04, .4)
    for i in range(3 if man else 0): x = x0 + 3.36 + i * .82; P('metro_urinal', x, far - .0, U + .32, 180 if flip else 0); rbox('stain', x - .05, x + .05, *sorted((far, far + f2 * .05)), U + 1.24, U + 1.36, .01, .006, 2, .4, bottom=True); tube('stain', [(x, far + f2 * .03, U + 1.08), (x, far + f2 * .03, U + 1.25)], .012, 7, .3)
    man and [box('panel', x0 + 2.94 + i * .82, x0 + 2.96 + i * .82, *sorted((far, far + f2 * .42)), U + .5, U + 1.35, .5) for i in range(4)]
    tubes(x0 + 2.6, (y0 + y1) / 2, H, man); tubes(x0 + 6.6, (y0 + y1) / 2, H, not man); red(x0 + 6, yb + e * .02, U + 2.2, 180 if not flip else 0)


def east():
    """보관함 마당과 화장실"""
    H = U + 2.9; Y.tiles('terr', 24.1, 33.1, 6.9, 15.1, cell=9, z=U); ceiling(24.2, 33., 7., 15., H, lambda x, y: hypot(x - 29.6, y - 9.4) < 1.1 or RS.rand() < .015); down('conc', 24.1, 33.1, 6.9, 15.1, H + .7, .3)
    E1('wtile', (24.2, 7.), (33., 7.), U, H + .7); W('wtile', 'plain', (33.1, 7.), (33.1, 26.1), U, H + .7, .2, [(10.6, 11.7, U, U + 2.12)]); W('wtile', 'wtile', (33.1, 15.1), (24.1, 15.1), U, H + .7, .2); frame('x', 33.1, 10.6, 11.7, U, 2.12, .2, 'sdoor'); door(33.22, 11.68, U, 10, win=False, label=None); sg('staff', (32.995, 10.5), (32.995, 9.7), U + 1.5, U + 1.767)
    sg('vent', (32.995, 11.8), (32.995, 10.5), U + 2.22, U + 2.22 + 1.3 * .3125)
    for i, x in enumerate((26., 28.55, 31.1)): lockers(x, 7.6 - .02, U, 180, 6, 7 + i)
    lockers(28., 10.75, U, 0, 6, 11); lockers(28., 11.88, U, 180, 6, 12); lockers(30.54, 10.75, U, 0, 6, 13); lockers(30.54, 11.88, U, 180, 6, 14); poster('w1', 28.4, 14.998, U + .8, 0, 2.5); poster('p4', 31.6, 14.998, U + .7, 0, 1.1); bench(26.6, 14.4, U, 0, 3)
    for x, y, on in ((26.4, 9.6, 1), (29.8, 9.3, 0), (31.6, 9.6, 1), (26.4, 13.2, 0), (30.4, 13.2, 1)): tubes(x, y, H, bool(on))
    props(U, ('trashbag', 32.4, 14.3, 0, 0), ('vintage_suitcase', 25.4, 11.9, 0, 80), ('vintage_suitcase', 31.6, 9.4, 0, 10), ('cardboard_box_01', 32.4, 8.6, 0, 30), ('wooden_crate_02', 25.2, 9.2, 0, 0)); rubble(29.6, 9.4, U, 12, .9, ('white', 'conc'), .15, 8)
    bin_(24.9, 7.7, U, 180); red(32.98, 13.4, U + 2.4, -90); red(24.22, 14.6, U + 2.4, 90); exitsign(28.4, 10.0, H - .3, 0, 'run', True, H); zone('lock', 24.2, 33., 7., 15., 2.9, U, 26.6, 10.4)
    # 화장실: 남자 y 15.2~20.6, 여자 y 20.8~26. 안쪽 벽이 무너져 이어진다
    toiletroom(24.2, 33., 15.2, 20.6, True, False); toiletroom(24.2, 33., 20.8, 26., False, True); E1('wtile', (33., 26.), (24.2, 26.), U, U + 2.8)
    y = 20.7; prof = [(24.2, 0), (25.3, 0), (25.33, .42), (25.35, .81), (25.41, 1.28), (25.43, 1.62), (25.55, 1.93), (25.71, 1.98), (25.94, 2.22), (26.30, 2.17), (26.47, 1.97), (26.62, 1.86), (26.68, 1.37), (26.71, .95), (26.78, .52), (26.8, 0), (33., 0)]
    for (p, h0), (q, h1) in zip(prof[:-1], prof[1:]):
        full = (p, q) in ((24.2, 25.3), (26.8, 33.)); z0, z1 = (U, U) if full else (U + h0, U + h1); 
        for e in (-1, 1): yy = y + e * .1; L = [(p, yy, z0), (q, yy, z1), (q, yy, U + 2.8), (p, yy, U + 2.8)]; quad('wtile', *(L if e < 0 else L[::-1]), den=.8)
        if not full: quad('brick', *[(p, y - .1, z0), (p, y + .1, z0), (q, y + .1, z1), (q, y - .1, z1)], den=.6)
    rubble(26., 20.9, U, 30, 1.2, ('brick', 'brick', 'wtile'), .2, 15)
    sg('man', (23.995, 17.6), (23.995, 17.25), U + 1.75, U + 2.1); sg('woman', (23.995, 23.85), (23.995, 23.5), U + 1.75, U + 2.1); door(24.24, 17.08, U, 8, win=False, m='sdoor'); door(24.24, 24.02, U, -6, win=False)
    zone('wc', 24.2, 33., 15.2, 26., 2.6, U, 26., 21.4)


def vent():
    """공조실: 큰 바람통과 송풍기. 뒤에 아래로 가는 계단"""
    H = U + 3.5; x0, x1, y0, y1 = 33.2, 44., 10., 26.; Y.tiles('floor', 33.1, x1 + .1, y0 - .1, 26.582, cell=6, z=U); down('conc', x0 - .1, x1, y0, y1 + .6, H, .4); E1('block', (x0, y0), (x1, y0), U, H); E1('block', (x1, y0), (x1, y1), U, H); E1('block', (x1, y1), (39.3, y1), U, H); E1('block', (36.7, y1), (x0, y1), U, H); quad('block', (36.7, y1, U + 2.6), (39.3, y1, U + 2.6), (39.3, y1, H), (36.7, y1, H), den=.6)
    # 공조기 두 대
    emlamp(38.4, 12.2, H, 1.2); emlamp(37.8, 24.6, H, .8)
    for x, y, l in ((41.6, 14.2, 5.), (36.2, 20.6, 4.2)):
        rbox('duct', x - 1.1, x + 1.1, y - l / 2, y + l / 2, U + .14, U + 2.05, .03, .02, 3, .9); box('dsteel', x - 1.12, x + 1.12, y - l / 2 - .02, y + l / 2 + .02, U, U + .14, .4)
        for e in (-1, 1):
            for i in range(int(l / 1.05)):
                c = y - l / 2 + .55 + i * 1.05; box('duct', *sorted((x + e * 1.1, x + e * 1.118)), c - .46, c + .46, U + .26, U + 1.92, .8); tube('stain', [(x + e * 1.14, c + .36, U + .95), (x + e * 1.14, c + .36, U + 1.15)], .012, 7, .3)
        box('duct', x - .7, x + .7, y - .7, y + .7, U + 2.05, U + 2.5, .5)
    # 바람통
    def duct(P_, w, h):
        for a, b in zip(P_[:-1], P_[1:]): a, b = np.array(a, float), np.array(b, float); n = np.linalg.norm(b - a); d = (b - a) / n; beamc('duct', a - d * w / 2, b + d * w / 2, w, h, .5); [beamc('duct', a + d * t, a + d * (t + .03), w + .06, h + .06, .3) for t in np.arange(.6, n, 1.2)]
    duct([(41.6, 14.2, U + 2.8), (41.6, 24.8, U + 2.8), (34.2, 24.8, U + 2.8)], .8, .6); duct([(36.2, 20.6, U + 2.8), (36.2, 11.2, U + 2.8), (40.4, 11.2, U + 2.8)], .7, .5)
    for q, m, r in (((33.5, 10.2, 33.5, 25.8), 'pipe', .07), ((33.75, 10.2, 33.75, 25.8), 'pipered', .05), ((43.8, 10.2, 43.8, 25.8), 'pipe', .09)): tube(m, [(q[0], q[1], U + 2.6), (q[2], q[3], U + 2.6)], r, 10, .3)
    # 송풍기 통
    prof = [(0, 0), (0, .20), (.0, .60), (.02, .66), (.07, .67), (.09, .62), (.55, .62), (.56, .66), (.61, .66), (.62, .62), (1.5, .62), (1.52, .67), (1.57, .66), (1.59, .60), (1.59, .20), (1.59, 0)]; patch('sdoor', np.array([[(38.9 + d, 17. + r_ * cos(t), U + .78 + r_ * sin(t)) for t in np.linspace(0, 2 * pi, 25)] for d, r_ in prof]), None, .7)
    for e, x in ((-1, 38.895), (1, 40.495)):                                                       # 바람 구멍의 철망
        patchd('rubber', [[(x, 17. + r_ * cos(t), U + .78 + r_ * sin(t)) for t in np.linspace(0, 2 * pi, 25)] for r_ in (.02, .54)], (e, 0, 0), None, .4); [patchd('stain', [[(x + e * .01, 17. + r_ * cos(t), U + .78 + r_ * sin(t)) for t in np.linspace(0, 2 * pi, 25)] for r_ in (q, q + .012)], (e, 0, 0), None, .3) for q in (.10, .19, .28, .37, .46, .54)]; [beam('stain', (x + e * .012, 17. - .54 * cos(a), U + .78 - .54 * sin(a)), (x + e * .012, 17. + .54 * cos(a), U + .78 + .54 * sin(a)), .02, .008, .3) for a in np.arange(0, pi, pi / 4)]
    [beamc('dsteel', (39.2 + i * .9, 16.4, U + .1), (39.2 + i * .9, 17.6, U + .1), .1, .2, .4) for i in range(2)]; rbox('sdoor', 39.4, 39.9, 16.8, 17.2, U + 1.38, U + 1.62, .03, .02, 2, .5)
    props(U, ('metal_tool_chest', 34.0, 14.2, 0, 90), ('Barrel_01', 43.3, 19.2, 0, 0), ('Barrel_02', 43.3, 19.9, 0, 60), ('metal_jerrycan', 42.8, 20.4, 0, 20), ('power_box_01', 33.32, 16.2, 1.3, 90), ('power_box_01', 33.32, 17.1, 1.3, 90), ('utility_box_01', 43.7, 11.0, 0, 270), ('portable_generator', 38.6, 13.4, 0, 20), ('metal_toolbox', 37.9, 14.4, 0, 60), ('cardboard_box_01', 34., 23.0, 0, 10), ('cardboard_box_01', 34.1, 23.4, 0, 80), ('korean_fire_extinguisher_01', 39.6, 25.6, 0, 0)); [cabinet(40.2 + i * .84, 25.6, U, 0, .8, 2.1, .7, i) for i in range(4)]
    for x, y, on in ((38.6, 12.6, 1), (38.9, 18.6, 1), (41.6, 20.4, 0), (38., 23.4, 1), (34.8, 13.6, 1)): tubes(x, y, U + 2.45, bool(on), 90, 1.0)
    red(33.32, 19., U + 2.3, 90); red(43.98, 16.6, U + 2.3, -90); red(37.8, 26.02, U + 2.75, 0); exitsign(37.8, 25.9, U + 2.45, 0, 'run'); zone('vent', x0, x1, y0, 26.6, 3.5, U, 38.9, 15.2)


def stairs_():
    """승강장으로 내려가는 계단 둘, 멈춘 에스컬레이터, 양 끝의 뒷계단"""
    S0 = 26.6
    for x0, x1, n in ((-19., -14.6, 'A'), (14.6, 19., 'B')):
        ye, f = stair(x0, x1, S0, U, (20, .165)); Y.tiles('terr', x0, x1, ye, 34.0, z=PF)
        E1('tileb', (x0, 34.), (x0, 26.2), PF, CH); E1('tileb', (x1, 26.2), (x1, 34.), PF, CH); soff('panel', x0, x1, 26.2, CH - .2, 27.6, CH - .2); soff('panel', x0, x1, 27.6, CH - .2, 34., CP)
        a = atan2(CH - .2 - CP, 6.4)
        for k, on in ((.22, 1), (.62, n == 'B')):
            yy = 27.6 + 6.4 * k; zz = CH - .2 - (CH - .2 - CP) * k
            with Tilt((x0 + x1) / 2, yy, zz, -degrees(a), 0, 0): tubes(0, 0, 0, bool(on))
        tact(x0 + .1, x1 - .1, ye + .3, ye + .6, PF); board('dirp', (x0 + x1) / 2, 25.94, U + 2.40, 2.6, 0, both=False); poster('p2' if n == 'A' else 'p3', x0, 29.6, 4.2, 90, .9); poster('p5' if n == 'A' else 'p1', x1, 29.6, 4.2, -90, .9); red(x0 + .01, 32.2, PF + 2.3, 90); red(x1 - .01, 27.4, U + 1.9, -90); zone('st' + n, x0, x1, 26.2, 34., 6.4, PF, None, 30.6)
    # 에스컬레이터: 디딤판 열일곱, 유리 난간, 고무 손잡이
    x0, x1, r, q = -1.95, -.25, .19412, .3362; ys = 27.35; bw = .31; a, b = x0 + bw, x1 - bw; Y_ = [25.9 + .0, ys]
    quad('esc', (a, 26.0, U + .005), (b, 26.0, U + .005), (b, ys, U + .005), (a, ys, U + .005), den=.8); y, z = ys, U
    for i in range(17):
        z -= r; quad('esc', (b, y, z), (a, y, z), (a, y - .02, z + r * .5), (b, y - .02, z + r * .5), den=.6); quad('esc', (b, y - .02, z + r * .5), (a, y - .02, z + r * .5), (a, y, z + r), (b, y, z + r), den=.6); e = y + (q if i < 16 else 34.0 - y); quad('esc', (a, y - .02, z), (b, y - .02, z), (b, e, z + (.0 if i < 16 else .004)), (a, e, z + (.0 if i < 16 else .004)), den=.9)
        for u in ((a, a + .035), (b - .035, b)): i < 16 and quad('tact', (u[0], y, z + .004), (u[1], y, z + .004), (u[1], e - .02, z + .004), (u[0], e - .02, z + .004), den=.3)
        y = e if i < 16 else y
    yl = ys + q * 16; K = [(26.05, U), (ys - .2, U), (yl, PF + .04), (33.9, PF)]
    for u0, u1 in ((x0, a), (b, x1)):
        for (p, zp), (s, zs) in zip(K[:-1], K[1:]):
            box_ = lambda c0, c1, h0, h1, m, d=.6: [quad(m, *v, den=d) for v in (((c1, p, zp + h0), (c1, s, zs + h0), (c1, s, zs + h1), (c1, p, zp + h1)), ((c0, s, zs + h0), (c0, p, zp + h0), (c0, p, zp + h1), (c0, s, zs + h1)), ((c0, p, zp + h1), (c1, p, zp + h1), (c1, s, zs + h1), (c0, s, zs + h1)))]; box_(u0, u1, -1.3, .33, 'stain'); m_ = (u0 + u1) / 2; quad('glass', (m_, p, zp + .33), (m_, s, zs + .33), (m_, s, zs + .86), (m_, p, zp + .86), den=.4)
        m_ = (u0 + u1) / 2; H = [(m_, p, zp + .90) for p, zp in K]; A = [(m_, 26.05 - .27 * sin(t), U + .63 + .27 * cos(t)) for t in np.linspace(0, pi, 8)][::-1]; B = [(m_, 33.9 + .27 * sin(t), PF + .63 + .27 * cos(t)) for t in np.linspace(0, pi, 8)]; tube('rubber', A[:-1] + H + B[1:], .038, 9, .4); L = [(m_, p[1], p[2] - .03) for p in A[:-1] + H + B[1:]]; tube('stain', L[7:-7], .02, 6, .3)
        [quad('glass', (m_, 26.05, U + .63), (m_, A[i + 1][1], A[i + 1][2]), (m_, A[i][1], A[i][2]), (m_, A[i][1], A[i][2]), den=.2) for i in range(7)]; [box('stain', u0, u1, *v, *w, .5) for v, w in (((25.95, 26.05), (U, U + .33)), ((33.9, 34.0), (PF, PF + .33)))]
    ye, f = stair(-.25, 1.95, S0, U, (20, .165), mid=False, lr=(0, 1)); Y.tiles('terr', -.25, 1.95, ye, 34.0, z=PF); E1('tileb', (-1.95, 34.), (-1.95, 26.2), PF, CH); E1('tileb', (1.95, 26.2), (1.95, 34.), PF, CH); soff('panel', -1.95, 1.95, 26.2, CH - .2, 27.6, CH - .2); soff('panel', -1.95, 1.95, 27.6, CH - .2, 34., CP)
    with Tilt(0, 29.4, CH - .2 - (CH - .2 - CP) * .28, -degrees(atan2(CH - .2 - CP, 6.4)), 0, 0): tubes(0, 0, 0, True)
    board('dirp', 0, 25.94, U + 2.40, 2.6, 0, both=False); red(1.94, 30.2, 5.2, -90); red(-1.94, 27.4, U + 1.9, 90); zone('esc', -1.95, 1.95, 26.2, 34., 6.4, PF, .8, 30.6)
    # 뒷계단: 복도와 공조실에서 선로 높이까지
    for x0, x1, n in ((-39., -36.6, 'w'), (36.7, 39.3, 'e')):
        ye, f = stair(x0, x1, S0, U, (26, .16923), .27, 1.2, mid=False, m='floor'); Y.tiles('floor', x0, x1, ye, 34.6, z=0.); m = 'plain' if n == 'w' else 'block'; E1(m, (x0, 34.6), (x0, 26. if n == 'e' else 26.4), 0, CH); E1(m, (x1, 26. if n == 'e' else 26.4), (x1, 34.6), 0, CH); soff('conc', x0, x1, 26.4, 7.1, 34.5, 2.9, .6); n == 'e' and soff('conc', x0, x1, 25.99, 7.0, 26.4, 7.1, .6)
        for k, on in ((.25, 1), (.8, 1)):
            with Tilt((x0 + x1) / 2, 26.4 + 8.1 * k, 7.1 - 4.2 * k, -degrees(atan2(4.2, 8.1)), 0, 0): tubes(0, 0, 0, bool(on))
        red(x0 + .01, 30.4, 4.6, 90); zone('bk' + n, x0, x1, 26.4, 34.5, 7.2, 0., None, 31.)


def patchd(m, G, d, mask=None, den=1.):
    """d 쪽을 보게 뒤집어 붙인다"""
    G = np.array(G, float); n = np.cross(G[1:, 1:] - G[:-1, :-1], G[1:, :-1] - G[:-1, 1:]).reshape(-1, 3).sum(0); f = n @ np.array(d, float) > 0; patch(m, G if f else G[:, ::-1], mask if mask is None or f else mask[:, ::-1], den)
YA, YB = 40.65, 43.40; YM = (YA + YB) / 2; CAR = (-27.15, -9.05, 9.05, 27.15); DR = (-6.6, -2.2, 2.2, 6.6); DOORS = [c + d for c in CAR for d in DR]
OPEN = 'oxoboxboxooxboxo'; FAR = (2, 6, 9, 13)                                                     # 승강장 쪽 문(o 열림, x 닫힘, b 부서짐)과 선로 쪽으로 열린 문
def platform():
    """승강장 73 x 6.6m"""
    a, b = -36.5, 36.5; Y.tiles('terr', a, b, 33.9, 40.6, cell=9.2, z=PF); ST = [(-19., -14.6), (-1.95, 1.95), (14.6, 19.)]
    W('wtile', 'plain', (a, 33.9), (b, 33.9), PF, CP + .7, .2, [(p, q, PF, PF + 2.75) for p, q in ST] + [(-12.2, -4.2, PF, PF + 2.6), (5., 6.1, PF, PF + 2.12), (6.7, 10.0, PF + .8, PF + 2.2), (10.6, 11.7, PF, PF + 2.12)]); [frame('y', 33.9, *q, PF, 2.75) for q in ST]; frame('y', 33.9, -12.2, -4.2, PF, 2.6); frame('y', 33.9, 5., 6.1, PF, 2.12); frame('y', 33.9, 10.6, 11.7, PF, 2.12); frame('y', 33.9, 6.7, 10., PF + .8, 1.4)
    dm = ((-24.6, 37.2, 1.6), (9.4, 37.0, 2.2), (30.4, 36.6, 1.3)); ceiling(a, b, 34., 40.3, CP, lambda x, y: any(hypot(x - p, (y - q) * 1.1) < r * (.7 + .6 * float(vn(x, y, 7))) for p, q, r in dm) or RS.rand() < .012); down('conc', a, b, 33.9, 40.56, CP + .7, .3)
    for y, r, m in ((34.8, .06, 'pipe'), (35.1, .04, 'pipered'), (38.9, .07, 'pipe')): tube(m, [(a, y, CP + .42), (b, y, CP + .42)], r, 9, .25)
    box('duct', a, b, 36.6, 37.3, CP + .22, CP + .56, .3)
    W('wtile', 'conc', (a, 40.6), (a, 33.9), 0., CP, .2, [(35.5, 36.7, PF, PF + 2.12)]); W('wtile', 'conc', (b, 33.9), (b, 40.6), 0., CP, .2, [(37.6, 38.8, PF, PF + 2.12)]); [box('conc', x - .1, x + .1, 40.59, 40.615, 0, CP + .02, .7, 'sb') for x in (a, b)]; frame('x', a, 35.5, 36.7, PF, 2.12, m='sdoor'); frame('x', b, 37.6, 38.8, PF, 2.12, m='sdoor'); door(a + .12, 36.68, PF, 60, 1.12, label='staff', win=False); door(b - .12, 37.62, PF, 196, 1.12, win=False, label='staff')
    for x in np.arange(-32, 33, 8.):
        if abs(x) != 0: column(x, 37.2, PF, CP, .36, 22, ({-24: 'p1', -8: 'p5', 8: 'p2', 24: 'p4'}.get(int(x)), -90, 1.7) if int(x) in (-24, -8, 8, 24) else None)
    k = 0
    for y in (35.5, 39.0):
        for x in np.arange(-34.2, 35, 3.6):
            k += 1
            if any(hypot(x - p, y - q) < r + .5 for p, q, r in dm): continue
            tubes(float(x), y, CP, lit(x, y, 40.), broke=k % 6 == 0)
    tact(a + .3, b - .3, 39.62, 39.92, PF)
    for d in DOORS: tact(d - .9, d + .9, 39.92, 40.22, PF)
    for x, y, r, n in ((-30., 34.7, 180, 4), (-22.2, 34.7, 180, 4), (-10.8, 31.4, 180, 3), (22.6, 34.7, 180, 4), (28.6, 34.7, 180, 4), (3.0, 34.7, 180, 2), (-28., 37.6, 0, 3), (16.2, 37.6, 0, 3), (16.2, 36.9, 180, 3)): bench(x, y, PF, r, n)
    for x, n, w in ((-33.6, 'p3', 1.1), (-26.2, 'p1', 1.1), (-12.9, 'p4', .9), (-3.2, 'p5', .9), (13.3, 'p2', .9), (20.4, 'p4', 1.1), (31.8, 'p1', 1.1), (34.4, 'p3', 1.1)): poster(n, x, 34.001, PF + .7, 180, w)
    for x in (-30., 25.6): quad('sign', (x + 1.6, 34.006, PF + 1.75), (x - 1.6, 34.006, PF + 1.75), (x - 1.6, 34.006, PF + 2.45), (x + 1.6, 34.006, PF + 2.45), den=1.1, uv=UV['name'])
    clock(-4., 36.4, PF + 2.5, 90, CP); clock(24., 38.6, PF + 2.5, 90, CP); bin_(-24.4, 34.35, PF, 180); bin_(26.0, 34.35, PF, 180); hydrant(-20.4, 34.0, PF, 180); hydrant(28.6 + 1.9, 34.0, PF, 180); vending(32.6, 34.44, PF, 180, 'vend')
    for x in (-20.4, 0., 20.4): board('name', x, 37.2, PF + 2.32, 2.4, 0, hang=CP)
    for x, r in ((-13.6, 0), (13.6, 0)): board('exit1' if x < 0 else 'exit2', x, 36.0, PF + 2.34, 1.5, 0, hang=CP, n2='exit1' if x < 0 else 'exit2')
    exitsign(-35.6, 36.1, PF + 2.5, 90, 'run', True, CP); exitsign(35.6, 38.2, PF + 2.5, 90, 'run', True, CP); exitsign(-16.8, 34.2, PF + 2.72, 180, 'run'); exitsign(16.8, 34.2, PF + 2.72, 180, 'runl'); exitsign(0, 34.2, PF + 2.72, 180, 'run')
    for x in (-34.9, -21.2, -8.2, 4.0, 20.9, 30.0): red(x, 34.012, PF + 2.35, 180)
    props(PF, ('trashbag', -34.8, 34.8, 0, 0), ('trashbag', -34.2, 34.6, 0, 100), ('korean_fire_extinguisher_01', -12.9, 34.3, 0, 180), ('korean_fire_extinguisher_01', 12.6, 34.3, 0, 180), ('vintage_suitcase', -29.2, 37.9, 0, 40), ('vintage_suitcase', 17.6, 38.6, 0, 100), ('security_camera_02', -3.2, 34.2, 2.6, 180), ('security_camera_02', 21.2, 34.2, 2.6, 180), ('concrete_road_barrier', -12.6, 37.8, 0, 92), ('concrete_road_barrier', 12.2, 36.2, 0, 84), ('wooden_crate_02', -20.2, 38.6, 0, 4), ('wooden_crate_02', -20.2, 38.6, .46, 12), ('wooden_crate_02', -19.5, 38.7, 0, 90), ('wooden_crate_02', 21.4, 38.6, 0, 88), ('wooden_crate_02', 21.4, 39.25, 0, 92), ('old_military_crate', 28.0, 38.4, 0, 14), ('old_military_crate', 28.0, 38.4, .3, 4), ('Barrel_01', 5.6, 38.6, 0, 0), ('street_rat', -31.4, 35.4, 0, 40), ('cardboard_box_01', -5.2, 36.4, 0, 30), ('cardboard_box_01', -5.7, 36.6, 0, 66)); bags(-3.6, 38.6, PF, 88, 4, 6); bags(3.4, 36.4, PF, 86, 4, 6); bags(-26.0, 35.8, PF, 4, 4, 6)
    for (p, q, r) in dm:
        for i in range(int(r * 7)): slab(p + RS.normal() * r * .6, q + RS.normal() * r * .5, PF + .004 + RS.uniform(0, .02), .58, .58 if i % 3 else .3, RS.uniform(-3, 3), RS.uniform(-3, 3), RS.uniform(0, 360))
        rubble(p, q, PF, int(r * 9), r * 1.2, ('white', 'conc'), .15, int(p) % 31); [slab(p + cos(i * 2.) * r * .85, q + sin(i * 2.) * r * .7, CP - .25, .58, .58, 64, 0, degrees(i * 2.) + 90) for i in range(3)]; [tube('rubber', [(p + .3 * i, q, CP + .5), (p + .3 * i + .1, q + .1, CP), (p + .3 * i + .25, q + .1, CP - .5 - .3 * i)], .008, 5, .2) for i in range(3)]
    [emlamp(x, 37.9, CP) for x in (-28.2, -12.3, 11.7, 27.9)]; litter(a + 1, b - 1, 34.4, 39.4, PF, 70, 3)
    zone('pw', -36.4, -1.9, 34., 40.4, 3., PF, -21., 36.); zone('pe', -1.9, 36.4, 34., 40.4, 3., PF, 13., 36.4)
    # 자판기 자리: 벽이 물러난 곳
    x0, x1, y0 = -12.4, -4.0, 30.6; Y.tiles('terr', x0, x1, y0, 33.9, z=PF); E1('wtile', (x0, 33.8), (x0, y0), PF, CP); E1('wtile', (x0, y0), (x1, y0), PF, CP); E1('wtile', (x1, y0), (x1, 33.8), PF, CP); down('cpan', x0, x1, y0, 33.8, PF + 2.8); [vending(-4.9 - i * 1.06, 31.0, PF, 180, 'vend' if i % 2 else 'vend2') for i in range(3)]; poster('w1', -10.4, 30.61, PF + .9, 180, 2.0); tubes(-6.4, 32.4, PF + 2.8, True); tubes(-10., 32.4, PF + 2.8, False); red(-12.38, 32.6, PF + 2.3, 90); bin_(-8.7, 30.9, PF, 180); zone('alc', x0, x1, y0, 33.8, 2.8, PF)
    # 고객 대기실: 유리벽, 난로와 의자
    x0, x1, y0 = 4.4, 12.4, 27.8; Y.tiles('lino', x0, x1, y0, 33.9, z=PF); E1('plain', (x0, 33.8), (x0, y0), PF, CP); E1('plain', (x0, y0), (x1, y0), PF, CP); E1('plain', (x1, y0), (x1, 33.8), PF, CP); down('cpan', x0, x1, y0, 33.8, PF + 2.8); [box('stain', x - .03, x + .03, 33.86, 33.94, PF + .8, PF + 2.2, .4) for x in (7.8, 8.9)]; quad('glass', (6.7, 33.9, PF + .82), (7.8, 33.9, PF + .82), (7.8, 33.9, PF + 2.2), (6.7, 33.9, PF + 2.2), den=.4); quad('glass', (8.9, 33.9, PF + .82), (10., 33.9, PF + .82), (10., 33.9, PF + 2.2), (8.9, 33.9, PF + 2.2), den=.4); door(5.02, 33.78, PF, 250); door(11.68, 33.78, PF, 280)
    bench(8.4, 28.4, PF, 180, 5); bench(4.95, 31.2, PF, 270, 4); bench(11.85, 31.2, PF, 90, 4); poster('p5', 8.4, 27.81, PF + 1.0, 180, .9); poster('p2', 10.4, 27.81, PF + 1.0, 180, .9); tubes(6.8, 30.6, PF + 2.8, False); tubes(10.2, 30.6, PF + 2.8, True); red(4.41, 29.2, PF + 2.3, 90); props(PF, ('Television_01', 5.0, 28.3, 0, 135), ('potted_plant_01', 11.8, 28.4, 0, 0), ('wooden_crate_02', 8.0, 31.0, 0, 10), ('cardboard_box_01', 8.7, 31.1, 0, 60), ('trashbag', 6.4, 28.5, 0, 0)); zone('wait', x0, x1, y0, 33.8, 2.8, PF)


def psd():
    """승강장 안전문"""
    y0, y1, z = 40.29, 40.51, PF; yc = (y0 + y1) / 2; a, b = -36.4, 36.4; box('stain', a, b, y0, y1, z + 2.14, z + 2.56, .7); box('panel', a, b, y0 + .04, y1 - .04, z + 2.56, CP, .5); box('stain', a, b, y0 - .015, y1 + .06, z - .02, z + .012, .4)
    for i, d in enumerate(DOORS):
        sg('psd' if i % 3 else 'psd2', (d - 1.5, y0 - .007), (d + 1.5, y0 - .007), z + 2.24, z + 2.404, 'sign' if i % 3 else 'signbat'); revolve('redlamp' if i % 4 == 0 else 'tubeoff', d, y0 - .03, [(.028, z + 2.44), (.028, z + 2.49), (0., z + 2.51)], 10, .2)
    X = [a] + [v for d in DOORS for v in (d - 1., d + 1.)] + [b]
    def pane(p, q, broken=0):
        """테 두른 유리. 아래는 스테인리스 판"""
        box('stain', p, q, yc - .03, yc + .03, z + .012, z + .30, .6); [box('stain', *u, yc - .03, yc + .03, z + .30, z + 2.14, .5, 'tb') for u in ((p, p + .055), (q - .055, q))]; box('stain', p + .055, q - .055, yc - .03, yc + .03, z + 2.07, z + 2.14, .4)
        if not broken: quad('glass', (p + .05, yc, z + .30), (q - .05, yc, z + .30), (q - .05, yc, z + 2.07), (p + .05, yc, z + 2.07), den=.4); box('white', p + .055, q - .055, yc - .004, yc + .004, z + 1.28, z + 1.33, .3)
        else:                                                                                      # 테에 남은 날카로운 조각
            R = np.random.RandomState(int(abs(p * 10))); w = q - p - .11; E = [(p + .055 + w * t, z + .30 if k == 0 else z + 2.07) for k in (0, 1) for t in np.linspace(0, 1, 8)]
            for k in range(2):
                for i in range(7): u, v = E[k * 8 + i], E[k * 8 + i + 1]; h = R.uniform(.05, .42) * (1 if k == 0 else -.8); c = (u[0] + (v[0] - u[0]) * R.uniform(.1, .9), yc, u[1] + h); L = ((u[0], yc, u[1]), (v[0], yc, v[1]), c, c); quad('glass', *(L if k == 0 else (L[1], L[0], c, c)), den=.2)
    for p, q in zip(X[::2], X[1::2]):
        [rbox('stain', *u, y0 + .01, y1 - .01, z, z + 2.14, .02, 0, 2, .7, top=False) for u in ((p, p + .11), (q - .11, q)) if q - p > .3]; n = 2 if q - p > 2 else 1; w = (q - p - .22) / n; [pane(p + .11 + w * k, p + .11 + w * (k + 1), 1 if (int(p) + k) % 9 == 4 else 0) for k in range(n)] if q - p > .5 else None
    for i, d in enumerate(DOORS):
        s = OPEN[i]
        if s == 'x': pane(d - 1., d); pane(d, d + 1.)
        if s == 'b': pane(d + .28, d + 1.24, 1)
    R = np.random.RandomState(8)
    for i, d in enumerate(DOORS):
        if OPEN[i] != 'b': continue
        for _ in range(60): x, y, l, t = d + R.normal() * .8, 40.0 + R.normal() * .45, R.uniform(.01, .05), R.uniform(0, 6.3); y = min(y, 40.27); quad('glass', *[(x + cos(t + k * 2.1) * l, y + sin(t + k * 2.1) * l, z + .012) for k in (0, 1, 2, 2)], den=.2)


def seatrow(x0, x1, w, e, z=PF):
    """긴 의자. w 는 벽의 y, e 는 방 안쪽"""
    n = max(1, round((x1 - x0) / .45)); st = (x1 - x0) / n; X = [x0 + st * (i + u) for i in range(n) for u in (0, .10, .5, .90)] + [x1]; seam = lambda i: .016 if i % 4 == 0 else .004 if i % 4 in (1, 3) else 0.
    pr = [(.012, .785), (.045, .805), (.085, .78), (.105, .68), (.128, .55), (.155, .465), (.22, .435), (.36, .432), (.43, .422), (.458, .392), (.445, .36)]
    patchd('seatc', [[(x, w + e * (d - (seam(i) if h > .47 else 0)), z + h - (seam(i) if h <= .47 else 0)) for i, x in enumerate(X)] for d, h in pr], (0, e, 1)); q = lambda *p: patchd('stain', p, (0, e, 0), None, .6); q([(x0, w + e * .445, z + .36), (x1, w + e * .445, z + .36)], [(x0, w + e * .40, z + .33), (x1, w + e * .40, z + .33)], [(x0, w + e * .37, z + .06), (x1, w + e * .37, z + .06)], [(x0, w + e * .37, z), (x1, w + e * .37, z)])
    for x, f in ((x0, -1), (x1, 1)):                                                               # 끝 칸막이와 기둥
        a = sorted((w + e * .02, w + e * .46)); box('panel', *sorted((x, x + f * .022)), *a, z + .10, z + 1.22, .7); rail([(x + f * .011, w + e * .03, z + 1.24), (x + f * .011, w + e * .44, z + 1.24), (x + f * .011, w + e * .47, z + 1.20), (x + f * .011, w + e * .47, z + .02)], .017, seg=8); tube('stain', [(x + f * .011, w + e * .47, z + 1.2), (x + f * .011, w + e * .50, z + 1.92)], .017, 8, .4)
    tube('stain', [(x0, w + e * .50, z + 1.92), (x1, w + e * .50, z + 1.92)], .016, 8, .4); m = int((x1 - x0) / .36); y = w + e * .50
    for i in range(m):
        x = x0 + .2 + (x1 - x0 - .4) * i / max(1, m - 1); s = RS.uniform(-.03, .03); zt, zb = z + 1.94, z + 1.62; c = (x + s, y, zb); [quad('strap', *q_, den=.2) for q_ in (((x - .016, y, zt), (x + .016, y, zt), (c[0] + .013, y, zb), (c[0] - .013, y, zb)), ((x + .016, y, zt), (x - .016, y, zt), (c[0] - .013, y, zb), (c[0] + .013, y, zb)))]; T = np.linspace(0, 2 * pi, 11); G = [[(c[0] + s * .3 + (.052 + .008 * cos(p)) * sin(t), y + .008 * sin(p), zb - .045 + (.052 + .008 * cos(p)) * cos(t)) for t in T] for p in np.linspace(0, 2 * pi, 6)]; patch('strap', np.array(G), None, .2)


ROOF = [(0, 3.12), (.012, 3.26), (.09, 3.45), (.30, 3.59), (.75, 3.68), (1.375, 3.71)]
def car(i, c):
    """전동차 한 칸 17.5 x 2.75m. 양 끝 칸에는 운전실이 있다"""
    a, b = c - 8.75, c + 8.75; cab = {0: -1, 3: 1}.get(i, 0); ia = a + (1.42 if cab < 0 else .06); ib = b - (1.42 if cab > 0 else .06); wa, wb = a + (.35 if cab < 0 else 0), b - (.35 if cab > 0 else 0); z = PF; D = [c + d for d in DR]
    win = [(D[k] + .95, D[k + 1] - .95, z + .82, z + 1.64) for k in range(3)] + ([(a + .35, D[0] - .95, z + .82, z + 1.64)] if cab >= 0 else [(a + .55, a + 1.25, z + .9, z + 1.64)]) + ([(D[3] + .95, b - .35, z + .82, z + 1.64)] if cab <= 0 else [(b - 1.25, b - .55, z + .9, z + 1.64)])
    dh = [(d - .65, d + .65, z, z + 1.96) for d in D]; W('trw', 'body', (wa, YA + .05), (wb, YA + .05), .93, 3.12, .10, dh + win, den=1.1, both=(.002, .002)); W('trw', 'body', (wb, YB - .05), (wa, YB - .05), .93, 3.12, .10, dh + win, den=1.1, both=(.002, .002))
    for y in (YA + .05, YB - .05):                                                                 # 창 유리와 고무 테
        for p, q, z0, z1 in win: quad('glass', (p, y, z0), (q, y, z0), (q, y, z1), (p, y, z1), den=.3); [box('rubber', *u, y - .056, y + .056, *v, .3) for u, v in (((p - .02, p + .012), (z0 - .02, z1 + .02)), ((q - .012, q + .02), (z0 - .02, z1 + .02)), ((p, q), (z0 - .02, z0 + .012)), ((p, q), (z1 - .012, z1 + .02)))]; q - p > 1.5 and box('rubber', p, q, y - .03, y + .03, z1 - .27, z1 - .24, .3)
    # 바닥, 천장, 지붕
    quad('trfl', (ia, YA + .02, z), (ib, YA + .02, z), (ib, YB - .02, z), (ia, YB - .02, z), den=1.1); X = np.linspace(ia, ib, 5); L = [(.10, 3.12), (.16, 3.19), (.34, 3.255), (.60, 3.285), (1.375, 3.29)]; L = L + [(2.75 - d, h) for d, h in L[-2::-1]]; patchd('trw', [[(x, YA + d, h) for x in X] for d, h in L], (0, 0, -1), None, 1.)
    fx = lambda y: .35 * ((y - YM) / 1.375) ** 2                                                    # 운전실 앞면이 둥글게 물러난 정도
    sl = lambda y, h: .42 * max(0, (h - 1.95) / 1.76) ** 1.25 * (1 - ((y - YM) / 1.375) ** 2); RP = [(YA + d, h) for d, h in ROOF] + [(YB - d, h) for d, h in ROOF[-2::-1]]
    ea = lambda y, h: a + (fx(y) + sl(y, h) if cab < 0 else 0); eb = lambda y, h: b - (fx(y) + sl(y, h) if cab > 0 else 0); patchd('body', [[(ea(y, h) + (eb(y, h) - ea(y, h)) * t, y, h) for t in np.linspace(0, 1, 9)] for y, h in RP], (0, 0, 1), None, .5)
    for q in (-4.4, 4.4): rbox('duct', c + q - 1.6, c + q + 1.6, YM - .85, YM + .85, 3.66, 3.95, .12, .06, 3, .5)
    # 끝벽: 다음 칸으로 가는 길
    for x, f in ((a, 1), (b, -1)):
        if (f > 0 and cab < 0) or (f < 0 and cab > 0): continue
        W('trw' if f < 0 else 'body', 'body' if f < 0 else 'trw', (x + f * .03, YA + .02), (x + f * .03, YB - .02), .93, 3.30, .06, [(YM - .5, YM + .5, z, z + 1.95)], den=.8); patchd('body', [[(x, y, min(3.30, h)) for y, h in RP], [(x, y, h) for y, h in RP]], (-f, 0, 0), None, .7)                 # 지붕 밑의 마구리
    # 등: 길게 이어진 두 줄, 가운데는 바람 나오는 틀
    for y in (YM - .68, YM + .68):
        n = 6; w = (ib - ia - .8) / n
        for k in range(n):
            p, q = ia + .4 + w * k + .03, ia + .4 + w * (k + 1) - .03; on = (i * 5 + k * 3 + (y > YM) * 2) % 9 != 4; m = 'cartube' if on else 'tubeoff'; patchd(m, [[(x, y + d, h) for x in (p, q)] for d, h in ((-.075, 3.292), (-.06, 3.262), (0, 3.25), (.06, 3.262), (.075, 3.292))], (0, 0, -1), None, .4); on and lamp((p + q) / 2, y, 3.23, q - p, .12, WARM, 15)
    emlamp(c - 4.4, YM - .36, 3.29, 1.4); emlamp(c + 4.4, YM + .36, 3.29, 1.4)
    box('stain', ia + .3, ib - .3, YM - .16, YM + .16, 3.255, 3.295, .5, 't'); [box('rubber', ia + .35, ib - .35, YM + d - .012, YM + d + .012, 3.250, 3.256, .15) for d in (-.10, -.05, 0, .05, .10)]
    # 의자, 문, 광고
    for w, e in ((YA + .10, 1), (YB - .10, -1)):
        S_ = [(D[k] + .78, D[k + 1] - .78) for k in range(3)] + ([(a + .16, D[0] - .78)] if cab >= 0 else []) + ([(D[3] + .78, b - .16)] if cab <= 0 else [])
        for p, q in S_: seatrow(p, q, w, e); s = lambda n, u, v: sg(n, *(((u, w + e * .004), (v, w + e * .004)) if e < 0 else ((v, w + e * .004), (u, w + e * .004))), z + 1.70, z + 1.70 + abs(v - u) * .1094); q - p > 1.6 and (s('route', (p + q) / 2 - .85, (p + q) / 2 + .85))
    for k, d in enumerate(D):
        j = i * 4 + k
        for y, op, e in ((YA + .05, OPEN[j] != 'x', 1), (YB - .05, j in FAR, -1)):
            box('stain', d - .65, d + .65, *((YA - .14, YA + .12) if e > 0 else (YB - .12, YB + .05)), z - .03, z + .004, .5); box('stain', d - .75, d + .75, *sorted((y - e * .0, y + e * .075)), z + 1.96, z + 2.03, .5)
            if op: [box('rubber', *sorted((d + f * .65, d + f * .60)), y - .02, y + .02, z, z + 1.96, .3) for f in (-1, 1)]; continue
            for f in (-1, 1):
                p, q = sorted((d + f * .004, d + f * .648)); u0, u1 = p + .14, q - .14; [box('stain', *u, y - .02, y + .02, *v, .7) for u, v in (((p, u0), (z + .004, z + 1.96)), ((u1, q), (z + .004, z + 1.96)), ((u0, u1), (z + .004, z + .95)), ((u0, u1), (z + 1.72, z + 1.96)))]; quad('glass', (u0, y, z + .95), (u1, y, z + .95), (u1, y, z + 1.72), (u0, y, z + 1.72), den=.3)
            box('rubber', d - .012, d + .012, y - .023, y + .023, z + .004, z + 1.96, .3)
    # 밑: 바퀴틀과 기계 상자
    box('rubber', a + .5, b - .5, YA + .10, YB - .10, .86, .94, .3); [quad('body', *q, den=.5) for q in (((wa, YA, .93), (wb, YA, .93), (wb, YA + .1, .84), (wa, YA + .1, .84))[::-1], ((wa, YB, .93), (wb, YB, .93), (wb, YB - .1, .84), (wa, YB - .1, .84)))]
    for q in (-6.1, 6.1):
        for y in (YM - .95, YM + .95): rbox('dsteel', c + q - 1.35, c + q + 1.35, y - .07, y + .07, .44, .70, .05, .03, 2, .4, bottom=True)
        rbox('dsteel', c + q - .28, c + q + .28, YM - 1., YM + 1., .46, .80, .04, .02, 2, .4)
        for dx in (-1.05, 1.05):
            tube('dsteel', [(c + q + dx, YM - .75, .57), (c + q + dx, YM + .75, .57)], .07, 8, .2)
            for y, f in ((YM - .7175, -1), (YM + .7175, 1)): T = np.linspace(0, 2 * pi, 19); G = [[(c + q + dx + r_ * cos(t), y + f * d, .57 + r_ * sin(t)) for t in T] for r_, d in ((.0, .03), (.30, .03), (.34, .06), (.42, .06), (.42, -.06), (.45, -.07), (.45, -.09), (.0, -.09))]; patch('dsteel', np.array(G)[:, ::f], None, .4)
    for p, q, m in ((-3.6, -1.9, 'dsteel'), (-1.6, .6, 'duct'), (.9, 2.2, 'dsteel'), (2.5, 3.8, 'duct')): rbox(m, c + p, c + q, YA + .16, YB - .16, .36, .87, .03, .02, 2, .5, bottom=True)
    litter(ia + .5, ib - .5, YM - .7, YM + .7, PF, 7, i + 60)
    if cab: cabend(a if cab < 0 else b, cab, ia if cab < 0 else ib, fx, sl)
    zone(f'car{i}', a + (1.4 if cab < 0 else 0), b - (1.4 if cab > 0 else 0), YA, YB, 2.2, PF)


def cabend(x, f, ix, fx, sl):
    """운전실과 앞 얼굴. f 는 앞쪽(±x)"""
    z = PF; W('trw', 'trw', (ix, YA + .08), (ix, YB - .08), .93, 3.30, .06, [(YM - .2, YM + .6, z + 1.0, z + 1.75)], den=.9); quad('glass', (ix, YM - .2, z + 1.), (ix, YM + .6, z + 1.), (ix, YM + .6, z + 1.75), (ix, YM - .2, z + 1.75), den=.3); [box('stain', ix - .04, ix + .04, y - .02, y + .02, z, z + 1.95, .4) for y in (YM - .35, YM + .75)]
    q = sorted((ix, x - f * .35)); quad('trfl', (q[0], YA + .1, z), (q[1], YA + .1, z), (q[1], YB - .1, z), (q[0], YB - .1, z), den=.5); rbox('rubber', *sorted((x - f * .38, x - f * .95)), YA + .2, YB - .2, z, z + .85, .06, .05, 3, .5); rbox('seatc', *sorted((x - f * 1.02, x - f * 1.36)), YM + .1, YM + .55, z + .3, z + .48, .04, .03, 2, .5)
    top = lambda y: float(np.interp(1.375 - abs(y - YM), *zip(*ROOF))); Ys = np.concatenate([np.linspace(YA, YA + .28, 4)[:-1], np.linspace(YA + .28, YB - .28, 9), np.linspace(YB - .28, YB, 4)[1:]]); Zs = [0, .16, .34, .362, .5, .66, .74, .745, .86, 1.]; H = lambda y, t: .86 + (top(y) - .86) * t
    G = np.array([[(x - f * (fx(y) + sl(y, H(y, t))), y, H(y, t)) for y in Ys] for t in Zs]); M = np.zeros((len(Zs) - 1, len(Ys) - 1), bool); M[3:6, 3:11] = True; patchd('body', G, (f, 0, 0), M, 1.); patchd('trw', G - [f * .010, 0, 0], (-f, 0, 0), M, .6); patchd('trw', [[(ix, y, 3.112), (x - f * (fx(y) + sl(y, 3.112) + .005), y, 3.112)] for y in np.linspace(YA + .05, YB - .05, 9)], (0, 0, -1), None, .5); patch('glass', G[3:7, 3:12], None, .4)
    E = [G[3, 3:12], G[6, 3:12], G[3:7, 3], G[3:7, 11]]; [tube('rubber', [p + [f * .004, 0, 0] for p in e], .018, 6, .3) for e in E]
    for s in (-1, 1):                                                                              # 앞등
        y = YM + s * .92; xx = x - f * (fx(y) + .0); K = [[(xx + f * d, y + (r * 1.5) * cos(t), 1.62 + r * sin(t)) for t in np.linspace(0, 2 * pi, 15)] for r, d in ((.10, -.05), (.10, .03), (.085, .035), (.08, .02))]; patchd('stain', K, (f, 0, 0), None, .5); quadm = 'cartube' if f > 0 else 'redlamp'; [quad(quadm, *(v if f > 0 else (v[1], v[0], v[2], v[2])), den=.2) for v in [((xx + f * .021, y + .12 * cos(t), 1.62 + .08 * sin(t)), (xx + f * .021, y + .12 * cos(t + .45), 1.62 + .08 * sin(t + .45)), (xx + f * .021, y, 1.62), (xx + f * .021, y, 1.62)) for t in np.linspace(0, 2 * pi, 15)[:-1]]]
        lamp(xx + f * .1, y, 1.62, .2, .15, (1., .93, .8) if f > 0 else RED, 26 if f > 0 else 2, 0 if f > 0 else .8, (f, 0, -.08))
    y0, y1 = (YM - .55, YM + .55) if f > 0 else (YM + .55, YM - .55); xs = x - f * (sl(YM, 3.36) - .012); sg('psd2', (xs, y0), (xs, y1), 3.33, 3.39, 'signbat'); rbox('dsteel', *sorted((x - f * .05, x + f * .28)), YM - .16, YM + .16, .58, .82, .03, .02, 2, .4, bottom=True)


def train():
    for i, c in enumerate(CAR): car(i, c)
    for a, b in ((CAR[k] + 8.75, CAR[k + 1] - 8.75) for k in range(3)):                             # 칸 사이의 주름막
        y0, y1, z0, z1 = YM - .5, YM + .5, PF, PF + 1.95; quad('duct', (a - .05, y0, z0 + .004), (b + .05, y0, z0 + .004), (b + .05, y1, z0 + .004), (a - .05, y1, z0 + .004), den=.7); n = 12; X = np.linspace(a, b, n + 1)
        ring = lambda o: [(y0 - o, z0), (y0 - o, z1 + o), (y1 + o, z1 + o), (y1 + o, z0)]
        for s, w in ((1, .0), (-1, .14)):
            G = []
            for k in range(4):
                p, q = ring(w)[k], ring(w + .07)[k]; G.append([(x, *(p if j % 2 == (s > 0) else q)) for j, x in enumerate(X)])
            for k in range(3): mid = ((-1, 0), (0, 1), (1, 0))[k]; patchd('rubber', [G[k], G[k + 1]], (0, -s * mid[0], -s * mid[1]), None, .5)
    for j in FAR:                                                                                  # 선로로 내려가는 대피 계단
        d = DOORS[j]; ye, f = stair(d - .58, d + .58, 43.46, PF, (6, .18333), .27, .27, mid=False, m='duct', hr=False)
        for e in (-1, 1): x = d + e * .60; quad('duct', *[(x, 43.46, PF + .02), (x, ye, .2), (x, ye, 0), (x, 43.46, 0)][::1 if e < 0 else -1], den=.5); quad('duct', *[(x - e * .02, 43.46, PF + .02), (x - e * .02, ye, .2), (x - e * .02, ye, 0), (x - e * .02, 43.46, 0)][::-1 if e < 0 else 1], den=.4); quad('duct', *[(x - e * .02, 43.46, PF + .02), (x, 43.46, PF + .02), (x, ye, .2), (x - e * .02, ye, .2)][::1 if e > 0 else -1], den=.4); rail([(x, 43.5, PF), (x, 43.5, PF + .95), (x, ye, 1.05), (x, ye, 0.)], .017)


COL_X = [x for x in range(-33, 34, 6)]
def track():
    """선로 두 줄과 터널. 서쪽은 방수문, 동쪽은 무너진 천장으로 막혔다"""
    a, b, y0, y1 = -45., 45., 40.6, 49.2; nx, ny = 60, 9; X, Y_ = np.meshgrid(np.linspace(a, b, nx + 1), np.linspace(y0, y1, ny + 1)); patch('ball', np.stack([X, Y_, .012 + (.022 * fb(X * .9, Y_ * .9, 5) + .016 * fb(X * 2.7, Y_ * 2.7, 6)) * np.clip(np.minimum(Y_ - y0, y1 - Y_) * 1.2, .1, 1)], -1), None, .85); [box('conc', x0_, x1_, 40.56, 40.68, -.08, .03, .5, 'b') for x0_, x1_ in ((a, -36.6), (36.6, b))]
    for yc, L in ((YM, (-45., -34.8)), (YM, (34.8, 45.)), (46.7, (-45., 45.))):
        for x in np.arange(L[0] + .3, L[1], .65): rbox('conc', x - .12, x + .12, yc - 1.2, yc + 1.2, -.08, .055, .03, .025, 2, .45)
    for yc in (YM, 46.7):
        for s in (-1, 1):
            y = yc + s * .7175
            for p, q in ((a, 0.), (0., b)): box('dsteel', p, q, y - .065, y + .065, .05, .068, .3, 'bew'); box('dsteel', p, q, y - .012, y + .012, .068, .15, .25, 'tbew'); box('stain', p, q, y - .035, y + .035, .145, .175, .35, 'ew')
            [box('dsteel', x - .05, x + .05, y - .11, y + .11, .055, .085, .2, 'b') for x in np.arange(a + .3, b, .65) if yc > 45 or abs(x) > 34.8]
    # 벽과 천장
    E1('conc', (a, 40.6), (-36.5, 40.6), 3.9, CT, den=.6); E1('conc', (36.5, 40.6), (b, 40.6), 3.9, CT, den=.6); E1('conc', (-36.5, 40.6), (36.5, 40.6), 0, PF, den=.4); box('conc', -36.6, 36.6, 40.50, 40.56, CP - .6, CT, .5, 'tew')
    DD = [(-37.6, -36.5), (-28.6, -27.5), (-2., -.9), (23.4, 24.5), (33., 34.1)]; W('tileb', 'conc', (b, 49.3), (a, 49.3), 0, CT, .2, [(p, q, 0, 2.12) for p, q in DD]); [frame('y', 49.3, p, q, 0, 2.12, m='sdoor') for p, q in DD]; [box('conc', p - .04, q + .04, 49.14, 49.30, -.08, .028, .6, 'b') for p, q in DD]; [door(p + .02, 49.42, 0, r, win=False, label='staff' if k % 2 else None) for k, ((p, q), r) in enumerate(zip(DD, (98, 70, 100, 82, 95)))]
    E1('conc', (a, 49.2), (a, 34.6), 0, CT, den=.7); E1('conc', (b, 34.6), (b, 49.2), 0, CT, den=.7); down('conc', a, b, y0 - .1, y1, CT, .5)
    for x in range(-42, 43, 6): rbox('conc', x - .3, x + .3, y0, y1, CT - .38, CT + .02, .03, .0, 1, .5, top=False, bottom=False); down('conc', x - .3, x + .3, y0, y1, CT - .38, .5)
    for x in COL_X:                                                                                # 두 선로 사이의 기둥
        rbox('conc', x - .46, x + .46, 44.06, 44.58, -.05, CT - .3, .12, 0, 4, 1., top=False); rbox('gran', x - .52, x + .52, 44.0, 44.64, -.05, .38, .14, .04, 4, .7); [box('tact', x - .475, x + .475, *sorted((yy, yy + e * .006)), 1.0, 1.14, .4) for yy, e in ((44.055, -1), (44.585, 1))]
    for x in (-39, -42, 39, 42): rbox('conc', x - .3, x + .3, 44.06, 44.58, -.05, CT - .3, .10, 0, 4, .8, top=False)
    # 머리 위의 전차선 막대
    for yc in (YM, 46.7):
        box('dsteel', a, 0, yc - .035, yc + .035, 4.72, 4.80, .2, 'ew'); box('dsteel', 0, b, yc - .035, yc + .035, 4.72, 4.80, .2, 'ew'); tube('strap', [(a, yc, 4.70), (b, yc, 4.70)], .008, 5, .1)
        for x in range(-42, 43, 6): revolve('pipered', x, yc, [(.03, 4.80), (.07, 4.82), (.035, 4.85), (.07, 4.88), (.035, 4.91), (.05, 4.94)], 10, .2)
    # 건너편 벽: 케이블 선반, 역 이름판, 광고, 터널 등
    for z in (3.45, 3.75, 4.05):
        [beam('dsteel', (x, 49.2, z), (x, 48.86, z), .035, .03, .2) for x in np.arange(-44, 45, 3.)]
        for k in range(3): r = (.032, .024, .038)[(k + int(z * 10)) % 3]; L = [(float(x), 48.92 + .095 * k, z + .015 + r + (.0 if j % 2 == 0 else -.018)) for j, x in enumerate(np.arange(-45, 45.1, 1.5 * 3))]; tube('rubber', L, r, 7, .15)
    E = [a] + [v for p, q in DD for v in (p - .22, q + .22)] + [b]
    for p, q in zip(E[::2], E[1::2]):                                                              # 문 앞에서는 배관이 바닥 밑으로 들어간다
        for r_, z, m, y in ((.055, .55, 'pipered', 49.06), (.04, .30, 'pipe', 49.08)): tube(m, [(p, y, -.05), (p, y, z), (q, y, z), (q, y, -.05)], r_, 9, .25)
        [box('dsteel', x - .02, x + .02, 48.98, 49.2, .2, .64, .2) for x in np.arange(p + .8, q, 3.4)]
    for x in (-19., 6., 29.): quad('signon', (x - 1.7, 49.15, 1.5), (x + 1.7, 49.15, 1.5), (x + 1.7, 49.15, 2.244), (x - 1.7, 49.15, 2.244), den=1., uv=UV['name']); [box('stain', *u, 49.13, 49.2, *v, .4) for u, v in (((x - 1.75, x + 1.75), (1.45, 1.5)), ((x - 1.75, x + 1.75), (2.244, 2.294)), ((x - 1.75, x - 1.7), (1.5, 2.244)), ((x + 1.7, x + 1.75), (1.5, 2.244)))]; lamp(x, 49.0, 1.85, 3., .6, COOL, 22, 0, (0, -1, 0))
    for x, n, w in ((-24., 'w1', 2.4), (-12.5, 'p5', 1.3), (-7., 'w2', 2.4), (13., 'p1', 1.3), (17., 'w1', 2.4)): poster(n, x, 49.2, 1.0, 0, w, n != 'w2')
    for k, x in enumerate(np.arange(-41.5, 43, 5.2)): tubes(float(x), 47.4, CT - .55, k % 4 != 1, 0, .55)
    for x, y, r in ((-40., 49.18, 0), (-22., 49.18, 0), (-10., 49.18, 0), (10.6, 49.18, 0), (26.6, 49.18, 0), (40., 49.18, 0)): red(x, y, 2.7, r)
    for x, nm in ((-32.4, 'runl'), (-4.4, 'run'), (20.6, 'run'), (37., 'runl')): exitsign(x, 49.14, 2.55, 0, nm)
    [emlamp(x, 45.4, CT, 1.6) for x in (-27., 3., 33.)]
    # 신호기
    rbox('rubber', -34.4, -34.0, 48.7, 49.0, 2.2, 3.1, .04, .03, 3, .5, bottom=True); tube('dsteel', [(-34.2, 48.95, 0), (-34.2, 48.95, 2.2)], .045, 9, .3)
    with Tilt(-34.4, 48.85, 2.85, 0, -90, 0): revolve('redlamp', 0, 0, [(.0, .02), (.085, .012), (.085, 0.)][::-1], 14, .3); revolve('tubeoff', -.4, 0, [(.085, 0.), (.085, .012), (0, .02)], 14, .3)
    lamp(-34.6, 48.85, 2.85, .15, .15, RED, 1.5, 1.5, (-1, 0, 0))
    # 서쪽 끝: 내려진 방수문
    for y, w in ((YM, 3.2), (46.75, 3.6)):
        rbox('sdoor', -44.6, -44.25, y - w / 2, y + w / 2, .0, 4.3, .03, .02, 2, .8); [box('sdoor', -44.25, -44.12, y - w / 2 + .1, y + w / 2 - .1, z, z + .12, .5) for z in (.3, 1.1, 1.9, 2.7, 3.5)]; [box('sdoor', -44.25, -44.12, y + d - .05, y + d + .05, .1, 4.2, .5) for d in (-1.1, 0, 1.1)]; box('dsteel', -44.8, -44.0, y - w / 2 - .25, y - w / 2, 0, CT, .5); box('dsteel', -44.8, -44.0, y + w / 2, y + w / 2 + .25, 0, CT, .5); sg('num', (-44.11, y - .5), (-44.11, y + .5), 1.35, 1.85)
        for i in range(8): box('tact' if i % 2 else 'rubber', -44.13, -44.115, y - w / 2 + .1 + i * (w - .2) / 8, y - w / 2 + .1 + (i + 1) * (w - .2) / 8, .32, .42, .3)
    # 동쪽 끝: 무너진 천장
    for x, y, rx, ry, h, k in ((44.2, 42.2, 4.2, 3.4, 3.4, 1), (44.4, 46.8, 4., 3.6, 3.0, 2), (41.6, 44.6, 2., 2.4, .8, 3)): V.mound(x, y, rx, ry, h, 'ball', 0, k, 34, 1.2, .62)
    RS.uniform(size=144); R = np.random.RandomState(77); hz = lambda x, y: max(h * max(0, 1 - hypot((x - a) / rx, (y - b) / ry)) ** 1.2 * (.38 + 1.24 * float(vn((x - a) / rx * 3 + a, (y - b) / ry * 3 + b, k))) for a, b, rx, ry, h, k in ((44.2, 42.2, 4.2, 3.4, 3.4, 1), (44.4, 46.8, 4., 3.6, 3.0, 2), (41.6, 44.6, 2., 2.4, .8, 3))); sl = lambda x, y: (degrees(atan2(hz(x, y + .2) - hz(x, y - .2), .4)) * .85, -degrees(atan2(hz(x + .2, y) - hz(x - .2, y), .4)) * .85)      # 비탈의 기울기
    for i in range(58):                                                                            # 더미 위에 얹힌 깨진 판. 큰 것부터 놓는다
        r = (.95, .70, .46, .30)[min(3, i // 9)] * R.uniform(.8, 1.15); x, y = R.uniform(40.9, 44.3), R.uniform(40.95, 48.4); h = hz(x, y)
        if h < .12 and r > .4: x += 1.6; h = hz(x, y)
        if hypot(x - 40.2, y - 45.4) < .9 + r: continue                                            # 적이 들어서는 자리
        t = min(.24, r * .42) * R.uniform(.75, 1.1); shard(x, y, h - t * .45, r, t, R, 20 if r < .6 else 13, 'conc', int(R.randint(2, 5)) if r > .55 else int(R.randint(0, 2)), sl(x, y))
    for i in range(170):                                                                           # 잔 조각
        x, y = 44.4 - abs(R.normal()) * 2.4, R.uniform(40.8, 48.6); l, w, h = R.uniform(.05, .24), R.uniform(.04, .17), R.uniform(.03, .11); k = len(S.Q)
        with Tilt(x, y, hz(x, y) - .004, *sl(x, y)), Tilt(0, 0, 0, R.uniform(-22, 22), R.uniform(-22, 22), R.uniform(0, 360)):
            box(('conc', 'conc', 'conc', 'brick', 'gran')[R.randint(5)], -l / 2, l / 2, -w / 2, w / 2, 0, h, .6); D = {}
            for j in range(k, len(S.Q)):
                for p in S.Q[j][1]: p += D.setdefault(tuple(np.round(p, 4)), R.uniform(-.2, .2, 3) * [l, w, h])
    rubble(41.4, 44.6, .02, 90, 5.2, ('conc', 'conc', 'brick'), .45, 9); [tube('dsteel', [(43. + RS.uniform(-1, 1), y, CT - .1), (42.6 + RS.uniform(-1, .5), y + RS.uniform(-.3, .3), CT - RS.uniform(.6, 1.6))], .011, 5, .2) for y in np.arange(41.2, 49., .35)]
    [zone(*q) for q in (('tw', -44.2, 0., 43.5, 49.2, 5., 0., -20., 46.6), ('te', 0., 44.4, 43.5, 49.2, 5., 0., 20., 46.6))]


def service():
    """선로 뒤의 관리 통로. 서쪽 전기실에서 동쪽 펌프실까지"""
    x0, x1, y0, y1, H = -31., 29.5, 49.4, 51.8, 2.9; Y.tiles('floor', -40.1, 39.1, 49.2, 54., [(-31., 29.5, 51.8, 54.)], cell=8, z=0.); down('conc', x0, x1, y0, y1, H, .6); E1('block', (x1, y1), (x0, y1), 0, H); W('block', 'block', (x0, y1 + 2.2), (x0, y0 - .1), 0, H, .2, [(50.1, 51.2, 0, 2.12)]); W('block', 'block', (x1, y0 - .1), (x1, y1 + 2.2), 0, H, .2, [(50.1, 51.2, 0, 2.12)]); frame('x', x0, 50.1, 51.2, 0, 2.12, m='sdoor'); frame('x', x1, 50.1, 51.2, 0, 2.12, m='sdoor'); door(x0 - .12, 51.18, 0, 186, win=False); door(x1 + .12, 50.12, 0, -8, win=False)
    for a, b in ((-40., -31.1), (29.6, 39.)): E1('block', (b, 53.9), (a, 53.9), 0, H); E1('block', (a, 53.9), (a, y0), 0, H) if a < 0 else E1('block', (b, y0), (b, 53.9), 0, H); down('conc', a, b, y0, 53.9, H, .6)
    for y, z, r, m in ((51.62, 2.6, .07, 'pipe'), (51.62, 2.42, .05, 'pipered'), (51.64, 2.28, .035, 'pipe'), (51.62, 2.10, .05, 'pipe')): tube(m, [(x0, y, z), (0, y, z), (x1, y, z)], r, 10, .35)
    for x in np.arange(-29, 29, 3.): beam('dsteel', (x, 51.8, 2.0), (x, 51.8, 2.72), .04, .03, .2, up=(0, 1, 0)); beam('dsteel', (x, 49.4, 2.5), (x, 49.75, 2.5), .035, .03, .2)
    for k in range(4): tube('rubber', [(x, 49.47 + .07 * k, 2.55 - (.015 if j % 2 else 0)) for j, x in enumerate(np.arange(x0, x1 + .1, 5.04))], .026, 7, .15)
    for x, k in ((-24., 1), (-16.6, 2), (-9.4, 0), (5.2, 3), (11.6, 1), (18.4, 2)): cabinet(x, 51.5, 0, 0, .7, 1.7, .4, k)
    for k, x in enumerate(np.arange(-28.5, 29, 5.2)): tubes(float(x), 50.7, H, k % 3 == 0)
    for x in (-26., -13., 2.6, 15., 27.): red(x, 49.41, 2.1, 180)
    [emlamp(x, 50.4, H, .7) for x in (-24.4, -8.8, 6.8, 22.4)]; exitsign(-20., 50.6, H - .2, 90, 'run', True); exitsign(9., 50.6, H - .2, 90, 'run', True); props(0, ('steel_frame_shelves_01', -20., 51.26, 0, 0), ('cardboard_box_01', -20.2, 51.26, .73, 0), ('metal_toolbox', -19.7, 51.26, 1.32, 10), ('Barrel_02', -5.4, 51.3, 0, 0), ('hand_truck', 8.2, 51.4, 0, 0), ('trashbag', 21.6, 51.2, 0, 0), ('trashbag', 22.2, 51.3, 0, 60), ('wooden_crate_02', -12.4, 51.46, 0, 92), ('korean_fire_extinguisher_01', -30.6, 51.5, 0, 0), ('plastic_crate_02', 13.4, 51.4, 0, 20))
    # 전기실
    emlamp(-35.4, 50.8, H, .7); emlamp(34.4, 50.8, H, .7)
    for i in range(6): cabinet(-39. + i * .92, 53.4, 0, 0, .88, 2.1, .7, i)
    for i in range(4): cabinet(-36.8 + i * .92, 51.4, 0, 0, .88, 2.1, .7, i + 1)
    tubes(-37.4, 50.6, H, True); tubes(-33.4, 52.4, H, True); red(-39.98, 50.6, 2.3, 90); exitsign(-36.6, 49.46, 2.42, 180, 'runl'); props(0, ('metal_tool_chest', -33.2, 53.4, 0, 0), ('power_box_01', -31.12, 52.6, 1.3, 270))
    # 펌프실
    for x in (32.4, 35.0):
        rbox('dsteel', x - .8, x + .8, 52.2, 53.2, 0, .22, .04, .03, 3, .6); G = [[(x - .55 + d, 52.7 + r * cos(t), .62 + r * sin(t)) for t in np.linspace(0, 2 * pi, 21)] for d, r in ((0, .0), (0, .26), (.06, .29), (.62, .29), (.66, .20), (.72, .20), (.74, .34), (.98, .34), (1.02, .30), (1.02, 0))]; patch('sdoor' if x < 34 else 'pipered', np.array(G), None, .7); tube('pipered', [(x + .36, 52.7, .9), (x + .36, 52.7, 2.5), (x + .36, 53.88, 2.5)], .09, 11, .5); revolve('dsteel', x + .36, 52.7, [(.09, 1.3), (.16, 1.3), (.16, 1.36), (.09, 1.36)], 14, .3); tube('pipe', [(x + .5, 52.7, .62), (x + 1.2, 52.7, .62), (x + 1.2, 53.9, .62)], .09, 11, .5)
    tubes(33.6, 51.0, H, True); tubes(37., 52.6, H, False); red(38.98, 51., 2.3, -90); props(0, ('Barrel_01', 38.4, 53.3, 0, 0), ('barrel_03', 30.3, 53.3, 0, 0), ('metal_jerrycan', 38.4, 52.4, 0, 40), ('worn_metal_rack', 38.5, 50.4, 0, 270)); zone('svc', x0, x1, y0, y1, 2.9, 0.); zone('elec', -40., -31.1, y0, 53.9, 2.9, 0.); zone('pump', 29.6, 39., y0, 53.9, 2.9, 0.)


def lower():
    """승강장 양 끝, 선로 높이의 작업 칸"""
    for a, b, s0, s1, w in ((-45., -36.6, -39., -36.6, 1), (36.6, 45., 36.7, 39.3, 0)):
        Y.tiles('floor', a, b, 34.5, 40.6, cell=8, z=.0); down('conc', a, b, 34.5, 40.6, 3.9, .6); m = 'block'
        (E1(m, (a, 34.6), (s0, 34.6), 0, 3.9) if w else E1(m, (s1, 34.6), (b, 34.6), 0, 3.9)); box('conc', s0, s1, 34.44, 34.6, 2.8, 3.95, .6, 'ewt'); w or E1(m, (a, 34.6), (s0, 34.6), 0, 3.9)
        for x in ((-44.6, -41.2) if w else (41.2, 44.6)): rbox('conc', x - .3, x + .3, 40.2, 40.7, -.02, 4., .06, 0, 3, .8, top=False)
        beam('conc', (a, 40.45, 3.72), (b, 40.45, 3.72), .5, .4, .5)
    with At(-36.6, 35.5, 0, 90): stair(0, 1.2, .0, PF, (7, .15714), .28, .28, mid=False, m='floor', hr=False)
    with At(36.6, 38.8, 0, -90): stair(0, 1.2, .0, PF, (7, .15714), .28, .28, mid=False, m='floor', hr=False)
    for f, y0 in ((-1, 35.5), (1, 37.6)):                                                          # 계단 옆면과 난간
        for y, e in ((y0, -1), (y0 + 1.2, 1)):
            for i in range(6): x = f * (36.6 + .28 * i); L = [(x, y, 0), (x + f * .28, y, 0), (x + f * .28, y, PF - .15714 * (i + 1)), (x, y, PF - .15714 * (i + 1))]; quad('conc', *(L if (e * f) < 0 else L[::-1]), den=.5)
            rail([(f * 36.64, y, PF - .1), (f * 36.64, y, PF + .95), (f * 38.3, y, .95), (f * 38.3, y, 0.)], .02)
    tubes(-41., 37.6, 3.6, True, 0, .3); tubes(41., 37.4, 3.6, False, 0, .3); tubes(-40.8, 39.6, 3.6, False, 0, .3); tubes(42., 36., 3.6, True, 0, .3); red(-44.98, 37.4, 2.4, 90); red(44.98, 37.4, 2.4, -90); red(-36.72, 38.8, 2.8, -90); red(36.62, 36.2, 2.8, 90)
    props(0, ('steel_frame_shelves_01', -44.6, 35.6, 0, 90), ('steel_frame_shelves_01', -44.6, 36.8, 0, 90), ('metal_toolbox', -44.6, 35.4, .73, 90), ('cardboard_box_01', -44.6, 36.9, .73, 90), ('metal_tool_chest', -40.2, 35.0, 0, 180), ('Barrel_02', -44.4, 39.3, 0, 0), ('wooden_crate_02', -39.6, 39.4, 0, 6), ('wooden_crate_02', -39.6, 39.4, .46, 14), ('plastic_monobloc_chair_01', -42.2, 36.4, 0, 30), ('wooden_crate_02', 43.8, 35.4, 0, 0), ('wooden_crate_02', 43.8, 35.4, .46, 8), ('wooden_crate_02', 43.1, 35.4, 0, 94), ('steel_frame_shelves_01', 44.6, 37.5, 0, 270), ('portable_generator', 40.4, 35.3, 0, 180), ('hand_truck', -41.2, 35.0, 0, 180), ('concrete_road_barrier', -40.2, YM, .06, 2), ('concrete_road_barrier', 38.6, YM, .06, -3)); [planks(x, 46.7, 2.5 if x > -30 else 2.9) for x in (-18., .4, 17.6, -40.2)]; bags(-18., 46.7, .213, 90, 4, 6); bags(.4, 46.7, .213, 90, 4, 6); bags(17.6, 46.7, .213, 90, 4, 6); bags(-40.2, 46.7, .213, 90, 5, 6)
    props(0, ('wooden_crate_02', -13., 45.2, .06, 96), ('wooden_crate_02', 11.4, 48.42, .02, 88), ('wooden_crate_02', 11.4, 48.42, .48, 94), ('old_military_crate', -28.6, 45.4, .06, 90), ('metal_jerrycan', -22.4, 48.6, .02, 30), ('Barrel_02', 30.6, 48.5, .02, 0), ('street_rat', -8.6, 48.7, .03, 200), ('street_rat', 9.4, 45.3, .06, 80), ('street_rat', -33.4, 50.2, 0, 0)); [P('old_tyre', 43.9, 36.4 + .02 * i, .085 + .17 * i, i * 40) for i in range(3)]
    zone('lw', -45., -36.6, 34.6, 43.5, 3.9, 0.); zone('le', 36.6, 45., 34.6, 43.5, 3.9, 0.)


SECT = [('stA', -19.2, -14.4, 26.1, 34, 0, 9), ('esc', -2.1, 2.1, 26.1, 34, 0, 9), ('stB', 14.4, 19.2, 26.1, 34, 0, 9), ('bkw', -45, -36.4, 26.4, 40.5, -1, 9), ('bke', 36.4, 46, 26.4, 40.5, -1, 9), ('off', -36.2, -24.1, 15.9, 26.2, 0, 9), ('mach', -36.2, -24.1, 4.4, 15.9, 0, 9), ('wcor', -39.2, -36.2, 4.4, 26.4, 0, 9), ('vent', 33.1, 46, 9.8, 26.6, 0, 9), ('lock', 24.1, 33.1, 6.8, 15.1, 0, 9), ('wc', 24.1, 33.1, 15.1, 26.2, 0, 9), ('ex1', -24.2, -17.7, -5, 6.9, 0, 11), ('ex2', 17.7, 24.2, -5, 6.9, 0, 11), ('shop', -17.7, 17.7, 0, 6.9, 0, 9), ('hw', -24.2, 0, 6.8, 26.2, 0, 9), ('he', 0, 24.2, 6.8, 26.2, 0, 9), ('back', 2.1, 14.4, 26.2, 33.9, 0, 9), ('back2', -14.4, -2.1, 26.2, 33.9, 0, 9), ('pw', -36.7, -12, 33.8, 40.62, .9, 5.5), ('pm', -12, 12, 33.8, 40.62, .9, 5.5), ('pe', 12, 36.7, 33.8, 40.62, .9, 5.5), ('tr0', -36.6, -18.1, 40.4, 43.46, .2, 4), ('tr1', -18.1, 0, 40.4, 43.46, .2, 4), ('tr2', 0, 18.1, 40.4, 43.46, .2, 4), ('tr3', 18.1, 36.6, 40.4, 43.46, .2, 4), ('svc', -41, 40, 49.31, 56, -1, 4), ('kw', -46, -15, 40, 49.5, -1, 6), ('km', -15, 15, 40, 49.5, -1, 6), ('ke', 15, 46, 40, 49.5, -1, 6)]
GRP = dict(stA='plat', esc='plat', stB='plat', bkw='low', bke='low', off='west', mach='west', wcor='west', vent='vent', lock='east', wc='east', ex1='hall', ex2='hall', shop='hall', hw='hall', he='hall', back='plat', back2='plat', pw='plat', pm='plat', pe='plat', tr0='train', tr1='train', tr2='train', tr3='train', svc='svc', kw='track', km='track', ke='track'); GN = sorted(set(GRP.values()))                                    # 그리기 호출을 줄이려고 큰 덩어리 열로 묶는다
def sector(c):
    for i, (_, a, b, p, q, z0, z1) in enumerate(SECT):
        if a <= c[0] < b and p <= c[1] < q and z0 <= c[2] < z1: return GN.index(GRP[SECT[i][0]])
    return GN.index(GRP[SECT[min(range(len(SECT)), key=lambda i: max(SECT[i][1] - c[0], 0, c[0] - SECT[i][2]) + max(SECT[i][3] - c[1], 0, c[1] - SECT[i][4]))][0]])


def settle(lib):
    """소품을 받침에 딱 앉힌다: 가장 낮은 점들에서 아래로 재어 뜬 만큼 내리고 묻힌 만큼 올린다. 벽에 붙은 것은 그대로 둔다"""
    from mathutils import Vector; from mathutils.bvhtree import BVHTree; hold = ('power_box_01', 'security_camera_01', 'security_camera_02', 'metro_urinal', 'metro_sink', 'sandbag_01'); Fs = [[tuple(p) for p in (q[:3] if np.linalg.norm(q[2] - q[3]) < 1e-6 else q)] for m, q, *_ in S.Q if m not in ('glass', 'strap', 'sign')]
    for m, G, M, _ in PT:
        if m in ('glass', 'strap'): continue
        Fs += [[tuple(G[a, b]), tuple(G[a, b + 1]), tuple(G[a + 1, b + 1]), tuple(G[a + 1, b])] for a in range(G.shape[0] - 1) for b in range(G.shape[1] - 1) if M is None or not M[a][b]]
    B = BVHTree.FromPolygons([p for f in Fs for p in f], [tuple(range(o, o + len(f))) for o, f in zip(np.r_[0, np.cumsum([len(f) for f in Fs])[:-1]].tolist(), Fs)]); done = []; n_ = 0; V_ = {}; D = Vector((0, 0, -1))
    for i in sorted(range(len(PUT)), key=lambda i: PUT[i][3]):
        n, x, y, z, r, s = PUT[i]
        if n not in lib or n == 'old_tyre': continue
        if n not in V_: b = lib[n].data; v = np.empty(len(b.vertices) * 3, np.float32); b.vertices.foreach_get('co', v); V_[n] = (v.reshape(-1, 3), [tuple(p.vertices) for p in b.polygons])
        v, f = V_[n]; c, q = cos(radians(r)), sin(radians(r)); w = np.stack([(v[:, 0] * c - v[:, 1] * q) * s + x, (v[:, 0] * q + v[:, 1] * c) * s + y, v[:, 2] * s + z], 1)
        if n not in hold:
            lo = w[w[:, 2] < w[:, 2].min() + .02]; lo = lo[np.random.RandomState(1).choice(len(lo), min(40, len(lo)), False)]; near = [t for t in done if abs(t[1] - x) < 1.6 and abs(t[2] - y) < 1.6]; g = []
            for p in lo: o = Vector((*p[:2], float(p[2]) + .12)); h = [t for t in [B.ray_cast(o, D, 2.)[3]] + [t[0].ray_cast(o, D, 2.)[3] for t in near] if t is not None]; h and g.append(min(h) - .12)
            d = min(g) if g else 0.
            if -.12 < d < .3 and abs(d) > .002: w[:, 2] -= d; PUT[i] = (n, x, y, z - d, r, s); n_ += 1
        done.append((BVHTree.FromPolygons(w.tolist(), f), x, y))
    print('자리를 맞춘 소품', n_, '/', len(PUT), flush=True)
def planks(x, y, l=2.5, n=5):
    """선로 위에 가로놓은 널판"""
    for i in range(n): u = x + (i - (n - 1) / 2) * .215; e = .05 * ((i * 7) % 3 - 1); box('wood', u - .10, u + .10, y - l / 2 + e, y + l / 2 + e, .176, .214, .7)
def building(): hall(); west(); east(); vent(); stairs_(); platform(); psd(); train(); track(); service(); lower()
def assemble(lib_path, out_path, size=4096):
    bpy.ops.wm.open_mainfile(filepath=lib_path); lib = {o.name: o for o in bpy.data.objects}; PT.clear(); building(); S.Q[:] = [q for q in S.Q if max(np.linalg.norm(q[1][1] - q[1][0]), np.linalg.norm(q[1][2] - q[1][3])) > 1e-5 and max(np.linalg.norm(q[1][3] - q[1][0]), np.linalg.norm(q[1][2] - q[1][1])) > 1e-5]; R = []; AL = dict(tubeoff='white', trim='gran', cer='white'); S.Q[:] = [(AL.get(q[0], q[0]), *q[1:]) for q in S.Q]                        # 비슷한 재질은 합쳐 그리기 호출을 줄인다
    for p in PT: p[0] = AL.get(p[0], p[0])
    for i, (m, v, den, uv) in enumerate(S.Q): a, b, c, d = v; R.append([max(np.linalg.norm(b - a), np.linalg.norm(c - d)) * den, max(np.linalg.norm(d - a), np.linalg.norm(c - b)) * den, 'q', i])
    CU = []
    for i, (m, G, M, den) in enumerate(PT): du = np.linalg.norm(np.diff(G, axis=1), axis=2).max(0); dv = np.linalg.norm(np.diff(G, axis=0), axis=2).max(1); u, w = np.r_[0, np.cumsum(du)], np.r_[0, np.cumsum(dv)]; CU.append((u / max(u[-1], 1e-6), w / max(w[-1], 1e-6), u, w)); R.append([u[-1] * den, w[-1] * den, 'p', i])
    area = {}
    for w, h, q, i in R: m = (S.Q if q == 'q' else PT)[i][0]; area[m] = area.get(m, 0) + w * h
    print('넓이', {k: round(v) for k, v in sorted(area.items(), key=lambda t: -t[1])[:14]}, round(sum(area.values())), flush=True)
    def fit(k, pad=2):
        """빈 네모 목록에서 높이가 가장 딱 맞는 곳에 넣고, 남은 자리를 다시 둘로 쪼갠다"""
        W_ = np.array([(max(w, h), min(w, h)) for w, h, *_ in R]) * k; W_ = np.clip(np.round(W_), 2, size - 4).astype(int) + pad; od = np.lexsort((-W_[:, 0], -W_[:, 1])); at = {}; C = 60000; X, Y_, FW, FH = (np.zeros(C, np.int64) for _ in range(4)); FW[0] = FH[0] = size; n = 1; bad = np.int64(1 << 40)
        for i in od:
            w, h = W_[i]; ok = (FW[:n] >= w) & (FH[:n] >= h)
            if not ok.any(): return None
            j = int(np.argmin(np.where(ok, (FH[:n] - h) * 8192 + FW[:n] - w, bad))); x, y, fw, fh = int(X[j]), int(Y_[j]), int(FW[j]), int(FH[j]); a, b, q, t = R[i]; at[q, t] = (x + pad / 2, y + pad / 2, w - pad, h - pad, bool(b > a)); r1, r2 = (x + w, y, fw - w, h), (x, y + h, fw, fh - h)
            X[j], Y_[j], FW[j], FH[j] = r1
            if min(r2[2:]) > pad + 1: X[n], Y_[n], FW[n], FH[n] = r2; n += 1
            if min(r1[2:]) <= pad + 1: n -= 1; X[j], Y_[j], FW[j], FH[j] = X[n], Y_[n], FW[n], FH[n]
        return at
    lo, hi = 3., 60.
    for _ in range(9): mid = (lo + hi) / 2; lo, hi = (mid, hi) if fit(mid) else (lo, mid)
    at = fit(lo); print('네모', len(S.Q), '판', len(PT), '칸', sum((g.shape[0] - 1) * (g.shape[1] - 1) for _, g, _, _ in PT), '소품', len(PUT), '빛', len(S.LIGHTS), '구역', len(ZONES), '빛 지도 1m 당 칸', round(lo, 1), flush=True)
    LONG = {'stain', 'strap', 'seatc', 'esc', 'duct', 'dsteel', 'rubber', 'pipe', 'pipered', 'cer', 'tubeon', 'tubeoff', 'cartube', 'redlamp'}; v_, F, MI, U0, U1, IS, N0, SE = [], [], [], [], [], [], [], []                                   # LONG: 무늬가 물건의 길이를 따라간다
    world = lambda p, ax: (p[0], p[1]) if ax == 2 else (p[1], p[2]) if ax == 0 else (p[0], p[2]); lm = lambda r, u, w: ((r[0] + .5 + (w if r[4] else u) * (r[2] - 1)) / size, (r[1] + .5 + (u if r[4] else w) * (r[3] - 1)) / size)
    WIDE = {'wtile', 'tileb', 'terr', 'conc', 'plain', 'cpan', 'floor', 'block', 'lino', 'mosa', 'trw', 'body', 'panel', 'trfl'}
    for i, (m, q, den, uv) in enumerate(S.Q):
        if m in WIDE and np.linalg.norm(q[2] - q[3]) > .25 and np.linalg.norm(q[1] - q[0]) > .25 and np.linalg.norm(q[3] - q[0]) > .25 and np.linalg.norm(q[2] - q[1]) > .25:       # 이음매에서 한 점씩 새지 않게 넓은 면은 2.5mm 씩 겹친다
            ex, ey = q[1] - q[0], q[3] - q[0]; ex, ey = ex / np.linalg.norm(ex) * .0025, ey / np.linalg.norm(ey) * .0025; q = [q[0] - ex - ey, q[1] + ex - ey, q[2] + ex + ey, q[3] - ex + ey]
        k = len(v_); tri = np.linalg.norm(q[2] - q[3]) < 1e-6; n = np.cross(q[1] - q[0], q[2] - q[0]); l = np.linalg.norm(n)
        if l < 1e-9: continue
        n = n / l; a = q[1] - q[0]; e = a / (np.linalg.norm(a) + 1e-12); r = 3 if tri else 4; v_ += [tuple(p) for p in q[:r]]; F.append(tuple(range(k, k + r))); MI.append(S.MATS.index(m)); IS.append(i); SE.append(sector(sum(q) / 4)); N0 += [n] * r; ax = int(np.argmax(np.abs(n)))
        if uv is not None: x0, y0, x1, y1 = uv; T = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; T = [T[0], T[1], ((x0 + x1) / 2, y1)] if tri else T; T = [(a_ * 16, 16 - b_ * 16) for a_, b_ in T]                          # 16배로 적어 두면 자리가 정밀하게 담긴다. 그림은 위에서부터 센다
        elif m in LONG: s = np.linalg.norm(q[1] - q[0]) >= np.linalg.norm(q[3] - q[0]); g = np.cross(n, e); T = [((p - q[0]) @ (e if s else g) + (i * .37) % 3, (p - q[0]) @ (g if s else e) + (i * .73) % 3) for p in q]
        else: T = [world(p, ax) for p in q]
        U0 += T[:r]; U1 += [lm(at['q', i], u, w) for u, w in ((0, 0), (1, 0), (1, 1), (0, 1))][:r]
    nq = len(S.Q)
    for i, (m, G, M, den) in enumerate(PT):
        cu, cv, lu, lv = CU[i]; r = at['p', i]; mi = S.MATS.index(m)
        for a in range(G.shape[0] - 1):
            for b in range(G.shape[1] - 1):
                if M is not None and M[a][b]: continue
                q = [G[a, b], G[a, b + 1], G[a + 1, b + 1], G[a + 1, b]]; uv = [(cu[b], cv[a]), (cu[b + 1], cv[a]), (cu[b + 1], cv[a + 1]), (cu[b], cv[a + 1])]; lc = [(lu[b], lv[a]), (lu[b + 1], lv[a]), (lu[b + 1], lv[a + 1]), (lu[b], lv[a + 1])]; keep = [j for j in range(4) if np.linalg.norm(q[j] - q[j - 1]) > 2e-4]
                if len(keep) < 3: continue
                n = np.cross(q[2] - q[0], q[3] - q[1]); l = np.linalg.norm(n)
                if l < 1e-9: continue
                n = n / l; ax = int(np.argmax(np.abs(n))); k = len(v_); v_ += [tuple(q[j]) for j in keep]; F.append(tuple(range(k, k + len(keep)))); MI.append(mi); IS.append(nq + i); SE.append(sector(sum(q) / 4)); N0 += [n * min(l, 1.)] * len(keep); U0 += [lc[j] if m in LONG or m in ('panel', 'white') else world(q[j], ax) for j in keep]; U1 += [lm(r, *uv[j]) for j in keep]
    P_, N0 = np.array(v_), np.array(N0); key = np.round(P_ * 800).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1); od = np.argsort(inv, kind='stable'); cut = np.r_[0, np.nonzero(np.diff(inv[od]))[0] + 1, len(od)]; un = N0 / (np.linalg.norm(N0, axis=1, keepdims=True) + 1e-12); NS = un.copy()
    for a, b in zip(cut[:-1], cut[1:]):                                                             # 매끈한 음영: 꺾임이 53도 아래면 법선을 섞는다
        if b - a < 2 or b - a > 60: continue
        g = od[a:b]; w = (un[g] @ un[g].T) > .6; s = w @ N0[g]; NS[g] = s / (np.linalg.norm(s, axis=1, keepdims=True) + 1e-12)
    me = bpy.data.meshes.new('arch'); me.from_pydata(v_, [], F); o = bpy.data.objects.new('arch', me); bpy.context.scene.collection.objects.link(o); [me.materials.append(bpy.data.materials.new('ARC-' + m)) for m in S.MATS]; me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', [True] * len(F))
    for nm, u in (('UVMap', U0), ('LM', U1)): a = me.uv_layers.new(name=nm); a.data.foreach_set('uv', np.array(u, np.float32).ravel())
    for nm, u in (('isl', IS), ('sec', SE)): a = me.attributes.new(nm, 'INT', 'FACE'); a.data.foreach_set('value', u)
    me.normals_split_custom_set([tuple(n) for n in NS]); miss = {n for n, *_ in PUT} - set(lib); miss and print('없는 소품', miss); PUT[:] = [p for p in PUT if p[0] in lib]; settle(lib)
    for i, (n, x, y, z, r, s) in enumerate(PUT):
        b = lib[n]; q = bpy.data.objects.new(f'P{i:03d}-{n}', b.data); bpy.context.scene.collection.objects.link(q); c = Matrix.Rotation(radians(90), 4, 'X') @ Matrix.Translation((0, 0, -max(v[2] for v in b.bound_box) / 2)) if n == 'old_tyre' else Matrix.Identity(4); q.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(r), 4, 'Z') @ Matrix.Scale(s, 4) @ c
    for b in lib.values(): b.hide_render = True; b.hide_set(True); b.location = (0, 0, -500)
    sc = bpy.context.scene; sc['lights'] = json.dumps(S.LIGHTS); sc['zones'] = json.dumps(ZONES); sc['map'] = 'metro'; sc['flood'] = json.dumps([-20., 46.7]); sc['navk'] = json.dumps([36, 50]); sc['sect'] = json.dumps(GN); bpy.ops.wm.save_as_mainfile(filepath=out_path)
    C = {}
    for f, m in zip(F, MI): C[S.MATS[m]] = C.get(S.MATS[m], 0) + len(f) - 2
    print('삼각형', sum(C.values()), dict(sorted(C.items(), key=lambda t: -t[1])[:12]), '+ 소품', sum(sum(len(p.vertices) - 2 for p in lib[n].data.polygons) for n, *_ in PUT))


if __name__ == '__main__': assemble(*sys.argv[1:3], *(int(v) for v in sys.argv[3:4]))
