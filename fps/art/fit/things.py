"""세간의 모양들. b 는 kit.Bag. 물건마다 바닥 가운데가 0, 앞이 +z. 벽에 거는 것은 벽이 z=0 이다"""
from kit import *
BEI, GRY, DGR, BLK, WHT = '#cfc9b6', '#9a9d9b', '#4a4d4e', '#1b1c1e', '#e8e6de'; OAK, WAL, PIN = '#a9794a', '#5f3e26', '#c09664'; ST = '#8f9496'
hs = lambda i: (sin(i * 47.9 + 9.7) * 43758.5) % 1
def ph(b, n, x=0, y=0, z=0, a=0, k=1., c='#ffffff', ro=None, r=None, dirt=1.):
    """받은 모형 하나"""
    P, N, U, I, me = (b.MD[n + q] for q in ('.P', '.N', '.U', '.I', '.m')); R = r if r is not None else rot(a); M = b.M[-1]; P = (P * k) @ R.T + A(x, y, z); N = N @ R.T; P = P @ M[:3, :3].T + M[:3, 3]; N = N @ M[:3, :3].T; m = len(P); b.L.append(dict(P=P, N=N, U=U.copy(), C=np.broadcast_to(lin(c) * dirt, (m, 3)).copy(), K=np.tile([.5 if ro is None else ro, float(me)], (m, 1)), Q=np.full(m, 1, np.uint8), I=I.astype(int), tag=b.tag, sheet=1)); return b
# ---- 사무실 ----
def papers(b, n=6, w=.5, d=.35, sd=0, y=0):
    r = np.random.RandomState(sd + 100)
    for i in range(n): b.add(flat(.21, .297, r.uniform(-w / 2, w / 2), y + .0012 + i * .0011, r.uniform(-d / 2, d / 2), r.uniform(-40, 40)), cell=f'doc{r.randint(8)}', full=True, ro=.8)
def stack(b, h=.08, sd=0, w=.215, d=.302):
    r = np.random.RandomState(sd); y = 0; i = 0
    while y < h: t = r.uniform(.010, .030); b.add(box(w * r.uniform(.94, 1), t, d * r.uniform(.94, 1), 0, r.uniform(-.008, .008), y + t / 2, r.uniform(-.01, .01)).mv(r=rot(r.uniform(-6, 6))), ['#dcd8ca', '#e6e3d8', '#d0c8b0', '#c9a86a', '#b9c4c8'][r.randint(5)], .85, cell='card' if r.rand() < .12 else 'flat'); y += t; i += 1
    b.add(flat(w * .95, d * .95, 0, y + .001, 0, r.uniform(-8, 8)), cell=f'doc{r.randint(8)}', full=True, ro=.8)
def monitor(b, on='scr', w=.41, crt=False, c=BLK):
    if crt:
        b.add(box(.40, .36, .06, .014, 0, .235, .17), BEI, .5, cell='metal'); q = lathe([(.0, 0), (.205, 0), (.205, 0), (.20, .06), (.15, .28), (.11, .31), (0, .31)], 4).mv(r=rot(0, -90) @ rot(45)); b.add(Mesh(q.P * A(1.28, 1.16, 1), q.N, q.T, q.I).mv(0, .235, .15), '#bfb9a6', .55); b.add(quad(.325, .25, 0, .245, .2005), '#ffffff', .12, cell=on, full=True); b.add(box(.34, .265, .012, .006, 0, .245, .194), '#3a3a38', .5); b.add(cyl(.13, .035, 24, .10, .006), BEI, .5); b.add(cyl(.05, .05, 16, y=.03), BEI, .5); b.add(box(.03, .012, .01, .002, .15, .075, .20), '#4a6a4a', .4); return
    h = w * .80; b.add(extrude(rpoly(w, h, .008), .032, .004).mv(0, .11 + h / 2, 0, rot(0, -6)), c, .42, cell='metal'); b.add(quad(w - .034, h - .034).mv(0, .11 + h / 2, .0172, rot(0, -6)), '#ffffff', .16, cell=on, full=True); b.add(box(w * .62, h * .62, .03, .01, 0, .11 + h / 2, -.028), c, .5); b.add(box(.06, .15, .025, .006, 0, .09, -.03), c, .45); b.add(extrude(rpoly(.24, .19, .05), .014, .004).mv(0, .007, -.02, rot(0, 90)), c, .45); b.add(tube([(0, .16, -.045), (.03, .05, -.09), (.10, .004, -.12), (.22, .004, -.13)], .0035, 6, 14), BLK, .6)
def keyboard(b, x=0, z=0, a=0, mouse=1):
    with b.push(x, 0, z, a):
        b.add(box(.45, .018, .155, .005, 0, .012, 0).mv(r=rot(0, 3)), '#c9c4b4', .55); b.add(flat(.435, .142, 0, .0245, 0).mv(r=rot(0, 3)), '#ffffff', .6, cell='keyb', full=True); b.add(tube([(-.1, .012, -.075), (-.12, .006, -.14), (-.04, .004, -.22)], .0025, 5, 8), '#8a867a', .6)
        if mouse: b.add(pillow(.062, .036, .105, .5, 6, 6).mv(.31, 0, .0, rot(-12)), '#d6d2c4', .4); b.add(tube([(.30, .012, -.05), (.27, .004, -.13), (.33, .004, -.2)], .002, 5, 8), '#8a867a', .6); b.add(flat(.21, .18, .31, .0015, 0, 4), '#24405c', .9, cell='linen')
def tower(b, x=0, y=0, z=0, a=0):
    with b.push(x, y, z, a): b.add(box(.19, .42, .44, .006, 0, .215, 0), '#c6c1b0', .5, cell='metal'); b.add(box(.184, .415, .02, .006, 0, .214, .226), '#cfcab9', .5); b.add(quad(.176, .405, 0, .214, .2365), '#ffffff', .5, cell='pc', full=True); b.solid(.19, .42, .44, mat='steel', walk=False).shade(.19, .44, m=.1)
def phone(b, x=0, z=0, a=0):
    with b.push(x, 0, z, a):
        b.add(extrude([(-.10, 0), (.11, 0), (.11, .022), (-.10, .062)], .165, .006).mv(r=rot(90)), '#c5bfad', .5); b.add(flat(.085, .10).mv(.03, .0445, .01, rot(0, 0)).mv(r=rot(0, 11), y=-.003), '#ffffff', .5, cell='dial', full=True)
        h = [(-.055, .072, -.10), (-.055, .082, -.06), (-.055, .084, .02), (-.055, .076, .06)]; b.add(tube(h, .013, 8, 8), '#bdb7a5', .45); [b.add(cyl(.026, .024, 14, .022, .006, -.055, .058, z_), '#bdb7a5', .45) for z_ in (-.095, .058)]; b.add(tube([(-.055, .055, .075)] + [(-.075 + .012 * cos(i * 2.1), .012 + .008 * sin(i * 2.1) + .02 * (1 - i / 16), .09 + i * .0073) for i in range(16)] + [(-.10, .02, .08)], .0024, 3), '#8d8878', .55)
def mug(b, x=0, z=0, c='#d8d4c8', a=0): b.add(lathe([(0, .003), (.030, .003), (.036, .006), (.040, .092), (.0415, .094), (.040, .095), (.037, .092), (.033, .012), (0, .010)], 14).mv(x, 0, z), c, .3); b.add(tube([(.038, .078, 0), (.062, .074, 0), (.064, .036, 0), (.037, .024, 0)], .0048, 5, 8).mv(x, 0, z, rot(a)), c, .3); b.add(cyl(.0345, .001, 12).mv(x, .07, z), '#2a170c', .2)
def pens(b, x=0, z=0):
    b.add(lathe([(0, .004), (.036, .004), (.038, .10), (.0355, .10), (.034, .008)], 16).mv(x, 0, z), '#2c3a4a', .5)
    for i, c in enumerate(('#1c2f7a', '#a8241c', '#1d1d1f', '#c79a2a', '#2f6a44')): t = i * 1.26; b.add(cyl(.0035, .145, 7).mv(r=rot(degrees_(t), 14)).mv(x + .010 * sin(t), .008, z + .010 * cos(t)), c, .4)
degrees_ = lambda t: t * 180 / pi
def tray(b, x=0, z=0, a=0, sd=0):
    with b.push(x, 0, z, a):
        for k in range(2):
            y = .004 + k * .075; b.add(box(.25, .004, .33, .001, 0, y, 0), '#3d4144', .5); [b.add(box(.004, .05, .33, .001, e * .125, y + .025, 0), '#3d4144', .5) for e in (-1, 1)]; b.add(box(.25, .05, .004, .001, 0, y + .025, -.165), '#3d4144', .5); r = np.random.RandomState(sd + k); [b.add(flat(.21, .297, r.uniform(-.01, .01), y + .004 + i * .0025, .01, r.uniform(-4, 4)), cell=f'doc{r.randint(8)}', full=True, ro=.8) for i in range(3)]
        [b.add(cyl(.004, .08, 7, x=e * .12, z=f * .155), '#3d4144', .4) for e in (-1, 1) for f in (-1, 1)]
def calc(b, x=0, z=0, a=0):
    with b.push(x, 0, z, a): b.add(box(.10, .018, .155, .004, 0, .010, 0).mv(r=rot(0, 5)), '#5a5d5c', .5); b.add(flat(.082, .085, 0, .0215, .025).mv(r=rot(0, 5)), '#ffffff', .5, cell='dial', full=True); b.add(flat(.08, .026, 0, .0208, -.047).mv(r=rot(0, 5)), '#7f8a6e', .2)
def desk_lamp(b, x=0, z=0, a=0, c='#2d4a3c'):
    with b.push(x, 0, z, a): b.add(cyl(.075, .022, 24, .07, .008), c, .4); b.add(tube([(0, .02, 0), (0, .20, -.05), (0, .36, .02)], .007, 8, 12), ST, .3, .8); m = lathe([(.018, .07), (.03, .066), (.075, .0), (.078, -.004), (.072, -.002), (.026, .06)], 24).mv(r=rot(0, 35)); b.add(m.mv(0, .345, .05), c, .35); b.add(lathe([(0, 0), (.022, .008), (.026, .03), (.014, .05)], 12).mv(r=rot(0, 35)).mv(0, .335, .05), '#e6e2d2', .3)
def deskset(b, sd=0, crt=False, cam=False, pc=True, x=0, z=0, a=0, h=.785, w=1.9):
    """책상 위 한 벌. 앉는 쪽이 +z"""
    r = np.random.RandomState(sd); L = r.permutation(8)
    with b.push(x, h, z, a):
        s = 1 if r.rand() < .5 else -1
        with b.push(s * .12, 0, -.12, r.uniform(-14, 14)): monitor(b, 'cctv' if cam else 'scr', .41, crt)
        keyboard(b, s * .12 - .05, .17, r.uniform(-5, 5)); phone(b, -s * w * .36, -.02, s * 22); mug(b, s * .47, .10, ['#d8d4c8', '#7d2f28', '#3d5a72', '#c9b27a'][r.randint(4)], r.uniform(0, 360)); pens(b, -s * .33, -.25)
        with b.push(-s * w * .26, 0, .16, r.uniform(-12, 12)): papers(b, 5, .10, .06, sd)
        with b.push(s * w * .40, 0, -.10, r.uniform(-10, 10)): stack(b, r.uniform(.05, .16), sd + 5)
        if L[0] % 2: tray(b, -s * w * .15, -.20, s * 6, sd)
        if L[1] % 2: calc(b, -s * .40, .22, r.uniform(-25, 25))
        if L[2] % 3 == 0: desk_lamp(b, s * w * .28, -.27, r.uniform(-60, 60))
        if L[3] % 2: b.add(box(.11, .075, .23, .004, s * .62, .038, -.28), '#b8c7cc', .7, cell='flat'); b.add(pillow(.09, .05, .05, .6, 6, 4).mv(s * .62, .07, -.28), '#eeeeea', .9)
    if pc: tower(b, x + (z and 0) + .62 * cos(radians(a)), 0, z - .62 * sin(radians(a)), a) if False else None
def officechair(b, x=0, z=0, a=0, c='#26303c', arm=True):
    with b.push(x, 0, z, a):
        for i in range(5):
            t = i * 72 + 10; R = rot(t); b.add(extrude([(0, -.018), (.27, -.008), (.285, .002), (.27, .012), (0, .024)], .045, .006).mv(0, .085, 0, R), BLK, .45); b.add(cyl(.026, .018, 10, b=0, ax='x').mv(-.022, .026, 0).mv(r=rot(20)).mv(*(R @ A(.275, 0, 0)), rot(t)), '#141416', .5); b.add(cyl(.026, .018, 10, b=0, ax='x').mv(.006, .026, 0).mv(r=rot(20)).mv(*(R @ A(.275, 0, 0)), rot(t)), '#141416', .5)
        b.add(cyl(.027, .22, 16, y=.10), '#2a2b2d', .5); b.add(cyl(.018, .20, 14, y=.24), ST, .25, .9); b.add(box(.22, .04, .26, .01, 0, .435, 0), BLK, .5)
        b.add(pillow(.50, .11, .49, .28, 9, 8).mv(0, .435, .01), c, .9, cell='linen'); b.add(pillow(.46, .11, .50, .30, 8, 9, 1.).mv(r=rot(0, 84)).mv(0, .84, -.205), c, .9, cell='linen'); b.add(box(.36, .42, .02, .01, 0, .83, -.285).mv(r=rot(0, 0)), BLK, .5); b.add(tube([(0, .44, -.14), (0, .45, -.27), (0, .62, -.30)], .018, 8, 10), BLK, .5)
        if arm: [(b.add(tube([(e * .23, .455, .02), (e * .29, .47, .02), (e * .30, .60, .05), (e * .295, .665, .10)], .014, 6, 9), BLK, .5), b.add(box(.055, .03, .24, .012, e * .295, .68, .02), BLK, .5)) for e in (-1, 1)]
        b.solid(.5, .9, .5, mat='rubber', walk=False).shade(.42, .42, m=.3, k=.45)
def filecab(b, x=0, z=0, a=0, n=4, c='#8b938d', op=-1, w=.46):
    """서류함: 서랍 n 칸. op 번째는 반쯤 열려 있다"""
    h = n * .33 + .04
    with b.push(x, 0, z, a):
        b.add(box(w, h, .62, .006, 0, h / 2, 0), c, .42, .1, cell='metal')
        for i in range(n):
            y = .02 + i * .33 + .165; o = .30 if i == op else 0
            if o: b.add(box(w - .06, .24, o, .002, 0, y - .02, .31 + o / 2), '#5d625f', .5, .2); [b.add(box(w - .09, .235, .010, .002, 0, y + .012, .33 + k * .028).mv(r=rot(0, 0)), ['#c9b98a', '#b9a878', '#d6cba6'][k % 3], .85, cell='card') for k in range(9)]
            b.add(box(w - .022, .31, .018, .005, 0, y, .312 + o), c, .40, .1, cell='metal'); b.add(box(.12, .014, .020, .004, 0, y - .02, .330 + o), ST, .3, .8); b.add(box(.075, .045, .004, .001, 0, y + .06, .3225 + o), ST, .35, .8); b.add(quad(.062, .032, 0, y + .06, .325 + o), '#e8e2cc', .8)
        b.solid(w, h, .62, mat='steel').shade(w, .62, m=.3, k=.75)
def locker(b, x=0, z=0, a=0, n=3, c='#7f8f94', op=-1, h=1.80):
    w = .32
    with b.push(x, 0, z, a):
        W = n * w; b.add(box(W, h, .02, .002, 0, h / 2 + .06, -.24), c, .5, .1, cell='metal'); [b.add(box(.016, h, .48, 0, -W / 2 + i * w + (0 if 0 < i < n else (.008 if i == 0 else -.008)), h / 2 + .06, 0), c, .5, .1, cell='metal') for i in range(n + 1)]; [b.add(box(W, .016, .48, 0, 0, y, 0), c, .5, .1, cell='metal') for y in (.068, h + .052)]; [b.add(box(.03, .06, .03, .003, e * (W / 2 - .03), .03, f * .2), '#3a3d3e', .5) for e in (-1, 1) for f in (-1, 1)]
        for i in range(n):
            x0 = -W / 2 + (i + .5) * w; m = b.push(x0 - w / 2 + .006, 0, .242, -105 if i == op else 0)
            b.add(box(w - .012, h - .03, .016, .004, w / 2 - .006, h / 2 + .06, 0), c, .42, .1, cell='metal'); [b.add(box(.16, .008, .006, .002, w / 2 - .006, yy, .0085), '#1c1f20', .7) for k in range(4) for yy in (h - .10 - k * .026, .20 + k * .026)]; b.add(box(.026, .10, .018, .004, w - .05, h * .55, .014), ST, .3, .8); b.add(box(.09, .035, .003, .001, w / 2 - .006, h - .27, .009), '#e4e0d0', .7); m.pop()
            if i == op: b.add(box(w - .03, .012, .42, .001, x0, h - .22, -.01), c, .5, .1); coat(b, x0, h - .34, -.02, 1, ['#3c4a58', '#5a4c38'][i % 2]); [boot(b, x0 + e * .055, .08, .06, 8 * e) for e in (-1, 1)]
        b.solid(W, h + .06, .5, mat='steel').shade(W, .48, m=.3, k=.8)
def boot(b, x=0, y=0, z=0, a=0, c='#2a211a'):
    with b.push(x, y, z, a): b.add(extrude([(-.045, 0), (-.05, .19), (.05, .20), (.055, .09), (.12, .065), (.15, .035), (.15, 0)], .078, .022, smooth_deg=70).mv(r=rot(-90)), c, .6, cell='vinyl'); b.add(extrude([(-.05, -.006), (-.05, .016), (.155, .014), (.155, -.006)], .088, .006).mv(r=rot(-90)), '#141414', .8)
def coat(b, x=0, y=1.6, z=0, a=0, c='#3a4654', L=.72):
    """옷걸이에 걸린 웃옷"""
    def f(u, v):
        t = u * TAU; w = .19 + .05 * v - .10 * max(0, .12 - v) * 6; d = .055 + .035 * v; q = 1 + .10 * sin(t * 5 + v * 3) * v; return x + w * sin(t) * q, y - v * L - .02 * abs(sin(t)) * (1 - v), z + d * cos(t) * q
    b.add(sheet(f, 26, 9), c, .92, cell='linen')
    for e in (-1, 1): b.add(tube([(x + e * .15, y - .06, z), (x + e * .23, y - .22, z + .01), (x + e * .24, y - .42, z + .03), (x + e * .23, y - .60, z + .05)], [.06, .058, .052, .046], 10, 10, cap=False), c, .92, cell='linen')
    b.add(tube([(x - .17, y - .07, z), (x, y + .02, z), (x + .17, y - .07, z)], .006, 6), ST, .3, .8); b.add(tube([(x, y + .02, z), (x, y + .06, z), (x + .012, y + .085, z), (x + .024, y + .07, z)], .003, 5, 8), ST, .3, .8)
def shelfbinders(b, w=.8, y=0, z=0, sd=0, k=1, fill=.9):
    """책꽂이 한 칸: 서류철이나 책"""
    r = np.random.RandomState(sd); cw = .60 if k else .50; hh = .32 if k else .24; x = -w / 2 + .01
    while x < w / 2 * (fill * 2 - 1): t = min(cw, w / 2 - x - .01); 
    return
def binders(b, w=.8, y=0, z=0, sd=0, kind=1, fill=1.):
    r = np.random.RandomState(sd); n = 8 if kind else 17; u0, v0, u1, v1, sz = b.at['bind' if kind else 'books']; P = [(38, 62, 104), (32, 34, 38), (122, 38, 34), (48, 88, 62), (96, 98, 102), (152, 128, 74)]; x = -w / 2 + .006
    while x < w / 2 * (2 * fill - 1) - .03:
        i = r.randint(n); t = r.uniform(.06, .075) if kind else r.uniform(.018, .042); h = .315 if kind else r.uniform(.19, .25); d = .27 if kind else .17
        if r.rand() < .06: x += t * r.uniform(.4, 1.2); continue
        tl = r.uniform(3, 11) if r.rand() < .12 else r.uniform(-.8, .8); c = np.array(P[r.randint(6)]) / 255; R = rot(0, 0, -tl); q = box(t - .003, h, d, 0, 0, h / 2, 0); b.add(q.mv(x + t / 2, y, z, R), c ** 2.2 * .9, .55, cell='flat')
        a = (u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n); m = quad(t - .004, h * .985, 0, h / 2, d / 2 + .0012).mv(x + t / 2, y, z, R); s = b.L; b.add(m, '#ffffff', .5, cell='bind' if kind else 'books', full=True); L = s[-1]; L['U'][:, 0] = np.where(m.T[:, 0] > .5, a[1] - .0006, a[0] + .0006); x += t + (.05 if abs(tl) > 3 else 0)
def bookcase(b, x=0, z=0, a=0, w=.9, h=1.8, d=.36, n=5, c=OAK, sd=0, glass=False, kind=None):
    with b.push(x, 0, z, a):
        [b.add(box(.02, h, d, 0, e * (w / 2 - .01), h / 2, 0), c, .55, cell='wood') for e in (-1, 1)]; b.add(box(w, h, .008, 0, 0, h / 2, -d / 2 + .004), c, .6, cell='wood'); r = np.random.RandomState(sd)
        for i in range(n + 1):
            y = .05 + i * (h - .07) / n; b.add(box(w - .04, .02, d - .01, 0, 0, y, 0), c, .55, cell='wood')
            if i < n:
                q = r.rand(); k = (kind if kind is not None else int(r.rand() < .65)); y1 = y + .01
                if q < .72: binders(b, w - .06, y1, -.02, sd * 7 + i, k, r.uniform(.5, 1.))
                elif q < .88: [boxfile(b, -w / 2 + .20 + j * .30, y1, 0, r.uniform(-6, 6), sd + j) for j in range(int((w - .1) / .30))]
                else:
                    with b.push(-w * .2, y1, 0): stack(b, .12, sd + i)
                    with b.push(w * .2, y1, 0): stack(b, .07, sd + i + 3)
        b.add(box(w - .04, .05, .015, .002, 0, .025, d / 2 - .03), c, .6, cell='wood')
        if glass: [(b.add(box(.012, h - .1, .012, .002, e * f, h / 2 + .01, d / 2 + .006), ST, .4, .7), 0) for e in (-1, 1) for f in (w / 2 - .02, .01)]
        b.solid(w, h, d, mat='wood').shade(w, d, m=.28, k=.75)
def boxfile(b, x=0, y=0, z=0, a=0, sd=0):
    with b.push(x, y, z, a): b.add(box(.26, .20 + .06 * hs(sd), .30, .003, 0, .11, 0), '#ffffff', .85, cell='card'); b.add(quad(.12, .075, 0, .12, .1525), '#ffffff', .8, cell='kraft', full=True)
def carton(b, x=0, y=0, z=0, a=0, w=.42, h=.32, d=.34, op=False, sd=0, lab='kraft'):
    with b.push(x, y, z, a):
        if op:
            t = .006; [b.add(box(w, h, t, .001, 0, h / 2, e * d / 2), '#ffffff', .85, cell='card') for e in (-1, 1)]; [b.add(box(t, h, d, .001, e * w / 2, h / 2, 0), '#ffffff', .85, cell='card') for e in (-1, 1)]; b.add(box(w, t, d, .001, 0, t / 2, 0), '#d8c8b0', .85, cell='card')
            for e in (-1, 1): b.add(box(w - .01, .004, d * .48, .001, 0, 0, e * d * .24).mv(r=rot(0, e * (32 + 30 * hs(sd + e)))).mv(0, h, e * d / 2), '#ffffff', .85, cell='card'); b.add(box(w * .48, .004, d - .02, .001, e * w * .24, 0, 0).mv(r=rot(0, 0, -e * (50 + 30 * hs(sd + 5 + e)))).mv(e * w / 2, h, 0), '#ffffff', .85, cell='card')
            with b.push(0, h * .45, 0): stack(b, h * .4, sd, w * .55, d * .8)
        else: b.add(box(w, h, d, .004, 0, h / 2, 0), '#ffffff', .85, cell='card'); b.add(box(w + .001, .0015, .05, 0, 0, h, 0), '#b99a62', .3); [b.add(quad(.05, .07, 0, h - .034, 0).mv(e * (w / 2 + .0012), 0, 0, rot(90 * e)), '#b99a62', .3) for e in (-1, 1)]
        b.add(quad(.13, .085, -w * .18, h * .45, d / 2 + .0042 if op else d / 2 + .0015), '#ffffff', .8, cell=lab, full=True); b.solid(w, h, d, mat='card').shade(w, d, m=.2, k=.7)
def cooler(b, x=0, z=0, a=0):
    """생수통이 얹힌 물통대"""
    with b.push(x, 0, z, a):
        b.add(box(.31, .96, .32, .014, 0, .48, 0), '#d6d3c8', .4, cell='metal'); b.add(box(.26, .20, .01, .004, 0, .74, .162), '#8f9496', .4); b.add(box(.20, .02, .09, .004, 0, .655, .19), '#4a4d4e', .5); [(b.add(cyl(.014, .05, 10, x=e * .05, y=.76, z=.185), c, .3), b.add(box(.024, .012, .05, .003, e * .05, .82, .195), c, .3)) for e, c in ((-1, '#b0261e'), (1, '#2456a0'))]; b.add(box(.25, .48, .006, .004, 0, .30, .162), '#c9c6ba', .4)
        b.add(lathe([(0, 0), (.028, 0), (.03, .05), (.10, .10), (.134, .14), (.136, .20), (.130, .215), (.136, .23), (.136, .30), (.130, .315), (.136, .33), (.136, .38), (.12, .42), (0, .425)], 26).mv(0, .955, 0), '#6fa3c4', .08); b.add(lathe([(.1372, .20), (.1372, .30)], 26, 0.6, 2.5).mv(0, .97, 0), '#2f6f9e', .4); b.solid(.31, 1.36, .32, mat='steel').shade(.31, .32, m=.25, k=.7)
def fridge(b, x=0, z=0, a=0, h=1.35, c='#d9d8d0'):
    with b.push(x, 0, z, a):
        b.add(box(.54, h - .03, .50, .02, 0, h / 2 + .015, -.02), c, .35, cell='metal'); y = h * .70; b.add(box(.54, h * .28, .05, .016, 0, y + h * .155, .262), c, .30, cell='metal'); b.add(box(.54, y - .05, .05, .016, 0, .045 + (y - .05) / 2, .262), c, .30, cell='metal'); [b.add(box(.02, l, .026, .006, -.22, yy, .298), ST, .3, .7) for l, yy in ((.16, y + .13), (.28, y - .22))]; b.add(quad(.10, .13, .10, y - .12, .2885), '#ffffff', .7, cell='doc5', full=True); b.add(quad(.075, .10, .14, y + .14, .2885), '#ffffff', .7, cell='photo0', full=True); b.solid(.54, h, .56, mat='steel').shade(.54, .54, m=.3, k=.8)
def sink(b, x=0, z=0, a=0, w=1.2, c='#b9b6a8', stuff=True):
    """탕비실 개수대와 위 찬장"""
    with b.push(x, 0, z, a):
        b.add(box(w, .74, .50, .006, 0, .46, 0), c, .5, cell='metal'); b.add(box(w - .04, .09, .44, .004, 0, .045, -.02), '#2c2d2e', .7); n = round(w / .4)
        for i in range(n): x0 = -w / 2 + (i + .5) * w / n; b.add(box(w / n - .012, .70, .018, .004, x0, .47, .256), c, .42, cell='metal'); b.add(box(.09, .012, .02, .003, x0, .77, .274), ST, .3, .8)
        sx = w * .22; sw, sd_ = .42, .34                                                               # 개수통 구멍
        for q in ((-w / 2, sx - sw / 2, -.27, .27), (sx + sw / 2, w / 2, -.27, .27), (sx - sw / 2, sx + sw / 2, -.27, -.03 - sd_ / 2 + .03), (sx - sw / 2, sx + sw / 2, .0 + sd_ / 2, .27)): b.add(box(q[1] - q[0], .025, q[3] - q[2], .003, (q[0] + q[1]) / 2, .845, (q[2] + q[3]) / 2), '#b4b7b8', .28, .85, cell='galv')
        z0, z1 = -sd_ / 2, sd_ / 2; [b.add(m, '#9a9d9e', .3, .85, cell='galv') for m in (quad(sw, .16, sx, .77, z0), quad(sw, .16).mv(sx, .77, z1, rot(180)), quad(sd_, .16).mv(sx - sw / 2, .77, 0, rot(90)), quad(sd_, .16).mv(sx + sw / 2, .77, 0, rot(-90)), flat(sw, sd_, sx, .692, 0))]; b.add(cyl(.03, .004, 14, x=sx, y=.692), '#3a3c3d', .4, .8)
        b.add(box(w, .06, .018, .004, 0, .885, -.262), '#b4b7b8', .3, .8, cell='galv'); b.add(cyl(.022, .03, 14, x=sx, y=.857, z=-.215), CHR, .18, 1); b.add(tube([(sx, .88, -.215), (sx, 1.05, -.215), (sx, 1.12, -.17), (sx, 1.09, -.08), (sx, 1.05, -.07)], .010, 8, 16), CHR, .18, 1); [b.add(box(.05, .012, .012, .004, sx + e * .05, .90, -.215), CHR, .18, 1) for e in (-1, 1)]
        if stuff:
            with b.push(-w * .26, .858, -.02): kettle(b, -.10, 0, 30); mug(b, .10, .08, '#d8d4c8', 40); mug(b, .17, -.03, '#7d2f28', 160); b.add(box(.17, .10, .12, .003, .05, .05, -.17), '#ffffff', .6, cell='flat'); b.add(quad(.165, .095, .05, .05, -.1085), '#ffffff', .5, cell='coffee', full=True); ph(b, 'multi_cleaner_bottle', -.28, 0, -.16, 20)
        b.solid(w, .86, .54, mat='steel').shade(w, .5, m=.3, k=.8)
CHR = '#c3c7c9'
def cupboard(b, x=0, y=1.45, z=0, a=0, w=1.2, c='#b9b6a8', h=.6):
    with b.push(x, y, z, a):
        b.add(box(w, h, .32, .005, 0, h / 2, .16), c, .5, cell='metal'); n = round(w / .4)
        for i in range(n): x0 = -w / 2 + (i + .5) * w / n; b.add(box(w / n - .01, h - .01, .016, .004, x0, h / 2, .329), c, .42, cell='metal'); b.add(box(.012, .09, .018, .003, x0 + (.13 if i % 2 == 0 else -.13), .10, .345), ST, .3, .8)
        b.solid(w, h, .33, 0, 0, .165, 'steel', False)
def kettle(b, x=0, z=0, a=0, c='#b9bcbd'):
    with b.push(x, 0, z, a): b.add(lathe([(0, .004), (.082, .004), (.088, .012), (.086, .10), (.070, .165), (.045, .185), (.012, .192), (.014, .205), (0, .212)], 24), c, .25, .85); b.add(tube([(.078, .07, 0), (.12, .10, 0), (.135, .15, 0)], [.018, .013, .010], 10, 8), c, .25, .85); b.add(tube([(-.06, .16, 0), (-.05, .235, 0), (.04, .245, 0), (.06, .165, 0)], .008, 8, 14), BLK, .5)
def microwave(b, x=0, y=0, z=0, a=0):
    with b.push(x, y, z, a): b.add(box(.46, .27, .34, .008, 0, .145, 0), '#cfccc0', .4, cell='metal'); b.add(box(.32, .23, .012, .005, -.06, .145, .173), '#24262a', .25); b.add(quad(.26, .16, -.06, .145, .1805), '#ffffff', .15, cell='scr', full=True); b.add(box(.10, .23, .012, .003, .165, .145, .173), '#8d8f8c', .4); b.add(quad(.075, .085, .165, .12, .1805), '#ffffff', .5, cell='dial', full=True); b.add(box(.075, .025, .003, .001, .165, .215, .1805), '#12301c', .2)
def printer(b, x=0, y=0, z=0, a=0):
    with b.push(x, y, z, a): b.add(box(.42, .22, .38, .014, 0, .115, 0), '#c4c1b4', .45, cell='metal'); b.add(box(.34, .02, .16, .004, 0, .225, .06), '#5b5e5e', .5); b.add(box(.30, .012, .20, .003, 0, .055, .27), '#8f918d', .5); b.add(quad(.16, .08).mv(-.10, .235, .15, rot(0, -50)), '#ffffff', .5, cell='prn', full=True); [b.add(flat(.21, .29, .0, .240 + i * .002, .04, i * 5), cell=f'doc{i}', full=True, ro=.8) for i in range(2)]; b.add(box(.26, .15, .02, .005, 0, .29, -.16).mv(r=rot(0, 0)), '#b0aea2', .5); b.solid(.42, .24, .38, mat='steel', walk=False)
def copier(b, x=0, z=0, a=0):
    with b.push(x, 0, z, a):
        b.add(box(.62, .86, .60, .012, 0, .47, 0), '#c9c6ba', .42, cell='metal'); b.add(box(.64, .035, .62, .010, 0, .925, 0), '#bdbab0', .4, cell='metal'); b.add(box(.62, .07, .52, .014, 0, .975, -.04), '#a8a69d', .42, cell='metal'); [(b.add(box(.56, .15, .02, .006, 0, .16 + i * .17, .302), '#bcb9ad', .42, cell='metal'), b.add(box(.16, .02, .02, .004, 0, .20 + i * .17, .314), '#5a5c5b', .5)) for i in range(3)]; b.add(box(.56, .10, .02, .004, 0, .72, .295), '#303234', .5); b.add(box(.62, .02, .11, .004, 0, .935, .30).mv(r=rot(0, 0)), '#7a7c79', .4); b.add(flat(.26, .085, .12, .9465, .30), '#ffffff', .4, cell='prn', full=True); b.add(box(.26, .02, .34, .006, .42, .62, .02).mv(r=rot(0, 0)), '#a8a69d', .5); [b.add(cyl(.03, .02, 12, b=.004, ax='x', x=e * .26 - .01, y=.03, z=f * .24), '#1c1c1e', .6) for e in (-1, 1) for f in (-1, 1)]; b.add(quad(.15, .20, -.12, .43, .3145), '#ffffff', .7, cell='doc5', full=True); b.solid(.62, 1.0, .62, mat='steel').shade(.62, .6, m=.32, k=.8)
def trash(b, x=0, z=0, sd=0, c='#3b4a58'):
    with b.push(x, 0, z): b.add(lathe([(0, .008), (.105, .008), (.11, .012), (.135, .30), (.141, .305), (.141, .312), (.131, .31), (.107, .02)], 22), c, .5); r = np.random.RandomState(sd); [ball(b, r.uniform(-.07, .07), .22 + .03 * r.rand(), r.uniform(-.07, .07), .045, r.randint(99)) for i in range(5)]; [ball(b, *q, .034, sd + i) for i, q in enumerate(((.24, .03, .10), (-.12, .03, .26)))]; b.shade(.2, .2, m=.16, k=.6); b.solid(.24, .3, .24, mat='rubber', walk=False)
def ball(b, x, y, z, r=.04, sd=0):
    """구겨진 종이"""
    q = np.random.RandomState(sd); m = lathe([(r * sin(t), -r * cos(t)) for t in np.linspace(.01, pi - .01, 5)], 6); P = m.P * (1 + .3 * (np.array([hs(round(p[0] * 900) + round(p[1] * 700) * 3 + round(p[2] * 800) * 7 + sd) for p in m.P])[:, None] - .5)); b.add(smooth(P, m.I, m.T, 20).mv(x, y, z), '#dedacb', .9)
def bin5(b, x=0, z=0, a=0, c='#2f5a48'):
    with b.push(x, 0, z, a): b.add(box(.36, .56, .30, .03, 0, .29, 0), c, .5); b.add(box(.38, .10, .32, .03, 0, .60, 0), c, .45); b.add(box(.24, .06, .01, .004, 0, .60, .158), '#111312', .6); b.solid(.36, .65, .3, mat='rubber', walk=False).shade(.36, .3, m=.2)
def coatstand(b, x=0, z=0, sd=0):
    with b.push(x, 0, z): b.add(cyl(.018, 1.68, 12, .014, y=.02), WAL, .5, cell='wood'); [b.add(tube([(0, .20, 0), (.13 * cos(t), .12, .13 * sin(t)), (.22 * cos(t), .015, .22 * sin(t))], .013, 7, 10), WAL, .5, cell='wood') for t in (0, 1.57, 3.14, 4.71)]; [b.add(tube([(0, h, 0), (.10 * cos(t), h + .02, .10 * sin(t)), (.13 * cos(t), h + .07, .13 * sin(t))], .010, 7, 8), WAL, .5, cell='wood') for h in (1.45, 1.62) for t in (.8, 2.9, 5.0)]; coat(b, .10, 1.50, .08, 0, ['#3a4654', '#4e4636', '#5b2f2a'][sd % 3]); b.solid(.12, 1.7, .12, mat='wood', walk=False)
def clothhat(b, x, y, z, c='#c9a020', a=0):
    """안전모"""
    with b.push(x, y, z, a): m = lathe([(.115 * sin(t) ** .9, .115 * cos(t) * 1.12) for t in np.linspace(pi / 2, .01, 9)], 24); b.add(Mesh(m.P * A(.95, 1, 1.18), m.N, m.T, m.I), c, .3); b.add(extrude([(.118 * cos(t) * .95 * (1.0 if sin(t) < 0 else 1.0), .138 * sin(t) * (1.0 if sin(t) < 0 else 1.28)) for t in np.linspace(0, TAU, 28)[:-1]], .006, .002).mv(0, .004, 0, rot(0, 90)), c, .32); b.add(box(.02, .012, .20, .004, 0, .124, 0), c, .3)
def fan(b, x=0, z=0, a=0, h=.95, c='#d2cfc2'):
    """선풍기"""
    with b.push(x, 0, z, a):
        b.add(cyl(.17, .035, 30, .15, .012), c, .4); b.add(cyl(.016, h - .1, 12, y=.03), ST, .3, .8); b.add(cyl(.05, .12, 18, .045, .01, ax='z').mv(0, h, -.10), c, .4); y = h
        for z_, r in ((.045, .19), (.085, .10), (-.0, .185)): b.add(tube([(r * cos(t), y + r * sin(t), z_) for t in np.linspace(0, TAU, 21)[:-1]], .0035, 4, closed=True), CHR, .3, .8)
        for i in range(18): t = i / 18 * TAU; b.add(tube([(.03 * cos(t), y + .03 * sin(t), .088), (.12 * cos(t), y + .12 * sin(t), .078), (.188 * cos(t), y + .188 * sin(t), .045), (.185 * cos(t), y + .185 * sin(t), .0), (.06 * cos(t), y + .06 * sin(t), -.03)], .0018, 3, cap=False), CHR, .35, .7)
        for i in range(3):
            def f(u, v, i=i): t = i * 2.094 + (u - .5) * 1.3; r = .03 + .13 * v; return r * cos(t), y + r * sin(t), .028 + (u - .5) * .04
            b.add(sheet(f, 5, 4, face=(0, 0, 1)), '#4f7a94', .25)
        b.add(cyl(.03, .02, 16, b=.004, ax='z').mv(0, y, .075), c, .4); b.shade(.26, .26, m=.18); b.solid(.3, h, .16, mat='steel', walk=False)
def heater(b, x=0, z=0, a=0):
    """석유 난로"""
    with b.push(x, 0, z, a): b.add(cyl(.22, .04, 28, .22, .008), '#4a4d4c', .5); b.add(cyl(.16, .16, 28, .16, .01, y=.04), '#a83a2a', .4); b.add(cyl(.15, .30, 28, y=.20), '#26282a', .5, .4); [b.add(tube([(.165 * cos(t), .20, .165 * sin(t)), (.165 * cos(t), .52, .165 * sin(t))], .003, 5), CHR, .3, .8) for t in np.linspace(0, TAU, 19)[:-1]]; b.add(cyl(.18, .03, 28, .17, .008, y=.50), '#a83a2a', .4); b.add(cyl(.10, .02, 24, y=.53), '#5a5c5c', .5, .5); b.push(0, .55, 0); kettle(b, 0, 0, 40, '#c2a84a'); b.pop(); b.solid(.4, .56, .4, mat='steel').shade(.42, .42, m=.22)
def whiteboard(b, x=0, y=1.45, z=0, a=0, w=1.5, cell='board'):
    with b.push(x, y, z, a): h = w * .525; b.keep(w, h); b.add(box(w, h, .016, .002, 0, 0, .012), '#e6e8e6', .3); b.add(quad(w - .02, h - .02, 0, 0, .0208), '#ffffff', .22, cell=cell, full=True); [b.add(m, ST, .3, .8) for m in (box(w + .03, .022, .026, .004, 0, h / 2, .014), box(w + .03, .022, .026, .004, 0, -h / 2, .014), box(.022, h, .026, .004, -w / 2 - .004, 0, .014), box(.022, h, .026, .004, w / 2 + .004, 0, .014))]; b.add(box(w * .5, .012, .06, .003, 0, -h / 2 - .012, .045), ST, .35, .7); [b.add(cyl(.008, .12, 8, ax='x').mv(-.2 + i * .15, -h / 2 + .003, .05), c, .4) for i, c in enumerate(('#1b2c70', '#a02018', '#1a1a1c'))]; b.add(box(.13, .035, .05, .005, .28, -h / 2 + .012, .048), '#26384e', .8)
def hang(b, cell, w, x=0, y=1.6, z=0, a=0, frame=None, tl=0, curl=.0):
    """벽에 붙인 종이 한 장. 아래가 조금 들렸다"""
    e = b.at[cell][4]; h = w * e[1] / e[0]
    with b.push(x, y, z, r=rot(a) @ rot(0, 0, tl)):
        b.keep(w, h)
        if frame: b.add(quad(w, h, 0, 0, .010), '#ffffff', .25, cell=cell, full=True); [b.add(m, frame, .5, cell='wood') for m in (box(w + .05, .026, .022, .004, 0, h / 2 + .011, .010), box(w + .05, .026, .022, .004, 0, -h / 2 - .011, .010), box(.026, h, .022, .004, -w / 2 - .011, 0, .010), box(.026, h, .022, .004, w / 2 + .011, 0, .010))]
        else: b.add(sheet(lambda u, v: ((u - .5) * w, (.5 - v) * h, .003 + curl * (v ** 3) * (1 + .5 * (u - .5))), 2, 4, face=(0, 0, 1)).mv(), '#ffffff', .75, cell=cell, full=True); L = b.L[-1]; u0, v0, u1, v1, *_ = b.at[cell]; L['U'][:, 1] = v0 + v1 - L['U'][:, 1]
def outlet(b, x=0, y=.30, z=0, a=0, plug=True, cord=None):
    with b.push(x, y, z, a):
        b.add(box(.075, .075, .010, .003, 0, 0, .005), '#d9d4c4', .4); b.add(quad(.070, .070, 0, 0, .0107), '#ffffff', .4, cell='outl', full=True)
        if plug: b.add(cyl(.018, .03, 12, .015, .003, ax='z').mv(0, 0, .011), '#1c1c1e', .5); b.add(tube(cord or [(0, 0, .04), (.02, -.12, .05), (.08, -y + .012, .06), (.30, -y + .006, .10), (.55, -y + .005, .05)], .0035, 6, 18), '#1c1c1e', .6)
def powerstrip(b, x=0, z=0, a=0):
    with b.push(x, 0, z, a): b.add(box(.32, .035, .052, .006, 0, .018, 0), '#d8d4c6', .4); [b.add(cyl(.017, .002, 12, x=-.11 + i * .065, y=.0355), '#a9a698', .5) for i in range(4)]; [b.add(cyl(.016, .03, 10, .013, .003, x=-.11 + i * .065, y=.037), '#1c1c1e', .5) for i in (0, 2)]; [b.add(tube([(-.11 + i * .065, .06, 0), (-.11 + i * .065, .075, .025), (-.10 + i * .07, .04, .07), (-.06 + i * .09, .005, .12), (.05 + i * .10, .005, .09), (.12 + .12 * i, .005, -.08), (.10 * i, .005, -.25)], .0035, 6, 14), '#1c1c1e', .6) for i in (0, 2)]; b.add(tube([(.16, .018, 0), (.24, .006, .02), (.40, .005, -.06), (.55, .005, -.02)], .004, 6, 12), '#d0ccc0', .6)
def wiremold(b, pts, w=.022, c='#cfcabb'):
    """벽을 따라간 전선 몰딩. pts 는 벽면 위의 점(바깥으로 z)"""
    for p, q in zip(pts, pts[1:]):
        p, q = A(*p), A(*q); d = q - p; L = np.linalg.norm(d); b.add(box(L + w if abs(d[1]) < 1e-6 else w, w if abs(d[1]) < 1e-6 else L + w, .012, .003, *((p + q) / 2 + A(0, 0, .006))), c, .5)
def blind(b, w, h, x=0, y=0, z=0, a=0, drop=.7, tilt=35, broken=0, sd=0, c='#c9c5b4'):
    """창의 가로 살 가리개. (x, y) 는 창 위 가운데, drop: 내려온 만큼"""
    with b.push(x, y, z, a):
        b.add(box(w, .045, .05, .005, 0, -.022, 0), c, .5, cell='metal'); n = int(h * drop / .042); r = np.random.RandomState(sd)
        for i in range(n):
            yy = -.06 - i * .042; t = tilt + r.uniform(-4, 4); q = 0 if i < n - broken else r.uniform(-9, 9); b.add(quad(w - .02, .038).mv(r=rot(0, 90 + t, q)).mv(r.uniform(-.004, .004), yy + (0 if q == 0 else r.uniform(-.03, .01)), 0), c, .45)
        b.add(box(w - .015, .016, .03, .003, 0, -.07 - n * .042, 0), c, .5); [b.add(tube([(e * w * .36, -.04, .0), (e * w * .36, -.07 - n * .042, 0)], .0013, 4), '#b8b4a4', .7) for e in (-1, 0, 1)]; b.add(tube([(w * .46, -.03, .03), (w * .46, -h * .75, .034)], .002, 4), '#d8d4c4', .7)
def sofa(b, x=0, z=0, a=0, c='#ffffff'):
    with b.push(x, 0, z, a): ph(b, 'sofa_02', c=c, ro=.55); b.solid(1.8, .42, .8, mat='rubber'); b.solid(1.8, .72, .22, 0, 0, -.3, 'rubber').shade(1.75, .75, m=.35, k=.8)
def lowtable(b, x=0, z=0, a=0, w=1.0, d=.5, h=.42, c=WAL):
    with b.push(x, 0, z, a): b.add(box(w, .03, d, .006, 0, h, 0), c, .35, cell='wood'); b.add(box(w - .12, .016, d - .10, .003, 0, .14, 0), c, .5, cell='wood'); [b.add(box(.045, h - .015, .045, .005, e * (w / 2 - .05), h / 2 - .008, f * (d / 2 - .05)), c, .45, cell='wood') for e in (-1, 1) for f in (-1, 1)]; b.solid(w, h + .015, d, mat='wood').shade(w, d, m=.3, k=.45)
def table(b, x=0, z=0, a=0, w=1.6, d=.8, h=.74, top='#c9c4b6', leg='#6a6e70'):
    with b.push(x, 0, z, a): b.add(box(w, .032, d, .004, 0, h - .016, 0), top, .4, cell='wood'); b.add(box(w + .004, .024, d + .004, .003, 0, h - .018, 0), '#4a4640', .5); [b.add(box(.035, h - .03, .035, .004, e * (w / 2 - .06), h / 2 - .016, f * (d / 2 - .06)), leg, .45, .5, cell='metal') for e in (-1, 1) for f in (-1, 1)]; [b.add(box(w - .12, .04, .02, .003, 0, h - .055, f * (d / 2 - .06)), leg, .45, .5, cell='metal') for f in (-1, 1)]; b.solid(w, .04, d, 0, h - .04, 0, 'wood', False); b.boxes[-1]['walk'] = True; b.shade(w, d, m=.4, k=.35)
def hydrant(b, x=0, y=.35, z=0, a=0):
    """벽 속 소화전 함"""
    with b.push(x, y, z, a): b.add(box(.66, .92, .11, .006, 0, .46, .05), '#a9a79c', .4, .2, cell='metal'); b.add(box(.60, .56, .012, .004, 0, .32, .111), '#8e1d16', .4, cell='metal'); b.add(box(.60, .24, .012, .004, 0, .75, .111), '#a9a79c', .4, .1, cell='metal'); b.add(quad(.36, .144, 0, .36, .118), '#ffffff', .4, cell='hyd', full=True); b.add(cyl(.045, .03, 20, .03, .01, ax='z').mv(0, .77, .117), '#a3160e', .15); b.add(box(.03, .10, .02, .004, .25, .34, .125), ST, .3, .8); b.add(cyl(.02, .012, 14, ax='z').mv(.16, .77, .117), '#1c1c1e', .5); b.solid(.66, .92, .12, 0, 0, .06, 'steel', False)
def doorsign(b, n, x=0, y=1.72, z=0, a=0):
    with b.push(x, y, z, a): b.keep(.3, .12); b.add(box(.27, .088, .008, .002, 0, 0, .004), '#8d9092', .3, .6); b.add(quad(.256, .08, 0, 0, .0088), '#ffffff', .4, cell=f'tag{n}', full=True)
def doorframe(b, w, h, t, c='#7d5a3a', kind='wood', sill=True, y0=0., fr=.055, lap=.012, hinge=1, stop=True, jt=.024):
    """문틀: 벽 두께 t 를 감싸는 안쪽 판, 양쪽 문선, 문지방, 경첩 자국, 문받이 턱. 가운데가 0, 벽 앞뒤가 z"""
    cell = dict(wood='wood', metal='metal', plank='plank')[kind]; me = .2 if kind == 'metal' else 0; ro = .45 if kind == 'metal' else .6; T_ = t + lap * 2; b.keep(w + .3, h + .2, 0, h / 2)
    for e in (-1, 1):
        b.add(box(jt, h - y0, T_, 0, e * (w / 2 - jt / 2), (h + y0) / 2, 0), c, ro, me, cell=cell); stop and b.add(box(.013, h - y0 - .02, .035, .002, e * (w / 2 - .030), (h + y0) / 2, -.045), c, ro, me, cell=cell)
        for f in (-1, 1): b.add(box(fr, h - y0 + fr, .020, .004, e * (w / 2 + fr / 2 - .006), (h + y0 + fr) / 2, f * (t / 2 + .009)), c, ro, me, cell=cell)
    b.add(box(w - .02, jt, T_, 0, 0, h - jt / 2, 0), c, ro, me, cell=cell)
    for f in (-1, 1): b.add(box(w - .012, fr, .020, .004, 0, h + fr / 2 - .006, f * (t / 2 + .009)), c, ro, me, cell=cell)
    if hinge: [(b.add(box(.004, .095, .034, .001, hinge * (w / 2 - jt - .0015), y0 + yy, .012), '#7c7f80', .35, .8, cell='metal'),) for yy in (.24, 1.05, 1.82) if y0 + yy < h - .1]; b.add(box(.004, .12, .022, .001, -hinge * (w / 2 - jt - .0015), y0 + 1.0, .008), '#8b8e8f', .3, .8); b.add(box(.005, .04, .010, .001, -hinge * (w / 2 - jt - .0018), y0 + 1.0, .008), '#0c0c0d', .8)
    if sill: b.add(box(w - .02, .016, T_ - .01, .004, 0, y0 + .008, 0), '#8f9293' if kind == 'metal' else c, .4 if kind == 'metal' else .6, .7 if kind == 'metal' else 0, cell='galv' if kind == 'metal' else 'wood')
# ---- 연장과 차고 ----
def toolboard(b, x=0, y=1.55, z=0, a=0, w=1.6, h=.9):
    """연장 걸이판"""
    with b.push(x, y, z, a):
        b.add(box(w, h, .018, .002, 0, 0, .012), '#5d7a68', .6, cell='metalw'); X = lambda i: -w / 2 + .10 + i * .115
        for i in range(6): L = .16 + .03 * i; b.add(extrude([(-.007, 0), (.007, 0), (.010, L), (.022, L + .02), (.020, L + .05), (.008, L + .035), (-.008, L + .035), (-.020, L + .05), (-.022, L + .02), (-.010, L)], .006, .0015).mv(X(i), .06, .030), ST, .3, .9)
        for i in range(5): b.add(cyl(.013, .09, 10, .011, .003).mv(X(6 + i), .24, .038), ['#b32a1e', '#c99a1c', '#1f1f21', '#b32a1e', '#24507a'][i], .35); b.add(cyl(.0035, .10 + .02 * i, 7).mv(X(6 + i), .13 - .02 * i, .038), ST, .3, .9)
        for i in range(3): q = X(i * 1.6) + .02; b.add(cyl(.012, .26, 9).mv(q, -.36, .036), PIN, .6, cell='wood'); b.add(box(.10, .028, .026, .005, q, -.10, .036), '#4b4e50', .35, .8)
        b.add(extrude([(-.22, 0), (.10, -.045), (.10, .05), (.03, .06), (-.22, .02)], .002, .0004).mv(X(7), -.18, .03), ST, .25, .9); b.add(box(.10, .10, .02, .008, X(7) + .15, -.17, .03), OAK, .5, cell='wood'); [b.add(tube([(X(10) + r * cos(t), -.18 + r * sin(t), .035 + .004 * k) for t in np.linspace(0, TAU, 15)[:-1]], .006, 4, closed=True), ['#c2561c', '#1d1d1f', '#24507a'][k], .5) for k, r in enumerate((.10, .092, .085))]
        ph(b, 'pipe_wrench', X(11) + .02, .06, .035, r=rot(0, 0, 0)); [b.add(cyl(.004, .03, 4, ax='z').mv(X(i), .30, .02), '#2b2d2e', .4, .8) for i in range(12)]; b.solid(w, h, .05, 0, -h / 2, .03, 'steel', False)
def workbench(b, x=0, z=0, a=0, w=2.0, d=.65, sd=0):
    with b.push(x, 0, z, a):
        b.add(box(w, .05, d, .005, 0, .84, 0), '#8a6a45', .6, cell='plank'); [b.add(box(.06, .815, .06, .004, e * (w / 2 - .06), .408, f * (d / 2 - .05)), '#4c5a52', .5, .3, cell='metalw') for e in (-1, 1) for f in (-1, 1)]; b.add(box(w - .1, .03, d - .1, .003, 0, .22, 0), '#6a5236', .7, cell='plank'); b.add(box(w - .1, .10, .025, .004, 0, .765, d / 2 - .05), '#4c5a52', .5, .3, cell='metalw'); r = np.random.RandomState(sd)
        with b.push(0, .866, 0):
            ph(b, 'Drill_01', -w * .30, .09, .08, 30, r=rot(30, 90)); ph(b, 'garden_gloves_01', w * .06, 0, .12, 50); ph(b, 'pipe_wrench', -w * .10, .015, -.10, r=rot(70, 90)); ph(b, 'wooden_hammer_01', w * .22, .012, .10, r=rot(-50, 90)); [paintcan(b, w * .36 + e * .14, 0, -.16 + .1 * e, c) for e, c in ((0, '#8a2a20'), (1, '#4a6a80'))]; [b.add(cyl(.018, .035 + .02 * hs(i), 12, b=.002, x=-w * .42 + i * .045, z=-.2), ST, .35, .8) for i in range(6)]; b.add(box(.30, .003, .22, .001, -w * .05, .002, .14).mv(r=rot(8)), '#5b5650', .9, cell='linen'); carton(b, w * .40, 0, .12, 12, .22, .10, .16)
        with b.push(-w * .24, .236, 0): carton(b, 0, 0, 0, 5, .40, .26, .34, True, sd)
        with b.push(w * .18, .236, 0): [paintcan(b, i * .20, 0, .04 * (i % 2), ['#6d7377', '#8a6a24', '#5a2420'][i]) for i in range(3)]
        b.solid(w, .05, d, 0, .815, 0, 'wood', False); b.boxes[-1]['walk'] = True; b.shade(w, d, m=.4, k=.45)
def paintcan(b, x, y, z, c='#6d7377'): b.add(lathe([(.082, 0), (.085, .005), (.082, .012), (.082, .172), (.086, .180), (.078, .185), (.076, .178), (0, .178)], 12).mv(x, y, z), ST, .35, .7); b.add(lathe([(.0832, .03), (.0832, .155)], 12).mv(x, y, z), c, .55); b.add(tube([(x - .086, y + .15, z), (x - .06, y + .10, z + .07), (x, y + .08, z + .09), (x + .06, y + .10, z + .07), (x + .086, y + .15, z)], .0025, 3, cap=False), ST, .3, .8)
def compressor(b, x=0, z=0, a=0):
    with b.push(x, 0, z, a): c = '#a5351f'; b.add(cyl(.17, .80, 28, .17, .05, ax='x').mv(-.40, .32, 0), c, .4, .1, cell='metalw'); b.add(box(.46, .02, .24, .004, .02, .50, 0), '#2b2d2e', .5, .4); b.add(cyl(.10, .24, 22, b=.012, ax='x').mv(-.20, .62, 0), '#3a4e60', .45, .3); [b.add(cyl(.106, .006, 22, ax='x').mv(-.16 + i * .025, .62, 0), '#3a4e60', .5, .3) for i in range(7)]; b.add(box(.14, .20, .16, .01, .17, .61, 0), '#55595a', .5, .5); [b.add(box(.16, .006, .18, .001, .17, .54 + i * .022, 0), '#6a6e6f', .45, .6) for i in range(8)]; b.add(cyl(.05, .07, 16, b=.01, x=.17, y=.71), '#1f2122', .6); b.add(cyl(.15, .02, 26, b=.004, ax='z').mv(.17, .62, .13), '#1f2122', .5); b.add(tube([(.30, .40, .1), (.34, .52, .1), (.30, .60, .06), (.24, .60, .02)], .010, 8, 12), '#b87a40', .3, .9); [b.add(cyl(.075, .04, 20, b=.010, ax='x').mv(e * .34 - .02, .075, -.14), '#161617', .8) for e in (-1, 1)]; b.add(box(.04, .14, .04, .004, .0, .08, .14), '#2b2d2e', .5); b.add(tube([(-.44, .45, -.1), (-.62, .74, -.1), (-.62, .74, .1), (-.44, .45, .1)], .012, 8), '#2b2d2e', .5, .4); b.add(cyl(.03, .02, 16, ax='z').mv(.05, .52, .15), '#ffffff', .3); b.add(quad(.05, .05, .05, .52, .1715), '#ffffff', .3, cell='gau0', full=True); b.add(tube([(.42, .34, .05), (.55, .10, .15), (.40, .01, .40), (.10, .01, .45), (.05, .01, .30), (.30, .01, .28), (.45, .012, .50)], .008, 7, 40), '#a8461c', .6); b.solid(.86, .74, .36, mat='steel').shade(.8, .34, m=.25)
def tirepile(b, x=0, z=0, n=4, sd=0, r=.31):
    y = 0
    for i in range(n): q = np.random.RandomState(sd + i); tyre(b, x + q.uniform(-.03, .03), y, z + q.uniform(-.03, .03), r); y += .185
    b.push(x, 0, z).solid(2 * r * .92, y, 2 * r * .92, mat='rubber').shade(1.7 * r, 1.7 * r, m=.2).pop()
def tyre(b, x, y, z, r=.31, w=.185, R=None):
    L = [(r * .60, .012), (r * .86, 0), (r * .96, .012), (r, .036)]; L = L + [(r, w * .47), (r * .97, w * .5), (r, w * .53)] + [(q, w - h) for q, h in L[::-1]] + [(r * .60, .012)]; m = thin(lathe(L, 18), .0045); m = m if R is None else m.mv(r=R); b.add(m.mv(x, y, z), '#1d1d1e', .85, cell='conc')
def jackstand(b, x, z): b.add(cyl(.02, .30, 10, y=.05, x=x, z=z), '#8a2a1e', .45, .3); [b.add(tube([(x, .22, z), (x + .13 * cos(t), .01, z + .13 * sin(t))], .010, 6), '#8a2a1e', .45, .3) for t in (.8, 2.4, 3.9, 5.5)]; b.add(box(.08, .02, .04, .004, x, .355, z), '#8a2a1e', .45, .3)
def worklight(b, x=0, z=0, a=0):
    with b.push(x, 0, z, a): [b.add(tube([(0, .9, 0), (.32 * cos(t), .01, .32 * sin(t))], .011, 7), '#c9a21c', .4, .3) for t in (.5, 2.6, 4.7)]; b.add(cyl(.013, .62, 9, y=.85), '#2b2d2e', .4, .5); b.add(box(.52, .03, .03, .004, 0, 1.46, 0), '#c9a21c', .4, .3); [(b.add(box(.20, .15, .07, .008, e * .15, 1.38, .03).mv(), '#2b2d2e', .5), b.add(quad(.17, .12, e * .15, 1.38, .0665), '#ffffff', .12, cell='hdl', full=True)) for e in (-1, 1)]; b.solid(.1, 1.5, .1, mat='steel', walk=False)
def oildrumpan(b, x=0, z=0): b.add(lathe([(0, .006), (.20, .006), (.235, .075), (.245, .078), (.238, .083), (.20, .014), (0, .012)], 26).mv(x, 0, z), '#4a4e50', .4, .6); b.add(cyl(.215, .001, 26).mv(x, .035, z), '#0b0a08', .08)
# ---- 집 안 살림 ----
def mattress(b, x=0, z=0, a=0, w=.85, l=1.85, cover='blan1', h=.14, pil='cush0', messy=.0, sd=0, floor=True, y=0):
    """요, 이불, 베개"""
    with b.push(x, y, z, a):
        r = np.random.RandomState(sd); m = pillow(w, h, l, .16, 8, 12); b.add(m, '#c9bb9c', .95, cell='linen'); k = r.uniform(.42, .60)
        def f(u, v):
            q = (u - .5) * (w + .16); s = -l / 2 - .03 + v * (l * (1 - k * .35)); e = abs(u - .5) * 2; yy = h + .035 + .018 * sin(u * 9 + v * 5 + sd) * (1 - e ** 4) + .015 * sin(v * 17 + u * 4) + .012 * sin(u * 23 + v * 7); dp = max(0, (e - .84) / .16); yy = yy * (1 - dp ** 1.5) + .02 * dp; return q, yy + (.05 * np.exp(-((v - .97) / .04) ** 2)), -s
        g = sheet(f, 18, 22, two=False); T = g.T.copy(); g.T[:] = T; g = Mesh(g.P, -g.N if g.N[:, 1].mean() < 0 else g.N, g.T, g.I if np.cross(g.P[g.I[0, 1]] - g.P[g.I[0, 0]], g.P[g.I[0, 2]] - g.P[g.I[0, 0]])[1] > 0 else g.I[:, ::-1]); b.add(g, '#ffffff', .95, cell=cover, full=True)
        with b.push(r.uniform(-.05, .05), h - .01, -l / 2 + .20, r.uniform(-10, 10)): b.add(pillow(w * .62, .13, .34, .42, 9, 7), '#ffffff', .95, cell=pil, full=True) if pil.startswith('cush') else b.add(pillow(w * .62, .13, .34, .42, 9, 7), pil, .95, cell='linen')
        if floor: b.solid(w, h, l, mat='rubber', walk=False).shade(w, l, m=.16, k=.6)
def cushion(b, x=0, z=0, a=0, k=0, w=.46, h=.13, y=0, lean=0):
    with b.push(x, y, z, r=rot(a) @ rot(0, lean)): b.add(pillow(w, h, w, .40, 9, 9), '#ffffff', .95, cell=f'cush{k % 3}', full=True); 
    if not lean and y == 0: b.push(x, 0, z, a).shade(w * .8, w * .8, m=.12, k=.5).pop()
def rugon(b, x=0, z=0, a=0, w=1.3, k=1, y=.0, d=None):
    """바닥에 깔린 깔개. 가장자리가 울고 술이 달렸다"""
    e = b.at[f'rug{k}'][4]; d = d or w * e[1] / e[0]
    with b.push(x, y, z, a):
        def f(u, v): q = .006 + .0025 * sin(u * 11 + v * 7) + .010 * max(0, abs(u - .5) * 2 - .90) * 10 * max(0, sin(v * 9 + 1)) * .35; return (u - .5) * w, q, (v - .5) * d
        g = sheet(f, 14, 20, two=False); g = Mesh(g.P, np.abs(g.N) * A(0, 1, 0) + g.N * A(1, 0, 1), g.T, g.I[:, ::-1]); b.add(g, '#ffffff', .97, cell=f'rug{k}', full=True)
        for s in (-1, 1): [b.add(tube([(xx, .007, s * d / 2), (xx + .004 * sin(xx * 90), .004, s * (d / 2 + .05))], .0022, 3, cap=False), '#d2c4a2', .95) for xx in np.arange(-w / 2 + .01, w / 2, .022)]
def matfloor(b, x=0, z=0, a=0, w=1.8, d=2.6):
    with b.push(x, 0, z, a):
        for i in range(ceil(d / .58)): s = -d / 2 + (i + .5) * d / ceil(d / .58); [b.add(flat(w / 3 - .002, d / ceil(d / .58) - .002, (j - 1) * w / 3, .005, s), '#ffffff', .9, cell='mat', full=True) for j in range(3)]
        [b.add(box(.018, .010, d, .003, e * w / 2, .005, 0), '#7a3a2a', .9, cell='linen') for e in (-1, 1)]; [b.add(box(w, .010, .018, .003, 0, .005, e * d / 2), '#7a3a2a', .9, cell='linen') for e in (-1, 1)]
def teatable(b, x=0, z=0, a=0, r=.42, h=.27, sd=0, food=True):
    """낮은 둥근 상과 놋쟁반, 찻잔, 빵"""
    with b.push(x, 0, z, a):
        b.add(lathe([(0, h - .03), (r - .02, h - .03), (r, h - .022), (r, h - .006), (r - .008, h), (0, h)], 34), WAL, .5, cell='wood'); [b.add(tube([(r * .72 * cos(t), h - .03, r * .72 * sin(t)), (r * .80 * cos(t), .0, r * .80 * sin(t))], [.022, .016], 8), WAL, .5, cell='wood') for t in (.8, 2.37, 3.94, 5.5)]; b.add(lathe([(0, h + .004), (.25, h + .004), (.275, h + .022), (.283, h + .024), (.278, h + .017), (.255, h), (0, h)], 34), '#b58a3e', .28, .9)
        with b.push(0, h + .005, 0):
            teapot(b, -.06, -.05, 40); q = np.random.RandomState(sd)
            for i in range(5): t = i * 1.2 + .4; glass(b, .17 * cos(t), .17 * sin(t))
            if food: bread(b, .06, 0, .06, 20); bread(b, .02, .016, .075, 70)
        b.solid(r * 1.6, h, r * 1.6, mat='wood').shade(r * 1.5, r * 1.5, m=.3, k=.4)
def glass(b, x, z, y=0, tea=True): b.add(lathe([(0, .002), (.018, .002), (.020, .006), (.017, .03), (.024, .075), (.0225, .075), (.015, .03), (.016, .010), (0, .009)], 14).mv(x, y, z), '#c8d4d0', .06); tea and b.add(lathe([(0, .056), (.0205, .056), (.0155, .03), (.0165, .009)][::-1], 12).mv(x, y, z), '#7a2c0a', .1)
def teapot(b, x=0, z=0, a=0, c='#a8adb0'):
    with b.push(x, 0, z, a): b.add(lathe([(0, .003), (.040, .003), (.044, .012), (.062, .045), (.060, .075), (.036, .10), (.030, .108), (.034, .112), (.016, .135), (.006, .14), (.010, .152), (0, .160)], 20), c, .22, .9); b.add(tube([(.055, .05, 0), (.085, .07, 0), (.10, .115, 0)], [.011, .008, .006], 8, 8), c, .22, .9); b.add(tube([(-.045, .095, 0), (-.09, .10, 0), (-.092, .05, 0), (-.058, .035, 0)], .0055, 7, 12), c, .25, .9)
def bread(b, x, y, z, a=0, r=.10): m = lathe([(0, .0), (r * .9, .0), (r, .008), (r * .93, .018), (r * .5, .022), (0, .020)], 22); P = m.P * (1 + .05 * np.sin(np.arctan2(m.P[:, 2], m.P[:, 0]) * 3)[:, None]); b.add(Mesh(P, m.N, m.T, m.I).mv(x, y, z, rot(a)), '#c08a48', .9, cell='plaster')
def sack(b, x=0, z=0, a=0, h=.62, w=.40, op=True, c='#b59a68', fill='#c9a45c', y=0, lab=True):
    """곡식 자루. 입을 말아 연 것과 묶은 것"""
    with b.push(x, y, z, a):
        def f(u, v):
            t = u * TAU; k = .93 + .12 * sin(v * 3.1) + .02 * sin(t * 3 + 1) + .015 * sin(t * 7 + v * 9); s = abs(cos(t)) ** .75 * np.sign(cos(t)), abs(sin(t)) ** .75 * np.sign(sin(t)); top = 1 if op else 1 - .72 * max(0, (v - .80) / .20) ** .8; return w / 2 * k * top * s[0], v * h + (.0 if op else .02 * sin(t * 2) * v), w * .36 * k * top * s[1]
        b.add(sheet(f, 26, 12, two=op, tk=.004), c, .96, cell='burlap')
        if op: b.add(tube([(w / 2 * .98 * abs(cos(t)) ** .75 * np.sign(cos(t)), h + .012 * sin(t * 3), w * .355 * abs(sin(t)) ** .75 * np.sign(sin(t))) for t in np.linspace(0, TAU, 28)[:-1]], .022, 7, closed=True), c, .96, cell='burlap'); q = lathe([(.98, 0), (.7, .03), (.3, .075), (0, .09)][::-1], 20); b.add(Mesh(q.P * A(w / 2 * .92, 1, w * .33), np.abs(q.N), q.T, q.I if np.cross(q.P[q.I[0, 1]] - q.P[q.I[0, 0]], q.P[q.I[0, 2]] - q.P[q.I[0, 0]])[1] > 0 else q.I[:, ::-1]).mv(0, h - .10, 0), fill, .95, cell='conc')
        if lab: b.add(sheet(lambda u, v: ((u - .5) * w * .5, h * (.72 - v * .44), w * .36 * (1.035 + .03 * sin(v * 3)) * (1 - .10 * (abs(u - .5) * 2) ** 2) + .004), 6, 4, face=(0, 0, 1)), '#ffffff', .95, cell='grain', full=True); L = b.L[-1]; u0, v0, u1, v1, *_ = b.at['grain']; L['U'][:, 1] = v0 + v1 - L['U'][:, 1]; L['I'] = L['I'][:, ::-1] if L['N'][:, 2].mean() < 0 and False else L['I']
        b.solid(w, h, w * .72, mat='card').shade(w * .85, w * .6, m=.16, k=.7)
def stove(b, x=0, z=0, a=0, gas=True):
    """가스 두 구 화로와 통"""
    with b.push(x, 0, z, a):
        b.add(box(.62, .07, .34, .008, 0, .055, 0), '#7d8486', .35, .5, cell='metalw'); [b.add(cyl(.012, .02, 8, x=e * .27, z=f * .13), BLK, .6) for e in (-1, 1) for f in (-1, 1)]
        for e in (-1, 1): b.add(cyl(.045, .02, 18, .04, .004, x=e * .15, y=.09), '#2a2b2c', .5, .5); [b.add(box(.14, .008, .010, .002, e * .15 + .05 * cos(t), .125, .05 * sin(t)).mv(), '#202122', .5, .4) for t in (0, 3.14)]; b.add(tube([(e * .15 + .095 * cos(t), .12, .095 * sin(t)) for t in np.linspace(0, TAU, 22)[:-1]], .005, 5, closed=True), '#202122', .5, .4); b.add(cyl(.018, .02, 14, ax='z', x=0, y=0).mv(e * .15, .055, .17), BLK, .4)
        pot(b, -.15, .125, 0, .12, .13, '#8b8f91')
        if gas: gasbottle(b, .55, -.05); b.add(tube([(.55, .56, -.05), (.48, .60, .02), (.36, .30, .02), (.31, .06, -.10)], .008, 7, 18), '#b0541c', .6)
def gasbottle(b, x=0, z=0, c='#3c6e8c', h=.46):
    with b.push(x, 0, z): b.add(lathe([(0, .02), (.11, .02), (.13, .03), (.132, .0), (.138, 0), (.138, .04), (.150, .07), (.150, h - .10), (.135, h - .045), (.09, h - .01), (.03, h), (0, h)], 26), c, .45, .2, cell='metalw'); b.add(cyl(.018, .05, 12, y=h), '#b08a3a', .35, .8); b.add(lathe([(.085, h - .02), (.09, h + .10), (.095, h + .105), (.092, h + .10), (.087, h - .02)], 20, .4, 5.4), c, .5, .2); b.add(cyl(.03, .02, 14, y=h + .05), '#2a2b2c', .5); b.solid(.3, h + .1, .3, mat='steel').shade(.26, .26, m=.16)
def pot(b, x, y, z, r=.12, h=.12, c='#8b8f91', lid=True, me=.85, handles=True):
    b.add(lathe([(0, .002), (r * .86, .002), (r * .97, .016), (r, h), (r + .006, h + .003), (r - .003, h), (r * .93, .02), (0, .008)], 24).mv(x, y, z), c, .35, me); handles and [b.add(tube([(e * r, h * .75, -.03), (e * (r + .035), h * .8, -.025), (e * (r + .035), h * .8, .025), (e * r, h * .75, .03)], .005, 6, 9).mv(x, y, z), c, .35, me) for e in (-1, 1)]
    if lid: b.add(lathe([(r + .004, h + .002), (r * .7, h + .022), (.02, h + .032), (.012, h + .034), (.016, h + .052), (0, h + .056)], 24).mv(x, y, z), c, .35, me)
def panhang(b, x, y, z, r=.13, c='#3a3a3b'): b.add(lathe([(0, 0), (r * .8, 0), (r, .035), (r + .003, .036), (r * .82, .006), (0, .006)], 22).mv(r=rot(0, 90)).mv(x, y - r - .16, z + .002), c, .5, .5); b.add(box(.022, .18, .008, .003, x, y - .08, z + .012), c, .5, .5)
def garlic(b, x, y, z, n=9, c='#d6c8a8'):
    b.add(tube([(x, y, z), (x, y - .06 * n / 2, z + .02)], .006, 5), '#b09a6a', .9); [b.add(lathe([(0, 0), (.022, .006), (.026, .022), (.012, .04), (.003, .055)], 10).mv(x + .022 * cos(i * 2.4), y - .04 - i * .03, z + .025 + .012 * sin(i * 2.4)), c, .7) for i in range(n)]
def pegs(b, x=0, y=1.65, z=0, a=0, w=1.0, L=('#6a5236', '#40566a', '#8a4a30'), n=4):
    """못 줄과 걸린 옷"""
    with b.push(x, y, z, a):
        b.keep(w, 1.6, 0, -.7); b.add(box(w, .07, .02, .004, 0, 0, .010), WAL, .6, cell='wood')
        for i in range(n): q = -w / 2 + (i + .5) * w / n; b.add(cyl(.009, .07, 8, .011, ax='z').mv(q, 0, .02, None), WAL, .6, cell='wood'); i < len(L) and L[i] and robe(b, q, -.01, .075, L[i], i)
def robe(b, x, y, z, c='#6a5236', sd=0, L=.95):
    def f(u, v): t = u * TAU; w = .035 + .17 * min(1, v * 2.2) ** .7 + .03 * v; q = 1 + .22 * sin(t * 4 + sd + v) * min(1, v * 2); return x + w * sin(t) * q, y - v * L * (1 + .02 * sin(t * 3)), z + (.03 + .035 * min(1, v * 2)) * cos(t) * q
    b.add(sheet(f, 26, 10, two=False).mv(), c, .95, cell='linen')
def curtain(b, w, h, x=0, y=0, z=0, a=0, c='#8a4a30', cell='linen', op=.45, rod=True):
    """문과 창의 천 가리개. (x, y) 는 위 가운데"""
    with b.push(x, y, z, a):
        if rod: b.add(cyl(.010, w + .22, 8, ax='x').mv(-w / 2 - .11, 0, 0), WAL, .6, cell='wood')
        for e in (-1, 1):
            k = w / 2 * op
            def f(u, v, e=e): q = e * (w / 2 - u * k) if e < 0 else e * (w / 2 - u * k); p = .022 * sin(u * k * 62) * (.6 + .5 * v); sw = .10 * v * v * k; return q - e * sw * (u - .0) * .0 + e * .0, -v * h + .012 * sin(u * 5), p
            b.add(sheet(f, 22, 6, face=(0, 0, 1)), c, .95, cell=cell, full=cell != 'linen')
def shoes(b, x=0, z=0, a=0, c='#5a3c26'):
    for e in (-1, 1):
        with b.push(x, 0, z, a):
            with b.push(e * .055, 0, e * .012, e * 6): b.add(extrude([(.045 * cos(t) * (1 if sin(t) > 0 else .82), .13 * sin(t)) for t in np.linspace(0, TAU, 22)[:-1]], .014, .004).mv(0, .007, 0, rot(0, 90)), c, .7, cell='vinyl'); b.add(sheet(lambda u, v: ((u - .5) * .088 * (1 - .25 * v), .014 + .040 * sin(u * pi) * (1 - v * .4), .02 + v * .085), 6, 4), c, .7, cell='vinyl')
def crateshelf(b, x=0, y=1.1, z=0, a=0, w=1.0, L=()):
    """벽 선반 하나와 그 위 살림"""
    with b.push(x, y, z, a):
        b.keep(w, .8, 0, .1); b.add(box(w, .026, .22, .004, 0, 0, .11), '#7a5c3a', .7, cell='plank'); [b.add(extrude([(0, 0), (.16, 0), (0, -.16)], .025, .003).mv(e * (w / 2 - .12), -.013, 0, rot(-90)), '#6a4e30', .7, cell='wood') for e in (-1, 1)]; b.push(0, .013, .11); [f() for f in L]; b.pop()
def lantern(b, x=0, y=0, z=0, a=0): ph(b, 'Lantern_01', x, y, z, a)
def jars(b, x=0, z=0, n=4, sd=0):
    r = np.random.RandomState(sd); [b.add(lathe([(0, .002), (.036, .002), (.040, .008), (.040, .085), (.030, .10), (.032, .104), (.032, .116), (0, .118)], 16).mv(x + (i - (n - 1) / 2) * .10, 0, z + r.uniform(-.02, .02)), ['#8a5a24', '#6a2a18', '#a8884a', '#5a6a3a'][r.randint(4)], .12) for i in range(n)]; [b.add(cyl(.034, .014, 14, b=.002, x=x + (i - (n - 1) / 2) * .10, y=.104), ['#a33a28', '#c9a44a', '#c8c4b8'][i % 3], .4, .4) for i in range(n)]
def oven(b, x=0, z=0, a=0):
    """흙 화덕"""
    with b.push(x, 0, z, a):
        L = [(.46, 0), (.47, .10), (.44, .42), (.36, .62), (.24, .72), (.20, .72), (.20, .70), (.26, .60), (.33, .40), (.33, .1)]; b.add(smooth(*(lambda m: (m.P * (1 + .02 * np.sin(m.P[:, [1]] * 23 + m.P[:, [0]] * 17)), m.I, m.T))(lathe(L, 30)), 60), '#a98a62', .95, cell='conc'); b.add(cyl(.31, .01, 20, y=.08), '#1a1512', .95); b.add(lathe([(0, 0), (.13, 0), (.13, .004), (0, .004)], 16).mv(r=rot(0, 90)).mv(0, .17, .468), '#0d0a08', 1.); [b.add(cyl(.022 + .008 * hs(i), .42, 8).mv(r=rot(20 * i, 88)).mv(.05 * i - .1, .03, .60), '#4a3826', .9, cell='plank') for i in range(5)]; b.add(tube([(-.42, .3, .2), (-.45, .8, .25)], .012, 6), '#4a3826', .8); b.solid(.92, .72, .92, mat='block').shade(.8, .8, m=.2)
def sewing(b, x=0, z=0, a=0):
    """발틀 재봉틀"""
    with b.push(x, 0, z, a): b.add(box(.86, .03, .42, .006, 0, .74, 0), WAL, .45, cell='wood'); [b.add(tube([(e * .34, .72, -.14), (e * .30, .40, 0), (e * .36, .02, -.16)], .012, 6, 10), BLK, .4, .5) for e in (-1, 1)]; [b.add(tube([(e * .34, .72, .14), (e * .30, .40, 0), (e * .36, .02, .16)], .012, 6, 10), BLK, .4, .5) for e in (-1, 1)]; b.add(box(.60, .03, .03, .005, 0, .12, 0), BLK, .4, .5); b.add(box(.34, .012, .24, .003, 0, .10, .03).mv(), BLK, .5, .5); b.add(tube([(.20 + .15 * cos(t), .34 + .15 * sin(t), -.10) for t in np.linspace(0, TAU, 22)[:-1]], .010, 6, closed=True), BLK, .4, .5); b.add(box(.38, .03, .17, .006, 0, .77, 0), '#1a1a1c', .25); b.add(box(.07, .19, .08, .014, .13, .87, 0), '#1a1a1c', .22); b.add(box(.32, .065, .07, .016, -.02, .965, 0), '#1a1a1c', .22); b.add(box(.055, .13, .06, .012, -.15, .90, 0), '#1a1a1c', .22); b.add(cyl(.065, .02, 22, b=.004, ax='x').mv(.17, .92, 0), CHR, .3, .8); b.add(cyl(.016, .05, 10, x=.04, y=1.0), '#a8362a', .8); b.add(sheet(lambda u, v: (-.42 + u * .45, .775 + .008 * sin(u * 12) if v < .5 else .76 - (v - .5) * .5, .06 + min(v, .5) * .3 + .01 * sin(u * 14)), 10, 8), '#ffffff', .95, cell='chkr', full=True); b.solid(.86, .78, .42, mat='wood').shade(.8, .36, m=.3, k=.35)
def laundry(b, p, q, sag=.12, L=None, sd=0):
    """빨랫줄"""
    p, q = A(*p), A(*q); r = np.random.RandomState(sd); at = lambda t: p + (q - p) * t + A(0, -4 * sag * t * (1 - t), 0); b.add(tube([at(t) for t in np.linspace(0, 1, 14)], .003, 4), '#b8b4a4', .8); d = q - p; ln = np.linalg.norm(d); u = d / ln; n = np.cross(u, A(0, 1, 0)); t = .10
    for c, w, h, cell in (L or [('#d8d2c0', .55, .75, 'linen'), ('#ffffff', .8, 1.0, 'blan2'), ('#5a748a', .42, .60, 'linen'), ('#ffffff', .7, .9, 'chkr'), ('#a8603a', .5, .7, 'linen')]):
        if t + w / ln > .95: break
        def f(a, v, t=t, w=w, h=h, s=r.rand() * 6): o = at(t + a * w / ln); return o + A(0, -v * h + .01 * sin(a * 9 + s), 0) + n * (.045 * sin(a * w * 13 + s) * v + .06 * v * v * sin(s) + .01)
        b.add(sheet(f, 12, 7, face=(0, .3, 1)), c, .95, cell=cell, full=cell != 'linen'); [b.add(box(.010, .05, .014, .002, *(at(t + a * w / ln) + A(0, .008, 0))), PIN, .7) for a in (.06, .94)]; t += w / ln + r.uniform(.03, .10)
# ---- 지붕 ----
def dish(b, x=0, y=0, z=0, a=0, r=.38, el=38):
    with b.push(x, y, z, a):
        b.add(tube([(0, 0, 0), (0, .55, 0), (0, .62, .06)], .022, 9, 10), '#8b8d8c', .5, .5); b.add(box(.22, .012, .22, .003, 0, .006, 0), '#8b8d8c', .5, .5); R = rot(0, 90 - el); L = [(q * r, .30 * q * q * r) for q in np.linspace(0, 1, 7)]; m = lathe(L + [(r * 1.015, .30 * r + .002)] + [(q, h - .006) for q, h in L[::-1]], 30); b.add(m.mv(0, .66, .12, R), '#c9c8c0', .45, .1, cell='metal'); o = R @ A(0, r * .85, 0) + A(0, .66, .12); b.add(tube([A(0, .66, .12) + R @ A(0, .0, r * .95), o], .008, 6), '#6a6c6b', .5, .5); b.add(cyl(.028, .07, 12, b=.004).mv(*o, R), '#d8d6cc', .4)
def watertank(b, x=0, y=0, z=0, r=.62, h=1.25, c='#2a5f94', stand=.35, sd=0):
    """둥근 물탱크: 가로 주름, 뚜껑, 배관"""
    with b.push(x, y, z):
        if stand: [b.add(box(.14, stand, .14, .008, r * .72 * cos(t), stand / 2, r * .72 * sin(t)), '#8d8b84', .95, cell='conc') for t in (.785, 2.356, 3.927, 5.498)]; [b.add(box(r * 2.05, .05, .07, .005, 0, stand + .025, e * r * .55), '#5a5c5a', .5, .5, cell='metalw') for e in (-1, 1)]
        y0 = stand + (.05 if stand else 0); L = [(0, 0), (r * .96, 0), (r, .04)]; n = 6
        for i in range(n): a0 = .06 + i * (h - .20) / n; s = (h - .20) / n; L += [(r, a0 + s * .15), (r * 1.018, a0 + s * .3), (r * 1.018, a0 + s * .6), (r, a0 + s * .75)]
        L += [(r, h - .13), (r * .93, h - .06), (r * .50, h), (r * .32, h + .01), (r * .32, h + .06), (r * .30, h + .075), (0, h + .085)]; b.add(lathe(L, 28).mv(0, y0, 0), c, .42, cell='flat'); b.add(tube([(r * 1.0, y0 + .12, 0), (r + .16, y0 + .12, 0), (r + .20, y0 + .08, 0), (r + .20, .06, 0), (r + .26, .03, 0), (r + .9, .03, .1)], .021, 7, 16), '#a9aba6', .45, .5); b.add(cyl(.035, .05, 10, ax='x').mv(r + .05, y0 + .12, 0), '#a5281e', .5); b.solid(r * 2, h + y0, r * 2, mat='rubber').shade(r * 1.7, r * 1.7, m=.4, k=.7)
def turbine(b, x=0, y=0, z=0, r=.26, a=0):
    """돌아가는 지붕 환기구"""
    with b.push(x, y, z, a):
        b.add(cyl(r * .72, .30, 24, r * .66), '#a6aaab', .4, .7, cell='galv'); b.add(lathe([(r * 1.3, .0), (r * .75, .06)], 24), '#8f9394', .5, .6, cell='galv'); b.add(cyl(r * .80, .03, 24, b=.006, y=.30), '#b2b6b7', .35, .8)
        for i in range(16):
            t0 = i / 16 * TAU
            def f(u, v, t0=t0): h = (v - .5) * 2; q = r * (1 - .42 * h * h) ; t = t0 + h * .42 + u * .27; k = q * (1 - .13 * u); return k * cos(t), .33 + (v) * r * 1.25, k * sin(t)
            b.add(sheet(f, 1, 5), '#b4b8b9', .32, .85)
        b.add(lathe([(r * .60, 0), (r * .5, .03), (r * .1, .05), (0, .052)], 20).mv(0, .33 + r * 1.23, 0), '#b2b6b7', .35, .8)
def gooseneck(b, x=0, y=0, z=0, a=0, r=.09, h=.55, c='#a6aaab'):
    with b.push(x, y, z, a): b.add(tube([(0, 0, 0), (0, h * .6, 0), (0, h, 0), (0, h + r * 1.6, r * .8), (0, h + r * 1.7, r * 2.2), (0, h + r * .6, r * 3.2), (0, h - r * .3, r * 3.3)], r, 14, 22, cap=False), c, .4, .6, cell='galv'); b.add(cyl(r * 1.6, .03, 18, r * 1.2, y=0), '#4a4b48', .8, cell='conc'); b.add(cyl(r * .93, .003, 14).mv(0, h - r * .22, r * 3.3), '#0b0b0b', 1.)
def hoodvent(b, x=0, y=0, z=0, a=0, w=.7, h=.55, c='#9a9e9d'):
    """네모 환기탑: 갓과 살"""
    with b.push(x, y, z, a): b.add(box(w * 1.12, .16, w * 1.12, .01, 0, .08, 0), '#8d8b84', .95, cell='conc'); b.add(box(w, h, w, .008, 0, .16 + h / 2, 0), '#2a2c2b', .7); [b.add(box(w * 1.02, .012, w * 1.02, .002, 0, .20 + i * .06, 0), c, .45, .6, cell='galv') for i in range(int(h / .06))]; [b.add(box(.04, h, .04, .004, e * w * .5, .16 + h / 2, f * w * .5), c, .45, .6, cell='galv') for e in (-1, 1) for f in (-1, 1)]; m = lathe([(w * .92, 0), (w * .90, .03), (.05, .16), (0, .165)], 4, pi / 4, pi / 4 + TAU); b.add(smooth(m.P, m.I, m.T, 20).mv(0, .16 + h, 0), c, .45, .6, cell='galv'); b.solid(w * 1.1, h + .3, w * 1.1, mat='steel').shade(w * 1.1, w * 1.1, m=.35)
def acunit(b, x=0, y=0, z=0, a=0, n=1, c='#c4c4bc'):
    """실외기: 팬 망과 옆 살, 받침, 배관"""
    with b.push(x, y, z, a):
        w, h, d = .86, .64 * n + .02, .32; b.add(box(w, h, d, .012, 0, .12 + h / 2, 0), c, .42, .1, cell='metalw'); [b.add(box(.06, .12, d + .1, .006, e * .30, .06, 0), '#6a6c6a', .6, .4, cell='metalw') for e in (-1, 1)]
        for k in range(n):
            cy = .12 + .33 + k * .64; b.add(cyl(.245, .004, 30, ax='z').mv(-.12, cy, d / 2), '#101112', .8); [b.add(tube([(-.12 + r * cos(t), cy + r * sin(t), d / 2 + .014 - .0 * r) for t in np.linspace(0, TAU, 15)[:-1]], .0032, 3, closed=True), c, .45, .3) for r in (.08, .165, .245)]; [b.add(tube([(-.12, cy, d / 2 + .016), (-.12 + .248 * cos(t), cy + .248 * sin(t), d / 2 + .012)], .0032, 3, cap=False), c, .45, .3) for t in np.linspace(0, TAU, 9)[:-1]]
            for i in range(3): b.add(sheet(lambda u, v, i=i: (-.12 + (.04 + .19 * v) * cos(i * 2.09 + (u - .5) * 1.1), cy + (.04 + .19 * v) * sin(i * 2.09 + (u - .5) * 1.1), d / 2 + .004 + (u - .5) * .01), 4, 2, two=False), '#3a3d3e', .5)
            [b.add(box(.10, .005, .006, .001, .32, cy - .22 + i * .05, d / 2 + .002), '#5a5d5c', .5) for i in range(9)]
        b.add(tube([(.43, .30, -.05), (.50, .30, -.05), (.52, .22, -.06), (.52, .04, -.10), (.52, .02, -.5)], .020, 6, 10), '#c9c6b8', .7); b.add(tube([(.43, .24, -.02), (.47, .22, -.02), (.48, .03, -.04), (.60, .015, -.5)], .008, 5, 9), '#2a2b2c', .6); b.solid(w, h + .12, d, mat='steel').shade(w, d, m=.3)
def tarp(b, x=0, y=0, z=0, a=0, w=2.4, d=1.8, h=.5, c='#2f5f8c', sd=0, rope=True, base=True):
    """더미를 덮은 방수포와 누름돌"""
    with b.push(x, y, z, a):
        r = np.random.RandomState(sd); g = np.asarray([[r.rand() for _ in range(9)] for _ in range(9)])
        def f(u, v):
            p, q = u * 2 - 1, v * 2 - 1; e = max(abs(p), abs(q)); k = 1 - max(0, (e - .62) / .30) ** 1.4; k = max(0, k); i, j = min(int(u * 8), 7), min(int(v * 8), 7); s, t = u * 8 - i, v * 8 - j; n = (g[j, i] * (1 - s) + g[j, i + 1] * s) * (1 - t) + (g[j + 1, i] * (1 - s) + g[j + 1, i + 1] * s) * t; return p * w / 2, .012 + h * k * (.82 + .30 * n) + .02 * abs(sin(p * 9 + q * 5)) * (1 - k) + .015 * sin(p * 21 + q * 3) * k, -q * d / 2
        m = sheet(f, 26, 22, two=False); m = smooth(m.P, m.I, m.T, 50); b.add(m, c, .42, cell='tarp')
        if rope: [b.add(tube([(f((s + 1) / 2, v)[0], f((s + 1) / 2, v)[1] + .010, f((s + 1) / 2, v)[2]) for v in np.linspace(.02, .98, 22)], .007, 5), '#c9b88a', .9) for s in (-.35, .35)]
        for i in range(6): t = i * 1.05 + .3; b.add(box(.30, .11, .16, .02, w * .47 * cos(t), .06, d * .47 * sin(t)).mv(), '#8d8a80', .95, cell='conc')
        b.solid(w * .72, h * .9, d * .72, mat='card'); b.shade(w * .9, d * .9, m=.2, k=.5)
def antenna(b, x=0, y=0, z=0, a=0, h=2.2):
    with b.push(x, y, z, a): b.add(cyl(.016, h, 9), '#8b8d8c', .4, .7); b.add(box(.9, .014, .014, .002, 0, h - .1, 0), '#a5a8a8', .35, .8); [b.add(box(.008, .008, .5 - .03 * i, .001, -.42 + i * .12, h - .1, 0), '#a5a8a8', .35, .8) for i in range(8)]; [b.add(tube([(0, h * .75, 0), (.9 * cos(t), 0, .9 * sin(t))], .0025, 4), '#5a5c5c', .5, .5) for t in (.4, 2.5, 4.6)]; b.add(box(.14, .10, .14, .01, 0, .05, 0), '#8d8b84', .95, cell='conc')
def skylight(b, x=0, y=0, z=0, a=0, w=1.6, d=1.2):
    with b.push(x, y, z, a): b.add(box(w, .22, d, .01, 0, .11, 0), '#9a9890', .9, cell='conc'); b.add(box(w + .06, .04, d + .06, .008, 0, .235, 0), '#6d7270', .45, .5, cell='metalw'); q = pillow(w, .30, d, .25, 10, 8); q = Mesh(q.P * A(1, .8, 1), q.N, q.T, q.I); k = q.P[:, 1] > .11; b.add(q.mv(0, .12, 0), '#b9c4c4', .12); b.solid(w, .4, d, mat='steel').shade(w, d, m=.3)
def hatch(b, x=0, y=0, z=0, a=0, w=.9):
    with b.push(x, y, z, a): b.add(box(w, .30, w, .01, 0, .15, 0), '#9a9890', .9, cell='conc'); b.add(box(w + .08, .05, w + .08, .010, 0, .325, 0), '#7c8582', .45, .4, cell='metalw'); b.add(box(.12, .03, .03, .005, 0, .36, w * .42), ST, .4, .8); [b.add(cyl(.018, .10, 10, ax='x').mv(e * w * .3 - .05, .33, -w / 2 - .03), '#4a4c4b', .5, .6) for e in (-1, 1)]; b.solid(w, .35, w, mat='block').shade(w, w, m=.3)
def chimney(b, x=0, y=0, z=0, r=.14, h=2.2, c='#8a8d8b', cap=True):
    with b.push(x, y, z): b.add(cyl(r, h, 22), c, .5, .5, cell='rust' if c == 'rust' else 'galv') if c != 'rust' else b.add(cyl(r, h, 22), '#a08a78', .7, .2, cell='rust'); [b.add(cyl(r * 1.05, .03, 22, y=q), '#6a6c6a', .5, .5) for q in (.5, h * .6)]; b.add(cyl(r * 1.7, .05, 22, r * 1.15), '#5a5b58', .8, cell='conc'); cap and ([b.add(box(.012, .12, .012, .002, r * .9 * cos(t), h + .06, r * .9 * sin(t)), ST, .5, .6) for t in (0, 2.1, 4.2)], b.add(lathe([(r * 1.6, h + .10), (r * 1.55, h + .12), (0, h + .26)], 22), c if c != 'rust' else '#7a6a5c', .5, .4)); [b.add(tube([(0, h * .72, 0), (1.1 * cos(t), 0, 1.1 * sin(t))], .003, 4), '#5a5c5c', .5, .5) for t in (.6, 2.7, 4.8)]; b.solid(r * 2, h, r * 2, mat='steel').shade(r * 2, r * 2, m=.3)
def pallet(b, x=0, y=0, z=0, a=0, c='#a08258', sd=0):
    with b.push(x, y, z, a): [b.add(box(1.1, .02, .09, 0, 0, .135, -.50 + i * .165), c, .85, cell='plank') for i in range(7)]; [b.add(box(.09, .085, 1.1, 0, e * .48, .083, 0), c, .85, cell='plank') for e in (-1, 0, 1)]; [b.add(box(1.1, .02, .09, 0, 0, .03, e * .48), c, .85, cell='plank') for e in (-1, 0, 1)]; b.solid(1.1, .145, 1.1, mat='wood', walk=False).shade(1.0, 1.0, m=.15, k=.5)
def gutterpipe(b, pts, r=.05, c='#9aa09c'):
    b.add(tube(pts, r, 12), c, .5, .3, cell='galv')

def wintrim(b, w, h, x=0, y=0, z=0, a=0, c='#7d5a3a', fr=.06, dp=.14, sill=True, cell='wood'):
    """창 안쪽 틀과 창턱. (x, y) 는 창의 가운데 밑, z=0 이 벽면"""
    with b.push(x, y, z, a):
        b.keep(w + .2, h + .3, 0, h / 2)
        for e in (-1, 1): b.add(box(fr, h + (0 if sill else fr), .022, .004, e * (w / 2 + fr / 2 - .004), h / 2, .011), c, .55, cell=cell)
        b.add(box(w + fr * 2, fr, .022, .004, 0, h + fr / 2 - .004, .011), c, .55, cell=cell)
        if sill: b.add(box(w + fr * 2 + .06, .028, dp, .006, 0, -.010, dp / 2 - .07), c, .5, cell=cell); b.add(box(w + fr * 2, .05, .018, .004, 0, -.05, .009), c, .55, cell=cell)
def safe(b, x=0, z=0, a=0):
    """금고"""
    with b.push(x, 0, z, a): c = '#3e4a46'; b.add(box(.56, .72, .52, .014, 0, .39, 0), c, .4, .2, cell='metal'); b.add(box(.48, .62, .03, .008, 0, .39, .27), c, .35, .2, cell='metal'); b.add(cyl(.055, .02, 26, b=.005, ax='z').mv(.05, .46, .285), CHR, .25, .9); b.add(cyl(.03, .03, 20, b=.005, ax='z').mv(.05, .46, .30), '#1c1c1e', .3); [b.add(tube([(-.12, .40, .29), (-.12 + .07 * cos(t), .40 + .07 * sin(t), .31)], .008, 7), CHR, .25, .9) for t in (.5, 2.6, 4.7)]; [b.add(cyl(.018, .09, 12, x=-.255, y=q, z=.27), c, .4, .3) for q in (.18, .52)]; b.solid(.56, .75, .54, mat='steel').shade(.56, .54, m=.25)
def bench(b, x=0, z=0, a=0, w=1.4, c=PIN):
    with b.push(x, 0, z, a): [b.add(box(w, .028, .085, .006, 0, .43, (i - 1) * .098), c, .55, cell='wood') for i in range(3)]; [(b.add(box(.035, .40, .035, .004, e * (w / 2 - .14), .205, f * .11), '#4a4d4e', .5, .5), b.add(box(.035, .03, .29, .004, e * (w / 2 - .14), .405, 0), '#4a4d4e', .5, .5)) for e in (-1, 1) for f in (-1, 1)]; b.solid(w, .44, .30, mat='wood').shade(w, .26, m=.25, k=.4)
def stool(b, x=0, z=0, a=0, c='#7a2c24', h=.46):
    with b.push(x, 0, z, a): b.add(cyl(.165, .045, 24, .165, .014, y=h - .045), c, .5, cell='vinyl'); b.add(cyl(.168, .012, 24, y=h - .055), CHR, .3, .8); [b.add(tube([(.11 * cos(t), h - .05, .11 * sin(t)), (.18 * cos(t), .005, .18 * sin(t))], .011, 8), '#3a3c3e', .45, .5) for t in (.8, 2.37, 3.94, 5.5)]; b.add(tube([(.15 * cos(t), .18, .15 * sin(t)) for t in np.linspace(0, TAU, 20)[:-1]], .007, 6, closed=True), '#3a3c3e', .45, .5); b.solid(.34, h, .34, mat='rubber', walk=False).shade(.28, .28, m=.15, k=.4)
def foldchair(b, x=0, z=0, a=0, c='#39516a'):
    """접는 쇠 의자"""
    with b.push(x, 0, z, a):
        for e in (-1, 1): b.add(tube([(e * .20, .01, .22), (e * .20, .44, .02), (e * .195, .82, -.17)], .011, 8), '#6f7375', .4, .6); b.add(tube([(e * .175, .01, -.24), (e * .175, .43, .12)], .011, 8), '#6f7375', .4, .6)
        b.add(box(.36, .035, .37, .012, 0, .445, .03), c, .55, cell='vinyl'); b.add(box(.36, .20, .025, .010, 0, 0, 0).mv(r=rot(0, -24)).mv(0, .73, -.125), c, .55, cell='vinyl'); [b.add(tube([(-.19, yy, zz), (.19, yy, zz)], .008, 6), '#6f7375', .4, .6) for yy, zz in ((.12, .165), (.10, -.18))]; b.solid(.4, .82, .42, mat='steel', walk=False).shade(.36, .36, m=.2, k=.35)
def clock(b, x=0, y=2.2, z=0, a=0):
    with b.push(x, y, z, a): b.keep(.4, .4); b.add(cyl(.15, .035, 30, b=.008, ax='z'), '#3a3c3e', .4); b.add(cyl(.135, .002, 30, ax='z').mv(0, 0, .035), '#e9e7de', .4); [b.add(box(.006, .022, .002, .0004, 0, .115, .038).mv(r=rot(0, 0, i * 30)), '#1c1c1e', .5) for i in range(12)]; b.add(box(.010, .075, .002, .0004, 0, .035, .0395).mv(r=rot(0, 0, -200)), '#1c1c1e', .5); b.add(box(.007, .105, .002, .0004, 0, .05, .041).mv(r=rot(0, 0, 60)), '#1c1c1e', .5)
def rackstuff(b, x, z, a, lv=(.43, .93, 1.41, 1.89), w=.86, sd=0, kind='office'):
    """빈 선반을 채운다"""
    r = np.random.RandomState(sd)
    with b.push(x, 0, z, a):
        for i, y in enumerate(lv):
            t = r.rand()
            with b.push(0, y + .004, 0):
                if kind == 'office':
                    if y > 1.8: carton(b, -.2, 0, 0, r.uniform(-8, 8), .38, .26, .32, sd=sd); r.rand() < .6 and carton(b, .22, 0, 0, r.uniform(-8, 8), .34, .22, .30, sd=sd + 1)
                    elif t < .55: binders(b, w, 0, .02, sd * 5 + i, 1, r.uniform(.6, 1.))
                    elif t < .8: [boxfile(b, -w / 2 + .16 + j * .29, 0, .0, r.uniform(-7, 7), sd + j) for j in range(3)]
                    else: [b.push(-w / 2 + .18 + j * .26, 0, 0, r.uniform(-10, 10)) and stack(b, r.uniform(.06, .2), sd + j) or b.pop() for j in range(3)]
                else:
                    if t < .4: [paintcan(b, -w / 2 + .12 + j * .19, 0, r.uniform(-.1, .1), ['#6d7377', '#8a6a24', '#5a2420', '#2f5a48', '#3a5670'][r.randint(5)]) for j in range(4)]
                    elif t < .7: carton(b, -.2, 0, 0, r.uniform(-9, 9), .36, .22, .30, True, sd + i); ph(b, 'Drill_01', .2, .09, .05, r=rot(r.uniform(0, 90), 90))
                    else: ph(b, 'multi_cleaner_5_litre', -.25, 0, 0, r.uniform(-30, 30)); ph(b, 'multi_cleaner_5_litre', 0, 0, .03, r.uniform(-30, 30)); [b.add(cyl(.05, .20, 16, b=.004, x=.22 + j * .11), ['#3a5670', '#8a2a20'][j], .4) for j in range(2)]
# ---- 바깥 ----
def cone(b, x, z, a=0, y=0, fallen=False):
    with b.push(x, y + (.14 if fallen else 0), z, r=rot(a) @ rot(0, 82 if fallen else 0)): b.add(box(.36, .03, .36, .012, 0, .015, 0), '#1c1c1d', .8); b.add(lathe([(.145, .03), (.135, .05), (.028, .70), (.022, .70)], 18), '#b5431a', .5); [b.add(lathe([(.1475 - .1628 * h0, h0), (.1475 - .1628 * h1, h1)], 18), '#d6d4cc', .35) for h0, h1 in ((.30, .42), (.52, .60))]; fallen or b.shade(.3, .3, m=.1)
def clothesbin(b, x, z, a=0, c='#2f6a48'):
    """헌 옷 수거함"""
    with b.push(x, 0, z, a): b.add(box(.95, 1.45, .85, .02, 0, .78, 0), c, .45, .1, cell='metalw'); b.add(box(.80, .30, .03, .01, 0, 1.18, .435), c, .4, .1, cell='metalw'); b.add(box(.66, .04, .05, .01, 0, 1.03, .455), ST, .4, .7); b.add(quad(.5, .19, 0, .72, .4275), '#ffffff', .5, cell='tag3', full=True) if False else None; [b.add(box(.10, .06, .10, .004, e * .38, .03, f * .32), '#2a2c2b', .6) for e in (-1, 1) for f in (-1, 1)]; b.solid(.95, 1.5, .85, mat='steel').shade(.95, .85, m=.3, k=.75)
def convex(b, x, z, a=0, h=2.6):
    """볼록 거울"""
    with b.push(x, 0, z, a): b.add(cyl(.04, h + .2, 12), '#b0501c', .45, .2); b.add(cyl(.42, .03, 34, b=.006, ax='z').mv(0, h, .06), '#b0501c', .4); m = lathe([(r * .40, .09 * (1 - r * r)) for r in np.linspace(0, 1, 7)], 34).mv(r=rot(0, 90)); b.add(m.mv(0, h, .09), '#c4ccd0', .04, 1.); b.add(lathe([(.445, -.10), (.445, .06)], 20, pi, TAU).mv(r=rot(0, 90)).mv(0, h, .10), '#b0501c', .4); b.solid(.08, h, .08, mat='steel', walk=False)
def bicycle(b, x, z, a=0, c='#3f5f78', lean=8, y=0):
    with b.push(x, y, z, r=rot(a) @ rot(0, 0, lean)):
        for q in (.52, -.52): b.add(tube([(0, .33 + .32 * sin(t), q + .32 * cos(t)) for t in np.linspace(0, TAU, 27)[:-1]], .018, 6, closed=True), '#19191a', .85); b.add(tube([(0, .33 + .295 * sin(t), q + .295 * cos(t)) for t in np.linspace(0, TAU, 27)[:-1]], .009, 5, closed=True), CHR, .3, .8); b.add(cyl(.02, .09, 9, ax='x').mv(-.045, .33, q), CHR, .3, .8); [b.add(tube([((-1) ** i * .03, .33, q), (0, .33 + .29 * sin(t), q + .29 * cos(t))], .0014, 3, cap=False), CHR, .3, .8) for i, t in enumerate(np.linspace(0, TAU, 19)[:-1])]
        F = lambda P, r=.014, cc=c: b.add(tube(P, r, 8), cc, .35, .2); F([(0, .33, -.52), (0, .30, -.08), (0, .78, -.20)]); F([(0, .33, -.52), (0, .74, -.19)], .010); F([(0, .30, -.08), (0, .72, .36)], .017); F([(0, .70, -.18), (0, .80, .34)], .015); F([(0, .33, .52), (0, .55, .42), (0, .92, .31)], .014); F([(-.28, .96, .20), (-.24, 1.0, .27), (0, .95, .31), (.24, 1.0, .27), (.28, .96, .20)], .011, CHR); F([(0, .78, -.20), (0, .90, -.23)], .012, CHR); b.add(pillow(.17, .06, .26, .4, 6, 6).mv(0, .90, -.24), '#1b1b1d', .6); b.add(cyl(.085, .008, 20, ax='x').mv(.03, .30, -.08), '#3a3c3d', .5, .6); [b.add(tube([(e * .05, .30, -.08), (e * .07, .30 + e * .15, -.03)], .008, 5), CHR, .35, .8) for e in (-1, 1)]; b.add(box(.34, .20, .24, .01, 0, .86, .52), '#8f9496', .5, .5, cell='sack'); b.add(box(.12, .012, .34, .003, 0, .70, -.50), CHR, .4, .7)
    b.push(x, y, z, a).solid(.2, 1.0, 1.5, mat='steel', walk=False).shade(.10, 1.4, m=.16, k=.5).pop()
def dumpster(b, x, z, a=0, c='#3a5a78', y=0):
    """큰 철제 쓰레기통"""
    with b.push(x, y, z, a):
        sec = [(-.62, .16), (.55, .16), (.72, 1.02), (.72, 1.10), (-.66, 1.22), (-.66, 1.14)]; b.add(extrude(sec, 1.70, .012).mv(r=rot(-90)), c, .5, .2, cell='metalw'); [b.add(box(.05, .90, 1.36, .006, u, .62, .02), c, .5, .2, cell='metalw') for u in (-.80, -.27, .27, .80)]; b.add(box(.84, .035, 1.46, .012, -.43, 1.19, .02).mv(r=rot(0, 0)), '#1f2224', .6); b.add(box(.84, .035, 1.46, .012, 0, 0, .73).mv(r=rot(0, -68)).mv(.43, 1.20, -.70), '#1f2224', .6); [b.add(cyl(.075, .04, 14, b=.008, ax='x').mv(e * .70 - .02, .075, f * .50), '#19191a', .7) for e in (-1, 1) for f in (-1, 1)]; [b.add(pillow(.55, .34, .45, .4, 8, 7).mv(.42 + .1 * i, 1.0, .1 - .3 * i, rot(40 * i)), '#1a1b1d', .35) for i in range(2)]; b.solid(1.7, 1.2, 1.38, mat='steel').shade(1.7, 1.3, m=.35, k=.8)
def trashpile(b, x, z, a=0, n=5, sd=0, y=0):
    with b.push(x, y, z, a): r = np.random.RandomState(sd); [b.add(pillow(.52, .40, .44, .42, 9, 8).mv(r.uniform(-.5, .5), .0 if i < 3 else .28, r.uniform(-.25, .25), rot(r.uniform(0, 360))), ['#1b1c1e', '#c9c6ba', '#1b1c1e', '#2c4a66'][r.randint(4)], .4) for i in range(n)]; [carton(b, .75 + .1 * i, .3 * i, .0, 20 * i, .40, .28, .30, sd=i) for i in range(2)]; b.solid(1.3, .5, .8, mat='rubber').shade(1.2, .7, m=.2)
def rduct(b, pts, r, c='#9aa1a3', hang=None, seg=1.2, n=22, ends=(1, 1)):
    """둥근 나선 바람 통로. pts 는 꺾이는 점들, hang 은 매단 천장 높이. 1.2m 마다 이음 고리가 있다"""
    Q = [A(*p) for p in pts]; R = r * 1.5; t = np.linspace(0, TAU, n + 1)
    def tub(p, q, cell='spir'):
        d = q - p; L = np.linalg.norm(d); d = d / L; up = A(0, 1, 0) if abs(d[1]) < .9 else A(1, 0, 0); u = np.cross(up, d); u /= np.linalg.norm(u); v = np.cross(d, u); N = [u * cos(a) + v * sin(a) for a in t]; P = [p + k * r for k in N] + [q + k * r for k in N]; T = [(a / TAU, 0) for a in t] + [(a / TAU, L / 1.2) for a in t]; w = n + 1; return Mesh(P, N + N, T, [z for j in range(n) for z in ((j, j + 1, j + w + 1), (j, j + w + 1, j + w))])
    def ring(p, d, k=.013, w=.035):
        d = d / np.linalg.norm(d); up = A(0, 1, 0) if abs(d[1]) < .9 else A(1, 0, 0); u = np.cross(up, d); u /= np.linalg.norm(u); v = np.cross(d, u); m = lathe([(r - .004, -w / 2), (r + k, -w / 2), (r + k, w / 2), (r - .004, w / 2)], n); b.add(m.mv(*p, np.stack([u, d, np.cross(u, d)], 1)), c, .42, .55, cell='flat')
    m = len(Q); cut = [0] + [R] * (m - 2) + [0]
    for i in range(m - 1):
        d = Q[i + 1] - Q[i]; L = np.linalg.norm(d); d = d / L; p, L2 = Q[i] + d * cut[i], L - cut[i] - cut[i + 1]; k = max(1, round(L2 / seg)); [b.add(tub(p + d * L2 * j / k, p + d * L2 * (j + 1) / k), c, .42, .55, cell='spir', full=True) for j in range(k)]; [ring(p + d * L2 * j / k, d) for j in range(k + 1)]
        if hang is not None and abs(d[1]) < .3:
            for j in range(0, k, 2):
                e = p + d * L2 * (j + .5) / k; s_ = np.cross(d, [0, 1, 0]); s_ /= np.linalg.norm(s_); y = hang - e[1]; b.add(tube([e + s_ * (r + .012) * cos(a) + A(0, 1, 0) * (r + .012) * sin(a) for a in np.linspace(pi, TAU, 13)], .010, 4), '#6f7779', .5, .6); [b.add(tube([e + s_ * g * (r + .012), e + s_ * g * (r + .012) + A(0, y, 0)], .006, 5, cap=False), '#6f7779', .5, .6) for g in (-1, 1)]
        if i < m - 2:                                                                                 # 다섯 마디로 꺾인다
            d2 = Q[i + 2] - Q[i + 1]; d2 = d2 / np.linalg.norm(d2); o = Q[i + 1] - d * R + d2 * R; W = [o - d2 * R * cos(a) + d * R * sin(a) for a in np.linspace(0, pi / 2, 7)]; b.add(tube(W, r, n, cap=False), c, .42, .55, cell='galv'); [ring(W[j], W[j + 1] - W[j - 1], .006, .014) for j in range(1, 6)]
    for i, e in ((0, ends[0]), (-1, ends[1])):
        if e: d = Q[1] - Q[0] if i == 0 else Q[-2] - Q[-1]; d = d / np.linalg.norm(d); b.add(tube([Q[i], Q[i] + d * .004], r, n), '#5a6062', .5, .5)
