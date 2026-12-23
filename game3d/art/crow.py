"""재까마귀: 뼈 0 몸, 1 머리, 2 왼날개 안쪽, 3 왼날개 끝, 4 5 오른날개, 6 꼬리. python crow.py 출력폴더"""
import sys, numpy as np, forge, cast
from numpy import sin, cos, pi, radians
from forge import M, Mesh, tube, ball, lathe, loft, rgb
from rig import V, nz, ry, rx, rz


def build(out):
    m = Mesh(); r = np.random.RandomState(2); piv = np.zeros((30, 3)); piv[1] = (0, .10, .36); piv[2] = (.12, .08, .06); piv[3] = (.62, .14, .04); piv[4] = (-.12, .08, .06); piv[5] = (-.62, .14, .04); piv[6] = (0, .02, -.36)
    def put(v, f, mat, b, uv=None, **k): m.add(np.asarray(v, float), f, mat, uv, skin=(np.tile([b, 0, 0, 0], (len(v), 1)), np.tile([1., 0, 0, 0], (len(v), 1))), **k)
    bd, tip, eye, bk = M('#14161f', .7), M('#2c3a4c', .6), M('#ff5a2a', .3, 0, glow=1.0), M('#4a4452', .35)
    v, f, u = lathe([(.01, -.46), (.10, -.34), (.165, -.10), (.17, .10), (.13, .28), (.085, .40), (.01, .46)], 14); v = v[:, [0, 2, 1]] * V(1, .92, 1); put(v, f[:, ::-1], bd, 0, u); v, f, u = ball((.10, .098, .13), (0, .12, .46), 14); put(v, f, bd, 1, u)
    for s, y in ((1, .02), (-1, -.03)): v, f, u = tube([(0, .11 + y, .54), (0, .115 + y * .9, .68), (0, .075 + y * .2, .82)], [.036, .024, .002], 7, flat=(1, .7)); put(v, f, bk, 1, u)
    for e in (-1, 1): v, f, u = ball((.014, .022, .028), (e * .088, .15, .50), 8); put(v, f, eye, 1, u)
    def feather(a, d, L, w, b, col, up=V(0, 1, 0)):
        d = nz(np.array(d, float)); s = nz(np.cross(up, d)); n = np.cross(d, s); a = np.array(a, float); q = np.array([a - s * w * .35, a + s * w * .35, a + d * L * .55 + s * w * .55 - n * L * .02, a + d * L - n * L * .06, a + d * L * .55 - s * w * .55 - n * L * .02]); t = [(0, 1, 2), (0, 2, 3), (0, 3, 4)]; c = np.array([[1, 1, 1], [1, 1, 1], [1.2, 1.3, 1.5], [1.9, 2.4, 3.0], [1.2, 1.3, 1.5]]); put(q, t + [x[::-1] for x in t], col, b, col=c, crease=30)
    for e, b0, b1 in ((1, 2, 3), (-1, 4, 5)):
        v, f, u = tube([(e * .10, .08, .10), (e * .38, .15, .16), (e * .62, .14, .10)], [.055, .042, .030], 7); put(v, f, bd, b0, u); v, f, u = tube([(e * .62, .14, .10), (e * .95, .17, .06), (e * 1.18, .15, -.04)], [.030, .020, .004], 6); put(v, f, bd, b1, u)
        for i in range(8): t = i / 7; feather((e * (.14 + .48 * t), .11 + .02 * t, .10), (e * (.10 + .20 * t), -.02, -1), .42 + .06 * r.rand(), .14, b0, bd)
        for i in range(9): t = i / 8; feather((e * (.62 + .54 * t), .145 + .02 * t * (1 - t), .08 - .10 * t), (e * (.25 + 1.6 * t), .0, -1 + .75 * t), .50 + .18 * sin(t * 2.4), .13, b1, bd)
        for i in range(12): t = i / 11; feather((e * (.12 + .95 * t), .135 + .03 * sin(t * 3), .12 - .07 * t), (e * .3, .02, -1), .20, .11, b0 if t < .5 else b1, tip)
    for i in range(7): a = radians(-27 + 9 * i); feather((sin(a) * .04, .03, -.36), (sin(a), -.05, -cos(a)), .46 - .03 * abs(i - 3), .13, 6, bd)
    for i in range(26): a = r.uniform(0, 2 * pi); z = r.uniform(-.1, .42); feather((sin(a) * .13, .02 + cos(a) * .13, z), (sin(a) * .5, cos(a) * .5, -1), .16, .07, 0, tip, up=V(sin(a), cos(a), 0))
    for e in (-1, 1): v, f, u = tube([(e * .06, -.12, -.10), (e * .07, -.20, -.20), (e * .07, -.19, -.34)], [.018, .012, .010], 5); put(v, f, bk, 0, u); [put(*(lambda q: (q[0], q[1], bk))(tube([(e * .07, -.19, -.34), (e * .07 + dx, -.23, -.40)], [.010, .001], 4)), 0) for dx in (-.04, 0, .04)]
    d = cast.clean(m.join()); d['ao'] = cast.shade(d, far=.5); q, a = forge.encode(d); print('crow', q['tris'], forge.save(f'{out}/crow.json', dict(mesh=q, rest=piv.round(4).tolist()), a) // 1024, 'KB')


if __name__ == '__main__': build(sys.argv[1])
