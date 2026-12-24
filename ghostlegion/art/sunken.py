"""가라앉은 왕: 바다 밑바닥의 거인. 등에 난파선을 지고, 따개비와 해초가 덮였고, 가슴에 푸른 심장이 열린다. python sunken.py 출력.json"""
import os, sys, numpy as np, types
sys.path.insert(0, os.environ.get('GART', '/home/user/claude-usage-meter/game3d/art')); src = open(os.path.join(sys.path[0], 'giant.py')).read()
for a, b in (("'#5e5560'", "'#3c5654'"), ("'#3a343f'", "'#1c2e30'"), ("'#3b3438'", "'#4a3c30'"), ("'#6a3a26'", "'#7a4228'"), ("'#ff6a1c'", "'#2affd8'"), ("'#ff5a14'", "'#18d8b8'"), ("'#5a525c'", "'#40524c'"), ("'#8a8088'", "'#8a9488'"), ("'#6a606a'", "'#4a5e58'")): src = src.replace(a, b)
g = types.ModuleType('sunkbase'); exec(compile(src, 'giant', 'exec'), g.__dict__); from numpy import sin, cos, pi; from forge import M, tube, box, lathe, ball, move, one, loft; from rig import B, V, nz, rx, ry, rz; import forge, rig, cast
K, H = g.K, g.H


def build():
    m = g.build(); rs = np.random.RandomState(4); on = lambda v, f, mt, b='chest', **k: m.add(v, f, mt, skin=one(len(v), B[b]), **k); hu = M('#5a2a22', .7, .3, 'metal', tile=.3); hb = M('#1e2428', .6, .4, 'metal', tile=.3); wd = M('#4a3a2c', .8, 0, 'planks', tile=.3); bn = M('#c8c2ae', .85, 0, 'rock', tile=1); kp = M('#1c4a34', .8, 0, 'cloth', tile=.6); br = M('#8a6a34', .4, .9, 'metal', tile=.4)
    n0 = len(m.v); body = [(m.v[i], m.n[i], m.j[i][:, 0]) for i in range(n0)]
    # 등에 박힌 난파선: 뱃머리가 오른쪽 어깨 위로 솟는다
    Q = rz(-24) @ rx(-68); C = H(-.04, 1.30, -.30); R_ = []
    for t in np.linspace(0, 1, 15): w = 2.5 * (np.sin(pi * min(1, .28 + t * .72))) ** .8 * (1 - max(0, t - .75) * 3.2) + .05; hgt = 2.6 + 1.8 * t ** 3; R_.append([(-w, hgt, -8 + 17 * t), (-w * .98, hgt * .45, -8 + 17 * t), (-w * .62, .35, -8 + 17 * t + .4 * t), (0, 0 + 1.4 * max(0, t - .8), -8 + 17 * t), (w * .62, .35, -8 + 17 * t + .4 * t), (w * .98, hgt * .45, -8 + 17 * t), (w, hgt, -8 + 17 * t)])
    v, f = loft(R_, False, (False, False)); f = np.vstack([f, f[:, ::-1]]); mt = lambda y: y; col = np.where((np.array(R_).reshape(-1, 3)[:, 1:2] < 1.5), forge.rgb('#6a2a20'), forge.rgb('#2a3438')); on(move(v, Q, C), f, M('#ffffff', .7, .3, 'metal', tile=.3), 'chest', col=col, crease=40)
    for i in range(6): t = .12 + .13 * i; a, b = np.array(R_[int(t * 14)][0]), np.array(R_[int(t * 14)][6]); v, f, u = tube(move(np.array([a, (a + b) / 2 + V(0, .3, 0), b]), Q, C), .13, 6); on(v, f, wd, uv=u)
    v, f = box((2.6, 2.4, 2.8), (0, 3.4, -4.4), .1); on(move(v, Q, C), f, M('#8a8c86', .8, 0, 'plain', tile=.3), crease=30); [on(move(box((.5, .5, .1), (x, 3.8, -2.95), .02)[0], Q, C), box((.5, .5, .1), (0, 0, 0), .02)[1], M('#2affd8', .2, 0, glow=.9), crease=30) for x in (-.8, 0, .8)]
    v, f, u = tube(move(np.array([(0, 2.6, 1.0), (.1, 6.5, 1.4), (.5, 9.6, 1.0)]), Q, C), [.20, .15, .06], 7); on(v, f, wd, uv=u); [on(*(lambda q: (q[0], q[1], M('#1c1a18', .8), 'chest'))(tube(move(np.array([(.4, 8.8, 1.1), (x, 3.0, z)]), Q, C), .035, 4))) for x, z in ((-2, -2), (2, -2), (0, 7))]
    # 머리: 작살과 닻으로 엮은 관
    for i in range(9): a = np.radians(-100 + 25 * i); q = H(sin(a) * .115, 1.77, .12 + cos(a) * .115); L = (.16 if i % 2 else .26) * K; d = nz(V(sin(a) * .5, 1, cos(a) * .3 - .1)); v, f, u = tube([q, q + d * L * .7, q + d * L], [.09, .07, .002], 6); on(v, f, br if i % 2 else hu, 'head', uv=u); [on(*(lambda w: (w[0], w[1], br, 'head'))(tube([q + d * L * .86, q + d * L * .70 + V(e * .34, 0, 0)], [.05, .002], 5))) for e in (-1, 1) if i % 2 == 0]
    # 따개비와 해초
    for V0, N0, J0 in body:
        if len(V0) < 120: continue
        b = int(J0[0]); bone = rig.BONES[b] if hasattr(rig, 'BONES') else 'chest'; k = 10 if bone in ('chest', 'spine') else 5
        for i in rs.choice(len(V0), min(k * 2, len(V0)), False):
            n = N0[i]; r = rs.uniform(.16, .42); v, f, u = lathe([(r, -.05), (r * .72, r * .8), (r * .4, r * .9), (r * .34, r * .5), (.001, r * .4)], 7); T = np.stack([nz(np.cross(n, V(.3, .2, 1))), n, nz(np.cross(nz(np.cross(n, V(.3, .2, 1))), n))], 1); m.add(move(v, T, V0[i]), f, bn, u, skin=one(len(v), b), crease=50)
        for i in rs.choice(len(V0), max(1, k // 2), False):
            n = N0[i]; L = rs.uniform(1.4, 4.0); p = V0[i]; v, f, u = tube([p, p + n * .4 + V(0, -.3 * L, 0), p + n * .35 + V(rs.uniform(-.2, .2), -.7 * L, 0), p + n * .2 + V(0, -L, 0)], [.10, .17, .14, .02], 5, flat=(1.6, .25)); m.add(v, f, kp, u, skin=one(len(v), b), crease=70)
    return m


if __name__ == '__main__':
    d = cast.clean(build().join()); d['ao'] = cast.shade(d, 32, 5.0, 0.30); q, a = forge.encode(d); n = forge.save(sys.argv[1], dict(mesh=q, rest=[[round(float(x), 4) for x in g.J[b]] for b in rig.BONES], spots=g.spots(d)), a); print('가라앉은 왕', q['verts'], q['tris'], n // 1024, 'KB')
