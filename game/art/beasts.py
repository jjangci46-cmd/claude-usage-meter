"""살아 있는 용. 표지와 결말에 쓴다."""
from kit import *


def head_caps():
    j = [((-0.7, 0, 1.1), (0.4, 0, 1.12), 0.62, 0.62), ((0.4, 0, 0.98), (1.7, 0, 0.82), 0.56, 0.4), ((1.7, 0, 0.82), (2.6, 0, 0.68), 0.4, 0.27), ((2.4, 0, 0.9), (2.62, 0, 0.8), 0.22, 0.18), ((0.1, 0, 1.6), (1.6, 0, 1.2), 0.24, 0.13)]
    for s in (-1, 1): j += [((-0.1, 0.44 * s, 1.56), (0.95, 0.4 * s, 1.34), 0.2, 0.11), ((-0.2, 0.55 * s, 0.7), (0.9, 0.44 * s, 0.6), 0.3, 0.16), ((-0.7, 0.5 * s, 0.9), (0.5, 0.42 * s, -0.12), 0.3, 0.19), ((0.5, 0.42 * s, -0.12), (2.2, 0.14 * s, -0.42), 0.2, 0.13)]
    return j


def dragon(skin, skin2, web, eye, tooth, neck, tail, wing, legs=True, seg=20):
    """neck: 가슴에서 머리까지, tail: 가슴에서 꼬리까지의 점들. wing: (어깨, 팔꿈치, 손목, [손가락 끝...], 옆구리) 왼쪽 기준, y를 뒤집어 양쪽에 만든다."""
    o = []; spine = [Vector(p) for p in reversed(neck)] + [Vector(p) for p in tail[1:]]; nn = len(neck)
    R = [0.55 + 0.75 * (i / (nn - 1)) ** 1.4 for i in range(nn)] + [1.3 * (1 - i / (len(tail) - 1)) ** 0.9 + 0.04 for i in range(1, len(tail))]
    c = tube('body', spine, R, skin, 8); c.data.resolution_u = 14; o.append(c)
    # 등지느러미
    n = 46
    P = lambda t: (lambda k, f: spine[k].lerp(spine[k + 1], f))(min(len(spine) - 2, int(t * (len(spine) - 1))), t * (len(spine) - 1) - min(len(spine) - 2, int(t * (len(spine) - 1))))
    for i in range(1, n):
        t = i / n; p = P(t); d = (P(min(1, t + 0.02)) - P(max(0, t - 0.02))).normalized(); side = d.cross(Vector((0, 0, 1))); side = side.normalized() if side.length > 0.05 else Vector((0, 1, 0)); up = side.cross(d).normalized(); k = t * (len(spine) - 1); r = R[int(k)] + (R[min(len(R) - 1, int(k) + 1)] - R[int(k)]) * (k - int(k))
        o.append(tube('spike', [p + up * r * 0.8, p + up * r * 1.5 + d * r * 0.4, p + up * r * 2.0 + d * r * 0.95], [r * 0.26, r * 0.15, 0.005], skin2, 3))
    # 머리
    h = spine[0]; f = (spine[0] - spine[1]).normalized() if len(neck) > 1 else Vector((1, 0, 0)); f = (f + Vector((0, 0, -0.55))).normalized(); side = Vector((0, 0, 1)).cross(f).normalized(); up = f.cross(side); M = Matrix((f, side, up)).transposed().to_4x4(); M.translation = h - up * 0.85 - f * 0.1; H = []
    b = blob('head', head_caps(), 0.045, skin, 3); H.append(b)
    for s in (-1, 1):
        H.append(ball('eye', (0.17, 0.06, 0.09), (0.72, 0.52 * s, 1.16), eye, 14))
        for i in range(9): t = i / 8; x = 0.9 + t * 1.6; y = s * (0.4 - 0.2 * t); L = 0.2 + 0.16 * abs(sin(i * 1.9)); H.append(tube('tooth', [(x, y, 0.5), (x - 0.03, y, 0.5 - L)], [0.05, 0.004], tooth, 2)); H.append(tube('tooth', [(x - 0.15, y * 0.8, -0.1 - 0.2 * t), (x - 0.15, y * 0.8, 0.02 - 0.2 * t + L * 0.7)], [0.045, 0.004], tooth, 2))
        H += [tube('horn', [(-0.6, 0.4 * s, 1.45), (-1.4, 0.72 * s, 1.95), (-2.4, 0.98 * s, 2.1), (-3.3, 0.9 * s, 2.5)], [0.24, 0.19, 0.11, 0.01], skin2, 5), tube('horn', [(-0.6, 0.6 * s, 0.95), (-1.2, 0.95 * s, 1.0), (-1.9, 1.15 * s, 1.15)], [0.15, 0.09, 0.01], skin2, 4), tube('horn', [(-0.6, 0.6 * s, 0.4), (-1.1, 0.88 * s, 0.3), (-1.6, 1.0 * s, 0.35)], [0.12, 0.07, 0.01], skin2, 4)]
    for x in H: x.matrix_world = M @ x.matrix_world
    o += H
    # 날개
    for s in (-1, 1):
        fl = lambda p: Vector((p[0], p[1] * s, p[2])); S, E, W = fl(wing[0]), fl(wing[1]), fl(wing[2]); T = [fl(p) for p in wing[3]]; B = fl(wing[4])
        o += [tube('arm', [S, S.lerp(E, 0.5) + Vector((0, 0, 0.15)), E], [0.62, 0.42, 0.34], skin, 6), tube('arm', [E, E.lerp(W, 0.5) + Vector((0, 0, 0.12)), W], [0.36, 0.26, 0.22], skin, 6), tube('claw', [W, W + Vector((0.5, 0.1 * s, 0.9)), W + Vector((0.9, 0, 1.5))], [0.16, 0.1, 0.005], skin2, 3)]
        def fin(a, t, q): m = a.lerp(t, 0.45) + Vector((0, 0, (t - a).length * 0.16)); return a * (1 - q) ** 2 + m * 2 * q * (1 - q) + t * q * q
        curves = [[fin(W, t, k / 14) for k in range(15)] for t in T] + [[W.lerp(E, min(1, k / 6)) if k < 6 else E.lerp(B, (k - 6) / 8) for k in range(15)]]
        for q, t in zip(curves, T): o.append(tube('finger', [q[0], q[4], q[8], q[12], q[14]], [0.2, 0.15, 0.11, 0.07, 0.01], skin, 4))
        for A, C in zip(curves, curves[1:]):
            V = []; m = 9
            for k in range(15):
                for j in range(m + 1): v = j / m; u = k / 14; p = A[k].lerp(C[k], v); p = p.lerp(W, 0.24 * sin(pi * v) * u ** 2.5); V.append(p + Vector((0.55 * sin(pi * v) * u, 0, 0)))
            o.append(mesh('web', V, [(k * (m + 1) + j, k * (m + 1) + j + 1, (k + 1) * (m + 1) + j + 1, (k + 1) * (m + 1) + j) for k in range(14) for j in range(m)], web, True))
    if legs:
        c = Vector(tail[0])
        for s in (-1, 1): o.append(blob('leg', [(c + Vector((0.2, 0.9 * s, -0.5)), c + Vector((0.9, 1.5 * s, -2.0)), 0.6, 0.34), (c + Vector((0.9, 1.5 * s, -2.0)), c + Vector((0.4, 1.7 * s, -3.4)), 0.32, 0.22)] + [(c + Vector((0.4, 1.7 * s, -3.4)), c + Vector((1.2, (1.7 + k * 0.4) * s, -4.0)), 0.17, 0.06) for k in (-1, 0, 1)], 0.09, skin, 2))
    return bake('dragon', o)


SPREAD = ((-0.3, 1.0, 0.7), (-0.9, 4.6, 3.4), (-0.5, 8.6, 6.2), [(-1.6, 17.5, 8.6), (-1.7, 17.0, 3.4), (-1.6, 13.6, -1.6), (-1.4, 9.0, -4.2)], (-1.0, 1.0, -2.0))   # 활짝 편 날개
