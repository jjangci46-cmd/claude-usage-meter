"""애니메이션풍 주요 인물. python people2.py 출력폴더 이름...  (VRM_DIR: VRoid 공식 샘플을 둔 폴더)"""
import sys, numpy as np, anime, cast, forge
from PIL import Image
from anime import Person, strands
from numpy import sin, cos, pi, radians
from forge import M, tube, box, ball, lathe, move, grid, rgb
from rig import B, NB, nz, V, axis, frame, ry, rx, rz
sm = cast.sm
STEEL = M('#b4bccb', .30, 1, 'metal', tile=1.6); DSTEEL = M('#4a4f60', .34, 1, 'metal', tile=1.6); GOLD = M('#d9a441', .30, 1, 'metal', tile=3); LEA = M('#5a3422', .6, 0, 'leather', tile=2.5); LEB = M('#2a1f1e', .55, 0, 'leather', tile=2.5); RED = M('#b3121f', .85, 0, 'plain', tile=2)
TOP, BELT = 1.42, 1.035


def coat(s, base, dark, trim, lining, hem=.40, gap=(.0, .16), back=.02, tails=True, sleeve=None, cuff=None, belt=BELT, piping=True, chest=None, collar=None):
    """롱코트 칠하기: 앞이 벌어진 자락, 금색 단, 소매 단, 옷깃"""
    tuck(s); c = s.paint('tops'); x, y, z, ax, th = c.x, c.y, c.z, c.ax, c.th; arm = ax > .185; col_ = y > s.J('neck')[1] - .005; body = c.M & ~arm; skirt = body & (y < belt)
    shade = 1 - .22 * sm(belt, hem, y) * skirt; c.fill(base); c.c *= shade[..., None]
    q = np.clip((belt - y) / (belt - hem), 0, 1); g = gap[0] + (gap[1] - gap[0]) * q ** .85; front = z > -.02; open_ = skirt & front & (ax < g)
    if tails: open_ |= skirt & ~front & (ax < .012 + back * q) & (q > .28)                         # 뒤트임
    lo = hem + .10 * np.clip(np.cos(np.radians(th)), 0, 1); c.A[skirt & (y < lo)] = 0; c.A[open_] = 0; edge = np.minimum(np.where(front, ax - g, 9), np.where(~front & (q > .28), ax - .012 - back * q, 9)); edge = np.where(skirt, np.minimum(edge, (y - lo)), 9)
    c.c[skirt & (edge < .034)] = rgb(dark); 
    if trim: c.c[skirt & (edge > .006) & (edge < .017)] = rgb(trim); c.c[skirt & (edge > .021) & (edge < .024)] = rgb(trim)
    # 옷자락의 세로 주름을 새로 그린다
    w = np.sin(np.radians(th) * 11 + 1.3 * np.sin(y * 9)) * .5 + np.sin(np.radians(th) * 23 + y * 4) * .3; c.c *= (1 + .16 * w * skirt * sm(0, .3, q))[..., None]
    # 앞섶과 단추
    f = body & (z > 0) & (y > belt) & ~col_
    if chest: c.fill(chest, f & (ax < .052 + .05 * sm(1.18, 1.44, y)))
    if piping and trim:
        d = ax - (.052 + .05 * sm(1.18, 1.44, y)); c.band(trim, np.where(f, d, 9), .0042, dark); c.dots(trim, [(sg * (.034 + .034 * sm(1.18, 1.44, yy)), yy, .12) for yy in np.linspace(belt + .06, 1.38, 5) for sg in (-1, 1)], .0095)
    c.c[f & (ax < .0022)] = rgb(dark)
    # 옷깃
    if collar: c.fill(collar, body & col_)
    if trim: c.band(trim, np.where(body & col_, y - (s.J('neck')[1] + .012), 9), .0035); top = np.where(body & col_, c.P[..., 1], 0).max(); c.band(trim, np.where(body & col_, y - (top - .008), 9), .004)
    # 소매: 원래 있던 흰 줄은 지우고 금줄과 단을 넣는다
    if sleeve: c.fill(sleeve, arm)
    if cuff: c.fill(cuff, arm & (ax > .545)); 
    if trim: [c.band(trim, np.where(arm, ax - a, 9), b, dark) for a, b in ((.545, .0045), (.655, .005), (.232, .003))]
    c.f = np.clip(c.f, .55, 1.5); return c


def emblem(c, at, r, col, back=True):
    """등에 새기는 용의 해 문장"""
    m = c.M & (c.ax < .19) & ((c.z < 0) if back else (c.z > 0)); dx, dy = c.x - at[0], c.y - at[1]; d = np.hypot(dx, dy) / r; a = np.arctan2(dx, dy); ray = .66 + .30 * np.abs(((a / (2 * pi) * 12) % 1) * 2 - 1) ** 1.4; q = ((d > .47) & (d < .55)) | ((d > .60) & (d < ray)); 
    eye = (np.abs(dx) / r < .30 * np.sqrt(np.clip(1 - (dy / r / .40) ** 2, 0, 1))) & (np.abs(dx) / r > .05 * np.sqrt(np.clip(1 - (dy / r / .34) ** 2, 0, 1))) & (np.abs(dy) / r < .40); c.c[m & (q | eye)] = rgb(col); return c


def plate(s, c, size=1.0, mat=STEEL, trim=GOLD, lames=4):
    """어깨 갑옷: 겹겹이 내려오는 판. 위쪽 깃은 살짝 선다"""
    sg = 1 if c == 'L' else -1; a, e = s.J('arm' + c), s.J('fore' + c); d = nz(e - a); up = nz(V(sg * .62, 1, -.02)); up = nz(up - d * (up @ d) * .55); fw = nz(np.cross(up, d)) * sg; w = s.mix([('arm' + c, .55), ('clav' + c, .45)], 1)[0]
    for i in range(lames):
        t0, t1 = -.045 + .040 * i, .030 + .046 * i; r0, r1 = (.080 + .004 * i) * size, (.098 - .001 * i) * size; n, m = 5, 17; v, uv = [], []
        for q in range(n):
            t = q / (n - 1); ctr = a + d * (t0 + (t1 - t0) * t) + up * .004
            for j in range(m): h = radians(-104 + 208 * j / (m - 1)); r = r0 + (r1 - r0) * t ** .7 + .010 * max(0, cos(h)) ** 6 * t; v.append(ctr + (up * cos(h) + fw * sin(h)) * r * (1 - .10 * abs(sin(h)) ** 3)); uv.append((h * r0, t * .08))
        v = np.array(v); F = grid(n, m); F = F if np.cross(v[F[8][1]] - v[F[8][0]], v[F[8][2]] - v[F[8][0]]) @ (v[F[8][0]] - a) > 0 else F[:, ::-1]; q = len(v); inn = v - np.repeat([(x - a - d * ((x - a) @ d)) for x in v], 1, 0) * .07
        s.put(np.vstack([v, inn]), np.vstack([F, F[:, ::-1] + q]), mat, np.vstack([uv, uv]), w=np.tile(w, (2 * q, 1)), crease=60); E = v[-m:]; tv, f, u = tube(E, .0046 * size, 6); s.put(tv, f, trim, u, w=np.tile(w, (len(tv), 1)))
        if i == 0: tv, f, u = tube(v[:m] + up * .004, .005 * size, 6); s.put(tv, f, trim, u, w=np.tile(w, (len(tv), 1)))
    return s


def scarf(s, mat, tails=((1, .92, .062), (-1, .72, .056))):
    """얇은 천을 두 번 감아 겹친 목도리와 등 뒤로 날리는 두 자락"""
    n = s.J('neck'); rs = np.random.RandomState(4)
    for k, (y0, h, r0, tilt) in enumerate(((-.078, .080, .122, .016), (-.030, .070, .108, -.010))):
        nt, nh = 9, 40; v, uv = [], []
        for i in range(nt):
            t = i / (nt - 1)
            for j in range(nh + 1): a = 2 * pi * j / nh; b = np.sin(t * pi) ** .7; r = r0 * (.80 + .24 * b) + .0050 * sin(a * 5 + t * 6 + k) + .0045 * sin(t * 13 + a * 2); drop = -.030 * max(0, cos(a)) ** 2 * (1 - t); v.append((sin(a) * r * 1.06, n[1] + y0 + h * t + tilt * cos(a) + drop, n[2] + .010 + cos(a) * r)); uv.append((a * .1, t * h))
        v = np.array(v); F = grid(nt, nh + 1)[:, ::-1]; f0 = F[60]; F = F if np.cross(v[f0[1]] - v[f0[0]], v[f0[2]] - v[f0[0]]) @ (v[f0[0]] - n) > 0 else F[:, ::-1]; s.put(v, F, mat, uv, w=s.mix([('chest', .7), ('neck', .3)], len(v)))
    for sg, L, w0 in tails:
        nt, nu = 18, 9; v, uv, W = [], [], []
        for i in range(nt):
            t = i / (nt - 1); y = n[1] - .01 - L * t; w = w0 * (.55 + .75 * t ** .7)
            for j in range(nu): u = j / (nu - 1) * 2 - 1; v.append((sg * (.030 + .070 * t) + u * w, y - (.035 * (j % 2) if i == nt - 1 else 0), n[2] - .118 - .050 * t + .012 * sin(u * 6 + sg + t * 4) * (.5 + t))); uv.append((u * w, y)); q = np.zeros(NB); a, b, c = sm(0, .14, t), sm(.20, .5, t), sm(.5, .88, t); q[B['chest']] = 1 - a; q[B['cape1']] = a * (1 - b); q[B['cape2']] = b * (1 - c); q[B['cape3']] = c; W.append(q)
        v, uv, W = map(np.array, (v, uv, W)); q = len(v); F = grid(nt, nu)[:, ::-1]; s.put(np.vstack([v, v + V(0, 0, .006)]), np.vstack([F, F[:, ::-1] + q]), mat, np.vstack([uv, uv]), w=np.vstack([W, W]))
    return s


def greaves(s, mat, trim, top=.50):
    """무릎 아래를 감싸는 장화와 정강이 판"""
    for c in 'LR':
        y0, y1 = s.J('foot' + c)[1], s.J('shin' + c)[1]; T = lambda y: (y1 - y) / (y1 - y0); s.limb('shin' + c, 'foot' + c, (T(top - .03), T(.12)), lambda t, h: .010 + .010 * max(0, 1 - abs(t - T(top - .03)) * 8), LEB, nt=9, nth=18, far=.2); s.limb('shin' + c, 'foot' + c, (T(top), T(top - .035)), .026, trim, nt=3, nth=18, far=.2, crease=50)
        s.limb('shin' + c, 'foot' + c, (T(top - .005), T(.13)), lambda t, h: .024 + .012 * max(0, cos(radians(h))) ** 5, mat, th=(-80, 80), nt=8, nth=13, far=.2, bone='shin' + c, crease=45)
        k = s.J('shin' + c); [s.put(*(lambda q: (move(q[0], frame(V(1, 0, 0), V(0, -1, 0)), k + V(0, .012 - .030 * i, .062 - .006 * i)), q[1]))(lathe([(.001, .030), (.030, .026), (.050, .012), (.058, -.010)], 18)), mat if i == 0 else trim, w=s.mix([('thigh' + c, .4), ('shin' + c, .6)], 76), crease=60) for i in range(1)]
    return s


def bracer(s, mat, trim, side='LR', a=.30, b=.96):
    for c in side: s.limb('fore' + c, 'hand' + c, (a, b), lambda t, h: .012 + .010 * max(0, t - .7) + (.004 if t < a + .06 else 0), mat, nt=7, nth=18, far=.2, bone='fore' + c, crease=50); [s.limb('fore' + c, 'hand' + c, (q, q + .05), .020 + .004 * i, trim, nt=3, nth=18, far=.2, bone='fore' + c) for i, q in enumerate((a, b - .05))]
    return s


def hairline(col, extra=None):
    def f(im, p):
        a = np.asarray(im, float) / 255; l = a[..., :3] @ [.3, .59, .11]; H = a.shape[0]; m = (l < .42) & (np.arange(H)[:, None] < H * .56) & (a[..., 0] - a[..., 2] < .12); m[int(H * .40):, int(H * .2):int(H * .8)] = False; a[m, :3] = rgb(col) * (.8 + .5 * l[m][:, None]); 
        if extra: extra(a, p)
        return Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8), 'RGBA')
    return f


def tuck(s, d=.014):
    """코트 밑 바지를 살짝 안으로 넣어 주머니가 뚫고 나오지 않게 한다"""
    p = s.P_['bottoms'][0]; k = sm(.50, .62, p['v'][:, 1])[:, None]; p['v'] = p['v'] - p['n'] / np.maximum(np.linalg.norm(p['n'], axis=1, keepdims=True), 1e-9) * d * k; p['v'][:, 0] *= 1 - .05 * k[:, 0]; return s


def hero(out):
    s = Person('c', 1.80); c = coat(s, '#22335f', '#121a35', '#e0ae4a', '#7a1420', hem=.37, gap=(.004, .17), chest='#18233f', collar='#18233f', cuff='#18233f'); emblem(c, (0, 1.27, 0), .098, '#e0ae4a'); s.skirt_weights(BELT - .01, .55)
    b = s.paint('bottoms', 768, 768); b.fill('#23232f'); b.fill('#1a1a24', b.y < .52); b.f = np.clip(b.f, .5, 1.7); h = s.paint('shoes', 256, 256); h.fill('#2b201f'); h.f = np.clip(h.f, .45, 1.8)
    s.hairtex = strands('#a9b2cf', '#e4e8f6', '#ffffff', light=.09); s.skin(f'{out}/hero.webp', face=hairline('#a9b2cf'), iris=['#0a1634', '#1c4fa8', '#39a5f0', '#c8f4ff'], brow=['#6d7390', '#a7adc4'], lash=['#1a1722', '#3a3a50', '#5a5d78'], angry=.35)
    plate(s, 'L', 1.06); plate(s, 'R', .92, LEB.but(col='#3b2a26'), GOLD, 3); bracer(s, STEEL, GOLD); greaves(s, STEEL, GOLD); s.belt(BELT, LEA, .046, .010, GOLD); s.belt(BELT - .045, LEB, .030, .018, STEEL); s.pouch(.175, .95, .055, LEA, yaw=75); s.pouch(-.17, .95, .05, LEA, yaw=-75); s.strap((.10, 1.44, .03), (-.15, 1.05, .03), LEB, .030, .012); s.strap((-.15, 1.05, -.03), (.10, 1.44, -.05), LEB, .030, .012, back=True); scarf(s, RED); cast.hold(s, cast.sword(), 'wpnR'); s.save(f'{out}/hero.json')


def young(out):
    """팔 년 전의 렌. 갑옷도 목도리도 없다. 형편껏 껴입은 잿빛 외투와 헝겊으로 묶은 팔다리"""
    s = Person('c', 1.70); c = coat(s, '#6a6258', '#474037', None, '#3a332c', hem=.46, gap=(.004, .12), tails=False, piping=False, chest='#57503f', collar='#4a4338', cuff='#4a4338'); s.skirt_weights(BELT - .01, .55); b = s.paint('bottoms', 768, 768); b.fill('#3a3630'); b.fill('#2e2a25', b.y < .50); b.f = np.clip(b.f, .5, 1.7); h = s.paint('shoes', 256, 256); h.fill('#3b2d24'); h.f = np.clip(h.f, .45, 1.8)
    s.hairtex = strands('#a9b2cf', '#e4e8f6', '#ffffff', light=.09); s.skin(f'{out}/young.webp', face=hairline('#a9b2cf'), iris=['#0a1634', '#1c4fa8', '#39a5f0', '#c8f4ff'], brow=['#6d7390', '#a7adc4'], lash=['#1a1722', '#3a3a50', '#5a5d78'], angry=.12); rag = M('#8d8371', .95, 0, 'cloth', tile=2.4); bracer(s, rag, rag); greaves(s, LEA, LEB, .42); s.belt(BELT, LEB, .040, .010, LEA); s.pouch(.165, .92, .055, LEA, yaw=75); s.strap((.10, 1.36, .03), (-.15, .99, .03), LEA, .024, .012); s.strap((-.15, .99, -.03), (.10, 1.36, -.05), LEA, .024, .012, back=True); cast.hold(s, cast.sword(), 'wpnR'); s.save(f'{out}/young.json')


def lad(out):
    """십 년 전의 이안. 렌과 같은 얼굴에 검은 머리. 아직 눈은 푸르고, 물려 입은 갈색 외투가 크다"""
    s = Person('c', 1.56); c = coat(s, '#6b4a36', '#472f24', None, '#33251e', hem=.42, gap=(.004, .10), tails=False, piping=False, chest='#5a3d2d', collar='#7d6a52', cuff='#7d6a52'); s.skirt_weights(BELT - .01, .55); b = s.paint('bottoms', 768, 768); b.fill('#3b342c'); b.fill('#2c2620', b.y < .50); b.f = np.clip(b.f, .5, 1.7); h = s.paint('shoes', 256, 256); h.fill('#33271f'); h.f = np.clip(h.f, .45, 1.8)
    s.hairtex = strands('#15131a', '#2a2632', '#5a5060'); s.skin(f'{out}/lad.webp', face=hairline('#15131a'), iris=['#0a1634', '#1c4fa8', '#39a5f0', '#c8f4ff'], brow=['#15131a', '#2c2630'], angry=.0); rag = M('#8d8371', .95, 0, 'cloth', tile=2.4); bracer(s, rag, rag); greaves(s, rag, LEB, .40); s.belt(BELT, LEB, .036, .010, LEA); scarf(s, M('#6f7f8c', .92, 0, 'cloth', tile=2)); cast.hold(s, cast.sword(.80, .044, .16, .18, M('#8f949e', .5, 1, 'metal'), M('#5a5e68', .5, 1, 'metal'), LEA), 'wpnR'); s.save(f'{out}/lad.json')


# ── 얼굴에 나이와 상처를 그린다 ──
def lines(col, L, w=2.2, k=.75):
    """UV(0~1) 위의 선 [(x,y),...] 들을 얼굴 그림에 얹는다. 좌우 대칭은 부르는 쪽에서"""
    from PIL import ImageDraw, ImageFilter
    def f(a, p):
        H, W = a.shape[:2]; im = Image.new('L', (W, H), 0); g = ImageDraw.Draw(im)
        for q in L: g.line([(x * W, y * H) for x, y in q], fill=255, width=max(1, int(w * W / 1024)), joint='curve')
        m = np.asarray(im.filter(ImageFilter.GaussianBlur(W / 1024 * 1.1)), float)[..., None] / 255 * k; a[..., :3] = a[..., :3] * (1 - m) + rgb(col) * m
    return f


def both(*fs):
    def f(a, p): [q(a, p) for q in fs]
    return f


AGE = lines('#b9836a', [[(.335, .575), (.36, .60), (.385, .61)], [(.665, .575), (.64, .60), (.615, .61)], [(.40, .655), (.385, .70), (.385, .73)], [(.60, .655), (.615, .70), (.615, .73)], [(.42, .33), (.50, .325), (.58, .33)], [(.44, .36), (.50, .355), (.56, .36)]], 2.4, .6)


def stubble(col, k=.5, full=True):
    """턱과 뺨 아래 수염 자국"""
    def f(a, p):
        P, N, M = anime.raster(p, a.shape[1], a.shape[0]); e = 1.60; y = P[..., 1]; top = M & (P[..., 2] > .0); r = np.random.RandomState(1).rand(*y.shape); d = np.clip((e - y) / .018, 0, 1) * np.clip((P[..., 2] - .0) / .04, 0, 1) * (np.abs(P[..., 0]) < .075); m = (d * (.55 + .45 * r) * k * top)[..., None]; a[..., :3] = a[..., :3] * (1 - m) + rgb(col) * m
    return f


def lock(p0, p1, bend, w, mat, s, bone='head', seg=9, flat=.42, W=None):
    """머리칼 한 다발"""
    p0, p1, bend = V(*p0), V(*p1), V(*bend); T = np.linspace(0, 1, seg); P = [p0 * (1 - t) ** 2 + bend * 2 * t * (1 - t) + p1 * t * t for t in T]; v, f, u = tube(P, [w * (.55 + .8 * sin(pi * min(1, t * .9 + .1))) * (1 - t ** 3) + .0006 for t in T], 7, flat=(1.25, flat)); s.put(v, f, mat, u, bone, w=W, crease=180)


def facehit(s):
    """얼굴 겉면을 찾는다: 머리 가운데에서 바깥으로 쏜 빛줄기"""
    from mathutils import Vector
    if not hasattr(s, 'fbvh'): P = [p for p in s.P_['face'] if len(p['f']) > 600]; p = P[0]; s.fbvh = forge.BVHTree.FromPolygons([tuple(x) for x in p['v']], [tuple(map(int, t)) for t in p['f']])
    e = (s.eyes['L'] + s.eyes['R']) / 2
    def f(a, y):
        o = Vector((0, y, e[2] - .045)); h = s.fbvh.ray_cast(o, Vector((sin(a), 0, cos(a))), .3); return np.array(h[0]) if h[0] is not None else None
    return f, e


def beardy(s, mat, L=.10, n=21, wide=.085, seed=2, stache=True):
    r = np.random.RandomState(seed); hit, e = facehit(s)
    for row in range(4):
        for i in range(n):
            a = radians(-84 + 168 * i / (n - 1)) + r.uniform(-.05, .05); y = e[1] - .066 - .012 * row + .034 * abs(sin(a)) ** 2; p = hit(a, y)
            if p is None: continue
            p = p + V(sin(a), 0, cos(a)) * .001; l = L * (.40 + .65 * cos(a) ** 2) * r.uniform(.8, 1.15); q = p + V(sin(a) * .006 - .25 * p[0], -l, cos(a) * .016 - .012); lock(p, q, (p + q) / 2 + V(sin(a) * .012, .006, cos(a) * .016), .0085, mat, s)
    if stache:
        for sg in (-1, 1):
            for k in range(3): p, q = hit(sg * .05, e[1] - .047 - .003 * k), hit(sg * (.42 + .06 * k), e[1] - .064 - .006 * k); lock(p + V(0, 0, .002), q + V(sg * .006, -.004, .006), (p + q) / 2 + V(0, .008, .012), .0062, mat, s)


def longhair(s, mat, L=.34, n=26, y=.02, seed=4, back=.02, w=.0135, spread=1.0):
    """등 뒤로 내려오는 긴 머리. 끝은 망토 뼈를 조금 따라 흔들린다"""
    r = np.random.RandomState(seed); hd = s.J('head')
    for i in range(n):
        a = radians(110 + 140 * i / (n - 1)) + r.uniform(-.04, .04); p = V(sin(a) * .086, hd[1] + .085 + y + r.uniform(-.02, .02), hd[2] - .010 + cos(a) * .092); l = L * r.uniform(.78, 1.08); q = p + V(sin(a) * .05 * spread, -l, -.045 - back); T = np.linspace(0, 1, 11); b = (p + q) / 2 + V(sin(a) * .05, .03, cos(a) * .055); P = [p * (1 - t) ** 2 + b * 2 * t * (1 - t) + q * t * t for t in T]; v, f, u = tube(P, [w * (.6 + .7 * sin(pi * min(1, t + .1))) * (1 - t ** 4) + .0006 for t in T], 7, flat=(1.3, .45)); t = np.clip((p[1] - v[:, 1]) / l, 0, 1); W = np.zeros((len(v), NB)); k = sm(.15, .75, t); W[:, B['head']] = 1 - k; W[:, B['chest']] = k * .55; W[:, B['cape1']] = k * .45; s.put(v, f, mat, u, w=W, crease=180)


GREY = M('#b9bcc8', .5, 0, 'hair', tile=6); WHITE = M('#eceef4', .5, 0, 'hair', tile=6)


def captain(out):
    s = Person('c', 1.86); c = coat(s, '#8c1c26', '#3a1016', '#d9a441', None, hem=.36, gap=(.01, .18), chest='#2b2f3c', collar='#3a1016', cuff='#3a1016'); emblem(c, (0, 1.30, 0), .10, '#d9a441'); s.skirt_weights(BELT, .55); b = s.paint('bottoms', 768, 768); b.fill('#24242c'); h = s.paint('shoes', 256, 256); h.fill('#241816'); s.hairtex = strands('#26282f', '#474a55', '#8d909c')
    s.skin(f'{out}/captain.webp', iris=['#14161c', '#3a4658', '#7f94ac', '#dfe8f2'], brow=['#2f313a', '#565964'], face=hairline('#34363f', both(AGE, stubble('#4a4d59', 1.0), lines('#c96a58', [[(.355, .40), (.365, .47), (.352, .54), (.36, .60)]], 5, .85))), angry=.5, tint=(.97, .92, .89), size=1536)
    beardy(s, M('#565965', .6, 0, 'hair', tile=6), .034, 29); w = STEEL; s.cuirass(w, GOLD, .014, (1.12, 1.50), True, .012); [plate(s, c, 1.18, w, GOLD, 4) for c in 'LR']; bracer(s, w, GOLD); greaves(s, w, GOLD, .52); s.belt(BELT + .02, LEA, .05, .014, GOLD); s.cape(M('#7a1420', .85, 0, 'plain', tile=2), 1.52, .24, .18, .42, z0=-.14, trim='#d9a441'); cast.hold(s, cast.sword(1.0, .056), 'wpnR'); s.meta = dict(lining=[.55, .1, .12]); s.save(f'{out}/captain.json')


def king(out):
    s = Person('c', 1.74); c = coat(s, '#e8e2d6', '#6a1626', '#d9a441', None, hem=.10, gap=(.0, .03), chest='#6a1626', collar='#6a1626', cuff='#6a1626', tails=False); emblem(c, (0, 1.24, 0), .09, '#d9a441'); s.skirt_weights(BELT, .5); b = s.paint('bottoms', 768, 768); b.fill('#3a1420'); h = s.paint('shoes', 256, 256); h.fill('#3a2418'); s.hairtex = strands('#c9ccd6', '#eceef4', '#ffffff')
    s.skin(f'{out}/king.webp', iris=['#1a2634', '#4a708c', '#9ac4dc', '#eaf6ff'], brow=['#c9ccd6', '#f2f4f8'], face=hairline('#c9ccd6', both(AGE, lines('#b9836a', [[(.33, .60), (.37, .625)], [(.67, .60), (.63, .625)]], 2, .5))), tint=(.98, .94, .92), size=1536); beardy(s, WHITE, .17, 19); longhair(s, WHITE, .26, 24)
    n = s.J('neck'); v, f, uv = tube([(sin(t) * .165, n[1] - .050 - .05 * max(0, cos(t)), n[2] + cos(t) * .130) for t in np.linspace(0, 2 * pi, 29)], [.040 + .004 * sin(i * 2.1) for i in range(29)], 10, False); s.put(v, f, M('#f4f1ea', .95, 0, 'hair', tile=3), uv); s.cape(M('#7a1626', .85, 0, 'plain', tile=2), 1.46, .04, .20, .44, z0=-.13, trim='#f4f1ea'); s.belt(BELT - .01, GOLD, .05, .014, GOLD)
    e = (s.eyes['L'] + s.eyes['R']) / 2; c = V(0, e[1] + .070, e[2] - .050); v, f, uv = lathe([(.122, 0), (.128, .040)], 34, lambda h, y: (.93, 1.06)); s.put(v + c, f, GOLD, uv, 'head'); s.put(v * V(.97, 1, .97) + c, f[:, ::-1], GOLD, uv, 'head')
    for i in range(9): t = 2 * pi * i / 9; v, f, uv = lathe([(.016, 0), (.010, .030), (.001, .062)], 6); s.put(v + c + V(sin(t) * .126 * .93, .036, cos(t) * .126 * 1.06), f, GOLD, uv, 'head'); v, f, uv = ball(.008, tuple(c + V(sin(t) * .131 * .93, .019, cos(t) * .131 * 1.06)), 8); s.put(v, f, M('#ff2a3a', .15, 0, glow=.3), uv, 'head')
    s.meta = dict(lining=[.6, .12, .16]); s.save(f'{out}/king.json')


def roen(out):
    s = Person('c', 1.84, hair='a'); c = coat(s, '#2f5a46', '#16302a', '#cfd6de', None, hem=.36, gap=(.01, .18), chest='#1c3a30', collar='#16302a', cuff='#16302a'); emblem(c, (0, 1.29, 0), .10, '#cfd6de'); s.skirt_weights(BELT, .55); b = s.paint('bottoms', 768, 768); b.fill('#3a332c'); h = s.paint('shoes', 256, 256); h.fill('#2a1c16'); s.hairtex = strands('#8a3a1a', '#c8602a', '#f0a052')
    s.skin(f'{out}/roen.webp', iris=['#0c2418', '#1f6a44', '#57c886', '#d8ffe4'], brow=['#7a3418', '#b8561f'], face=hairline('#8a3a1a', both(stubble('#8a3a1a', .55), lines('#c96a58', [[(.62, .43), (.655, .50), (.67, .565)]], 5, .8))), tint=(.99, .94, .90), size=1536)
    s.cuirass(STEEL, M('#cfd6de', .3, 1, 'metal'), .014, (1.12, 1.47), True, .010); [plate(s, c, 1.05, STEEL, M('#cfd6de', .3, 1, 'metal'), 3) for c in 'LR']; bracer(s, LEA, STEEL); greaves(s, LEB, STEEL, .52); s.belt(BELT + .01, LEA, .05, .014, STEEL); n = s.J('neck'); v, f, uv = tube([(sin(t) * .160, n[1] - .045 - .04 * max(0, cos(t)), n[2] - .01 + cos(t) * .130) for t in np.linspace(0, 2 * pi, 29)], [.044 + .008 * sin(i * 2.7) for i in range(29)], 10, False); s.put(v, f, M('#8a7560', .95, 0, 'hair', tile=3), uv); s.cape(M('#24483a', .85, 0, 'plain', tile=2), 1.50, .26, .18, .42, z0=-.14, trim='#cfd6de'); cast.hold(s, cast.sword(1.0, .05), 'wpnR'); s.meta = dict(lining=[.25, .38, .30]); s.save(f'{out}/roen.json')


def ian(out, face=False):
    """동생 이안. 렌과 같은 얼굴, 검은 머리. 흰 가면"""
    s = Person('c', 1.80); c = coat(s, '#1b1a22', '#0c0b10', '#c8283a', None, hem=.30, gap=(.004, .17), chest='#101016', collar='#0c0b10', cuff='#0c0b10'); emblem(c, (0, 1.27, 0), .10, '#c8283a'); s.skirt_weights(BELT - .01, .5); b = s.paint('bottoms', 768, 768); b.fill('#131218'); h = s.paint('shoes', 256, 256); h.fill('#141014'); s.hairtex = strands('#15131a', '#26222e', '#54424e'); mole = lines('#4a2a24', [[(.596, .588), (.597, .589)]], 9, 1.0)
    s.skin(f'{out}/{"ianface" if face else "ian"}.webp', iris=['#1c0408', '#7a101c', '#e0384a', '#ffd0c8'], brow=['#15131a', '#2c2630'], face=hairline('#15131a', mole), angry=.0 if face else .5); e = (s.eyes['L'] + s.eyes['R']) / 2; dk = M('#23222c', .34, 1, 'metal', tile=1.6); rd = M('#c8283a', .32, 1, 'metal', tile=3)
    if not face:
        n, m = 13, 19; v, uv = [], []; F0 = next(p for p in s.P_['face']); T = forge.BVHTree.FromPolygons([tuple(p) for p in F0['v']], [tuple(map(int, t)) for t in F0['f']]); from mathutils import Vector
        for i in range(n):
            for j in range(m):
                y = e[1] + .046 - .126 * i / (n - 1); x = (-1 + 2 * j / (m - 1)) * (.074 - .036 * max(0, (i / (n - 1) - .45)) - .046 * max(0, 1 - i / 3.2) ** 2); q = T.ray_cast(Vector((x, y, .5)), Vector((0, 0, -1)), 1.0); z = q[0][2] if q[0] is not None and q[0][2] > e[2] - .05 else e[2] + .02 - .8 * abs(x); v.append((x, y, z + .010)); uv.append((x, y))
        v = np.array(v); Z = v[:, 2].reshape(n, m)
        for _ in range(3): q = np.pad(Z, 1, 'edge'); Z = np.maximum(Z, (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4)
        v[:, 2] = Z.ravel() + .001; F = grid(n, m); F = F if np.cross(v[F[90][1]] - v[F[90][0]], v[F[90][2]] - v[F[90][0]])[2] > 0 else F[:, ::-1]; ctr = v[F].mean(1); hole = np.zeros(len(F), bool)
        for sg in (-1, 1): d = ctr - e; hole |= ((d[:, 0] - sg * .036) / .024) ** 2 + ((d[:, 1] + .002 - .25 * (abs(d[:, 0]) - .036)) / .0095) ** 2 < 1
        s.put(v, F[~hole], M('#f2eee6', .35, 0, 'plain', tile=3), uv, 'head', crease=180); s.put(v - V(0, 0, .004), F[~hole][:, ::-1], M('#3a3034', .9), uv, 'head')
        for q in ([(.030, .030), (.036, -.028), (.030, -.062)], [(-.030, .030), (-.036, -.028), (-.030, -.062)]): p = [V(e[0] + x, e[1] + y, 0) for x, y in q]; p = [V(a[0], a[1], v[np.argmin(np.hypot(v[:, 0] - a[0], v[:, 1] - a[1])), 2] + .002) for a in p]; tv, f, u = tube(p, [.0026, .0034, .0008], 6); s.put(tv, f, M('#c8283a', .5), u, 'head')
    plate(s, 'R', 1.06, dk, rd); plate(s, 'L', .92, dk, rd, 3); bracer(s, dk, rd); greaves(s, dk, rd); s.belt(BELT, LEB, .046, .010, rd); s.strap((-.10, 1.44, .03), (.15, 1.05, .03), LEB, .030, .012); s.strap((.15, 1.05, -.03), (-.10, 1.44, -.05), LEB, .030, .012, back=True); scarf(s, M('#17151c', .85, 0, 'plain', tile=2)); cast.hold(s, cast.sword(.96, .05, .2, .24, M('#4a3a44', .26, 1, 'metal'), rd, LEB, M('#ff2a3a', .5, 0, glow=.5)), 'wpnR'); s.meta = dict(lining=[.60, .08, .12]); s.save(f'{out}/{"ianface" if face else "ian"}.json')


def valok(out):
    s = Person('c', 1.92); c = coat(s, '#17151c', '#0a090d', '#e08a2a', None, hem=.16, gap=(.0, .12), chest='#2a1014', collar='#0a090d', cuff='#0a090d'); emblem(c, (0, 1.34, 0), .11, '#e08a2a'); s.skirt_weights(BELT + .05, .5); b = s.paint('bottoms', 768, 768); b.fill('#121116'); h = s.paint('shoes', 256, 256); h.fill('#120e10'); s.hairtex = strands('#1a181e', '#34303a', '#7a7280')
    s.skin(f'{out}/valok.webp', iris=['#2a0a02', '#a8400a', '#ffa22a', '#fff0b0'], brow=['#1a181e', '#34303a'], face=hairline('#1a181e', both(AGE, stubble('#1c1a20', .85), lines('#8a2a20', [[(.60, .40), (.62, .52), (.605, .64)]], 5, .8))), angry=1.0, tint=(.93, .86, .84), size=1536); dk = M('#2b2934', .32, 1, 'metal', tile=1.6); hot = M('#e08a2a', .30, 1, 'metal', tile=3); em = M('#ff6a1a', .5, 0, glow=.8)
    beardy(s, M('#26232a', .5, 0, 'hair', tile=6), .060, 17); longhair(s, M('#2a2730', .5, 0, 'hair', tile=6), .36, 28); s.cuirass(dk, hot, .02, (1.14, 1.55), True, .02); [plate(s, c, 1.55, dk, hot, 5) for c in 'LR']; bracer(s, dk, hot); greaves(s, dk, hot, .56); s.belt(BELT + .05, LEB, .07, .020, hot); s.cape(M('#1a1016', .9, 0, 'plain', tile=2), 1.60, .08, .24, .60, z0=-.16, trim='#e08a2a')
    for i in range(3): v, f, uv = ball((.016, .022, .010), (0, 1.40 - .075 * i, s.surf(V(0, 1.40 - .075 * i, 0)) + .036), 10); s.put(v, f, em, uv, 'chest')
    e = (s.eyes['L'] + s.eyes['R']) / 2
    for i, (a, L) in enumerate(((-72, .10), (-44, .16), (-16, .24), (16, .24), (44, .16), (72, .10))): a = radians(a); p = V(sin(a) * .100, e[1] + .080, e[2] - .062 + cos(a) * .100); q = p + V(sin(a) * .05, L, -.02 + cos(a) * .02); v, f, uv = tube([p, (p + q) / 2 + V(sin(a) * .015, 0, .012), q], [.012, .009, .001], 7, flat=(1, .6)); s.put(v, f, dk, uv, 'head')
    v, f, uv = lathe([(.104, .064), (.108, .096)], 34, lambda h, y: (.95, 1.05)); s.put(v + V(0, e[1], e[2] - .062), f, hot, uv, 'head'); s.put(v * V(.97, 1, .97) + V(0, e[1], e[2] - .062), f[:, ::-1], hot, uv, 'head'); cast.hold(s, cast.sword(1.5, .10, .46, .42, M('#5d5a68', .28, 1, 'metal'), hot, LEB, M('#ff6a1a', .5, 0, glow=.8), .5), 'wpnR'); s.meta = dict(lining=[.62, .22, .08]); s.save(f'{out}/valok.json')


def mirel(out):
    """종지기 소녀: 원래 옷의 색을 바꾸고 짧은 망토와 손종을 더한다"""
    s = Person('a', 1.52); s.P_['body'] = [p for p in s.P_['body']]; s.hairtex = strands('#a8642a', '#e0a04e', '#ffe0a0'); im = np.asarray(s.P_['tops'][0]['im'], float) / 255; l = im[..., :3] @ [.3, .59, .11]; blue = (im[..., 2] > im[..., 0] + .05); dk = l < .30; o = im.copy(); o[..., :3] = rgb('#c9b48e') * (l / .93)[..., None] ** 1.2; o[dk, :3] = rgb('#3a2a24') * (l[dk] / .12)[:, None].clip(.5, 2); o[blue, :3] = rgb('#b3282e') * (l[blue] / .33)[:, None].clip(.6, 1.7); s.edit['tops'] = Image.fromarray((o.clip(0, 1) * 255).astype(np.uint8), 'RGBA'); im = np.asarray(s.P_['bottoms'][0]['im'], float) / 255; l = im[..., :3] @ [.3, .59, .11]; o = im.copy(); o[..., :3] = rgb('#5a3a2a') * (l / .20)[..., None].clip(.5, 1.9); s.edit['bottoms'] = Image.fromarray((o.clip(0, 1) * 255).astype(np.uint8), 'RGBA')
    p = s.P_['body']; own = [q for q in p]; s.neckkeep = True; s.skin(f'{out}/mirel.webp', iris=['#1c2a10', '#4a7a24', '#a4d25a', '#f2ffd0'], brow=['#8a5020', '#c8842f'], face=hairline('#a8642a'), size=1536, whole=True); n = s.J('neck'); g = GOLD; mat = M('#8c2430', .9, 0, 'plain', tile=2); nt, nh = 9, 40; v, uv, W = [], [], []
    for i in range(nt):
        t = i / (nt - 1)
        for j in range(nh + 1): a = 2 * pi * j / nh; r = .070 + .185 * t ** .8 + .006 * sin(a * 9) * t; v.append((sin(a) * r * 1.12, n[1] + .010 - .300 * t ** 1.25 - .02 * t * cos(a * 9), n[2] + cos(a) * r * .92 - .004)); uv.append((a * .2, t * .3)); w = np.zeros(NB); sd = abs(sin(a)) * t; w[B['chest']] = 1 - .55 * sd; w[B['armL' if sin(a) > 0 else 'armR']] = .55 * sd; W.append(w)
    v = np.array(v); F = grid(nt, nh + 1); F = F if np.cross(v[F[200][1]] - v[F[200][0]], v[F[200][2]] - v[F[200][0]]) @ (v[F[200][0]] - n) > 0 else F[:, ::-1]; k = len(v); s.put(np.vstack([v, v * V(.97, 1, .97) + V(0, -.004, 0)]), np.vstack([F, F[:, ::-1] + k]), mat, np.vstack([uv, uv]), w=np.vstack([W, W])); tv, f, u = tube(v[-(nh + 1):], .006, 6, False); s.put(tv, f, g, u, w=np.array([W[-(nh + 1)] for _ in tv]) * 0 + np.repeat(np.array(W[-(nh + 1):]), 7, 0))
    v, f, uv = ball(.020, (0, n[1] - .035, n[2] + .080), 12); s.put(v, f, g, uv, 'chest'); m = cast.Mesh(); v, f, uv = lathe([(.052, 0), (.050, .006), (.040, .028), (.032, .060), (.020, .078), (.001, .082)], 20); m.add(v, f, g, uv, crease=50); v, f, uv = tube([(0, .078, 0), (0, .150, 0)], .009, 8); m.add(v, f, LEA, uv); cast.hold(s, m, 'wpnR', 1.0, frame(V(0, 0, 1), V(0, 1, 0))); s.meta = dict(lining=[.45, .2, .14]); s.save(f'{out}/mirel.json')


def nea(out):
    """떠돌이 대장장이 네아: 걷어 올린 셔츠, 가죽 앞치마, 이마의 보안경, 손망치"""
    s = Person('a', 1.66, hair='b'); s.hairtex = strands('#3a2a5a', '#7a62b0', '#c8b4f0'); im = np.asarray(s.P_['tops'][0]['im'], float) / 255; l = im[..., :3] @ [.3, .59, .11]; blue = (im[..., 2] > im[..., 0] + .05); dk = l < .30; o = im.copy(); o[..., :3] = rgb('#a89878') * (l / .93)[..., None] ** 1.2; o[dk, :3] = rgb('#2a2024') * (l[dk] / .12)[:, None].clip(.5, 2); o[blue, :3] = rgb('#3a6a7a') * (l[blue] / .33)[:, None].clip(.6, 1.7); s.edit['tops'] = Image.fromarray((o.clip(0, 1) * 255).astype(np.uint8), 'RGBA'); im = np.asarray(s.P_['bottoms'][0]['im'], float) / 255; l = im[..., :3] @ [.3, .59, .11]; o = im.copy(); o[..., :3] = rgb('#3a3440') * (l / .20)[..., None].clip(.5, 1.9); s.edit['bottoms'] = Image.fromarray((o.clip(0, 1) * 255).astype(np.uint8), 'RGBA')
    s.neckkeep = True; s.skin(f'{out}/nea.webp', iris=['#2a1a08', '#a06a14', '#f0c04a', '#fff6c8'], brow=['#3a2a5a', '#6a529a'], face=hairline('#3a2a5a'), size=1536, whole=True); bv = np.concatenate([q['v'] for q in s.P_['tops'] + s.P_['bottoms']]); H_, C_, Sp = s.J('hips'), s.J('chest'), s.J('spine'); ap = M('#6a3c22', .7, 0, 'leather', tile=2.2); ed = M('#3a2014', .7, 0, 'leather', tile=2.2)
    ys = np.linspace(C_[1] + .13, H_[1] - .36, 15); nx = 15; v, uv, W = [], [], []
    for y in ys:
        t = (ys[0] - y) / (ys[0] - ys[-1]); hw = np.interp(t, [0, .28, .42, 1], [.085, .125, .175, .20]); sl = bv[np.abs(bv[:, 1] - y) < .03]
        for j in range(nx): x = hw * (-1 + 2 * j / (nx - 1)); near = sl[np.abs(sl[:, 0] - x) < .035] if len(sl) else sl; z = (near[:, 2].max() if len(near) else H_[2] + .10) + .012 + .02 * t; v.append((x, y, z)); uv.append((x * 2, y * 2)); w = np.zeros(NB); a = np.clip((y - H_[1]) / (C_[1] - H_[1] + .05), 0, 1); w[B['chest']] = a * a; w[B['spine']] = 2 * a * (1 - a); w[B['hips']] = (1 - a) ** 2 if y > H_[1] - .05 else 0; k = 0 if y > H_[1] - .05 else 1; w[B['skF']] = k; W.append(w / w.sum())
    v, W = np.array(v), np.array(W)
    for i in range(1, 14): q = v.reshape(15, nx, 3); q[i, :, 2] = q[i, :, 2] * .5 + (q[i - 1, :, 2] + q[i + 1, :, 2]) * .25
    q = v.reshape(15, nx, 3); q[:, 1:-1, 2] = q[:, 1:-1, 2] * .4 + (q[:, :-2, 2] + q[:, 2:, 2]) * .3; F = grid(15, nx); F = F if np.cross(v[F[50][1]] - v[F[50][0]], v[F[50][2]] - v[F[50][0]])[2] > 0 else F[:, ::-1]; s.put(np.vstack([v, v - V(0, 0, .006)]), np.vstack([F, F[:, ::-1] + len(v)]), ap, np.vstack([uv, uv]), w=np.vstack([W, W]))
    for e in (0, nx - 1): p_ = v[e::nx]; tv, f, u = tube(p_, .006, 6, False); s.put(tv, f, ed, u, w=np.repeat(W[e::nx], 7, 0))
    for e in (-1, 1): tv, f, u = tube([v[0 if e < 0 else nx - 1], s.J('neck') + V(e * .075, -.02, .035), s.J('neck') + V(e * .05, .015, -.05)], .008, 6); s.put(tv, f, ed, u, 'chest')
    hd = s.J('head'); hv = np.concatenate([q['v'][np.unique(q['f'])] for q in s.P_['hair']]); y0 = hd[1] + .155
    for e in (-1, 1): c = V(e * .042, y0, 0); z = hv[(np.abs(hv[:, 0] - c[0]) < .03) & (np.abs(hv[:, 1] - y0) < .03)][:, 2].max(); tv, f, u = lathe([(.036, 0), (.038, .022), (.030, .026), (.028, .014), (.001, .012)], 16); s.put(move(tv, rx(78), (c[0], y0, z - .006)), f, GOLD, u, 'head'); tv, f, u = ball((.026, .026, .006), (c[0], y0 + .003, z + .010), 12); s.put(tv, f, M('#6ae0ff', .15, 0, glow=.25), u, 'head')
    m = cast.Mesh(); v, f, uv = tube([(0, -.10, 0), (0, .24, 0)], .012, 8); m.add(v, f, M('#6a4630', .7, 0, 'planks', tile=2), uv); v, f = box((.05, .055, .13), (0, .26, 0), .006); m.add(v, f, M('#6a6e7a', .35, 1, 'metal', tile=3), None, crease=30); cast.hold(s, m, 'wpnR', 1.0, frame(V(1, 0, 0), V(0, 1, 0))); s.meta = dict(lining=[.3, .16, .1]); s.save(f'{out}/nea.json')


CAST = dict(hero=hero, young=young, lad=lad, captain=captain, king=king, roen=roen, ian=ian, ianface=lambda o: ian(o, True), valok=valok, mirel=mirel, nea=nea)
if __name__ == '__main__': [CAST[n](sys.argv[1]) for n in sys.argv[2:] or CAST]
