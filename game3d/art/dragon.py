"""긴 몸의 용: 어머니 용 세리온(serion)과 되살아난 아슈카(ashkad). python dragon.py 출력폴더 serion ashkad
뼈 30개: 0 머리, 1 턱, 2~21 몸마디 스무 개(간격 1.55), 22~25 날개(왼 어깨, 왼 끝, 오른 어깨, 오른 끝), 26 27 앞발, 28 29 뒷발"""
import sys, os, numpy as np, forge, cast
from numpy import sin, cos, pi, radians
from forge import M, Mesh, tube, ball, box, lathe, loft, move, rgb, grid
from rig import V, nz, ry, rx, rz
SEG, N0, W0, HW = 1.55, 2, 6, 8        # 마디 간격, 첫 마디 뼈, 날개가 붙는 마디
PAL = dict(
    serion=dict(top='#3c3f6e', mid='#8f9cc8', belly='#f2f4fa', horn='#e8c878', fin='#6a4ab8', fin2='#e89aff', eye='#ffd86a', fur='#ffffff', fur2='#c8b8f0', crack='#7ae0ff', claw='#f0e0b0'),
    ashkad=dict(top='#7a1420', mid='#b8323a', belly='#f0c070', horn='#f0dca8', fin='#c8501e', fin2='#ffcf5a', eye='#ffe07a', fur='#ffb43a', fur2='#ff7a2a', crack='#ffb83a', claw='#ffe8b8'))
rad = lambda i: np.interp(i, [0, 1, 2, 4, 6, 8, 11, 15, 19, 21], [.62, .66, .70, .92, 1.22, 1.22, .98, .62, .28, .05])


def spine_z(i): return -(i + .55) * SEG


def build(name, out):
    P_ = PAL[name]; rs = np.random.RandomState(3); m = Mesh(); piv = np.zeros((30, 3)); piv[1] = (0, -.20, -.25); piv[N0:N0 + 20, 2] = [spine_z(i) for i in range(20)]; wz = spine_z(W0); piv[22] = (.75, .75, wz); piv[24] = (-.75, .75, wz); piv[23] = (5.6, 2.3, wz - .3); piv[25] = (-5.6, 2.3, wz - .3); piv[26] = (.9, -.55, spine_z(5)); piv[27] = (-.9, -.55, spine_z(5)); piv[28] = (.8, -.45, spine_z(11)); piv[29] = (-.8, -.45, spine_z(11))
    W = lambda v, *bw: (np.repeat(np.array([[b for b, _ in bw] + [0] * (4 - len(bw))]), len(v), 0), np.repeat(np.array([[w for _, w in bw] + [0.] * (4 - len(bw))]), len(v), 0))
    def body(v):                                                                         # z 자리로 마디 무게를 정한다
        t = np.clip(-np.asarray(v)[:, 2] / SEG - .55, -1, 19); a = np.floor(t).astype(int); f = t - a; j = np.zeros((len(v), 4), int); w = np.zeros((len(v), 4)); j[:, 0] = np.where(a < 0, 0, a + N0); j[:, 1] = np.minimum(a + 1, 19) + N0; f = f * f * (3 - 2 * f); w[:, 0] = 1 - f; w[:, 1] = f; return j, w
    hd = lambda v: W(v, (0, 1.)); jw = lambda v: W(v, (1, 1.))
    # ── 몸통 ──
    nz_, nr = 100, 20; Z = np.linspace(.15, -21.2 * SEG, nz_); th = np.linspace(0, 2 * pi, nr, endpoint=False); vv, col, uv = [], [], []
    for z in Z:
        i = -z / SEG; r = float(rad(np.clip(i, 0, 21))); bulge = 1 + .035 * abs(sin(i * pi * 2))
        for a in th: x, y = sin(a), cos(a); vv.append((x * r * .90 * bulge, y * r * (1.08 if y > 0 else .92) * bulge, z)); k = np.clip(.5 - y * .9, 0, 1); c = rgb(P_['top']) * (1 - k) + rgb(P_['mid']) * k; c = c * (1 - np.clip((-y - .45) * 3, 0, 1)) + rgb(P_['belly']) * np.clip((-y - .45) * 3, 0, 1); c = c * (.80 + .20 * abs(sin(i * pi * 3 + (a * 6 if y > -.4 else 0)))) ; col.append(c); uv.append((a * r, z))
    vv = np.array(vv); f = [t for i in range(nz_ - 1) for j in range(nr) for t in ((i * nr + j, (i + 1) * nr + j, i * nr + (j + 1) % nr), (i * nr + (j + 1) % nr, (i + 1) * nr + j, (i + 1) * nr + (j + 1) % nr))]; f = np.array(f); c0 = vv[f[0]]; f = f if np.cross(c0[1] - c0[0], c0[2] - c0[0]) @ (c0.mean(0) * V(1, 1, 0)) > 0 else f[:, ::-1]; m.add(vv, f, M('#ffffff', .42, 0, 'scale' if 'scale' in getattr(forge, 'LAYER', {}) else 'rock', tile=.9), np.array(uv), smooth=True, col=np.clip(np.array(col), 0, 1.3), skin=body(vv))
    # 배 비늘판
    for i in range(34): z = -.8 - i * .82; r = float(rad(-z / SEG)); v, f = loft([[(sin(a) * r * .97, -cos(a) * r * .97, z + q) for a in np.linspace(-.85, .85, 7)] for q in (.30, -.52)], False, (False, False)); v = np.vstack([v * V(1, 1, 1), v * V(1.0, 1.0, 1) - V(0, .05, 0)]); n = 14; m.add(v[n:], np.vstack([f, f[:, ::-1]]), M(P_['belly'], .5, 0, 'plain', tile=1), None, crease=60, skin=body(v[n:]))
    # 등지느러미 가시
    fin = M(P_['fin'], .5); tip = M(P_['fin2'], .4, 0, glow=.25)
    for i in range(46):
        z = -.4 - i * .66; r = float(rad(-z / SEG)); h = (.75 + .35 * sin(i * 2.1)) * (r * .75 + .18) * (1.35 if i < 14 else 1); y0 = r * 1.02; b = V(0, y0, z); q = [(-.07 * r - .02, y0 - .05, z + .28), (.07 * r + .02, y0 - .05, z + .28), (0, y0 - .05, z - .34), (0, y0 + h, z - .62 - h * .35)]; m.add(q, [(0, 1, 3), (1, 2, 3), (2, 0, 3)], fin, None, col=np.array([[1, 1, 1], [1, 1, 1], [1, 1, 1], rgb(P_['fin2']) / np.maximum(rgb(P_['fin']), .05)]).clip(0, 6), crease=20, skin=body(np.array(q)))
    # 갈기: 머리 뒤에서 목까지
    n = 520; zc = -rs.uniform(-.2, 1, n) ** 1.0 * 6.2; a = rs.uniform(-1.9, 1.9, n); rr = np.array([float(rad(np.clip(-z / SEG, 0, 21))) for z in zc]); Pp = np.stack([np.sin(a) * rr * .9, np.cos(a) * rr * 1.02, zc], 1); Nn = np.stack([np.sin(a), np.cos(a), zc * 0], 1); L = rs.uniform(.6, 1.5, n) * np.interp(-zc, [0, 1.5, 6.2], [1.0, 1.25, .45]); D = Nn * .42 + V(0, 0, -1) + rs.normal(size=(n, 3)) * .14; D /= np.linalg.norm(D, axis=1)[:, None]; T = np.cross(D, Nn); T /= np.linalg.norm(T, axis=1)[:, None]; w_ = L * .15; v = np.stack([Pp - T * w_[:, None], Pp + T * w_[:, None], Pp + Nn * (w_ * .7)[:, None] + D * (L * .35)[:, None], Pp + D * L[:, None]], 1).reshape(-1, 3); f = (np.arange(n)[:, None] * 4 + np.array([[0, 2, 3, 2, 1, 3, 1, 0, 3]])).reshape(-1, 3); cc = np.tile(np.array([rgb(P_['fur2']) * .7, rgb(P_['fur2']) * .7, rgb(P_['fur']), rgb(P_['fur'])]), (n, 1)); nn = np.repeat(Nn * .8 + D * .3, 4, 0); nn /= np.linalg.norm(nn, axis=1)[:, None]; m.add(v, f, M('#ffffff', .8), None, n=nn, col=cc, skin=tuple(np.repeat(q[::1], 4, 0) for q in body(Pp)))
    # ── 머리 ── (앞이 +z, 길이 약 3)
    def ring(L_, k=16): return loft([[(cos(2 * pi * j / k) * w * (1 - .18 * max(0, sin(2 * pi * j / k))), c + sin(2 * pi * j / k) * (h if sin(2 * pi * j / k) > 0 else h * fl), z) for j in range(k)] for z, w, h, c, fl in L_])
    sk = M(P_['top'], .4, 0, 'rock', tile=1.6); md = M(P_['mid'], .45, 0, 'rock', tile=1.6); be = M(P_['belly'], .5); hn = M(P_['horn'], .5, 0, 'rock', tile=1.4)
    v, f = ring([(-.95, .40, .42, .05, 1), (-.55, .66, .62, .12, .8), (0, .78, .66, .14, .6), (.55, .68, .52, .10, .45), (1.05, .50, .36, .03, .35), (1.65, .44, .30, -.02, .3), (2.15, .42, .29, -.04, .3), (2.45, .30, .20, -.05, .3), (2.55, .10, .07, -.04, .5)]); t = np.clip((v[:, 1] + .1) / .6, 0, 1)[:, None]; m.add(v, f, M('#ffffff', .4, 0, 'rock', tile=1.6), None, col=rgb(P_['mid']) * (1 - t) + rgb(P_['top']) * t, crease=60, skin=hd(v))
    v, f = ring([(-.35, .52, .10, -.30, 2.2), (.35, .58, .08, -.30, 2.4), (1.0, .46, .07, -.32, 2.2), (1.7, .38, .06, -.33, 2.0), (2.15, .30, .06, -.32, 1.8), (2.35, .10, .04, -.31, 1.5)]); m.add(v, f, be, None, crease=60, skin=jw(v)); v, f, u = ball((.30, .05, .95), (0, -.235, 1.0), 12); m.add(v, f, M('#7a2a3a', .4), u, skin=jw(v))
    for e in (-1, 1):
        for i in range(9): z = .45 + i * .21; w = np.interp(z, [.5, 1.05, 1.65, 2.2], [.60, .47, .41, .38]); L = .20 + .13 * (i in (6, 7)); v, f, u = lathe([(.045, 0), (.03, -L * .5), (.002, -L)], 6); m.add(v + V(e * w, -.12, z), f, M('#f4f0e4', .3), u, skin=hd(v)); v, f, u = lathe([(.002, .17), (.03, .08), (.04, 0)], 6); m.add(v + V(e * (w - .10), -.30, z - .08), f, M('#f4f0e4', .3), u, skin=jw(v))
        v, f, u = ball((.10, .13, .19), (e * .60, .36, .42), 14); m.add(v, f, M(P_['eye'], .2, 0, glow=.95), u, skin=hd(v)); v, f, u = ball((.02, .10, .035), (e * .69, .36, .45), 8); m.add(v, f, M('#0a0c12', .3), u, skin=hd(v)); v, f, u = tube([(e * .40, .55, .95), (e * .66, .60, .50), (e * .74, .56, .0), (e * .70, .50, -.45)], [.05, .12, .13, .03], 8); m.add(v, f, sk, u, skin=hd(v)); v, f, u = ball((.05, .04, .09), (e * .20, .13, 2.32), 8); m.add(v, f, M('#0a0c12', .5), u, skin=hd(v))
        for p, r in (([(.42, .62, -.35), (.70, 1.05, -1.0), (.95, 1.25, -1.9), (.90, 1.65, -2.7), (.72, 2.15, -3.1)], [.20, .17, .125, .07, .004]), ([(.62, .30, -.45), (1.0, .42, -1.0), (1.22, .40, -1.7), (1.18, .62, -2.2)], [.13, .11, .065, .003]), ([(.66, -.02, -.30), (.98, -.10, -.72), (1.08, -.05, -1.15)], [.10, .07, .003]), ([(.52, -.15, .35), (.74, -.30, .10), (.80, -.34, -.18)], [.06, .045, .003])): v, f, u = tube([(e * x, y, z) for x, y, z in p], r, 9); m.add(v, f, hn, u, crease=70, skin=hd(v))
        # 수염: 가늘게 휘어 뒤로 흐르는 긴 털 세 가닥. 끝으로 갈수록 가늘고, 빛나지 않는다
        for (dy, dx, w) in ((0, 1.0, 1.0), (-.07, .82, .7), (.06, 1.12, .6)):
            C = np.array([(e * .36, .02 + dy, 2.16), (e * .62 * dx, .10 + dy, 2.28), (e * .98 * dx, .02 + dy * 2, 1.98), (e * 1.30 * dx, -.16 + dy * 3, 1.40), (e * 1.52 * dx, -.22 + dy * 4, .72), (e * 1.62 * dx, -.08 + dy * 5, .02), (e * 1.66 * dx, .16 + dy * 5, -.62)]); T_ = np.linspace(0, len(C) - 1, 25); i0 = np.clip(T_.astype(int), 0, len(C) - 2); t_ = (T_ - i0)[:, None]; g_ = np.gradient(C, axis=0); p0, p1, m0, m1 = C[i0], C[i0 + 1], g_[i0], g_[i0 + 1]; Q = (2 * t_ ** 3 - 3 * t_ ** 2 + 1) * p0 + (t_ ** 3 - 2 * t_ ** 2 + t_) * m0 + (-2 * t_ ** 3 + 3 * t_ ** 2) * p1 + (t_ ** 3 - t_ ** 2) * m1
            v, f, u = tube([tuple(q) for q in Q], [.020 * w * (1 - k / 24) ** .8 + .0015 for k in range(25)], 5); m.add(v, f, M(P_['fur2'], .5), u, skin=hd(v))
    for i in range(5): v, f, u = tube([(0, .72 - i * .07, .25 + i * .30), (0, .95 - i * .09, .12 + i * .30)], [.07, .002], 6); m.add(v, f, hn, u, skin=hd(v))
    # ── 날개 ── 어깨뼈와 끝뼈 둘로 접고 편다
    for e, b0, b1 in ((1, 22, 23), (-1, 24, 25)):
        S = piv[b0]; X = lambda x, y, z: V(e * x, y, wz + z); el = X(5.6, 2.3, -.3); wr = X(5.6, 2.3, -.3)
        for p, r in (([S, X(2.8, 1.9, .55), el], [.34, .25, .20]), ([el, X(8.8, 2.9, .75), X(11.4, 2.7, .1)], [.19, .13, .07]), ([X(11.4, 2.7, .1), X(13.6, 2.2, -1.6), X(14.6, 1.6, -4.2)], [.07, .05, .005]), ([el, X(8.0, 2.0, -2.2), X(10.6, .9, -6.0)], [.12, .08, .006]), ([el, X(6.6, 1.7, -2.8), X(7.4, .5, -7.0)], [.12, .08, .006]), ([el, X(5.0, 1.4, -2.6), X(4.0, .2, -6.8)], [.11, .07, .006])): v, f, u = tube(p, r, 8); q = np.clip((np.abs(v[:, 0]) - 4.8) / 1.6, 0, 1); far = p[0] is not S; q = np.ones(len(v)) if far else q; j = np.tile([b0, b1, 0, 0], (len(v), 1)); w = np.stack([1 - q, q, q * 0, q * 0], 1); m.add(v, f, sk, u, crease=70, skin=(j, w))
        v, f, u = tube([el, el + V(e * .25, .9, .5)], [.12, .003], 7); m.add(v, f, hn, u, skin=W(v, (b1, 1.)))
        top = lambda t: np.array([np.interp(t, [0, .2, .42, .62, .78, .92, 1], c) for c in ([.75, 2.8, 5.6, 8.8, 11.4, 13.6, 14.6], [.75, 1.9, 2.3, 2.9, 2.7, 2.2, 1.6], [0, .55, -.3, .75, .1, -1.6, -4.2])]).T
        edge = lambda t: np.array([np.interp(t, [0, .12, .28, .42, .52, .68, .82, 1], c) for c in ([.8, 2.2, 4.0, 5.6, 7.4, 9.2, 10.6, 14.6], [.2, .1, .2, .7, .5, 1.1, .9, 1.6], [-6.6, -5.9, -6.8, -5.7, -7.0, -5.5, -6.0, -4.2])]).T
        nu, nv = 33, 9; T_ = np.linspace(0, 1, nu); A, B = top(T_), edge(T_); vv = np.array([(A[i] + (B[i] - A[i]) * k / (nv - 1)) + V(0, -.55 * sin(pi * k / (nv - 1)) * (.5 + .5 * abs(sin(T_[i] * pi * 5))), 0) for i in range(nu) for k in range(nv)]) * V(e, 1, 1) + V(0, 0, wz); F = grid(nu, nv); q = np.clip((np.abs(vv[:, 0]) - 4.0) / 3.0, 0, 1); kk = np.tile(np.linspace(0, 1, nv), nu)[:, None]; cw = (rgb(P_['fin']) * (1 - kk) + rgb(P_['fin2']) * kk) * (.75 + .25 * np.repeat(np.abs(sin(T_ * pi * 5)), nv))[:, None]; j = np.tile([b0, b1, 0, 0], (len(vv), 1)); w = np.stack([1 - q, q, q * 0, q * 0], 1); fn = np.cross(vv[F[:, 1]] - vv[F[:, 0]], vv[F[:, 2]] - vv[F[:, 0]]); nn = np.zeros_like(vv); [np.add.at(nn, F[:, i], fn) for i in range(3)]; nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]
        for g, fc in ((1, F), (-1, F[:, ::-1])): m.add(vv + nn * .02 * g, fc, M('#ffffff', .6, 0, glow=.05), vv[:, [0, 2]], n=nn * g, col=cw, skin=(j, w))
    # ── 발 ──
    for b, k in ((26, 1.0), (27, 1.0), (28, .85), (29, .85)):
        o = piv[b]; e = np.sign(o[0]); v, f, u = tube([o + V(-e * .25, .35, 0), o + V(e * .35, -.35, .25) * k, o + V(e * .30, -1.05, -.15) * k, o + V(e * .28, -1.55, .10) * k], [.42 * k, .32 * k, .17 * k, .15 * k], 10); m.add(v, f, md, u, crease=70, skin=W(v, (b, 1.)))
        for dx, dz in ((-.16, .42), (0, .50), (.16, .42), (.05, -.30)): p0 = o + V(e * .28, -1.52, .10) * k; v, f, u = tube([p0, p0 + V(dx, -.05, dz * .6) * k, p0 + V(dx * 1.4, -.28, dz) * k], [.10 * k, .085 * k, .004], 7); m.add(v, f, M(P_['claw'], .35), u, skin=W(v, (b, 1.)))
    # 꼬리 끝 부채
    for a in np.linspace(-1.1, 1.1, 7): z = spine_z(19) - .3; q = np.array([(0, 0, z), (sin(a) * .12, cos(a) * .12, z - .3), (sin(a) * .9, cos(a) * .9 * (1 if abs(a) < .8 else .8), z - 1.9), (-sin(a) * .02, .0, z - .4)]); m.add(q, [(0, 1, 2), (0, 2, 1), (1, 3, 2), (1, 2, 3)], tip, None, skin=body(q), crease=20)
    d = cast.clean(m.join()); d['ao'] = cast.shade(d, far=2.2); q, a = forge.encode(d); meta = dict(mesh=q, rest=piv.round(5).tolist(), seg=SEG); e = forge.simplify(d, 5200); e['n'] = cast.renormal(e); q2, b2 = forge.encode(e); meta['lo'] = q2; a.update({'lo_' + k: v for k, v in b2.items()}); n = forge.save(f'{out}/{name}.json', meta, a); print(name, q['tris'], n // 1024, 'KB', flush=True)


if __name__ == '__main__': [build(n, sys.argv[1]) for n in sys.argv[2:]]
