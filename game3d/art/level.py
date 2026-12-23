"""1장 무대: 불타는 성문 거리(z -8~66) → 석상 광장(66~106) → 끊긴 다리(106~142) → 성문 앞 마당(142~192).
python level.py 출력.json   (SKY=하늘.npy 가 있으면 하늘빛도 굽는다)"""
import sys, os, numpy as np, forge, cast, rig, moves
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
def figures():
    for n in ('soldier', 'knight', 'rifle'): f = cast.CAST[n][0](); d = cast.clean(f.m.join()); FIG[n] = (forge.simplify(d, 21000 if n == 'knight' else 1500), f.r)


def build():
    s = Level(); figures(); P = lambda n, c, i=-1: (c[n][0][0][i], c[n][0][1][i]); HM = moves.hero(FIG['soldier'][1], rig.Source(os.environ['ADV'])); KM = moves.foe(FIG['knight'][1])
    # ── 거리 ──
    s.floor(-6.2, 6.2, -9, 67, COB, hfn=lambda x, z: .10 * (1 - min(1, abs(x) / 5.5) ** 2) - .05)
    for e in (-1, 1): s.box((1.0, .24, 76), (e * 5.7, .08, 29), STONE, 0, .05)                       # 갓돌
    zs, k = -6.0, 0
    for e in (-1, 1):
        z = -7.0 + (2.0 if e > 0 else 0); i = 0
        while z < 62:
            w = R.uniform(6.2, 8.4); 
            if z + w > 66: break
            s.house(e * 6.1, z + w / 2, -90 * e, w, R.uniform(6, 7.5), R.uniform(2.9, 3.4), R.uniform(2.7, 3.1), 3 if R.rand() < .45 else 2, 1.0 if (i + (e > 0)) % 3 == 1 else 0.0, None, R.rand() < .68); z += w + (R.choice([0.05, 0.05, .9]) if i % 2 else .05); i += 1
        s.block(e * 7.4, 29, 2.4, 80)
    s.wall((-6.6, -9.4), (6.6, -9.4), 6.5, 1.6); s.rubble(0, -7.2, 3.4, 40, 0, 2.4, True); s.block(0, -8.4, 13, 3.4); s.tower(-8.4, -9.4, 2.4, 13)
    s.arch(0, 36.5, 0, 7.6, 5.6, 2.6, 8.6); [s.box((2.6, 8.6, 2.6), (e * 5.05, 4.3, 36.5), STONE) for e in (-1, 1)]; [s.block(e * 5.0, 36.5, 2.4, 2.6) for e in (-1, 1)]; [s.box((.5, .9, .9), (x, 9.0, 36.5 + q * 1.1), STONE, 0, .04) for x in np.arange(-6, 6.1, 1.7) for q in (-1, 1)]; s.banner(0, 8.3, 35.05, 180, 1.7, 2.6); s.banner(0, 8.3, 37.95, 0, 1.7, 2.6)                          # 거리를 가로지르는 문루
    s.cart(-3.2, 12.5, 24, 0); s.cart(3.6, 27.5, -62, 26); s.cart(3.0, 53.0, 100, 0); s.cart(-.6, 54.2, 82, -20)
    for x, z in ((-4.6, 6), (4.6, 19.5), (-4.6, 32.6), (4.6, 40.6), (-4.6, 50), (4.6, 62.6), (-4.7, 63)): s.brazier(x, z)
    s.rubble(4.4, 9.5, 1.5, 14, 0, .8); s.rubble(-4.5, 23.5, 1.7, 16, 0, 1.0, True); s.rubble(4.6, 47, 1.6, 14, 0, .8); s.rubble(-4.8, 57.5, 1.4, 12, 0, .7)
    for x, z, y, n, q in ((2.2, 5.2, 40, 'soldier', 'slain'), (-1.8, 17.0, 200, 'soldier', 'die'), (3.2, 22.4, 130, 'rifle', 'die'), (-3.0, 41.2, 80, 'soldier', 'slain'), (1.5, 48.8, 300, 'soldier', 'die'), (-9.8, 74, 30, 'rifle', 'slain'), (10.5, 92, 160, 'soldier', 'die'), (7.4, 78, 250, 'soldier', 'slain'), (-14, 158, 60, 'soldier', 'die'), (12.5, 151, 210, 'soldier', 'slain'), (17, 166, 100, 'rifle', 'die')): s.paste(s.body(n, 0, 0, 0, P(q, HM)), (x, .02, z), y)
    s.props['barrel'] += [(-4.5, 14.6, 0), (-3.9, 15.2, 40), (4.7, 31.5, 10), (4.1, 30.8, 80), (-4.7, 45.2, 0), (4.6, 56.4, 30), (3.9, 57.0, 0), (-4.8, 28.4, 0)]; s.props['crate'] += [(-4.6, 16.4, 12), (4.6, 24.0, 30), (-4.4, 46.4, 70), (4.7, 44.6, 20), (-4.6, 35 - 6, 50), (13.4, 73.5, 20), (12.7, 74.6, 60), (-13.5, 98, 10)]
    # ── 석상 광장 ──
    C = V(0, 0, 86); n = 26
    for i, r0 in enumerate(np.arange(0, 20.2, .8)): pass
    rs = np.linspace(0, 20.6, 27); th = np.linspace(0, 2 * pi, 97); v = np.array([(sin(t) * r, .02 * sin(r * 2) * cos(t * 5), 86 + cos(t) * r) for r in rs for t in th]); G = grid(27, 97); G = G if np.cross(v[G[200][1]] - v[G[200][0]], v[G[200][2]] - v[G[200][0]])[1] > 0 else G[:, ::-1]; ring = np.array([(1.0, .62, .55) if abs(r - 9.5) < .5 or abs(r - 15.5) < .5 else (.92, .9, .92) for r in rs for t in th]) * (.88 + .2 * R.rand(len(v)))[:, None]; s.m.add(v, G, COB, v[:, [0, 2]], col=ring, smooth=True)
    for i in range(3): r = 3.6 - i * .55; v, f, u = lathe([(r, i * .32), (r, i * .32 + .30), (r - .06, i * .32 + .34), (.01, i * .32 + .34)], 8 if i == 2 else 28); s.add(v, f, STONE, u, tuple(C), crease=30)
    s.box((2.7, 2.6, 2.7), (0, 2.3, 86), TRIMS, 0, .10); s.box((3.1, .3, 3.1), (0, 3.65, 86), STONE, 0, .06); s.paste(s.body('knight', 0, 0, 0, P('k_idle', KM, 0)), (0, 3.8, 86), 180, 4.6, M('#8a8690', .92, 0, 'rock', tile=.22)); s.solid.append((0, 86, 3.4, 3.4, 0)); s.solid.append((0, 86, 3.4, 3.4, 45))
    gaps = [(180, 19), (0, 17)]; N = 40                                                             # 광장을 두른 집들 (입구 두 곳은 비운다)
    a = 24.0
    while a < 336:
        if abs(a - 180) < 24: a += 8; continue
        w = R.uniform(7.0, 8.6); da = np.degrees(w / 21.4); m = a + da / 2
        if abs(m - 180) < 22 or m > 337: a += 4; continue
        s.house(sin(radians(m)) * 20.4, 86 + cos(radians(m)) * 20.4, m + 180, w * .99, 6, R.uniform(3.0, 3.5), 3.0, 3 if R.rand() < .6 else 2, 1.0 if R.rand() < .3 else 0, None, R.rand() < .7); a += da
    for i in range(60): m = radians(i * 6); (abs((i * 6 + 180) % 360 - 180) > 16 and abs(i * 6 - 180) > 17) and s.block(sin(m) * 21.4, 86 + cos(m) * 21.4, 2.6, 2.2, i * 6)
    for q in (45, 135, 225, 315): m = radians(q); s.brazier(sin(m) * 12.5, 86 + cos(m) * 12.5)
    for q, h in ((80, 5), (100, 5), (262, 5), (280, 5)): m = radians(q); x, z = sin(m) * 17.4, 86 + cos(m) * 17.4; v, f, u = tube([(x, 0, z), (x, h, z)], .06, 6); s.add(v, f, DWOOD, u); s.banner(x, h, z, q + 180, 1.2, 3.0); s.low.append((x, z, .15, .15, 0))
    s.rubble(-10.8, 81.5, 2.0, 18, 0, 1.0, True); s.rubble(12.4, 90.5, 1.7, 15, 0, .9); s.cart(9.5, 98.5, 35, 0); s.cart(-10.5, 95.0, -20, 24)
    for e in (-1, 1): s.wall((e * 6.6, 65.4), (e * 9.4, 68.4), 7.5, 1.4); s.wall((e * 5.6, 105.4), (e * 8.2, 104.2), 8.5, 1.6); s.tower(e * 7.2, 107.4, 2.5, 13, True)
    # ── 끊긴 다리 ──
    hb = lambda x, z: 1.5 * sin(pi * np.clip((z - 106) / 36, 0, 1))
    G0, G1 = 118.5, 130.0; s.marks['gap'] = (G0, G1)
    for z0, z1 in ((104.5, G0), (G1, 143.5)):
        s.floor(-4.2, 4.2, z0, z1, COB, 0, .8, hb); zz = np.arange(z0, z1 - .1, 2.0)
        for e in (-1, 1):
            for a, b in zip(zz, np.append(zz[1:], z1)): m = (a + b) / 2; s.box((.55, .95, b - a + .02), (e * 4.4, hb(0, m) + .42, m), STONE, 0, .04, tilt=rx(-np.degrees(np.arctan2(hb(0, b) - hb(0, a), b - a)))); s.box((.75, .16, b - a + .02), (e * 4.4, hb(0, m) + .95, m), TRIMS, 0, .03, tilt=rx(-np.degrees(np.arctan2(hb(0, b) - hb(0, a), b - a))))
            s.block(e * 4.6, (z0 + z1) / 2, .9, z1 - z0)
        s.box((9.4, 5, z1 - z0), (0, -2.9 + hb(0, (z0 + z1) / 2) * .55, (z0 + z1) / 2), STONE2)
    for z, d in ((G0, 1), (G1, -1)):                                                               # 부서진 단면
        for i in range(26): k = R.uniform(.3, .85); v, f = box((k * 1.5, k, k * 1.2), (0, 0, 0), k * .08); s.add(move(v + R.normal(size=v.shape) * k * .05, ry(R.uniform(0, 360)) @ rx(R.uniform(-20, 20))), f, STONE, None, (R.uniform(-4.4, 4.4), hb(0, z) - .35 - R.rand() * 2.4, z + d * R.uniform(-.2, .7)), crease=30)
    for z in (110, 138): s.box((7.4, 26, 5.5), (0, -14.6, z), STONE2)
    for z in (112.5, 136.5): [s.brazier(e * 3.6, z, hb(0, z)) for e in (-1, 1)]
    # 해자: 불타는 골짜기
    X, Z = np.meshgrid(np.linspace(-60, 60, 61), np.linspace(108.8, 141.2, 18), indexing='ij'); v = np.stack([X.ravel(), -13 + 3.2 * sin(X.ravel() * .35) * cos(Z.ravel() * .4) + R.normal(size=X.size) * .5 + 9 * np.clip(np.abs(Z.ravel() - 125) - 9, 0, 9) / 7, Z.ravel()], 1); G = grid(61, 18); G = G if np.cross(v[G[0][1]] - v[G[0][0]], v[G[0][2]] - v[G[0][0]])[1] > 0 else G[:, ::-1]; s.m.add(v, G, ROCK, v[:, [0, 2]], crease=50)
    X, Z = np.meshgrid(np.linspace(-60, 60, 31), np.linspace(116, 134, 6), indexing='ij'); v = np.stack([X.ravel(), np.full(X.size, -12.2), Z.ravel()], 1); s.m.add(v, G2 if (G2 := grid(31, 6)) is not None and np.cross(v[G2[0][1]] - v[G2[0][0]], v[G2[0][2]] - v[G2[0][0]])[1] > 0 else G2[:, ::-1], EMB.but(tile=.18, glow=.8), v[:, [0, 2]])
    for i in range(12): s.fire(R.uniform(-34, 34), -11.6, R.uniform(118, 132), R.uniform(2.2, 4.0), 1.6, True)
    for z, d in ((108.9, -1), (141.1, 1)):
        for e in (-1, 1): s.wall((e * 9.2, z + d * 1.0), (e * 46, z + d * 1.0), 5.5, 1.8, solid=False); s.box((37, 16, 1.4), (e * 27.6, -8, z), STONE2)
    # ── 성문 마당 ──
    s.floor(-27, 27, 141.5, 196, COB, 0, 1.1)
    for e in (-1, 1):
        s.wall((e * 8.0, 143.2), (e * 27.5, 143.2), 6.0, 1.6); s.tower(e * 6.4, 143.4, 2.3, 10.5, False); s.wall((e * 27.2, 143), (e * 27.2, 191), 10.5, 2.4)
        for z in (152, 164, 176): s.box((2.2, 12, 2.6), (e * 26.2, 6, z), STONE, 0, .06); s.banner(e * 24.95, 10.4, z + 6, -90 * e, 1.8, 5.0); s.torch(e * 25.0, 3.0, z, -90 * e)
        s.tower(e * 27.5, 192.5, 4.6, 24); s.wall((e * 13.0, 192.5), (e * 24, 192.5), 15.5, 4.2); s.tower(e * 11.0, 190.5, 3.8, 27)
        for i in range(6): s.box((R.uniform(.9, 1.6), R.uniform(.7, 1.4), R.uniform(.9, 1.5)), (e * R.uniform(8, 22), .4, R.uniform(183, 188)), STONE, R.uniform(0, 90), .08, tilt=rx(R.uniform(-20, 20)))
    s.box((15, 5.0, 4.2), (0, 23.6, 192.8), STONE); [s.box((.9, 1.3, .9), (x, 26.7, 191.2 + q * 3.2), STONE, 0, .05) for x in np.arange(-6.6, 6.7, 1.9) for q in (0, 1)]; s.arch(0, 192.8, 0, 14.4, 19.6, 4.2, 21.3)                                                                      # 큰 성문
    for e in (-1, 1): T = ry(180 - e * 62); [s.box((1.28, 12 - .5 * abs(i - 2) - (3 if i == 0 else 0), .34), tuple(V(e * 7.0, 6.0 - .25 * abs(i - 2) - (1.5 if i == 0 else 0), 189.8) + T @ V(-e * 0 + (i + .5) * 1.3 * -e * -1, 0, 0)), DWOOD, 0, .03, tilt=T) for i in range(5)]; [s.box((6.4, .42, .46), tuple(V(e * 7.0, y, 189.8) + T @ V(3.3 * e, 0, 0)), IRON, 0, .04, tilt=T) for y in (2.2, 5.6, 9.2)]                  # 부서져 열린 문짝
    s.block(0, 190.5, 60, 9)
    for x, z in ((-16, 156), (16, 156), (-19, 172), (19, 172)): s.brazier(x, z)
    s.rubble(-20.5, 181, 3.2, 26, 0, 1.6, True); s.rubble(20.5, 182, 3.4, 28, 0, 1.8, True); s.rubble(-22.5, 160, 2.2, 18, 0, 1.0); s.rubble(22, 148.5, 2.0, 15, 0, .9); s.cart(-21.5, 149.5, 60, 0)
    # 성벽 너머 지붕들
    for i in range(22): e = 1 if i % 2 else -1; s.house(e * R.uniform(30.5, 36), 146 + i * 2.2, -90 * e, 8, 6, 9.5, 3.0, 2, 1.0 if i % 4 == 0 else 0, None, R.rand() < .6, block=False)
    return s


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


def light(d, fires, sky, sun, suncol, rays=160, probes=None):
    """하늘빛 + 불빛 + 한 번 튕긴 빛을 정점마다 계산한다"""
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
    v, f, n = d['v'], d['f'], d['n']; tm = trimesh.Trimesh(v, f, process=False); T = RayMeshIntersector(tm); alb = np.clip(d['c'], 0, 1) ** 2.2; emi = alb * (d['m'][:, 3:4] ** 1.0) * 5.0; O = v + n * .03; rng = np.random.RandomState(2)
    def skyat(D): h, w = sky.shape[:2]; u = ((np.arctan2(D[:, 0], D[:, 2]) / (2 * pi) + .5) * w).astype(int) % w; y = np.clip(np.arccos(np.clip(D[:, 1], -1, 1)) / pi * h, 0, h * .56).astype(int); return sky[y, u]
    def direct(P, N):
        E = np.zeros((len(P), 3))
        for (x, y, z, k, l, b) in fires:
            c = V(x, y + .5 * k, z); D = c - P; r = np.linalg.norm(D, axis=1); rad = 7 + 9 * k; ok = np.flatnonzero((r < rad * 1.6)); q = D[ok] / r[ok, None]; nl = np.clip((q * N[ok]).sum(1), 0, 1) if N is not None else np.full(len(ok), .5); g = nl > 0; ok, q, nl = ok[g], q[g], nl[g]
            if not len(ok): continue
            h = T.intersects_first(P[ok], q); far = np.full(len(ok), 1e9); g = h >= 0; fn = tm.face_normals[h[g]]; far[g] = ((v[f[h[g], 0]] - P[ok[g]]) * fn).sum(1) / np.where(np.abs((q[g] * fn).sum(1)) < 1e-6, 1e-6, (q[g] * fn).sum(1)); vis = far > r[ok] - .55 * max(1, k); w = 11.0 * l * (.6 + k) / (r[ok] ** 2 + 1.2) * nl * vis * np.clip(1 - (r[ok] / (rad * 1.6)) ** 4, 0, 1) ** 2; E[ok] += w[:, None] * np.array([1.0, .42, .12])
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


def unseen(d, eyes, n=72, seed=3):
    """플레이어가 갈 수 있는 곳 어디에서도 보이지 않는 면을 지운다"""
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
    v, f = d['v'], d['f']; tm = trimesh.Trimesh(v, f, process=False); T = RayMeshIntersector(tm); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]; seen = np.zeros(len(f), bool); r = np.random.RandomState(seed)
    for k in range(n):
        i = np.flatnonzero(~seen); w = r.dirichlet((1, 1, 1), len(i)); P = (v[f[i]] * w[..., None]).sum(1); c = eyes[r.randint(len(eyes), size=len(i))]; P = P + fn[i] * (np.where(((c - P) * fn[i]).sum(1) > 0, 1, -1) * .015)[:, None]; D = c - P; L = np.linalg.norm(D, axis=1); ok = L < 150; i, P, D, L = i[ok], P[ok], D[ok] / L[ok, None], L[ok]; h = T.intersects_first(P, D); far = np.full(len(i), 1e9); g = h >= 0; q = fn[h[g]]; far[g] = ((v[f[h[g], 0]] - P[g]) * q).sum(1) / np.where(np.abs((D[g] * q).sum(1)) < 1e-6, 1e-6, (D[g] * q).sum(1)); seen[i[far > L]] = True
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


def walk(X, Z):
    r = np.hypot(X, Z - 86); return ((abs(X) < 5.6) & (Z > -7) & (Z < 68)) | (r < 19.6) | ((abs(X) < 4.1) & (Z > 100) & (Z < 118.2)) | ((abs(X) < 4.1) & (Z > 130.4) & (Z < 146)) | ((abs(X) < 25.6) & (Z > 144.4) & (Z < 186))


if __name__ == '__main__':
    import time; t0 = time.time(); s = build(); d = cast.clean(s.m.join()); print('모형', len(d['v']), len(d['f']), f'{time.time() - t0:.0f}초'); X, Z = np.meshgrid(np.arange(-26, 26.1, 1.6), np.arange(-7, 187, 1.6)); ok = walk(X, Z) | ((abs(X) < 7) & (Z > 104) & (Z < 146)); eyes = np.concatenate([np.stack([X[ok], np.full(ok.sum(), y), Z[ok]], 1) for y in (.5, 1.8, 3.4)] + [np.array([(x, y, z) for x in (-11, -5, 0, 5, 11) for y in (7, 12, 17, 21) for z in (160, 168, 176)], float)]); full = d; d = unseen(d, eyes); print('보이는 면', len(d['f']), f'{time.time() - t0:.0f}초'); d = split(d, 2.3); print('나눔', len(d['v']), len(d['f']), f'{time.time() - t0:.0f}초')
    sky = np.load(os.environ['SKY']).astype(np.float32); q = sky.shape[0] // 64; sky = sky[:q * 64, :q * 128].reshape(64, q, 128, q, 3).mean((1, 3)); sun = nz(V(-.36, .5, .86)); px, pz = np.arange(-28, 28.1, 2.0), np.arange(-10, 194.1, 2.0); Z, X = np.meshgrid(pz, px, indexing='ij'); pr = np.stack([X.ravel(), np.full(X.size, 1.3), Z.ravel()], 1)
    E, pb = light(d, s.fires, sky, sun, np.array([9.5, 5.2, 2.5]), 200, pr); d['l'] = rgbm(E * 1.0); d['ao'] = np.clip(.55 + .45 * np.clip(E.mean(1) / .5, 0, 1), 0, 1); print('빛', E.mean(0).round(3), pb.mean((0, 1)).round(3), f'{time.time() - t0:.0f}초')
    # z로 나눈 덩어리: 안 보이는 구간은 통째로 건너뛴다
    cz = d['v'][d['f']].mean(1); key = np.clip(((cz[:, 2] + 10) / 14).astype(int), 0, 15) * 3 + np.digitize(cz[:, 0], [-7, 7]); arrs, chunks, off, V0 = [], [], 0, 0; lo, hi = d['v'].min(0), d['v'].max(0); c, h = (lo + hi) / 2, max(hi - lo) / 2; parts = []
    for k in np.unique(key):
        f = d['f'][key == k]; u, f2 = np.unique(f, return_inverse=True); f2, o = forge.reorder(f2.reshape(-1, 3), len(u)); g = {a: x[u][o] for a, x in d.items() if a != 'f'}; b = g['v']; chunks.append(dict(a=off, n=f2.size, b=[*b.min(0).round(2).tolist(), *b.max(0).round(2).tolist()])); parts.append((g, f2 + V0)); off += f2.size; V0 += len(b)
    g = {a: np.concatenate([p[0][a] for p in parts]) for a in parts[0][0]}; f = np.concatenate([p[1] for p in parts]); n = len(g['v']); A = dict(pos=np.concatenate([np.round((g['v'] - c) / h * 32767), np.zeros((n, 1))], 1).astype('<i2'), nrm=np.concatenate([np.round(g['n'] * 127), np.zeros((n, 1))], 1).astype('i1'), uv=(np.round(g['uv'] * 512).astype(np.int64) & 0xffff).astype('<u2').view('<i2'), col=np.concatenate([forge.u8(np.sqrt(np.clip(g['c'], 0, 1) ** 2.2)), forge.u8(g['ao'])[:, None]], 1), mat=np.concatenate([forge.u8(g['m'][:, :2]), np.round(g['m'][:, 2:3] * 255).astype(np.uint8), forge.u8(g['m'][:, 3:4])], 1), lit=g['l'], idx=f.ravel().astype('<u4'))
    c0 = .25; box_ = (-28, 28, -10, 190); full = field(s, *box_, c0, s.solid + s.low, walk); tall = field(s, *box_, .5, s.solid, lambda X, Z: walk(X, Z) | (abs(Z - 124.5) < 7) & (abs(X) < 12)); enc = lambda a: np.clip(np.round(a / 4 * 127) + 128, 0, 255).astype(np.uint8)
    A.update(nav=enc(full).ravel(), cam=enc(tall).ravel(), probe=rgbm(pb.reshape(-1, 3)))
    meta = dict(mesh=dict(center=c.tolist(), half=float(h), verts=n, tris=len(f), chunks=chunks), fires=[[round(float(x), 2) for x in q] for q in s.fires], nav=dict(x=-28, z=-10, c=c0, w=full.shape[1], h=full.shape[0]), cam=dict(x=-28, z=-10, c=.5, w=tall.shape[1], h=tall.shape[0]), probe=dict(x=-28, z=-10, c=2, w=len(px), h=len(pz)), props=s.props, gap=s.marks['gap'], box=[*lo.round(1).tolist(), *hi.round(1).tolist()])
    print('저장', n, len(f), forge.save(sys.argv[1], meta, A) // 1024, 'KB', '불', len(s.fires), f'{time.time() - t0:.0f}초')
