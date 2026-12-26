"""지하철역: 역무실, 탈의실, 기계실, 뒷길, 전기실, 펌프실(펌프를 둥글게 다시 만든다), 대기실, 문틀"""
from things import *
import json, os
F0 = 4.4
def desk_at(b, i): M = b.map.ats('metal_office_desk')[i]; return M[0, 3], M[2, 3], degrees_(np.arctan2(M[0, 2], M[2, 2]))
def flange(b, x, y, z, r, ax='y', c='#5a5e60'):
    R = {'y': None, 'x': rot(0, 0, 90), 'z': rot(0, 90)}[ax]; m = lathe([(0, -.022), (r, -.022), (r, -.022), (r, -.003), (r * .985, 0), (r, .003), (r, .022), (r, .022), (0, .022)], 26); L = [m] + [cyl(.010, .060, 6).mv(r * .82 * cos(t), -.030, r * .82 * sin(t)) for t in np.linspace(0, TAU, 9)[:-1]]
    for q in L: b.add(q.mv(r=R).mv(x, y, z) if R is not None else q.mv(x, y, z), c, .5, .5, cell='flat')
def valve(b, x, y, z, a=0, c='#b0261c'):
    """손바퀴 달린 밸브"""
    with b.push(x, y, z, a): b.add(lathe([(.09, -.12), (.10, -.05), (.115, 0), (.10, .05), (.09, .12)], 22), c, .45, .1); b.add(cyl(.045, .13, 16, .035, .006, ax='z').mv(0, 0, .08), c, .45, .1); b.add(cyl(.012, .16, 10, ax='z').mv(0, 0, .18), ST, .35, .8); b.add(tube([(.105 * cos(t), .105 * sin(t), .33) for t in np.linspace(0, TAU, 25)[:-1]], .011, 7, closed=True), '#c9a21c', .4, .2); [b.add(tube([(0, 0, .33), (.10 * cos(t), .10 * sin(t), .33)], .007, 5), '#c9a21c', .4, .2) for t in (.4, 2.5, 4.6)]
def gaugeon(b, x, y, z, a=0, k=0): 
    with b.push(x, y, z, a): b.add(cyl(.006, .05, 8, y=-.10), '#b08a3a', .35, .8); b.add(cyl(.050, .034, 24, b=.004, ax='z').mv(0, 0, -.01), '#1c1c1e', .4); q = lathe([(0, 0), (.046, 0)][::-1], 24).mv(r=rot(0, 90)).mv(0, 0, .0255); b.add(Mesh(q.P, np.tile([0, 0, 1.], (len(q.P), 1)), np.stack([.5 + q.P[:, 0] / .094, .5 + q.P[:, 1] / .094], 1), q.I), '#ffffff', .15, cell=f'gau{k}', full=True)
def pump(b, x, z, c='#a8231a', mc='#3e5a68', k=0):
    """가로로 누운 펌프: 콘크리트 받침, 전동기의 방열 날, 나선 몸통, 이음판, 토출관과 밸브"""
    with b.push(x, 0, z):
        b.add(box(1.72, .20, .86, .02, 0, .10, 0), '#7f7d76', .92, cell='conc'); b.add(box(1.52, .05, .40, .006, 0, .225, 0), '#3a3f42', .5, .4, cell='metalw'); [b.add(cyl(.014, .05, 6, x=u, y=.245, z=v), ST, .4, .8) for u in (-.70, 0, .70) for v in (-.16, .16)]
        y = .60; R = .215; b.add(cyl(R, .62, 32, b=.02, ax='x').mv(-.70, y, 0), mc, .42, .15); n = 26
        for i in range(n):                                                                           # 방열 날
            t = i / n * TAU
            if -2.2 < ((t + pi) % TAU - pi) < -.95: continue
            b.add(box(.50, .030, .006, 0, 0, 0, 0).mv(-.40, R + .012, 0).mv(r=rot(0, degrees_(t))).mv(0, y, 0), mc, .42, .15)
        b.add(lathe([(.226, 0), (.24, .006), (.24, .115), (.234, .145), (.16, .172), (.155, .172), (.150, .166), (0, .166)], 30).mv(r=rot(0, 0, 90)).mv(-.70, y, 0), mc, .42, .15); [b.add(cyl(rr, .003, 28, ax='x').mv(-.878 - .000, y, 0), '#14181a', .7) for rr in (.0,) if rr]; b.add(box(.22, .12, .18, .012, -.42, y + R + .05, 0), mc, .42, .15); b.add(tube([(-.42, y + R + .05, .09), (-.42, y + R + .02, .18), (-.44, .30, .34), (-.60, .02, .43)], .012, 7, 14), '#1c1c1e', .6); b.add(quad(.13, .08, -.40, y + .02, R + .014), '#b9bcbb', .3, .6); [b.add(box(.10, .22, .34, .01, u, .34, 0), mc, .5, .2) for u in (-.58, -.22)]
        b.add(cyl(.055, .22, 18, ax='x').mv(-.08, y, 0), ST, .35, .8); b.add(cyl(.10, .05, 22, b=.006, ax='x').mv(-.02, y, 0), '#c9a21c', .45, .2); b.add(cyl(.10, .05, 22, b=.006, ax='x').mv(.045, y, 0), '#c9a21c', .45, .2)
        b.add(lathe([(0, -.13), (.10, -.13), (.13, -.11), (.24, -.09), (.285, -.04), (.295, .02), (.285, .07), (.24, .11), (.13, .13), (.10, .15), (0, .15)], 34).mv(r=rot(0, 0, 90)).mv(.30, y - .03, 0), c, .38, .1); b.add(box(.16, .24, .30, .012, .30, .33, 0), c, .4, .1); b.add(cyl(.085, .30, 22, ax='x').mv(.42, y - .03, 0), c, .38, .1); flange(b, .73, y - .03, 0, .135, 'x')
        b.add(tube([(.74, y - .03, 0), (.98, y - .03, 0), (1.06, y - .05, 0), (1.09, y - .13, 0), (1.09, .02, 0)], .075, 16, 14), '#a9aca8', .42, .5, cell='galv')
        b.add(cyl(.072, .42, 22, .072, x=.30, y=y + .18), c, .38, .1); flange(b, .30, y + .42, 0, .125); valve(b, .30, y + .62, 0, 0); flange(b, .30, y + .82, 0, .125); b.add(tube([(.30, y + .84, 0), (.30, 2.10, 0), (.30, 2.26, -.02), (.30, 2.34, -.12), (.30, 2.36, -.30), (.30, 2.36, -.80)], .072, 18, 22), c, .38, .1); b.add(cyl(.10, .05, 22, x=.30, y=1.98), '#5a5e60', .5, .5); gaugeon(b, .42, y + .50, .10, 0, 0); b.add(tube([(.36, y + .40, .04), (.42, y + .40, .10)], .006, 5), '#b08a3a', .35, .8); b.add(box(.10, .05, .003, 0, -.25, .115, .432), '#c9a21c', .5) if False else None
        b.solid(1.72, .9, .80, mat='steel').shade(1.7, .84, m=.25, k=.7)
def put(b, m):
    D = lambda i, **k: (lambda q: deskset(b, x=q[0], z=q[1], a=q[2], h=F0 + .785, **k))(desk_at(b, i)); UP = lambda: b.push(0, F0, 0); b.err = .0022
    H = json.load(open(os.environ.get('HM', 'hm.json'))); b.tag = 'frames'
    for i, l in enumerate(H): b.push(l[1], l[5], l[2], l[8]); doorframe(b, l[3] + .02, l[7] - .0, l[4], '#5f6f6c', 'metal', stop=False, jt=.012, fr=.06, hinge=1 if i % 2 else -1); b.pop()
    # ---- 역무실 ----
    b.tag = 'office'; m.hide['classic_laptop'] = [0]; m.hide['desk_lamp_arm_01'] = [0]; m.hide['GreenChair_01'] = [0, 1]; UP(); officechair(b, -28.0, -20.4, 80); officechair(b, -29.8, -22.7, -160, '#3a3f44'); b.pop()
    D(0, sd=3, cam=True, w=1.9); D(1, sd=9); D(2, sd=11, crt=True, w=1.7); UP(); tower(b, -28.35, 0, -21.9, 180); tower(b, -26.95, 0, -19.35, 90); trash(b, -32.85, -21.2, 3); [bookcase(b, -35.82, -22.0 + i * .96, 90, .95, 1.9, .34, 5, '#9a9d9b', 5 + i) for i in range(2)]; [filecab(b, -31.75 + i * .47, -16.33, 180, 4, '#8b938d', 1 if i == 1 else -1) for i in range(3)]; cooler(b, -30.1, -16.2, 180); sofa(b, -28.75 + .1, -16.55, 180) if False else None; whiteboard(b, -35.995, 1.5, -17.2, 90, 1.5) ; hang(b, 'cal', .36, -24.215, 1.55, -18.6, -90, curl=.02); keybox_(b, -24.215, 1.5, -17.9, -90); coatstand(b, -24.6, -16.5 - 8.9 + .0, 0) if False else None; b.push(-29.2, .785 + .01, -21.0 - .9); b.pop(); lowtable(b, -34.4, -25.4, 0, .9, .45); b.push(-34.4, .435, -25.4); kettle(b, -.2, 0, 20); mug(b, .10, .08, '#7d2f28'); mug(b, .22, -.04); b.pop(); [clothhat(b, -31.2 + i * .47 - .1, 1.36, -16.33, c) for i, c in enumerate(('#d8d4c8', '#c9a020'))]; ph(b, 'medical_box', -31.75, 1.36, -16.36, 175, .8); fan(b, -25.0, -22.3, -100) if False else None; bin5(b, -35.75, -16.35 - 1.6, 90, '#33373a') if False else None; outlet(b, -24.215, .3, -19.0 + .3, -90, plug=False); powerstrip(b, -30.4, -21.7, 8); [b.add(flat(.21, .297, -33.6 + 4.2 * hs(i), .004, -19.9 + 1.3 * hs(i + 9), 360 * hs(i + 5)), cell=f'doc{i % 8}', full=True, ro=.85) for i in range(8)]; hang(b, 'post0', .46, -28.0, 1.55, -15.99, 180); officechair(b, -32.7, -20.5 + .0, 200, '#2f3d36') if False else None; b.pop()
    # ---- 기계실, 복도 ----
    b.tag = 'machine'; UP(); toolboard(b, -28.2, 1.5, -15.78, 0, 1.6, .8); workbench(b, -31.2, -15.42, 0, 1.6, .55, 5); hang(b, 'cal', .34, -30.0, 1.55, -15.785, 0); stool(b, -31.0, -14.7); ph(b, 'wooden_broom', -24.35, 0, -8.6, -90, r=rot(-90) @ rot(0, -7)); mopbucket_(b, -24.75, -7.6); [carton(b, -25.6 - i * .5, 0, -7.4, 6 * i, sd=i, op=i == 1) for i in range(2)]; ph(b, 'WetFloorSign_01', -26.5, 0, -10.0, 60); b.pop()
    b.tag = 'wcor'; UP(); [locker(b, -38.72, -20.4 + i * .97 - 1.0, 90, 3, ['#7f8f94', '#8a9a8e'][i % 2], op=1 if i else -1) for i in range(2)]; bench(b, -36.42 - .0, -15.4 - .9, -90, 1.4) if False else None; bin5(b, -38.7, -17.6, 90, '#2f4a66'); bin5(b, -38.7, -17.2, 90, '#7a5a24'); hang(b, 'post2', .42, -38.985, 1.55, -16.4, 90); hang(b, 'news', .32, -38.985, 1.5, -15.7, 90, tl=2); mopbucket_(b, -38.6, -11.2); ph(b, 'wooden_broom', -38.85, 0, -10.6, 90, r=rot(90) @ rot(0, -7)); b.pop()
    # ---- 탈의실 ----
    b.tag = 'lock'; UP(); bench(b, 29.0, -9.25, 0, 1.8); bench(b, 30.2, -13.1, 0, 1.8) if False else None; pegs(b, 32.985, 1.65, -9.2, -90, 1.2, ('#3a4a5c', '#c06a1c', None, '#4a4a40'), 5); [boot(b, 28.4 + .12 * i, .0, -9.05 + .0, 170 + 9 * i, '#2a211a') for i in range(2)]; [shoes(b, 29.9 + .5 * i, -8.95, 200 + 30 * i, ['#26211c', '#3a4a5c'][i]) for i in range(2)]; b.push(29.35, .445, -9.25, 0); b.add(sheet(lambda u, v: ((u - .5) * .5, .012 + .05 * abs(sin(u * 5 + v * 7)) * (1 - v), (v - .5) * .34 + .06 * v * v), 12, 10), '#8a9aa0', .95, cell='linen'); clothhat(b, -.55, 0, 0, '#d8d4c8', 40); b.pop(); bin5(b, 24.55, -8.5 + .0, 90) if False else None; mirror(b, 32.985, 1.5, -13.6, -90); hang(b, 'post0', .46, 24.22, 1.55, -13.2, 90); trash(b, 32.6, -10.3, 6); ph(b, 'dirty_football', 25.9, 0, -10.4, 40); b.pop()
    # ---- 화장실 ----
    b.tag = 'wc'; UP(); mopbucket_(b, 32.6, -17.9 + 1.6); ph(b, 'WetFloorSign_01', 27.6, 0, -17.8, -20); [ph(b, 'multi_cleaner_bottle', 29.4 + .13 * i, 0, -15.55, 30 * i) for i in range(2)]; ph(b, 'multi_cleaner_5_litre', 29.75, 0, -15.5, 12); paperbin(b, 25.35, -15.6); paperbin(b, 25.35, -25.6); b.pop()
    # ---- 공조실 ----
    b.tag = 'vent'; UP(); toolboard(b, 33.225, 1.5, -21.2, 90, 1.5, .8); workbench(b, 33.62, -19.4, 90, 1.7, .6, 11); [carton(b, 33.6, 0, -25.3 + i * .5, 90, sd=i + 3) for i in range(2)]; stepladder(b, 43.3, -23.6, -80); [filt(b, 43.75, .0, -13.2 - .12 * i) for i in range(5)]; b.pop()
    ahu(b, 35.1, 37.3, -22.7, -18.5, 4.55, 6.46, 'ewsn', 1); ahu(b, 40.5, 42.7, -16.7, -11.7, 4.55, 6.46, 'ewn' + 's', 4)
    ducts(b)
    # ---- 전기실, 뒷길 ----
    b.tag = 'elec'; table(b, -31.75, -52.9, -90, 1.2, .6); b.push(-31.75, .742, -52.9, -90); phone(b, -.35, -.1, 10); b.add(flat(.30, .42, .05, .004, .02, 3), cell='doc0', full=True, ro=.85); mug(b, .35, .05, '#c9b27a'); desk_lamp(b, .45, -.2, -20); b.pop(); foldchair(b, -32.35, -52.85, 80); hang(b, 'post1', .7, -31.215, 1.5, -52.6, -90); rubbermat(b, -36.4, -50.35, 0, 4.4, .8); [clothhat(b, -31.45, 1.1 if False else .0, -51.9, '#c9a020')] if False else None; ph(b, 'WetFloorSign_01', -38.9, 0, -50.2, 70) if False else None
    b.tag = 'svc'; [cablereel(b, x, -51.35, r) for x, r in ((-19.0 + 2.2, .42), (12.4, .36))]; [paintcan(b, 5.6 + .2 * i, 0, -51.6, ['#6d7377', '#8a6a24', '#5a2420'][i]) for i in range(3)]; stepladder(b, 1.6, -51.45, 90); [carton(b, -9.4 + .5 * i, 0, -51.45, 8 * i, sd=i + 20, op=i == 0) for i in range(2)]; mopbucket_(b, 27.9, -51.4)
    # ---- 펌프실 ----
    b.tag = 'pump'; b.cut = getattr(b, 'cut', []) + [dict(lo=[31.5, .15, -53.97], hi=[36.4, 2.66, -52.05], mat=['sdoor', 'pipered', 'dsteel', 'pipe'])]
    pump(b, 32.45, -52.72); pump(b, 35.2, -52.72, k=1)
    for y, r, c in ((2.36, .085, '#a8231a'),): b.add(tube([(30.0, y, -53.62), (38.6, y, -53.62)], r, 20), c, .38, .1); [flange(b, q, y, -53.62, .14, 'x') for q in (31.2, 34.0, 36.9)]; [b.add(tube([(q, 2.88, -53.62 - .11), (q, y - .10, -53.62 - .11), (q, y - .11, -53.62), (q, y - .10, -53.62 + .11), (q, 2.88, -53.62 + .11)], .008, 6), ST, .4, .7) for q in (30.4, 32.0, 34.6, 37.6)]
    b.add(tube([(38.0, 2.36, -53.62), (38.25, 2.36, -53.6), (38.42, 2.30, -53.55), (38.5, 2.15, -53.5), (38.5, 1.7, -53.5)], .06, 16, 14), '#a8231a', .38, .1) if False else None
    b.add(tube([(33.54, .10, -52.72), (33.54, .10, -53.3), (33.54, .10, -53.93)], .05, 14), '#a9aca8', .42, .5, cell='galv'); b.add(tube([(36.29, .10, -52.72), (36.29, .10, -53.93)], .05, 14), '#a9aca8', .42, .5, cell='galv')
    ctrl(b, 30.35 - .55 + .0, 1.0, -51.95 - .4, 90); rubbermat(b, 33.9, -51.55, 0, 3.2, .7); hang(b, 'post0', .46, 37.0, 1.55, -53.885, 0); rackstuff(b, 38.5, -50.4, -90, sd=71, kind='shop'); [paintcan(b, 37.7, 0, -53.3 - .0 + .2 * i, c) for i, c in enumerate(('#6d7377', '#8a2a20'))]; bucketmetal(b, 34.0 - .1, -53.55); ph(b, 'pipe_wrench', 34.35, .02, -51.9, r=rot(50, 90)); ph(b, 'garden_gloves_01', 34.65, .0, -51.75, 20); [b.add(flat(.21, .297, 31.0 + .3 * i, .004, -50.9 - .2 * i, 50 * i), cell=f'doc{7 - i}', full=True, ro=.85) for i in range(2)]
    # ---- 대기실, 가게 ----
    b.tag = 'wait'; b.push(0, 1.1, 0); hang(b, 'cal', .36, 12.385, 1.55, -30.4, -90, curl=.02); hang(b, 'post2', .42, 4.415, 1.55, -32.2, 90); trash(b, 12.05, -33.4, 4); b.pop()
    b.tag = 'shop'; UP(); [carton(b, 2.9, .33 * i, -2.0, 4 + 6 * i, sd=i + 30, lab='coffee') for i in range(2)]; b.pop()
    rounds(b, m)
def ducts(b):
    """네모난 바람 통로를 걷어 내고 둥근 통로를 단다. 공조실 두 줄, 맞이방 천장 위 세 줄(뜯긴 천장으로 보인다)"""
    b.tag = 'duct'; D = ['duct']; b.cut = getattr(b, 'cut', []) + [dict(lo=[33.7, 6.8, -25.3], hi=[42.1, 7.6, -10.7], mat=D), dict(lo=[-24, 7.6, -23.4], hi=[24, 8.2, -10.3], mat=D), dict(lo=[9.1, 5.7, -19.3], hi=[13.95, 7.72, -16.1], mat=D), dict(lo=[35.4, 6.4, -21.4], hi=[37., 6.95, -19.8], mat=D), dict(lo=[40.8, 6.4, -15.], hi=[42.4, 6.95, -13.4], mat=D)]
    rduct(b, [(36.2, 7.20, -20.9), (36.2, 7.20, -11.2), (40.7, 7.20, -11.2)], .27, hang=7.9); rduct(b, [(33.8, 7.20, -24.8), (41.6, 7.20, -24.8), (41.6, 7.20, -13.8)], .30, hang=7.9)
    for x, z, y in ((36.2, -20.6, 6.95), (41.6, -14.2, 6.92)): b.add(lathe([(.46, 6.44 - y), (.46, 6.52 - y), (.24, 6.80 - y), (.24, 7.0 - y)], 24).mv(x, y, z), '#8f9698', .45, .5, cell='galv'); b.add(lathe([(.50, 6.44 - y), (.50, 6.475 - y), (.44, 6.475 - y)], 24).mv(x, y, z), '#6f7779', .45, .5)
    for z in (-22.9, -10.8): rduct(b, [(-23.9, 7.90, z), (23.9, 7.90, z)], .17, seg=2.4, n=16)
    rduct(b, [(-23.9, 7.90, -17.6), (9.3, 7.90, -17.6)], .17, seg=2.4, n=16); rduct(b, [(13.9, 7.90, -17.6), (23.9, 7.90, -17.6)], .17, seg=2.4, n=16); rduct(b, [(9.9, 7.52, -17.75), (12.6, 6.02, -17.45)], .17, seg=1.6, n=18)
def rounds(b, m): b.extra = dict(getattr(b, 'extra', {}))
def keybox_(b, *a): import put_yard; put_yard.keybox(b, *a)
def mopbucket_(b, x, z): import put_yard; put_yard.mopbucket(b, x, z)
def mirror(b, x, y, z, a):
    with b.push(x, y, z, a): b.keep(.5, 1.1); b.add(box(.46, 1.0, .012, .003, 0, 0, .006), '#aeb6b8', .06, 1.); [b.add(box(.05, .03, .02, .003, e * .16, f * .5, .012), ST, .3, .8) for e in (-1, 1) for f in (-1, 1)]
def paperbin(b, x, z): b.push(x, 0, z); b.add(lathe([(0, .005), (.12, .005), (.13, .36), (.136, .365), (.128, .36), (.115, .02)], 20), '#8f9a96', .45); [ball(b, .05 * cos(i * 2.4), .33 + .02 * i, .05 * sin(i * 2.4), .05, i) for i in range(4)]; b.solid(.24, .36, .24, mat='rubber', walk=False).shade(.2, .2, m=.14); b.pop()
def stepladder(b, x, z, a):
    with b.push(x, 0, z, a):
        for e in (-1, 1): b.add(bar3((e * .24, .02, .42), (e * .17, 1.55, .06), .022, .05), '#a9adae', .35, .7, cell='galv'); b.add(bar3((e * .24, .02, -.42), (e * .17, 1.55, -.06), .022, .035), '#a9adae', .35, .7, cell='galv')
        [b.add(box(.36 + .10 * (1 - i / 5), .02, .09, .003, 0, .28 + i * .27, .355 - i * .065), '#a9adae', .35, .7, cell='galv') for i in range(5)]; b.add(box(.40, .03, .20, .004, 0, 1.56, 0), '#c9a21c', .45); b.solid(.5, 1.5, .5, mat='steel').shade(.45, .8, m=.15, k=.4)
def bar3(p, q, w, d): p, q = A(*p), A(*q); v = q - p; L = np.linalg.norm(v); y = v / L; x = np.cross(y, [0, 0, 1.]); x /= np.linalg.norm(x) + 1e-9; z = np.cross(x, y); return box(w, L, d, .003).mv(r=np.stack([x, y, z], 1)).mv(*((p + q) / 2))
def filt(b, x, y, z): b.push(x, y, z, r=rot(-90) @ rot(0, -7)); b.add(box(.60, .60, .05, .004, 0, .30, 0), '#b8b2a0', .95, cell='sack'); [b.add(m, '#8f9496', .5, .5) for m in (box(.62, .02, .06, .002, 0, .01, 0), box(.62, .02, .06, .002, 0, .60, 0), box(.02, .6, .06, .002, -.30, .3, 0), box(.02, .6, .06, .002, .30, .3, 0))]; b.pop()
def rubbermat(b, x, z, a, w, d): b.push(x, 0, z, a); b.add(box(w, .012, d, .004, 0, .006, 0), '#17191a', .85, cell='chk'); b.pop()
def cablereel(b, x, z, r):
    """전선 두루마리"""
    b.push(x, 0, z); [b.add(cyl(r, .03, 26, b=.003, ax='z').mv(0, r, e * .19 - .015), '#a08258', .85, cell='plank') for e in (-1, 1)]; b.add(cyl(r * .45, .36, 18, ax='z').mv(0, r, -.18), '#8a6a44', .85, cell='plank'); [b.add(tube([((r * .46 + .022 + .035 * k) * cos(t), r + (r * .46 + .022 + .035 * k) * sin(t), -.15 + .033 * i) for t in np.linspace(0, TAU, 19)[:-1]], .017, 5, closed=True), '#1a1a1c', .55) for k in range(1, 2) for i in range(10)]; b.solid(2 * r, 2 * r, .42, mat='wood').shade(r, .4, m=.16); b.pop()
def bucketmetal(b, x, z): b.add(lathe([(0, .012), (.10, .012), (.105, .02), (.14, .24), (.146, .245), (.138, .24), (.10, .03)], 20).mv(x, 0, z), '#9a9ea0', .4, .7, cell='galv'); b.add(tube([(x - .143, .235, z), (x - .10, .10, z + .13), (x, .06, z + .17), (x + .10, .10, z + .13), (x + .143, .235, z)], .004, 5, 12), ST, .4, .7)
def ctrl(b, x, y, z, a):
    """펌프 조작반"""
    with b.push(x, y - .4, z, a): b.add(box(.7, 1.0, .24, .008, 0, .5, .12), '#a9aea8', .42, .2, cell='metal'); b.add(box(.66, .96, .012, .004, 0, .5, .246), '#b3b8b2', .4, .2, cell='metal'); [gaugeon(b, -.18 + .18 * i, .84, .262, 0, 1) for i in range(3)]; [[(b.add(cyl(.016, .014, 14, b=.003, ax='z').mv(-.2 + .2 * i, .62 - .13 * j, .252), [['#1f7a3c', '#a3180e', '#c99a1c'], ['#a3180e', '#1f7a3c', '#1c1c1e']][j % 2][i], .25)) for i in range(3)] for j in range(3)]; b.add(quad(.20, .13, .14, .16, .2535), '#ffffff', .4, cell='bio', full=True); b.add(box(.02, .10, .02, .004, .29, .5, .26), ST, .3, .8); b.add(tube([(0, 1.0, .1), (0, 2.2, .1)], .02, 8), '#8f938f', .5, .6); b.solid(.7, 1.0, .25, 0, 0, .12, 'steel', False)
def ahu(b, x0, x1, z0, z1, y0, y1, sides='ewsn', sd=0):
    """공조기 상자의 겉: 모서리 틀, 판 이음, 점검문과 손잡이, 압력계, 이름표"""
    r = np.random.RandomState(sd); c = '#8b9294'; e_ = .045
    for (x, z) in ((x0, z0), (x0, z1), (x1, z0), (x1, z1)): b.add(box(e_ * 1.6, y1 - y0, e_ * 1.6, .008, x, (y0 + y1) / 2, z), '#6f7779', .45, .5, cell='galv')
    for y in (y0 + .02, y1 - .02): [b.add(box(x1 - x0, e_ * 1.3, e_ * 1.3, .008, (x0 + x1) / 2, y, z), '#6f7779', .45, .5, cell='galv') for z in (z0, z1)]; [b.add(box(e_ * 1.3, e_ * 1.3, z1 - z0, .008, x, y, (z0 + z1) / 2), '#6f7779', .45, .5, cell='galv') for x in (x0, x1)]
    for s, (cx, cz, w, a) in dict(e=(x1, (z0 + z1) / 2, z1 - z0, 90), w=(x0, (z0 + z1) / 2, z1 - z0, -90), s=((x0 + x1) / 2, z1, x1 - x0, 0), n=((x0 + x1) / 2, z0, x1 - x0, 180)).items():
        if s not in sides: continue
        n = max(1, round(w / 1.1)); pw = w / n
        with b.push(cx, 0, cz, a):
            for i in range(n):
                x = -w / 2 + (i + .5) * pw; i and b.add(box(.035, y1 - y0 - .08, .018, .003, x - pw / 2, (y0 + y1) / 2, .006), '#7a8284', .45, .5, cell='galv'); dr = r.rand() < .6 and pw > .8; h = min(1.5, y1 - y0 - .3)
                if dr:
                    b.add(box(pw - .16, h, .030, .008, x, y0 + .12 + h / 2, .010), c, .42, .35, cell='metalw'); b.add(box(pw - .13, h + .03, .012, .003, x, y0 + .12 + h / 2, .004), '#1b1d1e', .8); [(b.add(box(.05, .11, .02, .005, x + (pw / 2 - .13), y0 + .12 + h * q, .034), '#2a2c2d', .45), b.add(cyl(.014, .05, 10, ax='z').mv(x + (pw / 2 - .13), y0 + .12 + h * q, .03), ST, .3, .8), b.add(box(.13, .026, .016, .005, x + (pw / 2 - .17), y0 + .12 + h * q, .078), ST, .3, .8)) for q in (.25, .75)]; [b.add(cyl(.012, .11, 9, x=x - (pw / 2 - .085), y=y0 + .07 + h * q, z=.03), '#4a4e50', .4, .7) for q in (.18, .82)]; b.add(quad(.16, .10, x - .05, y0 + h * .78, .0262), '#ffffff', .4, cell='bio', full=True) if i % 2 else gaugeon(b, x - .05, y0 + h * .74, .040, 0, i % 2)
                else: b.add(quad(.11, .16, x, y0 + (y1 - y0) * .72, .006), '#ffffff', .6, cell=f'doc{(i * 3 + sd) % 8}', full=True); [b.add(cyl(.007, .006, 6, ax='z').mv(x + u * (pw / 2 - .05), y0 + v, 0), '#4a4e50', .4, .7) for u in (-1, 1) for v in np.arange(.15, y1 - y0 - .1, .35)]
