"""서 있는 차: 승용차, 승합차, 불탄 폐차, 배달 오토바이. 상표는 없다. 앞이 +z, 바닥이 y 0"""
from things import *
import things
def curve(L):
    """(z, 값) 줄을 부드럽게 잇는다"""
    L = sorted(L); x = np.array([q[0] for q in L], float); y = np.array([q[1] for q in L], float); m = np.gradient(y, x)
    for i in range(1, len(x) - 1):
        a, c = (y[i] - y[i - 1]) / (x[i] - x[i - 1]), (y[i + 1] - y[i]) / (x[i + 1] - x[i]); m[i] = 0 if a * c <= 0 else 2 * a * c / (a + c)
    def f(t):
        t = np.clip(t, x[0], x[-1]); i = np.clip(np.searchsorted(x, t) - 1, 0, len(x) - 2); h = x[i + 1] - x[i]; u = (t - x[i]) / h; return (1 + 2 * u) * (1 - u) ** 2 * y[i] + u * (1 - u) ** 2 * h * m[i] + u * u * (3 - 2 * u) * y[i + 1] + u * u * (u - 1) * h * m[i + 1]
    return f
class Shell:
    """몸통과 유리집. S: 치수 묶음"""
    def __init__(s, S):
        s.S = S; s.w = curve(S['plan']); s.belt = curve(S['belt']); s.low = curve(S['low']); s.pf = curve(S['side']); s.crown = S.get('crown', .035)
    def bottom(s, z):
        y = float(s.low(z))
        for a in s.S['axle']:
            d = abs(z - a); R = s.S['arch']
            if d < R: y = max(y, s.S['wy'] + sqrt_(R * R - d * d) * 1.02)
        return y
    def X(s, z, y): return float(s.w(z)) * float(s.pf(y))
    def lower(s):
        z0, z1 = s.S['plan'][0][0], s.S['plan'][-1][0]; z0, z1 = min(z0, z1), max(z0, z1); Z = list(np.linspace(z0, z1, 40)); Z += [z0 + .015, z0 + .04, z0 + .08, z1 - .015, z1 - .04, z1 - .08]
        for a in s.S['axle']: Z += [a + s.S['arch'] * k for k in (-1.02, -.999, -.97, -.86, -.68, -.4, 0, .4, .68, .86, .97, .999, 1.02)]
        Z = sorted(set(round(z, 4) for z in Z)); Z = [z for i, z in enumerate(Z) if i == 0 or z - Z[i - 1] > .008]; ns = 9; nt = 6; P, T = [], []
        for z in Z:
            yb, yt = s.bottom(z), float(s.belt(z)); side = [(s.X(z, yb + (yt - yb) * q) if q < 1 else s.X(z, yt), yb + (yt - yb) * q) for q in np.linspace(0, 1, ns) ** .9]; xe = side[-1][0]; top = [(xe * (1 - q), yt + s.crown * (1 - (1 - q) ** 2) + .012 * sin(min(1, q * 4) * pi / 2)) for q in np.linspace(0, 1, nt)[1:]]; half = side + top; full = half + [(-x, y) for x, y in half[-2::-1]]; P += [(x, y, z) for x, y in full]; T += [(z, y + abs(x) * .0) for x, y in full]
        m = len(P) // len(Z); I = []
        for i in range(len(Z) - 1):
            for j in range(m - 1): a, c = i * m + j, (i + 1) * m + j; I += [(a, c + 1, c), (a, a + 1, c + 1)]
        for i, sg in ((0, 1), (len(Z) - 1, -1)):                                                      # 앞뒤 끝판
            o = i * m; c = len(P); P.append(tuple(np.mean(P[o:o + m], 0))); T.append((0, .5)); I += [((c, o + j, o + j + 1) if sg < 0 else (c, o + j + 1, o + j)) for j in range(m - 1)]; I.append((c, o + m - 1, o) if sg < 0 else (c, o, o + m - 1))
        g = smooth(P, I, T, s.S.get('crease', 33)); 
        if (np.cross(g.P[g.I[:, 1]] - g.P[g.I[:, 0]], g.P[g.I[:, 2]] - g.P[g.I[:, 0]]) * (g.P[g.I].mean(1) - A(0, .55, 0))).sum() < 0: g = Mesh(g.P, -g.N, g.T, g.I[:, ::-1])
        return g
    def cab(s, v, t):
        """유리집의 점. v: 높이 0~1, t: 둘레 0~1 (0 이 앞 가운데, .25 오른쪽)"""
        S = s.S; k = v ** 1.12; zf = S['zf'][0] + (S['zf'][1] - S['zf'][0]) * v; zr = S['zr'][0] + (S['zr'][1] - S['zr'][0]) * v; w = S['cw'][0] + (S['cw'][1] - S['cw'][0]) * k; y0 = S['cy']; y = y0 + (S['roof'] - y0) * v; a = t * TAU; c, d = cos(a), sin(a); n = S.get('sq', 7.); r = (abs(c) ** n + abs(d) ** n) ** (-1 / n); return A(w * d * r, y, (zf + zr) / 2 + (zf - zr) / 2 * c * r)
    def upper(s):
        n = 64; V = [0, .2, .4, .6, .8, .93, 1.]; P = [s.cab(v, i / n) for v in V for i in range(n)]; yr = s.S['roof']; I = []; top = P[-n:]; cen = np.mean(top, 0)
        for q, h in ((.96, .018), (.86, .035), (.6, .052), (.3, .060)): P += [cen + (p - cen) * q + A(0, h, 0) for p in top]
        L = len(P) // n; c = len(P); P.append(cen + A(0, .063, 0))
        for i in range(L - 1):
            for j in range(n): a, e = i * n + j, i * n + (j + 1) % n; I += [(a, e, e + n), (a, e + n, a + n)]
        I += [((L - 1) * n + j, (L - 1) * n + (j + 1) % n, c) for j in range(n)]; g = smooth(P, I, np.array([(p[2], p[1]) for p in P]), 36)
        if (np.cross(g.P[g.I[:, 1]] - g.P[g.I[:, 0]], g.P[g.I[:, 2]] - g.P[g.I[:, 0]]) * (g.P[g.I].mean(1) - A(0, 1.1, 0))).sum() < 0: g = Mesh(g.P, -g.N, g.T, g.I[:, ::-1])
        return g
    def pane(s, a, v0, v1, off=.004, n=10, nv=5, slant=(0, 0)):
        """유리: 둘레 a=(t0, t1) 사이. slant: 위에서 앞뒤로 좁아지는 만큼"""
        P = []; e = .0008; g = lambda v, t: s.cab(v, t)
        for j in range(nv + 1):
            v = v0 + (v1 - v0) * j / nv
            for i in range(n + 1):
                u = i / n if abs(a[1] - a[0]) < .15 else .3 * i / n + .7 * (.5 - .5 * cos(pi * i / n)); q = j / nv; ru = 1 - .06 * (1 - (min(q, 1 - q) * 8 if min(q, 1 - q) < .125 else 1)) * 1.; t0 = a[0] + slant[0] * q; t1 = a[1] - slant[1] * q; t = t0 + (t1 - t0) * (.5 + (u - .5) * ru); p = g(v, t); nn = np.cross(g(v, t + e) - g(v, t - e), g(min(v + .01, 1), t) - g(max(v - .01, 0), t)); nn /= np.linalg.norm(nn) + 1e-12; nn = nn if nn @ (p - A(0, 1.1, p[2] * .6)) > 0 else -nn; P.append(p + nn * off)
        w = n + 1; I = [q for j in range(nv) for i in range(n) for k in [j * w + i] for q in ((k, k + 1, k + w + 1), (k, k + w + 1, k + w))]; m = smooth(P, I, np.array([(p[2] + p[0], p[1]) for p in P]), 80); c = m.P.mean(0) - A(0, 1.0, m.P[:, 2].mean() * .5); return m if (m.N @ c).mean() > 0 else Mesh(m.P, -m.N, m.T, m.I[:, ::-1])
    def glass(s, b, a, v0, v1, n=10, nv=5, slant=(0, 0)): g = .0060; b.add(s.pane((a[0] - g, a[1] + g), max(0, v0 - .055), min(1, v1 + .045), .0032, n, nv, slant), '#0d0e0f', .7); b.add(s.pane(a, v0, v1, .0056, n, nv, slant), GLS, .06)
    def line(s, pts, sg, w=.0045, off=.002, sub=5):
        """옆면을 따라가는 틈. pts: (z, y)"""
        Q = []
        for (z0, y0), (z1, y1) in zip(pts, pts[1:]):
            for k in range(sub): u = k / sub; z, y = z0 + (z1 - z0) * u, y0 + (y1 - y0) * u; Q.append((sg * (s.X(z, y) + off * .3), y, z))
        z, y = pts[-1]; Q.append((sg * (s.X(z, y) + off * .3), y, z)); return tube(Q, w, 4, cap=False)
sqrt_ = lambda v: max(0., v) ** .5
GLS = '#0b0f11'
def wheel(b, x, y, z, r, w, sg, flat_=False, cell='whl', bare=False):
    if not bare: tyre(b, x + (-w / 2 if sg > 0 else w / 2), y - (.02 if flat_ else 0), z, r, w, rot(0, 0, -90 if sg > 0 else 90))
    if bare: b.add(cyl(r * .30, .10, 18, b=.006, ax='x').mv(x - (.10 if sg > 0 else 0), y, z), '#5a4a3e', .8, .4, cell='rust'); return
    b.add(cyl(r * .60, .02, 26, ax='x').mv(x + sg * (w / 2 - .035) - .01, y, z), '#2a2b2c', .5, .4); m = quad(r * 1.24, r * 1.24).mv(r=rot(90 * sg)); q = lathe([(0, .012), (r * .25, .010), (r * .5, .002), (r * .60, .010), (r * .62, 0)][::-1], 28).mv(r=rot(0, 0, -90 if sg > 0 else 90)); T = np.stack([.5 + q.P[:, 2] / (r * 1.26), .5 + q.P[:, 1] / (r * 1.26)], 1); b.add(Mesh(q.P, q.N if (q.N[:, 0] * sg).mean() > 0 else -q.N, T, q.I).mv(x + sg * (w / 2 - .022), y, z), '#ffffff', .4, .55, cell=cell, full=True)
SEDAN = dict(plan=[(-2.20, .60), (-2.17, .74), (-2.08, .80), (-1.6, .845), (-.6, .86), (.6, .86), (1.5, .845), (2.0, .80), (2.12, .75), (2.17, .62)], belt=[(-2.20, .84), (-2.12, .90), (-1.6, .945), (-.8, .935), (.7, .90), (1.2, .855), (1.9, .77), (2.10, .735), (2.17, .70)], low=[(-2.20, .42), (-2.14, .37), (-1.9, .28), (-1.0, .19), (1.0, .19), (1.75, .24), (2.05, .35), (2.17, .40)], side=[(.15, .90), (.24, .955), (.42, .990), (.60, 1.0), (.70, .990), (.74, .982), (.84, .962), (.92, .93), (.97, .90)], axle=(1.32, -1.28), arch=.355, wy=.305, wr=.305, ww=.185, zf=(.86, .16), zr=(-1.62, -1.02), cw=(.785, .585), cy=.90, roof=1.385, sq=6.)
VAN = dict(plan=[(-2.33, .60), (-2.322, .68), (-2.295, .755), (-2.23, .81), (-2.08, .838), (-.5, .845), (1.5, .845), (2.05, .82), (2.22, .74), (2.28, .60)], belt=[(-2.33, 1.03), (-1.0, 1.06), (1.0, 1.06), (1.9, 1.02), (2.15, .985), (2.28, .93)], low=[(-2.33, .44), (-2.26, .38), (-1.9, .30), (-1.0, .25), (1.0, .25), (1.95, .30), (2.2, .38), (2.28, .42)], side=[(.2, .92), (.32, .965), (.5, .99), (.7, 1.0), (.86, .985), (.90, .978), (1.06, .955)], axle=(1.52, -1.32), arch=.36, wy=.315, wr=.315, ww=.18, zf=(2.16, 1.50), zr=(-2.325, -2.21), cw=(.832, .70), cy=1.03, roof=1.93, sq=7.5, crown=.006)
def sedan(b, x, z, a, col='#7d8a90', dust=1., y=0, hood=0, jack=False, flat_=(), plate='plate', old=False, me=.35, sd=0, bare=()):
    s = Shell(SEDAN); S = SEDAN; pa = ['metal', .30, me]
    with b.push(x, y, z, a):
        P = lambda m, c=col, ro=.32, k=me, cell='flat': b.add(m, c, ro, k, cell=cell)
        b.add(s.lower(), col, .30, me, cls=2); b.add(s.upper(), col, .30, me, cls=2); [s.glass(b, t, .10, .93, 16, 5, sl) for t, sl in (((-.1135, .1135), (.003, .003)), ((.386, .614), (.005, .005)))]
        for sg in (1, -1):
            f = (lambda t0, t1: (t0, t1)) if sg > 0 else (lambda t0, t1: (1 - t1, 1 - t0)); fl = lambda q: q if sg > 0 else q[::-1]
            [s.glass(b, f(t0, t1), .10, .90, 8, 5, fl(sl)) for t0, t1, sl in ((.1345, .254, (.012, 0)), (.260, .325, (0, .004)), (.3295, .354, (0, .012)))]
            for L in ([(.86, .30), (.88, .60), (.80, .895)], [(-.20, .20), (-.20, .925)], [(-1.02, .60), (-.96, .30), (-.94, .205)], [(-1.02, .60), (-1.20, .93)], [(.86, .30), (.84, .205)], [(.84, .205), (-.94, .205)]): b.add(s.line(L, sg), '#050506', .9)
            b.add(s.line([(1.93, .50), (.98, .50)], sg, .011, .012), '#1b1c1e', .6); b.add(s.line([(.94, .50), (-.90, .50)], sg, .011, .012), '#1b1c1e', .6); [b.add(box(.018, .022, .15, .006, sg * (s.X(q, .80) + .010), .80, q), col if not old else CHR, .3, me) for q in (.05, -.80)]
            b.add(box(.13, .10, .06, .022, sg * .93, .985, .56), '#1b1c1e' if old else col, .35, .1); b.add(quad(.11, .08, sg * .93, .985, .529, rot(180)), '#8fa0a8', .05, 1.); b.add(tube([(sg * .80, .93, .60), (sg * .88, .955, .575)], .014, 6), '#1b1c1e', .5)
            for i, q in enumerate(S['axle']):
                k = (sg, i); R = S['arch']; b.add(sheet(lambda u, v: (sg * (.86 - .30 * v), S['wy'] + R * .99 * sin(pi * u), q + R * .99 * cos(pi * u)), 14, 2), '#070707', .95); b.add(tube([(sg * (s.X(q + (R + .008) * cos(t), S['wy'] + (R + .008) * sin(t)) + .001), S['wy'] + (R + .008) * sin(t), q + (R + .008) * cos(t)) for t in np.linspace(.02, pi - .02, 18)], .009, 6), col, .35, me)
                if k in bare: wheel(b, sg * (.855 - .10), S['wy'] + .10, q, S['wr'], S['ww'], sg, bare=True)
                else: wheel(b, sg * (.862 - S['ww'] / 2), S['wr'] - (.035 if k in flat_ else 0), q, S['wr'], S['ww'], sg, k in flat_)
        b.add(flat(1.3, 3.6, 0, .215, 0), '#060606', .95); b.add(Mesh(*(lambda q: (q.P, -q.N, q.T, q.I[:, ::-1]))(flat(1.5, 3.9, 0, .21, 0))), '#0b0b0b', .95)
        # 앞: 완충대, 전조등, 숨구멍, 번호판
        def bump(z0, sg, c):
            Q = [(-.86, 0), (-.845, .10), (-.76, .165), (0, .20), (.76, .165), (.845, .10), (.86, 0), (.80, -.03), (0, .03), (-.80, -.03)]; m = extrude([(u, sg * v) for u, v in Q], .155, .022, smooth_deg=50).mv(0, .40, z0, rot(0, 90) if sg < 0 else rot(0, 90)); m = Mesh(m.P * A(1, 1, 1), m.N, m.T, m.I); return b.add(m, c, .55, 0 if not old else .8)
        fz = 2.03; [b.add(bumper(.865, q, e), CHR if old else '#34373a', .3 if old else .6, .85 if old else 0, cell='metal' if old else 'flat') for q, e in ((fz, 1), (-2.05, -1))]; zf = 2.172
        b.add(box(.62, .115, .03, .008, 0, .635, zf - .006), '#141516', .6); b.add(quad(.60, .10, 0, .635, zf + .0105), '#ffffff', .45, .3, cell='grl', full=True)
        for sg in (1, -1): b.add(box(.33, .135, .10, .018, sg * .555, .635, 2.125).mv(), '#1b1c1e', .5); m = quad(.31, .118).mv(sg * .555, .635, 2.1765); b.add(m if sg > 0 else Mesh(m.P, m.N, m.T * A(-1, 1)[:2] + A(1, 0), m.I), '#ffffff', .12, .3, cell='hdl', full=True); b.add(box(.42, .155, .06, .012, sg * .545, .735, -2.172), '#141516', .5); b.add(box(.40, .135, .06, .010, sg * .545, .735, -2.178), '#6a0f0c', .14); b.add(quad(.09, .11, sg * .42, .735, -2.2095, rot(180)), '#ffffff', .2, cell='lampo', full=True); b.add(quad(.07, .11, sg * .33, .735, -2.0, rot(180)).mv(0, 0, -.2095), '#d8d8d0', .15); b.add(tube([(sg * .22, .925, .955), (sg * .22 - .34, .955, .86)], .006, 5), '#111213', .5)
        b.add(quad(.44, .115, 0, .42, 2.238), '#ffffff', .4, cell=plate, full=True); b.add(quad(.44, .115, 0, .70, -2.2105, rot(180)), '#ffffff', .4, cell=plate, full=True); b.add(tube([(-.45, .26, -1.6), (-.45, .24, -2.24)], .024, 10), '#5a5048', .6, .5)
        zc = lambda q: float(s.belt(q)) + s.crown + .012                                          # 보닛과 트렁크의 틈
        if not hood:
            for sg in (1, -1): b.add(tube([(sg * .70, float(s.belt(q)) + .022, q) for q in np.linspace(.92, 2.08, 8)], .0042, 4, cap=False), '#050506', .9)
            b.add(tube([(u, zc(2.085) - .035 * (abs(u) / .7) ** 2 * .7, 2.085) for u in np.linspace(-.70, .70, 9)], .0042, 4, cap=False), '#050506', .9)
        else:
            b.add(flat(1.36, 1.06, 0, .884, 1.45), '#0a0a0a', .9); b.add(box(.46, .20, .50, .03, 0, .86, 1.42), '#55595b', .5, .5, cell='metalw'); b.add(box(.22, .16, .16, .01, .48, .87, 1.10), '#1c1c1e', .5); b.add(cyl(.10, .06, 18, b=.01, x=-.36, y=.88, z=1.30), '#2b2d2e', .5); [b.add(tube([(-.1 + .1 * i, .96, 1.5), (.05 + .12 * i, 1.0, 1.35), (.35, .95, 1.2 + .1 * i)], .012, 6, 10), '#141416', .7) for i in range(3)]
            h = box(1.42, .035, 1.16, .012, 0, 0, .58).mv(r=rot(0, -58)); b.add(h.mv(0, .93, .92), col, .32, me); b.add(box(1.30, .01, 1.04, .004, 0, -.024, .58).mv(r=rot(0, -58)).mv(0, .93, .92), '#1a1a1b', .9); b.add(tube([(.60, .90, 1.95), (.58, 1.55, 1.38)], .006, 5), ST, .4, .7)
        for sg in (1, -1): b.add(tube([(sg * .70, float(s.belt(q)) + .022, q) for q in np.linspace(-1.60, -2.10, 5)], .0042, 4, cap=False), '#050506', .9)
        b.add(tube([(u, zc(-2.12) - .03 * (abs(u) / .7) ** 2, -2.12) for u in np.linspace(-.70, .70, 9)], .0042, 4, cap=False), '#050506', .9); b.add(tube([(-.70, .86, -2.19), (-.70, .56, -2.21), (.70, .56, -2.21), (.70, .86, -2.19)], .0035, 4, cap=False), '#050506', .9)
        if jack: [things.jackstand(b, q * .62, w) for q in (1, -1) for w in (1.0, -.95)]
        b.solid(1.70, .72, 4.3, 0, .18, 0, 'steel'); b.solid(1.36, .50, 1.9, 0, .90, -.35, 'steel', False); b.shade(1.62, 4.1, m=.35, k=.85)
def bumper(w, z, sg):
    """둘레를 감싸는 완충대"""
    pts = [(-w + .02, -.42), (-w, -.15), (-w * .97, .02), (-w * .88, .12), (-w * .5, .165), (0, .18), (w * .5, .165), (w * .88, .12), (w * .97, .02), (w, -.15), (w - .02, -.42)]; Q = spline([(u, .42, z + sg * v) for u, v in pts], 30); sec = [(-.02, -.085), (.022, -.085), (.036, -.06), (.040, 0), (.034, .055), (.020, .075), (-.02, .075)]; d = np.gradient(Q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.cross(d, A(0, 1, 0)); n = np.where(((n * A(0, 0, sg)).sum(1) + (n[:, 0] * Q[:, 0]) > 0)[:, None], n, -n); P = [Q[i] + n[i] * u + A(0, v, 0) for i in range(30) for u, v in sec]; k = len(sec); I = [q for i in range(29) for j in range(k - 1) for a in [i * k + j] for q in ((a, a + 1, a + k + 1), (a, a + k + 1, a + k))]; m = smooth(P, I, None, 50); c = m.P - A(0, .42, z - sg * .6); return m if (m.N * c).sum() > 0 else Mesh(m.P, -m.N, m.T, m.I[:, ::-1])
def van(b, x, z, a, col='#c9c8bf', y=0, plate='plate2', stripe='#2c5a78', flat_=(), rack=True, me=.05, sd=0):
    s = Shell(VAN); S = VAN
    with b.push(x, y, z, a):
        b.add(s.lower(), col, .32, me, cls=2); b.add(s.upper(), col, .32, me, cls=2); s.glass(b, (-.1145, .1145), .08, .86, 16, 5, (.003, .003)); s.glass(b, (.402, .598), .14, .82, 14, 4)
        for sg in (1, -1):
            f = (lambda t0, t1: (t0, t1)) if sg > 0 else (lambda t0, t1: (1 - t1, 1 - t0)); fl = lambda q: q if sg > 0 else q[::-1]
            [s.glass(b, f(t0, t1), .12, .78, 8, 5, fl(sl)) for t0, t1, sl in ((.1345, .176, (.008, 0)), (.182, .262, (0, 0)), (.268, .352, (0, 0)))]
            for L in ([(1.06, .32), (1.10, .7), (1.02, 1.05)], [(.10, .26), (.10, 1.05)], [(-.92, .32), (-.92, 1.05)], [(1.06, .26), (-.9, .26)]): b.add(s.line(L, sg), '#050506', .9)
            b.add(s.line([(1.1, .86), (-2.1, .86)], sg, .004, .003), stripe, .5); [b.add(s.line([(2.0, .78 - .02 * i), (-2.18, .78 - .02 * i)], sg, .011, .004, 24), stripe, .5) for i in range(5)]; b.add(box(.020, .024, .17, .006, sg * (s.X(.25, .93) + .011), .93, .25), '#1b1c1e', .4); b.add(box(.020, .024, .17, .006, sg * (s.X(-.02, .93) + .011), .93, -.05), '#1b1c1e', .4)
            b.add(tube([(sg * .80, 1.08, 1.86), (sg * .92, 1.10, 1.98), (sg * .97, 1.16, 2.0)], .012, 7), '#1b1c1e', .5); b.add(box(.09, .19, .13, .03, sg * .985, 1.22, 2.0), '#1b1c1e', .45); b.add(quad(.075, .16, sg * .985, 1.22, 1.934, rot(180)), '#8fa0a8', .05, 1.)
            for i, q in enumerate(S['axle']): R = S['arch']; b.add(sheet(lambda u, v: (sg * (.845 - .30 * v), S['wy'] + R * .99 * sin(pi * u), q + R * .99 * cos(pi * u)), 14, 2), '#070707', .95); wheel(b, sg * (.85 - S['ww'] / 2), S['wr'] - (.035 if (sg, i) in flat_ else 0), q, S['wr'], S['ww'], sg, (sg, i) in flat_)
            b.add(box(.27, .17, .06, .02, sg * .56, .74, 2.255), '#1b1c1e', .5); m = quad(.25, .15).mv(sg * .56, .74, 2.2865); b.add(m if sg > 0 else Mesh(m.P, m.N, m.T * A(-1, 1)[:2] + A(1, 0), m.I), '#ffffff', .12, .3, cell='hdl', full=True); b.add(box(.12, .30, .04, .012, sg * .73, .82, -2.305), '#6a0f0c', .16); b.add(quad(.10, .08, sg * .73, .72, -2.3265, rot(180)), '#ffffff', .2, cell='lampo', full=True)
        b.add(bumper(.85, 2.13, 1), '#33363a', .55); b.add(bumper(.85, -2.15, -1), '#33363a', .55); b.add(quad(.70, .10, 0, .74, 2.2845), '#ffffff', .45, .2, cell='grl', full=True); b.add(quad(.44, .115, 0, .44, 2.348), '#ffffff', .4, cell=plate, full=True); b.add(quad(.44, .115, 0, .92, -2.325, rot(180)), '#ffffff', .4, cell=plate, full=True); b.add(flat(1.4, 4.2, 0, .27, 0), '#060606', .95); [b.add(tube([(e * .25, 1.09, 2.13), (e * .25 - .42, 1.18, 2.08)], .006, 5), '#111213', .5) for e in (1, -.3)]
        if rack: [b.add(box(1.24, .02, .03, .004, 0, 2.06, q), '#3a3c3e', .5, .5) for q in (1.0, .3, -.4, -1.1, -1.8)]; [b.add(box(.03, .02, 3.1, .004, e * .60, 2.08, -.4), '#3a3c3e', .5, .5) for e in (-1, 1)]; [b.add(box(.02, .10, .02, .003, e * .60, 2.02, q), '#3a3c3e', .5, .5) for e in (-1, 1) for q in (1.0, -.4, -1.8)]
        b.solid(1.68, 1.72, 4.5, 0, .25, 0, 'steel').shade(1.6, 4.3, m=.35, k=.85)
def wreck(b, x, z, a, y=0, sd=0, sand=False):
    """불타고 뜯긴 승용차: 유리와 바퀴가 없고 녹이 슬었다"""
    s = Shell(SEDAN); S = SEDAN; r = np.random.RandomState(sd)
    def dent(m, k=.02): q = m.P; n = np.array([.5 - hs(round(p[2] * 3.1) + round(p[1] * 4) * 5 + round(p[0] * 3) * 11 + sd) for p in q]); w = np.sin(q[:, 2] * 5.3 + sd) * np.sin(q[:, 1] * 9 + q[:, 0] * 4); return smooth(q + m.N * (k * w)[:, None] + A(0, 1, 0) * (-.05 * np.maximum(0, 1 - ((q[:, 2] - .1) / 1.2) ** 2) * (q[:, 1] > 1.2))[:, None], m.I, m.T, 40)
    with b.push(x, y - .13, z, r=rot(a) @ rot(0, 1.2, 2.2)):
        c = '#8a7466'; b.add(dent(s.lower()), c, .85, .1, cell='rust')
        for sg in (1, -1):                                                                           # 기둥만 남은 유리집
            f = (lambda t: t) if sg > 0 else (lambda t: 1 - t)
            for t0, t1 in ((.118, .150), (.252, .266), (.348, .386)): pts = [s.cab(v, f((t0 + t1) / 2 + (.010 if t0 < .2 else 0) * v)) for v in np.linspace(0, 1, 6)]; b.add(tube(pts, .035, 8, 8), c, .85, .1, cell='rust')
        n = 40; top = [s.cab(1., i / n) for i in range(n)]; cen = np.mean(top, 0); P = [p for p in top] + [cen + (p - cen) * .94 + A(0, .03, 0) for p in top] + [cen + (p - cen) * .5 + A(0, .02 - .04 * hs(i), 0) for i, p in enumerate(top)] + [cen + A(0, -.03, 0)]; I = [q for k in range(2) for j in range(n) for q in ((k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n), (k * n + j, (k + 1) * n + (j + 1) % n, (k + 1) * n + j))] + [(2 * n + j, 2 * n + (j + 1) % n, 3 * n) for j in range(n)]; g = smooth(P, I, np.array(P)[:, [0, 2]], 40); g = g if g.N[:, 1].mean() > 0 else Mesh(g.P, -g.N, g.T, g.I[:, ::-1]); b.add(g, c, .85, .1, cell='rust'); b.add(Mesh(g.P - A(0, .02, 0), -g.N, g.T, g.I[:, ::-1]), '#1a1512', .95)
        b.add(flat(1.5, 2.6, 0, .945, -.35), '#0c0a09', .98); [b.add(box(.46, .10, .46, .02, e * .36, .98, q), '#1c1613', .95, cell='conc') for e in (-1, 1) for q in (.05,)]; [b.add(tube([(e * .36 - .20, .95, -.22), (e * .36 - .20, 1.28, -.34), (e * .36 + .20, 1.28, -.34), (e * .36 + .20, .95, -.22)], .012, 6), '#5a4030', .8, .3, cell='rust') for e in (-1, 1)]; b.add(tube([(.36 + .17 * cos(t), 1.03 + .15 * sin(t), .46 - .08 * sin(t)) for t in np.linspace(0, TAU, 20)[:-1]], .010, 6, closed=True), '#3a2c22', .8, .3)
        for sg in (1, -1):
            for i, q in enumerate(S['axle']): R = S['arch']; b.add(sheet(lambda u, v: (sg * (.86 - .30 * v), S['wy'] + R * .99 * sin(pi * u), q + R * .99 * cos(pi * u)), 12, 2), '#0a0807', .95); wheel(b, sg * .75, .26, q, S['wr'], S['ww'], sg, bare=True) if r.rand() < .6 else b.add(cyl(.19, .16, 20, b=.01, ax='x').mv(sg * .76 - .08, .25, q), '#5a4a3e', .8, .3, cell='rust')
            for L in ([(.86, .30), (.88, .60), (.80, .895)], [(-.20, .20), (-.20, .925)], [(-1.02, .60), (-.96, .30), (-.94, .205)], [(-1.02, .60), (-1.20, .93)]): b.add(s.line(L, sg, .009), '#050404', .95)
            b.add(cyl(.085, .05, 18, ax='z').mv(sg * .55, .64, 2.14), '#0b0908', .95); b.add(cyl(.10, .015, 18, ax='z').mv(sg * .55, .64, 2.165), '#6a5648', .8, .3, cell='rust')
        b.add(box(.95, .10, .03, .006, 0, .64, 2.17), '#0b0908', .95); h = box(1.40, .02, 1.14, .008, 0, 0, .57).mv(r=rot(0, -24, 2)); b.add(dent(h, .012).mv(0, .94, .92), c, .85, .1, cell='rust'); b.add(box(.46, .20, .50, .03, 0, .80, 1.42), '#4a3c32', .85, .2, cell='rust')
        b.solid(1.70, .80, 4.3, 0, .18, 0, 'steel').shade(1.62, 4.1, m=.4, k=.9)
    with b.push(x, y, z, a): [b.add(box(.10 + .2 * hs(i), .012, .06 + .16 * hs(i + 7), .003, (hs(i + 2) - .5) * 2.8, .010, (hs(i + 4) - .5) * 4.8).mv(), '#4a3a2e', .9, .1, cell='rust') for i in range(16)]
def moto(b, x, z, a, col='#a3281c', y=0, box_=True, lean=9, sd=0):
    """배달 오토바이. 옆 받침으로 기대 서 있다"""
    with b.push(x, y, z, r=rot(a) @ rot(0, 0, lean)):
        for q in (.62, -.60):
            tyre(b, -.035, .275, q, .275, .07, rot(0, 0, -90)); b.add(tube([(0, .275 + .205 * sin(t), q + .205 * cos(t)) for t in np.linspace(0, TAU, 26)[:-1]], .012, 6, closed=True), CHR, .3, .9); b.add(cyl(.045, .10, 16, b=.006, ax='x').mv(-.05, .275, q), '#7a7d7e', .4, .8); [b.add(tube([(.035 * (-1) ** i, .275, q), (0, .275 + .20 * sin(t), q + .20 * cos(t))], .0018, 3, cap=False), CHR, .3, .9) for i, t in enumerate(np.linspace(0, TAU, 25)[:-1])]
        fend = lambda q, t0, t1, w=.055: sheet(lambda u, v: ((v - .5) * 2 * w, .275 + (.305 - .02 * (abs(v - .5) * 2) ** 3) * sin(t0 + (t1 - t0) * u), q + (.305 - .02 * (abs(v - .5) * 2) ** 3) * cos(t0 + (t1 - t0) * u)), 14, 6, two=True, tk=.002); b.add(fend(.62, .35, 2.5), col, .3); b.add(fend(-.60, .9, 2.95, .062), col, .3)
        [b.add(tube([(e * .055, .275, .62), (e * .055, .56, .52), (e * .045, .80, .43)], .017, 9), CHR, .25, .9) for e in (-1, 1)]; b.add(tube([(0, .80, .42), (0, .58, .28), (0, .42, .02), (0, .44, -.30)], .032, 10, 14), '#1d1e20', .4, .3); [b.add(tube([(e * .06, .44, -.12), (e * .07, .36, -.35), (e * .06, .275, -.60)], .016, 8), '#1d1e20', .4, .3) for e in (-1, 1)]; [b.add(tube([(e * .085, .62, -.42), (e * .085, .30, -.60)], .024, 10), CHR, .3, .9) for e in (-1, 1)]
        b.add(extrude([(-.30, .44), (.12, .40), (.30, .52), (.44, .80), (.36, .84), (.16, .62), (-.05, .60), (-.34, .66), (-.62, .70), (-.66, .62)], .20, .03, smooth_deg=50).mv(r=rot(-90)), col, .28); b.add(sheet(lambda u, v: ((u - .5) * (.40 - .06 * v), .80 - .46 * v, .47 - .10 * v + .07 * (1 - (abs(u - .5) * 2) ** 2)), 10, 6, two=True, tk=.004), '#d4d2c8', .35); b.add(pillow(.24, .09, .62, .3, 8, 10).mv(0, .665, -.25), '#17181a', .55, cell='vinyl')
        b.add(tube([(-.33, .98, .24), (-.28, 1.00, .32), (-.08, .94, .37), (.08, .94, .37), (.28, 1.00, .32), (.33, .98, .24)], .012, 8, 18), CHR, .25, .9); [b.add(tube([(e * .24, 1.0, .315), (e * .345, .975, .225)], .018, 8), '#141416', .8) for e in (-1, 1)]; b.add(box(.18, .14, .16, .04, 0, .90, .42), col, .3); b.add(cyl(.072, .03, 22, b=.006, ax='z').mv(0, .89, .49), CHR, .2, .8); b.add(quad(.10, .10, 0, .89, .522), '#ffffff', .12, .2, cell='hdl', full=True); [(b.add(tube([(e * .26, 1.0, .31), (e * .30, 1.16, .27)], .005, 5), CHR, .3, .9), b.add(cyl(.05, .012, 18, b=.004, ax='z').mv(e * .30, 1.19, .26), '#1b1c1e', .3)) for e in (-1, 1)]
        b.add(box(.18, .20, .24, .03, 0, .36, .03), '#8a8d8e', .4, .7, cell='galv'); b.add(cyl(.055, .20, 18, b=.006, ax='z').mv(0, .35, .12), '#7a7d7e', .45, .7); [b.add(cyl(.072, .006, 18, ax='z').mv(0, .35, .15 + i * .022), '#7a7d7e', .45, .7) for i in range(7)]; b.add(tube([(.05, .33, .30), (.10, .22, .28), (.13, .20, 0), (.13, .22, -.30)], .018, 9, 16), CHR, .35, .8); b.add(cyl(.045, .42, 16, b=.012, ax='z').mv(.135, .235, -.80), CHR, .3, .85); [b.add(tube([(e * .10, .24, -.02), (e * .22, .235, -.02)], .013, 7), '#1b1c1e', .6) for e in (-1, 1)]; b.add(tube([(-.08, .30, -.05), (-.24, .02, -.02)], .010, 6), '#3a3c3e', .5, .5)
        b.add(box(.12, .07, .05, .012, 0, .66, -.68), '#6a0f0c', .18); b.add(quad(.17, .10, 0, .53, -.905, rot(180)), '#ffffff', .4, cell='plate2', full=True); b.add(box(.04, .10, .02, .004, 0, .56, -.895), '#1b1c1e', .5); [b.add(tube([(e * .10, .72, -.42), (e * .12, .74, -.90)], .008, 6), CHR, .3, .8) for e in (-1, 1)]
        if box_: b.add(box(.42, .40, .44, .03, 0, .96, -.72), '#8f2018', .4); b.add(box(.44, .05, .46, .02, 0, 1.17, -.72), '#8f2018', .4); b.add(quad(.26, .12, 0, .98, -.9415, rot(180)), '#ffffff', .4, cell='ramen', full=True); b.add(box(.05, .06, .012, .003, 0, 1.13, -.945), CHR, .3, .8)
    with b.push(x, y, z, a): b.solid(.34, 1.0, 1.7, mat='steel').shade(.30, 1.5, m=.22, k=.6)
def cart(b, x, z, a, y=0):
    """손수레: 나무 널과 바퀴 둘"""
    with b.push(x, y, z, r=rot(a) @ rot(0, 9)): [b.add(box(.115, .022, 1.5, .003, -.42 + i * .12, .50, 0), '#8a6a42', .85, cell='plank') for i in range(8)]; [b.add(box(.03, .20, 1.5, .004, e * .47, .61, 0), '#7a5c38', .85, cell='plank') for e in (-1, 1)]; b.add(box(.95, .20, .03, .004, 0, .61, -.75), '#7a5c38', .85, cell='plank'); [b.add(tube([(e * .40, .46, -.7), (e * .38, .46, .75), (e * .30, .52, 1.55)], .026, 8), '#6a4e30', .8, cell='wood') for e in (-1, 1)]; b.add(tube([(-.30, .52, 1.52), (.30, .52, 1.52)], .018, 8), '#6a4e30', .8, cell='wood'); b.add(cyl(.02, 1.1, 10, ax='x').mv(-.55, .36, -.1), '#5a5048', .7, .4); [tyre(b, e * .54 - (.03 if e > 0 else -.03), .34, -.1, .33, .06, rot(0, 0, -90 if e > 0 else 90)) for e in (-1, 1)]; [b.add(tube([(e * .54, .34, -.1), (e * .54, .34 + .20 * sin(t), -.1 + .20 * cos(t))], .010, 5), '#7a7060', .7, .3) for e in (-1, 1) for t in np.linspace(0, TAU, 9)[:-1]]; b.solid(1.1, .75, 1.6, mat='wood').shade(1.0, 1.4, m=.25, k=.5)
def yard(b, m):
    """덮개 씌운 차 열 가운데 하나만 남기고 저마다 다른 차로 바꾼다"""
    A_ = m.ats('covered_car'); g = lambda i: (A_[i][0, 3], A_[i][2, 3], degrees_(np.arctan2(A_[i][0, 2], A_[i][2, 2]))); m.hide['covered_car'] = [0, 2, 4, 5, 9]
    b.tag = 'car0'; x, z, a = g(0); sedan(b, x, z, a, '#b9bbb6', hood=1, me=.1, bare=((1, 0),), y=.0, sd=1); tirepile(b, x + 1.2, z - 1.35, 1)
    b.tag = 'car2'; x, z, a = g(2); van(b, x, z, a, '#c4c3ba')
    b.tag = 'car4'; x, z, a = g(4); sedan(b, x, z, a, '#5c6d78', me=.45, flat_=((1, 1),), sd=2)
    b.tag = 'car5'; x, z, a = g(5); wreck(b, x, z, a, sd=3)
    b.tag = 'car9'; x, z, a = g(9); van(b, x, z, a + 180, '#4c6a58', stripe='#c9c6ba', rack=False, flat_=((1, 0),), plate='plate')
    b.tag = 'moto'; moto(b, 10.6, -5.35, 190); moto(b, 13.7, -28.6, 8, '#2c5a8a')
def village(b, m):
    A_ = m.ats('covered_car'); g = lambda i: (A_[i][0, 3], A_[i][2, 3], degrees_(np.arctan2(A_[i][0, 2], A_[i][2, 2])), A_[i][1, 3]); m.hide['covered_car'] = [0, 4, 6]
    b.tag = 'car0'; x, z, a, y = g(0); sedan(b, x, z, a, '#a89a78', y=y, me=.0, old=True, plate='plate2', flat_=((-1, 0),), sd=4)
    b.tag = 'car4'; x, z, a, y = g(4); wreck(b, x, z, a, y=y, sd=5)
    b.tag = 'car6'; x, z, a, y = g(6); van(b, x, z - .45, a, '#b4ab94', y=y, stripe='#8a4a2c', plate='plate2')
