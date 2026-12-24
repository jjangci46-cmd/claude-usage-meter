"""「막차의 주인」 인물. python people.py 출력폴더 이름...  (../../game3d/art 의 도구를 쓴다)"""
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
BLK = M('#1b1c20', .6, 0, 'leather', tile=2.5); GUN = M('#4a4e58', .32, 1, 'metal', tile=1.6); BONE = M('#e8dcc4', .5, 0, 'rock', tile=4); BRASS = M('#c79a45', .28, 1, 'metal', tile=3); LAMP = M('#ffd27a', .3, 0, glow=1.0)
TEAL, IVORY, AMBER, HIVIS, SILVER = '#12504e', '#e9e2d0', '#f0a52c', '#f0641e', '#dfe3e6'


def pants(s, a, b=None, y=.5, shoes='#1a1a20'):
    p = s.paint('bottoms', 768, 768); p.fill(a); b and p.fill(b, p.y < y); p.f = np.clip(p.f, .5, 1.7); h = s.paint('shoes', 256, 256); h.fill(shoes); h.f = np.clip(h.f, .45, 1.8); return s


def vest(c, col=HIVIS, band=SILVER, low=.95, top=1.43):
    """야광 조끼: 가로 두 줄, 어깨끈 두 줄의 반사띠"""
    m = c.M & (c.ax < .175) & (c.y > low) & (c.y < top + .06); c.fill(col, m); c.fill('#2b2d33', m & (c.ax < .006) & (c.z > 0))
    for y in (1.02, 1.16): c.fill(band, m & (np.abs(c.y - y) < .024))
    c.fill(band, m & (np.abs(c.ax - .098) < .020) & (c.y > 1.16)); return c


def headlamp(s, col='#2b2d33', on=True):
    """이마에 두른 끈과 전등"""
    e = (s.eyes['L'] + s.eyes['R']) / 2; c = V(0, e[1] + .078, e[2] - .070); v, f, u = tube([c + V(sin(a) * .103, .020 * cos(a), cos(a) * .116) for a in np.linspace(0, 2 * pi, 41)], .0105, 7, cap=False, flat=(.55, 1.5)); s.put(v, f, M(col, .8, 0, 'cloth', tile=5), u, 'head')
    v, f, u = lathe([(.001, .030), (.018, .030), (.024, .024), (.026, 0), (.024, -.006)], 16); s.put(move(v, rx(90), c + V(0, .020, .118)), f, M('#3a3d45', .4, .5, 'metal', tile=3), u, 'head', crease=40); v, f, u = lathe([(.001, .034), (.016, .032), (.017, .028)], 14); s.put(move(v, rx(90), c + V(0, .020, .118)), f, M('#fff1cc', .2, 0, glow=1.0) if on else M('#c8c8c8', .2), u, 'head'); return s


def lantern(s, at, k=1.0):
    """허리에 매단 작은 등"""
    o = V(*at); br = BRASS
    for r, y, h in ((.026, .050, .010), (.030, -.040, .012)): v, f, u = lathe([(.001, h), (r * k * .7, h), (r * k, 0), (r * k, -.004), (.001, -.004)], 12); s.put(move(v, None, o + V(0, y * k, 0)), f, br, u, 'hips', crease=40)
    v, f, u = ball((.020 * k, .040 * k, .020 * k), (0, 0, 0), 12); s.put(move(v, None, o), f, LAMP, u, 'hips')
    for i in range(4): a = pi / 2 * i + .4; v, f, u = tube([o + V(sin(a) * .026 * k, -.036 * k, cos(a) * .026 * k), o + V(sin(a) * .025 * k, .048 * k, cos(a) * .025 * k)], .0028, 5); s.put(v, f, br, u, 'hips')
    v, f, u = tube([o + V(sin(a) * .020, .058 * k + .022 * cos(a) + .02, 0) for a in np.linspace(-pi, pi, 13)], .0028, 5, cap=False); s.put(v, f, br, u, 'hips'); return s


def dawn0(out):
    """윤새벽, 야간 선로 점검원. 남색 작업복에 주황 야광 조끼, 이마에 전등"""
    s = Person('c', 1.72); c = coat(s, '#39455c', '#2b3447', None, '#2b2d33', hem=.86, gap=(.0, .012), tails=False, piping=False, chest='#39455c', collar='#2b3447', cuff='#2b3447'); vest(c); c.fill(SILVER, c.M & (np.abs(c.ax - .46) < .020)); s.skirt_weights(BELT - .06, .70); pants(s, '#39455c', '#323d52', .3, '#3a2c22'); p = s.paint('bottoms', 768, 768); p.fill(SILVER, np.abs(p.y - .34) < .024)
    s.hairtex = strands('#4a3524', '#7a5a3c', '#b8946a'); s.skin(f'{out}/dawn0.webp', face=hairline('#5a4230'), iris=['#2a1a0c', '#6a4420', '#b0803c', '#f4e0b0'], brow=['#4a3524', '#6e5238'], lash=['#2a1e16', '#3e2e22', '#5a4434'], angry=.0); headlamp(s); s.belt(BELT - .03, BLK, .034, .008, GUN); s.pouch(-.17, .92, .06, M('#3a3328', .8, 0, 'cloth', tile=3), yaw=-75); s.pouch(.17, .92, .05, M('#3a3328', .8, 0, 'cloth', tile=3), yaw=75); s.meta = dict(lining=[.16, .18, .22]); s.save(f'{out}/dawn0.json')


def dawn(out):
    """막차에 오른 새벽. 상아색 승무원 외투, 청록 어깨 망토, 호박색 단과 허리의 등"""
    s = Person('c', 1.80); c = coat(s, IVORY, TEAL, AMBER, None, hem=.52, gap=(.02, .15), back=.03, piping=False, chest='#f6f1e4', collar=TEAL, cuff=TEAL); y, ax = c.y, c.ax; B0 = c.M & (ax < .175)
    c.fill(TEAL, B0 & (ax > .128) & (y > BELT)); c.fill(AMBER, B0 & (np.abs(ax - .124) < .0045) & (y > BELT)); [c.fill('#c79a45', B0 & (c.z > 0) & (np.hypot(ax - .058, y - q) < .0125)) for q in (1.02, 1.10, 1.18, 1.26, 1.34)]; c.fill(AMBER, c.M & (np.abs(ax - .580) < .006)); c.fill('#d8cfb8', B0 & (ax < .0035) & (c.z > 0) & (y > BELT))
    s.skirt_weights(BELT - .01, .6); pants(s, '#1d3a40', '#15292e', .52, '#3a2a1e'); s.hairtex = strands('#5a3f28', '#b08a58', '#fff0c8'); s.skin(f'{out}/dawn.webp', face=hairline('#7a5a3a'), iris=['#4a1e04', '#c86a0c', '#ffb83a', '#fff4c8'], brow=['#5a4028', '#8a6844'], lash=['#2a1c12', '#443020', '#6a4c34'], angry=.42)
    te = M(TEAL, .85, 0, 'plain', tile=2); n = s.J('neck'); a = s.J('armL')                          # 왼쪽 어깨만 덮는 짧은 망토
    nt, nh = 9, 22; v, uv, col = [], [], []
    for i in range(nt):
        t = i / (nt - 1)
        for j in range(nh): b = radians(8 + 172 * j / (nh - 1)); r = .104 + .118 * t + .010 * sin(b * 7) * t; v.append((.034 + sin(b) * r * 1.22 + .028 * t, n[1] - .030 - .305 * t ** 1.10 + .030 * sin(b) * (1 - t), n[2] - .006 + cos(b) * r)); uv.append((b * .16, t * .3)); col.append(rgb(AMBER) * 1.1 if .90 < t < .99 or (t > .80 and False) else rgb(TEAL) * (1 + .10 * sin(b * 9)))
    v = np.array(v); F = grid(nt, nh); q = len(v); col = np.array(col); w = s.mix([('chest', .55), ('armL', .30), ('clavL', .15)], q); F = F if np.cross(v[F[40][1]] - v[F[40][0]], v[F[40][2]] - v[F[40][0]]) @ (v[F[40][0]] - V(0, v[F[40][0]][1], 0)) > 0 else F[:, ::-1]; s.put(np.vstack([v, v * V(.96, 1, .96)]), np.vstack([F, F[:, ::-1] + q]), M('#ffffff', .85, 0, 'plain', tile=2), np.vstack([uv, uv]), w=np.vstack([w, w]), col=np.vstack([col, col * .6]), crease=80)
    v, f, u = tube([n + V(sin(b) * .098, -.026 + .012 * cos(b), cos(b) * .088) for b in np.linspace(0, 2 * pi, 33)], .0095, 7, cap=False); s.put(v, f, M(AMBER, .5, .2, 'plain', tile=3), u, w=s.mix([('chest', .8), ('neck', .2)], len(v))); v, f, u = lathe([(.001, .008), (.016, .006), (.019, 0), (.001, 0)], 16); s.put(move(v, rx(90), n + V(0, -.040, .094)), f, BRASS, u, 'chest', crease=40)
    bracer(s, M('#5a3a22', .6, 0, 'leather', tile=2.5), BRASS, a=.46); greaves(s, M('#5a3a22', .6, 0, 'leather', tile=2.5), BRASS, .40); s.belt(BELT, M('#5a3a22', .6, 0, 'leather', tile=2.5), .040, .012, BRASS); lantern(s, (-.205, .880, .045), 1.15); s.pouch(.178, .955, .044, M('#5a3a22', .6, 0, 'leather', tile=2.5), yaw=78); s.meta = dict(lining=[.95, .52, .12]); s.save(f'{out}/dawn.json')


def recolor(s, tops, dark, accent, bottoms):
    """'a' 몸의 원래 옷에 새 색을 입힌다"""
    im = np.asarray(s.P_['tops'][0]['im'], float) / 255; l = im[..., :3] @ [.3, .59, .11]; blue = (im[..., 2] > im[..., 0] + .05); dk = l < .30; o = im.copy(); o[..., :3] = rgb(tops) * (l / .93)[..., None] ** 1.2; o[dk, :3] = rgb(dark) * (l[dk] / .12)[:, None].clip(.5, 2); o[blue, :3] = rgb(accent) * (l[blue] / .33)[:, None].clip(.6, 1.7); s.edit['tops'] = Image.fromarray((o.clip(0, 1) * 255).astype(np.uint8), 'RGBA')
    im = np.asarray(s.P_['bottoms'][0]['im'], float) / 255; l = im[..., :3] @ [.3, .59, .11]; o = im.copy(); o[..., :3] = rgb(bottoms) * (l / .20)[..., None].clip(.5, 1.9); s.edit['bottoms'] = Image.fromarray((o.clip(0, 1) * 255).astype(np.uint8), 'RGBA'); s.neckkeep = True; return s


def seul(out):
    """이슬, 구급대원. 검푸른 머리, 박하색 옷, 등에 멘 구급 상자"""
    s = Person('a', 1.62); s.hairtex = strands('#141c2c', '#2c4464', '#7ab0c8'); recolor(s, '#a8e0cc', '#24384a', '#f0641e', '#24384a'); s.skin(f'{out}/seul.webp', iris=['#0c2a30', '#1a7078', '#58c8c0', '#e4fff8'], brow=['#1a2434', '#34465c'], face=hairline('#1a2434'), size=1536, whole=True); headlamp(s, '#f0641e')
    v, f = box((.27, .30, .13), (0, 1.22, -.175), .025); s.put(v, f, M('#f4f4ee', .5, 0, 'plain', tile=2), None, 'chest', crease=30); v, f = box((.275, .045, .135), (0, 1.22, -.175), .02); s.put(v, f, M('#f0641e', .5, 0, 'plain', tile=2), None, 'chest', crease=30)
    s.meta = dict(lining=[.4, .6, .55]); s.save(f'{out}/seul.json')


def ban(out):
    """오 반장. 노란 안전모, 겨자색 작업 점퍼, 손에는 쇠지레"""
    s = Person('c', 1.78, drop=anime.HEAD if hasattr(anime, 'HEAD') else ()) if False else Person('c', 1.78); c = coat(s, '#a8803a', '#6a5024', None, '#2a2a1e', hem=.80, gap=(.0, .04), tails=False, piping=False, chest='#33363e', collar='#6a5024', cuff='#6a5024'); c.fill(SILVER, c.M & (c.ax < .18) & (np.abs(c.y - 1.12) < .024)); c.fill(SILVER, c.M & (np.abs(c.ax - .46) < .022)); s.skirt_weights(BELT - .04, .62); pants(s, '#3c4048', '#33363e', .48, '#4a3420'); s.hairtex = strands('#55555c', '#8a8a92', '#c8c8d0')
    s.skin(f'{out}/ban.webp', iris=['#1a1612', '#4a3c30', '#8a7864', '#e8e0d0'], brow=['#4a4a50', '#7a7a82'], face=hairline('#55555c', both(AGE, stubble('#6a6a72', 1.1))), angry=.25, tint=(.96, .89, .82), size=1536)
    e = (s.eyes['L'] + s.eyes['R']) / 2; o = V(0, e[1] + .062, e[2] - .072); yl = M('#f2c21e', .3, 0, 'plain', tile=2); v, f, u = lathe([(.138, -.004), (.144, .012), (.140, .050), (.122, .092), (.082, .124), (.034, .136), (.001, .138)], 30, lambda h, y: (1.0, 1.10)); s.put(v + o, f, yl, u, 'head', crease=70); s.put(v * V(.96, .96, .96) + o, f[:, ::-1], M('#6a5410', .8), u, 'head')
    v, f = loft([[(sin(a) * r, y, cos(a) * r * 1.12) for a in np.linspace(-1.15, 1.15, 17)] for r, y in ((.140, .004), (.182, -.012))], False, (False, False)); s.put(np.vstack([v, v - V(0, .006, 0)]) + o, np.vstack([f, f[:, ::-1] + len(v)]), yl, None, 'head')
    for x in (-.034, 0, .034): v, f, u = tube([(x, .062 + .076 * cos(q) - .004, sin(q) * .142) for q in np.linspace(-1.2, 1.2, 15)], .0055, 6); s.put(v + o, f, yl, u, 'head')
    s.belt(BELT, M('#5a3a22', .6, 0, 'leather', tile=2.5), .05, .012, GUN); s.pouch(.17, .95, .055, M('#5a3a22', .6, 0, 'leather', tile=2.5), yaw=75); m = cast.Mesh(); v, f, u = tube([(-.30, 0, 0), (.50, 0, 0), (.60, .014, 0), (.66, .060, 0), (.655, .110, 0)], [.014, .014, .014, .014, .010], 8, flat=(1, 1.1)); m.add(v, f, M('#b03a26', .45, .4, 'metal', tile=2), u); cast.hold(s, m, 'wpnR'); s.meta = dict(lining=[.2, .2, .15]); s.save(f'{out}/ban.json')


def punch(out):
    """검표원. 푸른 녹이 슨 놋쇠 몸, 눈 대신 세로로 긴 빛 구멍 하나, 챙 달린 승무원 모자"""
    ver = M('#3f7a6c', .42, .8, 'metal', tile=1.6); br = M('#b98a3e', .30, 1, 'metal', tile=2.4); por = M('#efe8da', .24, 0, 'plain', tile=1); grn = M('#8affc4', .3, 0, glow=1.0); dk = M('#17302e', .6, .2, 'leather', tile=2)
    s = uniform(tall=1.86, base='#1f4a44', dark='#12302c', trim='#b98a3e', hem=.16, gap=(.01, .10), chest='#e6dcc6', pants='#12302c', shoes='#1a1410'); s.skin(f'{out}/punch.webp', size=1024); breast(s, ver, br, .012); s.cuirass(br, br, .008, (1.06, 1.20), True, .010); [plate(s, e, 1.05, ver, br, 6) for e in 'LR']; bracer(s, br, br); greaves(s, ver, br, .50); s.belt(BELT, dk, .05, .016, br); c = center(s); put = lambda v, f, m, u=None, **k: s.put(np.asarray(v) + c, f, m, u, 'head', **k)
    v, f, u = lathe([(.050, -.165), (.074, -.140), (.098, -.095), (.110, -.040), (.112, .020), (.106, .070), (.090, .100), (.001, .110)], 28, lambda h, y: (.90, 1.10)); put(v, f, por, u, crease=70)                       # 매끈한 도자기 얼굴
    v, f = box((.018, .150, .012), (0, -.010, .122), .005); put(v, f, grn, None, crease=30); v, f = loft([[(sin(a) * r * .9, y, cos(a) * r * 1.12) for a in np.linspace(-.30, .30, 7)] for r, y in ((.114, .075), (.118, .0), (.108, -.090))], False, (False, False))
    for e in (-1, 1): v, f, u = tube([(e * .030, .072, .117), (e * .034, 0, .120), (e * .030, -.088, .110)], .0045, 6); put(v, f, br, u); v, f, u = lathe([(.001, .010), (.030, .010), (.034, 0), (.001, 0)], 16); put(move(v, rz(-90 * e), (e * .100, -.005, 0)), f, br, u, crease=40)
    v, f, u = lathe([(.112, .058), (.122, .064), (.120, .100), (.142, .140), (.140, .158), (.090, .172), (.001, .176)], 32, lambda h, y: (.96, 1.08 + .10 * max(0, y - .10) / .07 * cos(h))); put(v, f, M('#12302c', .8, 0, 'plain', tile=2), u, crease=50); v, f, u = lathe([(.121, .064), (.1235, .070), (.1235, .092), (.121, .098)], 32, lambda h, y: (.97, 1.09)); put(v, f, br, u)
    v, f = loft([[(sin(a) * r * .98, y - .030 * (r - .12) / .05 * cos(a) ** 2, cos(a) * r * 1.12) for a in np.linspace(-1.05, 1.05, 17)] for r, y in ((.120, .066), (.176, .058))], False, (False, False)); put(np.vstack([v, v - V(0, .005, 0)]), np.vstack([f, f[:, ::-1] + len(v)]), M('#0c1c1a', .18, .1, 'plain', tile=1)); v, f, u = lathe([(.001, .010), (.020, .008), (.024, 0), (.001, 0)], 18); put(move(v, rx(80), (0, .118, .140)), f, br, u, crease=40)
    s.cape(M('#1f4a44', .85, 0, 'plain', tile=2), 1.50, .30, .17, .34, z0=-.15, trim='#b98a3e')
    m = cast.Mesh(); L = 1.22; P = []; n = 41                                                        # 표에 구멍을 뚫듯 날에 네모 홈이 파인 긴 칼
    for i in range(n): t = i / (n - 1); x = .12 + L * t; w = .030 * (1 - .20 * t) * max(.03, 1 - max(0, (t - .93) / .07) ** 1.4); hole = (i % 8 in (4, 5)) and .12 < t < .82; P.append([(x, w * (.35 if hole else 1), .0008), (x, 0, .0065), (x, -w, .0008), (x, -w, -.0008), (x, 0, -.0065), (x, w * (.35 if hole else 1), -.0008)])
    v, f = loft(P); m.add(v, f, M('#d8dcd4', .2, 1, 'metal', tile=2), None, crease=20); v, f, u = tube([(.13 + L * .9 * t, .001, 0) for t in np.linspace(0, 1, 9)], .0052, 5, flat=(1, 1.6)); m.add(v, f, grn, u); v, f, u = tube([(-.17, 0, 0), (.09, 0, 0)], .015, 10); m.add(v, f, dk, u); v, f, u = lathe([(.001, .008), (.058, .010), (.064, 0), (.058, -.010), (.001, -.008)], 20); m.add(move(v, rz(90), (.10, 0, 0)), f, br, u, crease=40); v, f, u = ball((.022, .022, .022), (-.185, 0, 0), 12); m.add(v, f, br, u)
    cast.hold(s, m, 'wpnR'); s.meta = dict(lining=[.72, .52, .22]); s.slim = 14000; s.save(f'{out}/punch.json')


def usher(out):
    """승무원 인형. 금 간 도자기 얼굴에 빛 구멍 둘, 손에는 붉은 신호봉"""
    por = M('#e6ddcc', .3, 0, 'plain', tile=1); dk = M('#2a2f45', .8, 0, 'plain', tile=2); s = uniform(tall=1.78, base='#3a4266', dark='#262b45', trim='#a8adb8', hem=.80, gap=(.0, .05), chest='#d8d2c4', pants='#262b45', shoes='#15151a', tails=False); s.skin(f'{out}/usher.webp', size=512); s.belt(BELT, BLK, .040, .012, GUN); c = center(s); put = lambda v, f, m, u=None, **k: s.put(np.asarray(v) + c, f, m, u, 'head', **k)
    v, f, u = lathe([(.044, -.165), (.066, -.140), (.092, -.095), (.106, -.040), (.110, .020), (.104, .070), (.088, .100), (.001, .110)], 24, lambda h, y: (.92, 1.08)); put(v, f, por, u, crease=70)
    for e in (-1, 1): v, f, u = ball((.020, .013, .008), (e * .042, .012, .112), 12); put(v, f, M('#ffb24a', .3, 0, glow=1.0), u); v, f, u = lathe([(.001, .006), (.016, .005), (.018, 0)], 12); put(move(v, rx(84), (e * .058, -.046, .100)), f, M('#d87a6a', .5), u)
    v, f, u = tube([(sin(a) * .040, -.078 - .008 * cos(a * 1.6), .102 + .008 * cos(a)) for a in np.linspace(-.8, .8, 7)], .0034, 5); put(v, f, DARK, u)
    for P in ([(.02, .098, .092), (.032, .060, .106), (.020, .030, .115), (.036, .0, .112)], [(.032, .060, .106), (.058, .046, .098)]): v, f, u = tube(P, .0022, 4); put(v, f, DARK, u)          # 금
    v, f, u = lathe([(.110, .052), (.120, .058), (.121, .092), (.126, .108), (.112, .126), (.001, .132)], 26, lambda h, y: (.96, 1.08)); put(v, f, dk, u, crease=40); v, f, u = lathe([(.1195, .060), (.1225, .066), (.1225, .082), (.1195, .088)], 26, lambda h, y: (.97, 1.09)); put(v, f, M('#c23a2a', .6, 0, 'cloth', tile=4), u)
    v, f = loft([[(sin(a) * r * .98, y - .024 * (r - .12) / .05 * cos(a) ** 2, cos(a) * r * 1.10) for a in np.linspace(-1.0, 1.0, 15)] for r, y in ((.118, .060), (.166, .052))], False, (False, False)); put(np.vstack([v, v - V(0, .005, 0)]), np.vstack([f, f[:, ::-1] + len(v)]), BLK)
    m = cast.Mesh(); v, f, u = tube([(-.14, 0, 0), (.12, 0, 0)], .017, 10); m.add(v, f, BLK, u); v, f, u = tube([(.12, 0, 0), (.16, 0, 0), (.78, 0, 0), (.84, 0, 0)], [.022, .026, .022, .008], 12); m.add(v, f, M('#ff4a3a', .3, 0, glow=.85), u, crease=40); v, f, u = lathe([(.001, .012), (.034, .012), (.036, 0), (.034, -.012), (.001, -.012)], 14); m.add(move(v, rz(90), (.12, 0, 0)), f, GUN, u, crease=30)
    cast.hold(s, m, 'wpnR'); s.meta = dict(lining=[.5, .16, .14]); s.slim = 9000; s.save(f'{out}/usher.json')


def muzzle(s, fur, k, snout, nose, ear, er, eye, teeth=True, whisk=True, belly=None):
    """쥐와 두더지의 머리: 앞으로 길게 뻗은 주둥이, 둥근 귀"""
    c = center(s); put = lambda v, f, m, u=None, **q: s.put(np.asarray(v) * k + c, f, m, u, 'head', **q); lt = belly or fur; R_ = []
    for z, w, h, y in ((-.150, .030, .030, -.010), (-.120, .088, .092, .0), (-.060, .118, .120, .004), (.010, .116, .114, .0), (.070, .092, .086, -.012), (.120, .064, .056, -.030), (.120 + snout * .5, .046, .038, -.042), (.120 + snout, .026, .022, -.044), (.128 + snout, .006, .006, -.044)): R_.append([(sin(a) * w, y + cos(a) * h, z) for a in np.linspace(0, 2 * pi, 22, endpoint=False)])
    v, f = loft(R_, True, (True, True)); f = f if np.cross(v[f[60][1]] - v[f[60][0]], v[f[60][2]] - v[f[60][0]]) @ (v[f[60]].mean(0) * V(1, 1, 0)) > 0 else f[:, ::-1]; put(v, f, fur, v[:, [0, 2]] * 1.0, crease=80); v, f, u = lathe([(.044, -.24), (.070, -.19), (.090, -.12), (.092, -.06)], 22); put(v, f, fur, u, crease=80)
    v, f, u = ball((.026, .020, .018), (0, -.036, .130 + snout), 12); put(v, f, nose, u)
    for e in (-1, 1):
        v, f, u = ball((.013, .015, .012), (e * .062, .020, .098), 10); put(v, f, eye, u); q = V(e * er * .86, .100, -.030); T = ry(e * 28) @ rx(-14); v, f, u = lathe([(.001, .006), (ear * .5, .010), (ear, .004), (ear * .98, -.004), (.001, -.002)], 20); put(move(v, T @ rx(90), q), f, fur, u, crease=60); v, f, u = lathe([(.001, .001), (ear * .45, .003), (ear * .74, .010)], 18); put(move(v, T @ rx(90), q + T @ V(0, 0, .006)), f, M('#d8989a', .7, 0, 'plain', tile=2), u)
        if teeth: v, f = box((.014, .034, .006), (e * .0085, -.078, .112 + snout), .003); put(v, f, BONE)
        if whisk:
            for i in range(3): p = V(e * .026, -.044 + .008 * i, .105 + snout); v, f, u = tube([p, p + V(e * .07, .010 * (i - 1), -.01), p + V(e * .13, .020 * (i - 1) - .02, -.04)], [.0018, .0014, .0004], 4); put(v, f, M('#d8d4cc', .5), u)
    return s


def tail(s, mat, L=.9, r=.026, up=.10):
    p = [V(0, .93 - .10 * t - .42 * t ** 1.4 + up * t * t * 2.2, -.12 - L * t * .82) + V(.09 * sin(t * 5), 0, 0) for t in np.linspace(0, 1, 13)]; v, f, u = tube(p, [r * (1 - t) ** .8 + .003 for t in np.linspace(0, 1, 13)], 8); s.put(v, f, mat, u, 'hips', crease=80); return s


def rat(out):
    """굴쥐. 어디서 주웠는지 야광 조끼를 걸쳤고, 선로 못을 갈아 만든 칼을 쥐었다"""
    fur = M('#77706c', .95, 0, 'hair', tile=3.5); s = uniform(tall=1.80, base='#77706c', dark='#5a5450', trim=None, hem=.92, gap=(.0, .05), chest='#a8a09a', pants='#4c4a50', shoes='#5a4440', sleeve='#77706c', piping=False); vest(s.coat, '#d8a01e', '#c8ccc8'); c = s.coat; c.c *= (1 - .35 * (np.sin(c.y * 61 + c.x * 37) * np.sin(c.x * 71 - c.y * 23) > .45))[..., None]; s.skin(f'{out}/rat.webp', size=512, tint=(.72, .58, .56), whole=False); muzzle(s, fur, 1.12, .120, M('#d87a80', .5), .068, .100, M('#ff5a2a', .3, 0, glow=1.0)); tail(s, M('#c08a8a', .7, 0, 'leather', tile=3))
    [s.limb('fore' + e, 'hand' + e, (-.02, .94), .020, fur, nt=6, nth=14, far=.2, bone='fore' + e) for e in 'LR']; s.belt(BELT, LEB, .045, .012, GUN); m = cast.Mesh(); v, f, u = tube([(-.10, 0, 0), (.07, 0, 0)], .016, 8); m.add(v, f, M('#c23a2a', .8, 0, 'cloth', tile=5), u); v, f, u = tube([(.06, 0, 0), (.30, 0, 0), (.44, .010, 0), (.52, .030, 0)], [.018, .017, .012, .001], 4, flat=(1.3, .7)); m.add(v, f, M('#8a5a42', .55, .8, 'metal', tile=2), u, crease=20); cast.hold(s, m, 'wpnR'); s.meta = dict(lining=[.3, .26, .22]); s.slim = 7000; s.save(f'{out}/rat.json')


def pick(L=.80, k=1.0, glow=None):
    """곡괭이"""
    m = cast.Mesh(); v, f, u = tube([(-.42, 0, 0), (L, 0, 0)], .021, 10); m.add(v, f, M('#7a5a36', .75, 0, 'planks', tile=3), u); st = M('#8a8e98', .32, 1, 'metal', tile=1.6); q = [(L - .02 - .13 * k * t * t, .40 * k * t, 0) for t in np.linspace(-1, 1, 15)]; v, f, u = tube(q, [.036 * k * (1 - abs(t) ** 2.2) + .003 for t in np.linspace(-1, 1, 15)], 8, flat=(1, .72)); m.add(v, f, st, u, crease=30); v, f = box((.11 * k, .10 * k, .075 * k), (L - .02, 0, 0), .014); m.add(v, f, st, None, crease=30)
    if glow:
        for e in (-1, 1): v, f, u = tube([(L - .02 - .13 * k * t * t + .006, e * .40 * k * t, 0) for t in np.linspace(.62, 1, 6)], [.020 * k * (1 - t ** 3) + .006 for t in np.linspace(.62, 1, 6)], 7); m.add(v, f, glow, u)
    return m


def mole(out, name='mole', boss=False):
    """두더지 광부 / 두목 무쇠코"""
    fc = '#5b4a5e' if not boss else '#33405a'; fur = M(fc, .95, 0, 'hair', tile=2.4); s = uniform(tall=1.84, base=fc, dark=fc, trim=None, hem=.92, gap=(.02, .1), chest='#8a7480' if not boss else '#66738e', pants='#4a5a74' if not boss else '#6a4a2a', shoes='#3a2a20', sleeve=fc, piping=False); s.skin(f'{out}/{name}.webp', size=512, tint=(.80, .56, .56)); muzzle(s, fur, 1.30, .150, M('#ff8a90', .4, 0, 'plain', tile=1) if not boss else M('#a8b0bc', .2, 1, 'metal', tile=2), .030, .100, M('#fff0c0', .3, 0, glow=.9), teeth=False, whisk=False)
    for e in 'LR': s.limb('arm' + e, 'fore' + e, (.05, 1.05), .046, fur, nt=7, nth=16, far=.3); s.limb('fore' + e, 'hand' + e, (-.05, .96), lambda t, h: .040 + .016 * t, fur, nt=7, nth=16, far=.3, bone='fore' + e)
    for e, g in (('L', 1), ('R', -1)):                                                               # 땅 파는 발톱
        h = s.J('hand' + e); d = nz(h - s.J('fore' + e)); u_ = V(0, 1, 0) - d * d[1]
        for i in range(4): z = V(0, 0, .034 * (i - 1.5)); p = h + d * .085 + u_ * .020 + z; v, f, u = tube([p, p + d * .060 + u_ * .012, p + d * .115 - u_ * .022], [.014, .012, .001], 7, flat=(1.3, .8)); s.put(v, f, BONE, u, 'hand' + e, crease=80)
    s.cuirass(fur, fur, .030, (1.10, 1.50), True, .060); de = M('#3e567e' if not boss else '#7a5228', .9, 0, 'cloth' if not boss else 'leather', tile=3); s.cuirass(de, None, .040, (1.04, 1.30), True, .070); [s.strap((e * .10, 1.50, .05), (e * .09, 1.26, .11), de, .036, .050) for e in (-1, 1)]; [s.strap((e * .10, 1.50, -.05), (e * .09, 1.26, -.10), de, .036, .046, back=True) for e in (-1, 1)]; s.belt(BELT, LEB, .07, .034, BRASS); c = center(s); k = 1.22
    hm = M('#c8ccd2' if not boss else '#5a4638', .32, .9, 'metal', tile=1.6); o = c + V(0, .055 * k, -.018); v, f, u = lathe([(.176, -.004), (.172, .006), (.128, .012), (.124, .050), (.098, .088), (.050, .108), (.001, .112)], 28, lambda h, y: (1.0, 1.05)); s.put(v * k + o, f, hm, u, 'head', crease=40); v, f, u = lathe([(.001, .040), (.026, .038), (.034, .026), (.034, 0)], 16); s.put(move(v, rx(82), o + V(0, .040, .122) * k), f, BRASS, u, 'head', crease=40); v, f, u = lathe([(.001, .044), (.024, .041), (.026, .034)], 14); s.put(move(v, rx(82), o + V(0, .040, .122) * k), f, LAMP, u, 'head')
    if boss:
        ir = M('#8a5a3c', .5, .8, 'metal', tile=1.6)
        for e, q in ((-1, 'R'), (1, 'L')):
            a = s.J('arm' + q)                                                                       # 선로 토막을 겹쳐 만든 어깨
            for i in range(3): v, f = box((.10, .035, .34 - .05 * i), (0, 0, 0), .012); s.put(move(v, rz(-e * (18 + 20 * i)), a + V(e * (.035 + .058 * i), .095 - .046 * i, 0)), f, ir if i % 2 else hm, None, w=s.mix([('arm' + q, .55), ('clav' + q, .45)], len(v)), crease=30)
            v, f, u = tube([(e * .11, 1.30, -.17), (e * .13, 1.52, -.21), (e * .15, 1.76, -.24)], [.040, .036, .040], 12); s.put(v, f, ir, u, 'chest', crease=50); v, f, u = lathe([(.001, 0), (.030, .001)], 12); s.put(move(v, None, (e * .15, 1.762, -.24)), f, M('#ff7a2a', .4, 0, glow=1.0), u, 'chest')
        v, f = box((.36, .30, .15), (0, 1.26, -.20), .03); s.put(v, f, ir, None, 'chest', crease=30); s.skirt(M('#6a4a2a', .8, 0, 'leather', tile=2), (1.02, .56), (.215, .195), .05, (0, 360), 7, 34, .010, 8); bracer(s, ir, BRASS, a=.36); greaves(s, ir, BRASS, .5); cast.hold(s, pick(1.30, 1.75, M('#ff8a3a', .4, 0, glow=1.0)), 'wpnR')
    else: cast.hold(s, pick(.80, 1.0), 'wpnR'); s.pouch(.19, .95, .08, LEB, yaw=75)
    s.meta = dict(lining=[.2, .15, .15]); s.slim = 9000 if not boss else 13000; s.save(f'{out}/{name}.json')


CAST = dict(dawn0=dawn0, dawn=dawn, seul=seul, ban=ban, punch=punch, usher=usher, rat=rat, mole=mole, iron=lambda o: mole(o, 'iron', True))
if __name__ == '__main__': [CAST[n](sys.argv[1]) for n in sys.argv[2:] or CAST]
