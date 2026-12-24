"""「고스트 레기온」 인물. python people.py 출력폴더 이름...  (../../game3d/art 의 도구를 쓴다)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game3d/art'))
import numpy as np, anime, cast, forge
from PIL import Image
from numpy import sin, cos, pi, radians
from anime import Person, strands
from forge import M, tube, box, ball, lathe, move, grid, rgb, loft
from rig import B, NB, nz, V, axis, frame, ry, rx, rz
from people2 import coat, longhair, lines, plate, greaves, bracer, hairline, stubble, both, AGE, STEEL, LEB, BELT, sm
from troops import uniform, breast, center, DARK
BLK = M('#141418', .6, 0, 'leather', tile=2.5); GUN = M('#3a3d46', .32, 1, 'metal', tile=1.6); BONE = M('#ddd2ba', .5, 0, 'rock', tile=4); IRON = M('#2c2e36', .34, 1, 'metal', tile=1.6); RUST = M('#6a4636', .55, .7, 'metal', tile=1.6); PALE = M('#d8f0ff', .3, 0, glow=1.0); BLOOD = '#8e1420'


def pants(s, a, b=None, y=.5, shoes='#1a1a20'):
    p = s.paint('bottoms', 768, 768); p.fill(a); b and p.fill(b, p.y < y); p.f = np.clip(p.f, .5, 1.7); h = s.paint('shoes', 256, 256); h.fill(shoes); h.f = np.clip(h.f, .45, 1.8); return p


def dirt(c, k=.3, seed=3):
    """때와 핏자국, 해진 자리"""
    n = np.sin(c.y * 41 + c.x * 23 + seed) * np.sin(c.x * 57 - c.y * 19) + .6 * np.sin(c.y * 97 + c.x * 71); c.c *= (1 - k * (n > .55))[..., None]; return c


def dowun0(out):
    """차도운, E급. 여기저기 기운 국방색 점퍼, 뺨의 반창고, 갈라진 손"""
    s = Person('c', 1.74); c = coat(s, '#5c5f48', '#43452f', None, '#2b2d28', hem=.88, gap=(.0, .010), tails=False, piping=False, chest='#5c5f48', collar='#43452f', cuff='#43452f'); c.fill('#9a9c86', c.M & (c.ax < .0032) & (c.z > 0) & (c.y > .9)); c.fill('#7a6a4c', c.M & (np.hypot(c.x - .10, c.y - 1.12) < .040) & (c.z > 0)); c.fill('#6e7460', c.M & (np.abs(c.x + .40) < .045) & (c.z > -.05)); dirt(c, .28); s.skirt_weights(BELT - .06, .70); p = pants(s, '#2c2d30', '#242528', .3, '#3a332b'); dirt(p, .25, 7)
    s.hairtex = strands('#2c2018', '#4e3a2a', '#8a6c50'); s.skin(f'{out}/dowun0.webp', face=hairline('#33261c'), iris=['#1c120c', '#4a3020', '#8a6440', '#e4d4bc'], brow=['#33261c', '#4e3c2e'], lash=['#1e1612', '#30261e', '#4a3c30'], angry=.0); s.belt(BELT - .03, LEB, .032, .008, GUN); s.strap((.10, 1.40, .03), (-.15, .99, .03), M('#4a4636', .9, 0, 'cloth', tile=4), .034, .012); s.strap((-.15, .99, -.03), (.10, 1.40, -.05), M('#4a4636', .9, 0, 'cloth', tile=4), .034, .012, back=True)
    v, f = box((.30, .38, .17), (0, 1.20, -.20), .045); s.put(v, f, M('#4c4e3c', .9, 0, 'cloth', tile=3), None, 'chest', crease=30); v, f, u = tube([(-.17, 1.42, -.20), (.17, 1.42, -.20)], .055, 10); s.put(v, f, M('#6a5a44', .95, 0, 'cloth', tile=3), u, 'chest'); s.meta = dict(lining=[.18, .18, .15]); s.save(f'{out}/dowun0.json')


def dowun(out):
    """각성한 차도운. 재처럼 센 머리, 붉은 눈. 짧은 검은 전투복, 왼 어깨의 뼈 갑주, 왼 허리에서만 길게 흐르는 핏빛 천, 글씨를 새긴 왼팔 붕대"""
    s = Person('c', 1.82); c = coat(s, '#1c1d22', '#101114', None, None, hem=.90, gap=(.0, .02), tails=False, piping=False, chest='#26272e', collar='#101114', cuff='#101114'); y, ax, x = c.y, c.ax, c.x; B0 = c.M & (ax < .175)
    d = x * .82 + (y - 1.18) * .57; c.fill('#2e3038', B0 & (c.z > 0) & (d > .02) & (d < .10)); c.fill(BLOOD, B0 & (c.z > 0) & (np.abs(d - .018) < .0048)); c.fill('#0c0c0f', B0 & (np.abs(y - 1.02) < .010)); c.fill('#0c0c0f', B0 & (np.abs(y - 1.10) < .008)); c.c *= 1 + .06 * np.sin(y * 220)[..., None] * (ax > .2)[..., None]
    L_ = c.M & (x > .44); c.fill('#c8c0ae', L_); c.c[L_] *= (1 - .30 * (np.sin(x[L_] * 150 + y[L_] * 60) > .72))[..., None]; c.fill('#ff5a4a', L_ & (np.sin(x * 83 + 1.3 * np.sin(y * 140)) * np.sin(y * 190 + x * 40) > .80))          # 왼팔: 붉은 글씨가 비치는 붕대
    s.skirt_weights(BELT - .04, .74); p = pants(s, '#15161a', '#0e0f12', .50, '#0c0c0f'); p.fill('#24262c', (np.abs(p.y - .72) < .012) | (np.abs(p.y - .64) < .012))
    s.hairtex = strands('#6e6c74', '#c4c2c8', '#ffffff'); s.skin(f'{out}/dowun.webp', face=hairline('#8a888e'), iris=['#2a0206', '#a80c18', '#ff4a3a', '#ffe0d0'], brow=['#6a686e', '#9a989e'], lash=['#1a1618', '#322c30', '#58505a'], angry=.62)
    n = s.J('neck'); nt, nh = 6, 34; v, uv = [], []                                                    # 왼쪽이 더 높이 선 깃
    for i in range(nt):
        t = i / (nt - 1)
        for j in range(nh + 1): a = -2.35 + 4.7 * j / nh + pi; r = .084 + .022 * t; v.append((sin(a) * r * 1.10, n[1] - .040 + (.070 + .045 * max(0, sin(a)) + .02 * max(0, -cos(a))) * t - .05 * max(0, cos(a)) * (1 - t), n[2] + cos(a) * r - .004)); uv.append((a * .12, t * .12))
    v = np.array(v); F = grid(nt, nh + 1); q = len(v); s.put(np.vstack([v, v * V(.95, 1, .95) + V(0, 0, n[2] * .05)]), np.vstack([F, F[:, ::-1] + q]), BLK, np.vstack([uv, uv]), w=np.tile(s.mix([('chest', .75), ('neck', .25)], 1), (2 * q, 1)), crease=70)
    plate(s, 'L', 1.12, BONE, IRON, 4)
    for i in range(3): a = s.J('armL') + V(.030 + .030 * i, .105 - .022 * i, -.012 * i); v, f, u = tube([a, a + V(.030, .052, -.010), a + V(.030, .100 - .016 * i, -.042)], [.016, .011, .001], 7); s.put(v, f, BONE, u, w=s.mix([('armL', .55), ('clavL', .45)], len(v)), crease=60)
    s.skirt(M(BLOOD, .88, 0, 'plain', tile=2), (BELT + .02, .30), (.176, .150), .11, (38, 146), 12, 26, .014, 9, hem=lambda h: -.10 * abs(sin(radians(h * 3.1)))); bracer(s, BLK, GUN, a=.46); greaves(s, BLK, IRON, .46); s.belt(BELT, BLK, .046, .012, GUN); s.belt(BELT - .045, BLK, .024, .020, None); s.strap((-.11, 1.44, .03), (.15, 1.06, .03), BLK, .026, .012); s.strap((.15, 1.06, -.03), (-.11, 1.44, -.05), BLK, .026, .012, back=True); s.meta = dict(lining=[.50, .06, .08]); s.save(f'{out}/dowun.json')


def recolor(s, tops, dark, accent, bottoms):
    """'a' 몸의 원래 옷에 새 색을 입힌다"""
    im = np.asarray(s.P_['tops'][0]['im'], float) / 255; l = im[..., :3] @ [.3, .59, .11]; blue = (im[..., 2] > im[..., 0] + .05); dk = l < .30; o = im.copy(); o[..., :3] = rgb(tops) * (l / .93)[..., None] ** 1.2; o[dk, :3] = rgb(dark) * (l[dk] / .12)[:, None].clip(.5, 2); o[blue, :3] = rgb(accent) * (l[blue] / .33)[:, None].clip(.6, 1.7); s.edit['tops'] = Image.fromarray((o.clip(0, 1) * 255).astype(np.uint8), 'RGBA')
    im = np.asarray(s.P_['bottoms'][0]['im'], float) / 255; l = im[..., :3] @ [.3, .59, .11]; o = im.copy(); o[..., :3] = rgb(bottoms) * (l / .20)[..., None].clip(.5, 1.9); s.edit['bottoms'] = Image.fromarray((o.clip(0, 1) * 255).astype(np.uint8), 'RGBA'); s.neckkeep = True; return s


def yuna(out):
    """서유나, 치유사. 남색 겉옷에 흰 완장, 한쪽 허리의 약통 띠"""
    s = Person('a', 1.63); s.hairtex = strands('#1a1216', '#3c2a30', '#8a6a70'); recolor(s, '#3c4660', '#1c2030', '#d8d8e0', '#20242e'); s.skin(f'{out}/yuna.webp', iris=['#1a1a2c', '#44507c', '#98a8d8', '#eef2ff'], brow=['#241a1e', '#46343a'], face=hairline('#241a1e'), size=1536, whole=True); a, b = s.J('armR'), s.J('foreR'); d = nz(b - a); s.limb('armR', 'foreR', (.42, .66), .040, M('#eceae4', .8, 0, 'cloth', tile=4), nt=3, nth=18, far=.3)
    [s.pouch(.13 * cos(q), .93, .10 * sin(q) + .02, LEB, size=(.040, .070, .036), yaw=90 - np.degrees(q)) for q in (.1, .7, 1.3)]; s.meta = dict(lining=[.18, .20, .28]); s.save(f'{out}/yuna.json')


def mata(out):
    """마태식, 공격대장. 뒤로 넘긴 머리, 금테 두른 흰 갑옷과 털 깃 망토. 비싼 것만 걸쳤다"""
    g = M('#c89a3e', .28, 1, 'metal', tile=3); w_ = M('#d4d2cc', .28, .7, 'metal', tile=1.6); s = Person('c', 1.86); coat(s, '#2a2830', '#18171c', '#c89a3e', None, hem=.62, gap=(.01, .10), tails=False, chest='#34323a', collar='#18171c', cuff='#18171c'); s.skirt_weights(BELT - .02, .6); pants(s, '#1e1d22', '#18171c', .5, '#141216'); s.hairtex = strands('#3a2410', '#7a5426', '#d8a860')
    s.skin(f'{out}/mata.webp', iris=['#181008', '#5a4418', '#b0904a', '#f0e4c0'], brow=['#3a2a14', '#6a5028'], face=hairline('#4a3418', both(AGE, stubble('#4a3a26', .8))), angry=.55, size=1536); breast(s, w_, g, .014); [plate(s, e, 1.15, w_, g, 4) for e in 'LR']; bracer(s, w_, g); greaves(s, w_, g, .52); s.belt(BELT, LEB, .05, .014, g); s.cape(M('#4a1016', .85, 0, 'plain', tile=2), 1.50, .34, .20, .46, z0=-.15, trim='#c89a3e'); n = s.J('neck')
    for i in range(26): a = 2 * pi * i / 26; p = V(sin(a) * .150, n[1] - .070 + .020 * -cos(a), n[2] + cos(a) * .118 - .01); d = nz(V(sin(a), .25, cos(a))); v, f, u = tube([p, p + d * .045, p + d * .07 + V(0, -.035, 0)], [.030, .026, .003], 6); s.put(v, f, M('#5a4c42', .95, 0, 'hair', tile=4), u, 'chest', crease=80)
    cast.hold(s, cast.sword(1.05, .056, .20, .26, STEEL, g, LEB, M('#ff7a3a', .5, 0, glow=.6)), 'wpnR'); s.meta = dict(lining=[.35, .06, .08]); s.save(f'{out}/mata.json')


def cleaver(L=.52, w=.075, mat=RUST):
    m = cast.Mesh(); v, f, u = tube([(-.13, 0, 0), (.08, 0, 0)], .016, 8); m.add(v, f, M('#4a3a30', .9, 0, 'cloth', tile=5), u); P = []; n = 13
    for i in range(n): t = i / (n - 1); x = .07 + L * t; k = w * (.75 + .45 * t) * (1 if t < .94 else .7); j = .010 * (i % 3 == 1); P.append([(x, .018, .005), (x, -k + j, .0006), (x, -k + j, -.0006), (x, .018, -.005)])
    v, f = loft(P); m.add(v, f, mat, None, crease=20); return m


def ghoul(out):
    """구울. 핏기 없는 살, 귀까지 찢어진 입, 길게 자란 손톱. 죽은 사람의 옷을 걸치고 있다"""
    col = '#7c8078'; sk = M(col, .55, 0, 'leather', tile=2.5); s = uniform(tall=1.80, base='#3c3834', dark=col, trim=None, hem=.80, gap=(.03, .16), chest=col, pants='#2e2c2c', shoes='#4a4640', sleeve=col, piping=False); c = s.coat; c.A[c.M & (c.ax < .17) & (c.y < 1.02) & (np.sin(c.x * 60) + np.sin(c.y * 37 + c.x * 21) > .7)] = 0; dirt(c, .4); r = c.M & (c.ax < .13) & (c.z > 0) & (c.y > 1.06) & (c.y < 1.34); c.c[r] *= (.62 + .5 * (np.abs(np.sin(c.y[r] * 72 + c.ax[r] * 9)) > .35))[..., None]; s.skin(f'{out}/ghoul.webp', size=512, tint=(.60, .62, .58), whole=False)
    o = center(s); put = lambda v, f, m, u=None, **q: s.put(np.asarray(v) * 1.06 + o, f, m, u, 'head', **q); v, f, u = lathe([(.040, -.24), (.050, -.19), (.076, -.150), (.092, -.100), (.104, -.04), (.116, .02), (.116, .07), (.096, .115), (.056, .142), (.001, .150)], 28, lambda h, y: (.92 + .04 * abs(sin(h * 3)) * (y > .02), 1.10 + (.12 if y < -.05 else 0) * max(0, cos(h)) ** 2)); put(v, f, sk, u, crease=80)
    for e in (-1, 1): v, f, u = ball((.032, .024, .020), (e * .044, .006, .100), 12); put(v, f, DARK, u); v, f, u = ball((.0105, .0105, .008), (e * .043, .004, .121), 10); put(v, f, M('#ffe8d8', .3, 0, glow=1.0), u); v, f, u = tube([(e * .020, .034, .124), (e * .050, .040, .114), (e * .082, .018, .088)], [.009, .012, .004], 7); put(v, f, sk, u, crease=80); v, f, u = tube([(e * .104, .02, -.01), (e * .128, .035, -.03), (e * .140, .062, -.05)], [.020, .016, .002], 7, flat=(1.2, .4)); put(v, f, sk, u)
    v, f, u = tube([(sin(a) * .088, -.082 + .040 * (1 - cos(a * 1.25)), cos(a) * .118 + .012) for a in np.linspace(-1.35, 1.35, 17)], [.017 * (1 - .55 * abs(a) / 1.35) for a in np.linspace(-1.35, 1.35, 17)], 8, flat=(1, .6)); put(v, f, M('#2a0a0c', .4), u)
    for i in range(13): a = -1.08 + .18 * i; q = V(sin(a) * .090, -.082 + .040 * (1 - cos(a * 1.25)), cos(a) * .124 + .012); [put(*(lambda g: (g[0], g[1]))(tube([q + V(0, y0, 0), q + V(0, y1, .004)], [.0052, .0006], 5)), BONE) for y0, y1 in ((.014, -.014), (-.014, .012))]
    for e, g in (('L', 1), ('R', -1)):
        h = s.J('hand' + e); d = nz(h - s.J('fore' + e))
        for i in range(4): p = h + d * .078 + V(0, .008, .026 * (i - 1.5)); v, f, u = tube([p, p + d * .055 + V(0, .006, 0), p + d * .110 - V(0, .020, 0)], [.010, .008, .0008], 6); s.put(v, f, M('#1c1816', .4), u, 'hand' + e)
    cast.hold(s, cleaver(.50, .070), 'wpnR'); s.meta = dict(lining=[.18, .15, .14]); s.slim = 7000; s.save(f'{out}/ghoul.json')


def skullhead(s, k=1.0, eye=PALE, mat=BONE):
    o = center(s); put = lambda v, f, m, u=None, **q: s.put(np.asarray(v) * k + o, f, m, u, 'head', **q); v, f, u = lathe([(.030, -.075), (.070, -.070), (.092, -.040), (.108, .010), (.114, .055), (.104, .100), (.070, .134), (.001, .146)], 26, lambda h, y: (.92, 1.12)); put(v, f, mat, u, crease=70); v, f, u = lathe([(.020, -.165), (.026, -.12), (.030, -.05)], 12); put(v, f, mat, u)
    v, f = loft([[(sin(a) * r, y, cos(a) * r * 1.10 + z) for a in np.linspace(-1.5, 1.5, 15)] for r, y, z in ((.070, -.070, .018), (.066, -.105, .024), (.050, -.140, .036), (.030, -.150, .040))], False, (False, False)); put(np.vstack([v, v * V(.93, 1, .93)]), np.vstack([f, f[:, ::-1] + len(v)]), mat, None, crease=60)
    for e in (-1, 1): v, f, u = ball((.029, .026, .024), (e * .042, .012, .100), 12); put(v, f, DARK, u); v, f, u = ball((.0095, .0095, .008), (e * .042, .010, .122), 10); put(v, f, eye, u); v, f, u = tube([(e * .020, .046, .116), (e * .052, .046, .104), (e * .080, .016, .074)], [.008, .011, .008], 7); put(v, f, mat, u, crease=80)
    v, f, u = tube([(0, -.012, .120), (0, -.036, .116)], [.006, .014], 6); put(v, f, DARK, u)
    for i in range(9): a = -.64 + .16 * i; [put(*tube([V(sin(a) * .066, y0, cos(a) * .092 + .018), V(sin(a) * .064, y1, cos(a) * .092 + .020)], [.0068, .0058], 6)[:2], mat) for y0, y1 in ((-.062, -.082), (-.086, -.104))]
    return s


def boneman(out):
    """납골당의 해골 병사. 삭은 쇠사슬 옷과 녹슨 가슴판, 이가 빠진 긴 칼"""
    s = uniform(tall=1.82, base='#2e2c30', dark='#1c1a1e', trim=None, hem=.70, gap=(.03, .12), chest='#242226', pants='#201e22', shoes='#2a2420', sleeve='#26242a', piping=False); dirt(s.coat, .45); s.skin(f'{out}/boneman.webp', size=512, tint=(.82, .76, .66)); breast(s, RUST, IRON, .012); plate(s, 'R', 1.05, RUST, IRON, 3); bracer(s, IRON, RUST); greaves(s, IRON, RUST, .50); s.belt(BELT, LEB, .05, .014, RUST); skullhead(s, 1.02)
    o = center(s); v, f, u = lathe([(.118, .034), (.126, .040), (.124, .086), (.096, .134), (.030, .160), (.001, .164)], 24, lambda h, y: (.95, 1.12)); s.put(v * 1.02 + o, f, RUST, u, 'head', crease=50); v, f, u = tube([(0, .060, .146), (0, .012, .150), (0, -.030, .140)], [.013, .010, .006], 6, flat=(1, .5)); s.put(v * 1.02 + o, f, RUST, u, 'head', crease=40)
    s.skirt(M('#26161a', .92, 0, 'plain', tile=2), (BELT - .01, .44), (.170, .145), .07, (-32, 32), 9, 12, .010, 9, hem=lambda h: -.08 * abs(sin(radians(h * 6)))); cast.hold(s, cast.sword(1.0, .050, .18, .22, M('#7a7470', .5, .8, 'metal', tile=2), RUST, LEB), 'wpnR'); s.meta = dict(lining=[.16, .10, .11]); s.slim = 9000; s.save(f'{out}/boneman.json')


def headless(out):
    """목 없는 기사 칼렌. 산만 한 검은 판갑, 목에서 타오르는 흰 불(js 가 그린다), 허리에 매단 제 투구, 사람 키만 한 대검"""
    dk = M('#1e2026', .26, 1, 'metal', tile=1.4); ed = M('#8e949e', .26, 1, 'metal', tile=2.4); s = uniform(tall=1.92, base='#16161a', dark='#0c0c0f', trim='#5a606c', hem=.30, gap=(.03, .20), chest='#121216', pants='#101014', shoes='#0c0c0e'); s.skin(f'{out}/headless.webp', size=1024); breast(s, dk, ed, .024); s.cuirass(dk, ed, .018, (1.02, 1.24), True, .016); [plate(s, e, 1.72, dk, ed, 5) for e in 'LR']; bracer(s, dk, ed, a=.38); greaves(s, dk, ed, .56); s.belt(BELT, BLK, .065, .022, ed); s.skirt(dk, (1.05, .70), (.190, .170), .10, (0, 360), 6, 32, .003, 12); n = s.J('neck')
    v, f, u = lathe([(.150, -.095), (.128, -.050), (.116, .010), (.128, .050), (.118, .052), (.104, .012), (.108, -.04)], 28); s.put(v + V(0, n[1], n[2] + .01), f, dk, u, 'chest', crease=40); v, f, u = lathe([(.100, .000), (.001, .004)], 20); s.put(v + V(0, n[1] + .008, n[2] + .01), f, PALE, u, 'chest')
    for e in (-1, 1):
        for i in range(4): a = s.J('arm' + ('L' if e > 0 else 'R')) + V(e * (.02 + .045 * i), .135 - .030 * i, -.02); v, f, u = tube([a, a + V(e * .035, .075, -.015), a + V(e * .035, .150 - .02 * i, -.06)], [.022, .015, .001], 7); s.put(v, f, dk, u, w=s.mix([('arm' + ('L' if e > 0 else 'R'), .5), ('clav' + ('L' if e > 0 else 'R'), .5)], len(v)), crease=60)
    h = V(.245, .845, .02); v, f, u = lathe([(.060, -.125), (.092, -.085), (.104, -.02), (.108, .04), (.092, .095), (.040, .128), (.001, .132)], 22, lambda q, y: (.92, 1.14 + .10 * max(0, cos(q)) ** 3)); T = rz(-22) @ rx(12); s.put(move(v, T, h), f, dk, u, 'hips', crease=50); v, f = box((.130, .012, .010), (0, .006, .122), .003); s.put(move(v, T, h), f, PALE, None, 'hips'); v, f, u = tube([(.18, .99, .0), (.23, .985, .02), h + V(0, .12, 0)], .008, 6); s.put(v, f, ed, u, 'hips')
    s.cape(M('#1a1216', .92, 0, 'plain', tile=2), 1.52, .10, .24, .56, z0=-.16); m = cast.sword(1.62, .098, .40, .40, M('#565a64', .24, 1, 'metal', tile=1.6), dk, BLK, PALE); v, f, u = tube([(.34 + 1.10 * t, 0, 0) for t in np.linspace(0, 1, 9)], .0085, 5, flat=(1, 1.4)); m.add(v, f, PALE, u); cast.hold(s, m, 'wpnR'); s.meta = dict(lining=[.10, .08, .10]); s.slim = 15000; s.save(f'{out}/headless.json')


def bangmangi(L=.95, k=1.0, wood=True, glow=None):
    """도깨비방망이"""
    m = cast.Mesh(); mt = M('#4a3022', .8, 0, 'planks', tile=2) if wood else IRON; P = [(-.34, .020), (-.30, .030), (-.26, .020), (.05, .022), (.30, .040 * k), (L * .72, .078 * k), (L * .95, .090 * k), (L, .070 * k), (L + .02, .001)]; v, f, u = tube([(x, 0, 0) for x, _ in P], [r for _, r in P], 14); m.add(v, f, mt, u, crease=50); v, f, u = tube([(-.24, 0, 0), (.04, 0, 0)], .026, 9); m.add(v, f, M('#7a1a20', .9, 0, 'cloth', tile=6), u)
    for r in range(4):
        for i in range(6): x = L * (.42 + .16 * r); a = 2 * pi * (i + r * .5) / 6; R_ = np.interp(x, [p[0] for p in P], [p[1] for p in P]); v, f, u = tube([(x, R_ * .8 * cos(a), R_ * .8 * sin(a)), (x + .008, (R_ + .055 * k) * cos(a), (R_ + .055 * k) * sin(a))], [.018 * k, .001], 7); m.add(v, f, glow if glow and r > 1 else GUN, u, crease=40)
    for x in (.30, L * .92): v, f, u = lathe([(np.interp(x, [p[0] for p in P], [p[1] for p in P]) + .006, -.018), (np.interp(x, [p[0] for p in P], [p[1] for p in P]) + .010, 0), (np.interp(x, [p[0] for p in P], [p[1] for p in P]) + .006, .018)], 18); m.add(move(v, rz(90), (x, 0, 0)), f, GUN, u)
    return m


def dokk(out, name='dokk', boss=False, extra=None, col=None, tint=None):
    """도깨비 졸개 / 도깨비 왕 적귀"""
    col = col or ('#4a6470' if not boss else '#8a2a22'); sk = M(col, .55, 0, 'leather', tile=2); s = uniform(tall=1.84, base=col, dark=col, trim=None, hem=.92, gap=(.02, .1), chest=col, pants='#2a2420', shoes='#1e1a18', sleeve=col, piping=False); s.skin(f'{out}/{name}.webp', size=512, tint=tint or ((.44, .56, .62) if not boss else (.66, .26, .22))); o = center(s); K = 1.12; put = lambda v, f, m, u=None, **q: s.put(np.asarray(v) * K + o, f, m, u, 'head', **q); hr = M('#17131a' if not boss else '#e4dcd0', .85, 0, 'hair', tile=4); eye = M('#ffd23a' if not boss else '#fff2b0', .3, 0, glow=1.0)
    v, f, u = lathe([(.074, -.205), (.092, -.170), (.118, -.130), (.128, -.080), (.126, -.03), (.124, .02), (.114, .065), (.092, .105), (.050, .128), (.001, .134)], 28, lambda h, y: (.98, 1.06 + .10 * max(0, cos(h)) ** 2 * (y < -.04))); put(v, f, sk, u, crease=80)
    for e in (-1, 1):
        v, f, u = ball((.026, .015, .014), (e * .046, .004, .122), 12); put(v, f, DARK, u); v, f, u = ball((.015, .009, .007), (e * .045, .002, .136), 10); put(v, f, eye, u); v, f, u = tube([(e * .010, .022, .138), (e * .046, .036, .128), (e * .088, .052, .090)], [.012, .018, .004], 8); put(v, f, hr, u, crease=80); q = V(e * .050, -.098, .126); v, f, u = tube([q, q + V(e * .010, .030, .018), q + V(e * .014, .075 if boss else .045, .010)], [.013, .010, .001], 8); put(v, f, BONE, u, crease=80); v, f, u = tube([(e * .116, .0, -.01), (e * .150, .02, -.03), (e * .172, .055, -.05)], [.026, .020, .002], 8, flat=(1.2, .4)); put(v, f, sk, u, crease=80)
    v, f, u = tube([(0, .010, .134), (0, -.026, .158), (0, -.044, .150)], [.013, .028, .020], 10); put(v, f, sk, u, crease=80); v, f, u = tube([(sin(a) * .066, -.096 - .010 * cos(a * 2), cos(a) * .116 + .016) for a in np.linspace(-.95, .95, 11)], .010, 7); put(v, f, DARK, u)
    hp = [(0, .100, .085), (0, .175, .115), (0, .27 if not boss else .32, .110), (0, .34 if not boss else .46, .060)]; v, f, u = tube(hp, [.034, .028, .017, .001] if not boss else [.050, .042, .026, .001], 12); put(v, f, BONE if not boss else M('#2a2024', .4, 0, 'rock', tile=3), u, crease=70)          # 이마 한가운데 외뿔
    r = np.random.RandomState(5)
    for i in range(46): a = pi + r.uniform(-1.9, 1.9); b = r.uniform(.15, 1.35); p = V(sin(a) * cos(b) * .118, .02 + sin(b) * .112, cos(a) * cos(b) * .122); d = nz(p * V(1, .7, 1) + V(0, .02, -.03)); L_ = r.uniform(.10, .20) * (1.5 if boss else 1); v, f, u = tube([p, p + d * L_ * .5, p + d * L_ * .8 + V(0, -.05, -.02), p + d * L_ + V(0, -.12 if boss else -.05, -.03)], [.018, .016, .009, .001], 5); put(v, f, hr, u)
    if boss:
        for i in range(17): a = -1.2 + .15 * i; p = V(sin(a) * .100, -.150, cos(a) * .105 + .01); L_ = .16 + .10 * cos(a * 1.4); v, f, u = tube([p, p + V(sin(a) * .02, -L_ * .5, .025), p + V(sin(a) * .01, -L_, .01)], [.020, .017, .001], 6); put(v, f, hr, u)
    for e in 'LR': s.limb('arm' + e, 'fore' + e, (.05, 1.05), .046, sk, nt=7, nth=16, far=.3); s.limb('fore' + e, 'hand' + e, (-.05, .94), lambda t, h: .040 - .012 * t, sk, nt=7, nth=16, far=.3, bone='fore' + e)
    s.cuirass(sk, sk, .034, (1.08, 1.50), True, .040); rope = M('#b09a68', .9, 0, 'cloth', tile=5); tig = M('#ffffff', .95, 0, 'hair', tile=2); stripe = lambda v: np.where((np.sin(v[:, 1] * 46 + 2.4 * np.sin(np.arctan2(v[:, 0], v[:, 2]) * 3)) > .35)[:, None], rgb('#1c1410'), rgb('#c07a2c' if boss else '#6a5a4a'))
    s.skirt(tig, (1.05, .56 if boss else .66), (.205, .185), .09, (0, 360), 8, 40, .012, 9, hem=lambda h: -.07 * abs(sin(radians(h * 2.5))), col=stripe)
    for q in (0, .035): v, f, u = tube([(sin(a) * .212, BELT + .02 - q, cos(a) * .188) for a in np.linspace(0, 2 * pi, 33)], .019, 7, False); s.put(v, f, rope, u, 'hips')
    bracer(s, IRON if boss else LEB, GUN, a=.42); greaves(s, IRON if boss else LEB, GUN, .48)
    if boss:
        n = s.J('neck'); [plate(s, e, 1.6, IRON, GUN, 4) for e in 'LR']
        for i in range(11): a = -1.3 + .26 * i; p = V(sin(a) * .185, n[1] - .125 - .075 * cos(a), n[2] + .03 + cos(a) * .185); v, f, u = ball((.030, .030, .030), tuple(p), 10); s.put(v, f, BONE if i % 2 else M('#1a1418', .4), u, 'chest')
        s.cape(M('#201a1c', .95, 0, 'hair', tile=2), 1.54, .20, .24, .54, z0=-.17); cast.hold(s, bangmangi(1.30, 1.75, False, M('#ff6a2a', .4, 0, glow=1.0)), 'wpnR')
    elif extra: extra(s, put)
    else: cast.hold(s, bangmangi(.82, .95), 'wpnR')
    s.meta = dict(lining=[.2, .12, .10]); s.slim = 9000 if not (boss or extra) else 16000; s.save(f'{out}/{name}.json')


def lost(out):
    """버려진 짐꾼. 창백한 얼굴, 눈은 비어 있고, 제 키만 한 짐을 아직도 지고 있다. 손에는 부러진 등산 지팡이"""
    s = Person('c', 1.76); c = coat(s, '#4c4a40', '#34332c', None, '#2a2924', hem=.84, gap=(.0, .04), tails=False, piping=False, chest='#565244', collar='#34332c', cuff='#34332c'); dirt(c, .45, 11); s.skirt_weights(BELT - .06, .70); p = pants(s, '#33322e', '#2a2926', .3, '#262320'); dirt(p, .35, 5); s.hairtex = strands('#3a3a3c', '#6a6a6e', '#a0a0a6'); s.skin(f'{out}/lost.webp', face=hairline('#4a4a4e'), iris=['#c8d4d8', '#dce6ea', '#eef4f6', '#ffffff'], brow=['#4a4a4e', '#66666a'], lash=['#2a2a2c', '#3a3a3e', '#55555a'], angry=.1, tint=(.80, .88, .90), size=1024)
    s.strap((.10, 1.42, .03), (.12, 1.02, .05), LEB, .040, .014); s.strap((-.10, 1.42, .03), (-.12, 1.02, .05), LEB, .040, .014); s.belt(BELT, LEB, .04, .010, GUN); cl = [M(x, .92, 0, 'cloth', tile=3) for x in ('#4c4e3c', '#5a4632', '#3a4250')]
    for k, (y0, w, h, d) in enumerate(((1.14, .36, .44, .22), (1.52, .40, .26, .26), (1.78, .32, .20, .24))): v, f = box((w, h, d), (0, y0, -.26 - .02 * k), .05); s.put(move(v, rz((-1) ** k * 3 * k), (0, 0, 0)), f, cl[k], None, 'chest', crease=30)
    for y in (1.36, 1.68): v, f, u = tube([(-.19, y, -.14), (0, y + .02, -.12), (.19, y, -.14)], .012, 5); s.put(v, f, M('#b09a68', .9, 0, 'cloth', tile=5), u, 'chest')
    v, f, u = tube([(-.26, 1.94, -.30), (.26, 1.94, -.30)], .075, 10); s.put(v, f, M('#6a5a42', .95, 0, 'cloth', tile=3), u, 'chest'); m = cast.Mesh(); v, f, u = tube([(-.20, 0, 0), (.50, .01, 0), (.74, 0, 0)], [.014, .015, .004], 7); m.add(v, f, M('#5a4632', .8, 0, 'planks', tile=3), u); v, f, u = tube([(.60, 0, 0), (.86, 0, 0)], [.012, .001], 6); m.add(v, f, GUN, u); cast.hold(s, m, 'wpnR'); s.meta = dict(lining=[.18, .18, .15]); s.slim = 9000; s.save(f'{out}/lost.json')


def burden(out):
    """서른일곱의 짐. 버려진 짐꾼들의 원한이 한 몸으로 뭉친 것. 등에 짐의 산을 지고, 얼굴 대신 등불 하나가 걸려 있다"""
    col = '#6a7270'; sk = M(col, .7, 0, 'leather', tile=2); s = uniform(tall=1.88, base='#3a382f', dark='#2a2822', trim=None, hem=.60, gap=(.03, .12), chest='#46433a', pants='#2c2a26', shoes='#1e1c1a', sleeve='#3a382f', piping=False); dirt(s.coat, .5, 2); s.skin(f'{out}/burden.webp', size=512, tint=(.66, .74, .74)); rope = M('#b09a68', .9, 0, 'cloth', tile=5); cl = [M(x, .92, 0, 'cloth', tile=2.4) for x in ('#4c4e3c', '#5a4632', '#3a4250', '#6a5a44', '#4a3438', '#3c4a40')]; r = np.random.RandomState(3); o = center(s)
    for e in 'LR': s.limb('arm' + e, 'fore' + e, (.05, 1.05), .070, cl[1], nt=7, nth=16, far=.3); s.limb('fore' + e, 'hand' + e, (-.05, .96), lambda t, h: .062 - .008 * t, M('#8a8474', .9, 0, 'cloth', tile=5), nt=9, nth=16, far=.3, bone='fore' + e); s.limb('thigh' + e, 'shin' + e, (.1, .95), .050, cl[2], nt=6, nth=16, far=.3)
    s.cuirass(cl[0], None, .075, (1.02, 1.50), True, .090); n = s.J('neck')                              # 두건 속 어둠과 등불
    v, f, u = lathe([(.150, -.20), (.165, -.10), (.170, .02), (.150, .12), (.090, .19), (.001, .22)], 24, lambda h, y: (.94, 1.05 + .22 * max(0, -cos(h)) * (y > .05))); keep = ~((v[f][:, :, 2].mean(1) > .070) & (np.abs(v[f][:, :, 0].mean(1)) < .105) & (v[f][:, :, 1].mean(1) < .13)); s.put(v + o, f[keep], cl[4], u, 'head', crease=80); s.put(v * V(.94, .97, .94) + o, f[keep][:, ::-1], M('#0a0a0c', .95), u, 'head')
    v, f, u = ball((.044, .060, .044), (0, -.02, .060), 14); s.put(v + o, f, M('#cfe8ff', .2, 0, glow=1.0), u, 'head')
    for y in (.045, -.085): v, f, u = lathe([(.001, .010), (.040, .008), (.050, -.004), (.001, -.006)], 14); s.put(v + o + V(0, y, .060), f, GUN, u, 'head', crease=40)
    for i in range(4): a = pi / 2 * i + .78; v, f, u = tube([(sin(a) * .046, -.08, .06 + cos(a) * .046), (sin(a) * .046, .045, .06 + cos(a) * .046)], .004, 5); s.put(v + o, f, GUN, u, 'head')
    B_ = [(0, 1.20, -.36, .62, .62, .40), (-.24, 1.66, -.34, .46, .40, .40), (.25, 1.62, -.36, .44, .34, .42), (0, 2.02, -.36, .62, .36, .44), (-.18, 2.34, -.34, .38, .30, .36), (.20, 2.32, -.38, .36, .28, .34), (.02, 2.62, -.36, .40, .28, .32), (-.42, 1.30, -.30, .28, .44, .30), (.43, 1.26, -.30, .28, .40, .30), (.05, 2.86, -.34, .28, .22, .26)]
    for k, (x, y, z, w, h, d) in enumerate(B_): v, f = box((w, h, d), (0, 0, 0), .07); s.put(move(v, rz(r.uniform(-9, 9)) @ ry(r.uniform(-10, 10)), (x, y, z)), f, cl[k % 6], None, 'chest', crease=30)
    for k in range(7): y = 1.3 + .22 * k; w = .40 - .025 * k; v, f, u = tube([(-w, y, -.10), (-w * .5, y + .03, -.60), (w * .5, y - .02, -.60), (w, y, -.10)], .016, 6); s.put(v, f, rope, u, 'chest')
    for k in range(6): a, y = r.uniform(-1.2, 1.2), 1.5 + .22 * k; v, f, u = tube([(a * .3, y, -.55), (a * .3 + r.uniform(-.1, .1), y - .16, -.60)], .006, 4); s.put(v, f, rope, u, 'chest'); v, f, u = lathe([(.05, 0), (.06, .05), (.045, .10), (.001, .11)], 10); s.put(v + V(a * .3, y - .28, -.60), f, GUN, u, 'chest')
    s.belt(BELT, LEB, .09, .040, GUN); greaves(s, LEB, GUN, .48); m = cast.Mesh(); v, f, u = tube([(-.40, 0, 0), (1.05, 0, 0)], .030, 9); m.add(v, f, M('#5a4632', .8, 0, 'planks', tile=2), u)
    for i in range(3): v, f, u = tube([(1.00 + .10 * i, 0, 0), (1.22 + .06 * i, .26 - .10 * i, 0), (1.18 + .06 * i, .46 - .14 * i, 0), (1.00 + .06 * i, .52 - .16 * i, 0)], [.034, .028, .020, .002], 7); m.add(v, f, RUST, u, crease=50); v, f, u = tube([(1.00 + .10 * i, 0, 0), (1.22 + .06 * i, -.24 + .08 * i, 0), (1.14 + .06 * i, -.42 + .12 * i, 0)], [.034, .024, .002], 7); m.add(v, f, RUST, u, crease=50)
    cast.hold(s, m, 'wpnR'); s.meta = dict(lining=[.14, .13, .11]); s.slim = 14000; s.save(f'{out}/burden.json')


def agent(out):
    """천금 길드의 검은 양복. 표정 없는 흰 가면, 외날검"""
    s = uniform(tall=1.84, base='#17181d', dark='#0e0f12', trim=None, hem=.80, gap=(.02, .10), chest='#e8e6e0', pants='#15161a', shoes='#0a0a0c', tails=False, piping=False); c = s.coat; c.fill('#8e1420', c.M & (c.ax < .016) & (c.z > 0) & (c.y > 1.06) & (c.y < 1.44)); s.skin(f'{out}/agent.webp', size=512); o = center(s); put = lambda v, f, m, u=None, **k: s.put(np.asarray(v) + o, f, m, u, 'head', **k)
    v, f, u = lathe([(.044, -.175), (.070, -.145), (.094, -.095), (.108, -.040), (.112, .020), (.108, .070), (.090, .110), (.050, .132), (.001, .140)], 26, lambda h, y: (.92, 1.10)); put(v, f, M('#121216', .6, 0, 'cloth', tile=4), u, crease=80); v, f, u = lathe([(.030, -.140), (.074, -.110), (.100, -.050), (.110, .010), (.106, .060), (.080, .094)], 26, lambda h, y: (.90, 1.16)); k = v[f][:, :, 2].mean(1) > .045; put(v, f[k], M('#ece8e0', .22, 0, 'plain', tile=1), u, crease=80)
    for e in (-1, 1): v, f, u = tube([(e * .024, .010, .121), (e * .062, .016, .100)], [.007, .003], 6, flat=(1, .5)); put(v, f, DARK, u); v, f, u = tube([(e * .040, -.010, .119), (e * .044, -.070, .104)], [.0035, .001], 5); put(v, f, M('#8e1420', .5), u)
    s.belt(BELT, BLK, .034, .010, M('#c89a3e', .3, 1, 'metal')); m = cast.Mesh(); q = cast.curved(.80, .022, .05, M('#c8ccd4', .16, 1, 'metal', tile=2), M('#ffffff', .14, 1, 'metal')); cast.hold(s, q, 'wpnR'); s.meta = dict(lining=[.4, .05, .08]); s.slim = 8000; s.save(f'{out}/agent.json')


def gubaek(out):
    """구백진. 천금 길드의 값 매기는 사람. 피 튄 흰 양복에 가죽 앞치마, 백발을 빗어 넘겼고, 사람만 한 도축 칼을 끈다"""
    s = Person('c', 1.94); c = coat(s, '#d8d4ca', '#b8b2a6', None, None, hem=.66, gap=(.01, .08), tails=False, piping=False, chest='#22222a', collar='#b8b2a6', cuff='#b8b2a6'); n = np.sin(c.y * 63 + c.x * 31) * np.sin(c.x * 47 - c.y * 29); c.fill('#6a1018', c.M & (n > .78)); c.fill('#6a1018', c.M & (n > .5) & (np.abs(c.x) > .30)); s.skirt_weights(BELT - .02, .6); p = pants(s, '#cfcabf', '#b8b2a6', .4, '#2a1a14'); s.hairtex = strands('#1c0a0a', '#4a1814', '#a04a38'); s.skin(f'{out}/gubaek.webp', iris=['#1a1408', '#6a5418', '#d8b040', '#fff0c0'], brow=['#2a100e', '#4a1c18'], face=hairline('#2a100e', both(AGE, stubble('#8a8a90', 1.0))), angry=.5, tint=(.96, .90, .86), size=1536)
    ap = M('#3a2018', .55, 0, 'leather', tile=2); nt, nh = 12, 11; v, uv = [], []
    for i in range(nt):
        for j in range(nh): t = i / (nt - 1); a = -.80 + 1.60 * j / (nh - 1); y = 1.40 - 1.0 * t; w = .13 + .07 * min(1, t * 2.2) + .03 * t; v.append((sin(a) * w * 1.15, y, .092 + .075 * cos(a) + .055 * t)); uv.append((a * .2, y))
    v = np.array(v); F = grid(nt, nh); f0 = F[40]; F = F if np.cross(v[f0[1]] - v[f0[0]], v[f0[2]] - v[f0[0]])[2] > 0 else F[:, ::-1]; q = len(v); W = np.zeros((q, NB)); k = np.clip((1.02 - v[:, 1]) / .12, 0, 1); W[:, B['chest']] = 1 - k; W[:, B['hips']] = k * (1 - .5 * np.clip((.9 - v[:, 1]) / .4, 0, 1)); W[:, B['thighL']] = (k - W[:, B['hips']]) * (v[:, 0] > 0); W[:, B['thighR']] = (k - W[:, B['hips']]) * (v[:, 0] <= 0); s.put(np.vstack([v, v - V(0, 0, .008)]), np.vstack([F, F[:, ::-1] + q]), ap, np.vstack([uv, uv]), w=np.vstack([W, W]), crease=80)
    g = M('#c89a3e', .28, 1, 'metal', tile=3); s.belt(BELT, LEB, .06, .040, g); s.strap((.09, 1.44, .02), (.10, 1.30, .10), LEB, .030, .016); s.strap((-.09, 1.44, .02), (-.10, 1.30, .10), LEB, .030, .016); [plate(s, e, .9, LEB, g, 2) for e in 'R']; bracer(s, LEB, g, a=.42)
    m = cast.Mesh(); v, f, u = tube([(-.34, 0, 0), (.16, 0, 0)], .022, 9); m.add(v, f, M('#2a1a14', .8, 0, 'leather', tile=6), u); P = []; N = 15
    for i in range(N): t = i / (N - 1); x = .18 + 1.16 * t; w = .30 + .06 * sin(t * pi); P.append([(x, .05, .013), (x, -w * .5, .010), (x, -w, .0008), (x, -w, -.0008), (x, -w * .5, -.010), (x, .05, -.013)])
    v, f = loft(P); m.add(v, f, M('#6a6e78', .26, 1, 'metal', tile=1.2), None, crease=20); v, f, u = tube([(.20, -.300, 0), (.70, -.360, 0), (1.32, -.305, 0)], .008, 5); m.add(v, f, M('#ff3a2a', .3, 0, glow=.9), u); v, f, u = lathe([(.05, -.02), (.07, 0), (.05, .02)], 16); m.add(move(v, rx(90), (1.20, -.06, 0)), f, GUN, u); cast.hold(s, m, 'wpnR'); s.meta = dict(lining=[.4, .05, .08]); s.save(f'{out}/gubaek.json')


def bowm(L=.78, wood=None, glow=None):
    """활. 손잡이가 원점, 위아래가 x"""
    m = cast.Mesh(); w_ = wood or M('#4a4238', .6, 0, 'planks', tile=2); T = np.linspace(-1, 1, 27); P = [(L * t, .02 - .24 * abs(t) ** 1.7 + .10 * max(0, abs(t) - .82) / .18, 0) for t in T]; v, f, u = tube(P, [.017 * (1 - abs(t) ** 2.4) + .005 for t in T], 7, flat=(1, 1.3)); m.add(v, f, w_, u); v, f, u = tube([(-.07, .02, 0), (.07, .02, 0)], .022, 9); m.add(v, f, M('#2a2420', .8, 0, 'leather', tile=6), u); v, f, u = tube([P[0], (0, P[0][1] - .02, 0), P[-1]], .0022, 4); m.add(v, f, M('#d8e8d8', .3, 0, glow=.5), u)
    for e in (-1, 1):
        for i in range(3): t = e * (.35 + .20 * i); y = .02 - .24 * abs(t) ** 1.7; v, f, u = tube([(L * t, y + .012, 0), (L * t + e * .03, y + .07 - .012 * i, .01), (L * t + e * .07, y + .10 - .016 * i, 0)], [.008, .006, .0006], 5); m.add(v, f, glow or w_, u)
    return m


def ears(s, tint, L=.17):
    e = (s.eyes['L'] + s.eyes['R']) / 2; sk = M(tint, .5, 0, 'plain', tile=2)
    for q in (-1, 1): c = V(q * .076, e[1] - .012, e[2] - .078); v, f, u = tube([c, c + V(q * L * .45, .030, -.030), c + V(q * L * .82, .070, -.066), c + V(q * L, .105, -.090)], [.024, .021, .012, .001], 9, flat=(1.35, .34)); s.put(v, f, sk, u, 'head', crease=80); v, f, u = tube([c + V(0, 0, .008), c + V(q * L * .5, .034, -.024), c + V(q * L * .8, .066, -.058)], [.013, .012, .002], 7, flat=(1.3, .3)); s.put(v, f, M('#8a7a80', .6, 0, 'plain'), u, 'head')
    return s


def blind(s, mat, tail=.34):
    """눈을 가린 천"""
    e = (s.eyes['L'] + s.eyes['R']) / 2; c = V(0, e[1], e[2] - .064); A = np.linspace(-pi, pi, 49); v = np.array([(sin(a) * r * .97, y, cos(a) * r * 1.20) for y, r in ((-.034, .0990), (-.014, .1050), (.014, .1055), (.036, .1010)) for a in A]) + c; f = grid(4, 49); g = f[60]; f = f if np.cross(v[g[1]] - v[g[0]], v[g[2]] - v[g[0]]) @ (v[g[0]] - c) > 0 else f[:, ::-1]; s.put(v, f, mat, np.array([(a * .1, y) for y in (0, .02, .04, .06) for a in A]), 'head', crease=80)
    for q in (-1, 1): p = [c + V(q * .010, 0, -.104), c + V(q * .05, -.09, -.16), c + V(q * .07, -.20, -.17), c + V(q * .09, -tail, -.15)]; v, f, u = tube(p, [.010, .016, .015, .012], 6, flat=(1.6, .25)); s.put(v, f, mat, u, 'head')
    return s


def quiver(s, mat, fl='#c8d8c8'):
    for q in range(1): v, f, u = tube([(-.10, 1.02, -.17), (.09, 1.44, -.20)], .055, 12); s.put(v, f, mat, u, 'chest', crease=50)
    r = np.random.RandomState(2)
    for i in range(8): a = r.uniform(-.03, .03, 2); p = V(.09 + a[0], 1.44, -.20 + a[1]); v, f, u = tube([p, p + V(.055, .13 + r.uniform(0, .05), -.01)], .005, 4); s.put(v, f, M('#6a5a44', .8), u, 'chest'); v, f, u = tube([p + V(.040, .10, -.008), p + V(.060, .155, -.012)], [.014, .010], 4, flat=(1, .3)); s.put(v, f, M(fl, .8), u, 'chest')
    return s


def elf(out):
    """잿빛 숲의 사냥꾼. 재처럼 흰 살결, 눈을 가린 천, 나무껍질을 엮은 가슴받이. 소리만 듣고 쏜다"""
    s = Person('a', 1.78); s.hairtex = strands('#5a625c', '#98a49a', '#dce6dc'); recolor(s, '#3a4038', '#20241e', '#6a7a5e', '#22261f'); s.skin(f'{out}/elf.webp', iris=['#a0b0a0', '#c0d0c0', '#e0ece0', '#ffffff'], brow=['#6a746a', '#8a948a'], face=hairline('#7a847a'), size=1024, whole=True, tint=(.86, .90, .88)); ears(s, '#c4c8c0'); blind(s, M('#4a1a20', .9, 0, 'cloth', tile=4)); bk = M('#4a3e30', .85, 0, 'planks', tile=2); breast(s, bk, M('#7a8a5e', .7, 0, 'plain', tile=2), .010); [plate(s, e, .82, bk, M('#7a8a5e', .7, 0, 'plain', tile=2), 3) for e in 'L']; bracer(s, bk, LEB, a=.44); greaves(s, bk, LEB, .46); s.belt(BELT, LEB, .04, .012, GUN); s.skirt(M('#2c3228', .95, 0, 'cloth', tile=3), (BELT, .56), (.150, .130), .06, (60, 300), 8, 26, .012, 9, hem=lambda h: -.09 * abs(sin(radians(h * 3.7)))); quiver(s, bk); cast.hold(s, bowm(), 'wpnL'); m = cast.Mesh(); q = cast.curved(.42, .018, .06, M('#c8d0c4', .2, 1, 'metal'), M('#ffffff', .16, 1, 'metal')); cast.hold(s, q, 'wpnR'); s.meta = dict(lining=[.14, .17, .12]); s.slim = 9000; s.save(f'{out}/elf.json')


def silvaen(out):
    """사냥대장 실바엔. 뿔처럼 자란 흰 나뭇가지 관, 한쪽만 드러난 은빛 눈, 잎맥이 빛나는 긴 활과 두 자루의 굽은 칼"""
    lf = M('#a8ffd0', .3, 0, glow=.9); s = Person('a', 1.90); s.hairtex = strands('#a8b4ac', '#e4ece4', '#ffffff'); recolor(s, '#1c2a26', '#101a16', '#9aa85e', '#141c18'); s.skin(f'{out}/silvaen.webp', iris=['#3a4a4a', '#a8c8c0', '#e8fff4', '#ffffff'], brow=['#98a49c', '#c0ccc4'], face=hairline('#a8b4ac'), size=1536, whole=True, tint=(.90, .94, .92)); ears(s, '#d0d4cc', .21); bk = M('#d8d0bc', .6, 0, 'planks', tile=1.6); gd = M('#9aa85e', .4, .8, 'metal', tile=2); e = (s.eyes['L'] + s.eyes['R']) / 2
    c = V(0, e[1], e[2] - .064); A = np.linspace(-.35, pi + .2, 27); v = np.array([(sin(a) * r * .97, y + .014 * cos(a), cos(a) * r * 1.20) for y, r in ((-.030, .0995), (.0, .1055), (.030, .1020)) for a in A]) + c; f = grid(3, 27); g = f[20]; f = f if np.cross(v[g[1]] - v[g[0]], v[g[2]] - v[g[0]]) @ (v[g[0]] - c) > 0 else f[:, ::-1]; s.put(v, f, M('#4a1a20', .9, 0, 'cloth', tile=4), np.array([(a * .1, y) for y in (0, .02, .04) for a in A]), 'head', crease=80)
    for q in (-1, 1):
        for k, (x, h, z) in enumerate(((.050, .30, -.02), (.080, .24, -.06), (.095, .15, -.10))): b = c + V(q * x, .105 - .01 * k, z + .06); v, f, u = tube([b, b + V(q * .05, h * .4, -.02), b + V(q * (.10 + .03 * k), h * .75, -.06), b + V(q * (.09 + .05 * k), h, -.10)], [.015, .012, .008, .001], 7); s.put(v, f, bk, u, 'head', crease=70); v, f, u = tube([b + V(q * .05, h * .4, -.02), b + V(q * .13, h * .55, .01)], [.008, .001], 5); s.put(v, f, bk, u, 'head')
    breast(s, bk, gd, .014); [plate(s, x, 1.15, bk, gd, 4) for x in 'LR']; bracer(s, bk, gd, a=.40); greaves(s, bk, gd, .54); s.belt(BELT, LEB, .05, .014, gd); longhair(s, M('#dce6dc', .7, 0, 'hair', tile=4), .60, 26, y=.03, w=.015, spread=.8); s.cape(M('#1c2a26', .9, 0, 'cloth', tile=2), 1.48, .22, .15, .44, z0=-.14, trim='#9aa85e'); s.skirt(M('#1c2a26', .9, 0, 'cloth', tile=2), (BELT, .40), (.155, .135), .08, (70, 290), 10, 26, .012, 9, hem=lambda h: -.10 * abs(sin(radians(h * 2.9))))
    cast.hold(s, bowm(.98, bk, lf), 'wpnL'); cast.hold(s, cast.curved(.66, .022, .09, M('#dce4dc', .16, 1, 'metal'), lf), 'wpnR'); s.meta = dict(lining=[.10, .16, .13]); s.slim = 15000; s.save(f'{out}/silvaen.json')


def inkman(out):
    """잉크로 된 사람. 얼굴 자리에 남의 이름이 적힌 종이 한 장이 붙어 있다"""
    ink = M('#08080c', .12, .1, 'plain', tile=1); pap = M('#e6dcc4', .8, 0, 'plain', tile=2); s = uniform(tall=1.80, base='#0a0a0e', dark='#060608', trim=None, hem=.70, gap=(.0, .10), chest='#0a0a0e', pants='#08080b', shoes='#060608', sleeve='#0a0a0e', piping=False); s.skin(f'{out}/inkman.webp', size=256, tint=(.07, .07, .09)); o = center(s); put = lambda v, f, m, u=None, **k: s.put(np.asarray(v) + o, f, m, u, 'head', **k); v, f, u = lathe([(.040, -.20), (.062, -.150), (.092, -.095), (.106, -.03), (.108, .03), (.094, .09), (.050, .125), (.001, .134)], 22); put(v, f, ink, u, crease=80); r = np.random.RandomState(4)
    nt, nh = 7, 9; v = np.array([(sin(a) * .118, .085 - .205 * t + .010 * sin(a * 5 + t * 6), cos(a) * .124 + .010 * sin(t * 9)) for t in np.linspace(0, 1, nt) for a in np.linspace(-.80, .80, nh)]); F = grid(nt, nh); F = F if np.cross(v[F[20][1]] - v[F[20][0]], v[F[20][2]] - v[F[20][0]])[2] > 0 else F[:, ::-1]; put(np.vstack([v, v - V(0, 0, .004)]), np.vstack([F, F[:, ::-1] + len(v)]), pap, None, crease=80)
    for k in range(3):
        for j in range(3): x = -.03 + .03 * j + r.uniform(-.006, .006); y = .050 - .055 * k; [put(*box((w, h, .003), (x + dx, y + dy, .1335 - abs(x) * .3), .0005)[:2], M('#7a1016', .6), None) for w, h, dx, dy in ((.018, .0035, 0, r.uniform(-.012, .012)), (.0035, .022, r.uniform(-.008, .008), 0))]
    for q in range(9): a = r.uniform(0, 2 * pi); y = r.uniform(.9, 1.4); v, f, u = tube([(sin(a) * .15, y, cos(a) * .11), (sin(a) * .16, y - .10, cos(a) * .12), (sin(a) * .155, y - r.uniform(.16, .28), cos(a) * .115)], [.020, .014, .001], 7); s.put(v, f, ink, u, 'chest', crease=80)
    m = cast.Mesh(); v, f, u = tube([(-.10, 0, 0), (.10, .006, 0), (.42, .0, 0), (.80, -.03, 0)], [.022, .028, .022, .001], 8, flat=(1.4, .5)); m.add(v, f, ink, u); cast.hold(s, m, 'wpnR'); s.meta = dict(lining=[.03, .03, .04]); s.slim = 7000; s.save(f'{out}/inkman.json')


def scribe(out):
    """필경사. 이름이 빼곡한 종이를 겹겹이 이어 지은 옷, 눈 대신 잉크가 흐르는 흰 가면, 창만 한 깃펜"""
    pap = M('#ddd0b2', .82, 0, 'plain', tile=2); pap2 = M('#b8a888', .85, 0, 'plain', tile=2); ink = M('#0a0a10', .10, .1, 'plain', tile=1); red = M('#ff3a2a', .3, 0, glow=.9); g = M('#6a5a3a', .4, .8, 'metal', tile=2); r = np.random.RandomState(9)
    s = uniform(tall=1.92, base='#17151a', dark='#0e0c10', trim='#6a5a3a', hem=.22, gap=(.02, .14), chest='#1c1a20', pants='#121014', shoes='#0a0a0c', piping=False); s.skin(f'{out}/scribe.webp', size=1024, tint=(.72, .70, .72)); o = center(s); put = lambda v, f, m, u=None, **k: s.put(np.asarray(v) + o, f, m, u, 'head', **k)
    v, f, u = lathe([(.046, -.175), (.072, -.145), (.096, -.095), (.108, -.040), (.112, .020), (.108, .070), (.090, .108), (.048, .130), (.001, .137)], 26, lambda h, y: (.92, 1.10)); put(v, f, M('#141218', .8, 0, 'cloth', tile=4), u, crease=80); v, f, u = lathe([(.022, -.165), (.066, -.130), (.098, -.060), (.112, .010), (.108, .070), (.084, .108)], 26, lambda h, y: (.86, 1.18)); k = v[f][:, :, 2].mean(1) > .040; put(v, f[k], M('#f0ebe0', .18, 0, 'plain', tile=1), u, crease=80)
    for e in (-1, 1): v, f, u = ball((.021, .012, .008), (e * .040, .012, .116), 10); put(v, f, ink, u); v, f, u = tube([(e * .040, .004, .122), (e * .043, -.050, .116), (e * .040, -.110, .092), (e * .036, -.165, .070)], [.009, .007, .006, .002], 6, flat=(1, .5)); put(v, f, ink, u)
    for i in range(9): a = -1.2 + .3 * i; L = .20 + .10 * cos(a); p = V(sin(a) * .085, .095, -.02 - .03 * cos(a)); d = nz(V(sin(a) * .8, 1, -.35)); v, f, u = tube([p, p + d * L * .5, p + d * L + V(0, -.02, -.05)], [.010, .008, .001], 6); put(v, f, pap2, u); q = p + d * L * .6; v, f = box((.050, L * .8, .003), (0, 0, 0), .001); put(move(v, rz(-np.degrees(a) * .55) @ rx(-14), tuple(q)), f, pap if i % 2 else pap2)               # 깃펜으로 엮은 관
    # 종이 비늘 외투
    for ring_ in range(8):
        y = 1.40 - .135 * ring_; n = 13 + ring_ * 2; rad = .150 + .026 * ring_ + (.03 if ring_ > 3 else 0)
        for j in range(n):
            a = 2 * pi * (j + (ring_ % 2) * .5) / n
            if abs(np.arctan2(sin(a), cos(a))) < .30 + .02 * ring_: continue
            w, h = .105, .19 + r.uniform(-.02, .05); v, f = box((w, h, .003), (0, -h / 2, 0), .001); v = move(v, ry(np.degrees(a)) @ rx(-9 - ring_ * 2 + r.uniform(-7, 4)) @ rz(r.uniform(-8, 8)), (sin(a) * rad * 1.12, y, cos(a) * rad * .92)); b = 'chest' if ring_ < 4 else 'hips'; s.put(v, f, pap if r.rand() < .65 else pap2, None, b, crease=30)
            for q in range(3): yy = -h * (.22 + .24 * q); v, f = box((w * .72, .007, .004), (0, yy, .002), .001); s.put(move(v, ry(np.degrees(a)) @ rx(-9 - ring_ * 2), (sin(a) * (rad + .003) * 1.12, y, cos(a) * (rad + .003) * .92)), f, red if r.rand() < .12 else ink, None, b)
    for e in 'LR': [s.limb('arm' + e, 'fore' + e, (.1 + .28 * q, .36 + .28 * q), .030 + .008 * (q % 2), pap if q % 2 else pap2, nt=3, nth=10, far=.3) for q in range(3)]; s.limb('fore' + e, 'hand' + e, (.0, .5), .034, pap, nt=3, nth=10, far=.3, bone='fore' + e); s.limb('fore' + e, 'hand' + e, (.5, 1.0), .012, ink, nt=4, nth=12, far=.3, bone='fore' + e)
    s.belt(BELT, LEB, .06, .040, g); v, f = box((.15, .20, .07), (0, 0, 0), .010); s.put(move(v, ry(76) @ rz(6), (.245, .92, .02)), f, M('#3a1418', .6, 0, 'leather', tile=2), None, 'hips', crease=30); v, f = box((.135, .185, .078), (0, 0, 0), .006); s.put(move(v, ry(76) @ rz(6), (.250, .92, .02)), f, pap, None, 'hips', crease=30)
    m = cast.Mesh(); v, f, u = tube([(-.72, 0, 0), (1.05, 0, 0)], [.014, .020], 9); m.add(v, f, M('#e8e0cc', .4, 0, 'plain', tile=2), u); P = []; N = 12                      # 깃펜 창: 펜촉이 앞, 깃털이 뒤
    for i in range(N): t = i / (N - 1); x = 1.02 + .42 * t; w = .050 * (1 - t) ** .7 * (1 + .6 * t) + .001; P.append([(x, w, 0), (x, 0, .014 * (1 - t)), (x, -w, 0), (x, 0, -.014 * (1 - t))])
    v, f = loft(P); m.add(v, f, M('#c8a050', .2, 1, 'metal', tile=2), None, crease=20); v, f, u = tube([(1.10, 0, .012), (1.42, 0, .003)], .004, 5); m.add(v, f, red, u); v, f, u = ball((.020, .012, .020), (1.14, 0, 0), 8); m.add(v, f, ink, u)
    for e in (-1, 1):
        for i in range(17): t = i / 16; x = -.74 + .66 * t; L = .19 * sin(pi * min(1, t * 1.1 + .06)) ** .7 * (1.1 if e > 0 else .8); q = np.array([(x, e * .012, 0), (x + .045, e * .012, 0), (x - .10, e * L, .006), (x - .13, e * L * .92, 0)]); m.add(q, [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], pap if i % 3 else M('#1a181e', .8), None, crease=20)
    cast.hold(s, m, 'wpnR'); s.meta = dict(lining=[.10, .08, .08]); s.slim = 16000; s.save(f'{out}/scribe.json')


def irae(out):
    """한이레, S급 창술사. 짧게 친 붉은 머리, 하늘색 줄이 든 흰 전투 외투, 번개가 흐르는 창"""
    el = M('#8ad8ff', .2, 0, glow=1.0); w_ = M('#e6e8ec', .28, .6, 'metal', tile=1.6); b_ = M('#2a4a7a', .4, .5, 'metal', tile=2); s = Person('a', 1.74); s.hairtex = strands('#5a1410', '#b83a28', '#ff8a60'); recolor(s, '#e8eaee', '#20283a', '#4a9ad8', '#20283a'); s.skin(f'{out}/irae.webp', iris=['#0a2a4a', '#1a6ab8', '#6ac8ff', '#eaf8ff'], brow=['#6a1a14', '#9a3a2a'], face=hairline('#7a2018'), size=1536, whole=True); breast(s, w_, b_, .012); [plate(s, e, 1.0, w_, b_, 3) for e in 'LR']; bracer(s, w_, b_); greaves(s, w_, b_, .52); s.belt(BELT, LEB, .044, .014, b_); s.skirt(M('#e8eaee', .85, 0, 'plain', tile=2), (BELT, .44), (.155, .135), .09, (48, 312), 10, 30, .012, 8); s.cape(M('#1c3458', .85, 0, 'plain', tile=2), 1.46, .50, .10, .30, z0=-.13, trim='#8ad8ff')
    m = cast.Mesh(); v, f, u = tube([(-.80, 0, 0), (.98, 0, 0)], .015, 9); m.add(v, f, M('#2a3040', .4, .6, 'metal', tile=3), u); P = []; N = 13
    for i in range(N): t = i / (N - 1); x = .98 + .46 * t; w = .060 * sin(pi * min(1, .22 + t * .78)) ** .8 * (1 - t ** 5) + .001; P.append([(x, w, 0), (x, 0, .011), (x, -w, 0), (x, 0, -.011)])
    v, f = loft(P); m.add(v, f, M('#dfe6f0', .14, 1, 'metal', tile=2), None, crease=20); v, f, u = tube([(1.0, 0, 0), (1.42, 0, 0)], .0062, 5, flat=(1, 2.4)); m.add(v, f, el, u); v, f, u = lathe([(.03, -.03), (.045, 0), (.03, .03)], 12); m.add(move(v, rz(90), (.97, 0, 0)), f, b_, u); cast.hold(s, m, 'wpnR'); s.meta = dict(lining=[.16, .30, .50]); s.save(f'{out}/irae.json')


def jar(r=.05, h=.11, col='#ffb45a'):
    """목숨을 담은 유리병: [(점, 면, 재질, uv)]"""
    a = lathe([(.001, 0), (r * .8, .0), (r, h * .25), (r * .95, h * .62), (r * .5, h * .80), (r * .5, h * .9), (.001, h * .9)], 10); b = lathe([(.001, h * .88), (r * .62, h * .88), (r * .62, h * 1.06), (.001, h * 1.08)], 8); return [(*a[:2], M(col, .15, 0, glow=.95), a[2]), (*b[:2], M('#3a2a1c', .8, 0, 'planks', tile=3), b[2])]


def mangeun(out):
    """시장 주인 만근. 천 년 묵은 뚱뚱한 도깨비. 비단 두루마기와 갓, 허리에 매단 목숨 병들, 쇠저울추 철퇴"""
    silk = M('#1f3a30', .42, 0, 'cloth', tile=2); gd = M('#c89a3a', .3, 1, 'metal', tile=2); red = M('#7a1a20', .5, 0, 'cloth', tile=3); blk = M('#0c0c10', .4, 0, 'plain', tile=2); ir = M('#3a3a42', .42, .9, 'metal', tile=1.4)
    def extra(s, put):
        R = lambda h, y: (1 + .04 * cos(h * 2), .92 + .30 * max(0, cos(h)) * np.exp(-((y - 1.02) / .17) ** 2)); v, f, u = lathe([(.150, 1.50), (.250, 1.44), (.305, 1.32), (.340, 1.18), (.385, 1.04), (.375, .92), (.330, .82), (.300, .78)], 40, R); w = np.clip((v[:, 1] - .95) / .35, 0, 1); s.put(v, f, silk, u, w=[('hips', 1 - w), ('chest', w)], crease=70) if False else s.put(v, f, silk, u, 'spine', crease=70)
        for y, rr in ((1.44, .258), (.90, .372)): v, f, u = tube([(sin(a) * rr, y, cos(a) * rr * (.94 + .26 * max(0, cos(a)) * (y < 1))) for a in np.linspace(0, 2 * pi, 41)], .020, 7, False); s.put(v, f, gd if y > 1 else red, u, 'spine')
        for q in (-1, 1): v, f, u = tube([(q * .10, 1.46, .22), (q * .03, 1.30, .335), (q * -.06, 1.10, .425), (q * -.10, .92, .44)], .020, 6, flat=(1.6, .4)); s.put(v, f, gd, u, 'spine')
        s.skirt(silk, (.95, .30), (.330, .330), .02, (0, 360), 9, 44, .014, 10, hem=lambda h: -.03 * abs(sin(radians(h * 2)))); [s.limb('arm' + e, 'fore' + e, (.0, 1.02), .085, silk, nt=6, nth=16, far=.35) for e in 'LR']; [s.limb('fore' + e, 'hand' + e, (.0, .70), lambda t, h: .070 + .075 * t, silk, nt=6, nth=18, far=.4, bone='fore' + e) for e in 'LR']
        v, f, u = lathe([(.112, .06), (.275, .035), (.290, .050), (.278, .058), (.108, .085), (.100, .235), (.001, .245)], 36); put(v, f, blk, u, crease=40); v, f, u = tube([(sin(a) * .114, .098, cos(a) * .114) for a in np.linspace(0, 2 * pi, 25)], .009, 6, False); put(v, f, red, u)                       # 갓
        for q in (-1, 1):
            for i in range(9): t = i / 8; v, f, u = ball((.013,) * 3, (q * (.150 - .10 * t), .03 - .30 * t - .05 * sin(pi * t), .09 + .10 * t), 8); put(v, f, gd if i % 3 == 0 else M('#e8a040', .2, 0, 'plain'), u)       # 갓끈 구슬
        for i in range(11):
            a = -1.75 + .35 * i; p = V(sin(a) * .43, .78 - .03 * (i % 2), cos(a) * (.43 + .05 * max(0, cos(a)))); v, f, u = tube([p + V(0, .11, 0), p + V(0, .15, 0)], .006, 5); s.put(v, f, red, u, 'hips'); [s.put(np.asarray(v) + p, f, m, u, 'hips', crease=60) for v, f, m, u in jar(.040, .10, '#ffb45a' if i % 4 else '#8ad8ff')]
        for i in range(9): a = -1.2 + .3 * i; v, f, u = tube([(sin(a) * .10, -.150, cos(a) * .115 + .012), (sin(a) * .115, -.23, cos(a) * .15 + .02), (sin(a) * .09, -.30 - .06 * cos(a), cos(a) * .14)], [.018, .015, .001], 6); put(v, f, M('#d8d4c8', .85, 0, 'hair', tile=4), u)
        m = cast.Mesh(); v, f, u = tube([(-.46, 0, 0), (.90, 0, 0)], .026, 10); m.add(v, f, M('#5a3a22', .7, 0, 'planks', tile=2), u); [m.add(*(lambda g: (g[0], g[1], gd, g[2]))(tube([(x - .012, 0, 0), (x + .012, 0, 0)], .034, 10))) for x in np.linspace(.0, .72, 10)]; v, f, u = lathe([(.001, -.24), (.200, -.24), (.215, -.20), (.215, .02), (.150, .17), (.075, .22), (.060, .30), (.001, .30)], 24); m.add(move(v, rz(90), (1.10, 0, 0)), f, ir, u, crease=35)
        for y in (-.17, -.01): v, f, u = tube([(1.10 - y, sin(a) * .218, cos(a) * .218) for a in np.linspace(0, 2 * pi, 25)], .010, 6, False); m.add(v, f, M('#ff8a2a', .3, 0, glow=.9), u)
        cast.hold(s, m, 'wpnR')
    dokk(out, 'mangeun', False, extra, '#5a7a5a', (.50, .64, .48))


def anchor(L=1.0, k=1.0):
    """닻: 자루가 x, 갈고리는 끝"""
    ir = M('#3e3a38', .55, .8, 'metal', tile=1.2); rs = M('#6a3a26', .8, .3, 'metal', tile=1.2); m = cast.Mesh(); v, f, u = tube([(-.30, 0, 0), (L, 0, 0)], [.030 * k, .042 * k], 9); m.add(v, f, ir, u); v, f, u = tube([(L * .98 - .30 * k * (1 - cos(a)) * 1.0, .46 * k * sin(a), 0) for a in np.linspace(-1.35, 1.35, 15)], [.020 * k + .030 * k * cos(a) for a in np.linspace(-1.35, 1.35, 15)], 8, flat=(1, .8)); m.add(v, f, rs, u)
    for e in (-1, 1): p = V(L * .98 - .30 * k * (1 - cos(1.35)), e * .46 * k * sin(1.35), 0); v = np.array([p + V(-.16 * k, e * .02, 0), p + V(.05 * k, e * -.12 * k, 0), p + V(.05 * k, e * .07 * k, 0), p + V(-.02, 0, .035 * k), p + V(-.02, 0, -.035 * k)]); m.add(v, [(0, 1, 3), (1, 2, 3), (2, 0, 3), (1, 0, 4), (2, 1, 4), (0, 2, 4)], ir, None, crease=20)
    v, f, u = tube([(-.02, 0, -.24 * k), (-.02, 0, .24 * k)], .020 * k, 7); m.add(v, f, ir, u); v, f, u = tube([(-.36 + .06 * cos(a), .06 * sin(a), 0) for a in np.linspace(0, 2 * pi, 15)], .012, 6, False); m.add(v, f, rs, u); return m


def harpoon(L=1.25):
    ir = M('#8a8e94', .35, 1, 'metal', tile=2); m = cast.Mesh(); v, f, u = tube([(-.62, 0, 0), (L * .72, 0, 0)], .016, 8); m.add(v, f, M('#4a3a2c', .8, 0, 'planks', tile=2), u); v, f, u = tube([(L * .70, 0, 0), (L, 0, 0)], .011, 7); m.add(v, f, ir, u); P = [[(L - .02, .055, 0), (L - .02, 0, .010), (L - .02, -.055, 0), (L - .02, 0, -.010)], [(L + .05, .022, 0), (L + .05, 0, .010), (L + .05, -.022, 0), (L + .05, 0, -.010)], [(L + .20, .001, 0), (L + .20, 0, .001), (L + .20, -.001, 0), (L + .20, 0, -.001)]]; v, f = loft(P); m.add(v, f, ir, None, crease=20)
    for e in (-1, 1): v, f, u = tube([(L, e * .035, 0), (L - .10, e * .085, 0)], [.010, .001], 5); m.add(v, f, ir, u)
    v, f, u = tube([(L * .66 + .02 * q, sin(q * 1.6) * .022, cos(q * 1.6) * .022) for q in range(-6, 3)], .007, 5); m.add(v, f, M('#a89a78', .9, 0, 'cloth', tile=5), u); return m


def drown(out, name='drown', cap=False):
    """익사 군단. 놋쇠 잠수 헬멧 안에서 푸른 빛이 흔들린다. 선장은 닻을 든다"""
    br = M('#8a6a34' if not cap else '#6a4a2a', .38, .9, 'metal', tile=1.4); gr = M('#3f6a58', .7, .3, 'metal', tile=1.6); gl = M('#5affe0' if not cap else '#ff7a4a', .1, 0, glow=1.0); cv = '#4a5a50' if not cap else '#3a3230'; kp = M('#1f4030', .8, 0, 'cloth', tile=3); bn = M('#c8c0ac', .8, 0, 'rock', tile=5); r = np.random.RandomState(3 if cap else 8)
    s = uniform(tall=1.84, base=cv, dark='#26302c', trim=None, hem=.72, gap=(.0, .06), chest=cv, pants=cv, shoes='#1a1c1c', sleeve=cv, piping=False); s.skin(f'{out}/{name}.webp', size=512, tint=(.42, .56, .52)); o = center(s); put = lambda v, f, m, u=None, **q: s.put(np.asarray(v) + o, f, m, u, 'head', **q)
    v, f, u = lathe([(.110, -.20), (.150, -.165), (.168, -.09), (.174, .0), (.160, .08), (.118, .142), (.055, .172), (.001, .180)], 26); put(v, f, br, u, crease=70); q0 = V(0, -.012, .150); R = rx(90)
    for c, d, rr in ((V(0, -.012, .150), 0, .098), (V(.150, .0, .02), 90, .056), (V(-.150, .0, .02), -90, .056)):
        T = ry(d) @ rx(90); v, f, u = lathe([(rr, -.02), (rr * 1.18, -.02), (rr * 1.18, .035), (rr, .045)], 22); put(move(v, T, c), f, br, u, crease=40); v, f, u = lathe([(rr, .012), (rr * .6, .024), (.001, .028)], 20); put(move(v, T, c), f, gl, u)
        for b in (-1, 1): v, f, u = tube([c + ry(d) @ V(b * rr * .36, -rr, .040), c + ry(d) @ V(b * rr * .36, rr, .040)], .006, 5); put(v, f, br, u)
    v, f, u = lathe([(.030, 0), (.034, .03), (.024, .05), (.001, .052)], 12); put(v + V(0, .172, -.02), f, br, u); n = s.J('neck'); v, f, u = lathe([(.135, .045), (.185, .02), (.235, -.05), (.245, -.10), (.225, -.115)], 28, lambda h, y: (1, .86)); s.put(v + V(0, n[1] - .02, n[2] + .01), f, br, u, 'chest', crease=50)
    for i in range(8): a = 2 * pi * i / 8; v, f, u = ball((.016,) * 3, (sin(a) * .238, n[1] - .085, n[2] + .01 + cos(a) * .205), 8); s.put(v, f, gr, u, 'chest')
    v, f, u = tube([(0, n[1] + .20, n[2] - .15), (.05, n[1] + .16, n[2] - .30), (.14, n[1] - .10, n[2] - .30), (.12, 1.1, -.24), (.20, .86, -.20)], .024, 8); s.put(v, f, M('#1c2422', .6, 0, 'leather', tile=5), u, 'chest', crease=70)
    for i in range(6): a = -.9 + .36 * i; v, f = box((.085, .11, .05), (0, 0, 0), .010); s.put(move(v, ry(np.degrees(a)), (sin(a) * .185, BELT - .02, cos(a) * .165)), f, M('#4a4c50', .5, .7, 'metal', tile=2), None, 'hips', crease=30)
    s.belt(BELT + .04, LEB, .04, .014, br); bracer(s, br, gr, a=.40); greaves(s, br, gr, .46)
    for i in range(26):                                                                             # 따개비
        a, y = r.uniform(0, 2 * pi), r.uniform(.98, 1.46); rr = np.interp(y, [.95, 1.1, 1.3, 1.46], [.165, .16, .185, .20]); c = V(sin(a) * rr, y, cos(a) * rr * .82); k = r.uniform(.012, .028); v, f, u = lathe([(k, 0), (k * .75, k * .9), (k * .42, k), (k * .36, k * .6), (.001, k * .5)], 7); s.put(move(v, frame(V(sin(a), .1, cos(a)), V(0, 1, .01)) @ rz(-90) if False else ry(np.degrees(a)) @ rx(90), c), f, bn, u, 'chest', crease=50)
    for i in range(9): a = r.uniform(0, 2 * pi); y = r.uniform(1.25, 1.44); L = r.uniform(.25, .55); P = [(sin(a) * .20, y, cos(a) * .16), (sin(a) * .235, y - L * .4, cos(a) * .19), (sin(a) * .22, y - L, cos(a) * .18)]; v, f, u = tube(P, [.016, .024, .006], 6, flat=(1.5, .25)); s.put(v, f, kp, u, 'chest', crease=70)
    if cap: [plate(s, e, 1.2, br, gr, 4) for e in 'LR']; s.cape(M('#3a1c18', .95, 0, 'cloth', tile=2), 1.44, .30, .16, .34, z0=-.15, trim='#8a6a34')
    cast.hold(s, anchor(1.12, 1.15) if cap else harpoon(), 'wpnR'); s.meta = dict(lining=[.10, .16, .15]); s.slim = 9000 if not cap else 13000; s.save(f'{out}/{name}.json')


def links(s, P, bone, r=.014, mat=None, n=None, collar=False):
    """사슬: 점들을 따라 엇갈린 고리"""
    mat = mat or M('#4a4c54', .35, 1, 'metal', tile=2); P = [np.array(p, float) for p in P]; L = [np.linalg.norm(b - a) for a, b in zip(P, P[1:])]; T = sum(L); n = n or int(T / (r * 2.7)); c = np.concatenate([[0], np.cumsum(L)])
    at = lambda t: np.array([np.interp(t, c, [p[k] for p in P]) for k in range(3)])
    for i in range(n): t = T * (i + .5) / n; q = at(t); d = nz(at(min(T, t + .01)) - at(max(0, t - .01))); a = nz(np.cross(d, V(.13, .2, 1))); a = a if i % 2 else np.cross(d, a); v, f, u = tube([q + d * cos(h) * r * 1.7 + a * sin(h) * r for h in np.linspace(0, 2 * pi, 9)], r * .36, 5, False); s.put(v, f, mat, u, bone)
    if collar: q = P[-1]; v, f, u = lathe([(.060, -.018), (.066, -.018), (.066, .018), (.060, .018)], 14); s.put(move(v, rx(70), q), f, M('#6a1a1c', .6, 0, 'leather', tile=4), u, bone, crease=40)


def scythe(L=1.35):
    """목줄 낫"""
    m = cast.Mesh(); v, f, u = tube([(-.62, 0, 0), (0, .012, 0), (L, 0, 0)], .017, 9); m.add(v, f, M('#2a1e1a', .6, 0, 'leather', tile=5), u); P = []; N = 19
    for i in range(N): t = i / (N - 1); a = .1 + 1.75 * t; R_ = .74; x = L - .04 + R_ * (1 - cos(a)) * -.42 + .05; y = -R_ * sin(a) * 1.02; w = .105 * (1 - t) ** .75 + .001; d = V(cos(a) * .35 + .4, .35 * sin(a), 0); d = d / np.linalg.norm(d); P.append([(x + d[0] * w, y + d[1] * w, 0), (x, y, .008 * (1 - t) + .0004), (x - d[0] * w * .3, y - d[1] * w * .3, 0), (x, y, -.008 * (1 - t) - .0004)])
    v, f = loft(P); m.add(v, np.vstack([f, f[:, ::-1]]), M('#8a8e98', .2, 1, 'metal', tile=2), None, crease=20); v, f, u = tube([(p[0][0], p[0][1], 0) for p in P], .005, 5); m.add(v, f, M('#ff3a3a', .3, 0, glow=1.0), u); v, f = box((.10, .10, .06), (L, 0, 0), .012); m.add(v, f, GUN, crease=30); return m


def kain(out):
    """고스트 사냥꾼 카인. 남의 개목걸이를 훈장처럼 걸치고, 등에서 빈 목줄이 끌린다"""
    s = Person('c', 1.93); c = coat(s, '#1c1822', '#0e0c12', '#6a1a24', None, hem=.24, gap=(.02, .16), chest='#2a2028', collar='#0e0c12', cuff='#6a1a24'); s.skirt_weights(BELT - .02, .6); pants(s, '#14121a', '#0c0b10', .45, '#0a0a0c'); s.hairtex = strands('#3a3428', '#8a8068', '#d8ccb0'); s.skin(f'{out}/kain.webp', iris=['#3a0a0a', '#b81c1c', '#ff6a4a', '#ffe8d8'], brow=['#4a4434', '#7a7058'], face=hairline('#6a6048', both(AGE, lines('#7a2a2a', [[(.30, .52), (.36, .68)], [(.33, .50), (.39, .66)]], 3, .8))), angry=.6, tint=(.90, .86, .88), size=1536)
    ch = M('#5a5c66', .32, 1, 'metal', tile=2); lt = M('#6a1a1c', .6, 0, 'leather', tile=4); s.belt(BELT, LEB, .06, .020, GUN); bracer(s, BLK, GUN, a=.36); greaves(s, BLK, GUN, .50); longhair(s, M('#c8bca0', .7, 0, 'hair', tile=4), .34, 22, y=.02, w=.014, spread=.8); n = s.J('neck'); s.strap((.12, 1.46, .04), (-.14, 1.12, .10), lt, .040, .018); s.strap((-.12, 1.46, .04), (.14, 1.12, .10), lt, .040, .018)
    for k, (y, r_) in enumerate(((n[1] - .015, .068), (n[1] - .050, .082))): v, f, u = lathe([(r_, -.014), (r_ + .008, -.014), (r_ + .008, .014), (r_, .014)], 22); s.put(move(v, rx(10), (0, y, n[2] + .012)), f, lt if k else BLK, u, 'neck' if not k else 'chest', crease=40); [s.put(*(lambda g: (g[0], g[1], ch, g[2]))(lathe([(.007, 0), (.001, .024)], 6)), 'chest') for _ in range(0)]
    for i in range(9): a = -1.5 + .38 * i; p = V(sin(a) * .215, BELT - .04, cos(a) * .19); v, f, u = lathe([(.044, -.012), (.050, -.012), (.050, .012), (.044, .012)], 14); s.put(move(v, ry(np.degrees(a)) @ rx(78 + 6 * (i % 3)), p + V(0, -.05 - .02 * (i % 2), 0)), f, [lt, M('#2a4a5a', .6, 0, 'leather', tile=4), M('#5a4a2a', .6, 0, 'leather', tile=4)][i % 3], u, 'hips', crease=40)       # 뺏은 목걸이
    links(s, [(.16, 1.42, .10), (.05, 1.30, .165), (-.10, 1.34, .145), (-.18, 1.44, .02)], 'chest', .012, ch); links(s, [(.18, 1.40, .04), (.02, 1.20, .17), (-.17, 1.24, .08)], 'chest', .012, ch)
    for i in range(7): x = -.24 + .08 * i; e = 1 if x > 0 else -1; z = -.16; y0 = 1.36 - .05 * abs(i - 3); links(s, [(x * .5, y0, z), (x * 1.3, 1.0, z - .14 - .03 * (i % 2)), (x * 2.0, .56, z - .30 - .05 * (i % 3)), (x * 2.5, .16 + .05 * (i % 2), z - .50 - .10 * (i % 3))], 'chest' if False else 'hips', .013, ch, None, True)
    [plate(s, e, 1.05, BLK, GUN, 3) for e in 'L']; cast.hold(s, scythe(), 'wpnR'); s.meta = dict(lining=[.42, .08, .10]); s.slim = 17000; s.save(f'{out}/kain.json')


def kallen(out):
    """목을 잃기 전의 칼렌. 은빛 판갑과 푸른 망토, 짧은 금발, 지친 눈"""
    sv = M('#b8bec8', .24, 1, 'metal', tile=1.6); gd = M('#c8a050', .3, 1, 'metal', tile=3); s = Person('c', 1.92); coat(s, '#24304a', '#161d2e', '#c8a050', None, hem=.34, gap=(.03, .20), chest='#1c263c', collar='#161d2e', cuff='#161d2e'); s.skirt_weights(BELT - .02, .6); pants(s, '#1a2030', '#141826', .5, '#141418'); s.hairtex = strands('#6a4a1c', '#c89a4a', '#ffe0a0'); s.skin(f'{out}/kallen.webp', iris=['#0c1a30', '#2a5a98', '#7ab0e8', '#eaf6ff'], brow=['#7a5a28', '#a8803e'], face=hairline('#8a6a34', stubble('#8a6a3a', .5)), size=1536); breast(s, sv, gd, .022); s.cuirass(sv, gd, .016, (1.02, 1.24), True, .014); [plate(s, e, 1.6, sv, gd, 5) for e in 'LR']; bracer(s, sv, gd, a=.38); greaves(s, sv, gd, .56); s.belt(BELT, LEB, .06, .020, gd); s.skirt(sv, (1.05, .72), (.190, .170), .10, (0, 360), 6, 32, .003, 12); s.cape(M('#1f3a6a', .88, 0, 'plain', tile=2), 1.52, .10, .24, .56, z0=-.16, trim='#c8a050')
    cast.hold(s, cast.sword(1.62, .098, .40, .40, M('#c0c6d0', .2, 1, 'metal', tile=1.6), gd, LEB, PALE), 'wpnR'); s.meta = dict(lining=[.16, .26, .46]); s.save(f'{out}/kallen.json')


def gmask(s, k=1.0, crown=False, crack_=False):
    """웃는 금가면. 눈구멍 안에서 흰 빛이 난다"""
    gd = M('#d8aa4a', .22, 1, 'metal', tile=2); o = center(s); put = lambda v, f, m, u=None, **q: s.put(np.asarray(v) * k + o, f, m, u, 'head', **q)
    v, f, u = lathe([(.022, -.165), (.066, -.130), (.100, -.060), (.114, .010), (.110, .070), (.086, .118), (.020, .150)], 30, lambda h, y: (.88, 1.16 + .06 * np.exp(-((h) / .18) ** 2) * (abs(y + .02) < .05))); q = v[f][:, :, 2].mean(1) > .030; put(v, f[q], gd, u, crease=80); put(v * V(.97, .98, .97), f[q][:, ::-1], M('#2a1c10', .8), u)
    for e in (-1, 1): v, f, u = tube([(e * .018, .012, .137), (e * .040, .024 - .006, .130), (e * .064, .006, .112)], [.004, .009, .003], 7); put(v, f, PALE, u); v, f, u = tube([(e * .016, .040, .138), (e * .044, .054, .128), (e * .074, .036, .104)], [.004, .006, .002], 6); put(v, f, gd, u)
    v, f, u = tube([(sin(a) * .058, -.078 - .026 * cos(a * 1.6), cos(a) * .100 + .032) for a in np.linspace(-1, 1, 13)], [.002 + .006 * cos(a * 1.5) ** 2 for a in np.linspace(-1, 1, 13)], 6); put(v, f, M('#120a06', .7), u)
    if crown:
        for i in range(15): a = -1.75 + .25 * i; L = (.30 if i % 2 else .18) * (1 + .35 * cos(a)); p = V(sin(a) * .108, .085, -.01 + .02 * cos(a)); d = nz(V(sin(a) * .95, .95 * cos(a) + .30, -.10)); v, f, u = tube([p, p + d * L * .5, p + d * L], [.013, .010, .001], 6, flat=(1.4, .6)); put(v, f, gd, u)
        v, f, u = tube([(sin(a) * .112, .086 + .01 * cos(a), cos(a) * .122 - .012) for a in np.linspace(0, 2 * pi, 33)], .012, 8, False); put(v, f, gd, u)
    return gd


def sworn(out, name='sworn'):
    """영생을 받은 백성. 해진 옷 위에 웃는 금가면"""
    s = uniform(tall=1.78, base='#5a6472', dark='#323a46', trim='#a88a4a', hem=.42, gap=(.02, .12), chest='#434c5a', pants='#2c323c', shoes='#1c1a1a', piping=False); s.skin(f'{out}/{name}.webp', size=1024, tint=(.70, .72, .78)); o = center(s); v, f, u = lathe([(.112, -.17), (.124, -.10), (.126, .0), (.116, .08), (.084, .135), (.001, .150)], 26, lambda h, y: (.94, 1.0)); q = v[f][:, :, 2].mean(1) < .055; s.put(v + o, f[q], M('#3a4452', .92, 0, 'cloth', tile=3), u, 'head', crease=80); s.put(v * .97 + o, f[q][:, ::-1], M('#1a1e26', .92), u, 'head'); gmask(s); breast(s, M('#6a7080', .4, .9, 'metal', tile=2), M('#a88a4a', .4, .9, 'metal', tile=2), .010); s.belt(BELT, LEB, .044, .012, GUN); bracer(s, LEB, GUN, a=.46); s.cape(M('#48546a', .92, 0, 'cloth', tile=2), 1.46, .52, .12, .30, z0=-.13); cast.hold(s, cast.sword(.92, .050, .18, .22, M('#a8aeb8', .28, 1, 'metal'), M('#a88a4a', .4, .9, 'metal'), LEB), 'wpnR'); s.meta = dict(lining=[.20, .24, .32]); s.slim = 11000; s.save(f'{out}/{name}.json')


def rhoden(out):
    """영생왕 로덴. 온몸이 금으로 굳어 가는 왕. 햇살 관이 달린 웃는 가면"""
    gd = M('#e0b050', .18, 1, 'metal', tile=1.6); s = uniform(tall=1.94, base='#e8e2d2', dark='#b89a5a', trim='#e0b050', hem=.12, gap=(.0, .06), chest='#d8c89a', pants='#b89a5a', shoes='#8a6a34', piping=True); s.skin(f'{out}/rhoden.webp', size=1024, tint=(.98, .80, .42)); o = center(s); v, f, u = lathe([(.112, -.17), (.124, -.10), (.126, .0), (.116, .08), (.084, .135), (.001, .150)], 26, lambda h, y: (.94, 1.0)); q = v[f][:, :, 2].mean(1) < .055; s.put(v + o, f[q], gd, u, 'head', crease=80); gmask(s, 1.06, True); breast(s, gd, M('#fff2c0', .2, 1, 'metal', tile=2), .022); [plate(s, e, 1.6, gd, M('#fff2c0', .2, 1, 'metal', tile=2), 5) for e in 'LR']; bracer(s, gd, gd, a=.30); greaves(s, gd, gd, .56); s.belt(BELT, gd, .06, .020, gd); s.cape(M('#f0ece0', .85, 0, 'plain', tile=2), 1.52, .02, .26, .70, z0=-.16, trim='#e0b050'); n = s.J('neck'); v, f, u = tube([(sin(t) * .185, n[1] - .05 - .05 * max(0, cos(t)), n[2] + cos(t) * .145) for t in np.linspace(0, 2 * pi, 29)], [.045 + .005 * sin(i * 2.1) for i in range(29)], 10, False); s.put(v, f, M('#f4f1ea', .95, 0, 'hair', tile=3), u, 'chest')
    r = np.random.RandomState(6)
    for i in range(34): a, y = r.uniform(0, 2 * pi), r.uniform(1.0, 1.45); d = nz(V(sin(a), r.uniform(-.2, .5), cos(a))); p = V(sin(a) * .17, y, cos(a) * .14); L = r.uniform(.05, .15); v, f, u = tube([p, p + d * L], [.018, .001], 5); s.put(v, f, gd, u, 'chest', crease=20)
    cast.hold(s, cast.sword(1.50, .105, .36, .44, M('#e8c878', .16, 1, 'metal', tile=1.6), gd, LEB, M('#fff2c0', .2, 0, glow=1.0)), 'wpnR'); s.meta = dict(lining=[.50, .36, .12]); s.slim = 17000; s.save(f'{out}/rhoden.json')


def auguste(out):
    """세계 1위 오귀스트 벨로아. 흰 연미 외투와 한쪽 어깨 망토, 은빛 세검"""
    g = M('#d8c078', .24, 1, 'metal', tile=3); wh = M('#eceef4', .3, .6, 'metal', tile=2); s = Person('c', 1.86); coat(s, '#eceaf0', '#c8c6d2', '#d8c078', None, hem=.40, gap=(.02, .18), chest='#2a2c44', collar='#2a2c44', cuff='#2a2c44'); s.skirt_weights(BELT - .02, .6); pants(s, '#eceaf0', '#c8c6d2', .42, '#1a1a24'); s.hairtex = strands('#8a8ca0', '#ccd0e0', '#ffffff'); s.skin(f'{out}/auguste.webp', iris=['#1a1040', '#5a3ab0', '#b08aff', '#f4eaff'], brow=['#9a9cb0', '#c4c8d8'], face=hairline('#a8aabc'), size=1536); s.belt(BELT, M('#2a2c44', .6, 0, 'leather', tile=4), .044, .014, g); [plate(s, e, .95, wh, g, 3) for e in 'R']; bracer(s, wh, g, 'R'); greaves(s, wh, g, .50); s.cape(M('#2a2c64', .85, 0, 'plain', tile=2), 1.48, .44, .20, .36, z0=-.13, trim='#d8c078')
    m = cast.Mesh(); v, f, u = tube([(-.10, 0, 0), (.09, 0, 0)], .014, 9); m.add(v, f, M('#2a2c44', .6, 0, 'leather', tile=6), u); v, f = loft([[(x, w, 0), (x, 0, w * .5), (x, -w, 0), (x, 0, -w * .5)] for x, w in ((.10, .014), (.60, .011), (1.15, .006), (1.24, .0008))]); m.add(v, f, M('#e8ecf4', .1, 1, 'metal', tile=2), None, crease=20); v, f, u = tube([(.12, 0, 0), (1.18, 0, 0)], .0040, 5); m.add(v, f, M('#c8a8ff', .2, 0, glow=1.0), u)
    for q in range(4): a0 = q * pi / 2; v, f, u = tube([(.11 - .20 * t, .075 * sin(pi * t) * cos(a0 + t), .075 * sin(pi * t) * sin(a0 + t)) for t in np.linspace(0, 1, 11)], .0055, 6); m.add(v, f, g, u)
    v, f, u = lathe([(.050, 0), (.046, .012), (.014, .018)], 18); m.add(move(v, rz(-90), (.09, 0, 0)), f, g, u); cast.hold(s, m, 'wpnR'); s.meta = dict(lining=[.16, .16, .38]); s.save(f'{out}/auguste.json')


def revolver():
    gm = M('#c8ccd6', .22, 1, 'metal', tile=3); dk = M('#2a2c34', .3, 1, 'metal', tile=3); m = cast.Mesh(); v, f, u = tube([(.06, .045, 0), (.34, .045, 0)], .016, 10); m.add(v, f, gm, u); v, f, u = tube([(.35, .045, 0), (.352, .045, 0)], .010, 8); m.add(v, f, M('#ff7a2a', .3, 0, glow=.9), u); v, f, u = tube([(.03, .038, 0), (.12, .038, 0)], .030, 12); m.add(v, f, dk, u, crease=30); v, f = box((.16, .040, .022), (.05, .012, 0), .005); m.add(v, f, gm, crease=30); v, f = box((.050, .12, .026), (-.02, -.045, 0), .008); m.add(move(v, rz(-14)), f, M('#5a2a1a', .5, 0, 'planks', tile=4), crease=30); v, f = box((.30, .010, .006), (.20, .066, 0), .002); m.add(v, f, dk, crease=30); return m


def maya(out):
    """세계 2위 마야 오르테가. 붉은 가죽 외투, 탄띠, 은빛 쌍권총"""
    g = M('#c8a050', .3, 1, 'metal', tile=3); rl = M('#7a1c1a', .5, 0, 'leather', tile=2); s = Person('a', 1.76); s.hairtex = strands('#0e0a0a', '#2a1c1a', '#6a4a3a'); recolor(s, '#8a2420', '#2a1614', '#c8a050', '#1c1a20'); s.skin(f'{out}/maya.webp', iris=['#1a1004', '#6a4a14', '#d8a040', '#fff0d0'], brow=['#1a1210', '#2a1e1a'], face=hairline('#1a1210'), size=1536, whole=True, tint=(.86, .70, .60)); breast(s, M('#2a2226', .5, .2, 'leather', tile=2), g, .010); s.belt(BELT, LEB, .05, .016, g); s.strap((.12, 1.44, .04), (-.15, 1.06, .10), LEB, .038, .016); bracer(s, rl, g); greaves(s, M('#2a2226', .5, .2, 'leather', tile=2), g, .50); [plate(s, e, .80, rl, g, 2) for e in 'LR']; s.skirt(rl, (BELT, .36), (.155, .135), .09, (58, 302), 10, 30, .012, 8)
    for i in range(11): t = i / 10; p = V(.12 - .27 * t, 1.42 - .36 * t, .125 + .035 * sin(pi * t)); v, f, u = tube([p + V(0, -.016, 0), p + V(0, .020, .004)], .0075, 6); s.put(v, f, g, u, 'chest')
    cast.hold(s, revolver(), 'wpnR'); cast.hold(s, revolver(), 'wpnL'); s.meta = dict(lining=[.42, .12, .10]); s.save(f'{out}/maya.json')


def saseo(out):
    """사서. 머리 대신 펼친 책, 등 뒤에 책을 든 여윈 팔 넷, 사람 키만 한 열쇠"""
    pap = M('#e4d8bc', .82, 0, 'plain', tile=2); lt = M('#2a3a30', .6, 0, 'leather', tile=2); g = M('#b8923e', .3, 1, 'metal', tile=2); ink = M('#0c0c12', .3); s = uniform(tall=1.96, base='#1c2822', dark='#101814', trim='#b8923e', hem=.06, gap=(.0, .04), chest='#24342a', pants='#101814', shoes='#0a0c0a', piping=True); s.skin(f'{out}/saseo.webp', size=1024, tint=(.62, .60, .52)); o = center(s) + V(0, .05, -.02); put = lambda v, f, m, u=None, **k: s.put(np.asarray(v) + o, f, m, u, 'head', **k); n = s.J('neck')
    v, f, u = tube([(0, -.24, -.01), (0, -.10, -.02)], [.045, .030], 9); put(v, f, ink, u)
    for e in (-1, 1):                                                                               # 펼친 책
        R_ = []; N = 9
        for i in range(N): t = i / (N - 1); x = e * .30 * t; z = .055 * sin(pi * min(1, t * 1.25)) + .02 - .11 * t; R_.append([(x, .20, z), (x, .20, z - .05 * (1 - .5 * t)), (x, -.20, z - .05 * (1 - .5 * t)), (x, -.20, z)])
        v, f = loft(R_); put(v, np.vstack([f, f[:, ::-1]]), pap, None, crease=40); v, f = loft([[(e * .33 * t, .225, -.045 - .115 * t), (e * .33 * t, .225, -.060 - .115 * t), (e * .33 * t, -.225, -.060 - .115 * t), (e * .33 * t, -.225, -.045 - .115 * t)] for t in (0, .5, 1)]); put(v, np.vstack([f, f[:, ::-1]]), lt, None, crease=30)
        for k in range(9): y = .150 - .036 * k; [put(*box((.10 if q else .08, .005, .004), (e * (.075 + .125 * q), y, .070 - .035 * q - (.03 * q)), .001)[:2], ink) for q in (0, 1)] if k not in (3, 4) else None
        v, f, u = ball((.046, .030, .012), (e * .135, .028, .058), 14); put(v, f, ink, u); v, f, u = ball((.020, .020, .010), (e * .135, .028, .070), 10); put(v, f, M('#7affc0', .2, 0, glow=1.0), u)
    v, f, u = tube([(0, .20, .0), (.02, .0, .072), (.0, -.20, .05), (.03, -.36, .10), (-.02, -.50, .08)], .010, 5, flat=(1.8, .3)); put(v, f, M('#8a1c24', .7, 0, 'cloth', tile=4), u)
    s.skirt(M('#1c2822', .9, 0, 'cloth', tile=2), (BELT, .02), (.170, .155), .16, (0, 360), 12, 40, .014, 9); s.belt(BELT, lt, .06, .020, g); s.cape(M('#16201a', .92, 0, 'cloth', tile=2), 1.50, .02, .22, .50, z0=-.14, trim='#b8923e'); [plate(s, e, 1.1, lt, g, 3) for e in 'LR']; bk = M('#b8b09a', .7, 0, 'rock', tile=4)
    for e in (-1, 1):
        for k in range(2):
            a = V(e * .10, 1.40 - .12 * k, -.16); b = a + V(e * .34, .22 - .30 * k, -.10); c = b + V(e * (.16 + .06 * k), .10 - .02 * k, .40); [s.put(*(lambda q: (q[0], q[1], bk, q[2]))(tube([p, q2], [.022, .016], 7)), 'chest', crease=80) for p, q2 in ((a, b), (b, c))]; v, f, u = ball((.03, .03, .03), tuple(b), 9); s.put(v, f, bk, u, 'chest')
            T = ry(e * -20) @ rx(-20); v, f = box((.22, .29, .07), (0, 0, 0), .008); s.put(move(v, T, c + V(0, .04, .04)), f, [lt, M('#5a1c20', .6, 0, 'leather', tile=2), M('#1c2c4a', .6, 0, 'leather', tile=2), M('#4a3a1c', .6, 0, 'leather', tile=2)][k * 2 + (e > 0)], None, 'chest', crease=30); v, f = box((.205, .27, .055), (0, 0, .01), .004); s.put(move(v, T, c + V(e * .012, .04, .045)), f, pap, None, 'chest', crease=30)
    m = cast.Mesh(); v, f, u = tube([(-.70, 0, 0), (1.10, 0, 0)], [.018, .024], 10); m.add(v, f, g, u); [m.add(*(lambda q: (q[0], q[1], g, q[2]))(tube([(1.10 + .17 + .17 * cos(a), .17 * sin(a), 0) for a in np.linspace(0, 2 * pi, 23)], .022, 8, False))) for _ in (0,)]; m.add(*(lambda q: (q[0], q[1], g, q[2]))(tube([(1.10 + .17 + .08 * cos(a), .08 * sin(a), 0) for a in np.linspace(0, 2 * pi, 17)], .012, 7, False)))
    for x, h in ((-.68, .20), (-.56, .14), (-.44, .20)): v, f = box((.060, h, .026), (x, -h / 2, 0), .006); m.add(v, f, g, crease=30)
    for i in range(7): a = -1.5 + .5 * i; q = V(1.27 + .19 * cos(a), .19 * sin(a), 0); v, f, u = tube([q, q + V(cos(a), sin(a), 0) * (.16 if i % 2 else .24)], [.020, .001], 6); m.add(v, f, M('#7affc0', .3, 0, glow=.8) if i == 3 else g, u)
    cast.hold(s, m, 'wpnR'); s.meta = dict(lining=[.10, .16, .12]); s.slim = 16000; s.save(f'{out}/saseo.json')


def first(out):
    """책의 첫 주인. 흰 도포에 먹물이 번진 소매, 허리까지 오는 검은 머리, 반쪽짜리 검은 책과 먹물 칼"""
    ink = M('#08080c', .10, .1, 'plain', tile=1); s = Person('c', 1.88); c = coat(s, '#e6e2d8', '#c8c2b4', None, None, hem=.12, gap=(.0, .05), tails=False, piping=False, chest='#f0ece2', collar='#1a1a20', cuff='#0c0c12'); n = np.sin(c.y * 21 + c.x * 9) * np.sin(c.x * 17 - c.y * 13); c.fill('#101016', c.M & (np.abs(c.x) > .42) & (n > -.35)); c.fill('#16161c', c.M & (c.y < .34) & (n > .15)); s.skirt_weights(BELT - .02, .5); pants(s, '#d8d2c4', '#c8c2b4', .4, '#14141a'); s.hairtex = strands('#050508', '#16161e', '#4a4a5c'); s.skin(f'{out}/first.webp', iris=['#000000', '#1a1a22', '#5a5a6c', '#d8d8e4'], brow=['#0a0a10', '#1a1a22'], face=hairline('#0a0a10'), tint=(.98, .94, .94), size=1536); longhair(s, M('#0c0c12', .5, 0, 'hair', tile=4), .74, 34, y=.03, w=.016, spread=.85); s.belt(BELT + .02, M('#1a1a20', .7, 0, 'cloth', tile=3), .07, .012, ink)
    for e in 'LR': s.limb('fore' + e, 'hand' + e, (.05, .92), lambda t, h: .040 + .110 * t ** 1.4 * (1 + .5 * max(0, -cos(h))), M('#e6e2d8', .9, 0, 'cloth', tile=3) if e == 'L' else M('#14141a', .7, 0, 'cloth', tile=3), nt=7, nth=20, far=.45, bone='fore' + e)
    s.skirt(M('#e6e2d8', .9, 0, 'cloth', tile=3), (BELT, .10), (.150, .130), .12, (22, 338), 11, 36, .012, 9, hem=lambda h: -.05 * abs(sin(radians(h * 2.3)))); s.cape(M('#101016', .9, 0, 'cloth', tile=2), 1.46, .04, .18, .46, z0=-.13)
    m = cast.Mesh(); pap = M('#d8ccb0', .85, 0, 'plain', tile=3); lt = M('#0c0c12', .4, 0, 'leather', tile=3)               # 왼손의 찢어진 책
    v, f = box((.30, .032, .21), (.10, .05, 0), .004); m.add(v, f, lt, crease=30); v, f = box((.28, .050, .195), (.105, .088, 0), .003); m.add(v, f, pap, crease=30); r = np.random.RandomState(3)
    for i in range(12): z = -.095 + .017 * i; L = r.uniform(.02, .07); v = np.array([(-.036, .07, z), (-.036, .11, z), (-.036 - L, .09, z + .006), (-.036, .09, z + .016)]); m.add(v, np.array([(0, 2, 1), (0, 1, 2), (1, 2, 3), (1, 3, 2)]), pap, None, crease=10)
    v, f = box((.02, .005, .12), (.12, .117, 0), .001); m.add(v, f, M('#ff3a2a', .3, 0, glow=.9), crease=30); cast.hold(s, m, 'wpnL')
    m = cast.Mesh(); P = []; N = 21
    for i in range(N): t = i / (N - 1); x = -.10 + 1.55 * t; w = .034 * (1 + .35 * sin(t * 17)) * (1 - t) ** .6 + .002; y = .03 * sin(t * 5.0); P.append([(x, y + w, 0), (x, y, .010 * (1 - t) + .001), (x, y - w, 0), (x, y, -.010 * (1 - t) - .001)])
    v, f = loft(P); m.add(v, f, ink, None, crease=30); v, f, u = tube([(p[0][0], (p[0][1] + p[2][1]) / 2, .011) for p in P[3:-2]], .0045, 5); m.add(v, f, M('#ff3a2a', .3, 0, glow=1.0), u); cast.hold(s, m, 'wpnR'); s.meta = dict(lining=[.10, .10, .12]); s.save(f'{out}/first.json')


def boy(out):
    """아이. 해진 솜저고리, 헝클어진 머리"""
    s = Person('c', 1.30); coat(s, '#8a7a66', '#5a4e42', None, None, hem=.52, gap=(.0, .05), tails=False, piping=False, chest='#9a8a74', collar='#e0d8c8', cuff='#5a4e42'); s.skirt_weights(BELT - .02, .6); pants(s, '#a89a86', '#8a7c6a', .4, '#4a3a2c'); s.hairtex = strands('#0a0808', '#1c1614', '#4a3c36'); s.skin(f'{out}/boy.webp', iris=['#0c0806', '#3a2618', '#7a5638', '#e8d8c8'], brow=['#1a1210', '#2a1e1a'], face=hairline('#1a1210'), tint=(1.0, .95, .92), size=1024); s.belt(BELT * .74, M('#5a4e42', .8, 0, 'cloth', tile=3), .04, .010, LEB) if False else None; s.meta = dict(lining=[.3, .26, .2]); s.save(f'{out}/boy.json')


CAST = dict(dowun0=dowun0, dowun=dowun, yuna=yuna, mata=mata, ghoul=ghoul, boneman=boneman, headless=headless, dokk=dokk, jeok=lambda o: dokk(o, 'jeok', True), lost=lost, burden=burden, agent=agent, gubaek=gubaek, elf=elf, silvaen=silvaen, inkman=inkman, scribe=scribe, irae=irae, mangeun=mangeun, kain=kain, kallen=kallen, sworn=sworn, rhoden=rhoden, auguste=auguste, maya=maya, saseo=saseo, first=first, boy=boy, drown=drown, drowncap=lambda o: drown(o, 'drowncap', True))
if __name__ == '__main__': [CAST[n](sys.argv[1]) for n in sys.argv[2:] or CAST]
