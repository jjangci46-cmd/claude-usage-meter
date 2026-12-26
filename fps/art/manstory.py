"""이야기 인물 둘의 차림. manwear 가 부른다.
윤 박사(yoon): 희끗한 머리, 안경, 구겨진 셔츠 위에 얇은 겉옷, 목에 건 출입증, 면바지와 구두, 맨손. 옷은 팔을 늘어뜨린 자세로 따로 풀이한 것(cloth_civ)이라 겨드랑이가 구겨지지 않는다.
등대지기(keeper): 뒤로 넘긴 잿빛 머리와 흉터(흉터는 셰이더), 턱까지 선 옷깃, 긴 검은 겉옷, 왼 손목의 되감기 장치.
머리카락은 MakeHuman 의 짧은 머리(CC0). 출입증에는 실제 기관의 표시가 없다"""
import os, pickle, numpy as np, mh; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from mangear import *; from mancloth import nrm; from PIL import Image


def more(G):
    c = dict(G.w); civ = pickle.load(open(f'{WD}/cloth_civ.pkl', 'rb'))[0]; CLO = civ; c['CV'], c['CK'] = civ['V'], civ['K']; P, W, CV, CK, add, near, blk, SHB, nr, cx, J = (c[k] for k in ('P', 'W', 'CV', 'CK', 'add', 'near', 'blk', 'SHB', 'nr', 'cx', 'J')); q = CV[(CV[:, 1] > .955) & (CV[:, 1] < 1.012) & (np.abs(CV[:, 0]) < .26)]; hb = hull_r(q[:, [0, 2]], off=.0035); CT_ = cKDTree(CV)
    def near(V, k=12, rigid=False): d, i = CT_.query(V, k=k); w = 1 / (d + .01); g = np.einsum('vk,vkb->vb', w, civ['W'][i]); g /= g.sum(1, keepdims=True); return np.tile(g.mean(0), (len(V), 1)) if rigid else g
    RU = .098
    CB = BVHTree.FromPolygons(CV.tolist(), [tuple(map(int, f)) for f in CLO['F'] if (CK[f] == 0).all()]); front = lambda x, y: (lambda h: h[0][2] if h[0] is not None else np.nan)(CB.ray_cast(Vector((x, y, .5)), Vector((0, 0, -1)), .8)); back = lambda x, y: (lambda h: h[0][2] if h[0] is not None else np.nan)(CB.ray_cast(Vector((x, y, -.5)), Vector((0, 0, 1)), .8))
    XX, YY = np.linspace(-.17, .17, 35), np.linspace(1.0, 1.57, 58); FZ = np.array([[front(x, y) for x in XX] for y in YY]); 
    for r in FZ: g = ~np.isnan(r); r[~g] = np.interp(XX[~g], XX[g], r[g]) if g.any() else np.nan
    for r in FZ.T: g = ~np.isnan(r); r[~g] = np.interp(YY[~g], YY[g], r[g])
    from scipy.ndimage import maximum_filter; FZ = np.maximum(gaussian_filter(maximum_filter(FZ, (3, 3)), 1.3), FZ); fz = lambda x, y: float(map_coordinates(FZ, [[(y - YY[0]) / (YY[1] - YY[0])], [(x - XX[0]) / (XX[1] - XX[0])]], order=1, mode='nearest')[0])
    def grid(f, nu, nv): V = np.array([[f(u, v)[0] for u in np.linspace(0, 1, nu)] for v in np.linspace(0, 1, nv)]).reshape(-1, 3); U = np.array([[f(u, v)[1] for u in np.linspace(0, 1, nu)] for v in np.linspace(0, 1, nv)]).reshape(-1, 2); return V, np.array([(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]), U
    ch = lambda V, a=.55: (lambda g: (g.__setitem__((slice(None), B['neck']), 1 - a), g.__setitem__((slice(None), B['chest']), a), g)[2])(np.zeros((len(V), NK)))
    # ── 머리카락
    for part, n, kn in (('yhair', 'hair_short02', .36), ('khair', 'hair_short04', .34)):
        m, V, F, U, uv, rf, w = mh.proxy(n, P); F, U = np.asarray(F), np.asarray(U); im = np.asarray(Image.open(f'{mh.DATA}/textures/{n}.png').convert('RGBA')).astype(float) / 255; lum = im[..., :3].mean(-1); al = im[..., 3]; lm = lum[al > .5].mean()
        def paint(p, lum=lum, al=al, lm=lm, kn=kn):
            u, v = np.clip(p.X / kn + .5, 0, 1), np.clip(p.Y / kn + .5, 0, 1); q = [(1 - v) * (lum.shape[0] - 1), u * (lum.shape[1] - 1)]; L = map_coordinates(gaussian_filter(lum * al, 2) / np.maximum(gaussian_filter(al, 2), .05), q, order=1); p.A *= np.clip((L / lm) ** 1.6, .25, 1.9); p.O[...] = map_coordinates(gaussian_filter(al, 1.5), q, order=1); p.H += 1.6 * (L / lm - 1)
        t = tris(F); ut = np.concatenate([uv[U][:, [0, 1, 2]], uv[U][:, [0, 2, 3]]]); f, u, s = split(t, (ut - .5) * kn); V = V[s]; top = ss(1.66, 1.70, V[:, 1]); d = V - [0, 1.735, .055]; V = V + nz_(d) * .0015; add(part, 'hair', V, f, u, G.pad(part, kn, kn, paint, sc=1.25), 'head', turn=False)
    # ── 안경
    for part in ('glasses',):
        for sg in (1, -1):
            a = np.linspace(0, 2 * pi, 23); X = [[sg * .0315 + .0235 * np.sign(cos(t)) * abs(cos(t)) ** .8, 1.7245 + .0165 * np.sign(sin(t)) * abs(sin(t)) ** .8, .1655 - (abs(sg * .0315 + .0235 * cos(t)) / .055) ** 2 * .013] for t in a]; V, F, uv, _ = tubeuv(X, .00125, 5); add(part, 'metal', V, F, uv, blk, 'head'); V, F, uv, _ = tubeuv([[sg * .0545, 1.729, .1530], [sg * .066, 1.729, .1440], [sg * .0745, 1.727, .100], [sg * .0790, 1.724, .040], [sg * .0785, 1.712, .026]], .0014, 5); add(part, 'metal', V, F, uv, blk, 'head')
        V, F, uv, _ = tubeuv([[-.0095, 1.7285, .1662], [-.004, 1.7325, .1690], [.004, 1.7325, .1690], [.0095, 1.7285, .1662]], .0013, 5); add(part, 'metal', V, F, uv, blk, 'head')
    # ── 셔츠 앞판과 접은 깃
    xi = lambda y: np.interp(y, [.99, 1.15, 1.28, 1.40, 1.50, 1.56], [.016, .018, .024, .040, .060, .074])
    def dick(u, v): y = 1.002 + v * .545; x = (2 * u - 1) * (xi(y) + .022); return [x, y, fz(x, y) + .0030 - .004 * abs(2 * u - 1) ** 6], (x, (v - .5) * .545)
    V, F, uv = grid(dick, 12, 20)
    def p_dick(p):
        p.cloth(1.1, 1.6); m = p.box(-.0155, .0155, -.3, .3); p.H += .9 * m; p.A *= 1 - .35 * np.exp(-((np.abs(p.X) - .0155) / .0011) ** 2); [p.stitch([(x, -.3), (x, .3)], .8, .92) for x in (-.0125, .0125)]
        for y in np.arange(-.22, .26, .082): p.dome(0, y, .0052, 1.1, 0.); p.A *= 1 + .35 * p.box(-.0045, .0045, y - .0045, y + .0045, .0045); [p.A.__imul__(1 - .5 * p.box(sx - .0006, sx + .0006, y - .0006 + sy, y + .0006 + sy)) for sx in (-.0014, .0014) for sy in (-.0014, .0014)]
        for x0, y0, an, L in ((-.05, .02, .5, .05), (.05, -.06, -.6, .06), (-.03, -.16, .3, .05), (.045, .12, .8, .04), (-.055, .16, -.5, .05)): u_ = (p.X - x0) * cos(an) + (p.Y - y0) * sin(an); v_ = -(p.X - x0) * sin(an) + (p.Y - y0) * cos(an); p.H += 1.8 * np.exp(-(v_ / .0045) ** 2 - (u_ / L) ** 2)
    add('ydick', 'patch', V, F, uv, G.pad('ydick', .212, .56, p_dick, sc=1.4), near(V, 12)); prof = [(1.553, .008), (1.580, .0065), (1.606, .0066), (1.609, .0088), (1.600, .0112), (1.572, .0126), (1.560, .0126)]; cu = np.cumsum([0] + [np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(prof[:-1], prof[1:])]); A_ = np.linspace(11 * D, 349 * D, 37); V = []; uv = []
    for t in A_:
        tp = np.exp(-(min(t, 2 * pi - t) - 11 * D) / .20)
        for i, ((y, o), s) in enumerate(zip(prof, cu)): t_ = (t + pi) % (2 * pi) - pi; r_ = nr(t_, max(y, 1.56)) + o + (.004 if y < 1.56 else 0); y_ = y - .009 * max(0, cos(t)) ** 2 + .008 * max(0, -cos(t)); y_ -= (.030 * tp if i >= 5 else .012 * tp if i == 4 else 0); V.append([sin(t) * r_, y_, cx[2] - .002 + cos(t) * r_ + (.002 * tp if i >= 4 else 0)]); uv.append(((t - pi) * RU, s - cu[-1] / 2))
    n = len(prof); add('ydick', 'patch', np.array(V), np.array([(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(36) for j in range(n - 1)]), np.array(uv), G.pad('ycol', 2 * pi * RU + .02, .125, lambda p: (p.cloth(.6, .7), p.stitch([(-.33, -.044), (.33, -.044)], 1., 1.1)), sc=1.3), ch(np.array(V)))
    V = []; uv = []
    for t in np.linspace(-19 * D, 19 * D, 9):
        for y, o in ((1.528, .0125), (1.545, .0095), (1.562, .0080), (1.580, .0068), (1.594, .0060), (1.603, .0050), (1.604, .0010)): r_ = nr(t, max(y, 1.56)) + o; V.append([sin(t) * r_, y, cx[2] - .002 + cos(t) * r_]); uv.append((t * RU, (y - 1.566) * 1.))
    add('ydick', 'patch', np.array(V), np.array([(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(8) for j in range(6)]), np.array(uv), G.pad('yband', .08, .09, lambda p: (p.cloth(.6, .7), p.H.__iadd__(.9 * (np.abs(p.X - .008) < .0005)), p.dome(0, .006, .0052, 1.1, 0.), p.stitch([(-.05, .032), (.05, .032)], .8))), ch(np.array(V)))
    # ── 얇은 겉옷: 앞자락 둘, 깃, 허리 아래 자락, 주머니 덮개
    def wr(p, k=1.):
        p.cloth(.8 * k, .35); R_ = np.random.RandomState(p.seed % 97)
        for _ in range(14): x0, y0, an, L = R_.uniform(p.X.min(), p.X.max()), R_.uniform(p.Y.min(), p.Y.max()), R_.uniform(-.9, .9), R_.uniform(.03, .09); u_ = (p.X - x0) * cos(an) + (p.Y - y0) * sin(an); v_ = -(p.X - x0) * sin(an) + (p.Y - y0) * cos(an); g = np.exp(-(v_ / .006) ** 2 - (u_ / L) ** 2); p.H += R_.uniform(1.2, 2.8) * g; p.A *= 1 + .05 * g
    YH, _, HW = openx(CV, CK)
    for sg in (1, -1):
        def pan(u, v): y = .995 + v * .555; x0 = xi(y); xo = float(np.interp(y, YH, HW)); x = x0 + (xo - x0) * u; b = float(ss(.28, .66, u)); q = front(sg * x, y); q = fz(sg * x, y) if np.isnan(q) else q; return [sg * x, y, fz(sg * x, y) * (1 - b) + q * b + .0085 * (1 - b) + .0012 * b - .011 * float(ss(.86, 1, u))], (sg * (x - .083), (v - .5) * .555)
        V, F, uv = grid(pan, 13, 32); add('ypan', 'coat', V, F, uv, G.pad(f'ypan{sg}', .16, .57, lambda p: (wr(p), p.stitch([(np.sign(1) * x, y) for x, y in ()] or [(-.2, -.28), (.2, -.28)])), sc=1.6), near(V, 12))
        LV_ = np.array([0, .06, .13, .20, .27, .35, .42, .49, .56, .59, .65, .70, .735, .80, .85, .90, .95, 1.])
        def lap(u, v): v = LV_[int(round(v * (len(LV_) - 1)))]; y = 1.215 + v * .340; w_ = np.interp(v, [0, .35, .70, .735, .80, .90, 1], [.004, .034, .062, .036, .060, .061, .052]); x = xi(y) - .002 + w_ * u; return [sg * x, y, fz(sg * x, y) + .0128 + .0030 * sin(pi * u) + .0008 * u], (sg * (w_ * u - .03), (v - .5) * .340)
        V, F, uv = grid(lap, 5, 18); add('yjack', 'coat', V, F, uv, G.pad(f'ylap{sg}', .075, .35, lambda p: (p.cloth(.6, .7), p.A.__imul__(1.05))), near(V, 12))
    prof = [(1.548, .017), (1.575, .013), (1.600, .013), (1.606, .017), (1.590, .023), (1.558, .030)]; cu = np.cumsum([0] + [np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(prof[:-1], prof[1:])]); A_ = np.linspace(48 * D, 312 * D, 29); V = []; uv = []
    for t in A_:
        for (y, o), s in zip(prof, cu): t_ = (t + pi) % (2 * pi) - pi; r_ = nr(t_, max(y, 1.56)) + o; V.append([sin(t) * r_, y - .010 * max(0, cos(t)), cx[2] - .006 + cos(t) * r_]); uv.append(((t - pi) * RU, s - cu[-1] / 2))
    n = len(prof); add('yjack', 'coat', np.array(V), np.array([(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(28) for j in range(n - 1)]), np.array(uv), G.pad('yjcol', .48, .10, lambda p: (p.cloth(.7, .9), p.stitch([(-.3, -.036), (.3, -.036)]))), ch(np.array(V), .8))
    a0 = np.arctan2(.016, hb(0.) + .01)
    RA, RY = np.linspace(-pi, pi, 73), np.linspace(.98, 1.12, 15); RS = np.array([[(lambda h: .30 - h[3] if h[0] is not None else np.nan)(CB.ray_cast(Vector((sin(a) * .30, y, cos(a) * .30)), Vector((-sin(a), 0, -cos(a))), .3)) for a in RA] for y in RY])
    for r in RS.T: g = ~np.isnan(r); r[~g] = np.interp(RY[~g], RY[g], r[g]) if g.any() else .15
    RS = gaussian_filter(maximum_filter(RS, (5, 5), mode=('nearest', 'wrap')), (1, 1.6), mode=('nearest', 'wrap')); rs = lambda a, y: float(map_coordinates(RS, [[(y - RY[0]) / (RY[1] - RY[0])], [((a + pi) % (2 * pi)) / (RA[1] - RA[0])]], order=1, mode='nearest')[0])
    def skirt(u, v): a = a0 + (2 * pi - 2 * a0) * u; y = np.interp(v, [0, .5, 1], [.868, .990, 1.108]); d = np.clip((1. - y) / .132, 0, 1); w_ = float(ss(1.0, 1.045, y)); r_ = (hb(a) + .0085 + .022 * d + (.005 * sin(9 * a + 1) + .003 * sin(17 * a)) * d) * (1 - w_) + (rs(a, y) + .0060 - .0015 * float(ss(1.06, 1.105, y))) * w_; return [sin(a) * r_, y, cos(a) * r_], ((u - .5) * 1.04, (v - .5) * .240)
    def hang(V):                                                                                   # 앞자락은 그 밑의 바지를 그대로 따라가고(걸을 때 허벅지가 뚫고 나오지 않게), 뒷자락은 골반을 따른다(앉을 때 뒤로 뿔이 서지 않게)
        g = near(V, 24); pi_ = np.nonzero(CK == 1)[0]; d, i = cKDTree(CV[pi_]).query(V, k=6); w = 1 / (d + .006); gp = np.einsum('vk,vkb->vb', w, civ['W'][pi_][i]); gp /= gp.sum(1, keepdims=True); q = (ss(1.04, .97, V[:, 1]) * ss(-.02, .03, V[:, 2]))[:, None]; g = g * (1 - q) + gp * q; k = 1 - .9 * ss(.05, -.05, V[:, 2]); t = [B['thighL'], B['thighR']]; m = g[:, t].sum(1) * (1 - k); g[:, t] *= k[:, None]; g[:, B['hips']] += m; return g
    V, F, uv = grid(skirt, 49, 11); add('yjack', 'coat', V, F, uv, G.pad('yskirt', 1.06, .252, lambda p: (wr(p, 1.), p.stitch([(-.6, -.110), (.6, -.110)]), p.stitch([(-.6, .114), (.6, .114)]), p.stitch([(0, -.12), (0, .12)])), sc=2.2), hang(V))
    V, F, uv, sz = pillow(.130, .052, .005, .006, .002, 6, 2, .002)
    for sg in (1, -1): a = sg * 58 * D; r_ = hb(a) + .020; Q = bend(V, .16) @ frame_z([sin(a), .16, cos(a)]).T + [sin(a) * r_, .955, cos(a) * r_]; add('yjack', 'coat', Q, F, uv, G.pad('yflap', *(np.array(sz) + .004), lambda p: (p.cloth(.6, .8), p.frame(-.061, .061, -.022, .022, .005, col=1.12))), near(Q, 24, True))
    # ── 소맷부리: 겉옷 소매 끝과 그 밑으로 조금 나온 셔츠 소매
    for k, sg in (('L', 1), ('R', -1)):
        e_, h_ = J[B['fore' + k]], J[B['hand' + k]]; ax = nz(h_ - e_); s1 = nz(np.cross(ax, [0, 0, 1])); s2 = np.cross(ax, s1); SL = CV[(CK == 0) & (CV[:, 0] * sg > .3)]; al = (SL - h_) @ ax; sec = lambda s: (lambda q: hull_r(np.stack([(q - h_) @ s1, (q - h_) @ s2], 1)))(SL[np.abs(al - s) < .014]); r0, r1 = sec(-.085), sec(-.058); T_ = np.linspace(-pi, pi, 23)
        for part, kd, prof, pad in (('yjack', 'coat', [(-.097, .0, .0005), (-.090, .1, .0030), (-.074, .6, .0045), (-.055, 1, .0050), (-.030, 1, .0040), (-.004, 1, .0035), (.004, 1, .0030), (.004, 1, .0005), (-.020, 1, -.0010)], 'yslv'), ('ydick', 'patch', [(-.022, 1, -.0010), (.000, 1, -.0020), (.016, 1, -.0030), (.017, 1, -.0050), (.002, 1, -.0060)], 'ycuf')):
            V = np.array([h_ + ax * s + (s1 * sin(t) + s2 * cos(t)) * (min((r0(t) * (1 - w_) + r1(t) * w_), .0475 + .03 * (1 - w_)) * (1 - .10 * w_) + o + .0012 * sin(4 * t + s * 60)) for t in T_ for s, w_, o in prof]); cu = np.cumsum([0] + [np.hypot(b[0] - a[0], b[2] - a[2]) for a, b in zip(prof[:-1], prof[1:])]); n = len(prof); uv = np.array([(t * .042, q - cu[-1] / 2) for t in T_ for q in cu]); add(part, kd, V, np.array([(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(22) for j in range(n - 1)]), uv, G.pad(pad, .275, cu[-1] + .006, (lambda p: (wr(p, .8), p.stitch([(-.2, .012), (.2, .012)]))) if kd == 'coat' else (lambda p: (p.cloth(.6, .7), p.stitch([(-.2, .006), (.2, .006)], .8))), sc=1.2), 'fore' + k)
    # ── 출입증
    X = []; N = []
    for t in np.linspace(0, 1, 27):
        s_ = -1 if t < .5 else 1; q = abs(2 * t - 1); y = np.interp(q, [0, .62, .86, 1], [1.236, 1.50, 1.560, 1.590]); x = s_ * np.interp(q, [0, .10, .62, .86, 1], [.003, .010, .066, .074, .058]); z = fz(x, y) + .017 if y < 1.54 else cx[2] + np.interp(y, [1.54, 1.560, 1.590], [.060, .020, -.040]); X.append([x, y + .012 * (q > .9), z]); N.append(nz([x * 2, .3 if q > .7 else 0, 1. if q < .8 else .2]))
    V, F, uv, sz = strip(X, N, .012, .0012); add('badge', 'web', V, F, uv * [1, .25], G.pad('lany', .022, sz[1] * .25 + .01, lambda p: p.web(-.007, .007, -.6, .6, .6, vert=True)), near(V, 12)); V, F, uv, sz = pillow(.058, .090, .0035, .005, .0012, 2, 2)
    def p_card(p):
        """흰 카드에 증명사진 자리와 글줄 몇 개. 실제 기관의 표시는 없다"""
        p.A *= 1.75; p.R -= .3; m = p.box(-.1, .1, .022, .06); p.T[...] = np.maximum(p.T, .5 * m); q = p.box(-.0125, .0125, -.016, .016, .001); p.A *= 1 - .55 * q; hd = np.hypot(p.X, (p.Y - .004) * .85) < .0052; bd = (np.hypot(p.X * .8, p.Y + .017) < .0085) & (p.Y > -.016); p.A *= 1 + .7 * hd; p.A *= 1 - .7 * (bd & ~hd); [p.A.__imul__(1 - .75 * p.box(-w / 2, w / 2, y - .0009, y + .0009)) for y, w in ((-.022, .030), (-.027, .022), (-.0335, .036), (-.0375, .028))]; p.H -= 1.5 * p.box(-.006, .006, .0385, .0410); p.A *= 1 - .8 * p.box(-.006, .006, .0385, .0410)
    Q = V @ frame_z([.06, -.10, 1]).T + [.003, 1.186, max(fz(0, 1.15), fz(0, 1.22)) + .0165]; add('badge', 'patch', Q, F, uv, G.pad('card', *(np.array(sz) + .004), p_card, sc=.8), near(Q, 20, True))
    # ── 가죽띠(앞만 보인다)
    X = []; N = []
    for a in np.linspace(-.30, .30, 9): r_ = hb(a) + .003; X.append([sin(a) * r_, .990, cos(a) * r_]); N.append([sin(a), 0, cos(a)])
    V, F, uv, sz = strip(X, N, .032, .003, wd=(0, 1, 0)); uv = np.stack([uv[:, 1], uv[:, 0]], 1); add('ybelt', 'boot', V, F, uv, G.pad('ybelt', sz[1] + .01, sz[0] + .004, lambda p: (p.H.__iadd__(.10 * p.nz(1.5)), [p.stitch([(-.8, y), (.8, y)]) for y in (-.0125, .0125)])), near(V, 30)); V, F, uv, sz = pillow(.040, .036, .005, .004, .0015, 2, 2); Q = V + [0, .990, hb(0) + .006]; add('ybelt', 'metal', Q, F, uv, G.pad('ybuck', *(np.array(sz) + .004), lambda p: (p.H.__isub__(3 * p.box(-.013, .013, -.011, .011, .002)), p.A.__imul__(1.6 - 1.2 * p.box(-.013, .013, -.011, .011, .002)))), near(Q, 30, True))
    # ── 구두: 예전 몸이 신던 옥스퍼드화
    for q in G.base['base']:
        f = q['F'][q['K'][q['F'][:, 0]] == KIND['boot']]
        if len(f): G.raw('shoes', q, f)
    # ── 맨손(펴진 손)
    H = c['H']; hp = c['hp']; fi, fk, fd, tk, td = (c[k] for k in ('fi', 'fk', 'fd', 'tk', 'td'))
    def skin(back):
        def f(p):
            sh = lambda q: (q[0], q[1] - .070); p.H += .25 * p.nz(2.2) + .5 * p.nz(9); p.A *= 1 + .06 * p.nz(5) + .05 * p.nz(1.2)
            for a in range(1, 6):
                for j in (1, 2, 3):
                    k0 = np.array([fk[fi(a, j)], fd[fi(a, j)]]); k1 = np.array([tk[fi(a, j)], td[fi(a, j)]]); u = nz(k1 - k0); X, Y = p.X - k0[0], p.Y + .070 - k0[1]; al, ac = X * u[0] + Y * u[1], -X * u[1] + Y * u[0]; m = ss(.0115, .008, np.abs(ac)) * ss(.013, .008, np.abs(al))
                    if back and (j > 1 or a == 1): [p.H.__isub__(.8 * m * np.exp(-((al - o) / .0007) ** 2)) for o in (-.0042, -.0014, .0014, .0042)]; p.A *= 1 - .10 * m
                    if not back: p.H -= 1.1 * m * np.exp(-(al / .0010) ** 2); p.A *= 1 - .12 * m * np.exp(-(al / .0020) ** 2)
                    if back and j == 1 and a > 1: d = np.hypot(X, Y) / .010; p.H += 1.6 * np.exp(-d * d); p.A *= 1 + .06 * np.exp(-d * d)
                    if back and j == 3: L = np.linalg.norm(k1 - k0); q = ((al - L * .72) / .0062) ** 2 + (ac / .0050) ** 2; n_ = ss(1.15, .9, q); p.H += 1.1 * n_; p.A *= 1 + .18 * n_ - .25 * np.exp(-((q - 1.12) / .12) ** 2); p.R -= .25 * n_
            if back: [p.H.__iadd__(.9 * np.exp(-(p.dist([sh((x0, .012)), sh((x1, .075))]) / .0022) ** 2)) for x0, x1 in ((-.012, -.022), (.004, -.002), (.018, .020))]
            else: [(p.H.__isub__(1.2 * p.line([sh(a) for a in L], .0012)), p.A.__imul__(1 - .14 * p.line([sh(a) for a in L], .002))) for L in ([(-.036, .066), (-.010, .076), (.026, .080)], [(-.034, .050), (0, .056), (.034, .066)], [(.034, .064), (.016, .040), (.010, .010)])]
        return f
    pd = [G.pad('hndb', .165, .285, skin(True), sc=1.25), G.pad('hndp', .165, .285, skin(False), sc=1.4)]
    for k in 'LR':
        O, F, W_ = H['O' + k], H['F' + k], H['W' + k]; k_, d_, n_ = hp(k, O); nn = nrm(O, F); nn = nn if ((O - O.mean(0)) * nn).sum() > 0 else -nn; bk = (nn @ H['n' + k])[F].mean(1) < .12; keep = d_[F].min(1) > -.075
        for side, q in ((bk & keep, pd[0]), (~bk & keep, pd[1])):
            f = F[side]; u_ = np.stack([k_, d_ - .070], 1); i, r = np.unique(f, return_inverse=True); v, t, uu = decim_uv(O[i], r.reshape(-1, 4), u_[f], .5); t, uu, sc = split(t, uu); v = v[sc]; j = cKDTree(O).query(v)[1]; vn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); t = t[:, ::-1] if ((vn * nn[j[t[:, 0]]]).sum(1)).mean() < 0 else t; G.add('bare', 'skin', v, t, uu, q, W_[j], turn=False); G.P['bare'][-1]['N'] = nn[j]
    # ══ 등대지기(군복 옷본을 입는다)
    CV, CK = G.w['CV'], G.w['CK']
    A_ = np.linspace(30 * D, 330 * D, 41); prof = [(1.535, .018), (1.565, .016), (1.605, .019), (1.640, .024), (1.655, .028), (1.654, .033), (1.640, .031), (1.590, .027), (1.545, .030)]; cu = np.cumsum([0] + [np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(prof[:-1], prof[1:])]); V = []; uv = []
    for t in A_:
        for (y, o), s in zip(prof, cu): t_ = (t + pi) % (2 * pi) - pi; k = ss(1.56, 1.655, y); r_ = nr(t_, max(min(y, 1.60), 1.56)) + o + .010 * k * max(0, cos(t)); V.append([sin(t) * r_, y + .016 * k * max(0, -cos(t)) - .022 * max(0, cos(t)) * (1 - .3 * k), cx[2] - .004 + cos(t) * r_]); uv.append(((t - pi) * .115, s - cu[-1] / 2))
    n = len(prof); V = np.array(V); add('kcol', 'coat', V, np.array([(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(40) for j in range(n - 1)]), np.array(uv), G.pad('kcol', .64, .28, lambda p: (p.cloth(.9, .9), [p.stitch([(-.4, y), (.4, y)]) for y in (.012, .022, -.030, -.100)], p.velcro(-.31, -.25, -.075, -.045), p.velcro(.25, .31, -.075, -.045)), sc=1.7), ch(V, .75))
    # 되감기 장치: 왼 아래팔 바깥, 소맷부리 바로 위
    e_, h_ = J[B['foreL']], J[B['handL']]; ax = nz(h_ - e_); c0 = h_ - ax * .030; out = -H['nL']; out = nz(out - ax * (out @ ax)); s1 = np.cross(ax, out); SL = CV[(CK == 0) & (CV[:, 0] > .3)]; q = (SL - c0) @ ax; m = np.abs(q) < .020; f_ = hull_r(np.stack([(SL[m] - c0) @ s1, (SL[m] - c0) @ out], 1), off=.002); T_ = np.linspace(-pi, pi, 21); X = [c0 + (s1 * sin(t) + out * cos(t)) * f_(t) for t in T_]; N = [s1 * sin(t) + out * cos(t) for t in T_]; V, F, uv, sz = strip(X, N, .026, .003, wd=ax, nw=2); add('kdev', 'web', V, F, uv, G.pad('kstrap', *(np.array(sz) + .004), lambda p: (p.web(-.013, .013, -.3, .3, 1., vert=True), p.buckle(0, .10, .030, .034))), 'foreL'); R_ = np.stack([-s1, ax, out], 1); c1 = c0 + out * (f_(0) - .002)
    a = np.linspace(0, 2 * pi, 29)[:-1]
    def disc(rings, kind, pad, sc=1.): V = []; uv = []; [(V.append([r * cos(t), r * sin(t), z]), uv.append((r * cos(t) * sc, r * sin(t) * sc))) for r, z in rings for t in a]; n = len(a); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)]; add('kdev', kind, np.array(V) @ R_.T + c1, np.array(F), np.array(uv), pad, 'foreL')
    def p_dev(p): r = np.hypot(p.X, p.Y); a_ = np.arctan2(p.Y, p.X); p.T[...] = 1; p.A *= 1.5; p.H += .9 * np.exp(-((r - .0285) / .0010) ** 2); p.H += .5 * (np.sin(a_ * 60) > 0) * (r > .031); [p.dome(.0262 * cos(q), .0262 * sin(q), .0016, .7) for q in np.arange(4) * pi / 2 + pi / 4]
    pdv = G.pad('kdev', .086, .086, p_dev, sc=.8); disc([(.0335, 0.), (.0345, .006), (.0330, .0115), (.0300, .0130), (.0225, .0130), (.0215, .0105)], 'plastic', pdv); disc([(.0218, .0108), (.0150, .0122), (.0135, .0124)], 'glow', pdv); disc([(.0135, .0124), (.0125, .0142), (.0060, .0146), (.0002, .0146)], 'plastic', pdv, .3); V, F, uv, _ = tubeuv([[.030, -.006, .006], [.036, -.010, .004], [.034, -.034, .000], [.024, -.060, -.004]], .0022, 6); add('kdev', 'plastic', V @ R_.T + c1, F, uv, blk, 'foreL')
    crane(G, c)


def crane(G, c):
    """두루미(mate2): 여자 저격수. MakeHuman 의 여자 얼굴을 같은 뼈 자리에 맞추고, 투구 밑 목덜미에서 머리를 하나로 묶었다"""
    from soldier import K; P, W, FB = c['P'], G.w['W'], G.w['FB']; _, FU, uvs, reg = mh.faces(); al, cl = .72, .28
    t = {'macrodetails/asian-female-young': al, 'macrodetails/caucasian-female-young': cl, 'macrodetails/universal-female-young-averagemuscle-averageweight': .75, 'macrodetails/universal-female-young-maxmuscle-averageweight': .25, 'head/head-oval': .35, 'nose/nose-scale-horiz-decr': .15, 'mouth/mouth-lowerlip-volume-incr': .20, 'chin/chin-width-decr': .15, 'cheek/l-cheek-bones-incr': .25, 'cheek/r-cheek-bones-incr': .25, **{f'expression/units/asian/{k}': w for s in ('left', 'right') for k, w in ((f'eye-{s}-slit', .12), (f'eye-{s}-closure', .12), (f'eyebrows-{s}-down', .30))}}
    Q = mh.morph(t); Q[:, 1] -= Q[:, 1].min(); Q *= K * 1.012; mid = lambda V: (mh.joints(V)['eye.L'][0] + mh.joints(V)['eye.R'][0]) / 2; Q = Q + (mid(P) - mid(Q)); jt = mh.joints(Q)
    # 얼굴과 목 살
    px = np.stack([(uvs[:, 0] * 2048 - 1280) / 768, ((1 - uvs[:, 1]) * 2048 - 340) / 1420], 1); u = px[FU]; fin = ((u > 0) & (u < 1)).all((1, 2)); p = Q[FB]; ok = (reg[FB] < 255).all(1) & (W[FB][:, :, [B['head'], B['neck'], B['chest']]].sum(-1).min(1) > .9); lo = p[..., 1].min(1); neck = (lo > 1.52) & (p[..., 1].max(1) < 1.70) & (np.hypot(p[..., 0], p[..., 2] - .02).max(1) < .085); fs = np.nonzero(ok & ((fin & (lo > 1.60) & (lo < 1.81)) | neck))[0]; bad = ~fin[fs]
    key, inv = np.unique(np.stack([FB[fs].ravel(), np.where(np.repeat(bad, 4), -1, FU[fs].ravel().astype(int))], 1).astype(int), axis=0, return_inverse=True); vi, ti = key[:, 0], key[:, 1]; U = np.where((ti >= 0)[:, None], np.stack([px[ti, 0], 1 - px[ti, 1]], 1), np.stack([.36 + Q[vi, 0] * .8, .40 + (Q[vi, 1] - 1.62) * .5], 1)); N = nrm(Q, FB[(reg[FB] < 255).all(1)]); V = Q[vi]; T = tris(inv.reshape(-1, 4)); Z = np.zeros(len(V)); G.P.setdefault('faceC', []).append(dict(V=V, N=N[vi], F=T, U=U, W=W[vi], K=np.full(len(V), KIND['skin']), X=Z, L=Z.copy()))
    print('두루미 얼굴', len(T), V.min(0).round(3), V.max(0).round(3))
    for s in 'LR':                                                                                 # 눈알. uv.x 는 눈동자 가운데에서 벌어진 각도(outfit.skinface 와 같다)
        e0 = jt['eye.' + s][0]; an = np.array([0, .12, .24, .36, .44, .52, .72, .95, 1.25, 1.6]); V = np.array([[sin(a) * cos(2 * pi * i / 18), sin(a) * sin(2 * pi * i / 18), cos(a)] for a in an for i in range(18)]); U = np.array([[a / 2, 1 - i / 18] for a in an for i in range(18)]); n0 = V.copy(); y = (3 if s == 'L' else -3) * D; R_ = np.array([[cos(y), 0, sin(y)], [0, 1, 0], [-sin(y), 0, cos(y)]]); V = V * .0131 @ R_.T + [e0[0], e0[1] + .0004, e0[2] - .0006]; F = np.array([(j * 18 + i, j * 18 + (i + 1) % 18, (j + 1) * 18 + (i + 1) % 18, (j + 1) * 18 + i) for j in range(9) for i in range(18)]); T = tris(F); fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); T = T[:, ::-1] if (fn * (n0 @ R_.T)[T[:, 0]]).sum() < 0 else T; Z = np.zeros(len(V)); G.P['faceC'].append(dict(V=V, N=n0 @ R_.T, F=T, U=U, W=np.tile(np.eye(NK)[B['head']], (len(V), 1)), K=np.full(len(V), KIND['eye']), X=Z, L=Z.copy()))
    # 머리카락과 속눈썹
    def strands(n, kn, sc, pick, move=None, part='chair', g=1.25):
        m, V, F, U, uv, rf, w = mh.proxy(n, Q); F, U = np.asarray(F), np.asarray(U); im = np.asarray(Image.open(f'{mh.DATA}/textures/{n}.png').convert('RGBA')).astype(float) / 255; lum = im[..., :3].mean(-1); al = im[..., 3]; lm = max(lum[al > .5].mean(), .02); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]]]); lb = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V),) * 2))[1]; low = np.full(lb.max() + 1, 9.); np.minimum.at(low, lb, V[:, 1]); tl = low[lb] < 1.56; k = pick(V[F]); F, U = F[k], U[k]
        def paint(p): u, v = np.clip(p.X / kn + .5, 0, 1), np.clip(p.Y / kn + .5, 0, 1); q = [(1 - v) * (lum.shape[0] - 1), u * (lum.shape[1] - 1)]; L = map_coordinates(gaussian_filter(lum * al, 1.5) / np.maximum(gaussian_filter(al, 1.5), .05), q, order=1); p.A *= np.clip((L / lm) ** g, .3, 1.9); p.O[...] = map_coordinates(gaussian_filter(al, 1.), q, order=1); p.H += 1.2 * (L / lm - 1)
        t = tris(F); ut = np.concatenate([uv[U][:, [0, 1, 2]], uv[U][:, [0, 2, 3]]]); f, u, s = split(t, (ut - .5) * kn); V = V[s]; V = move(V, tl[s]) if move else V; h = .30 + .70 * ss(1.50, 1.645, V[:, 1]); g_ = np.zeros((len(V), NK)); g_[:, B['head']] = h; g_[:, B['chest']] = 1 - h; G.add(part, 'hair', V, f, u, G.pad(part + n[-6:], kn, kn, paint, sc=sc), g_, turn=False); print(n, len(f))
    bk = [(q['V'], q['F']) for n in ('scarf', 'stand', 'pc') for q in G.P[n]] + [(G.w['CV'], G.cloth['F'])]; o_ = np.cumsum([0] + [len(v) for v, _ in bk]); BK = BVHTree.FromPolygons(np.concatenate([v for v, _ in bk]).tolist(), np.concatenate([f + o for (_, f), o in zip(bk, o_)]).tolist()); YB = np.linspace(1.44, 1.72, 29); hit = lambda x, y: (lambda h: h[0][2] if h[0] is not None else np.nan)(BK.ray_cast(Vector((x, y, -.6)), Vector((0, 0, 1)), .62)); zb = np.array([np.nanmin([hit(x, y) for x in (-.02, -.01, 0, .01, .02)] + [.0]) for y in YB])
    def tuck(V, tl):
        """꼬리를 투구 뒤 끝 밑으로 내려 목도리와 등판 위에 얹는다"""
        V = V.copy(); zt = np.array([np.median(V[tl & (np.abs(V[:, 1] - y) < .012), 2]) if (tl & (np.abs(V[:, 1] - y) < .012)).sum() > 4 else np.nan for y in YB]); g = ~np.isnan(zt); zt = np.interp(YB, YB[g], zt[g]); want = np.minimum.accumulate(np.where(YB > 1.60, np.interp(YB, [1.60, 1.66, 1.70], [zb[np.argmin(abs(YB - 1.60))] - .010, -.070, -.052]), zb - .014)[::-1])[::-1]; want = gaussian_filter(want, 1.5); k = tl * ss(1.735, 1.69, V[:, 1]); nk = np.exp(-((V[:, 1] - 1.668) / .014) ** 2); dz = V[:, 2] - np.interp(V[:, 1], YB, zt); V[:, 2] += (np.interp(V[:, 1], YB, want) + dz * (.74 - .42 * nk) - V[:, 2]) * k; V[:, 0] *= 1 - k * (.05 + .25 * nk); G.tie = float(np.interp(1.668, YB, want)); print('꼬리', want[::4].round(3), zb[::4].round(3)); o = V - [0, 1.735, .03]; V += o / np.linalg.norm(o, axis=1, keepdims=True) * .0015 * (1 - k)[:, None]; return V
    strands('hair_ponytail01', .34, 1.35, lambda p: p[..., 1].min(1) < 1.765, tuck); strands('eyelashes_eyelashes02', .055, .9, lambda p: np.ones(len(p), bool), part='faceC', g=.3)
    V, F, uv, _ = tubeuv([[.0185 * sin(a), 1.668 + .006 * cos(a), G.tie + .0155 * cos(a)] for a in np.linspace(0, 2 * pi, 15)], .0045, 6); G.add('chair', 'glove', V, F, uv, c['blk'], 'head')


def nz_(V): return V / np.maximum(np.linalg.norm(V, axis=-1, keepdims=True), 1e-9)
