# 군용 운반 상자: 나무 궤짝 위에 놓인 두꺼운 합성수지 상자. 골 진 벽과 뚜껑, 파묻힌 걸쇠, 스프링 손잡이, 달걀판 스펀지와 시계 자리
# 원점은 땅 가운데, 앞(걸쇠)이 +z. 뚜껑의 경첩은 뒤. 그리고 문에 붙이는 틀(겉모양뿐)
from ck import *
TINY[0] = .008
SH = mat('#3f4532', .62, .02, RUB); SI = mat('#343929', .70, .02, RUB); AL = mat('#7f8484', .42, .85, METAL); ST = mat('#8d9090', .34, .9, METAL); SD = mat('#54585a', .5, .8, METAL); BK = mat('#141516', .8, 0, RUB); FM = mat('#3a3938', .97, 0, FOAM); FD = mat('#292827', .95, 0, FOAM); YL = mat('#b7ab6a', .7, 0, PAINT); WX = mat('#8a6f4a', .86, 0, WOOD); WY = mat('#836843', .86, .03, WOOD); WZ = mat('#7c623f', .86, .06, WOOD); NL = mat('#5b5147', .6, .6, METAL); LB = mat('#c4bfa8', .6, 0, PAINT); INK = mat('#1b1c1a', .7, 0, RUB); OD = mat('#4d5338', .9, 0, CLOTH)
W, D = .31, .21; Y0 = .445; YR = .600; TOP = .610; HY, HZ = .606, -.222 # 반폭, 반깊이, 바닥, 아래짝의 입, 스펀지 윗면, 경첩
def rr(w, d, r, n=9, side=26, fr=16): # 둥근 네모 둘레(반시계, 위에서 볼 때 x→z). 점마다 (x, z, nx, nz)
    o = []; r = min(r, w, d)
    def ln(a, b, k): return [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    c = [((w - r, d - r), 0), ((-w + r, d - r), 90), ((-w + r, -d + r), 180), ((w - r, -d + r), 270)]; k = (side, fr) # 앞변(z=+d) 은 x 방향
    for j, ((cx, cz), a0) in enumerate(c):
        for i in range(n): a = math.radians(a0 + 90 * i / n); o.append((cx + r * math.cos(a), cz + r * math.sin(a), math.cos(a), math.sin(a)))
        a = math.radians(a0 + 90); p = (cx + r * math.cos(a), cz + r * math.sin(a)); q = {0: (-w + r, d), 1: (-w, -d + r), 2: (w - r, -d), 3: (w, d - r)}[j]; o += [(*t, math.cos(a), math.sin(a)) for t in ln(p, q, k[j % 2])]
    return np.array(o)
def rib(p, w, d, n=5, m=3): # 벽의 세로 골: 앞뒤 벽에 n, 옆벽에 m 줄. 0~1
    x, z, nx, nz = p.T; f = lambda u, span, k: (lambda q: np.clip((np.cos((q - .5) * TAU) + .30) / .75, 0, 1))((u / span * .5 + .5) * k) * (np.abs(u) < span * .97); a = f(x, w - .055, n) * (np.abs(nz) > .99); b = f(z, d - .050, m) * (np.abs(nx) > .99); s = a + b; return s * s * (3 - 2 * s)
def shell(S, m, deg=50, close=(0, 0), ribs=0, n=9, side=40, fr=26): # S: (y, 들여 밀기, 골의 깊이). 벽을 층층이 쌓는다
    V, T = [], []; k = 0
    for y, ins, dep in S:
        p = rr(W - ins, D - ins, max(.036 - ins * .8, .006), n, side, fr); k = len(p); off = rib(p, W - ins, D - ins) * dep; V += [(a + nx * o, y, b + nz * o) for (a, b, nx, nz), o in zip(p, off)]
    for i in range(len(S) - 1):
        for j in range(k): a, b, c, e = i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j; T += [(a, b, c), (a, c, e)]
    for e, on in enumerate(close):
        if on: s = 0 if e == 0 else (len(S) - 1) * k; c = len(V); V.append((0, S[0 if e == 0 else -1][0], 0)); T += [(c, s + (j + 1) % k, s + j) if e == 0 else (c, s + j, s + (j + 1) % k) for j in range(k)]
    T = [(a, c, b) for a, b, c in T]; return piece(V, T, m, deg) # 둘레가 x→z 로 도니 뒤집어 밖을 보게 한다
def egg(w, d, y, m, nx, nz, h, sub=5, cut=None, up=1, pit=.0365): # 달걀판 스펀지. 봉우리는 둥글고 골은 둥글게 파였다
    NX, NZ = nx * sub, nz * sub; X = np.linspace(-w, w, NX + 1); Z = np.linspace(-d, d, NZ + 1); gx, gz = np.meshgrid(X, Z, indexing='ij'); kx, kz = nx * math.pi / (2 * w), nz * math.pi / (2 * d); s = np.sin((gx + w) * kx) * np.sin((gz + d) * kz); g = .5 + .5 * np.sign(s) * np.abs(s) ** .82; e = np.clip(np.minimum(w - np.abs(gx), d - np.abs(gz)) / .010, 0, 1); H = y + up * (h * g * e - (1 - e) ** 2 * .012); V = np.stack((gx, H, gz), 2).reshape(-1, 3); T = []
    for i in range(NX):
        for j in range(NZ):
            c = ((X[i] + X[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2)
            if cut and abs(c[0]) < cut[0] and abs(c[1]) < cut[1]: continue
            a, b, p, q = i * (NZ + 1) + j, (i + 1) * (NZ + 1) + j, (i + 1) * (NZ + 1) + j + 1, i * (NZ + 1) + j + 1; T += [(a, q, p), (a, p, b)] if (i + j) % 2 else [(a, q, b), (q, p, b)]
    T = np.array(T); T = T if up > 0 else T[:, ::-1]; return piece(V, T, m, 80)
def latch(c, x, z, d): # 벽에 파묻힌 걸쇠: 접시, 못, 나비 모양 돌림쇠, 위짝에 거는 갈고리
    f = lambda q: xf(flat(q), np.array(((d[2], 0, d[0], x), (0, 1, 0, 0), (-d[0], 0, d[2], z), (0, 0, 0, 1.)))); y = .553; P = [prism(rnd([(-.030, y - .038), (.030, y - .038), (.030, y + .036), (-.030, y + .036)], .007), .0030, ST, .001, [rnd([(-.021, y - .029), (.021, y - .029), (.021, y + .030), (-.021, y + .030)], .005)], 'z', (0, 0, .0015)), quad(.044, .062, (0, y, -.0025), SD, 1), *[rivet((a * .0258, y + b, .003), (0, 0, 1), ST, .0032, .5, 8) for a in (-1, 1) for b in (-.031, .029)]]
    P += [box(.018, .046, .005, (0, y + .004, .0035), SD, .001), cyl(.0085, .012, (0, y - .012, .006), ST, 'z', 18), xf(prism(rnd([(-.0165, -.0060), (.0165, -.0060), (.0185, .0010), (.0140, .0070), (-.0140, .0070), (-.0185, .0010)], .0025, 3), .0035, ST, .0010, ax='z'), np.array(Matrix.Translation((0, y - .012, .0125)) @ Matrix.Rotation(.14, 4, 'Z'))), box(.024, .0075, .009, (0, YR + .0075, .0045), ST, .002), box(.013, .020, .0035, (0, YR - .004, .0055), ST, .001)]; c.put('body', *f(P))
    K = [prism(rnd([(-.024, YR + .0135), (.024, YR + .0135), (.024, YR + .037), (-.024, YR + .037)], .005), .0028, ST, .001, ax='z', at=(0, 0, .0014)), box(.028, .0055, .0075, (0, YR + .0145, .0040), ST, .0015), *[rivet((a * .017, YR + .029, .0028), (0, 0, 1), ST, .0032, .5, 8) for a in (-1, 1)]]; c.put('lid', mv(f(K), 0, -HY, -HZ))
def handle(c, x, z, d, w=.062): # 접시에 누운 스프링 손잡이, 고무 감음
    f = lambda q: xf(flat(q), np.array(((d[2], 0, d[0], x), (0, 1, 0, 0), (-d[0], 0, d[2], z), (0, 0, 0, 1.)))); y = .520; P = [prism(rnd([(-w - .014, y - .034), (w + .014, y - .034), (w + .014, y + .030), (-w - .014, y + .030)], .010), .0030, ST, .001, [rnd([(-w, y - .024), (w, y - .024), (w, y + .020), (-w, y + .020)], .008)], 'z', (0, 0, .0015)), quad(w * 2, .046, (0, y - .002, -.0045), SD, 1), *[rivet((a * (w + .007), y + b, .003), (0, 0, 1), ST, .0034, .5, 8) for a in (-1, 1) for b in (-.024, 0, .020)]]
    r = .0040; g = [(-w + .006, y + .018, .006), (-w + .006, y + .004, .012), (-w + .010, y - .016, .0145), (-w + .024, y - .026, .0155), (w - .024, y - .026, .0155), (w - .010, y - .016, .0145), (w - .006, y + .004, .012), (w - .006, y + .018, .006)]; P += [tube(g, r, ST, 9, spline=26), cyl(.0050, w * 2 - .004, (0, y + .018, .006), ST, 'x', 12), lathe([(r, -.034), (.0085, -.033)] + [(.0085 + (.0010 if k % 2 else 0), -.030 + k * .0046) for k in range(14)] + [(.0085, .033), (r, .034)], BK, 14, 'x', (0, y - .026, .0155), 60)]; c.put('body', *f(P))
def body(c):
    r = [(.4475, .012, 0), (.4450, .016, 0)]; S = [(.4455, .020, 0), (.4475, .010, 0), (.4520, .0045, 0), (.4600, .0020, 0), (.4680, .0015, .0015), (.4760, .0012, .0060), (.5680, .0005, .0060), (.5760, 0, .0015), (.5830, 0, 0), (.5850, 0, 0), (.5860, -.0040, 0), (.5890, -.0052, 0), (.5960, -.0052, 0), (.5985, -.0040, 0), (YR - .0010, -.0015, 0), (YR, .0005, 0), (YR, .0045, 0)]
    c.put('body', shell(S, SH, 48, (1, 0))); c.put('body', shell([(YR, .0045, 0), (YR + .0035, .0050, 0), (YR + .0035, .0075, 0), (YR - .0005, .0080, 0), (YR - .0010, .0095, 0)], AL, 30)) # 알루미늄 물림 턱
    c.put('body', shell([(YR - .0010, .0095, 0), (YR - .0020, .0110, 0), (.5900, .0120, 0), (.5700, .0130, 0)], SI, 50, side=26, fr=18)) # 안벽
    # 달걀판 스펀지와, 가운데 끼운 매끈한 덩이
    h = .017; bx, bz = .0880, .0780; w, d = W - .0125, D - .0125; nx, nz = 17, 11; ex, ez = w * 2 / nx, d * 2 / nz; kx, kz = 5 * ex / 2, 5 * ez / 2; c.put('body', fine(egg(w, d, TOP - h + .001, FM, nx, nz, h, 5, (kx, kz)), .5)); bx, bz = kx + .0010, kz + .0010
    # 덩이: 시계 몸통 모양의 얕은 자리(깊이 12mm)와 그 가운데 띠가 들어가는 깊은 자리
    o = np.array(rnd([(-bx, -bz), (bx, -bz), (bx, bz), (-bx, bz)], .002, 2)); q = lambda P_: np.array(P_)
    out = rnd([(-.0290, -.0335), (-.0225, -.0390), (.0225, -.0390), (.0290, -.0335), (.0290, -.0205), (.0355, -.0205), (.0355, .0205), (.0290, .0205), (.0290, .0335), (.0225, .0390), (-.0225, .0390), (-.0290, .0335), (-.0290, .0240), (-.0335, .0200), (-.0335, -.0130), (-.0290, -.0170)], .0035, 3); out = [(-a, -b) for a, b in out] # 꼭지가 오른쪽(+x), 12시가 뒤(-z). 앞에 선 사람이 바로 본다
    dp = rnd([(-.0195, -.0560), (.0195, -.0560), (.0195, .0560), (-.0195, .0560)], .008, 4); f1, f2 = .0125, .0560
    P = []; tp = TOP + .0004
    def flatq(L, y, m): v = np.array([p for s in L for p in s]); t = np.array(tess([list(s) for s in L])); return piece(np.stack((v[:, 0], np.full(len(v), y), v[:, 1]), 1), t[:, ::-1], m, n=[(0, 1, 0)] * len(v))
    def wall(L, y0, y1, m, inn=1, b=.0012): # 잘린 벽: 위 모서리는 살짝 말렸다
        v = np.array(L); n = len(v); ar = np.sum(v[:, 0] * np.roll(v[:, 1], -1) - np.roll(v[:, 0], -1) * v[:, 1]); v = v if ar > 0 else v[::-1]; a = inset(v, -b) if inn else v; V = [*[(x, y1, z) for x, z in a], *[(x, y1 - b * .8, z) for x, z in v], *[(x, y0, z) for x, z in v]]; T = []
        for r_ in range(2):
            for i in range(n): p0, p1, p2, p3 = r_ * n + i, r_ * n + (i + 1) % n, (r_ + 1) * n + (i + 1) % n, (r_ + 1) * n + i; T += [(p0, p2, p1), (p0, p3, p2)] if inn else [(p0, p1, p2), (p0, p2, p3)]
        return piece(V, T, m, 50)
    ccw = lambda L: L if sum(L[i][0] * L[(i + 1) % len(L)][1] - L[(i + 1) % len(L)][0] * L[i][1] for i in range(len(L))) > 0 else L[::-1]; out, dp = ccw(out), ccw(dp)
    o2, d2 = [tuple(p) for p in inset(np.array(out), -.0012)], [tuple(p) for p in inset(np.array(dp), -.0012)]
    # 띠 자리는 몸통 자리 밖까지 나온다: 두 모양을 합친 윗면 구멍은 블렌더가 아니라 겹친 판으로 낸다 → 윗면은 합집합, 얕은 바닥은 차집합
    from mathutils import geometry as _g
    un = union(out, dp); c.put('body', fine(flatq([ccw([tuple(p) for p in o]), un[::-1]], tp, FD), .02), wall([tuple(p) for p in o], TOP - .030, tp, FD, 0), wall(un, tp - f1, tp, FD, 1), wall(dp, tp - f2, tp - f1, FD, 1, .0006))
    lo = diff(out, dp); c.put('body', *[flatq([L], tp - f1 + .00002, FD) for L in lo], flatq([dp], tp - f2, FD))
    # 띠가 감기는 베개
    c.put('body', prism(rnd([(-.0265, -.0525), (.0265, -.0525), (.0265, -.0240), (.0200, -.0125), (-.0200, -.0125), (-.0265, -.0240)], .010, 4), .036, FD, .003, ax='x', at=(0, tp, 0)))
    for x in (-.175, .175): latch(c, x, D + .0062, (0, 0, 1))
    for e in (-1, 1): latch(c, e * (W + .0062), .085, (e, 0, 0)); 
    handle(c, 0, D + .0062, (0, 0, 1)); [handle(c, e * (W + .0062), -.045, (e, 0, 0), .050) for e in (-1, 1)]
    # 뒤 경첩의 아래짝, 압력 마개, 스텐실
    for x in (-.17, .17): c.put('body', prism(rnd([(x - .032, .560), (x + .032, .560), (x + .032, HY - .004), (x - .032, HY - .004)], .004), .003, ST, .001, ax='z', at=(0, 0, -D - .0072)), *[cyl(.0058, .0125, (x + (k - 2) * .0135, HY, HZ), ST, 'x', 12, b=.0004) for k in (0, 2, 4)], *[rivet((x + a * .020, y, -D - .0087), (0, 0, -1), ST, .0034, .5, 8) for a in (-1, 0, 1) for y in (.572,)])
    c.put('body', lathe([(0, .0080), (.0085, .0080), (.0100, .0065), (.0100, .0030), (.0145, .0028), (.0150, .0018), (.0150, 0)], SD, 22, 'z', (.255, .520, D + .0062), 35), box(.0120, .0018, .0010, (.255, .520, D + .0145), BK, 0))
def union(a, b): return clip(a, b, 'UNION')[0]
def diff(a, b): return clip(a, b, 'DIFFERENCE')
def clip(a, b, op): # 두 다각형의 합·차: 얇은 판으로 세워 블렌더로 더하고 뺀 뒤 윗면 둘레를 읽는다
    def ob(P): p = weld(prism(P, .02 if P is a else .04, SH, 0)); me = bpy.data.meshes.new('c'); me.from_pydata([tuple(v) for v in p[0]], [], [tuple(map(int, f)) for f in p[1]]); me.update(); o = bpy.data.objects.new('c', me); bpy.context.collection.objects.link(o); return o
    A, B = ob(a), ob(b)
    if op == 'UNION': B.scale = (1, 1, .5); bpy.context.view_layer.update()
    m = A.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = B; m.solver = 'EXACT'; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(A.evaluated_get(bpy.context.evaluated_depsgraph_get())); E = {}
    for p in me.polygons:
        if p.normal.z > .9:
            v = list(p.vertices)
            for i in range(len(v)): e = (v[i], v[(i + 1) % len(v)]); E.pop((e[1], e[0]), None) or E.__setitem__(e, 1)
    nx = {}; [nx.setdefault(x, []).append(y) for x, y in E]; out = []
    while nx:
        s = next(iter(nx)); L = [s]; q = nx[s].pop(); nx.pop(s) if not nx[s] else 0
        while q != s: L.append(q); r = nx[q].pop(); nx.pop(q) if not nx[q] else 0; q = r
        P = [me.vertices[i].co for i in L]; P = [(v.x, v.y) for v in P]; K = [P[i] for i in range(len(P)) if math.dist(P[i], P[i - 1]) > 2e-5]; out.append(K)
    bpy.data.objects.remove(A); bpy.data.objects.remove(B); return sorted(out, key=len, reverse=True)
def lid(c): # 뚜껑. 마디 원점이 경첩 축
    S = [(YR + .0042, .0045, 0), (YR + .0042, .0005, 0), (YR + .0052, -.0015, 0), (.6068, -.0040, 0), (.6090, -.0052, 0), (.6150, -.0052, 0), (.6175, -.0040, 0), (.6185, 0, 0), (.6210, 0, 0), (.6270, 0, .0015), (.6340, .0004, .0055), (.6600, .0012, .0055), (.6660, .0030, .0040), (.6715, .0075, .0020), (.6748, .0140, .0004), (.6760, .0230, 0)]
    P = [shell(S, SH, 48, (0, 1)), shell([(YR + .0042, .0110, 0), (YR + .0042, .0080, 0), (YR + .0036, .0078, 0), (YR + .0036, .0050, 0), (YR + .0042, .0045, 0)][::1], BK, 40), shell([(.6600, .0165, 0), (.6300, .0130, 0), (YR + .0060, .0115, 0), (YR + .0042, .0110, 0)], SI, 50, side=26, fr=18)]
    # 윗면의 굵은 골 다섯: 앞뒤로 길게, 둥근 어깨
    for i in range(5): x = -.208 + i * .104; P.append(rib_top(x, .026, .108, .6758, .0085, -.048))
    P += [egg(W - .0140, D - .0140, .6430, FM, 15, 10, .030, 5, up=-1)]
    for x in (-.17, .17): P += [prism(rnd([(x - .032, HY + .005), (x + .032, HY + .005), (x + .032, HY + .040), (x - .032, HY + .040)], .004), .003, ST, .001, ax='z', at=(0, 0, -D - .0072)), *[cyl(.0058, .0125, (x + (k - 2) * .0135, HY, HZ), ST, 'x', 12, b=.0004) for k in (1, 3)], *[rivet((x + a * .020, HY + .029, -D - .0087), (0, 0, -1), ST, .0034, .5, 8) for a in (-1, 0, 1)]]
    top = lambda q, x, z, y=.6766: xf(flat(q), np.array(((1, 0, 0, x), (0, 0, 1, y), (0, -1, 0, z), (0, 0, 0, 1.)))) # 앞에서 바로 읽히게 눕힌다
    P += top([text('밀봉 07', .0240, YL, (0, 0, 0), lift=.0002)], .150, .122) + top([plate2(.112, .058), text('여는 즉시 기록할 것', .0072, INK, (0, .0170, 0), lift=.0009), box(.098, .0007, .0002, (0, .0085, .0009), INK, 0), text('내용물 1점', .0052, INK, (-.034, -.0010, 0), lift=.0009), *[box(.034 - .008 * (i % 2), .0007, .0002, (.026 - .004 * (i % 2), .001 - i * .0062, .0009), INK, 0) for i in range(4)], *[box(.0009 + .0009 * (int(k * 7.3) % 3), .0100, .0002, (-.050 + k * .0031, -.0165, .0009), INK, 0) for k in range(12)]], -.165, .122)
    c.put('lid', *mv(flat(P), 0, -HY, -HZ))
def plate2(w, h): return prism(rnd([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], .003, 3), .0008, LB, .0002, ax='z', at=(0, 0, .0004))
def rib_top(x, w, d, y, h, z0=0): # 둥근 어깨의 긴 골 하나
    nu, nv = 10, 22; V, T = [], []; prof = lambda t: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, t)))
    U = np.linspace(-1, 1, nu + 1); Z = np.concatenate((np.linspace(-1, -.84, 7), np.linspace(-.6, .6, nv - 13), np.linspace(.84, 1, 7)))
    for a in U:
        for b in Z: s = prof((1 - abs(a)) / .52) * prof((1 - abs(b)) / .18); V.append((x + a * w, y - .0006 + h * s, z0 + b * d))
    m = len(Z)
    for i in range(nu):
        for j in range(m - 1): p, q, r, s = i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1; T += [(p, s, r), (p, r, q)]
    return piece(V, T, SH, 70)
def crate(c): # 널로 짠 궤짝: 틈, 못, 모서리 기둥, 줄 손잡이, 스텐실
    rng = np.random.default_rng(12); P = []; H = .442
    def plank(w, h, d, at, m, tilt=0, ax='y', j=.0006): # 닳은 널 하나. 색이 조금씩 다르다
        k = rng.uniform(.78, 1.16); q = box(w, h, d, (0, 0, 0), ((*[min(1, v * k) for v in m[0]],), *m[1:]), .0035); q['v'] = q['v'] + rng.normal(0, j, q['v'].shape); return mv(rot(q, ax, tilt), *at)
    for i in range(6): z = -.300 + i * .120; P.append(plank(1.045, .021, .1125, (rng.uniform(-.004, .004), H - .0105, z), WX, rng.normal(0, .25)))
    for s in (-1, 1):
        for i in range(4): y = .068 + i * .1005; P.append(plank(1.02, .0930, .019, (rng.uniform(-.004, .004), y, s * .347), WX, rng.normal(0, .22), 'z', .0002)); P.append(plank(.019, .0930, .668, (s * .5005, y, 0), WZ, rng.normal(0, .22), 'x'))
        for e in (-1, 1): P.append(plank(.082, .418, .018, (e * .462, .2105, s * .3655), WY)); P.append(plank(.018, .418, .070, (e * .519, .2105, s * .322), WY))
        P.append(plank(.080, .416, .018, (0, .2100, s * .3655), WY))
    for x in (-.40, 0, .40): P.append(plank(.090, .024, .70, (x, .012, 0), WZ))
    nails = lambda pts, n: [rivet((a + rng.normal(0, .003) * (n[0] == 0), b + rng.normal(0, .003) * (n[1] == 0), z + rng.normal(0, .003) * (n[2] == 0)), n, NL, .0036, .25, 7) for a, b, z in pts]
    P += nails([(e * .462, H, z + k * .030) for e in (-1, 1) for z in (-.300 + i * .120 for i in range(6)) for k in (-1, 1)], (0, 1, 0))
    for s in (-1, 1): P += nails([(x + k * .024, .068 + i * .1005, s * .3745) for x in (-.462, 0, .462) for i in range(4) for k in (-1, 1)], (0, 0, s)); P += nails([(s * .528, .068 + i * .1005, e * .322) for i in range(4) for e in (-1, 1)], (s, 0, 0))
    for s in (-1, 1): # 삼줄 손잡이
        q = crv([(s * .512, .330, -.085), (s * .535, .334, -.082), (s * .548, .300, -.062), (s * .550, .278, 0), (s * .548, .300, .062), (s * .535, .334, .082), (s * .512, .330, .085)], 44); T_, U_, W_ = frames(q); R_ = mat('#9a8458', .95, 0, CLOTH)
        for k in range(3): t = np.linspace(0, TAU * 5.5, 44) + k * TAU / 3; P.append(tube(q + .0058 * (np.cos(t)[:, None] * U_ + np.sin(t)[:, None] * W_), .0062, R_, 6))
    F = lambda q, x, y: mv(flat(q), x, y, .3571); P += F([text('정밀 기기', .054, INK, (0, 0, 0), lift=.0003)], -.232, .269) + F([text('충격 금지', .040, INK, (0, 0, 0), lift=.0003)], -.232, .1685) + F([text('07', .058, INK, (0, 0, 0), lift=.0003)], .232, .269)
    c.put('crate', *[fine(p, .30) for p in P])
def charge(c): # 문에 붙이는 틀. 천을 씌운 네모 틀, 누름 끈, 접착 패드, 등이 달린 작은 상자. 겉모양뿐이고 속은 없다. 원점은 틀 가운데, 문이 -z, 보는 쪽이 +z
    w, h = .235, .52; FR = mat('#4c5238', .92, 0, CLOTH); WB = mat('#2a2c25', .92, 0, CLOTH); PL = mat('#33372c', .55, .03, RUB); PDK = mat('#1b1c1b', .7, 0, RUB); P = []; q = rnd([(-w, -h), (w, -h), (w, h), (-w, h)], .055, 7); q = [(x, y, .0165) for x, y in q]; Q = []
    for i in range(len(q)): a, b = np.array(q[i]), np.array(q[(i + 1) % len(q)]); n = max(1, int(np.linalg.norm(b - a) / .030)); Q += [a + (b - a) * k / n for k in range(n)]
    Q = np.array(Q); n = len(Q); s = np.cumsum(np.linalg.norm(Q - np.roll(Q, 1, 0), axis=1)); sec = [(.0230 * abs(math.cos(t)) ** .55 * np.sign(math.cos(t)), .0145 * abs(math.sin(t)) ** .7 * np.sign(math.sin(t))) for t in np.linspace(0, TAU, 18, endpoint=False)]; P.append(sweep(sec, Q, FR, closed=True, up=(0, 0, 1), deg=70, sc=1 + .030 * np.sin(s * 71) + .020 * np.sin(s * 173)))
    # 감아 조인 끈과 버클, 뒤 접착 패드
    for x, y, v in ((0, h, 0), (0, -h, 0), (-w, .30, 1), (w, .30, 1), (-w, -.30, 1), (w, -.30, 1), (-w, 0, 1), (w, 0, 1), (-.15, h, 0), (.15, h, 0), (-.15, -h, 0), (.15, -h, 0)):
        o = sweep([(a * 1.075, b * 1.10) for a, b in sec], [(-.0135, 0, 0), (.0135, 0, 0)], WB, up=(0, 0, 1), deg=60); o = rot(o, 'z', 90 if v else 0); P.append(mv(o, x, y, .0165)); P.append(mv(rot([box(.016, .024, .0035, (0, 0, .0330), PDK, .001), box(.010, .003, .002, (0, 0, .0355), ST, .0005)], 'z', 90 if v else 0), x, y, 0))
    P += [prism(rnd([(-.030, -.022), (.030, -.022), (.030, .022), (-.030, .022)], .006), .0045, mat('#b8b29a', .8, 0, CLOTH), .001, ax='z', at=(x, y, .0022)) for x in (-w, w) for y in (-.42, .42)]
    # 가운데를 가로지르는 띠와 거기 매단 상자
    st = lambda y: sweep([(-.0190, -.0012), (.0190, -.0012), (.0190, .0012), (-.0190, .0012)], crv([(-w, y, .0325), (-w + .06, y - .002, .0215), (0, y - .004, .0165), (w - .06, y - .002, .0215), (w, y, .0325)], 15), WB, up=(0, 0, 1), deg=40); P += [st(.075), st(-.075)]
    P += [prism(rnd([(-.062, -.098), (.062, -.098), (.062, .098), (-.062, .098)], .012, 5), .040, PL, .005, ax='z', at=(0, 0, .040)), prism(rnd([(-.050, -.086), (.050, -.086), (.050, .086), (-.050, .086)], .008), .004, PDK, .0015, ax='z', at=(0, 0, .0612)), *[bolt((x, y, .0600), (0, 0, 1), ST, .0036, .0025) for x in (-.055, .055) for y in (-.090, .090)], *[rod((e * .064, -.062, .045), (e * .064, .062, .045), .0055, PDK, 8) for e in (-1, 1)], cyl(.0055, .018, (.040, .105, .042), PDK, 'y', 12), rod((.040, .110, .042), (.041, .205, .046), .0022, PDK, 6), lathe([(.0098, 0), (.0098, .0022), (.0078, .0036), (.0062, .0036), (.0062, .001)], ST, 18, 'z', (0, .052, .0630), 35), quad(.070, .024, (0, .012, .0633), mat('#0b0f0c', .15, 0, RUB), 1), *[box(.0040, .0130, .0006, (-.026 + i * .0104, .012, .0636), mat('#152018', .3, 0, RUB), 0) for i in range(6)], prism(rnd([(-.036, -.066), (.036, -.066), (.036, -.026), (-.036, -.026)], .004), .0016, YL, .0005, ax='z', at=(0, 0, .0638)), *mv(flat([text('물러설 것', .0120, INK, (0, 0, 0), lift=.0003)]), 0, -.046, .0646)]
    c.put('charge', *[fine(p, .25) for p in P]); c.put('led', ball(.0062, (0, 0, 0), mat('#d0d0d0', .3, 0, RUB), 14, (1, 1, .8))); c.at('led', 0, .052, .0650)
def build():
    c = Craft(); body(c); lid(c); crate(c); c.at('lid', 0, HY, HZ); c.at('seat', 0, TOP + .0004 - .0110, 0); return c
if __name__ == '__main__':
    k = sys.argv[1]; c = build() if k == 'case' else Craft(); 
    if k == 'charge': charge(c)
    t = c.tris(); print(t, sum(t.values()), flush=True)
    if len(sys.argv) > 2:
        R = int(os.environ.get('R', 64))
        if k == 'case': # 뚜껑은 열린 채로 굽는다: 안쪽을 볼 때는 늘 열려 있다
            op = np.array(Matrix.Rotation(-1.85, 4, 'X')); c.P['lid'] = xf(c.P['lid'], op); g = ['body', 'lid', 'crate']; c.light({q: g for q in g}, dict(lid='lid'), rays=R, eps=.0012, L=dict(body=.10, lid=.12, crate=.5)); I = np.linalg.inv(op[:3, :3]); q = c.J['lid']; q['v'] = q['v'] @ I.T; q['n'] = q['n'] @ I.T; tw = q['T'].copy(); q['T'] = np.stack([sum(op[j, i // 2] ** 2 * tw[:, j * 2 + (op[j, i // 2] * (1 if i % 2 == 0 else -1) < 0)] for j in range(3)) for i in range(6)], 1) # 여섯 방향의 트임도 뚜껑의 방향으로 돌린다
            c.lod(dict(body=.22, lid=.22, crate=.35))
        else: c.light(None, rays=R, eps=.001, L=.2)
        c.save(sys.argv[2], extra=dict(top=round(TOP + .0004, 4)))
