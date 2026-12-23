"""하늘 전함 흑일호. 뼈: 0 선체, 1 왼 프로펠러, 2 오른 프로펠러, 3 뒤 프로펠러, 4~7 옆 대포(왼 앞, 왼 뒤, 오른 앞, 오른 뒤), 8 화로 문. python airship.py 출력폴더"""
import sys, numpy as np, forge, cast
from numpy import sin, cos, pi, radians
from forge import M, Mesh, tube, ball, box, lathe, loft, move, rgb, grid
from rig import V, nz, ry, rx, rz
HULL, HULL2, BR, IR, CL, GL = M('#3a2a2c', .7, 0, 'planks', tile=.5), M('#52382e', .7, 0, 'planks', tile=.5), M('#c08a3a', .32, 1, 'metal', tile=.8), M('#3a3a44', .4, 1, 'metal', tile=.8), M('#5a1a24', .8, 0, 'cloth', tile=.22), M('#ffb04a', .5, 0, glow=.9)


def build(out):
    m = Mesh(); piv = np.zeros((30, 3)); piv[1] = (7.6, 1.5, -10); piv[2] = (-7.6, 1.5, -10); piv[3] = (0, 0, -20.5); 
    for i, (x, z) in enumerate(((4.6, 7), (4.6, -3), (-4.6, 7), (-4.6, -3))): piv[4 + i] = (x, -1.2, z)
    piv[8] = (0, -4.1, -8.5)
    def put(v, f, mat, uv=None, b=0, **k): m.add(v, f, mat, uv, skin=(np.tile([b, 0, 0, 0], (len(v), 1)), np.tile([1., 0, 0, 0], (len(v), 1))), **k)
    # 선체: 앞이 뾰족한 배
    Z = np.linspace(-18, 20, 21); W = np.array([4.8 * (1 - max(0, (z - 6) / 14) ** 2.2) * (1 - max(0, (-z - 12) / 6) ** 2 * .35) + .06 for z in Z]); R_ = []
    for w, z in zip(W, Z): d = 1 - max(0, (z - 6) / 14) ** 1.6 * .75; R_.append([(-w, 1.2, z), (-w * 1.05, 0, z), (-w * 1.0, -1.8 * d, z), (-w * .72, -3.8 * d, z), (0, -4.9 * d, z), (w * .72, -3.8 * d, z), (w * 1.0, -1.8 * d, z), (w * 1.05, 0, z), (w, 1.2, z)])
    v, f = loft(R_, False); put(v, np.vstack([f, f[:, ::-1]]), HULL, None, crease=40); v = np.array([(q[0][0] * .98, .6, q[0][2]) for q in R_] + [(q[-1][0] * .98, .6, q[0][2]) for q in R_]); n = len(R_); f = [t for i in range(n - 1) for t in ((i, n + i, i + 1), (i + 1, n + i, n + i + 1))]; put(v, np.vstack([f, np.array(f)[:, ::-1]]), HULL2)
    for y, r in ((1.25, .16), (-.2, .10), (-1.9, .10)): 
        for e in (-1, 1): p = [(e * (w * (1.0 if y > 1 else 1.05 if y > -1 else 1.02) + .05), y, z) for w, z in zip(W, Z)]; v, f, u = tube(p, r, 6); put(v, f, BR, u)
    v, f, u = tube([(0, .8, 20), (0, 1.6, 23), (0, 2.6, 25.5)], [.5, .35, .02], 8); put(v, f, BR, u); v, f, u = ball((.7, .7, .7), (0, .6, 20.4), 12); put(v, f, BR, u)
    for e in (-1, 1): v, f, u = tube([(e * .5, 1.0, 20.2), (e * 2.2, 2.2, 19.2), (e * 3.6, 2.4, 16.8)], [.25, .16, .02], 7); put(v, f, BR, u)
    # 뒤 선실과 창
    v, f = box((8.2, 4.2, 6.5), (0, 3.1, -14), .1); put(v, f, HULL2, None, crease=30); v, f = box((9.0, .4, 7.3), (0, 5.3, -14), .08); put(v, f, BR, None, crease=30)
    for x in (-2.6, 0, 2.6): v, f = box((1.4, 1.5, .12), (x, 3.3, -17.32), .02); put(v, f, GL, None, crease=30)
    for e in (-1, 1): [put(*(lambda q: (q[0], q[1]))(box((.12, 1.2, 1.2), (e * 4.15, 3.3, z), .02)), GL, None, crease=30) for z in (-15.8, -13.8, -11.8)]
    for z in np.arange(-8, 15, 3.2): 
        for e in (-1, 1): w = float(np.interp(z, Z, W)); v, f = box((.10, .55, .7), (e * (w * 1.05 + .04), -.9, z), .02); put(v, f, GL, None, crease=30)
    # 풍선: 긴 가죽 주머니에 놋쇠 테
    nt, nr = 25, 26; T = np.linspace(0, 1, nt); prof = lambda t: 7.0 * np.sin(pi * np.clip(t, .001, .999)) ** .62 * (1 - .12 * t); vv, uv, col = [], [], []
    for t in T:
        for j in range(nr): a = 2 * pi * j / nr; r = prof(t) * (1 + .018 * cos(a * 12)); vv.append((sin(a) * r, 15.2 + cos(a) * r * .92, -25 + 52 * t)); uv.append((a * 7, t * 52)); col.append(rgb('#ffffff') * (.75 + .25 * abs(cos(a * 6))) * (V(1.0, .75, .55) if (j // 2) % 13 in (3,) else 1))
    f = np.array([t for i in range(nt - 1) for j in range(nr) for t in ((i * nr + j, (i + 1) * nr + j, i * nr + (j + 1) % nr), (i * nr + (j + 1) % nr, (i + 1) * nr + j, (i + 1) * nr + (j + 1) % nr))]); vv = np.array(vv); q = vv[f[300]]; f = f if np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - V(0, 15.2, q[:, 2].mean())) > 0 else f[:, ::-1]; put(vv, f, CL, np.array(uv), col=np.array(col))
    for t in (.10, .26, .42, .58, .74, .90): p = [(sin(a) * prof(t) * 1.015, 15.2 + cos(a) * prof(t) * .935, -25 + 52 * t) for a in np.linspace(0, 2 * pi, 27)]; v, f, u = tube(p, .20, 6, False); put(v, f, BR, u)
    for e in (-1, 1):
        for z0, z1 in ((-15, -14), (-7, -5), (2, 3), (9, 9), (15, 13)): w = float(np.interp(z0, Z, W)); v, f, u = tube([(e * w, 1.2, z0), (e * 4.9, 9.6, z1)], .09, 5); put(v, f, IR, u)
    # 해 문장, 꼬리 날개
    for e in (-1, 1):
        v, f, u = lathe([(1.9, 0), (1.9, .12), (0, .12)], 26); v = v @ rz(-90 * e).T + V(e * 6.85, 15.6, 4); put(v, f, M('#0c0a10', .5), u); 
        for i in range(14): a = 2 * pi * i / 14; c = V(e * 6.95, 15.6, 4); d = V(0, cos(a), sin(a)); s = V(0, -sin(a), cos(a)); q = np.array([c + d * 2.05 - s * .28, c + d * 2.05 + s * .28, c + d * 3.0]); put(q, [(0, 1, 2), (0, 2, 1)], BR, None)
    for a in (0, 90, 180, 270): q = np.array([(0, 3.2, -19), (0, 3.6, -26), (0, 9.0, -28.5), (0, 8.4, -23)]) @ rz(a).T + V(0, 15.2, 0); put(np.vstack([q + rz(a) @ V(.08, 0, 0), q - rz(a) @ V(.08, 0, 0)]), [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6)], CL, None)
    # 프로펠러
    for b, k in ((1, 1.0), (2, 1.0), (3, 1.25)):
        c = piv[b]; b != 3 and put(*(lambda q: (q[0], q[1], IR, q[2]))(tube([(np.sign(c[0]) * 4.6, 1.2, c[2] + .8), tuple(c + V(0, 0, 1.0))], .30, 8))); v, f, u = lathe([(.01, -1.3), (.55, -.9), (.75, 0), (.6, .8), (.01, 1.2)], 14); v = v @ rx(90).T + c + V(0, 0, .7); put(v, f, BR, u)
        for i in range(4): R = rz(90 * i); q = np.array([(.0, .3, 0), (.45, 1.2, .18), (.50, 2.7 * k, .10), (-.10, 2.9 * k, -.10), (-.42, 1.4, -.16)]) @ R.T + c - V(0, 0, .3); put(np.vstack([q, q]), [(0, 1, 2), (0, 2, 3), (0, 3, 4), (5, 7, 6), (5, 8, 7), (5, 9, 8)], HULL2, None, b=b)
    # 대포와 앞 화로
    for i in range(4):
        c = piv[4 + i]; e = np.sign(c[0]); v, f, u = lathe([(.75, -.3), (.80, .5), (.62, 1.2), (.55, 2.6), (.68, 2.75), (.62, 3.0), (.42, 3.0), (.40, 1.8)], 16); v = v @ rz(-90 * e).T + c; put(v, f, IR, u, b=4 + i); v, f, u = ball((.75, .95, .95), tuple(c - V(e * .2, 0, 0)), 12); put(v, f, BR, u, b=4 + i)
    v, f, u = lathe([(1.7, 0), (1.9, .4), (1.6, .9), (1.2, 1.0)], 20); v = v @ rx(-125).T + piv[8]; put(v, f, BR, u, b=8); v, f, u = ball((1.25, 1.25, .5), tuple(piv[8] + V(0, -.45, -.55)), 14); put(v, f, M('#ff8a2a', .4, 0, glow=1.0), u, b=8)
    d = cast.clean(m.join()); d['ao'] = cast.shade(d, far=6.0); q, a = forge.encode(d); print('airship', q['tris'], forge.save(f'{out}/airship.json', dict(mesh=q, rest=piv.round(5).tolist()), a) // 1024, 'KB')


if __name__ == '__main__': build(sys.argv[1])
