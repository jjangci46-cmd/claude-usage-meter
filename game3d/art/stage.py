"""무대 만들기 도구: 건물, 자연물, 빛 굽기, 걸을 수 있는 땅. 장마다 level1.py ~ level5.py 가 이것을 쓴다.
SKY=하늘.npy 가 있으면 하늘빛도 굽는다"""
import sys, os, time, numpy as np, forge, cast, rig
from numpy import sin, cos, pi, radians
from forge import M, Mesh, tube, box, lathe, ball, loft, move, grid, rgb
from rig import V, nz, rx, ry, rz, frame
R = np.random.RandomState(4)
STONE = M('#8d838c', 0.80, 0, 'ashlar', tile=0.42); STONE2 = M('#6f6670', 0.82, 0, 'ashlar', tile=0.42); COB = M('#857a80', 0.62, 0, 'cobble', tile=0.42); WOOD = M('#5a3a26', 0.72, 0, 'planks', tile=0.8); DWOOD = M('#38241a', 0.75, 0, 'planks', tile=0.8); PLAS = M('#a08a72', 0.88, 0, 'plain', tile=0.5); SLATE = M('#4c4652', 0.55, 0, 'roof', tile=0.5); IRON = M('#38353c', 0.45, 1.0, 'metal', tile=0.8); DIRT = M('#54443c', 0.92, 0, 'dirt', tile=0.4); RED = M('#8a1c20', 0.8, 0, 'cloth', tile=1.2); GLOW = M('#ff8a30', 0.6, 0, glow=0.8); EMB = M('#ff5a18', 0.8, 0, 'rock', glow=0.5, tile=0.6); GOLD = M('#a8803a', 0.4, 1, 'metal'); ROCK = M('#6a6068', 0.88, 0, 'rock', tile=0.5); TRIMS = M('#a59aa0', 0.75, 0, 'ashlar', tile=0.6)


class Level:
    def __init__(s): s.m = Mesh(); s.fires, s.solid, s.low, s.props = [], [], [], dict(barrel=[], crate=[]); s.marks = {}
    def add(s, v, f, mat, uv=None, at=(0, 0, 0), yaw=0, crease=40, **k): s.m.add(move(v, ry(yaw) if yaw else None, at), f, mat, uv, crease=crease, **k); return s
    def box(s, size, at, mat, yaw=0, bevel=0.0, tilt=None, **k): v, f = box(size, (0, 0, 0), bevel); v = move(v, tilt) if tilt is not None else v; return s.add(v, f, mat, None, at, yaw, 30, **k)
    def block(s, x, z, w, d, yaw=0, low=False): (s.low if low else s.solid).append((x, z, w / 2, d / 2, yaw)); return s
    def fire(s, x, y, z, k=1.0, light=1.0, big=False): s.fires.append((x, y, z, k, light, 1 if big else 0)); return s

    # ── 소품 ──
    def brazier(s, x, z, y=0):
        for i in range(3): a = 2 * pi * i / 3; v, f, u = tube([(cos(a) * .30, y, sin(a) * .30), (cos(a) * .12, y + .62, sin(a) * .12), (cos(a) * .30, y + 1.10, sin(a) * .30)], .022, 6); s.add(v, f, IRON, u, (x, 0, z))
        v, f, u = lathe([(.10, .82), (.28, .90), (.38, 1.06), (.40, 1.16), (.36, 1.15), (.24, .98), (.001, .95)], 16); s.add(v, f, IRON, u, (x, y, z)); v, f, u = ball((.30, .10, .30), (x, y + 1.04, z), 12); s.add(v, f, EMB, u); s.fire(x, y + 1.08, z, 0.55, 1.0); return s.block(x, z, .6, .6, low=True)
    def torch(s, x, y, z, yaw): d = ry(yaw) @ V(0, 0, 1); v, f, u = tube([V(x, y, z), V(x, y + .1, z) + d * .22, V(x, y + .55, z) + d * .34], [.025, .025, .05], 6); s.add(v, f, IRON, u); return s.fire(*(V(x, y + .55, z) + d * .34), .28, .5)
    def banner(s, x, y, z, yaw, w=1.1, h=3.4, pole=True):
        n = 12; v, uv, c = [], [], []; f0, bk, gd = rgb('#8a1c20'), rgb('#0b080b'), rgb('#b07e34')
        for i in range(n):
            for j in range(9): t, u = i / (n - 1), j / 8 * 2 - 1; r = np.hypot(u * w / 2, (t - .42) * h); a = np.arctan2(u, t - .42); v.append((u * w / 2, -t * h - (.22 * (1 - abs(u)) if i == n - 1 else 0), .05 * sin(u * 4 + t * 5) * t + .10 * t)); uv.append((u * w / 2, t * h)); c.append(bk if r < w * .17 else gd if .21 * w < r < w * (.30 + .06 * cos(a * 10)) else gd if abs(u) > .97 else f0)
        s.add(np.array(v), grid(n, 9)[:, ::-1], M('#ffffff', .8, 0, 'cloth', tile=1.2), np.array(uv), (x, y, z), yaw, col=np.array(c));
        if pole: v, f, u = tube([(-w * .62, 0.02, .02), (w * .62, 0.02, .02)], .028, 6); s.add(v, f, DWOOD, u, (x, y, z), yaw)
        return s
    def cart(s, x, z, yaw, tip=0):
        T = rz(tip); B = lambda sz, at, m=WOOD: s.box(sz, tuple(ry(yaw) @ (T @ V(*at)) + V(x, 0, z)), m, 0, .012, tilt=ry(yaw) @ T); B((1.3, .10, 2.3), (0, .78, 0)); [B((.07, .42, 2.3), (q * .63, 1.02, 0)) for q in (-1, 1)]; B((1.3, .42, .07), (0, 1.02, -1.12)); [B((.09, .09, 1.9), (q * .42, .74, 1.9), DWOOD) for q in (-1, 1)]
        for q in (-1, 1):
            c = V(q * .78, .56, -.1); v, f, u = tube([c + V(0, .54 * cos(a), .54 * sin(a)) for a in np.linspace(0, 2 * pi, 19)], .05, 6, False); s.add(move(v, T), f, DWOOD, u, (x, 0, z), yaw)
            for i in range(5): a = pi * i / 5; v, f, u = tube([c + V(0, .5 * cos(a), .5 * sin(a)), c - V(0, .5 * cos(a), .5 * sin(a))], .026, 5); s.add(move(v, T), f, WOOD, u, (x, 0, z), yaw)
        return s.block(x, z, 1.8, 2.6, yaw, True)
    def rubble(s, x, z, r=1.6, n=16, y=0, h=.9, fire=False, solid=True):
        for i in range(n):
            a, q = R.uniform(0, 2 * pi), r * R.rand() ** .6; k = R.uniform(.18, .52) * (1.25 - q / r * .6); v, f = box((k * R.uniform(.8, 1.7), k * R.uniform(.6, 1.0), k * R.uniform(.8, 1.4)), (0, 0, 0), k * .10); v += R.normal(size=v.shape) * k * .05; s.add(move(v, ry(R.uniform(0, 360)) @ rx(R.uniform(-35, 35)) @ rz(R.uniform(-35, 35))), f, STONE if i % 3 else ROCK, None, (x + cos(a) * q, y + max(0, (1 - q / r)) * h * R.uniform(.2, 1) + k * .2, z + sin(a) * q), crease=30)
        for i in range(n // 5): a = R.uniform(0, 2 * pi); s.box((.14, .14, R.uniform(1.2, 2.4)), (x + cos(a) * r * .4, y + .45 * h, z + sin(a) * r * .4), DWOOD, np.degrees(a), .01, tilt=ry(R.uniform(0, 360)) @ rx(R.uniform(-40, 40)))
        if fire: s.fire(x, y + h * .5, z, 1.0, 1.0)
        if solid: s.block(x, z, r * 1.35, r * 1.35, R.uniform(0, 45), True)
        return s
    def body(s, name, x, z, yaw, pose):
        """쓰러진 병사, 석상: 인물 모형을 자세대로 굳혀 놓는다"""
        d, sk = FIG[name]; Rm, hip = pose; P = sk.fk(Rm, hip); v = np.zeros_like(d['v']); n = np.zeros_like(v)
        for q in range(4): b, w = d['j'][:, q].astype(int), d['w'][:, q:q + 1]; v += w * (np.einsum('nij,nj->ni', Rm[b], d['v'] - sk.J[b]) + P[b]); n += w * np.einsum('nij,nj->ni', Rm[b], d['n'])
        return dict(d, v=v, n=n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None])
    def paste(s, d, at, yaw=0, k=1.0, mat=None):
        A = ry(yaw); v = move(d['v'], A, at, k); m = s.m; m.v.append(v); m.n.append(d['n'] @ A.T); m.uv.append(d['uv'] if mat is None else d['v'][:, [0, 1]] * mat.tile * k); m.c.append(d['c'] if mat is None else np.tile(mat.col, (len(v), 1))); m.m.append(d['m'] if mat is None else np.tile([mat.rough, mat.metal, mat.tex / 255, 0], (len(v), 1))); m.f.append(d['f'] + m.N); m.N += len(v); return s

    # ── 건물 ──
    def house(s, x, z, yaw, w=7.0, d=6.0, h1=3.1, h2=2.9, floors=2, burn=0.0, roofh=None, gable=True, block=True):
        """앞면 가운데가 (x,z), yaw 쪽을 본다"""
        T = lambda v: move(v, ry(yaw), (x, 0, z)); add = lambda v, f, m, uv=None, cr=30, **k: s.m.add(T(np.asarray(v, float)), f, m, uv, crease=cr, **k); B = lambda sz, at, m, tilt=None, bv=0.0: (lambda q: add(move(q[0], tilt, at), q[1], m))(box(sz, (0, 0, 0), bv)); tone = R.uniform(.75, 1.15); pl = PLAS.but(col=np.clip(rgb(R.choice(['#a08a72', '#94806e', '#a8977c', '#8a7266'])) * tone, 0, 1)); beam = DWOOD if R.rand() < .6 else WOOD; win = lambda: R.rand() < .35 + burn
        B((w, h1, .5), (0, h1 / 2, -.25), STONE2); B((.5, h1, d), (-w / 2 + .25, h1 / 2, -d / 2), STONE2); B((.5, h1, d), (w / 2 - .25, h1 / 2, -d / 2), STONE2); B((w + .3, .22, .5), (0, .11, -.1), STONE); B((w + .25, .20, .55), (0, h1, -.15), beam)
        dx = R.choice([-1, 1]) * w * .24; B((1.5, 2.45, .16), (dx, 1.22, .02), beam); B((1.2, 2.25, .1), (dx, 1.12, .09), WOOD); [B((1.24, .09, .05), (dx, q, .16), IRON) for q in (.55, 1.75)]; B((1.9, .22, .30), (dx, 2.55, .06), STONE)
        def window(cx, cy, z0, ww=.95, hh=1.15, lit=None):
            lit = win() if lit is None else lit; B((ww, hh, .06), (cx, cy, z0 - .02), GLOW if lit else M('#17131a', .25, 0)); [B((.10, hh + .2, .16), (cx + q * (ww / 2 + .04), cy, z0 + .04), beam) for q in (-1, 1)]; [B((ww + .28, .11, .20), (cx, cy + q * (hh / 2 + .05), z0 + .05), beam) for q in (-1, 1)]; B((.05, hh, .08), (cx, cy, z0 + .03), beam); [B((ww, .05, .08), (cx, cy + q, z0 + .03), beam) for q in (-hh * .17, hh * .17)]
            if R.rand() < .5: q = R.choice([-1, 1]); B((ww * .52, hh, .05), (cx + q * (ww * .78), cy, z0 + .10), WOOD, ry(q * R.uniform(-30, -8)))
            if lit and burn > .3: s.fire(*(ry(yaw) @ V(cx, cy - .3, z0 + .25) + V(x, 0, z)), .8, .8)
        window(-dx, 1.7, .02); y0 = h1
        for q in range(1, floors):
            o = .38 * q; B((w + .1, h2, .3), (0, y0 + h2 / 2, o - .15), pl); [B((.3, h2, d + o), (e * (w / 2 - .1), y0 + h2 / 2, -d / 2 + o / 2), pl) for e in (-1, 1)]; B((w + .35, .24, .44), (0, y0 + .10, o - .02), beam); B((w + .3, .20, .36), (0, y0 + h2 - .10, o - .04), beam); n = max(3, round(w / 1.5))
            for i in range(n + 1): B((.19, h2, .14), (-w / 2 + w * i / n, y0 + h2 / 2, o + .05), beam)
            for e in (-1, 1): L = np.hypot(w / n, h2 * .55); B((.16, L, .12), (e * (w / 2 - w / n / 2), y0 + h2 * .32, o + .04), beam, rz(e * np.degrees(np.arctan2(w / n, h2 * .55)))); B((.17, h2 * .9, .17), (e * w * .5, y0 - .3, o * .5), beam, rx(38))
            for i in range(1, n - 1): cx = -w / 2 + w * (i + .5) / n; window(cx, y0 + h2 * .55, o + .02, w / n * .58, 1.25) if R.rand() < .8 else B((w / n, .14, .12), (cx, y0 + h2 * .5, o + .04), beam)
            y0 += h2
        o = .38 * (floors - 1); rh = roofh or w * .62; ov = .55; F0, B0 = o + ov, -d - .3
        if gable:                                                                                   # 박공이 거리를 본다
            add([(-w / 2, y0, o - .02), (w / 2, y0, o - .02), (0, y0 + rh, o - .02)], [(0, 1, 2)], pl); [B((.17, np.hypot(w / 2, rh), .12), (e * w / 4, y0 + rh / 2, o + .05), beam, rz(e * np.degrees(np.arctan2(w / 2, rh)))) for e in (-1, 1)]; B((.17, rh * .95, .12), (0, y0 + rh * .47, o + .05), beam); B((w * .5, .15, .12), (0, y0 + rh * .42, o + .05), beam)
            for e in (-1, 1): a, b = V(e * (w / 2 + .45), y0 - .45 * rh / (w / 2), 0), V(0, y0 + rh + .05, 0); n = nz(np.cross(b - a, V(0, 0, 1))) * e * 1.0; n = n if n[1] > 0 else -n; k = 7; nzv = 6; P = np.array([a + (b - a) * i / (k - 1) + V(0, -.10 * sin(pi * j / (nzv - 1)) * (i / (k - 1)), F0 + (B0 - F0) * j / (nzv - 1)) for i in range(k) for j in range(nzv)]); L = np.linalg.norm(b - a); uv = [((F0 - B0) * j / (nzv - 1), L * i / (k - 1)) for i in range(k) for j in range(nzv)]; G = grid(k, nzv); G = G if np.cross(P[G[0][1]] - P[G[0][0]], P[G[0][2]] - P[G[0][0]])[1] > 0 else G[:, ::-1]; add(P + n * .10, G, SLATE, uv, 60); add(P, G[:, ::-1], DWOOD, uv, 60); v, f, u = tube([a + V(0, .05, F0), b + V(0, .05, F0)], .09, 5); add(v, f, beam, u)
            B((.24, .22, F0 - B0), (0, y0 + rh + .12, (F0 + B0) / 2), SLATE)
        else:
            yb, zb, L = y0 + rh, -d / 2, np.hypot(rh, d / 2 + F0); k, nw = 7, 8; P = np.array([(-(w / 2 + .3) + (w + .6) * j / (nw - 1), y0 - .3 + (yb - y0 + .3) * i / (k - 1), F0 + (zb - F0) * i / (k - 1)) for i in range(k) for j in range(nw)]); uv = [((w + .6) * j / (nw - 1), L * i / (k - 1)) for i in range(k) for j in range(nw)]; G = grid(k, nw); G = G if np.cross(P[G[0][1]] - P[G[0][0]], P[G[0][2]] - P[G[0][0]])[1] > 0 else G[:, ::-1]; add(P + V(0, .1, .05), G, SLATE, uv, 60); add(P * V(1, 1, 1), G[:, ::-1], DWOOD, uv, 60); [add([(e * w / 2, y0, o), (e * w / 2, y0, -d), (e * w / 2, yb, zb)], [(0, 1, 2)] if e > 0 else [(0, 2, 1)], pl) for e in (-1, 1)]
            B((1.3, 1.5, 1.6), (0, y0 + rh * .38, F0 - 1.3), pl); window(0, y0 + rh * .42, F0 - .5, .8, .9)
        B((.8, 1.9, .8), (w * .28, y0 + rh * .85, -d * .55), STONE2); B((.95, .18, .95), (w * .28, y0 + rh * .85 + .95, -d * .55), STONE)
        if burn > .5: s.fire(*(ry(yaw) @ V(-w * .1, y0 + rh * .55, -d * .3) + V(x, 0, z)), 3.2, 2.2, True)
        if block: q = ry(yaw) @ V(0, 0, -d / 2); s.block(x + q[0], z + q[2], w, d, yaw)
        return s
    def wall(s, a, b, h, th=1.6, mat=STONE, merlon=True, y=0, solid=True, walk=False):
        a, b = V(a[0], 0, a[1]), V(b[0], 0, b[1]); L = np.linalg.norm(b - a); d = (b - a) / L; yaw = np.degrees(np.arctan2(d[0], d[2])); c = (a + b) / 2; s.box((th, h, L), (c[0], y + h / 2, c[2]), mat, yaw); s.box((th + .35, .35, L), (c[0], y + h - .1, c[2]), TRIMS, yaw, .03); s.box((th + .30, .8, L), (c[0], y + .4, c[2]), STONE2, yaw, .05)
        if merlon: n = int(L / 1.7); [s.box((.55, .95, .95), tuple(a + d * (L * (i + .5) / n) + V(0, y + h + .5, 0) + ry(yaw) @ V(q * (th / 2 - .2), 0, 0)), STONE, yaw, .04) for i in range(n) for q in (-1, 1)]
        if solid: s.block(c[0], c[2], th, L, yaw)
        return s
    def tower(s, x, z, r, h, roof=True, slits=True, y=0, solid=True, seg=22):
        v, f, u = lathe([(r * 1.14, y), (r * 1.10, y + 1.0), (r, y + 1.5), (r * .97, y + h * .86), (r * 1.18, y + h * .92), (r * 1.18, y + h), (r * .95, y + h)], seg); s.add(v, f, STONE, u, (x, 0, z), crease=35); n = 12
        for q in (.35, .62): v, f, u = lathe([(r * 1.0, y + h * q), (r * 1.05, y + h * q + .05), (r * 1.05, y + h * q + .35), (r * .99, y + h * q + .4)], seg); s.add(v, f, TRIMS, u, (x, 0, z), crease=35)
        for i in range(n): a = 360 * i / n; s.box((r * .30, 1.0, .5), (x + sin(radians(a)) * r * 1.08, y + h + .5, z + cos(radians(a)) * r * 1.08), STONE, a, .04)
        if roof: v, f, u = lathe([(r * 1.10, y + h + .4), (r * .98, y + h + 1.1), (r * .5, y + h + r * 1.6), (.02, y + h + r * 3.1)], seg); s.add(v, f, SLATE, u, (x, 0, z), crease=60); v, f, u = tube([(x, y + h + r * 3.0, z), (x, y + h + r * 3.0 + 2.6, z)], .05, 5); s.add(v, f, IRON, u); s.banner(x + .75, y + h + r * 3.0 + 2.5, z, 0, 1.4, 1.0, False)
        if slits:
            for i in range(int(h / 3.4)): a = R.uniform(0, 360); s.box((.28, 1.3, .3), (x + sin(radians(a)) * r * .97, y + 3 + i * 3.4, z + cos(radians(a)) * r * .97), GLOW if R.rand() < .55 else M('#0a080c', .9), a)
        if solid: s.block(x, z, r * 2, r * 2, 0).block(x, z, r * 2, r * 2, 45)
        return s
    def arch(s, x, z, yaw, w, h, th, top, mat=STONE, solid=True, seg=14):
        """폭 w, 높이 h의 반원 아치가 뚫린 벽"""
        r = w / 2; ys = h - r; pts = [(-r, 0), (-r, ys)] + [(-r * cos(pi * i / seg), ys + r * sin(pi * i / seg)) for i in range(1, seg)] + [(r, ys), (r, 0)]; T = lambda v: move(np.array(v, float), ry(yaw), (x, 0, z))
        for zz, fl in ((th / 2, 1), (-th / 2, -1)):
            for (x0, y0), (x1, y1) in zip(pts[1:-2], pts[2:-1]): q = [(x0, y0, zz), (x1, y1, zz), (x1, top, zz), (x0, top, zz)]; s.m.add(T(q), [(0, 1, 2), (0, 2, 3)] if fl > 0 else [(0, 2, 1), (0, 3, 2)], mat, [(a, b) for a, b, _ in q])
        n = len(pts); v = [(a, b, zz) for zz in (th / 2, -th / 2) for a, b in pts]; f = [t for i in range(n - 1) for t in ((i, n + i, n + i + 1), (i, n + i + 1, i + 1))]; s.m.add(T(v), f, mat, [(zz, i * .7) for zz in (0, th) for i in range(n)], crease=50)
        k = seg + 1                                                                                  # 아치돌
        for i in range(k): a = pi * (i + .5) / k; c = V(-cos(a) * (r + .32), ys + sin(a) * (r + .32), 0); s.box((.74, pi * r / k * 1.02, th + .35), tuple(ry(yaw) @ c + V(x, 0, z)), TRIMS, 0, .04, tilt=ry(yaw) @ rz(-np.degrees(a)))
        [s.box((.8, ys, th + .3), tuple(ry(yaw) @ V(e * (r + .32), ys / 2, 0) + V(x, 0, z)), TRIMS, yaw, .04) for e in (-1, 1)]
        return s
    def floor(s, x0, x1, z0, z1, mat=COB, y=0.0, step=0.8, hfn=None, bump=.03):
        nx, nz_ = max(2, round((x1 - x0) / step) + 1), max(2, round((z1 - z0) / step) + 1); X, Z = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(z0, z1, nz_), indexing='ij'); X, Z = X.ravel(), Z.ravel(); Y = np.full(X.shape, y) + (np.array([hfn(a, b) for a, b in zip(X, Z)]) if hfn else 0) + bump * sin(X * 1.3 + Z * .7) * sin(Z * .9 - X * .4); G = grid(nx, nz_)[:, ::-1]; P = np.stack([X, Y, Z], 1); G = G if np.cross(P[G[0][1]] - P[G[0][0]], P[G[0][2]] - P[G[0][0]])[1] > 0 else G[:, ::-1]; n = R.rand(len(X)); s.m.add(P, G, mat, np.stack([X, Z], 1), smooth=True, col=np.repeat((.86 + .22 * n)[:, None], 3, 1)); return s



FIG = {}
def figure(n):
    """쓰러진 병사와 석상에 쓸 굳은 모형: 그림에서 색을 뽑아 정점에 칠한다"""
    if n in FIG: return FIG[n]
    import anime, troops, people2; from PIL import Image; import tempfile; keep = []; old = anime.Person.save; anime.Person.save = lambda s, path, lo=None: keep.append((s, path)); t = tempfile.mkdtemp(); (troops.CAST.get(n) or people2.CAST[n])(t); anime.Person.save = old; s, _ = keep[0]; im = np.asarray(Image.open(f'{t}/{n}.webp').convert('RGBA'), float) / 255; a = s.an; H, W = im.shape[:2]; px = im[(a['uv'][:, 1] * H).astype(int).clip(0, H - 1), (a['uv'][:, 0] * W).astype(int).clip(0, W - 1)]; j, w = forge.top4(a['W']); k = len(a['v']); f = a['f'][(px[a['f']][..., 3] > .4).all(1)]
    d = dict(v=a['v'], n=a['n'], uv=a['v'][:, :2] * 2, c=px[:, :3], m=np.tile([.8, 0, 0, 0], (k, 1)), j=j, w=w, f=f); g = cast.clean(s.m.join()); d = {q: np.concatenate([d[q], g[q]]) if q != 'f' else np.concatenate([d['f'], g['f'] + k]) for q in d}; FIG[n] = (d, s.r); return FIG[n]


def frozen(s, n, clip, at, yaw=0, k=1.0, tris=1500, mat=None, frame_=-1):
    d, r = figure(n); d = forge.simplify(d, tris); (R_, H_, _), _ = clip; P, h = R_[frame_], H_[frame_]; q = r.fk(P, h); v = np.zeros_like(d['v']); nn = np.zeros_like(v)
    for i in range(4): b, w = d['j'][:, i].astype(int), d['w'][:, i:i + 1]; v += w * (np.einsum('nij,nj->ni', P[b], d['v'] - r.J[b]) + q[b]); nn += w * np.einsum('nij,nj->ni', P[b], d['n'])
    d = dict(d, v=v, n=nn / np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]); return s.paste(d, at, yaw, k, mat)


_MOV = {}
def clips():
    """쓰러진 자세 등에 쓸 동작"""
    if not _MOV: import moves, moves2, anime; r = anime.load('c', 1.80)[0]; src = rig.Source(os.environ['ADV']); _MOV.update({**moves.hero(r, src), **moves.foe(r), **moves2.hero(r), **moves2.foe(r)})
    return _MOV


# ── 마무리: 면 나누기, 빛 굽기, 걸을 수 있는 땅 ──
def split(d, L):
    """긴 변을 반씩 나눠 빛이 고르게 앉게 한다"""
    d = dict(d); lim = L * L
    for _ in range(9):
        f, v = d['f'], d['v']; e = np.stack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1); l = ((v[e[..., 0]] - v[e[..., 1]]) ** 2).sum(-1); k = np.argmax(l, 1); ar = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2; big = (l[np.arange(len(f)), k] > lim) & (ar > L * .42)
        if not big.any(): break
        E = np.sort(e.reshape(-1, 2), 1); le = np.where(np.repeat(big, 3), l.ravel(), 0); mark = np.unique(E[le > lim], axis=0); key = {tuple(q): i for i, q in enumerate(mark)}; n0 = len(v); mid = {}
        for a in d:
            if a != 'f': x = (d[a][mark[:, 0]] + d[a][mark[:, 1]]) / 2; d[a] = np.concatenate([d[a], x])
        out = []; ek = np.sort(e, 2)
        for t, q in zip(f, ek):
            m = [key.get((q[i][0], q[i][1])) for i in range(3)]; a, b, c = t; mm = [None if x is None else x + n0 for x in m]; ab, bc, ca = mm; k = sum(x is not None for x in mm)
            if k == 0: out.append((a, b, c))
            elif k == 3: out += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
            elif k == 1: out += [(a, ab, c), (ab, b, c)] if ab else [(b, bc, a), (bc, c, a)] if bc else [(c, ca, b), (ca, a, b)]
            else: out += [(b, bc, ab), (ab, bc, c), (ab, c, a)] if ca is None else [(c, ca, bc), (bc, ca, a), (bc, a, b)] if ab is None else [(a, ab, ca), (ab, b, c), (ab, c, ca)]
        d['f'] = np.array(out)
    n = d['n']; d['n'] = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; return d


FC = {0: (1.0, .42, .12), 1: (.22, .60, 1.0), 2: (.95, .16, .22), 3: (.55, .30, 1.0), 4: (.35, 1.0, .62), 5: (1.0, .80, .52)}      # 불빛 색: 주황, 푸른 불, 붉은 불, 보라, 반딧불, 등불


def light(d, fires, sky, sun, suncol, rays=160, probes=None):
    """하늘빛 + 불빛 + 한 번 튕긴 빛을 정점마다 계산한다"""
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
    v, f, n = d['v'], d['f'], d['n']; tm = trimesh.Trimesh(v, f, process=False); T = RayMeshIntersector(tm); alb = np.clip(d['c'], 0, 1) ** 2.2; emi = alb * (d['m'][:, 3:4] ** 1.0) * 5.0; O = v + n * .03; rng = np.random.RandomState(2)
    def skyat(D): h, w = sky.shape[:2]; u = ((np.arctan2(D[:, 0], D[:, 2]) / (2 * pi) + .5) * w).astype(int) % w; y = np.clip(np.arccos(np.clip(D[:, 1], -1, 1)) / pi * h, 0, h * .56).astype(int); return sky[y, u]
    def direct(P, N):
        E = np.zeros((len(P), 3))
        for q_ in fires:
            x, y, z, k, l, b = q_[:6]; fc = FC[int(q_[6]) if len(q_) > 6 else 0]
            c = V(x, y + .5 * k, z); D = c - P; r = np.linalg.norm(D, axis=1); rad = 7 + 9 * k; ok = np.flatnonzero((r < rad * 1.6)); q = D[ok] / r[ok, None]; nl = np.clip((q * N[ok]).sum(1), 0, 1) if N is not None else np.full(len(ok), .5); g = nl > 0; ok, q, nl = ok[g], q[g], nl[g]
            if not len(ok): continue
            h = T.intersects_first(P[ok], q); far = np.full(len(ok), 1e9); g = h >= 0; fn = tm.face_normals[h[g]]; far[g] = ((v[f[h[g], 0]] - P[ok[g]]) * fn).sum(1) / np.where(np.abs((q[g] * fn).sum(1)) < 1e-6, 1e-6, (q[g] * fn).sum(1)); vis = far > r[ok] - .55 * max(1, k); w = 11.0 * l * (.6 + k) / (r[ok] ** 2 + 1.2) * nl * vis * np.clip(1 - (r[ok] / (rad * 1.6)) ** 4, 0, 1) ** 2; E[ok] += w[:, None] * np.array(fc)
        return E
    def sunlit(P, N): nl = np.clip(N @ sun, 0, 1); hit = T.intersects_any(P, np.tile(sun, (len(P), 1))); return (nl * ~hit)[:, None] * suncol
    D0 = direct(O, n); rad = alb * (D0 + sunlit(O, n) * .9 / pi * 1.0) + emi; frad = rad[f].mean(1)
    def gather(P, N, rays, full=False):
        E = np.zeros((len(P), 3)); B = 40000000 // rays // 8
        for a in range(0, len(P), B):
            p, q = P[a:a + B], None if N is None else N[a:a + B]; m = len(p); r = rng.normal(size=(m, rays, 3)); r /= np.linalg.norm(r, axis=2)[..., None]
            if q is not None: r = r + q[:, None] * 1.001; r /= np.linalg.norm(r, axis=2)[..., None]                       # 코사인 분포
            r = r.reshape(-1, 3); h = T.intersects_first(np.repeat(p, rays, 0), r); L = np.where((h < 0)[:, None], skyat(r) * 1.15, np.where(((tm.face_normals[h] * r).sum(1) < 0)[:, None], frad[h], .0)); E[a:a + B] = np.minimum(L, 12).reshape(m, rays, 3).mean(1)
        return E
    E = gather(O, n, rays) + D0; rad2 = alb * E + emi; frad[:] = rad2[f].mean(1) + (alb * sunlit(O, n) / pi)[f].mean(1); E = gather(O, n, rays) + D0
    pr = None
    if probes is not None:
        up, dn = np.tile([0, 1., 0], (len(probes), 1)), np.tile([0, -1., 0], (len(probes), 1)); pr = np.stack([gather(probes, up, 256) + direct(probes, None) * .7, gather(probes, dn, 256) + direct(probes, None) * .5], 1)
    return E, pr


def unseen(d, eyes, n=84, seed=3, reach=150, keep=None, extra=None):
    """플레이어가 갈 수 있는 곳 어디에서도 보이지 않는 면을 지운다"""
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
    v, f = d['v'], d['f']; tm = trimesh.Trimesh(v, f, process=False); T = RayMeshIntersector(tm); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]; seen = np.zeros(len(f), bool); r = np.random.RandomState(seed); C = v[f].mean(1); from scipy.spatial import cKDTree; NN = cKDTree(eyes).query(C, 24)[1]
    if keep is not None: seen |= keep(C, fn)                                                    # 걷는 바닥은 언제나 남긴다
    def look(i, c):
        w = r.dirichlet((1, 1, 1), len(i)); P = (v[f[i]] * w[..., None]).sum(1); P = P + fn[i] * (np.where(((c - P) * fn[i]).sum(1) > 0, 1, -1) * .015)[:, None]; D = c - P; L = np.linalg.norm(D, axis=1); ok = L < reach; i, P, D, L = i[ok], P[ok], D[ok] / L[ok, None], L[ok]; h = T.intersects_first(P, D); far = np.full(len(i), 1e9); g = h >= 0; q = fn[h[g]]; far[g] = ((v[f[h[g], 0]] - P[g]) * q).sum(1) / np.where(np.abs((D[g] * q).sum(1)) < 1e-6, 1e-6, (D[g] * q).sum(1)); seen[i[far > L]] = True
    for k in range(n): i = np.flatnonzero(~seen); look(i, eyes[NN[i, r.randint(24, size=len(i))]] if k % 2 else eyes[r.randint(len(eyes), size=len(i))])
    for e in (extra if extra is not None else []):                                              # 연출 카메라 자리는 하나하나 따로 본다
        for _ in range(4): i = np.flatnonzero(~seen); look(i, np.repeat(np.array(e, float)[None], len(i), 0))
    return cast.clean({**d, 'f': f[seen]})


def rgbm(E):
    """밝은 빛까지 1바이트 넷에 담는다"""
    E = np.clip(E, 0, 7.9); m = np.clip(np.ceil(E.max(1) / 8 * 255), 1, 255) / 255; return np.concatenate([forge.u8(np.sqrt(E / (m[:, None] * 8))), np.round(m[:, None] * 255).astype(np.uint8)], 1)


def field(s, x0, x1, z0, z1, c, boxes, walk):
    """벽까지의 거리(m)를 칸마다 적은 지도. 음수는 벽 속"""
    from scipy.ndimage import distance_transform_edt as edt
    X, Z = np.meshgrid(np.arange(x0, x1, c) + c / 2, np.arange(z0, z1, c) + c / 2); free = walk(X, Z)
    for (x, z, a, b, y) in boxes: t = radians(y); u = (X - x) * cos(t) - (Z - z) * sin(t); w = (X - x) * sin(t) + (Z - z) * cos(t); free &= ~((abs(u) < a) & (abs(w) < b))
    return (edt(free) - edt(~free)) * c




# ── 자연물 ──
BARK = M('#5a4a44', .9, 0, 'rock', tile=.7); SNOW = M('#dfe8f4', .75, 0, 'plain', tile=.5); BONE = M('#d8ccb4', .7, 0, 'rock', tile=.45); ICE = M('#8fc4e8', .18, .1, 'plain', tile=.4); GRASS = M('#3f6a4a', .95, 0, 'dirt', tile=.4); MOSS = M('#4a6a4e', .95, 0, 'rock', tile=.5); MARB = M('#c9c4d2', .45, 0, 'plain', tile=.5)


def sway(s, v, f, mat, w, uv=None, **k):
    """바람에 흔들리는 면. w: 점마다 흔들리는 정도(0~1)"""
    a = s.m.N; s.m.add(v, f, mat, uv if uv is not None else np.asarray(v)[:, [0, 1]], smooth=True, **k); b = s.m.N; s.sw = getattr(s, 'sw', []); s.sw.append((a, b, np.asarray(w, float))); return s


def leaf(rs, c, rad, n, size, col, s, mat, droop=0.0, sh=.55, wt=.6):
    """잎 뭉치: 둥근 덩어리 겉에 잎 모양 조각을 겹겹이 붙인다. 법선은 덩어리 바깥쪽이라 부드럽게 빛난다"""
    rad = np.broadcast_to(rad, 3); D = rs.normal(size=(n, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; D[:, 1] = np.where(D[:, 1] < -.35, -D[:, 1], D[:, 1]); r = (.72 + .28 * rs.rand(n) ** .5)[:, None]; P = np.array(c) + D * rad * r; t = np.cross(D, rs.normal(size=(n, 3))); t /= np.linalg.norm(t, axis=1)[:, None]; b = np.cross(D, t); t = t * .8 + D * .35; z = size * rs.uniform(.65, 1.3, n)[:, None]; V_ = np.stack([P - t * z, P + b * z * .55 + D * z * .15, P + t * z * 1.1 - V(0, droop, 0) * z, P - b * z * .55 + D * z * .15], 1).reshape(-1, 3); F = (np.arange(n)[:, None] * 4 + np.array([[0, 1, 2, 0, 2, 3]])).reshape(-1, 3); N = np.repeat(D * [1, 1, 1] + [0, .35, 0], 4, 0); N /= np.linalg.norm(N, axis=1)[:, None]; k = (sh + (1 - sh) * np.clip((D[:, 1] * .5 + .5) * r[:, 0], 0, 1)) * rs.uniform(.82, 1.15, n); C = np.repeat(k[:, None] * rgb(col), 4, 0)
    a = s.m.N; s.m.add(V_, F, mat, V_[:, [0, 1]], n=N, col=np.clip(C, 0, 1)); s.sw = getattr(s, 'sw', []); s.sw.append((a, s.m.N, np.full(s.m.N - a, wt))); return s


def tree(s, x, z, h=9, r=.38, col='#3a6a58', leaves=130, spread=1.0, seed=0, y=0, lean=0.0, bare=False, size=.55, bark=None, block=True, limbs=6):
    """굽은 줄기와 뿌리, 가지 끝의 잎 뭉치"""
    rs = np.random.RandomState(seed + int(abs(x * 31 + z * 17)) % 9999); bark = bark or BARK; a0 = rs.uniform(0, 2 * pi); P = [V(x, y - .3, z)]; d = V(sin(a0) * .10 + lean, 1, cos(a0) * .10)
    for i in range(7): d = nz(d + rs.normal(size=3) * [.10, 0, .10]); P.append(P[-1] + d * h / 9)
    v, f, u = tube(P, [r * (1.7 if i == 0 else 1.15 - .095 * i) for i in range(8)], 9, False); v += rs.normal(size=v.shape) * r * .06; s.add(v, f, bark, u, crease=60)
    for i in range(5): a = 2 * pi * i / 5 + rs.uniform(-.3, .3); q = V(sin(a), 0, cos(a)); v, f, u = tube([V(x, y + .55 * r * 2, z) + q * r * .4, V(x, y + .16, z) + q * r * 1.7, V(x, y - .15, z) + q * r * rs.uniform(2.6, 3.8)], [r * .55, r * .36, r * .10], 6, False); s.add(v, f, bark, u, crease=60)
    T = [P[-1]]
    for i in range(limbs):
        a = 2 * pi * i / limbs + rs.uniform(-.4, .4); b = P[4 + i % 4]; L = h * rs.uniform(.20, .36) * spread; q = [b, b + V(sin(a) * L * .45, L * .30, cos(a) * L * .45), b + V(sin(a) * L, L * rs.uniform(.35, .75), cos(a) * L)]; v, f, u = tube(q, [r * .42, r * .26, r * .07], 6, False); s.add(v, f, bark, u, crease=60); T.append(q[-1])
        if bare: g = q[-1]; [s.add(*(lambda w: (w[0], w[1], bark, w[2]))(tube([g - (g - q[1]) * .3 * k, g + V(rs.uniform(-1, 1), rs.uniform(.2, 1), rs.uniform(-1, 1)) * L * .35], [r * .10, r * .02], 4, False)), crease=60) for k in range(3)]
    if not bare: lm = M('#ffffff', .9, 0, 'plain', tile=.6); [leaf(rs, t + V(0, h * .03, 0), (h * .17 * spread * rs.uniform(.8, 1.15), h * .125, h * .17 * spread), leaves // len(T), size * h / 9, col, s, lm) for t in T]
    if block: s.block(x, z, r * 2.2, r * 2.2)
    return s


def grass(s, n, area, col='#4a7a56', h=.32, seed=1, keep=None, y=None, w=.030, wt=1.0, tip=1.5):
    """풀 포기: 세 갈래씩"""
    rs = np.random.RandomState(seed); x0, x1, z0, z1 = area; X = rs.uniform(x0, x1, n); Z = rs.uniform(z0, z1, n); k = np.ones(n, bool) if keep is None else keep(X, Z); X, Z = X[k], Z[k]; n = len(X); Y = np.zeros(n) if y is None else y(X, Z); q = 4; A = rs.uniform(0, 2 * pi, (n, q)); H = h * rs.uniform(.5, 1.4, (n, q)); L = rs.uniform(.1, .55, (n, q)) * H; ox, oz = rs.normal(size=(n, q)) * .05, rs.normal(size=(n, q)) * .05; bx, bz = X[:, None] + ox, Z[:, None] + oz; W = w * rs.uniform(.7, 1.4, (n, q)); Y = np.repeat(Y[:, None], q, 1)
    p0 = np.stack([bx - np.cos(A) * W, Y - .02, bz + np.sin(A) * W], -1); p1 = np.stack([bx + np.cos(A) * W, Y - .02, bz - np.sin(A) * W], -1); p2 = np.stack([bx + np.sin(A) * L, Y + H, bz + np.cos(A) * L], -1); v = np.stack([p0, p1, p2], 2).reshape(-1, 3); f = np.arange(len(v)).reshape(-1, 3); c = rgb(col) * rs.uniform(.7, 1.2, (n * q, 1)); C = np.stack([c * .45, c * .45, np.clip(c * tip, 0, 1)], 1).reshape(-1, 3); a = s.m.N; s.m.add(v, f, M('#ffffff', .95, 0, 'plain', tile=1), v[:, [0, 2]], n=np.tile([0, 1., 0], (len(v), 1)), col=C); s.sw = getattr(s, 'sw', []); s.sw.append((a, s.m.N, np.tile([0, 0, wt], n * q))); return s


def rockpile(s, x, z, r=1.2, y=0, mat=None, seed=0, n=1, flat=.8, block=True, snow=False):
    rs = np.random.RandomState(seed + int(abs(x * 13 + z * 7)) % 9999); mat = mat or ROCK
    for i in range(n):
        q = r * (1 if i == 0 else rs.uniform(.35, .65)); a = rs.uniform(0, 2 * pi); o = V(0, 0, 0) if i == 0 else V(cos(a) * r * 1.1, 0, sin(a) * r * 1.1); v, f, u = ball(1, seg=12); d = 1 + .20 * np.sin(v @ rs.normal(size=3) * 3 + rs.rand() * 6) + .14 * np.sin(v @ rs.normal(size=3) * 5 + rs.rand() * 6) + .10 * np.sin(v @ rs.normal(size=3) * 8); v = v * d[:, None] * V(q, q * flat, q * rs.uniform(.8, 1.2)); s.add(move(v, ry(rs.uniform(0, 360)), (x + o[0], y + q * flat * .35, z + o[2])), f, mat, None, crease=38)
        if snow: t = v[:, 1] > q * flat * .25; w = v * V(1.03, 1.0, 1.03) + V(0, q * .10, 0); g = f[t[f].all(1)]; s.add(move(w, ry(0), (x + o[0], y + q * flat * .35, z + o[2])), g, SNOW, None, crease=60) if len(g) else None
    if block: s.block(x, z, r * 1.7, r * 1.7, 0, r < 1.4)
    return s


def rib(s, x, z, yaw, w, h, r=.32, mat=None, seed=0, tip=.12, y=0, lean=0.0):
    """땅에서 솟아 하늘로 굽은 거대한 갈비뼈 한 쌍"""
    rs = np.random.RandomState(seed)
    for e in (-1, 1):
        P = []
        for i in range(12): t = i / 11; a = t * 2.35; P.append(ry(yaw) @ V(e * (w * (.62 + .5 * sin(a * .95 + .2)) - w * .55 * t ** 3), h * (1 - (1 - t) ** 1.7) - .8, lean * t * h + rs.normal() * .05) + V(x, y, z))
        v, f, u = tube(P, [r * (1.25 - .95 * (i / 11) ** 1.5) for i in range(12)], 9, True, flat=(1, .72)); s.add(v, f, mat or BONE, u, crease=70)
    return s


def spine(s, pts, r=.7, n=16, mat=None):
    """등뼈 마디"""
    P = np.array(pts, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    for i in range(n):
        t = L[-1] * i / (n - 1); c = np.array([np.interp(t, L, P[:, k]) for k in range(3)]); d = nz(np.array([np.interp(min(L[-1], t + .3), L, P[:, k]) for k in range(3)]) - np.array([np.interp(max(0, t - .3), L, P[:, k]) for k in range(3)])); q = r * (1 - .55 * (i / (n - 1)) ** 1.5); X = nz(np.cross(V(0, 1, 0), d)); Y = np.cross(d, X); T = np.stack([X, Y, d], 1); v, f, u = ball((q, q * .85, q * .55), (0, 0, 0), 10); s.add(move(v, T, c), f, mat or BONE, u, crease=70); v, f, u = tube([V(0, q * .6, 0), V(0, q * 2.0, -q * .7)], [q * .28, q * .06], 6); s.add(move(v, T, c), f, mat or BONE, u, crease=70); [s.add(*(lambda w: (move(w[0], T, c), w[1], mat or BONE, w[2]))(tube([V(e * q * .7, q * .1, 0), V(e * q * 1.6, q * .2, 0)], [q * .24, q * .08], 6)), crease=70) for e in (-1, 1)]
    return s


def skull(s, x, z, yaw, k=1.0, y=0, mat=None, tilt=0, jaw=22):
    """용의 머리뼈. 길이가 약 4m x k"""
    mat = mat or BONE; T = lambda v: move(v, ry(yaw) @ rx(tilt), (x, y, z), k); hole = M('#120d12', .95)
    def loftz(R_, m=14): v, f = loft([[(cos(2 * pi * j / m) * w * (1 - .25 * max(0, -sin(2 * pi * j / m))), c + sin(2 * pi * j / m) * h_, q) for j in range(m)] for q, w, h_, c in R_]); return v, f
    v, f = loftz([(-1.3, .25, .3, 1.35), (-1.0, .72, .62, 1.30), (-.4, .84, .70, 1.20), (.3, .70, .56, 1.02), (1.0, .50, .40, .86), (1.7, .46, .34, .74), (2.2, .38, .28, .66), (2.45, .16, .14, .60)]); s.m.add(T(v), f, mat, crease=48)
    J_ = rx(jaw); v, f = loftz([(0, .55, .20, 0), (.8, .46, .17, 0), (1.8, .36, .14, 0), (2.8, .26, .12, .04), (3.1, .08, .06, .06)]); s.m.add(T(move(v, J_, (0, .52, -.85))), f, mat, crease=48)
    for e in (-1, 1):
        v, f, u = ball((.24, .22, .30), (e * .60, 1.42, .12), 12); s.m.add(T(v), f, hole, u); v, f, u = ball((.10, .08, .16), (e * .20, .92, 2.1), 8); s.m.add(T(v), f, hole, u); v, f, u = tube([(e * .55, 1.75, -.75), (e * .95, 2.15, -1.5), (e * 1.15, 2.35, -2.4), (e * 1.05, 2.75, -3.1)], [.26, .20, .12, .01], 9); s.m.add(T(v), f, mat, u, crease=70)
        for i in range(8): z_ = .25 + i * .27; w_ = np.interp(z_, [0, 1, 2.3], [.60, .46, .30]); v, f, u = tube([(e * w_, .60 - .02 * i, z_), (e * w_ * 1.02, .30 - .10 * (i in (5, 6)), z_ + .03)], [.075, .006], 6); s.m.add(T(v), f, mat, u, crease=70); q = J_ @ V(e * w_ * .84, .12, z_ + .75) + V(0, .52, -.85); g = J_ @ V(e * w_ * .84, .42, z_ + .78) + V(0, .52, -.85); v, f, u = tube([q, g], [.060, .005], 6); s.m.add(T(v), f, mat, u, crease=70)
    return s


def column(s, x, z, h=9, r=.62, mat=None, trim=None, broken=0, block=True, y=0, seg=20):
    mat, trim = mat or MARB, trim or TRIMS; hh = broken or h; s.box((r * 2.9, .5, r * 2.9), (x, y + .25, z), trim, 0, .06); fl = lambda a, y_: 1 - .055 * (abs(sin(a * 8)) ** 1.5); v, f, u = lathe([(r * 1.25, .5), (r * 1.12, .72), (r * 1.0, .95), (r * .96, hh * .5), (r * .88, hh - (0 if broken else .8))], seg * 2, fl); s.add(v, f, mat, u, (x, y, z), crease=40)
    if not broken: v, f, u = lathe([(r * .90, h - .85), (r * 1.05, h - .60), (r * 1.35, h - .22), (r * 1.40, h)], seg); s.add(v, f, trim, u, (x, y, z), crease=40); s.box((r * 3.0, .4, r * 3.0), (x, y + h + .15, z), trim, 0, .05)
    if block: s.block(x, z, r * 2.4, r * 2.4)
    return s


def crystal(s, x, z, h=2.4, y=0, mat=None, n=6, seed=0, block=True, spread=.5):
    """바닥에서 솟은 결정"""
    rs = np.random.RandomState(seed + int(abs(x * 11 + z * 23)) % 9999); mat = mat or M('#c02038', .25, .2, 'plain', glow=.35)
    for i in range(n): q = h * (1 if i == 0 else rs.uniform(.25, .65)); r_ = q * rs.uniform(.10, .15); a = rs.uniform(0, 2 * pi); t = rs.uniform(8, 38) * (0.3 if i == 0 else 1); v, f, u = lathe([(r_ * .8, -.3), (r_, 0), (r_ * .92, q * .72), (.001, q)], 6); s.add(move(v, ry(np.degrees(a)) @ rx(t), (x + sin(a) * spread * (i > 0) * h * .25, y, z + cos(a) * spread * (i > 0) * h * .25)), f, mat, u, crease=10)
    if block: s.block(x, z, h * .45, h * .45, 0, True)
    return s


def sheet(s, v, f, mat, uv=None, th=.05, col=None):
    """얇은 천이나 천장: 앞뒤를 살짝 띄운 두 겹으로 만들어 빛이 깨끗하게 앉는다"""
    v, f = np.asarray(v, float), np.asarray(f, int); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.zeros_like(v); [np.add.at(n, f[:, i], fn) for i in range(3)]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    for q, g in ((1, f), (-1, f[:, ::-1])): s.m.add(v + n * th / 2 * q, g, mat, uv, n=n * q, **({} if col is None else dict(col=col)))
    return s


def terrain(s, x0, x1, z0, z1, hfn, mat, step=1.0, colfn=None, uvk=1.0):
    """높낮이가 있는 땅"""
    nx, nz_ = int(round((x1 - x0) / step)) + 1, int(round((z1 - z0) / step)) + 1; X, Z = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(z0, z1, nz_), indexing='ij'); X, Z = X.ravel(), Z.ravel(); Y = hfn(X, Z); G_ = grid(nx, nz_); P = np.stack([X, Y, Z], 1); G_ = G_ if np.cross(P[G_[0][1]] - P[G_[0][0]], P[G_[0][2]] - P[G_[0][0]])[1] > 0 else G_[:, ::-1]; n = R.rand(len(X)); C = np.repeat((.86 + .22 * n)[:, None], 3, 1) if colfn is None else colfn(X, Z) * (.88 + .20 * n)[:, None]; s.m.add(P, G_, mat, np.stack([X, Z], 1) * uvk, smooth=True, col=np.clip(C, 0, 1.4)); return s


def fbm2(x, z, s=.05, o=4, seed=0):
    """부드러운 높낮이 잡음 (-1~1쯤)"""
    r = np.random.RandomState(seed); x, z = np.asarray(x, float), np.asarray(z, float); y = np.zeros(np.broadcast(x, z).shape); a = 1; t = 0
    for i in range(o):
        for _ in range(3): d = r.normal(size=2); d = d / np.linalg.norm(d) * s * 2 ** i * 2 * pi; y = y + a / 3 * np.sin(x * d[0] + z * d[1] + r.rand() * 6.28)
        t += a; a *= .5
    return y / t * 1.6


# ── 저장: 보이지 않는 면 지우기 → 나누기 → 빛 굽기 → 묶기 ──
def bake(s, out, box, walk, sun, suncol, hfn=None, eyes_y=(.5, 1.8, 3.4), extra_eyes=None, camwalk=None, cut=2.3, rays=200, chunk=14, far=150, sky=None, gain=1.0, cell=.25, meta=None, sunbake=1.0, skyk=1.0, cull=True, xs=(-7, 7), camx=True):
    t0 = time.time(); x0, x1, z0, z1 = box; hh = lambda X, Z: np.zeros(np.broadcast(X, Z).shape) if hfn is None else hfn(np.asarray(X, float), np.asarray(Z, float)); sw = np.zeros(s.m.N); [sw.__setitem__(slice(a, b), w) for a, b, w in getattr(s, 'sw', [])]; d = s.m.join(); d['sw'] = sw; d = cast.clean(d); print('모형', len(d['v']), len(d['f']), f'{time.time() - t0:.0f}초', flush=True)
    if cull: X, Z = np.meshgrid(np.arange(x0, x1, 1.7), np.arange(z0, z1, 1.7)); ok = walk(X, Z); H = hh(X, Z); E = [np.stack([X[ok], H[ok] + y, Z[ok]], 1) for y in eyes_y]; E += [np.array(extra_eyes, float)] if extra_eyes is not None else []; d = unseen(d, np.concatenate(E), reach=far, extra=extra_eyes, keep=lambda c, fn: (fn[:, 1] > .6) & walk(c[:, 0], c[:, 2]) & (np.abs(c[:, 1] - hh(c[:, 0], c[:, 2])) < .6)); print('보이는 면', len(d['f']), f'{time.time() - t0:.0f}초', flush=True)
    d = split(d, cut); sky = np.load(sky or os.environ['SKY']).astype(np.float32); q = sky.shape[0] // 64; sky = sky[:q * 64, :q * 128].reshape(64, q, 128, q, 3).mean((1, 3)) * skyk; sun = nz(V(*sun)); px, pz = np.arange(x0, x1 + .1, 2.0), np.arange(z0, z1 + .1, 2.0); Z, X = np.meshgrid(pz, px, indexing='ij'); pr = np.stack([X.ravel(), hh(X, Z).ravel() + 1.3, Z.ravel()], 1)
    E, pb = light(d, s.fires, sky, sun, np.array(suncol) * sunbake, rays, pr); d['l'] = rgbm(E * gain); pb = pb * gain; d['ao'] = np.clip(.55 + .45 * np.clip(E.mean(1) / max(.05, np.percentile(E.mean(1), 70)), 0, 1), 0, 1); print('나눔', len(d['v']), len(d['f']), '빛', E.mean(0).round(3), pb.mean((0, 1)).round(3), f'{time.time() - t0:.0f}초', flush=True)
    cz = d['v'][d['f']].mean(1); key = np.clip(((cz[:, 2] - z0) / chunk).astype(int), 0, 60) * 4 + np.digitize(cz[:, 0], list(xs)); chunks, off, V0, parts = [], 0, 0, []; lo, hi = d['v'].min(0), d['v'].max(0); c, h = (lo + hi) / 2, max(hi - lo) / 2
    for k in np.unique(key):
        f = d['f'][key == k]; u, f2 = np.unique(f, return_inverse=True); f2, o = forge.reorder(f2.reshape(-1, 3), len(u)); g = {a: x[u][o] for a, x in d.items() if a != 'f'}; b = g['v']; chunks.append(dict(a=off, n=f2.size, b=[*b.min(0).round(2).tolist(), *b.max(0).round(2).tolist()])); parts.append((g, f2 + V0)); off += f2.size; V0 += len(b)
    g = {a: np.concatenate([p[0][a] for p in parts]) for a in parts[0][0]}; f = np.concatenate([p[1] for p in parts]); n = len(g['v']); A = dict(pos=np.concatenate([np.round((g['v'] - c) / h * 32767), np.round(g['sw'][:, None].clip(0, 1) * 32767)], 1).astype('<i2'), nrm=np.concatenate([np.round(g['n'] * 127), np.zeros((n, 1))], 1).astype('i1'), uv=(np.round(g['uv'] * 512).astype(np.int64) & 0xffff).astype('<u2').view('<i2'), col=np.concatenate([forge.u8(np.sqrt(np.clip(g['c'], 0, 1) ** 2.2)), forge.u8(g['ao'])[:, None]], 1), mat=np.concatenate([forge.u8(g['m'][:, :2]), np.round(g['m'][:, 2:3] * 255).astype(np.uint8), forge.u8(g['m'][:, 3:4])], 1), lit=g['l'], idx=f.ravel().astype('<u4' if n > 65535 else '<u2'))
    full = field(s, *box, cell, s.solid + s.low, walk); tall = field(s, *box, .5, s.solid, camwalk or walk); enc = lambda a: np.clip(np.round(a / 4 * 127) + 128, 0, 255).astype(np.uint8); A.update(nav=enc(full).ravel(), cam=enc(tall).ravel(), probe=rgbm(pb.reshape(-1, 3)))
    gx, gz = np.arange(x0, x1 + .01, .5), np.arange(z0, z1 + .01, .5); X, Z = np.meshgrid(gx, gz); A['hgt'] = np.clip(np.round(hh(X, Z) * 100), -32000, 32000).astype('<i2').ravel()
    m = dict(mesh=dict(center=c.tolist(), half=float(h), verts=n, tris=len(f), chunks=chunks), fires=[[round(float(x), 2) for x in q] for q in s.fires], nav=dict(x=x0, z=z0, c=cell, w=full.shape[1], h=full.shape[0]), cam=dict(x=x0, z=z0, c=.5, w=tall.shape[1], h=tall.shape[0]), probe=dict(x=x0, z=z0, c=2, w=len(px), h=len(pz)), hgt=dict(x=x0, z=z0, c=.5, w=len(gx), h=len(gz)), props=s.props, box=[*lo.round(1).tolist(), *hi.round(1).tolist()], bound=[max(lo[0], x0 - 14), max(lo[1], -14), max(lo[2], z0 - 10), min(hi[0], x1 + 14), min(hi[1], 40), min(hi[2], z1 + 14)], **(meta or {}))
    m['bound'] = [round(float(q), 1) for q in m['bound']]; print('저장', n, len(f), forge.save(out, m, A) // 1024, 'KB', '불', len(s.fires), f'{time.time() - t0:.0f}초', flush=True)
