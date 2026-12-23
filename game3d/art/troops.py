"""적: 주인공과 같은 몸에 다른 군복과 갑옷을 입힌다. python troops.py 출력폴더 이름..."""
import sys, numpy as np, anime, cast, forge
from PIL import Image
from anime import Person, strands
from people2 import coat, emblem, plate, scarf, greaves, bracer, hairline, STEEL, DSTEEL, GOLD, LEA, LEB, RED, BELT, sm
from numpy import sin, cos, pi, radians
from forge import M, tube, box, ball, lathe, move, grid, rgb, loft
from rig import B, NB, nz, V, axis, frame, ry, rx, rz
HEAD = ('hair', 'face', 'brow', 'lash', 'line', 'iris', 'high', 'white', 'mouth', 'extra', 'scalp')
BLACK = M('#4a4a5c', .34, 1, 'metal', tile=1.6); IRON = M('#6a6876', .36, 1, 'metal', tile=1.6); EYE = M('#ff3a1a', .5, 0, glow=1.0); DARK = M('#070508', .95); BRONZE = M('#9a6a34', .34, 1, 'metal', tile=3)


def center(s): e = (s.eyes['L'] + s.eyes['R']) / 2; return V(0, e[1], e[2] - .052)


def raven(s, mat, trim, eye=EYE, plume=None, crest=.030, beak=.42, k=1.0):
    """까마귀 부리처럼 앞이 뾰족한 투구. 눈 틈이 안쪽으로 꺾여 사납게 보인다"""
    c = center(s); put = lambda v, f, m, uv=None, **q: s.put(np.asarray(v) * k + c, f, m, uv, 'head', **q); sx = lambda h, y: (.93, 1.02 + .20 * max(0, -cos(h)) ** 3 * sm(.02, -.10, y))
    # 머리통: 이마에서 목덜미까지
    pr = [(.140, -.135), (.136, -.09), (.134, -.03), (.132, .02), (.127, .065), (.112, .108), (.084, .140), (.045, .160), (.001, .165)]; v, f, uv = lathe(pr, 40, sx); m = v[f].mean(1); f = f[~((m[:, 2] > .035) & (m[:, 1] < .034))]; put(v, f, mat, uv, crease=50)
    # 얼굴 가리개: 가운데 능선이 부리처럼 나온다
    n, q = 9, 23; v, uv = [], []
    for i in range(n):
        t = i / (n - 1); y = -.010 - .140 * t; r = .137 - .020 * t ** 1.6; pk = beak * np.exp(-((t - .34) / .42) ** 2)
        for j in range(q): h = radians(-86 + 172 * j / (q - 1)); z = cos(h) * r * (1.05 + pk * max(0, cos(h)) ** 7); v.append((sin(h) * r * .95, y - .018 * max(0, cos(h)) ** 3 * (1 - t) + .030 * abs(sin(h)) ** 2 * (1 - t), z)); uv.append((h * .13, y))
    v = np.array(v); F = grid(n, q); F = F if np.cross(v[F[90][1]] - v[F[90][0]], v[F[90][2]] - v[F[90][0]])[2] > 0 else F[:, ::-1]; e = len(v); inn = v * V(.965, 1, .965); put(np.vstack([v, inn]), np.vstack([F, F[:, ::-1] + e]), mat, np.vstack([uv, uv]), crease=38); tv, f, u = tube(v[:q], .0050, 6); put(tv, f, trim, u); tv, f, u = tube(v[-q:], .0045, 6); put(tv, f, trim, u)
    v, f, uv = ball((.118, .040, .118), (0, .018, .008), 18); put(v, f, DARK, uv)
    for sg in (-1, 1): p = [V(sg * x, y, z) for x, y, z in ((.014, .004, .150), (.042, .014, .143), (.074, .030, .122))]; v, f, uv = tube(p, [.0040, .0082, .0030], 8, flat=(1, .8)); put(v, f, eye, uv)
    # 이마 테와 볏
    p = [(sin(a) * .1285, .036 + .012 * abs(sin(a)) - .008 * max(0, cos(a)) ** 6, cos(a) * .1425) for a in np.linspace(-1.5, 1.5, 21)]; v, f, uv = tube(p, .0070, 7); put(v, f, trim, uv)
    A = np.linspace(.42, 2.75, 15); R = [[(w, (.150 + (crest * sin((a - .42) / 2.33 * pi) ** .6 if o else 0)) * sin(a) + .012, (.150 + (crest * sin((a - .42) / 2.33 * pi) ** .6 if o else 0)) * cos(a)) for w, o in ((-.008, 0), (-.003, 1), (.003, 1), (.008, 0))] for a in A]; v, f = loft(R); put(v, f, trim, crease=40)
    if plume is not None:
        for i in range(26): t = i / 25; a = .75 + t * 1.75; p = V(0, (.165) * sin(a) + .012, .165 * cos(a)); d = nz(V(0, sin(a), cos(a))); L = .75 + .5 * t; q_ = [p, p + d * .05 * L + V(0, .01, -.02), p + d * .078 * L + V(0, -.005, -.085 * L), p + d * .055 * L + V(0, -.07 * L, -.17 * L), p + d * .02 + V(0, -.16 * L, -.22 * L)]; v, f, uv = tube(q_, [.008, .017, .017, .012, .002], 6, flat=(.8, 1.2)); put(v, f, plume, uv)
    return s


def great(s, mat, trim, eye=EYE, horns=True, k=1.06):
    """통투구: 십자 테와 뿔"""
    c = center(s); put = lambda v, f, m, uv=None, **q: s.put(np.asarray(v) * k + c, f, m, uv, 'head', **q); pr = [(.128, -.170), (.140, -.120), (.140, -.02), (.138, .035), (.132, .09), (.108, .135), (.052, .162), (.001, .165)]; v, f, uv = lathe(pr, 40, lambda h, y: (.92, 1.04 + .15 * max(0, cos(h)) ** 8)); put(v, f, mat, uv, crease=40)
    for sg in (-1, 1):
        T = ry(sg * 24); at = V(sg * .054, .012, .139); v, f = box((.086, .017, .02), (0, 0, 0), .003); put(move(v, T @ rz(sg * 9), at), f, eye); [put(move(box((.100, .009, .022), (0, 0, 0), .002)[0], T @ rz(sg * 9), at + V(0, q, .003)), box((.100, .009, .022), (0, 0, 0), .002)[1], trim) for q in (.015, -.015)]
    v, f = box((.018, .29, .018), (0, -.025, .163), .004); put(v, f, trim)
    for i in range(8): a = (i - 3.5) * .22; v, f = box((.008, .034, .012), (0, 0, 0), .001); put(move(v, ry(np.degrees(a)), (sin(a) * .128, -.085 + .02 * (i % 2), cos(a) * .146 + .006)), f, DARK) if abs(i - 3.5) > .6 else None
    p = [(sin(a) * .1305, .050, cos(a) * (.1450 + .02 * max(0, cos(a)) ** 8)) for a in np.linspace(0, 2 * pi, 33)]; v, f, uv = tube(p, .0075, 7, False); put(v, f, trim, uv)
    if horns:
        for sg in (-1, 1): p = [(sg * .115, .085, -.01), (sg * .19, .115, -.015), (sg * .245, .20, .005), (sg * .235, .33, .045)]; v, f, uv = tube([np.array(p[0])] + [((1 - t) ** 3) * np.array(p[0]) + 3 * (1 - t) ** 2 * t * np.array(p[1]) + 3 * (1 - t) * t * t * np.array(p[2]) + t ** 3 * np.array(p[3]) for t in np.linspace(.12, 1, 9)], np.linspace(.034, .002, 10), 12); put(v, f, M('#d6c9ae', .5, 0, 'rock', tile=5), uv, crease=80); [put(*(lambda q: (q[0], q[1], trim, q[2]))(tube([(sg * .108, .083, -.01), (sg * .126, .088, -.01)], .040, 12)))]
    return s


def kettle(s, mat, trim, eye=EYE):
    """챙 넓은 쇠모자와 사슬 두건"""
    c = center(s); put = lambda v, f, m, uv=None, **q: s.put(np.asarray(v) + c, f, m, uv, 'head', **q); v, f, uv = lathe([(.215, .040), (.190, .058), (.148, .068), (.140, .085), (.128, .125), (.096, .160), (.05, .178), (.001, .184)], 38, lambda h, y: (.96, 1.05)); put(v, f, mat, uv, crease=45); v2 = v.copy(); put(v * V(.98, 1, .98) - V(0, .010, 0), f[:, ::-1], DARK, uv); p = [(sin(a) * .206, .041, cos(a) * .226) for a in np.linspace(0, 2 * pi, 37)]; v, f, uv = tube(p, .0055, 6, False); put(v, f, trim, uv)
    v, f, uv = lathe([(.150, -.215), (.142, -.16), (.136, -.09), (.137, -.02), (.136, .06)], 34, lambda h, y: (.94, 1.03 + .06 * max(0, cos(h)) ** 3)); m = v[f].mean(1); put(v, f[~((m[:, 2] > .07) & (m[:, 1] > -.045) & (abs(m[:, 0]) < .085))], M('#8d8f9e', .45, .9, 'mail', tile=3.2), uv); v, f, uv = ball((.112, .075, .112), (0, .01, .01), 16); put(v, f, DARK, uv)
    for sg in (-1, 1): v, f, uv = tube([V(sg * .020, .004, .120), V(sg * .042, .011, .117), V(sg * .064, .018, .106)], [.003, .0062, .003], 8); put(v, f, eye, uv)
    return s


def hood(s, mat, trim, eye, mask=None, deep=.05):
    """깊은 두건. 속은 어둡고 눈만 빛난다"""
    c = center(s); put = lambda v, f, m, uv=None, **q: s.put(np.asarray(v) + c, f, m, uv, 'head', **q); n, q = 15, 27; v, uv = [], []
    for i in range(n):
        t = i / (n - 1); a = radians(-38 + 236 * t); R = .158 + .018 * sin(t * pi) + .030 * max(0, t - .7)
        for j in range(q): u = j / (q - 1) * 2 - 1; w = .148 * (1 - .25 * abs(t - .5)); x = u; yb, zb = sin(a) * R, cos(a) * R; v.append((sin(u * 1.45) * w, yb * cos(u * 1.3) ** .5 - .05 * abs(u) ** 2 if cos(u * 1.3) > 0 else 0, zb * cos(u * 1.25) ** .6 if cos(u * 1.25) > 0 else 0))
    # 단순하고 튼튼하게: 회전체 두건
    v, f, uv = lathe([(.190, -.235), (.172, -.19), (.156, -.13), (.156, -.04), (.156, .05), (.146, .11), (.114, .165), (.06, .200), (.001, .212)], 40, lambda h, y: (.96, 1.05 + .16 * max(0, -cos(h)) ** 2 * sm(-.02, .12, y) + .20 * max(0, cos(h)) ** 3)); m = v[f].mean(1); hole = (m[:, 2] > .05) & (m[:, 1] > -.120) & (m[:, 1] < .100 - 1.2 * np.maximum(0, abs(m[:, 0]) - .06)) & (abs(m[:, 0]) < .098); f = f[~hole]; put(v, f, mat, uv, crease=70); put(v * V(.965, .985, .965), f[:, ::-1], DARK, uv)
    v, f, uv = ball((.128, .150, .120), (0, -.02, .0), 20); put(v, f, DARK, uv)
    for sg in (-1, 1): v, f, uv = ball((.0135, .0085, .008), (sg * .040, .006, .116), 10); put(v @ np.eye(3), f, eye, uv)
    if mask is not None: v, f, uv = lathe([(.112, -.150), (.128, -.10), (.130, -.045), (.124, -.018)], 30, lambda h, y: (.93, 1.02 + .16 * max(0, cos(h)) ** 4)); put(v, f[v[f].mean(1)[:, 2] > 0], mask, uv, crease=60)
    return s


def breast(s, mat, trim, belly=.012): return s.cuirass(mat, trim, .014, (1.10, 1.455), True, belly)


def uniform(name='c', tall=1.80, base='#3a2229', dark='#1d141b', trim='#c08a3a', hem=.55, gap=(.02, .20), chest='#241820', pants='#1c1a22', shoes='#17110f', hide=HEAD, **k):
    s = Person(name, tall, drop=hide); c = coat(s, base, dark, trim, None, hem=hem, gap=gap, chest=chest, collar=dark, cuff=dark, **k); s.skirt_weights(BELT - .01, .6); b = s.paint('bottoms', 768, 768); b.fill(pants); b.f = np.clip(b.f, .5, 1.7); h = s.paint('shoes', 256, 256); h.fill(shoes); s.coat = c; s.slim = 9000; return s


def soldier(out, name='soldier'):
    crim = dict(base='#7a1a24', dark='#2a1119', trim='#c08a3a', chest='#3a141c', pants='#1d1a22')
    if name == 'shield': crim.update(base='#5a1c26')
    if name == 'spear': crim.update(base='#74301c', dark='#2a1710')
    s = uniform(**crim); s.skin(f'{out}/{name}.webp', size=1024); breast(s, BLACK, BRONZE); [plate(s, c, .98, BLACK, BRONZE, 3) for c in 'LR']; bracer(s, BLACK, BRONZE); greaves(s, BLACK, BRONZE, .48); s.belt(BELT, LEB, .046, .012, BRONZE)
    if name == 'soldier': raven(s, BLACK, BRONZE); cast.hold(s, cast.sword(0.86, 0.052, 0.17, 0.21, M('#aeb3c0', 0.28, 1, 'metal'), BRONZE, LEB, notch=0.35), 'wpnR')
    if name == 'shield': kettle(s, BLACK, BRONZE); cast.hold(s, cast.spear(), 'wpnR'); cast.hold(s, cast.shield('#7a1a24', '#4a4756'), 'wpnL')
    if name == 'spear': raven(s, BLACK, BRONZE, crest=.06); cast.hold(s, cast.spear(), 'wpnR')
    s.meta = dict(lining=[.62, .16, .16]); s.save(f'{out}/{name}.json')


def elite(out):
    s = uniform(base='#e4e0e6', dark='#7a1a24', trim='#d9a441', hem=.42, gap=(.02, .19), chest='#7a1a24', pants='#201d28'); emblem(s.coat, (0, 1.27, 0), .095, '#a3161f'); s.skin(f'{out}/elite.webp', size=1024); g = M('#d9a441', .30, 1, 'metal', tile=3); w = M('#c9cdd8', .28, 1, 'metal', tile=1.6); breast(s, w, g); [plate(s, c, 1.12, w, g, 4) for c in 'LR']; bracer(s, w, g); greaves(s, w, g, .50); s.belt(BELT, LEA, .05, .012, g); raven(s, w, g, EYE, M('#b3121f', .8, 0, 'hair', tile=4)); s.cape(M('#8c1420', .8, 0, 'plain', tile=2), 1.47, .38, .17, .36, z0=-.13, trim='#d9a441')
    cast.hold(s, cast.sword(1.02, 0.058, 0.20, 0.26, M('#d4d9e4', 0.22, 1, 'metal'), g, LEB), 'wpnR'); s.meta = dict(lining=[.70, .10, .12]); s.slim = 12500; s.save(f'{out}/elite.json')


def rifle(out):
    s = uniform(base='#4a2a22', dark='#23140f', trim='#c08a3a', hem=.36, gap=(.01, .15), chest='#33201a', pants='#23202a', hide=()); s.hairtex = strands('#2b2126', '#4a3438', '#6a4a48'); s.skin(f'{out}/rifle.webp', iris=['#1c0a08', '#7a2a12', '#d8742a', '#ffd9a0'], face=hairline('#2b2126'), angry=.8, size=1024); c = center(s)
    v, f, uv = lathe([(.125, -.215), (.126, -.15), (.124, -.09), (.118, -.040)], 32, lambda h, y: (.92, 1.02 + .14 * max(0, cos(h)) ** 4)); s.put(v + c, f, M('#8c1a22', .85, 0, 'plain', tile=2), uv, 'head')
    v, f, uv = lathe([(.262, .092), (.20, .088), (.160, .086), (.154, .115), (.142, .175), (.10, .205), (.001, .212)], 44, lambda h, y: (.98, 1.04)); hh = np.arctan2(v[:, 0], v[:, 2]); rr = np.hypot(v[:, 0], v[:, 2]); v[:, 1] += sm(.15, .262, rr) * (.085 * np.maximum(0, np.cos(hh * 1.5)) ** 2 * (rr > .165)); s.put(v + c, f, M('#2a1c20', .7, 0, 'leather', tile=2), uv, 'head', crease=60); s.put(v * V(.985, 1, .985) + c - V(0, .008, 0), f[:, ::-1], M('#120c0e', .9), uv, 'head'); p = [(sin(a) * .157, .100, cos(a) * .163) for a in np.linspace(0, 2 * pi, 33)]; v, f, uv = tube(p, .010, 7, False, flat=(1, 1.5)); s.put(v + c, f, M('#b3121f', .7), uv, 'head')
    for i in range(3): v, f, uv = tube([V(-.15, .10, -.03 - i * .02), V(-.19, .20 - i * .02, -.07 - i * .02), V(-.20, .27 - i * .05, -.16 - i * .02), V(-.17, .25 - i * .06, -.26)], [.006, .018, .020, .003], 7, flat=(.5, 1.4)); s.put(v + c, f, M('#b3121f', .8, 0, 'hair', tile=4), uv, 'head')
    plate(s, 'L', .95, BLACK, BRONZE, 3); bracer(s, LEA, BRONZE); greaves(s, LEB, BRONZE, .50); s.belt(BELT, LEA, .05, .012, BRONZE); s.pouch(.17, .96, .06, LEA, yaw=70); s.pouch(-.17, .96, .06, LEA, yaw=-70); s.strap((.10, 1.44, .03), (-.15, 1.05, .03), LEA, .036, .014); s.strap((-.15, 1.05, -.03), (.10, 1.44, -.05), LEA, .036, .014, back=True); cast.hold(s, cast.musket(), 'wpnR'); s.meta = dict(lining=[.45, .16, .12]); s.save(f'{out}/rifle.json')


def staff():
    m = cast.Mesh(); w = M('#2c2430', .6, 0, 'planks', tile=3); g = M('#b9a4e8', .3, 1, 'metal', tile=3); v, f, uv = tube([(x, .010 * sin(x * 5), .008 * cos(x * 4)) for x in np.linspace(-.80, 1.05, 14)], [.017] * 14, 9); m.add(v, f, w, uv)
    for i in range(4):
        a = pi * i / 2; q = [(1.03, 0, 0), (1.12, .085 * cos(a), .085 * sin(a)), (1.24, .080 * cos(a), .080 * sin(a)), (1.33, .02 * cos(a), .02 * sin(a))]; v, f, uv = tube(q, [.012, .010, .008, .002], 7); m.add(v, f, g, uv)
    v, f, uv = ball(.047, (1.19, 0, 0), 14); m.add(v, f, M('#a06aff', .3, 0, glow=1.0), uv); return m


def mage(out):
    s = uniform(base='#2c2348', dark='#15101f', trim='#9f86e0', hem=.26, gap=(.0, .10), chest='#1c1630', pants='#141019'); emblem(s.coat, (0, 1.27, 0), .09, '#9f86e0'); s.skin(f'{out}/mage.webp', size=1024); v = M('#b9a4e8', .3, 1, 'metal', tile=3); hood(s, M('#2c2348', .85, 0, 'plain', tile=2), v, M('#b06aff', .4, 0, glow=1.0), M('#d8d2e4', .4, .3)); plate(s, 'L', .9, M('#4a3f6a', .4, 1, 'metal'), v, 3); plate(s, 'R', .9, M('#4a3f6a', .4, 1, 'metal'), v, 3); bracer(s, M('#4a3f6a', .4, 1, 'metal'), v); s.belt(BELT, LEB, .05, .012, v); s.cape(M('#241b3c', .85, 0, 'plain', tile=2), 1.47, .20, .16, .40, z0=-.13, trim='#9f86e0'); cast.hold(s, staff(), 'wpnR'); s.meta = dict(lining=[.40, .28, .72]); s.save(f'{out}/mage.json')


def bomber(out):
    s = uniform(base='#5a4a2a', dark='#241c12', trim='#c9722a', hem=.58, gap=(.03, .2), chest='#3a2e1c', pants='#2a2420'); s.skin(f'{out}/bomber.webp', size=1024); o = M('#c9722a', .35, 1, 'metal', tile=3); hood(s, M('#5a4a2a', .85, 0, 'plain', tile=2), o, M('#ff9a2a', .4, 0, glow=1.0), LEB); c = center(s)
    for sg in (-1, 1): v, f, uv = tube([(sg * .040, .006, .098), (sg * .042, .006, .132)], .030, 16); s.put(v + c, f, o, uv, 'head'); v, f, uv = ball((.024, .024, .010), (sg * .042, .006, .131), 12); s.put(v + c, f, M('#ffb03a', .2, 0, glow=.9), uv, 'head')
    plate(s, 'R', .95, BLACK, o, 3); bracer(s, LEA, o); greaves(s, LEB, o, .46); s.belt(BELT, LEA, .06, .012, o)
    for i, (x, z, y) in enumerate(((.16, .07, 30), (-.16, .07, -30), (.19, -.03, 90), (-.19, -.03, -90), (.09, -.17, 160), (-.09, -.17, 200))): v, f, uv = ball(.046, (x, .955, z), 12); s.put(v, f, M('#2a2428', .4, .8, 'metal'), uv, 'hips'); v, f, uv = tube([(x, 1.0, z), (x * 1.05, 1.03, z * 1.05)], .008, 6); s.put(v, f, M('#ff9a2a', .5, 0, glow=.8), uv, 'hips')
    cast.hold(s, cast.sword(0.42, 0.05, 0.13, 0.12, M('#aeb3c0', 0.28, 1, 'metal'), o, LEB, notch=0.5), 'wpnR'); s.meta = dict(lining=[.4, .28, .14]); s.save(f'{out}/bomber.json')


def hammer():
    m = cast.Mesh(); i = M('#5a5766', .34, 1, 'metal', tile=1.6); v, f, uv = tube([(-.55, 0, 0), (1.12, 0, 0)], .020, 10); m.add(v, f, M('#3a2620', .6, 0, 'planks', tile=3), uv); v, f = box((.27, .50, .27), (1.13, .0, 0), .045); m.add(v, f, i, crease=30)
    for sg in (-1, 1): v, f = box((.32, .06, .32), (1.13, sg * .21, 0), .02); m.add(v, f, BRONZE, crease=30); v, f = box((.20, .012, .20), (1.13, sg * .252, 0), .004); m.add(v, f, M('#ff5a1a', .5, 0, glow=.55), crease=30)
    return m


def brute(out):
    s = uniform(base='#3a3a44', dark='#17161c', trim='#9a6a34', hem=.60, gap=(.03, .2), chest='#26252e', pants='#17161c'); s.skin(f'{out}/brute.webp', size=1024); breast(s, BLACK, BRONZE, .055); s.cuirass(M('#2b2a34', .36, 1, 'metal', tile=1.6), BRONZE, .02, (1.08, 1.40), True, .075); [plate(s, c, 1.62, BLACK, BRONZE, 4) for c in 'LR']; bracer(s, BLACK, BRONZE, a=.05); [s.limb('fore' + c, 'hand' + c, (.10, .98), .040, BLACK, nt=6, nth=18, far=.25, bone='fore' + c, crease=50) for c in 'LR']; greaves(s, BLACK, BRONZE, .56); s.belt(BELT, LEB, .09, .030, BRONZE); great(s, BLACK, BRONZE, EYE, False, 1.0); s.skirt(BLACK, (1.06, .74), (.185, .165), .10, (0, 360), 5, 30, .002, 10); cast.hold(s, hammer(), 'wpnR'); s.meta = dict(lining=[.3, .1, .1]); s.save(f'{out}/brute.json')


def knight(out):
    s = uniform(base='#2a2832', dark='#121117', trim='#c08a3a', hem=.40, gap=(.02, .2), chest='#1a1920', pants='#141319'); s.skin(f'{out}/knight.webp', size=1024); g = M('#c08a3a', .30, 1, 'metal', tile=3); breast(s, BLACK, g, .02); [plate(s, c, 1.42, BLACK, g, 5) for c in 'LR']; bracer(s, BLACK, g); greaves(s, BLACK, g, .54); s.belt(BELT, LEB, .06, .020, g); s.skirt(BLACK, (1.06, .72), (.180, .160), .10, (0, 360), 6, 32, .003, 12); s.skirt(M('#8c1420', .85, 0, 'plain', tile=2), (1.04, .40), (.190, .172), .10, (-26, 26), 10, 11, .008, 8); great(s, BLACK, g); s.cape(M('#7a1018', .85, 0, 'plain', tile=2), 1.50, .20, .22, .52, z0=-.15, trim='#c08a3a')
    cast.hold(s, cast.sword(1.35, 0.085, 0.42, 0.36, M('#7d7a88', 0.3, 1, 'metal'), g, LEB, M('#ff4a1c', 0.5, 0, glow=0.6), 0.5), 'wpnR'); s.meta = dict(lining=[.6, .1, .1]); s.save(f'{out}/knight.json')


CAST = dict(soldier=soldier, shield=lambda o: soldier(o, 'shield'), spear=lambda o: soldier(o, 'spear'), elite=elite, rifle=rifle, mage=mage, bomber=bomber, brute=brute, knight=knight)
if __name__ == '__main__': [CAST[n](sys.argv[1]) for n in sys.argv[2:] or CAST]
