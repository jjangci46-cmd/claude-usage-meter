"""레벨업판 인물. python people.py 출력폴더 이름...  (../../game3d/art 의 도구를 쓴다)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game3d/art'))
import numpy as np, anime, cast, forge
from PIL import Image
from numpy import sin, cos, pi, radians
from anime import Person, strands
from forge import M, tube, box, ball, lathe, move, grid, rgb, loft
from rig import B, NB, nz, V, axis, frame, ry, rx, rz
from people2 import coat, emblem, plate, scarf, greaves, bracer, hairline, longhair, stubble, both, AGE, lines, STEEL, DSTEEL, GOLD, LEA, LEB, RED, BELT, sm
from troops import uniform, raven, breast, center, HEAD, BLACK, EYE, DARK
BLK = M('#16161c', .55, 0, 'leather', tile=2.5); GUN = M('#3a3d4a', .32, 1, 'metal', tile=1.6); BONE = M('#e0d6bc', .5, 0, 'rock', tile=4)
INK = strands('#0f1016', '#23242e', '#565a70')


def pants(s, a, b=None, y=.5, shoes='#1a1a20'):
    p = s.paint('bottoms', 768, 768); p.fill(a); b and p.fill(b, p.y < y); p.f = np.clip(p.f, .5, 1.7); h = s.paint('shoes', 256, 256); h.fill(shoes); h.f = np.clip(h.f, .45, 1.8); return s


def hoodie(s, mat, lace='#d8dade'):
    """목 뒤로 젖힌 모자와 끈"""
    n = s.J('neck'); nt, nh = 9, 40; v, uv = [], []
    for i in range(nt):
        t = i / (nt - 1)
        for j in range(nh + 1): a = 2 * pi * j / nh; b = max(0, -cos(a)); r = .078 + .030 * sin(t * pi) + .052 * b ** 1.5 * sin(t * pi) ** .7; y = n[1] - .050 + .075 * t + .030 * b * sin(t * pi) - .050 * b ** 2 * (1 - t) - .034 * max(0, cos(a)) ** 3 * (1 - t * .4); v.append((sin(a) * r * 1.12, y, n[2] + .004 + cos(a) * r - .030 * b * sin(t * pi))); uv.append((a * .12, t * .12))
    v = np.array(v); F = grid(nt, nh + 1)[:, ::-1]; f0 = F[60]; F = F if np.cross(v[f0[1]] - v[f0[0]], v[f0[2]] - v[f0[0]]) @ (v[f0[0]] - n) > 0 else F[:, ::-1]; s.put(v, F, mat, uv, w=s.mix([('chest', .8), ('neck', .2)], len(v)))
    for e in (-1, 1): tv, f, u = tube([n + V(e * .030, -.045, .098), n + V(e * .034, -.12, .118), n + V(e * .032, -.19, .120)], [.0034, .0034, .0042], 6); s.put(tv, f, M(lace, .8), u, 'chest')
    return s


def jin0(out):
    """E급 헌터 성진우. 후드 집업에 청바지. 눈빛이 순하다"""
    s = Person('c', 1.74); c = coat(s, '#59616f', '#3d434f', None, '#2a2d35', hem=.84, gap=(.0, .012), tails=False, piping=False, chest='#4e5663', collar='#59616f', cuff='#3d434f'); y = c.y; c.fill('#8f97a6', c.M & (c.ax < .0035) & (c.z > 0) & (y > .9)); c.c *= 1 + .10 * sin(y * 160)[..., None] * ((c.ax > .60) & (c.ax < .70))[..., None]; s.skirt_weights(BELT - .06, .70); pants(s, '#2c3a58', '#26324c', .3, '#d4d6da')
    s.hairtex = INK; s.skin(f'{out}/jin0.webp', face=hairline('#15161c'), iris=['#0e0e14', '#2a2e3e', '#646c86', '#d8deee'], brow=['#15161c', '#2c2e38'], lash=['#121218', '#24242e', '#3c3c4a'], angry=.0); hoodie(s, M('#59616f', .92, 0, 'cloth', tile=2.4)); s.belt(BELT - .03, BLK, .030, .006, GUN); s.strap((.10, 1.36, .03), (-.15, .99, .03), BLK, .022, .010); s.strap((-.15, .99, -.03), (.10, 1.36, -.05), BLK, .022, .010, back=True); s.pouch(-.17, .92, .06, BLK, yaw=-75); s.meta = dict(lining=[.16, .18, .22]); s.save(f'{out}/jin0.json')


def jin(out):
    """각성한 성진우. 검은 롱코트, 푸르게 빛나는 눈"""
    s = Person('c', 1.86); c = coat(s, '#17181f', '#0b0b10', '#3b56b8', None, hem=.24, gap=(.012, .23), back=.03, piping=False, chest='#23252f', collar='#101117', cuff='#0b0b10'); s.skirt_weights(BELT - .01, .5); pants(s, '#14151b', '#0f1015', .52, '#0c0c10')
    s.hairtex = strands('#0b0c12', '#1c1e2a', '#4a5478'); s.skin(f'{out}/jin.webp', face=hairline('#0f1016'), iris=['#04102e', '#1048d8', '#38a8ff', '#e4faff'], brow=['#0f1016', '#24262f'], lash=['#08080c', '#1a1a22', '#30303c'], angry=.55)
    n = s.J('neck'); lap = M('#101117', .7, 0, 'leather', tile=2.2)                                 # 세운 깃
    nt, nh = 6, 34; v, uv = [], []
    for i in range(nt):
        t = i / (nt - 1)
        for j in range(nh + 1): a = -2.55 + 5.1 * j / nh; a = a + pi; r = .082 + .030 * t; v.append((sin(a) * r * 1.10, n[1] - .040 + (.085 + .035 * max(0, -cos(a))) * t - .05 * max(0, cos(a)) * (1 - t), n[2] + cos(a) * r - .004)); uv.append((a * .12, t * .12))
    v = np.array(v); F = grid(nt, nh + 1); q = len(v); s.put(np.vstack([v, v * V(.95, 1, .95) + V(0, 0, n[2] * .05)]), np.vstack([F, F[:, ::-1] + q]), lap, np.vstack([uv, uv]), w=np.tile(s.mix([('chest', .75), ('neck', .25)], 1), (2 * q, 1)), crease=70)
    [plate(s, e, .80, lap, GUN, 2) for e in 'LR']; bracer(s, BLK, GUN, a=.42); greaves(s, BLK, GUN, .46); s.belt(BELT, BLK, .042, .010, GUN); s.belt(BELT - .045, BLK, .026, .018, GUN); s.pouch(.172, .955, .046, BLK, yaw=78); s.strap((.10, 1.42, .03), (-.15, 1.05, .03), BLK, .026, .011); s.strap((-.15, 1.05, -.03), (.10, 1.42, -.05), BLK, .026, .011, back=True); s.meta = dict(lining=[.05, .07, .16]); s.save(f'{out}/jin.json')


def recolor(s, tops, dark, accent, bottoms):
    """'a' 몸의 원래 옷에 새 색을 입힌다"""
    im = np.asarray(s.P_['tops'][0]['im'], float) / 255; l = im[..., :3] @ [.3, .59, .11]; blue = (im[..., 2] > im[..., 0] + .05); dk = l < .30; o = im.copy(); o[..., :3] = rgb(tops) * (l / .93)[..., None] ** 1.2; o[dk, :3] = rgb(dark) * (l[dk] / .12)[:, None].clip(.5, 2); o[blue, :3] = rgb(accent) * (l[blue] / .33)[:, None].clip(.6, 1.7); s.edit['tops'] = Image.fromarray((o.clip(0, 1) * 255).astype(np.uint8), 'RGBA')
    im = np.asarray(s.P_['bottoms'][0]['im'], float) / 255; l = im[..., :3] @ [.3, .59, .11]; o = im.copy(); o[..., :3] = rgb(bottoms) * (l / .20)[..., None].clip(.5, 1.9); s.edit['bottoms'] = Image.fromarray((o.clip(0, 1) * 255).astype(np.uint8), 'RGBA'); s.neckkeep = True; return s


def juhee(out):
    """B급 치유사 이주희"""
    s = Person('a', 1.62); s.hairtex = strands('#8a4a22', '#c8783a', '#ffc890'); recolor(s, '#f0ece4', '#3a3a48', '#5aa88a', '#4a4a5c'); s.skin(f'{out}/juhee.webp', iris=['#1a2a14', '#3f7a3a', '#8ad07a', '#ecffdc'], brow=['#7a4220', '#b06a34'], face=hairline('#8a4a22'), size=1536, whole=True)
    m = cast.Mesh(); v, f, uv = tube([(-.36, 0, 0), (.62, 0, 0)], .013, 8); m.add(v, f, M('#e8e2d2', .5, 0, 'plain', tile=2), uv); v, f, uv = ball(.040, (.68, 0, 0), 14); m.add(v, f, M('#7affc0', .3, 0, glow=.8), uv)
    for i in range(3): a = 2 * pi * i / 3; v, f, uv = tube([(.60, 0, 0), (.66, .055 * cos(a), .055 * sin(a)), (.75, .03 * cos(a), .03 * sin(a))], [.007, .007, .002], 6); m.add(v, f, GOLD, uv)
    cast.hold(s, m, 'wpnR'); s.meta = dict(lining=[.5, .5, .46]); s.save(f'{out}/juhee.json')


def song(out):
    """C급 헌터 송치열. 희끗한 머리의 공격대장"""
    s = Person('c', 1.80); coat(s, '#5a5a3e', '#3c3c2a', None, '#2a2a1e', hem=.72, gap=(.0, .06), tails=False, piping=False, chest='#2b2d33', collar='#3c3c2a', cuff='#3c3c2a'); s.skirt_weights(BELT - .04, .62); pants(s, '#3a3428', '#2c281f', .48, '#2a2018'); s.hairtex = strands('#4a4a50', '#85858e', '#c8c8d0')
    s.skin(f'{out}/song.webp', iris=['#14161c', '#3a4048', '#7f8890', '#dfe4e8'], brow=['#4a4a50', '#7a7a82'], face=hairline('#55555c', both(AGE, stubble('#6a6a72', .9))), angry=.3, tint=(.97, .92, .88), size=1536); s.cuirass(M('#4a4d55', .4, 1, 'metal', tile=1.6), LEB, .014, (1.12, 1.44), True, .010); bracer(s, LEB, GUN); greaves(s, LEB, GUN, .48); s.belt(BELT, LEB, .05, .012, GUN); s.pouch(.17, .95, .055, LEB, yaw=75); cast.hold(s, cast.sword(.92, .050, .18, .20, STEEL, GUN, LEB), 'wpnR'); s.meta = dict(lining=[.2, .2, .15]); s.save(f'{out}/song.json')


def igris(out):
    """핏빛의 이그리트. 붉은 판갑, 등까지 내려오는 붉은 말총"""
    r_ = M('#9a1220', .28, 1, 'metal', tile=1.6); dk = M('#2a1a22', .32, 1, 'metal', tile=1.6); g = M('#c8a050', .30, 1, 'metal', tile=3); hr = M('#c01426', .7, 0, 'hair', tile=4); eye = M('#ffd8c0', .4, 0, glow=1.0)
    s = uniform(base='#3a0c14', dark='#1a060a', trim='#c8a050', hem=.30, gap=(.02, .2), chest='#2a0a10', pants='#1a1016'); s.skin(f'{out}/igris.webp', size=1024); breast(s, r_, g, .016); s.cuirass(dk, g, .012, (1.06, 1.24), True, .012); [plate(s, e, 1.30, r_, g, 5) for e in 'LR']; bracer(s, r_, g); greaves(s, r_, g, .55); s.belt(BELT, LEB, .055, .018, g); s.skirt(r_, (1.05, .74), (.182, .162), .10, (0, 360), 6, 32, .003, 12); raven(s, r_, g, eye, hr, crest=.045, beak=.34, k=1.02); longhair(s, hr, .62, 24, y=.055, w=.018, spread=.8); s.cape(M('#5a0a14', .85, 0, 'plain', tile=2), 1.50, .16, .20, .50, z0=-.15, trim='#c8a050')
    cast.hold(s, cast.sword(1.28, .066, .30, .34, M('#d8dce6', .2, 1, 'metal'), g, LEB, M('#ff3a3a', .5, 0, glow=.7)), 'wpnR'); s.meta = dict(lining=[.55, .08, .12]); s.slim = 14000; s.save(f'{out}/igris.json')


def beast_head(s, skin, k=1.0, ear=.16, nose=.05, tusk=0, eye=M('#ffd83a', .4, 0, glow=1.0), brow=.012, jaw=.0, hair=None):
    """고블린과 오크의 머리: 납작한 이마, 큰 귀, 이빨"""
    c = center(s); put = lambda v, f, m, uv=None, **q: s.put(np.asarray(v) * k + c, f, m, uv, 'head', **q); dark = skin.but(col=np.clip(skin.col * .55, 0, 1)); sh = lambda h, y: (.96 + .05 * max(0, cos(h * 2)) - .10 * max(0, y - .05) / .1, 1.06 + .10 * max(0, cos(h)) ** 2 * (1 if y < 0 else .5) + jaw * max(0, cos(h)) ** 3 * (y < -.04))
    v, f, uv = lathe([(.066, -.205), (.080, -.175), (.112, -.135), (.128, -.085), (.134, -.03), (.134, .02), (.126, .065), (.104, .105), (.062, .130), (.001, .138)], 30, sh); put(v, f, skin, uv, crease=80)
    v, f, uv = tube([(sin(a) * .118, .030 - .014 * cos(a * 3), cos(a) * .146 + brow) for a in np.linspace(-.95, .95, 13)], [.010 + .010 * cos(a * 1.4) for a in np.linspace(-.95, .95, 13)], 8); put(v, f, skin, uv, crease=80)
    for e in (-1, 1):
        v, f, uv = ball((.027, .017, .016), (e * .046, .002, .128), 12); put(v, f, DARK, uv); v, f, uv = ball((.016, .010, .008), (e * .045, .000, .144), 10); put(v, f, eye, uv)
        p = [V(e * .112, .010, -.005), V(e * (.112 + ear * .45), .035, -.03), V(e * (.112 + ear), .070 + ear * .12, -.065)]; v, f, uv = tube([p[0], p[1], p[2]], [.034, .030, .002], 10, flat=(1.25, .32)); put(v, f, skin, uv, crease=80); v, f, uv = tube([p[0] + V(0, 0, .010), p[1] + V(0, 0, .010), p[1] * .4 + p[2] * .6 + V(0, 0, .005)], [.018, .017, .002], 8, flat=(1.2, .3)); put(v, f, dark, uv, crease=80)
    v, f, uv = tube([(0, .012, .140), (0, -.022, .150 + nose), (0, -.044, .146 + nose * .55)], [.012, .024, .016], 10); put(v, f, skin, uv, crease=80)
    v, f, uv = tube([(sin(a) * .080, -.092 + .016 * cos(a * 2.0), cos(a) * .132 + .014 + jaw * .10) for a in np.linspace(-.9, .9, 11)], .009, 7, flat=(1, .8)); put(v, f, DARK, uv)
    for i in range(7): a = -.72 + .24 * i; q = V(sin(a) * .080, -.092 + .016 * cos(a * 2), cos(a) * .138 + .014 + jaw * .10); v, f, uv = tube([q, q + V(0, -.018 if i % 2 else .016, .002)], [.0062, .0008], 5); put(v, f, BONE, uv)
    if tusk:
        for e in (-1, 1): q = V(e * .056, -.100, .118 + jaw * .10); v, f, uv = tube([q, q + V(e * .012, .022, .030), q + V(e * .018, tusk, .026)], [.013, .011, .001], 8); put(v, f, BONE, uv, crease=80)
    if hair is not None:
        for i in range(16): t = i / 15; a = .5 + t * 1.9; p = V(0, .135 * sin(a) + .004, .140 * cos(a)); d = nz(V(0, sin(a), cos(a))); v, f, uv = tube([p, p + d * .055 + V(0, .0, -.02), p + d * .06 + V(0, -.03, -.09), p + d * .03 + V(0, -.10, -.14)], [.012, .018, .014, .002], 6, flat=(.8, 1.2)); put(v, f, hair, uv)
    return s


def club():
    m = cast.Mesh(); v, f, uv = tube([(-.20, 0, 0), (.10, .004, 0), (.42, 0, 0), (.62, 0, 0), (.66, 0, 0)], [.018, .020, .042, .058, .02], 10); m.add(v, f, M('#4a3424', .8, 0, 'planks', tile=3), uv, crease=60)
    for i in range(9): a = i * 2.4; x = .36 + .03 * i; v, f, uv = tube([(x, .045 * cos(a), .045 * sin(a)), (x + .01, .10 * cos(a), .10 * sin(a))], [.012, .001], 6); m.add(v, f, M('#8a8a94', .4, 1, 'metal'), uv)
    return m


def goblin(out, name='goblin'):
    """고블린. 작은 몸, 큰 귀"""
    sk = M('#6d8a4a', .7, 0, 'leather', tile=3); s = uniform(tall=1.80, base='#5a4630', dark='#33271b', trim=None, hem=.60, gap=(.02, .14), chest='#4a3826', pants='#3d3226', shoes='#2a2018', sleeve='#6d8a4a', piping=False); s.skin(f'{out}/{name}.webp', size=512, tint=(.50, .66, .36), whole=False); beast_head(s, sk, 1.42, .17, .055); [s.limb('fore' + e, 'hand' + e, (.10, .98), .012, sk, nt=5, nth=14, far=.2, bone='fore' + e) for e in 'LR']; plate(s, 'L', .92, M('#6a5a46', .6, .6, 'metal', tile=2), LEB, 2); s.belt(BELT, LEB, .045, .012, BONE); cast.hold(s, cast.curved(.42, .050, .06, M('#8f9098', .4, 1, 'metal'), M('#c8c8d0', .3, 1, 'metal')), 'wpnR'); s.meta = dict(lining=[.25, .18, .12]); s.slim = 7000; s.save(f'{out}/{name}.json')


def axe(L=.95, k=1.0, glow=None):
    m = cast.Mesh(); w = M('#3a2a20', .7, 0, 'planks', tile=3); ir = M('#5c5e6a', .34, 1, 'metal', tile=1.6); v, f, uv = tube([(-.42, 0, 0), (L, 0, 0)], .020, 10); m.add(v, f, w, uv)
    for e in ((1, -1) if k > 1 else (1,)):
        P = [(0, .02), (-.05, .10), (-.17, .30), (-.04, .27), (.08, .30), (.20, .27), (.30, .14), (.12, .10), (.10, .02)]; n = len(P); t = np.array([(L - .20 + x * k, e * y * k, 0) for x, y in P]); c = t.mean(0); th = np.array([.026, .022, .003, .003, .003, .003, .003, .022, .026]) * k; v = np.vstack([t + V(0, 0, 1) * th[:, None], t - V(0, 0, 1) * th[:, None], [c + V(0, 0, .02 * k), c - V(0, 0, .02 * k)]]); f = [(2 * n, i, (i + 1) % n) for i in range(n)] + [(2 * n + 1, (i + 1) % n + n, i + n) for i in range(n)] + [q for i in range(n) for q in ((i, i + n, (i + 1) % n), ((i + 1) % n, i + n, (i + 1) % n + n))]; f = np.array(f); m.add(v, f if e > 0 else f[:, ::-1], ir, None, crease=24)
        if glow: v, f, uv = tube([(L - .20 + x * k, e * y * k, 0) for x, y in P[2:7]], .007, 6); m.add(v, f, glow, uv)
    v, f, uv = tube([(L - .32 * k, 0, 0), (L + .06, 0, 0)], .034 * min(k, 1.3), 10); m.add(v, f, LEB, uv); return m


def orc(out, name='orc', boss=False):
    """오크 전사 / 대족장 카르갈간"""
    col = '#5c7048' if not boss else '#7a4a3a'; sk = M(col, .66, 0, 'leather', tile=2); s = uniform(tall=1.84, base=col, dark=col, trim=None, hem=.92, gap=(.02, .1), chest=col, pants='#33281e', shoes='#241a14', sleeve=col, piping=False); s.skin(f'{out}/{name}.webp', size=512, tint=(.42, .52, .32) if not boss else (.55, .36, .28)); beast_head(s, sk, 1.06, .10, .02, .070 if not boss else .11, M('#ff4a1a' if not boss else '#ffb02a', .4, 0, glow=1.0), .016, .28, M('#1a1412', .8, 0, 'hair', tile=4))
    for e in 'LR': s.limb('arm' + e, 'fore' + e, (.05, 1.05), .042, sk, nt=7, nth=16, far=.3); s.limb('fore' + e, 'hand' + e, (-.05, .92), lambda t, h: .038 - .014 * t, sk, nt=7, nth=16, far=.3, bone='fore' + e)
    s.cuirass(sk, sk, .030, (1.10, 1.50), True, .045); hide = M('#4a3626', .95, 0, 'hair', tile=3); ir = M('#4c4c58', .4, 1, 'metal', tile=1.6); g = M('#a8743a', .4, 1, 'metal', tile=3); s.belt(BELT, LEB, .085, .030, g); s.skirt(hide, (1.04, .60), (.205, .185), .12, (0, 360), 7, 34, .012, 8); plate(s, 'L', 1.7, ir, g, 4); boss and plate(s, 'R', 1.7, ir, g, 4); bracer(s, ir, g, a=.40); greaves(s, LEB, ir, .50); s.strap((.12, 1.46, .05), (-.17, 1.08, .06), LEB, .050, .040); s.strap((-.17, 1.08, -.05), (.12, 1.46, -.06), LEB, .050, .036, back=True)
    n = s.J('neck')
    for i in range(9): a = -1.2 + .3 * i; p = V(sin(a) * .150, n[1] - .110 - .05 * cos(a), n[2] + .02 + cos(a) * .165); v, f, uv = tube([p, p + V(0, -.05, .012)], [.012, .002], 6); s.put(v, f, BONE, uv, 'chest')
    if boss:
        s.cape(M('#2a1c14', .95, 0, 'hair', tile=2), 1.54, .22, .24, .50, z0=-.17); c = center(s)
        for e in (-1, 1): p = [(e * .10, .09, .02), (e * .22, .15, .03), (e * .30, .27, -.02), (e * .26, .42, -.10)]; v, f, uv = tube(p, [.040, .034, .022, .002], 11); s.put(np.asarray(v) * 1.1 + c, f, BONE, uv, 'head', crease=80)
        for i in range(5): a = -.7 + .35 * i; p = V(sin(a) * .13, .100, cos(a) * .14); v, f, uv = tube([p, p + V(sin(a) * .03, .10 - .02 * abs(i - 2), .01)], [.014, .001], 6); s.put(np.asarray(v) * 1.1 + c, f, BONE, uv, 'head')
        cast.hold(s, axe(1.35, 1.7, M('#ff7a2a', .4, 0, glow=.9)), 'wpnR')
    else: cast.hold(s, axe(.80, 1.0), 'wpnR')
    s.meta = dict(lining=[.2, .15, .1]); s.slim = 9000 if not boss else 13000; s.save(f'{out}/{name}.json')


CAST = dict(jin0=jin0, jin=jin, juhee=juhee, song=song, igris=igris, goblin=goblin, orc=orc, karg=lambda o: orc(o, 'karg', True))
if __name__ == '__main__': [CAST[n](sys.argv[1]) for n in sys.argv[2:] or CAST]
