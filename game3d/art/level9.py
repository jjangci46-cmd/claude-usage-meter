"""외전 「천 개의 종」 무대: 왕도에서 가장 높은 종탑의 꼭대기. 종 넷은 따로 흔들리도록 props 의 bell 로 그린다.
python level9.py 출력.json   (SKYD 폴더의 bell.npy, bell.homes.json)"""
import os, sys, json, stage; from stage import *
R = stage.R


def build():
    s = Level(); W = 4.6
    s.floor(-W, W, -W, W, COB); s.box((W * 2 + 1.2, 3.2, W * 2 + 1.2), (0, -1.75, 0), STONE); s.box((W * 2 + 1.8, .30, W * 2 + 1.8), (0, -.32, 0), TRIMS, 0, .05)
    for e in (-1, 1):
        for q in (-1, 1): s.box((1.05, 8.4, 1.05), (e * 4.35, 4.2, q * 4.35), STONE, 0, .06); s.box((1.4, .34, 1.4), (e * 4.35, .17, q * 4.35), TRIMS, 0, .04); s.box((1.4, .34, 1.4), (e * 4.35, 8.3, q * 4.35), TRIMS, 0, .04); s.block(e * 4.35, q * 4.35, 1.2, 1.2)
    for e in (-1, 1): s.box((.42, .84, 7.8), (e * 4.5, .42, 0), STONE, 0, .05); s.box((.62, .12, 7.8), (e * 4.5, .88, 0), TRIMS, 0, .03); s.block(e * 4.6, 0, .8, 8.4)
    s.box((7.8, .22, .42), (0, .11, 4.5), TRIMS, 0, .04); s.block(0, 4.6, 8.4, .8); s.block(0, -4.7, 8.4, .8)
    # 종을 매다는 들보와 지붕
    for q in (-4.35, 4.35): s.box((9.4, .46, .46), (0, 8.6, q), DWOOD, 0, .03)
    for e in (-4.35, 0, 4.35): s.box((.40, .40, 9.4), (e, 8.95, 0), DWOOD, 0, .03)
    s.box((7.7, .30, .30), (0, 5.06, 3.9), DWOOD, 0, .03); s.box((.24, .24, .9), (0, 5.06, 3.5), DWOOD, 0, .03); [s.box((.24, .24, .9), (e * 2.45, 4.10, 3.5), DWOOD, 0, .03) for e in (-1, 1)]; [s.box((.20, 1.2, .20), (e * 2.45, 4.56, 3.9), DWOOD, 0, .02) for e in (-1, 1)]
    for e in (-1, 1): s.box((.16, 2.30, .16), (e * .80, 1.15, 3.35), DWOOD, 0, .02); s.box((.5, .10, .6), (e * .80, .05, 3.35), DWOOD, 0, .02)
    s.box((1.9, .20, .20), (0, 2.38, 3.35), DWOOD, 0, .02)
    # 종마다 줄 하나: 도르래를 넘어 종지기 앞으로 내려온다
    for x, y, h in ((2.45, 4.0, .30), (.0, 4.95, .10), (.0, 2.4, -.10), (-2.45, 4.0, -.30)):
        q = x if abs(x) > 1 else h; v, f, u = tube([(q, y, 3.2), (q, 8.72, 3.0), (h, 8.70, -.55), (h, 1.74, -.55)], .009, 5); s.add(v, f, M('#9a8458', .9, 0, 'cloth', tile=4), u); v, f, u = ball((.026, .05, .026), (h, 1.74, -.55), 8); s.add(v, f, M('#a8322e', .8, 0, 'cloth', tile=3), u)
    v = np.array([(-5.6, 9.1, -5.6), (5.6, 9.1, -5.6), (5.6, 9.1, 5.6), (-5.6, 9.1, 5.6), (0, 14.5, 0)], float)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)): s.m.add(np.array([v[a], v[b], v[4]]), [(0, 1, 2), (0, 2, 1)], M('#3a3048', .85, 0, 'ashlar', tile=.5), np.array([(0, 0), (6, 0), (3, 5)], float))
    s.fire(-3.4, 0.05, -3.0, .30, 1.1); s.fire(3.4, 0.05, -3.0, .30, 1.1); [s.box((.44, .10, .44), (e * 3.4, .05, -3.0), M('#2a262c', .5, .8), 45, .02) for e in (-1, 1)]
    return s


if __name__ == '__main__':
    hf = lambda X, Z: np.zeros_like(np.asarray(X, float)); s = build(); bake(s, sys.argv[1], (-5, 5, -5, 5), lambda X, Z: (abs(np.asarray(X)) < 4.0) & (abs(np.asarray(Z)) < 4.0), (0, .335, .94), (3.4, 1.8, 2.0), hf, eyes_y=(.6, 1.8, 3.4), extra_eyes=[(x, y, z) for x in (-3, 0, 3) for y in (1.5, 3.4) for z in (-9, -6.5)], sky=os.environ['SKYD'] + '/bell.npy', skyk=1.5, rays=220, xs=(-3, 3), meta=dict(lamps=json.load(open(os.environ['SKYD'] + '/bell.homes.json'))))
