"""사막 마을: 집 열한 채의 살림, 문틀과 문지방, 가리개, 지붕 위 물탱크와 빨래, 차"""
from things import *
import cars, json, os
from mapio import Rays
class H:
    """벽을 광선으로 재어 물건을 붙인다"""
    def __init__(s, b, m): V, F = m.solid(False); s.R = Rays(V, F); s.b = b
    def floor(s, x, z, y=1.2): d, _ = s.R.cast([[x, y, z]], [0, -1, 0]); return y - float(d[0]) if np.isfinite(d[0]) else 0.
    def on(s, x, z, a, y=0., h=1.4, off=0., w=.3):
        """(x, z) 에서 a 의 반대쪽으로 쏘아 닿는 벽 앞에 자리를 잡는다. 물건은 a 쪽을 본다. off: 벽에서 띄울 거리"""
        f = A(sin(radians(a)), 0, cos(radians(a))); u = A(f[2], 0, -f[0]); fl = s.floor(x, z); O = np.array([A(x, fl + h, z) + u * k for k in (-w, 0, w)]); d, t = s.R.cast(O, -f); g = np.isfinite(d) & (d < 6); p = O - f * np.where(g, d, 0)[:, None]
        if g.sum() < 2: print('벽이 없다', x, z, a); return s.b.push(x, fl + y, z, a)
        q = p[g]; k = q[-1] - q[0]; aa = degrees_(np.arctan2(-k[2], k[0])); aa = aa if abs((aa - a + 180) % 360 - 180) < 25 else a; c = (p[1] if g[1] else q.mean(0)); c = c - f * min(0, ((q - c) @ f).max() * -1) if False else c + f * max(0, ((q - c) @ f).max()); return s.b.push(c[0] + f[0] * off, fl + y, c[2] + f[2] * off, aa)
    def at(s, x, z, a=0, y=0.): return s.b.push(x, s.floor(x, z) + y, z, a)
def vframe(b, w, h, c='#6b4f33', hg=1, th=True):
    """굵은 나무 문틀, 닳은 문지방, 쇠 돌쩌귀 자국"""
    b.keep(w + .5, h + .3, 0, h / 2)
    for e in (-1, 1): b.add(box(.10, h + .02, .15, .010, e * (w / 2 + .012), h / 2, 0), c, .85, cell='plank'); b.add(box(.024, h - .1, .04, .004, e * (w / 2 - .045), h / 2, .055), c, .85, cell='plank')
    b.add(box(w + .16, .11, .16, .010, 0, h - .03, 0), c, .85, cell='plank')
    if th: b.add(box(w + .10, .07, .24, .018, 0, .010, 0), c, .80, cell='plank'); b.add(box(w * .6, .008, .20, .003, 0, .043, 0), '#9a7a54', .7, cell='wood')
    [(b.add(box(.006, .13, .05, .002, hg * (w / 2 - .040), y, -.02), '#3a2c22', .7, .4, cell='rust'), b.add(cyl(.011, .15, 8, x=hg * (w / 2 - .035), y=y - .075, z=-.055), '#3a2c22', .7, .4)) for y in (.30, 1.55)]; b.add(box(.006, .09, .05, .002, -hg * (w / 2 - .040), 1.0, -.02), '#2c241e', .7, .4, cell='rust'); [b.add(cyl(.007, .006, 6, ax='z').mv(e * (w / 2 + .012), y, .074), '#2a2420', .6, .5) for e in (-1, 1) for y in (.12, h - .14)]
def niche(b, w=.62, h=.7, y=1.05, sd=0, things=()):
    """벽감: 벽에 판 선반"""
    b.push(0, y, 0); b.keep(w, h, 0, h / 2); n = 9; arc = [(-w / 2, 0), (-w / 2, h * .62)] + [(-w / 2 * cos(t), h * .62 + h * .38 * sin(t)) for t in np.linspace(0, pi, n + 2)[1:-1]] + [(w / 2, h * .62), (w / 2, 0)]; b.add(extrude([(x * 1.16, y_ * 1.09 - .04) for x, y_ in arc], .05, .012, holes=[arc]).mv(0, 0, .02), '#b89a74', .95, cell='plaster'); b.add(Mesh(*(lambda q: (np.array([(x, y_, .004) for x, y_ in arc] + [(0, h * .4, .004)]), np.tile([0, 0, 1.], (len(arc) + 1, 1)), np.zeros((len(arc) + 1, 2)), [(i, len(arc), (i + 1)) for i in range(len(arc) - 1)] + [(len(arc) - 1, len(arc), 0)]))(0)), '#4a3826', .95); b.add(box(w * 1.1, .03, .16, .008, 0, -.018, .07), '#8a6a48', .85, cell='plank'); b.push(0, 0, .075); [f() for f in things]; b.pop(); b.pop()
def put(b, m):
    import kit; kit.SLIM[0] = .66
    h = H(b, m); W = json.load(open(os.environ.get('HV', 'hv.json'))); hold = lambda q, f: (q, f(), b.pop()); b.err = .0024
    S = open(m_root() + '/js/doors.js').read(); s = S[S.index('village: [['):]; s = s[:s.index('],\n')] if '],\n' in s else s[:6000]; import re; LF = [tuple(float(v) for v in q.split(',')) for q in re.findall(r'\[(-?[\d.]+(?:, -?[\d.]+){4,5})\]', s)]
    b.tag = 'frames'; wood = ['#6b4f33', '#5c4028', '#7a5c3c', '#64503a']
    for i, l in enumerate(W):
        k, x, z, w, t, fl, lo, hi, a = l
        if k == '문':
            for q in LF:
                cx, cz = (q[0] + q[2]) / 2, -(q[1] + q[3]) / 2
                if hypot(cx - x, cz - z) < .75: x, z = cx, cz; a = degrees_(np.arctan2(-(-(q[3] - q[1])), q[2] - q[0])); break
            y = h.floor(x + .55 * sin(radians(a)), z + .55 * cos(radians(a))); b.push(x, y, z, a); vframe(b, w, fl + hi - y, wood[i % 4], 1 if i % 2 else -1); b.pop()
        elif k == '창': b.push(x, fl + lo, z, a); b.add(box(w + .10, .05, min(t, .30) + .06, .012, 0, -.012, 0), wood[i % 4], .85, cell='plank'); b.pop()
    N = lambda n, x, z, a, w=1.2, c='#8a4a30', cell='linen', op=.42: hold(h.on(x, z, a, 0, 1.5, .05, w / 2 + .25), lambda: curtain(b, w, 1.15, 0, 2.13, .02, 0, c, cell, op))                 # 창 가리개
    # ---- 남쪽 가게 ----
    b.tag = 'shop'
    hold(h.on(-7.2, -11, 0, 1.30, off=.0), lambda: crateshelf(b, 0, 0, 0, 0, 1.6, [lambda: jars(b, -.45, 0, 5, 1), lambda: vase(b, 4, .15, 0, 0, 20, .8), lambda: pot(b, .50, 0, 0, .09, .10)])); hold(h.on(-7.2, -11, 0, 1.78, h=1.9), lambda: crateshelf(b, 0, 0, 0, 0, 1.6, [lambda: [b.add(box(.13, .18, .09, .003, -.6 + i * .15, .09, 0), c, .7) for i, c in enumerate(('#a8402c', '#c9a040', '#3a6a7a', '#c9a040', '#a8402c'))], lambda: jars(b, .45, 0, 4, 4)])); [sack(b.push(0, h.floor(-5.2, -11.6), 0), -5.0 - .48 * i, -12.15 + .05 * (i % 2), 10 * i, .55, .40, True, ['#b59a68', '#a88c5c', '#bca676'][i % 3], ['#c9a45c', '#8a5a34', '#d8cfae'][i % 3]) or b.pop() for i in range(2)]; hold(h.on(-7.0, -5.5, 180, 1.55), lambda: hang(b, 'vcal', .32, 1.5, .0, 0, 0)); hold(h.on(-9.0, -10.9 + 5.5, 90), lambda: pegs(b, .2, 1.72, 0, 0, .7, ('#6a5236', None, '#40566a'), 3)); hold(h.at(-6.2, -8.6, 78), lambda: rugon(b, 0, 0, 0, 1.25, 2)); N(0, -7.45, -5, 180, 1.1); hold(h.at(-6.6, -5.0, 200), lambda: ph(b, 'folding_wooden_stool')); hold(h.on(-5.3, -11, 0, 2.2, h=2.2), lambda: [garlic(b, -.5 + i * .22, 0, .03, 8 + i, ['#d6c8a8', '#a83c28', '#d6c8a8'][i]) for i in range(3)]); hold(h.at(-7.9, -11.4, 4), lambda: (b.push(0, .965, 0), ph(b, 'brass_vase_04', .45, 0, .1), bread(b, -.5, 0, .1, 20), bread(b, -.48, .02, .12, 80), b.pop()))
    hold(h.at(-13.0, -5.9, 0), lambda: [sack(b, .0 + .42 * (i % 2), 0 - .34 * (i // 2) - 3.6, 12 * i, .62, .42, False, ['#b59a68', '#a88c5c'][i % 2]) for i in range(4)]); hold(h.on(-11.6, -11.5, 0, 1.25), lambda: crateshelf(b, .9, 0, 0, 0, 1.1, [lambda: vase(b, 2, -.3, 0, 0), lambda: ph(b, 'wooden_bowl_01', .15, 0, 0, 0, .8), lambda: jars(b, .42, 0, 2, 8)])); hold(h.on(-11.0, -5.2, 180, 0, off=.20), lambda: (b.push(0, .62, 0), b.pop(), ph(b, 'wooden_bucket_02', 0, 0, .1))); hold(h.on(-10.6, -8.5, -90, .0), lambda: ph(b, 'wooden_broom', .8, 0, .05, 0, r=rot(0, -8))); N(0, -13.2, -6.55, 90, 1.1, '#5a6a4a')
    # ---- 안뜰 집 ----
    b.tag = 'yardh'
    hold(h.at(-29.4, -5.4), lambda: bedtop(b, 'blan1', 1)); hold(h.at(-27.7, -8.7, 6), lambda: (0, [cushion(b, *q, i) for i, q in enumerate(((-1.0, .3, 80), (.95, -.5, -80), (.9, .55, -100), (-.95, -.45, 95)))], teaset(b))); hold(h.on(-29.6, -9.9, 90, 1.6), lambda: hang(b, 'photo0', .34, 0, 0, 0, 0, WAL)); hold(h.on(-26.0, -11.5, 0, 0, off=.0), lambda: niche(b, .6, .66, 1.0, 1, [lambda: ph(b, 'Lantern_01', -.14, 0, .02, 20, .9), lambda: glass(b, .14, .03)])); hold(h.on(-25.6, -5, -90), lambda: pegs(b, 0, 1.72, 0, 0, 1.0)); hold(h.on(-25.4, -11.3, 0, h=.5, off=.30), lambda: ph(b, 'treasure_chest', 0, 0, 0, 0, .95)); N(0, -27.95, -5, 180, 1.3, '#7a3a34'); N(0, -30.2, -7.6, 90, 1.2, '#7a3a34'); hold(h.at(-26.9, -11.9, 30), lambda: shoes(b)); hold(h.at(-27.3, -12.0, -10), lambda: shoes(b, 0, 0, 0, '#26211c'))
    hold(h.at(-21.4, -10.6, 92), lambda: (matfloor(b, 0, 0, 0, 1.9, 3.0), [cushion(b, x, z, a, i) for i, (x, z, a) in enumerate(((.65, -1.1, 0), (.68, -.3, 8), (.66, .6, 0)))])); hold(h.on(-20.75, -11, 0, 1.5), lambda: rugwall(b, 1)); hold(h.on(-20.4, -9.5, 180, 1.3), lambda: crateshelf(b, -1.4, 0, 0, 0, .9, [lambda: ph(b, 'boombox', 0, 0, 0, 5, .62)])); hold(h.on(-18.6, -9.6, -90, 1.6), lambda: hang(b, 'vcal', .32, 0, 0)); 
    hold(h.on(-23.5, -4.8, 90, 0, off=.36), lambda: stove(b, .2, 0)); hold(h.on(-23.3, -5.5, 90, 1.32, h=1.45), lambda: (crateshelf(b, .1, 0, 0, 0, 1.3, [lambda: pot(b, -.42, 0, 0, .11, .12), lambda: jars(b, .05, 0, 4, 12), lambda: ph(b, 'wooden_bowl_01', .46, 0, 0, 0, .8)]), [panhang(b, -.4 + .3 * i, -.02, .02, r) for i, r in enumerate((.13, .10, .15))])); hold(h.on(-19.6, -5, 180, 0, off=.25), lambda: [sack(b, -.5 + i * .46, 0, 5 * i, .55, .40, i != 1, fill=['#d8cfae', '#c9a45c', '#8a5a34'][i]) for i in range(3)]); hold(h.on(-20.6, -7.3, 0, 1.9, h=1.9), lambda: [garlic(b, -.4 + .2 * i, 0, .03, 9) for i in range(2)]); N(0, -21.4, -5, 180, 1.2, '#4a6a70'); hold(h.at(-21.0, -6.2, 5), lambda: (b.push(0, -h.floor(-21.0, -6.2) + .062, 0), foodtop(b, .553), b.pop())); hold(h.on(-18.8, -7.4, -90, 0, off=.22), lambda: ph(b, 'wooden_bucket_02', 0, 0, .1))
    # ---- 서쪽 집 ----
    b.tag = 'west'
    hold(h.at(-35.6, -32.9), lambda: bedtop(b, 'blan3', 2)); hold(h.at(-33.0, -32.6, 90), lambda: rugon(b, 0, 0, 0, 1.2, 2)); hold(h.on(-35.0, -31.3, 180, 1.72), lambda: pegs(b, 0, 0, 0, 0, 1.0, ('#40566a', '#6a5236'), 4)); hold(h.on(-28.45, -33.4, 0, 0, off=.0), lambda: niche(b, .55, .62, 1.0, 3, [lambda: ph(b, 'vintage_oil_lamp', 0, 0, .0, 0, .55)])); hold(h.on(-29.5, -31.2, 180, off=.28), lambda: ph(b, 'treasure_chest', 0, 0, 0, 0, .9)); N(0, -34.6, -33.8, 0, .9, '#6a3a30'); hold(h.on(-36.0, -31.2, 90, 1.6), lambda: hang(b, 'photo1', .3, 0, 0, 0, 0, WAL))
    hold(h.at(-32.0, -27.6, 88), lambda: (0, [cushion(b, *q, i + 1) for i, q in enumerate(((1.05, .2, 90), (-1.05, .5, -84)))])); hold(h.on(-33.6, -29.2, 0, 1.45), lambda: rugwall(b, 2)); hold(h.on(-35.7, -29.0, 90, 0, off=.24), lambda: [vase(b, 3, -.3, 0, 0, 0, 1.3), vase(b, 2, .02, 0, .05, 0, 1.2)]); hold(h.on(-29.4, -26.2, 180, 1.35), lambda: crateshelf(b, 0, 0, 0, 0, 1.0, [lambda: jars(b, -.2, 0, 4, 21), lambda: ph(b, 'alarm_clock_01', .3, 0, 0)])); N(0, -32.27, -26.2, 180, 1.2, '#3e5a70'); N(0, -36.2, -27.65, 90, .85, '#3e5a70'); hold(h.at(-30.4, -26.0, 100), lambda: sewing(b)); 
    # ---- 찻집 ----
    b.tag = 'tea'
    hold(h.on(-22.4, -32.3, 90, 0, off=.36), lambda: stove(b, 0, 0, 0, False)); hold(h.on(-22.5, -31.5, 90, 1.35), lambda: (crateshelf(b, .0, 0, 0, 0, 1.5, [lambda: [teapot(b, -.55 + .24 * i, 0, 30 * i, ['#a8adb0', '#b08a3a', '#8a9094'][i]) for i in range(3)], lambda: [glass(b, .20 + .07 * i, .05 * (i % 2) - .02, 0, False) for i in range(7)]]), [panhang(b, -.5 + .33 * i, -.02, .02, r) for i, r in enumerate((.12, .15, .10))])); hold(h.on(-21.4, -36.2, 0, 1.55), lambda: crateshelf(b, 0, 0, 0, 0, 1.5, [lambda: jars(b, -.4, 0, 6, 31), lambda: [glass(b, .25 + .07 * i, .03 * (i % 2), 0, False) for i in range(6)]])); hold(h.on(-20.6, -29.2, -90, 0, off=.24), lambda: [sack(b, -.9 + i * .46, 0, 6 * i, .55, .4, i == 1, fill='#d8cfae') for i in range(3)]); hold(h.on(-21.5, -28.8, 180, 0, off=.25), lambda: [vase(b, 2, -.6, 0, 0, 0, 1.3), ph(b, 'wooden_bucket_02', 0, 0, .1)]); hold(h.at(-21.4, -36.2, 0), lambda: foodtop(b, .965)); hold(h.on(-22.6, -36.4, 90, 0, off=.2), lambda: gasbottle(b, .6, 0, '#3c6e8c')) if False else 0
    hold(h.on(-16.4, -36.2, 0, 1.5), lambda: None) if False else 0; hold(h.on(-18.9, -33.6 - 2.5, 90, 1.5), lambda: rugwall(b, 1)); hold(h.on(-18.8, -30.6, 90, 1.7), lambda: (hang(b, 'photo0', .3, -.5, 0, 0, 0, WAL), hang(b, 'vcal', .32, .3, -.05))); N(0, -16.4, -28.6, 180, 1.2, '#8a4a30'); N(0, -16.8, -36.4, 0, 1.2, '#8a4a30'); hold(h.on(-18.6, -28.6, 180, 1.35), lambda: crateshelf(b, .2, 0, 0, 0, .8, [lambda: ph(b, 'boombox', 0, 0, 0, 0, .6)])); [hold(h.at(x, z, a), lambda: teatop(b, y, i)) for i, (x, z, a, y) in enumerate(((-15.4, -29.8, 0, .805), (-15.2, -35.4, 0, .805), (-17.9, -29.4, 30, .805), (-17.8, -33.8, 20, .805)))]
    # ---- 파란 집 ----
    b.tag = 'blue'
    hold(h.at(11.6, -11.9), lambda: bedtop(b, 'blan2', 3)); hold(h.at(9.0, -11.2, 5), lambda: rugon(b, 0, 0, 0, 1.4, 1)); hold(h.on(9.4, -12.4, 0, 1.6), lambda: (hang(b, 'photo1', .32, -.6, 0, 0, 0, WAL), hang(b, 'photo0', .26, -.1, .05, 0, 0, WAL))); hold(h.on(9.8, -9.6, 180, 1.72), lambda: pegs(b, 0, 0, 0, 0, 1.1, ('#8a4a30', '#6a5236', None, '#40566a'), 4)); hold(h.on(5.2, -12.3, 90, 0, off=.27), lambda: ph(b, 'painted_wooden_nightstand', -.3, 0, 0)); hold(h.on(5.2, -12.3, 90, .62, off=.25), lambda: ph(b, 'vintage_oil_lamp', -.3, 0, 0, 0, .6)); N(0, 6.83, -12.4, 0, .9, '#4a6a70'); N(0, 5.0, -10.6, 90, 1.3, '#4a6a70')
    hold(h.at(8.9, -6.3, 95), lambda: (0, cushion(b, .3, 1.0, 180, 0), cushion(b, -.6, .9, 170, 2))); hold(h.on(7.3, -5.2, 180, 1.45), lambda: rugwall(b, 2)); hold(h.on(5.2, -8.2, 0, 1.4), lambda: crateshelf(b, 1.4, 0, 0, 0, 1.0, [lambda: jars(b, -.25, 0, 3, 41), lambda: ph(b, 'brass_vase_01', .3, 0, 0, 0, .5)])); N(0, 13.4, -6.1, -90, .75, '#8a4a30'); N(0, 10.34, -5.0, 180, 1.2, '#8a4a30'); hold(h.on(13.2, -5.0, -90, 0, off=.24), lambda: sack(b)); hold(h.at(5.2, -5.6, 70), lambda: shoes(b)); 
    # ---- 모퉁이 집 ----
    b.tag = 'corner'
    hold(h.at(9.35, -18.7, 0), lambda: foodtop(b, .965, 1)); hold(h.on(6.6, -18.2, 180, 1.5), lambda: hang(b, 'vcal', .32, 0, 0)); hold(h.on(12.9, -18.4, -90, 0, off=.36), lambda: stove(b, .1, 0)); hold(h.on(12.9, -18.2, -90, 1.4), lambda: crateshelf(b, .15, 0, 0, 0, 1.0, [lambda: pot(b, -.3, 0, 0, .10, .10), lambda: jars(b, .2, 0, 3, 51)])) if False else 0; hold(h.on(9.0, -21.3, 0, 1.42), lambda: (crateshelf(b, 0, 0, 0, 0, 1.5, [lambda: pot(b, -.5, 0, 0, .11, .12), lambda: jars(b, 0, 0, 4, 52), lambda: ph(b, 'wooden_bowl_01', .5, 0, 0, 0, .8)]), [panhang(b, -.5 + .33 * i, -.02, .02, r) for i, r in enumerate((.12, .15, .10, .13))])); hold(h.on(5.4, -18.4, 180, 0, off=.24), lambda: 0); N(0, 9.05, -18.2, 180, 1.3, '#6a3a30'); N(0, 5.3, -19.5, 90, 1.4, '#6a3a30') if False else 0; hold(h.on(12.6, -21.2, 0, 0, off=.26), lambda: [vase(b, 2, -.2 + i * .34, 0, 0, 40 * i, 1.2) for i in range(2)])
    hold(h.at(6.9, -24.9, 80), lambda: (0, [cushion(b, *q, i) for i, q in enumerate(((.95, .4, 90), (-.95, .3, -95), (.9, -.5, 80)))])); hold(h.on(8.3, -26.2, 0, 1.5), lambda: rugwall(b, 2)); hold(h.on(5.4, -26.4, 90, 0, off=.0), lambda: niche(b, .5, .6, 1.0, 5, [lambda: ph(b, 'Lantern_01', 0, 0, .02, 10)])); N(0, 6.9, -26.6, 0, 1.2, '#8a4a30')
    hold(h.at(11.2, -25.9, 90), lambda: mattress(b, 0, 0, 0, .85, 1.8, 'blan1', sd=5)); hold(h.on(12.0, -23.0, 180, 1.72), lambda: pegs(b, .7, 0, 0, 0, .8, ('#40566a', '#6a5236', '#8a4a30'), 3)); hold(h.on(12.9, -26.6, -90, off=.28), lambda: ph(b, 'treasure_chest', .0, 0, 0, 0, .8)); hold(h.on(10.0, -24, 90, 1.6), lambda: hang(b, 'photo0', .3, 0, 0, 0, 0, WAL)); N(0, 13.2, -24.95, -90, 1.1, '#8a4a30') if False else 0
    # ---- 동쪽 집 ----
    b.tag = 'east'
    hold(h.at(37.6, -21.8, 180), lambda: bedtop(b, 'blan3', 6)); hold(h.at(35.2, -21.6, 0), lambda: rugon(b, 0, 0, 0, 1.4, 1)); hold(h.on(35.6, -22.8, 0, 1.6), lambda: 0); hold(h.on(33.2, -18.6, 90, 1.72), lambda: pegs(b, -.8, 0, 0, 0, .9)); hold(h.on(37.2, -18.4, 180, 0, off=.0), lambda: niche(b, .55, .62, 1.0, 7, [lambda: ph(b, 'vintage_oil_lamp', 0, 0, 0, 0, .55)])); N(0, 35.5, -18.2, 180, 1.0, '#4a6a70'); N(0, 32.9, -22.1, 90, 1.2, '#4a6a70'); hold(h.on(37.6, -19.0, -90, off=.27), lambda: ph(b, 'painted_wooden_nightstand'))
    hold(h.at(35.4, -27.0, 5), lambda: (0, [cushion(b, *q, i + 1) for i, q in enumerate(((-1.0, .4, 85), (-1.0, -.5, 95), (1.0, .8, -85)))])); hold(h.on(36.6, -29.6, 0, 1.5) if False else h.on(38.0, -28.8, -90, 1.5), lambda: rugwall(b, 1)); hold(h.on(33.2, -29.9, 0, 0, off=.0), lambda: 0); hold(h.on(33.0, -29.2, 90, 1.4), lambda: crateshelf(b, .1, 0, 0, 0, .8, [lambda: jars(b, 0, 0, 4, 61)])); N(0, 34.0, -29.4, 0, .7, '#8a4a30'); N(0, 32.9, -25.0, 90, .8, '#8a4a30'); hold(h.on(33.0, -24.5, 90, 0, off=.24), lambda: ph(b, 'wooden_bucket_02', -.0, 0, .1)); hold(h.on(36.2, -24.5, 180, 1.6), lambda: hang(b, 'vcal', .32, -.8, 0))
    # ---- 여관 ----
    b.tag = 'inn'
    [hold(h.on(x, z, a, 0, off=.95), lambda: mattress(b, 0, 0, 0, .85, 1.85, c, pil=p, sd=i + 10)) for i, (x, z, a, c, p) in enumerate(((-31.2, -53.6, 90, 'blan1', 'cush0'),))]; [hold(h.at(x, z, a), lambda: mattress(b, 0, 0, 0, .85, 1.85, c, pil=p, sd=i + 14)) for i, (x, z, a, c, p) in enumerate(((-24.4, -57.75, 90, 'blan2', '#d8d0bc'), (-29.6, -57.8, 90, 'blan3', 'cush1'), (-32.6, -53.7, 0, 'blan2', 'cush2'))[:2])]
    hold(h.on(-29.4, -57.6, 0, 1.75), lambda: pegs(b, -.1, 0, 0, 0, 1.2, ('#6a5236', '#40566a', None, '#8a4a30', '#5a5a48'), 6)); hold(h.on(-22.0, -52.0, -90, 1.5, h=1.6), lambda: rugwall(b, 1)); hold(h.on(-22.0, -49.6, -90, 1.38), lambda: crateshelf(b, 0, 0, 0, 0, 1.5, [lambda: jars(b, -.4, 0, 5, 71), lambda: ph(b, 'Lantern_01', .25, 0, 0, 20), lambda: ph(b, 'brass_vase_04', .55, 0, 0)])); hold(h.at(-27.0, -55.4, 0), lambda: foodtop(b, .965, 2, 8)); hold(h.on(-32.9, -49.0, 90, 0, off=.26), lambda: [vase(b, 2, -.4 + i * .36, 0, 0, 50 * i, 1.35) for i in range(3)]); [hold(h.at(*q), lambda: rugon(b, 0, 0, 0, 1.5, 1 + i % 2)) for i, q in enumerate(((-30.6, -50.9, 6), (-24.0, -53.6, 95)))]; [hold(h.at(*q), lambda: cushion(b, 0, 0, 0, i)) for i, q in enumerate(((-31.7, -50.6, 80), (-29.6, -51.3, -84), (-24.3, -54.8, 0)))]; [N(0, x, z, a, 1.2, '#7a5a34') for x, z, a in ((-31.4, -57.6, 0), (-23.4, -57.6, 0))] if False else 0; hold(h.on(-32.8, -56.9, 90, 0, off=.3), lambda: luggage(b)); hold(h.on(-22.0, -56.9, -90, 1.6), lambda: (keybox(b, 0, 0, 0, 0), hang(b, 'vcal', .32, .55, .0)))
    hold(h.at(-19.0, -49.6, 90), lambda: rugon(b, 0, 0, 0, 1.4, 1)); hold(h.at(-17.4, -57.3, 90), lambda: 0); hold(h.on(-18.4, -57.8, 0, 0, off=.96), lambda: mattress(b, -.85, 0, 0, .85, 1.8, 'blan1', sd=19)) if False else 0; hold(h.on(-17.2, -50.2, -90, off=.96), lambda: mattress(b, 0, 0, 0, .85, 1.8, 'blan1', pil='cush1', sd=19)); hold(h.on(-18.6, -57.4, 0, 1.5), lambda: rugwall(b, 2)); hold(h.on(-20.0, -57.0, 90, 1.7), lambda: pegs(b, -.4, 0, 0, 0, .7, ('#40566a', '#6a5236'), 3)); hold(h.on(-17.4, -57.6, -90, 0, off=.27), lambda: ph(b, 'painted_wooden_nightstand')); hold(h.on(-17.4, -57.6, -90, .62, off=.27), lambda: ph(b, 'Lantern_01')); hold(h.on(-17.6, -48.0, 180, 0, off=.0), lambda: 0)
    # ---- 북쪽 집 ----
    b.tag = 'north'
    hold(h.at(-7.2, -65.4, 180), lambda: bedtop(b, 'blan1', 8)); hold(h.on(-11.6, -66.0, 0, 0, off=.95), lambda: mattress(b, 0, 0, 0, .85, 1.8, 'blan3', pil='cush2', sd=21)); hold(h.on(-10.4, -66, 0, 1.6), lambda: hang(b, 'photo0', .32, 0, 0, 0, 0, WAL)); hold(h.on(-9.4, -63.0, 180, 1.72), lambda: pegs(b, 0, 0, 0, 0, 1.0)); hold(h.on(-5.0, -63.2, 180, off=.28), lambda: ph(b, 'treasure_chest', -.3, 0, 0, 0, .9)); hold(h.at(-9.4, -64.6, 0), lambda: rugon(b, 0, 0, 0, 1.2, 2)); N(0, -8.4, -66.0, 0, 1.2, '#7a3a34'); N(0, -12.6, -64.5, 90, 1.1, '#7a3a34')
    hold(h.at(-8.6, -59.6, 92), lambda: (0, [cushion(b, *q, i) for i, q in enumerate(((1.0, .4, 90), (.98, -.5, 84)))])); hold(h.on(-7.4, -61.6, 0, 1.5), lambda: rugwall(b, 2)); hold(h.on(-9.0, -58.0, 180, 1.38), lambda: crateshelf(b, 0, 0, 0, 0, .9, [lambda: jars(b, -.15, 0, 4, 81), lambda: teapot(b, .28, 0, 20)])); N(0, -10.9, -58.2, 180, 1.4, '#4a6a70'); N(0, -4.4, -59.65, -90, 1.3, '#4a6a70') if False else 0; hold(h.on(-12.4, -58.2, 90, 0, off=.24), lambda: vase(b, 3, 0, 0, 0, 0, 1.4)) if False else 0
    # ---- 빵집 ----
    b.tag = 'bake'
    hold(h.on(9.6, -63.8, 0, 1.4), lambda: (crateshelf(b, -.6, 0, 0, 0, 1.9, [lambda: [bread(b, -.75 + .24 * i, .02 * k, 0, 30 * i, .11) for i in range(7) for k in range(3 + i % 2)]]), crateshelf(b, -.6, .42, 0, 0, 1.9, [lambda: [bread(b, -.7 + .26 * i, .02 * k, 0, 40 * i, .11) for i in range(4) for k in range(3)], lambda: jars(b, .6, 0, 4, 91)]))); hold(h.at(10.0, -60.7, 2), lambda: (b.push(0, .965, 0), [bread(b, -.7 + .25 * i, .018 * k, .15 - .1 * (i % 2), 25 * i, .11) for i in range(4) for k in range(3)], [doughball(b, .35 + .13 * (i % 4), .02 + .13 * (i // 4)) for i in range(8)], b.add(flat(.9, .55, .45, .002, 0), '#d8cdb4', .95, cell='plaster'), rollpin(b, .1, -.2), b.pop())); hold(h.at(8.4, -63.4, 0), lambda: (b.push(0, .80, 0), ph(b, 'wooden_bowl_01', .7, 0, .1, 0, 1.2), bread(b, -.75, 0, .2), bread(b, -.72, .018, .22, 60), b.pop())) if False else 0; hold(h.on(13.6, -62.6, -90, 0, off=.0), lambda: 0); hold(h.on(6.0, -60.4, 90, 1.6), lambda: hang(b, 'vcal', .32, -.6, 0)) if False else 0; hold(h.on(12.6, -63.2, 0, 1.7), lambda: pegs(b, .35, 0, 0, 0, .5, ('#d8d0bc', '#c8bea4'), 2)) if False else 0; hold(h.on(13.4, -59.4 - 3.1, -90, off=.2), lambda: ph(b, 'wooden_broom', .6, 0, 0, 0, r=rot(0, -8))); hold(h.at(11.9, -60.0, 0), lambda: woodpile(b))
    hold(h.on(8.6, -67.2, 0, 0, off=.27), lambda: [sack(b, -.1 + .47 * (i % 4), 0, 5 * i, .60, .42, i == 2, fill='#e2dac4', y=.0) for i in range(4)]); hold(h.on(9.4, -65.2, 180, 1.35), lambda: crateshelf(b, 0, 0, 0, 0, 1.6, [lambda: jars(b, -.4, 0, 6, 95), lambda: ph(b, 'wooden_bowl_01', .45, 0, 0, 0, .9)])); hold(h.on(13.6, -65.3 + .2, -90, off=.22), lambda: 0)
    # ---- 부잣집 ----
    b.tag = 'rich'
    hold(h.at(28.3, -51.6, 4), lambda: (0, [cushion(b, *q, i) for i, q in enumerate(((1.15, 1.4, 180), (-.2, 1.6, 175), (-1.2, .3, 88)))])); hold(h.on(30.6, -51.0, -90, 1.5), lambda: rugwall(b, 2, 1.1)); hold(h.on(26.0, -56.6, 0, off=.30), lambda: ph(b, 'vintage_cabinet_01', .0, 0, .05, 0, .86)) if False else 0; hold(h.on(29.8, -56.2, 0, off=.27), lambda: ph(b, 'drawer_cabinet')) ; hold(h.on(26.4, -47.2, 180, 1.6), lambda: 0); hold(h.on(26.2, -51.6, 90, 1.65), lambda: (hang(b, 'photo0', .4, -.5, 0, 0, 0, '#4a3018'), hang(b, 'photo1', .34, .1, .05, 0, 0, '#4a3018'))); N(0, 25.9, -49.1, 90, 1.2, '#7a2c30'); N(0, 28.2, -56.4, 0, 1.3, '#7a2c30'); N(0, 29.5, -47.1, 180, 1.3, '#7a2c30'); hold(h.on(30.4, -47.4, -90, off=.26), lambda: ph(b, 'brass_vase_01', -.2, 0, 0, 0, 1.1))
    hold(h.at(34.4, -53.3, 0), lambda: (foodtop(b, .965, 3, 6), rugon(b, 0, .001, 90, 2.0, 2, d=3.2))); hold(h.on(33.0, -56.5, 0, 0, off=.35), lambda: 0); hold(h.on(32.2, -55.9, 90, off=.36), lambda: ph(b, 'vintage_cabinet_01', .2, 0, 0, 0, .84)) if False else 0; hold(h.on(35.2, -52.5, 180, 1.5), lambda: hang(b, 'photo0', .5, 0, .2, 0, 0, '#4a3018')); N(0, 37.1, -54.35, -90, 1.05, '#7a2c30')
    hold(h.at(36.6, -47.8), lambda: bedtop(b, 'blan2', 9)); hold(h.on(34.4, -51.0, 0, 1.55), lambda: rugwall(b, 2)); hold(h.on(36.4, -51.0, 0, off=.27), lambda: ph(b, 'treasure_chest', .5, 0, 0)); hold(h.on(32.0, -50.6, 90, 1.72), lambda: pegs(b, 0, 0, 0, 0, .8, ('#7a2c30', '#40566a'), 3)); N(0, 33.93, -47.2, 180, 1.3, '#4a6a70') if False else 0
    b.tag = 'shelf'; auto(b, m, h)
    b.tag = 'more'; more(b, h)
    outside(b, h); b.err = .009; roofs(b, h); b.err = .003; cars.village(b, m)
    b.tag = 'motos'; [hold(h.at(x, z, 0), lambda: cars.moto(b, 0, 0, a, c, box_=bx)) for x, z, a, c, bx in ((-15.2, -8.2, 96, '#7a2c20', False), (15.0, -23.6, 4, '#2c5a6a', False), (24.2, -50.6 - 2.1, 8, '#3a3f3a', False))]; hold(h.at(-11.2, -47.3 - 7.2, 30), lambda: 0); hold(h.at(17.0, -31.6, 60), lambda: 0); [hold(h.at(*q), lambda: cars.cart(b, 0, 0, 0)) for q in ((-20.0, -62.0, 20),)]
def vase(b, k, x=0, y=0, z=0, a=0, s=1.): ph(b, f'ceramic_vase_0{k}', x, y, z, a, s, c=['#c98e5e', '#b9774a', '#d3a878', '#a8704c'][int(abs(b.M[-1][0, 3] * 7 + x * 31)) % 4])
def folded(b, x=0, y=0, z=0, n=4, w=.62, d=.40, sd=0):
    """개어 쌓은 이불"""
    r = np.random.RandomState(sd)
    for i in range(n): t = r.uniform(.07, .12); c = ['blan1', 'blan2', 'blan3', 'chkr'][(i + sd) % 4]; m = slab(w * r.uniform(.94, 1.04), t, d * r.uniform(.94, 1.04)); b.add(m.mv(x + r.uniform(-.015, .015), y, z, rot(r.uniform(-3, 3))), '#ffffff', .95, cell=c, full=True); y += t * .97
def shelffill(b, sd):
    """칸칸이 선반에 살림을 넣는다. 앞이 +z, 칸 셋, 바닥 높이 .42 .80 1.18, 꼭대기 1.56"""
    r = np.random.RandomState(sd)
    for y in (.425, .805, 1.185):
        for x in (-.345, 0, .345):
            t = r.randint(9); b.push(x, y, -.02, r.uniform(-12, 12))
            if t == 0: folded(b, 0, 0, 0, 2, .27, .26, sd + t)
            elif t == 1: [pot(b, 0, .085 * i, 0, .11 - .012 * i, .07, ['#8b8f91', '#b08a3a'][i % 2], lid=i == 1) for i in range(2)]
            elif t == 2: jars(b, 0, .02, 3, sd + 3)
            elif t == 3: vase(b, 4, 0, 0, 0, 0, .78)
            elif t == 4: [b.add(lathe([(0, .004), (.05, .004), (.105, .030), (.110, .032), (.104, .026), (.05, .0), (0, .0)][::-1], 18).mv(0, .012 * i, 0), ['#c9c2ac', '#8a4a30', '#c9c2ac', '#4a6a70'][i % 4], .35) for i in range(5)]
            elif t == 5: teapot(b, -.04, 0, 40, '#b08a3a'); glass(b, .09, .05, 0, False); glass(b, .10, -.04, 0, False)
            elif t == 6: [b.add(box(.17, .035, .23, .003, 0, .018 + .036 * i, 0).mv(r=rot(6 * i)), ['#6a2a24', '#2f4a5c', '#7a6a3a'][i % 3], .7, cell='vinyl') for i in range(3)]
            elif t == 7: ph(b, 'wooden_bowl_01', 0, 0, 0, 0, .8)
            b.pop()
    b.push(0, 1.565, 0); r.rand() < .6 and folded(b, -.25, 0, 0, 3, .46, .32, sd + 9); vase(b, 2, .28, 0, 0, 0, .9); b.pop()
def auto(b, m, h):
    """빈 선반을 채우고, 있던 깔개를 결이 고운 깔개로 덮는다"""
    for i, M in enumerate(m.ats('wooden_display_shelves_01')): b.push(*M[:3, 3], degrees_(np.arctan2(M[0, 2], M[2, 2])) + 90); shelffill(b, i * 7 + 2); b.pop()
    for i, M in enumerate(m.ats('painted_wooden_shelves')):
        b.push(*M[:3, 3], degrees_(np.arctan2(M[0, 2], M[2, 2]))); b.push(0, 1.13, 0); folded(b, 0, 0, 0, 2, .40, .28, i) if i % 3 else ph(b, 'Lantern_01', 0, 0, 0, 20 * i); b.pop(); b.push(0, .745, 0); jars(b, 0, .02, 3, i + 40); b.pop(); b.push(0, .485, 0); (pot(b, -.08, 0, 0, .10, .10) if i % 2 else folded(b, 0, 0, 0, 2, .34, .24, i + 5)); b.pop(); b.pop()
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    I = m.I[m.mat == 'rug']; key = np.unique(np.round(m.P * 500).astype(int), axis=0, return_inverse=True)[1].ravel(); u, inv = np.unique(key[I], return_inverse=True); K = inv.reshape(-1, 3); e = np.concatenate([K[:, [0, 1]], K[:, [1, 2]]]); l = cc(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(u),) * 2), directed=False)[1][K[:, 0]]
    for i in range(l.max() + 1):
        p = m.P[I[l == i]].reshape(-1, 3); lo, hi = p.min(0), p.max(0); w, d = hi[0] - lo[0], hi[2] - lo[2]
        if hi[1] - lo[1] > .3 or hi[1] > .5: continue
        a = 0 if d > w else 90; b.push((lo[0] + hi[0]) / 2, hi[1] + .001, (lo[2] + hi[2]) / 2, a); rugon(b, 0, 0, 0, min(w, d) + .03, 1 + i % 2, d=max(w, d) + .03); b.pop()
def m_root(): from mapio import ROOT; return ROOT
def bedtop(b, cov, sd):
    """침대 위 이부자리"""
    mattress(b, 0, .02, 0, 1.30, 1.86, cov, h=.10, pil='#d8d0bc', sd=sd, floor=False, y=.50); b.push(.0, .60, -.62, 6); b.pop()
def teaset(b): b.push(0, 0, 0); b.pop()
def rugwall(b, k, w=.95):
    e = b.at[f'rug{k}'][4]; hh = w * e[1] / e[0]; b.keep(w, hh); f = lambda u, v: ((u - .5) * w, (.5 - v) * hh - .015 * sin(u * pi) * v, .022 + .010 * sin(u * 13) * v); b.add(sheet(f, 12, 10, face=(0, 0, 1)), '#ffffff', .97, cell=f'rug{k}', full=True); b.add(cyl(.014, w + .16, 8, ax='x').mv(-w / 2 - .08, hh / 2 + .004, .022), WAL, .6, cell='wood')
def foodtop(b, y, sd=0, n=4):
    """상 위의 먹을 것"""
    r = np.random.RandomState(sd); b.push(0, y, 0)
    ph(b, 'carved_wooden_plate', -.35, 0, .05); [ph(b, k, -.35 + .06 * cos(t), .025, .05 + .06 * sin(t), 90 * i, 1.) for i, (k, t) in enumerate((('food_pomegranate_01', .3), ('food_apple_01', 2.4), ('food_lime_01', 4.4)))]; bread(b, .30, 0, .12, 10); bread(b, .28, .018, .10, 70); teapot(b, .02, -.12, 30, '#b08a3a'); [glass(b, .05 + .12 * i, .14 - .06 * i) for i in range(3)]; ph(b, 'wooden_bowl_02', .52, 0, -.14); ph(b, 'brass_goblets', -.62, 0, -.12, 0, .8) if n > 4 else 0; b.pop()
def teatop(b, y, i): b.push(0, y, 0); teapot(b, 0, 0, 40 * i, ['#a8adb0', '#b08a3a'][i % 2]); [glass(b, .16 * cos(t), .16 * sin(t)) for t in (.5 + i, 2.6 + i, 4.4 + i)]; bread(b, .02, 0, -.20, 30 * i) if i % 2 else ph(b, 'wooden_bowl_02', -.2, 0, -.1); b.pop()
def keybox(b, x, y, z, a): import put_yard; put_yard.keybox(b, x, y, z, a)
def luggage(b): ph(b, 'treasure_chest', 0, 0, 0, 0, .85); b.add(pillow(.55, .30, .34, .4, 10, 8).mv(.75, 0, 0), '#7a5a34', .95, cell='sack'); b.add(tube([(.55, .28, 0), (.65, .40, 0), (.85, .40, 0), (.95, .28, 0)], .012, 6, 10), '#4a3420', .9)
def doughball(b, x, z): b.add(lathe([(0, 0), (.045, .004), (.052, .022), (.035, .042), (0, .048)], 12).mv(x, 0, z), '#e2d6b8', .8)
def rollpin(b, x, z): b.add(cyl(.022, .30, 12, b=.005, ax='x').mv(x, .024, z), PIN, .6, cell='wood'); [b.add(cyl(.011, .07, 8, ax='x').mv(x + q, .024, z), PIN, .6, cell='wood') for q in (-.07, .30)]
def woodpile(b): [b.add(cyl(.03 + .015 * hs(i), .5, 7).mv(r=rot(90 + 8 * (hs(i + 3) - .5), 88)).mv(-.25, .035 + .062 * (i // 5), (i % 5) * .072 + .03 * (i // 5 % 2)), '#6a5038', .92, cell='plank') for i in range(14)]
def more(b, h):
    """아직 허전한 벽과 구석"""
    hold = lambda q, f: (q, f(), b.pop())
    hold(h.on(-18.4, -12.0, -90, 0, h=.4, off=.26), lambda: 0); hold(h.on(-26.2, -9.0, -90, 0, h=.6, off=.28), lambda: (folded(b, 0, 0, 0, 5, .80, .46, 1),)); hold(h.on(-28.6, -30.9, -90, 0, h=.6, off=.30), lambda: folded(b, .0, 0, 0, 4, .75, .44, 2)) if False else 0; hold(h.on(-34.9, -27.0 + .6, 90, 0, h=.6, off=.0), lambda: 0)
    hold(h.on(6.0, -12.0 + 1.2, 90, 0, h=.6, off=.28), lambda: folded(b, .9, 0, 0, 5, .78, .44, 3)); hold(h.on(12.6, -26.5, 0, 0, h=.6, off=.28), lambda: folded(b, -.7, 0, 0, 4, .75, .44, 4)) if False else 0; hold(h.on(37.4, -24.8 + .0, 0, 0, h=.6), lambda: 0) if False else 0; hold(h.on(33.4, -18.5, 180, 0, h=.6, off=.28), lambda: folded(b, 0, 0, 0, 5, .78, .44, 5)); hold(h.on(-5.2, -66.0, 0, 0, h=.6, off=.28), lambda: folded(b, .2, 0, 0, 5, .76, .44, 6)); hold(h.on(32.2, -47.4, 180, 0, h=.6, off=.28), lambda: folded(b, .2, 0, 0, 5, .76, .44, 7)); hold(h.on(-17.3, -48.2, 180, 0, h=.6, off=.28), lambda: folded(b, .1, 0, 0, 4, .72, .44, 8))
    hold(h.on(-32.0, -57.8 + 3.4, 90, 1.5), lambda: rugwall(b, 2)); hold(h.on(-28.8, -57.8, 0, 0, h=.7, off=.24), lambda: [vase(b, 2, i * .3 - .3, 0, 0, 40 * i, 1.2) for i in range(3)]) if False else 0; hold(h.on(-23.6, -48.2, 180, 1.4), lambda: 0) if False else 0; hold(h.on(-22.0, -54.0 + .2, -90, 1.75), lambda: 0) if False else 0
    hold(h.on(-5.2, -4.7, 180, 0, h=.5, off=.24), lambda: 0); hold(h.on(-10.4, -6.6 + 2.0, -90, 1.7), lambda: hang(b, 'vcal', .3, 0, 0)); hold(h.on(-12.0, -4.6, 180, 1.35), lambda: crateshelf(b, 0, 0, 0, 0, 1.2, [lambda: jars(b, -.35, 0, 4, 77), lambda: pot(b, .25, 0, 0, .10, .10)])); hold(h.on(26.0, -56.4 + .0, 0, 1.5, h=1.6), lambda: 0) if False else 0; hold(h.on(31.0, -55.0 - 1.0, 90, 0, h=.6, off=.27), lambda: vase(b, 3, .0, 0, 0, 0, 1.5)); hold(h.on(26.4, -55.0, 90, 1.5), lambda: 0) if False else 0
def outside(b, h):
    """골목과 문 앞"""
    b.tag = 'lane'; hold = lambda q, f: (q, f(), b.pop())
    hold(h.at(-24.2, -26.0, 40), lambda: 0); [hold(h.at(*q), lambda: tarp(b, 0, 0, 0, 0, 2.0, 1.2, .7, c, i)) for i, (q, c) in enumerate((((-38.9, -20.2 - 13.4, 90), '#7a6a44'), ((38.9, -44.4 - 3.0, 90), '#3f6a72'), ((23.6, -69.0 + .0, 0), '#7a6a44'))) if i != 2]
def roofs(b, h):
    """옥상 셋은 사람이 오른다: 벽 쪽에만 놓는다. 나머지 지붕에는 넉넉히"""
    hold = lambda q, f: (q, f(), b.pop()); Y = lambda x, z: h.floor(x, z, 14.); P = lambda x, z, a=0: b.push(x, Y(x, z), z, a)
    b.tag = 'roofw'                                                                                 # 오르는 옥상
    hold(P(-13.85, -24.3, 90), lambda: (dish(b, 0, 0, .15, 60, .42),)); hold(P(-13.7, -21.0, 90), lambda: (mattress(b, 0, 0, 0, .8, 1.7, 'blan1', sd=31),)); hold(P(-5.35, -18.2, -90), lambda: [vase(b, 2, -.3, 0, 0, 0, 1.1), ph(b, 'wooden_bucket_02', .3, 0, .0)]); hold(P(-13.9, -17.0, 90), lambda: antenna(b, 0, 0, 0, 0, 2.4)); hold(P(-9.0, -24.9, 0), lambda: driedtray(b))
    hold(P(18.55, -23.6, 90), lambda: acunit(b, 0, 0, .02)); hold(P(27.0, -26.8, 0), lambda: dish(b, 0, 0, .1, -20, .42)); hold(P(20.6, -18.75, 180), lambda: driedtray(b)); hold(P(24.0, -18.6, 180), lambda: [vase(b, 3, i * .3, 0, 0, 0, 1.2) for i in range(2)]); hold(P(27.3, -19.3, -90), lambda: 0)
    hold(P(-30.5, -72.6, 90), lambda: antenna(b, 0, 0, 0, 40, 2.4)); hold(P(-21.75, -66.5, -90), lambda: acunit(b, 0, 0, .02)); hold(P(-28.0, -73.9, 0), lambda: 0); hold(P(-30.4, -67.0, 90), lambda: (dish(b, 0, 0, .1, 30, .42),)); hold(P(-24.6, -74.1 + .1, 0), lambda: [b.add(box(.29, .10, .14, .006, -.45 + .30 * (i % 4), .05 + .10 * (i // 4), 0), '#a8845a', .95, cell='conc') for i in range(10)])
    b.tag = 'roofs'                                                                                  # 오르지 않는 지붕: [x0, x1, z0, z1]
    Z = ((-13.4, -4.4, -12.6, -3.9), (-30.6, -17.9, -12.6, -3.9), (-36.6, -27.4, -34.6, -25.4), (-23.1, -13.4, -37.1, -27.9), (4.6, 13.8, -13.1, -4.4), (4.8, 13.6, -27.1, -17.4), (32.4, 38.6, -30.6, -17.4), (-33.6, -16.4, -58.6, -47.4), (-13.1, -3.9, -66.6, -57.4), (5.4, 14.1, -67.6, -59.4), (25.4, 37.6, -57.1, -46.4), (14.0, 21.6, -53.6, -46.0), (19.4, 28.6, -70.6, -62.6))
    for i, (x0, x1, z0, z1) in enumerate(Z):
        r = np.random.RandomState(i + 5); X = lambda u: x0 + (x1 - x0) * u; Q = lambda v: z0 + (z1 - z0) * v; base = np.median([Y(X(u), Q(v)) for u in (.3, .5, .7) for v in (.3, .5, .7)])
        def ok(x, z, s=.7): return all(abs(Y(x + p, z + q) - base) < .12 for p in (-s, 0, s) for q in (-s, 0, s))
        def free(s=.7):
            for _ in range(40):
                x, z = X(r.uniform(.12, .88)), Q(r.uniform(.12, .88))
                if ok(x, z, s) and all(hypot(x - u, z - v) > s + w for u, v, w in used): used.append((x, z, s)); return x, z
        used = []; K = [('tank', .85), ('dish', .5), ('laundry', 1.6), ('tarp', 1.2), ('chim', .3), ('bricks', .6), ('tray', .7), ('ant', .5), ('mat', 1.1), ('tyre', .5)]; r.shuffle(K); n = 5 + i % 3; K = ([q for q in K if q[0] in ('tank', 'chim')][:2] + [q for q in K if q[0] not in ('tank', 'chim')])[:n]
        for k, s in K:
            p = free(s)
            if not p: continue
            x, z = p; a = r.uniform(-15, 15) + 90 * r.randint(4); c = r.randint(9)
            with b.push(x, Y(x, z), z, a):
                if k == 'tank': watertank(b, 0, 0, 0, r.uniform(.52, .68), r.uniform(1.0, 1.35), ['#1d1f22', '#c8c6bc', '#2a5f94', '#1d1f22'][c % 4], .3, i)
                elif k == 'dish': dish(b, 0, 0, 0, 0, r.uniform(.36, .52))
                elif k == 'laundry': [b.add(cyl(.025, 1.8, 7, x=e * 1.55), '#7a5c3c', .8, cell='wood') for e in (-1, 1)]; laundry(b, (-1.55, 1.75, 0), (1.55, 1.75, 0), .08, sd=i)
                elif k == 'tarp': tarp(b, 0, 0, 0, 0, 2.0, 1.5, .5, ['#3f6a72', '#7a6a44', '#8a4a34'][c % 3], i)
                elif k == 'chim': chimney(b, 0, 0, 0, .10, 1.4, 'rust')
                elif k == 'bricks': [b.add(box(.29, .10, .14, .006, -.45 + .30 * (j % 4) + .02 * hs(j), .05 + .10 * (j // 4 // 2), .15 * (j // 4 % 2)), '#a8845a', .95, cell='conc') for j in range(18)]
                elif k == 'tray': driedtray(b)
                elif k == 'ant': antenna(b, 0, 0, 0, 0, 2.6)
                elif k == 'mat': rugon(b, 0, 0, 0, 1.3, 1 + c % 2) if c % 2 else matfloor(b, 0, 0, 0, 1.6, 2.0)
                elif k == 'tyre': tyre(b, 0, 0, 0); tyre(b, .06, .19, .03)
def driedtray(b):
    """볕에 말리는 대추와 고추"""
    for e, c in ((-.42, '#5a2c18'), (.42, '#a83420')): b.add(lathe([(0, .02), (.33, .02), (.37, .06), (.38, .062), (.375, .05), (.34, .005), (0, .004)][::-1], 24).mv(e, 0, 0), '#a88654', .9, cell='mat'); m = lathe([(0, .055), (.2, .05), (.33, .03)][::-1], 16); b.add(smooth(m.P + np.array([[0, .016 * hs(i), 0] for i in range(len(m.P))]), m.I, m.T, 20).mv(e, 0, 0), c, .6, cell='conc')
