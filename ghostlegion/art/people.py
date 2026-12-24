"""「고스트 레기온」 인물. python people.py 출력폴더 이름...  (../../game3d/art 의 도구를 쓴다)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game3d/art'))
import numpy as np, anime, cast, forge
from PIL import Image
from numpy import sin, cos, pi, radians
from anime import Person, strands
from forge import M, tube, box, ball, lathe, move, grid, rgb, loft
from rig import B, NB, nz, V, axis, frame, ry, rx, rz
from people2 import coat, plate, greaves, bracer, hairline, stubble, both, AGE, STEEL, LEB, BELT, sm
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


def dokk(out, name='dokk', boss=False):
    """도깨비 졸개 / 도깨비 왕 적귀"""
    col = '#4a6470' if not boss else '#8a2a22'; sk = M(col, .55, 0, 'leather', tile=2); s = uniform(tall=1.84, base=col, dark=col, trim=None, hem=.92, gap=(.02, .1), chest=col, pants='#2a2420', shoes='#1e1a18', sleeve=col, piping=False); s.skin(f'{out}/{name}.webp', size=512, tint=(.44, .56, .62) if not boss else (.66, .26, .22)); o = center(s); K = 1.12; put = lambda v, f, m, u=None, **q: s.put(np.asarray(v) * K + o, f, m, u, 'head', **q); hr = M('#17131a' if not boss else '#e4dcd0', .85, 0, 'hair', tile=4); eye = M('#ffd23a' if not boss else '#fff2b0', .3, 0, glow=1.0)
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
    else: cast.hold(s, bangmangi(.82, .95), 'wpnR')
    s.meta = dict(lining=[.2, .12, .10]); s.slim = 9000 if not boss else 14000; s.save(f'{out}/{name}.json')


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


CAST = dict(dowun0=dowun0, dowun=dowun, yuna=yuna, mata=mata, ghoul=ghoul, boneman=boneman, headless=headless, dokk=dokk, jeok=lambda o: dokk(o, 'jeok', True), lost=lost, burden=burden, agent=agent, gubaek=gubaek)
if __name__ == '__main__': [CAST[n](sys.argv[1]) for n in sys.argv[2:] or CAST]
