"""새 장비 둘째 묶음: 체스트 리그, 투구와 턱끈, 귀마개, 목도리와 목 토시, 복면의 주름, 군화, 장갑, 깃, 소매와 허벅지의 붙임 주머니"""
import numpy as np; from mangear import *; from scipy.spatial import cKDTree
EY = 1.7255


def mirror(V): return V * [-1, 1, 1]


def more(G):
    c = G.ctx; P, W, TP, CV, CK, add, near, tw, strapmap, blk, SW, FB, reg, onF = (c[k] for k in ('P', 'W', 'TP', 'CV', 'CK', 'add', 'near', 'tw', 'strapmap', 'blk', 'SW', 'FB', 'reg', 'onF')); topy, slope, SHB = c['topy'], c['slope'], c['SHB']; J = G.J; one = lambda *a: (lambda g: ([g.__setitem__(B[a[i]], a[i + 1]) for i in range(0, len(a), 2)], g)[1])(np.zeros(NK)); full = lambda V, *a: np.tile(one(*a), (len(V), 1))
    # ══ 챙모자: 여섯 쪽 이음과 챙의 박음질
    if 'cap' in G.base:
        q = G.base['cap'][0]; V0 = q['V']; brim = (V0[:, 2] > .150) & (V0[:, 1] < 1.7565) | (V0[:, 1] < 1.7285); cc = np.array([0, 1.735, .0615]); F0 = q['F']; bf = brim[F0].all(1)
        def pol(V): d = V - cc; a = np.arctan2(d[:, 0], d[:, 2]); th = np.arctan2(np.hypot(d[:, 0], d[:, 2]), np.maximum(d[:, 1], -.05)); return np.stack([np.sin(a) * th * .108, np.cos(a) * th * .108], 1)
        def p_cap(p):
            p.cloth(.7, 1.1); [p.stitch([(0, 0), (.21 * sin(a), .21 * cos(a))], 2., 1.2) for a in np.arange(6) * pi / 3]; r_ = np.hypot(p.X, p.Y); a_ = np.arctan2(p.X, p.Y); p.H += .9 * ss(.147, .150, r_); p.A *= 1 - .25 * np.exp(-((r_ - .148) / .0016) ** 2); [p.dome(.052 * sin(a), .052 * cos(a), .0045, .8, .5) for a in np.arange(6) * pi / 3 + pi / 6]; p.dome(0, 0, .007, 2., 0.); p.velcro(-.032, .032, .098, .136, .004)
        def p_brim(p):
            p.cloth(.4, .5); [p.stitch([(x, .055 - o - (x / .11) ** 2 * .035) for x in np.linspace(-.11, .11, 12)], 1.2, 1.2) for o in (.004, .012, .020, .028, .036, .044)]
        f = F0[~bf]; u, i = np.unique(f, return_inverse=True); G.add('cap', 'patch', V0[u], i.reshape(-1, 3), pol(V0[u]), G.pad('capp', .42, .42, p_cap, sc=1.25), q['W'][u], turn=False); f = F0[bf]; u, i = np.unique(f, return_inverse=True); G.add('cap', 'patch', V0[u], i.reshape(-1, 3), np.stack([V0[u][:, 0], (V0[u][:, 2] - .190)], 1), G.pad('brim', .24, .13, p_brim), q['W'][u], turn=False)
    # ══ 체스트 리그(돌격조): 몸통을 감는 판, 기관단총 탄창 주머니 셋, 옆 주머니 둘, 두꺼운 어깨끈
    ci = (0, -.005); q = TP[(TP[:, 1] > 1.10) & (TP[:, 1] < 1.30)]; hr = hull_r(q[:, [0, 2]], off=.0115, c=ci); a1 = 88 * D; p_, o_, L_ = arcpath(hr, ci, -a1, a1, 121); Lr = L_[-1]; V, F, uv, sz = pillow(Lr, .175, .012, .016, .005, 18, 4)
    def p_rig(p): h = Lr / 2; p.cloth(.8, .6); p.bind(-h - .004, h + .004, -.0905, .0905, .018, .010, 1.4); bars = [-.247 + .038 * i for i in range(14)]; [p.web(-.262, .262, y - .0125, y + .0125, 1.6, bars=bars) for y in (.052, .012, -.028, -.066)]
    Q = onpath(V, p_, o_, L_, y=1.200); Q[:, 2] += (Q[:, 1] - 1.20) * .10; add('rig', 'vest', Q, F, uv, G.pad('rig', *(np.array(sz) + .004), p_rig), tw(Q))
    def onR(V, s, y, off=.011): s = s + Lr / 2; q = np.array([np.interp(s, L_, p_[:, k]) for k in (0, 1)]); n = nz([np.interp(s, L_, o_[:, k]) for k in (0, 1)]); R = frame_z([n[0], -.10, n[1]]); return V @ R.T + [q[0], y, q[1] + (y - 1.2) * .1] + R[:, 2] * off
    SM = pillow(.052, .150, .034, .007, .007, 3, 5, .004); SF = pillow(.056, .066, .012, .010, .005, 3, 3, .002)
    def p_sm(p): p.cloth(.9, 1.); p.stitch([(-.020, -.09), (-.020, .09)]); p.stitch([(.020, -.09), (.020, .09)]); p.web(-.022, .022, -.062, -.040, 1.5, bars=[-.019, .019])
    def p_sf(p): p.cloth(.9, .9); p.bind(-.035, .035, -.040, .05, .010, .008, 1.4); p.web(-.010, .010, -.04, .02, 1.6, vert=True, bars=[.012]); p.dome(0, -.022, .006, 2.2)
    for x in (-.088, -.030, .030, .088):
        Q = onR(SM[0], x, 1.190); add('rig', 'pouch', Q, SM[1], SM[2], G.pad('sm', *(np.array(SM[3]) + .004), p_sm), tw(Q)); V = SF[0].copy(); t = np.clip((V[:, 1] - .014) / .02, 0, 1.3); V[:, 2] -= .020 * t ** 1.6; V[:, 1] -= .005 * t ** 2; Q = onR(V + [0, .049, .032], x, 1.190); add('rig', 'pouch', Q, SF[1], SF[2], G.pad('sf', *(np.array(SF[3]) + .004), p_sf), tw(Q)); V, F, uv, _ = pillow(.018, .040, .003, .003, .0015, 1, 2); Q = onR(V + [0, .002, .044], x, 1.190); add('rig', 'web', Q, F, uv, G.pads['tail'], tw(Q))
    GP = pillow(.098, .132, .050, .016, .013, 4, 5, .009); pg = G.pad('gp', *(np.array(GP[3]) + .004), lambda p: (p.cloth(1.2, 1.3), p.bind(-.064, .064, .014, .12, .014, .008, 1.2), p.web(-.0125, .0125, -.07, .07, 1.8, vert=True, bars=[.0, -.05]), p.buckle(0, -.020, .032, .040), p.web(-.046, .046, -.058, -.036, 1.5, bars=[-.038, .038]), p.velcro(-.036, .036, .024, .048)))
    for x in (-.180, .180): Q = onR(GP[0], x, 1.186); add('rig', 'pouch', Q, GP[1], GP[2], pg, tw(Q))
    V, F, uv, sz = pillow(.120, .060, .012, .006, .004, 5, 3, .002); Q = onR(V, 0, 1.302 - .008, .006); add('rig', 'pouch', Q, F, uv, G.pad('rtop', *(np.array(sz) + .004), lambda p: (p.cloth(.8, .7), p.bind(-.066, .066, -.036, .036, .005, .007, 1.2), p.velcro(-.045, .045, -.016, .018))), tw(Q))
    # 어깨끈(리그): 앞 판 위에서 어깨를 넘어 등 가운데로
    Ls = G.Ls; hx = lambda s: np.interp(s, [0, .25, .5, .75, 1], [.088, .096, .098, .080, .052]); n = 17; V, F, uv, sz = pillow(.046, Ls + .30, .010, .005, .004, 3, 20, .003); s = V[:, 1] + (Ls + .30) / 2
    q_ = np.array([[x, topy(x, z), z] for z in np.linspace(-.12, .12, 60) for x in (.092, .096)]); q_ = np.concatenate([q_[q_[:, 1] > 1.42], TP[(np.abs(np.abs(TP[:, 0]) - .088) < .016) & (TP[:, 1] > 1.14) & (TP[:, 1] < 1.47)]]); cs = (0., 1.36); hs = hull_r(q_[:, [2, 1]], off=.010, c=cs); af, ab = np.arctan2(.12, -.10), -np.arctan2(.10, -.20); ps, os_, L2 = arcpath(hs, cs, np.arctan2(hs(1.95) * sin(1.95), hs(1.95) * cos(1.95)), -2.45, 120); T_ = L2[-1]; s = (V[:, 1] / (Ls + .30) + .5) * T_; q = np.stack([np.interp(s, L2, ps[:, k]) for k in (0, 1)], 1); o = np.stack([np.interp(s, L2, os_[:, k]) for k in (0, 1)], 1); o /= np.linalg.norm(o, axis=1, keepdims=True); q = q + o * V[:, 2:3]; xx = hx(s / T_) - V[:, 0]; Q = np.stack([xx, q[:, 1] - slope * (xx - .094) * np.clip(o[:, 1] * 1.3 - .3, 0, 1), q[:, 0]], 1); add('rig', 'vest', Q, F, uv * [1, 1], G.pad('rstrap', *(np.array(sz) + .004), lambda p: (p.cloth(.6, .7), p.bind(-.025, .025, -.5, .5, .003, .006, 1.), p.web(-.0125, .0125, -.4, .4, 1.5, vert=True, bars=[-.30 + .04 * i for i in range(16)]), p.tri(0, -.16, .036, .026), p.tri(0, .19, .036, .026))), tw(Q), True)
    p2, o2, L3 = arcpath(hr, ci, a1, 2 * pi - a1, 60); P_ = np.stack([p2[:, 0], np.full(60, 1.192), p2[:, 1]], 1)[::4]; N_ = np.stack([o2[:, 0], np.zeros(60), o2[:, 1]], 1)[::4]; V, F, uv, sz = strip(P_, N_, .038, .003, wd=(0, 1, 0)); uv = np.stack([uv[:, 1], uv[:, 0]], 1); add('rig', 'web', V, F, uv, G.pad('rback', sz[1] + .01, sz[0] + .004, lambda p: (p.web(-.4, .4, -.019, .019, 1.2, bars=[-.10, .10]), p.buckle(0, 0, .042, .046, False))), tw(V))
    # ══ 긴 겉옷의 허리: 떠 있던 윗단을 윗옷에 붙이고 아래로 갈수록 벌어지게
    for q in G.base.get('coat', []):
        V0 = q['V'].copy(); lo = (V0[:, 1] < 1.06) & (np.abs(V0[:, 0]) < .45); hc = {}
        for i in np.nonzero(lo)[0]:
            y = V0[i, 1]; k = 1. if y > .30 else 0.; 
            if k <= 0: continue
            a = np.arctan2(V0[i, 0], V0[i, 2]); r_ = np.hypot(V0[i, 0], V0[i, 2]); t = G.hb(a) + .0015 + .150 * max(0, .965 - y) + .010 * np.sin(7 * a + 1.) * ss(.93, .60, y) + .006 * np.sin(13 * a) * ss(.93, .60, y); r2 = r_ + (t - r_) * k; V0[i, 0] *= r2 / r_; V0[i, 2] *= r2 / r_
        F0 = q['F']; F0 = F0[~((V0[F0][..., 1].max(1) > 1.004) & (V0[F0][..., 1].min(1) > .955) & (np.abs(V0[F0][..., 0]).max(1) < .30))]; ap = np.arctan2(V0[:, 0], V0[:, 2]) % (2 * pi); cu = np.stack([(ap - pi) * .165, V0[:, 1] - .735], 1)
        def p_coat(p):
            a = p.X / .165; dn = ss(.27, -.27, p.Y); rs = np.random.RandomState(8); p.cloth(.8, .5)
            for k in range(26): x0 = rs.uniform(-.52, .52); w = rs.uniform(.007, .016); y1 = rs.uniform(-.1, .28); sw = rs.uniform(-.05, .05); d = (p.X - x0 - sw * (p.Y - .27) - .004 * np.sin(p.Y * 30 + k)) / (w * (.7 + .9 * dn)); m = ss(y1 + .05, y1 - .10, p.Y); p.H += rs.uniform(1.5, 4.2) * np.exp(-d * d) * m; p.A *= 1 - .10 * np.exp(-((d - 1.5) / .7) ** 2) * m
            for k in range(14): x0, y0 = rs.uniform(-.5, .5), rs.uniform(-.25, .2); an = rs.uniform(-.5, .5); u = (p.X - x0) * cos(an) + (p.Y - y0) * sin(an); v = -(p.X - x0) * sin(an) + (p.Y - y0) * cos(an); p.H += rs.uniform(.8, 1.8) * np.exp(-(v / .006) ** 2 - (u / .06) ** 2)
            p.stitch([(-.6, -.252), (.6, -.252)], 2., 1.2); p.stitch([(-.6, -.247), (.6, -.247)], 1.4, 1.2)
        q = dict(q, V=V0); ke = (np.ptp(ap[F0], axis=1) < 1.) & (V0[F0][..., 1].max(1) < 1.02) & (np.abs(V0[F0][..., 0]).max(1) < .42); f_ = F0[ke & (V0[F0][..., 1].mean(1) < .985)]; rest_ = F0[~(ke & (V0[F0][..., 1].mean(1) < .985))]
        if len(rest_): G.raw('coat', q, rest_)
        u_, i_ = np.unique(f_, return_inverse=True); G.add('coat', 'coat', V0[u_], i_.reshape(-1, 3), cu[u_], G.pad('coat', 1.04, .56, p_coat, sc=2.4), q['W'][u_], turn=False); G.P['coat'][-1]['N'] = q['N'][u_]
    X = []; N = []; aa = np.linspace(.12, 2 * pi + .12, 45)
    for a in aa: r_ = G.hb(a) + .0075; X.append([sin(a) * r_, .984, cos(a) * r_]); N.append([sin(a), 0, cos(a)])
    V, F, uv, sz = strip(X, N, .052, .003, wd=(0, 1, 0), nw=3); uv = np.stack([uv[:, 1], uv[:, 0]], 1); add('cbelt', 'coat', V, F, uv, G.pad('cbelt', sz[1] + .01, sz[0] + .004, lambda p: (p.cloth(.5, .8), [p.stitch([(-.8, y), (.8, y)]) for y in (-.022, -.013, -.004, .005, .014, .022)]), sc=1.4), near(V, 30)); V, F, uv, sz = pillow(.056, .060, .007, .006, .002, 3, 3); r_ = G.hb(0) + .0105; add('cbelt', 'metal', V + [0, .984, r_], F, uv, G.pad('cbuck', *(np.array(sz) + .004), lambda p: (p.T.__setitem__(slice(None), 0.), p.H.__isub__(3. * p.box(-.017, .017, -.021, .021, .003)), p.A.__imul__(1 - .7 * p.box(-.017, .017, -.021, .021, .003)), p.H.__iadd__(2. * p.box(-.0022, .0022, -.024, .024)))), near(V + [0, .984, r_], 30, True))
    # ══ 큰 배낭(기관총 분대원): 몸통, 덮개, 앞주머니, 옆주머니, 조임 끈
    def back(V, x, y, z0): return np.stack([-V[:, 0] + x, V[:, 1] + y, z0 - V[:, 2]], 1)
    zb = -(G.zB(0, 1.30) + .024); V, F, uv, sz = pillow(.285, .400, .155, .050, .040, 8, 9, .018, top=.92)
    def p_pk(p): p.cloth(1.5, 1.3); [p.web(s * .088 - .0125, s * .088 + .0125, -.35, .35, 2.4, vert=True, bars=[-.17, -.02, .12]) for s in (1, -1)]; [p.web(-.125, .125, y - .0125, y + .0125, 1.8, bars=[-.114 + .038 * i for i in range(7)]) for y in (.115, .077)]; [p.stitch([(s * .118, -.30), (s * .118, .30)], 2., 1.2) for s in (1, -1)]; p.velcro(-.045, .045, .020, .050); [p.buckle(s * .088, -.06, .036, .046) for s in (1, -1)]; p.stitch([(-.25, -.165), (.25, -.165)], 2.)
    Q = back(V, 0, 1.290, zb); add('pack', 'pouch', Q, F, uv, G.pad('pack', *(np.array(sz) + .006), p_pk, sc=1.55), 'chest'); V, F, uv, sz = pillow(.275, .120, .150, .035, .032, 7, 4, .014)
    def p_lid(p): p.cloth(1.4, 1.2); p.zip([(-.16, -.045), (.16, -.045)], .010); [p.web(s * .088 - .0125, s * .088 + .0125, -.2, .2, 2.4, vert=True, bars=[-.05, .05]) for s in (1, -1)]; p.velcro(-.04, .04, -.02, .015)
    Q = back(V, 0, 1.525, zb + .012); add('pack', 'pouch', Q, F, uv, G.pad('lid', *(np.array(sz) + .006), p_lid, sc=1.55), 'chest'); V, F, uv, sz = pillow(.215, .185, .055, .030, .024, 6, 5, .012, bot=1.04)
    def p_pf2(p): p.cloth(1.3, 1.2); p.zip([(-.115, -.03), (-.10, .06), (-.07, .088), (.07, .088), (.10, .06), (.115, -.03)], .009); [p.web(-.080, .080, y - .0125, y + .0125, 1.7, bars=[-.076, -.038, 0, .038, .076]) for y in (.030, -.008, -.046)]
    Q = back(V, 0, 1.195, zb - .158); add('pack', 'pouch', Q, F, uv, G.pad('packf', *(np.array(sz) + .006), p_pf2, sc=1.3), 'chest'); V, F, uv, sz = pillow(.115, .235, .058, .030, .022, 4, 6, .010)
    def p_ps(p): p.cloth(1.3, 1.2); p.bind(-.08, .08, .055, .2, .02, .009, 1.4); p.web(-.0125, .0125, -.16, .16, 2., vert=True, bars=[.05, -.08]); p.buckle(0, .02, .034, .044); [p.web(-.048, .048, y - .0125, y + .0125, 1.6, bars=[-.038, 0, .038]) for y in (-.040, -.078)]
    for s_ in (1, -1): R = np.array([[0, 0, s_], [0, 1, 0], [-s_, 0, 0]]) if False else None; Q = np.stack([s_ * (.128 + V[:, 2]), V[:, 1] + 1.215, zb - .080 + s_ * V[:, 0]], 1); add('pack', 'pouch', Q, F, uv, G.pad('packs', *(np.array(sz) + .006), p_ps, sc=1.3), 'chest')
    V, F, uv, sz = pillow(.056, Ls + .02, .012, .006, .005, 4, 16, .004); add('pack', 'vest', strapmap(V * [-1, 1, 1] + [0, 0, .014], x0=.098), F, uv * [.95, 1], G.pads['strap'], 'chest', True)
    # 대장의 무전 배낭
    if 'rpack' in G.base:
        V, F, uv, _ = tubeuv([[.068, 1.490, zb - .045], [.068, 1.545, zb - .045], [.068, 1.552, zb - .045], [.069, 1.86, zb - .050], [.076, 2.20, zb - .066]], [.0075, .0068, .0030, .0024, .0016], 6); add('rpack', 'plastic', V, F, uv * [1, .4], blk, 'chest')
        V, F, uv, sz = pillow(.200, .290, .085, .020, .014, 6, 7, .006)
        def p_rp(p): p.cloth(1.3, 1.1); p.bind(-.11, .11, .060, .3, .01, .010, 1.6); [p.web(s * .062 - .0125, s * .062 + .0125, -.3, .3, 2., vert=True, bars=[.05, -.10]) for s in (1, -1)]; [p.buckle(s * .062, .018, .034, .044) for s in (1, -1)]; [p.web(-.038, .038, y - .0125, y + .0125, 1.6, bars=[-.036, 0, .036]) for y in (-.02, -.058, -.096)]; p.velcro(-.036, .036, .018, .046)
        Q = back(V, 0, 1.300, zb); add('rpack', 'pouch', Q, F, uv, G.pad('rpk', *(np.array(sz) + .006), p_rp, sc=1.3), 'chest'); V, F, uv, sz = pillow(.178, .070, .070, .008, .005, 5, 2)
        def p_rt(p): p.T[...] = 1; p.A *= 1.3; [p.H.__isub__(1.6 * p.box(x - .003, x + .003, -.02, .03, .001)) for x in np.arange(-.075, .08, .015)]; p.H += 1.4 * p.box(-.2, .2, -.026, -.020)
        Q = back(V + [0, 0, .006], 0, 1.475, zb); add('rpack', 'plastic', Q, F, uv, G.pad('rpt', *(np.array(sz) + .006), p_rt, sc=1.3), 'chest')
    # ══ 투구
    A = G.base; HE = A['helm'][0]; k = cKDTree(HE['V']); hv, hf = A['shell']; cz = .0595; top = hv[:, 1].max(); ce = np.array([0, 1.735, cz])
    def polar(V):
        """꼭대기에서 잰 둘레 길이로 펼친다. 위는 앞(+z)"""
        d = V - ce; a = np.arctan2(d[:, 0], d[:, 2]); th = np.arctan2(np.hypot(d[:, 0], d[:, 2]) / 1.0, np.maximum(d[:, 1], -.06) / 1.05); return np.stack([np.sin(a) * th * .112, np.cos(a) * th * .112], 1)
    HU = polar(hv); R_ = .215
    def p_helm(p):
        m = p.box(-1, 1, -1, 1); a = np.arctan2(p.X, p.Y); r_ = np.hypot(p.X, p.Y); p.cloth(.08, .15); p.H += .12 * p.nz(1.0)
        [p.stitch(q, 1.6, 1.2) for q in ([(0, .20), (0, -.20)], [(-.20, .03), (-.07, .015), (0, .012), (.07, .015), (.20, .03)])]; p.velcro(-.040, .040, .030, .100, .010); [p.velcro(x0, x1, -.055, .022, .010) for x0, x1 in ((-.105, -.052), (.052, .105))]; p.velcro(-.045, .045, -.125, -.075, .012); p.velcro(-.030, .030, -.045, .005, .008)
        for x, y in ((-.020, .132), (.020, .132), (0, .108), (-.105, .060), (.105, .060), (-.105, -.080), (.105, -.080), (-.03, -.150), (.03, -.150)): p.dome(x, y, .0048, 1.4, 1.); p.H -= .9 * p.box(x - .0026, x + .0026, y - .0006, y + .0006)
        [p.web(s * .066 - .006, s * .066 + .006, -.15, .10, 1.2, vert=True, bars=[-.12, -.06, 0, .06]) for s in (1, -1)]
    add('helm', 'helmet', hv, hf, HU, G.pad('helm', .44, .44, p_helm), 'head')
    SR = cKDTree(hv); Hn = nrm(hv, hf); Hn *= np.sign((Hn * (hv - ce)).sum(1))[:, None]
    from mathutils.bvhtree import BVHTree; from mathutils import Vector; HB = BVHTree.FromPolygons(hv.tolist(), hf.tolist())
    def onH(d, lift=0.):
        """투구 가운데에서 d 쪽으로 쏜 겉의 자리와 법선"""
        d = nz(d); h = HB.ray_cast(Vector(ce + d * .4), Vector(-d), .4); p = np.array(h[0]) if h[0] is not None else ce + d * .12; i = SR.query(p, k=6)[1]; n_ = nz(Hn[i].mean(0)); return p + n_ * lift, n_
    def hpart(kind, V, F, uv, pad, d, off=0., up=(0, 1, 0), part='helm', mir=False): p, n_ = onH(d); Q = V @ frame_z(n_, up).T + p + n_ * off; add(part, kind, Q, F, uv, pad, 'head', mir)
    # 테두리 고무
    e = {}; [e.__setitem__((min(a, b), max(a, b)), e.get((min(a, b), max(a, b)), 0) + 1) for t in hf.tolist() for a, b in zip(t, t[1:] + t[:1])]
    # 밤눈 받침(이마)
    V, F, uv, sz = pillow(.052, .058, .012, .008, .003, 3, 3); 
    def p_nvg(p): p.T[...] = 1; p.H -= 3. * p.box(-.013, .013, -.016, .020, .003); p.A *= 1.3; p.A *= 1 - .5 * p.box(-.013, .013, -.016, .020, .003); p.H += 1.4 * p.box(-.009, .009, -.010, .012, .002); [p.dome(x, y, .003, 1.) for x, y in ((-.020, .022), (.020, .022), (-.020, -.022), (.020, -.022))]
    hpart('plastic', V, F, uv, G.pad('nvgm', *(np.array(sz) + .004), p_nvg), (0, .44, 1.), -.003)
    # 옆 레일
    V, F, uv, sz = pillow(.105, .026, .013, .006, .003, 7, 1)
    def p_rail(p): p.T[...] = 1; p.A *= 1.35; [p.H.__isub__(2.6 * p.box(x - .0028, x + .0028, -.02, .004, .001)) for x in np.arange(-.040, .043, .0118)]; p.H -= 1.8 * p.line([(-.05, .007), (.05, .007)], .003); [p.A.__imul__(1 - .5 * p.box(x - .0028, x + .0028, -.02, .004, .001)) for x in np.arange(-.040, .043, .0118)]
    for sg in (1,):
        Q = []; 
        for v in V: z = .062 - v[0]; yy = 1.768 + v[1] + .10 * (.062 - z) * .5; p, n_ = onH((1., (yy - ce[1]) / .098, (z - ce[2]) / .098)); Q.append(np.array([p[0], yy, z]) + n_ * (v[2] - .0015))
        add('helm', 'plastic', np.array(Q), F, uv, G.pad('rail', *(np.array(sz) + .004), p_rail), 'head', True)
    # 섬광등, 뒤 전지 주머니
    V, F, uv, sz = pillow(.030, .020, .014, .006, .004, 2, 1, .001); hpart('plastic', V, F, uv, blk, (.35, 1., -.35), 0, (0, 0, -1)); V, F, uv, sz = pillow(.070, .048, .022, .008, .007, 4, 3, .003); hpart('pouch', V, F, uv, G.pad('batt', *(np.array(sz) + .004), lambda p: (p.cloth(.8, .8), p.bind(-.040, .040, -.005, .06, .008, .007, 1.2), p.web(-.010, .010, -.02, .01, 1.5, vert=True), p.dome(0, -.008, .005, 1.8))), (0, .32, -1.), 0)
    # 띠: 물안경 끈 자리(투구 둘레의 고무줄)
    HE_ = A['gup'][0]; f = HE_['F'][HE_['K'][HE_['F'][:, 0]] != KIND['web']]; G.raw('gup', HE_, f); aa = np.linspace(38, 322, 33) * D; X = []; N = []
    for t in aa: yy = 1.806 - .022 * (1 - cos(t - .0)) * .5; p_, n_ = onH((sin(t), (yy - ce[1]) / .10, cos(t)), .0022); X.append(p_); N.append(n_)
    X[0] = X[0] * [1, 1, 1] + [.002, .004, .006]; X[-1] = X[-1] + [-.002, .004, .006]; V, F, uv, sz = strip(X, N, .026, .0022); add('gup', 'web', V, F, uv, G.pad('gstrap', *(np.array(sz) + .004), lambda p: (p.cloth(.2, .2), p.stitch([(-.010, -.4), (-.010, .4)]), p.stitch([(.010, -.4), (.010, .4)]), p.tri(0, .05, .034, .022))), 'head')
    # 투구의 식별 띠: 앞과 뒤
    for dz, dy in ((1., .95), (-1., .62)):
        V, F, uv, sz = pillow(.052, .020, .0022, .002, .001, 5, 1); Q = []
        for v in V: a = (0 if dz > 0 else pi) + v[0] / .115; e_ = np.arctan2(dy, 1.) + v[1] / .115; p_, n_ = onH((sin(a) * cos(e_), sin(e_), cos(a) * cos(e_))); Q.append(p_ + n_ * (v[2] - .0004))
        add('band', 'band', np.array(Q), F, uv, G.pad('hband2', *(np.array(sz) + .004), lambda p: (p.cloth(.3, .4), p.frame(-.024, .024, -.008, .008, .002, col=1.1))), 'head')
    # ══ 턱끈
    HV, HFc = A['headV'], A['headF']; HB2 = BVHTree.FromPolygons(HV.tolist(), HFc.tolist())
    def face(t, y, off): d = np.array([sin(t), 0, cos(t)]); o = np.array([0, y, .056]); k = HB2.ray_cast(Vector(o + d * .3), Vector(-d), .3); return (o + d * ((.3 - k[3] if k[0] is not None else .08) + off)), d
    chin = face(0, 1.613, .004)[0]; pw = G.pad('chin', .024, .20, lambda p: (p.web(-.008, .008, -.12, .12, 1., vert=True, bars=[-.03]), p.tri(0, .02, .022, .014)))
    def path(pts, off=.0035, n=11):
        q = np.array([np.append(face(t * D, y, 0)[0], 0)[:3] for t, y in pts]); s = np.linspace(0, 1, n); u = np.linspace(0, 1, len(pts)); T_ = np.interp(s, u, [a for a, _ in pts]); Y_ = np.interp(s, u, [b for _, b in pts]); X = []; N = []
        for t, y in zip(T_, Y_): p, d = face(t * D, y, off); X.append(p); N.append(d)
        X = np.array(X); X[1:-1] = (X[:-2] + 2 * X[1:-1] + X[2:]) / 4; return X, np.array(N)
    for pts in ([(62, 1.752), (68, 1.70), (56, 1.655), (30, 1.622), (8, 1.612)], [(128, 1.722), (108, 1.690), (80, 1.668), (62, 1.660)]): X, N = path(pts); V, F, uv, sz = strip(X, N, .0155, .0022); add('strap', 'web', V, F, uv, pw, 'head', True)
    V, F, uv, sz = pillow(.056, .026, .010, .008, .004, 5, 2, .001); X = []; 
    for v in V: p, d = face(v[0] / .062, 1.612 + v[1], .0015 + v[2]); X.append(p)
    add('strap', 'web', np.array(X), F, uv, G.pad('ccup', *(np.array(sz) + .004), lambda p: (p.cloth(.4, .3), p.bind(-.032, .032, -.017, .017, .008, .004, .8))), 'head')
    # ══ 귀마개
    V, F, uv, sz = pillow(.056, .076, .030, .024, .012, 5, 6, .003)
    def p_ear(p): p.T[...] = 1; p.A *= 1.35; r_ = p.box(-.022, .022, -.031, .031, .018); p.stitch; g = np.exp(-(p.d / .0014) ** 2); p.H -= 1.6 * g; p.A *= 1 - .4 * g; p.H += .7 * p.box(-.012, .012, -.018, .006, .006); [p.H.__isub__(1.2 * p.line([(-.010, y), (.010, y)], .0022)) for y in (.014, .020)]; p.dome(0, -.026, .003, 1.)
    p, d = face(94 * D, 1.713, 0); R = frame_z([1, .04, -.10]); pe = G.pad('ear', *(np.array(sz) + .004), p_ear)
    for part in ('ears', 'phone'): add(part, 'plastic', V @ R.T + p + [.004, 0, -.002], F, uv, pe, 'head', True); Vc, Fc, uc, sc = pillow(.066, .086, .016, .030, .007, 5, 6, .0); add(part, 'patch', Vc @ R.T + p + [-.006, 0, -.002], Fc, uc, G.pad('cush', *(np.array(sc) + .004), lambda p: (p.T.__setitem__(slice(None), 1.), p.A.__imul__(.9), p.H.__iadd__(.5 * p.nz(4)))), 'head', True)
    X = np.array([p + [.030, .034, 0], p + [.028, .058, .002], p + [.018, .085, .004]]); V, F, uv, _ = tubeuv(X, .0045, 6); add('ears', 'plastic', V, F, uv, blk, 'head', True)
    a = np.linspace(-90, 90, 19) * D; rb = [np.array([sin(t) * .1035, 1.752 + cos(t) * .1015, .053]) for t in a]; N = [np.array([sin(t), cos(t), 0]) for t in a]; V, F, uv, sz = strip(rb, N, .018, .004); add('phone', 'plastic', V, F, uv, G.pad('hband', .034, sz[1] + .01, lambda p: (p.T.__setitem__(slice(None), 1.), p.A.__imul__(1.2), p.stitch([(-.006, -.2), (-.006, .2)]), p.stitch([(.006, -.2), (.006, .2)]))), 'head'); X = np.array([p + [.026, -.030, .012], p + [.012, -.052, .050], [.040, 1.640, .150], [.014, 1.640, .176]]); s = np.linspace(0, 1, 9); X = np.stack([np.interp(s, np.linspace(0, 1, 4), X[:, k]) for k in range(3)], 1); X[1:-1] = (X[:-2] + 2 * X[1:-1] + X[2:]) / 4
    for part in ('phone', 'ears'): V, F, uv, _ = tubeuv(X, .0022, 5); add(part, 'plastic', V * [1, 1, 1], F, uv, blk, 'head'); V, F, uv, _ = tubeuv([X[-1] + [.012, 0, -.004], X[-1] + [.010, 0, -.002], X[-1] + [-.012, 0, .003], X[-1] + [-.014, 0, .003]], [.001, .0065, .0065, .001], 7); add(part, 'plastic', V, F, uv, blk, 'head')
    # ══ 얼굴과 목의 천. 얼굴 둘레(각도)와 높이로 편다
    cx = np.array([0, 0, .052]); RU = .098; PH = pi * 2 * RU + .05
    def cyl(V, F):
        a = np.arctan2(V[:, 0], V[:, 2] - cx[2]); t = a[F]; w = np.ptp(t, axis=1) > pi; t = np.where(w[:, None] & (t < 0), t + 2 * pi, t); U = np.stack([t * RU, V[:, 1][F]], -1); f, u, s = split(F, U); return f, u, s
    def knit(p, y0, folds, seed, amp=1.):
        """천의 주름: folds = [(높이, 골의 너비, 깊이 mm, 흔들림)]. 이마를 가로지르는 박음질"""
        a = (p.X) / RU; Y = p.Y + y0; q = np.random.RandomState(seed); p.H += .5 * p.nz(14) * amp + .22 * p.nz(5)
        for y, w, h, s in folds: f1, f2, f3 = q.uniform(0, 6.28, 3); yy = y + s * (np.sin(a + f1) * .6 + np.sin(2 * a + f2) * .35 + np.sin(5 * a + f3) * .16); k = np.clip(1 + .6 * np.sin(3 * a + f2) + .5 * np.sin(7 * a + f1), .1, 2); d = (Y - yy) / w; p.H += h * k * np.exp(-d * d); dd = (Y - yy + w * 1.2) / (w * .5); g = np.exp(-dd * dd) * k; p.A *= 1 - .20 * np.clip(g, 0, 1); p.H -= h * .35 * g
        p.H += .16 * np.sin(p.X / .0019 * 2 * pi); p.A *= 1 + .05 * np.sin(p.X / .0019 * 2 * pi) + .06 * p.nz(1.) + .06 * p.nz(20)
        return a, Y
    def p_bala(p):
        a, Y = knit(p, 1.69, [(1.605, .006, 2.6, .010), (1.622, .005, 2.2, .010), (1.588, .006, 2.8, .008), (1.640, .004, 1.4, .012)], 3); f = np.abs(p.X) < .09
        for y, s in ((1.700, 1), (1.748, 1)): p.stitch([(-.085, y - 1.69 - .004), (-.05, y - 1.69), (.05, y - 1.69), (.085, y - 1.69 - .004)], 2.0, 1.25)
        p.stitch([(0, -.012), (0, -.12)], 1.8, 1.2); p.stitch([(-.32, .07), (.32, .07)], 1.6); h = np.exp(-((Y - 1.655) / .012) ** 2) * np.exp(-(p.X / .024) ** 2); p.A *= 1 - .22 * h; p.H += 1.1 * np.exp(-((Y - 1.668 + np.abs(p.X) * .5) / .004) ** 2) * (np.abs(p.X) < .06)
    ph = G.pad('bala', PH, .27, p_bala, sc=1.2)
    def ease(q, m, it=16):
        """입술과 코밑의 굴곡을 천이 덮은 듯 편다"""
        V, F = q['V'].copy(), q['F']; E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); key = np.unique(np.round(V, 4), axis=0, return_inverse=True)[1].reshape(-1); n = key.max() + 1; X = np.stack([np.bincount(key, V[:, c]) for c in range(3)], 1) / np.bincount(key)[:, None]; e = np.unique(np.sort(key[E], 1), axis=0); e = e[e[:, 0] != e[:, 1]]; cn = np.maximum(np.bincount(e.ravel(), minlength=n), 1)[:, None]; X0 = X.copy()
        w = (ss(1.692, 1.674, X[:, 1]) * ss(1.625, 1.642, X[:, 1]) * ss(.075, .100, X[:, 2]) * m)[:, None]
        for _ in range(it): S_ = np.stack([np.bincount(e[:, 0], X[e[:, 1], c], n) + np.bincount(e[:, 1], X[e[:, 0], c], n) for c in range(3)], 1) / cn; X = X + (S_ - X) * w * .6
        X[:, 2] += (.0030 * ss(1.692, 1.670, X0[:, 1]) * ss(.09, .12, X0[:, 2])); X = np.where((w > .02), np.where((X[:, 2:3] > X0[:, 2:3] - .003), X, X0 * .6 + X * .4), X0); return dict(q, V=X[key], N=nrm(X[key], F) if False else q['N'])
    for n in ('bala', 'slit'):
        for q in A[n]:
            m = q['K'][q['F'][:, 0]] == KIND['knit']
            if m.any() and np.ptp(q['V'][np.unique(q['F'][m])][:, 1]) > .1: f0 = q['F'][m]; q = ease(q, 1.); f, u, s = cyl(q['V'], f0); add(n, 'knit', q['V'][s], f, u - [0, 1.69], ph, q['W'][s])
            f0 = q['F'][~m]
            if len(f0): G.raw(n, q, f0)
    def loft(rows, rad, n, disp, seed=1, back=0.):
        """머리나 목을 두르는 천. rows: 높이들, rad(각, 높이) → 반지름"""
        a = np.linspace(-pi, pi, n + 1); V = []; uv = []
        for y in rows:
            for t in a: r_ = rad(t, y) + disp(t, y); V.append([sin(t) * r_, y, cx[2] + cos(t) * r_]); uv.append((t * RU, y))
        m = n + 1; F = [(j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1) for j in range(len(rows) - 1) for i in range(n)]; return np.array(V), np.array(F)[:, ::-1], np.array(uv)
    q_ = P[(reg < 255) & (P[:, 1] > 1.50) & (W[:, B['armL']] + W[:, B['armR']] < .1)]
    def headr(t, y): k = HB2.ray_cast(Vector((sin(t) * .3, y, cx[2] + cos(t) * .3)), Vector((-sin(t), 0, -cos(t))), .3); return .3 - k[3] if k[0] is not None else np.nan
    TT = np.linspace(-pi, pi, 73); YY = np.linspace(1.50, 1.72, 34); RT = np.array([[headr(t, y) for t in TT] for y in YY])
    for r_ in RT.T: g = ~np.isnan(r_); r_[~g] = np.interp(YY[~g], YY[g], r_[g]) if g.any() else .07
    low = YY < 1.595; RT[low] = RT[~low][:4].mean(0) * .5 + .5 * RT[low]; from scipy.ndimage import maximum_filter; R0_ = maximum_filter(RT, (2, 2), mode=('nearest', 'wrap')); RT = gaussian_filter(RT, (1.6, 1.4), mode=('nearest', 'wrap')); RT = np.maximum(RT, R0_ + .0005); RT = np.maximum(gaussian_filter(RT, (.8, .8), mode=('nearest', 'wrap')), R0_); nr = lambda t, y: float(map_coordinates(RT, [[(y - YY[0]) / (YY[1] - YY[0])], [(t + pi) / (TT[1] - TT[0])]], order=1, mode='nearest')[0])
    def ridges(L, seed):
        q = np.random.RandomState(seed); L = [(y, w, h, s, *q.uniform(0, 6.28, 3)) for y, w, h, s in L]
        def f(t, y):
            o = 0.
            for y0, w, h, s, a, b, c in L: yy = y0 + s * (sin(t + a) * .6 + sin(2 * t + b) * .35 + sin(5 * t + c) * .12); k = max(.15, 1 + .5 * sin(3 * t + b) + .35 * sin(7 * t + a)); d = (y - yy) / w; o += h * k * np.exp(-d * d)
            return o
        return f
    # 목 토시: 코 위까지 올린 얇은 천, 목에 겹겹이 처진다
    RG = [(1.540, .0075, .0090, .008), (1.560, .0070, .0085, .010), (1.580, .0070, .0070, .010), (1.600, .0060, .0050, .010), (1.619, .0050, .0032, .010)]; rd = ridges(RG, 5); topy = lambda t: 1.713 - .020 * (1 - cos(t)) * .5 - .010 * np.exp(-(t / .55) ** 2) * 0; ro = np.concatenate([np.linspace(1.516, 1.625, 25), np.linspace(1.634, 1.716, 10)])
    fl = lambda t, y: nr(t, y) + .0042 + .0085 * ss(1.625, 1.598, y) + .016 * ss(1.575, 1.515, y) + (.004 if y > 1.70 else 0) * 0
    V, F, uv = loft(ro, fl, 44, rd); hi = V[:, 1] > 1.70; V[hi, 1] -= np.clip(.012 * (1 - np.cos(np.arctan2(V[hi, 0], V[hi, 2] - cx[2]))), 0, .02)
    pgk = G.pad('gait', PH, .24, lambda p: (knit(p, 1.62, [(1.647, .004, 1.6, .014), (1.662, .004, 1.3, .012), (1.632, .004, 1.8, .012)], 9), p.stitch([(-.33, .088), (.33, .088)], 1.6), p.H.__iadd__(1.2 * np.exp(-((p.Y + 1.62 - 1.665 + np.abs(p.X) * .45) / .004) ** 2) * (np.abs(p.X) < .055))), sc=1.12); w1 = lambda V: (lambda k: (lambda g: (g.__setitem__((slice(None), B['head']), k), g.__setitem__((slice(None), B['neck']), (1 - k) * .75), g.__setitem__((slice(None), B['chest']), (1 - k) * .25), g)[3])(np.zeros((len(V), NK))))(ss(1.565, 1.64, V[:, 1])); add('gait', 'knit', V, F, uv - [0, 1.62], pgk, w1(V))
    # 목도리(셰마그): 굵게 두 겹, 앞에 늘어진 세모
    RS = [(1.516, .011, .017, .010), (1.541, .010, .019, .013), (1.565, .009, .016, .013), (1.587, .008, .010, .012), (1.603, .006, .005, .010)]; rs = ridges(RS, 12); fs = lambda t, y: nr(t, y) + .010 + .030 * ss(1.59, 1.50, y) + .012 * max(0, cos(t)) * ss(1.60, 1.53, y); V, F, uv = loft(np.linspace(1.488, 1.618, 28), fs, 48, rs); b_ = ss(1.52, 1.61, V[:, 1]) * ss(.4, -.8, np.cos(np.arctan2(V[:, 0], V[:, 2] - cx[2]))); V[:, 1] += .026 * b_; V[:, 2] -= .006 * b_; ca = np.cos(np.arctan2(V[:, 0], V[:, 2] - cx[2])); b2 = ss(.35, -.4, ca) * ss(1.575, 1.488, V[:, 1]); V[:, 1] += .050 * b2; V[:, 0] *= 1 - .30 * b2; V[:, 2] = cx[2] + (V[:, 2] - cx[2]) * (1 - .30 * b2)
    def p_sch(p, y0=1.555):
        a = p.X; g = lambda v, s, w: ss(w, w * .55, np.abs(((v / s) % 1) - .5) * s); X, Y = p.X + p.Y * .6, p.Y - p.X * .25; m = np.maximum(g(X, .0125, .0022), g(Y, .0125, .0022)) * (np.sin(X / .0021 * 6.28) * np.sin(Y / .0021 * 6.28) > -.55); p.T[...] = np.maximum(p.T, m * .9); p.A *= 1 + .10 * m
    def p_sc(p): knit(p, 1.555, [(1.53, .004, 1.6, .016), (1.553, .004, 1.6, .016), (1.576, .004, 1.4, .016), (1.594, .003, 1.2, .012)], 21, 1.4); p_sch(p)
    w2 = lambda V: (lambda k: (lambda g: (g.__setitem__((slice(None), B['head']), k * .4), g.__setitem__((slice(None), B['neck']), .6 * k + (1 - k) * .3), g.__setitem__((slice(None), B['chest']), (1 - k) * .7), g)[3])(np.zeros((len(V), NK))))(ss(1.50, 1.60, V[:, 1])); add('scarf', 'knit', V, F, uv - [0, 1.555], G.pad('scarf', PH, .17, p_sc, sc=1.15), w2(V))
    nx, ny = 14, 9; V = []; uv = []
    for j in range(ny):
        v = j / (ny - 1); y = 1.545 - .115 * v; hw = .080 * (1 - v ** 1.3 * .93)
        for i in range(nx): u = i / (nx - 1) * 2 - 1; x = u * hw; h_ = SHB.ray_cast(Vector((x, y, .4)), Vector((0, 0, -1)), .6)[0]; bz = (h_[2] if h_ is not None else .10) + .019; z = max(bz, G.zF(x, y) + .029 if y < 1.478 else -9) + .004 * sin(u * 5 + v * 2) * (1 - v * .5) - .012 * max(0, abs(u) - .8) / .2; V.append([x, y, z]); uv.append((x, (.5 - v) * .115))
    add('bib', 'knit', np.array(V), np.array([(j * nx + i, (j + 1) * nx + i, (j + 1) * nx + i + 1, j * nx + i + 1) for j in range(ny - 1) for i in range(nx - 1)]), np.array(uv), G.pad('bib', .20, .13, lambda p: (p_sch(p), p.cloth(1.6, 1.6), [p.H.__iadd__(2.2 * np.exp(-((p.X - x * (.6 + p.Y * 4)) / .006) ** 2)) for x in (-.06, -.03, .005, .035, .065)])), 'chest')
    # ══ 깃: 세운 깃
    a = np.linspace(9 * D, 351 * D, 33); prof = [(1.548, .012), (1.570, .009), (1.598, .008), (1.600, .010), (1.598, .0125), (1.560, .0165)]; V = []; uv = []; cu = np.cumsum([0] + [np.hypot(prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1]) for i in range(5)])
    for t in a:
        for (y, o), s in zip(prof, cu): t_ = (t + pi) % (2 * pi) - pi; r_ = nr(t_, max(y, 1.555)) + o + .004 * ss(1.56, 1.545, y) * 3; V.append([sin(t) * r_, y - .018 * max(0, cos(t)) + .008 * max(0, -cos(t)) * ss(1.56, 1.59, y), cx[2] - .004 + cos(t) * r_]); uv.append(((t - pi) * RU, s - cu[-1] / 2))
    F = np.array([(i * 6 + j, i * 6 + j + 1, (i + 1) * 6 + j + 1, (i + 1) * 6 + j) for i in range(32) for j in range(5)]); V = np.array(V); add('stand', 'shirt', V, F, np.array(uv), G.pad('collar', PH, .12, lambda p: (p.cloth(.6, .6), p.stitch([(-.35, .018), (.35, .018)], 1.2), p.stitch([(-.35, -.022), (.35, -.022)], 1.2)), sc=1.4), full(V, 'neck', .45, 'chest', .55))
    # ══ 붙임 주머니: 옷 겉에 덮어씌운다
    from mancloth import nrm as _n
    def drape(V, c0, ax, out, src, off=0.):
        """V.x 는 둘레, V.y 는 축을 따라. 축 ax 둘레의 옷 겉(껍질)에 얹는다"""
        ax = nz(ax); out = nz(out - ax * (np.asarray(out) @ ax)); sd = np.cross(ax, out); q = src - c0; h = q @ ax; m = np.abs(h) < np.ptp(V[:, 1]) / 2 + .01; k_ = np.arctan2(q[m] @ sd, q[m] @ out); r_ = np.hypot(q[m] @ sd, q[m] @ out); tr = cKDTree(np.stack([k_ * .08, h[m]], 1)); rm = np.median(r_[np.abs(k_) < .5]); X = []
        for x, y, z in V:
            t = x / rm; i = tr.query([t * .08, y], k=6)[1]; w = r_[i]; kz = float(np.clip(z / .004, 0, 1)); X.append(np.asarray(c0) + ax * y + (out * cos(t) + sd * sin(t)) * (np.median(w) * (1 - .6 * kz) + np.sort(w)[-2:].mean() * .6 * kz + z + off - .003 * (1 - kz)))
        return np.array(X)
    CW = near
    for k, sg in (('L', 1), ('R', -1)):
        a_, e_ = J[B['arm' + k]], J[B['fore' + k]]; d1 = nz(e_ - a_); src = CV[(CK == 0) & (CV[:, 0] * sg > .16)]; V, F, uv, sz = pillow(.086, .112, .0065, .010, .003, 7, 7, .002); c_ = a_ + d1 * .112; up = nz(np.array([sg * .75, .62, .12])); Q = drape(V, c_, -d1, up, src, -.0035); F_ = F
        def p_arm(p): p.cloth(.6, .8); p.frame(-.041, .041, -.053, .053, .009, col=1.15); m = p.box(-.043, .043, .024, .066, .004); p.raise_(m, 1.6, a=.98); p.frame(-.040, .040, .027, .064, .004, col=1.15); p.velcro(-.030, .030, -.040, .014, .003, .80); p.dome(.0, .032, .0045, 1.2, 1.)
        add('armp', 'shirt', Q, F_, uv, G.pad('armp', *(np.array(sz) + .004), p_arm), near(Q, 10))
        sA = src; cb = a_ + d1 * .205; q = (sA - cb) @ d1; m = np.abs(q) < .030; o1 = up - d1 * (up @ d1); o1 = nz(o1); s1 = np.cross(-d1, o1); f_ = hull_r(np.stack([(sA[m] - cb) @ s1, (sA[m] - cb) @ o1], 1), off=.0022); T_ = np.linspace(-pi, pi, 21); X = []; N = []
        for t in T_: X.append(cb + (s1 * sin(t) + o1 * cos(t)) * (f_(t) + .0030)); N.append(s1 * sin(t) + o1 * cos(t))
        V, F, uv, sz = strip(X, N, .052, .002, wd=d1, nw=3); add('band', 'band', V, F, uv, G.pad('band', *(np.array(sz) + .004), lambda p: (p.cloth(.5, .8), p.frame(-.024, .024, -.2, .2, .002, col=1.1))), near(V, 10))
        jt, jk = J[B['thigh' + k]], J[B['shin' + k]]; d2 = nz(jk - jt); src = CV[(CK == 1) & (CV[:, 0] * sg > .02)]; cc = jt + d2 * .245; V, F, uv, sz = pillow(.148, .190, .017, .014, .006, 8, 8, .009); Q = drape(V, cc, -d2, np.array([sg, 0, .10]), src, -.004)
        def p_car(p): p.cloth(1.5, 1.7); p.stitch([(-.035, -.11), (-.035, .11)], 1.4); p.stitch([(.035, -.11), (.035, .11)], 1.4); [p.H.__isub__(1.2 * p.line([(s * .040, -.11), (s * .040, .06)], .004)) for s in (1, -1)]; p.frame(-.070, .070, -.091, .091, .012, col=1.12)
        def p_cfl(p): p.cloth(.9, .9); p.frame(-.073, .073, -.028, .028, .006, col=1.15); p.frame(-.068, .068, -.024, .024, .006, col=1.15); [p.dome(x, -.012, .0055, 1.4, 1.) for x in (-.048, .048)]
        add('cargo', 'pants', Q, F, uv, G.pad('cargo', *(np.array(sz) + .004), p_car), near(Q, 10)); V, F, uv, sz = pillow(.154, .064, .006, .006, .002, 8, 3, .002); Q = drape(V + [0, .070, .0155], cc, -d2, np.array([sg, 0, .10]), src, 0.); add('cargo', 'pants', Q, F, uv, G.pad('cfl', *(np.array(sz) + .004), p_cfl), near(Q, 10))
    # ══ 군화
    RB = [((.038, .218), (.124, .226), .044), ((.038, .200), (.124, .207), .044), ((.036, .178), (.125, .186), .0445), ((.031, .152), (.128, .164), .0455), ((.024, .126), (.134, .144), .0465), ((.016, .102), (.141, .126), .0455), ((.009, .078), (.153, .112), .0455), ((.005, .055), (.168, .102), .045), ((.005, .036), (.184, .094), .0445), ((.012, .022), (.200, .086), .0455), ((.050, .018), (.214, .080), .047), ((.095, .018), (.228, .075), .0495), ((.140, .018), (.242, .071), .0505), ((.180, .018), (.256, .065), .0495), ((.215, .019), (.268, .058), .0455), ((.243, .020), (.279, .049), .037), ((.264, .022), (.287, .039), .024), ((.277, .025), (.290, .032), .010)]; n = 20; V = []; uv = []; s = 0.; pr = None; loc = []
    for bk, fr, w in RB:
        bk, fr = np.array(bk), np.array(fr); m = (bk + fr) / 2; h = (fr - bk) / 2; 
        if pr is not None: s += np.linalg.norm(m - pr) * .5 + np.linalg.norm(fr - pf) * .5
        pr, pf = m, fr
        for i in range(n + 1): t = 2 * pi * i / n - pi; c_, s_ = cos(t), sin(t); e_ = .82 if c_ > 0 or bk[1] > .06 else .58; cc_, ss_ = np.sign(c_) * abs(c_) ** e_, np.sign(s_) * abs(s_) ** e_; q = m + h * cc_; V.append([ss_ * w * (.94 + .06 * c_), q[1], q[0]]); uv.append((t / (2 * pi) * .30, .20 - s)); loc.append(ss_ * w)
    V = np.array(V); uv = np.array(uv); m = n + 1; F = np.array([(j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1) for j in range(len(RB) - 1) for i in range(n)]); uv[:, 1] -= (uv[:, 1].max() + uv[:, 1].min()) / 2; L_ = np.ptp(uv[:, 1])
    def boot3(p):
        """군화 그림 칸의 픽셀마다 발의 자리(옆, 높이, 앞뒤)"""
        px = np.stack([(p.X), (p.Y)], -1); T_, Bc = raster(np.stack([uv[:, 0] * 1000 / MMP + p.W / 2, p.H_ / 2 - uv[:, 1] * 1000 / MMP], 1), tris(F), p.W, p.H_); T_, Bc = grow(T_, T_, Bc, r=20); m = T_ >= 0; return np.where(m[..., None], np.einsum('hwc,hwck->hwk', Bc, V[tris(F)[np.maximum(T_, 0)]]), 9.), m
    def p_boot(p):
        q, m = boot3(p); x, y, z = q[..., 0], q[..., 1], q[..., 2]; fx = (p.X / .30) * 2 * pi; d = np.abs(p.X); vv = p.Y; p.H += .10 * p.nz(1.2) + .35 * p.nz(7); p.A *= 1 + .10 * p.nz(2) + .10 * p.nz(18)
        # 혀와 끈 자리: 앞 가운데
        ln = L_ / 2; ty = ss(-.03, -.015, vv + .015); th_ = d < .0165; tg = ss(.0175, .0155, d) * ss(-.045, -.035, vv); p.H -= 1.8 * tg; p.A *= 1 - .22 * tg; e = np.exp(-((d - .0185) / .0012) ** 2) * ss(-.045, -.035, vv); p.A *= 1 - .35 * e; [p.thread(d - o, vv * 1000, ss(-.045, -.035, vv)) if hasattr(p, 'thread') else None for o in ()]
        [p.stitch([(s * o, -.040), (s * o, .23)], 1.2) for s in (1, -1) for o in (.0225, .035)]
        for y_ in np.arange(-.032, .20, .0165): [p.dome(s * .029, y_, .0034, 1.2, 1.) for s in (1, -1)]
        # 앞코 덧댐, 뒤꿈치 덧댐, 목 둘레의 천
        toe = ss(-.100, -.106, vv + d * d * 6) ; p.H += .9 * toe; g = np.exp(-((vv + d * d * 6 + .103) / .0016) ** 2); p.A *= 1 - .3 * g; p.stitch([(-.09, -.112 - .0486), (-.05, -.112 - .015), (0, -.112), (.05, -.112 - .015), (.09, -.112 - .0486)], 1.1)
        heel = ss(.088, .092, np.abs(p.X)) * (y < .115) * (z < .09); p.H += .9 * heel; p.A *= 1 - .3 * np.exp(-((np.abs(p.X) - .090) / .0016) ** 2) * (y < .115) * (z < .1); cv = ss(.125, .130, y) * ss(.044, .048, d) * m; p.H -= .7 * cv; p.A *= 1 - .16 * cv; p.H += cv * .3 * np.sin(p.X / .0022 * 6.28) * np.sin(p.Y / .0022 * 6.28); top = ss(.214, .218, y); p.H += 1.6 * top; p.A *= 1 - .25 * np.exp(-((y - .214) / .002) ** 2)
        cr = np.exp(-((z - .205 + .004 * np.sin(x * 160)) / .0035) ** 2) + .8 * np.exp(-((z - .218 + .003 * np.sin(x * 130 + 1)) / .003) ** 2); cr *= (y > .05) * m; p.H -= 1.1 * cr; p.A *= 1 - .16 * cr; du = ss(.075, .025, y) * m; p.A *= 1 + du * .35 * np.clip(p.nz(6) * .5 + .6, 0, 1); p.R += .06
    pb = G.pad('boot', .312, L_ + .012, p_boot); OUT = np.array([(.000, .0), (.006, .020), (.020, .0315), (.050, .036), (.090, .0355), (.125, .039), (.160, .047), (.195, .0515), (.225, .0500), (.252, .043), (.275, .029), (.288, .013), (.2915, .0)]); S1 = np.concatenate([OUT, (OUT * [1, -1])[-2:0:-1]]); 
    def p_sole(p):
        p.T[...] = 1; p.A *= 1.15; u = p.X; v = p.Y; p.H += 1.6 * p.box(-1, 1, .008, .012, .0005) ; lug = (np.sin(u / .0165 * 2 * pi) > -.1) * ss(-.0035, -.0045, v); p.H += 2.6 * lug; p.A *= 1 - .45 * (1 - lug) * ss(-.0035, -.0045, v); p.A *= 1 - .3 * np.exp(-((v - .0075) / .001) ** 2); p.stitch([(-.5, .0135), (.5, .0135)], 1., 1.3); p.A *= 1 + .35 * np.clip(p.nz(8), 0, 1.5)
    ps_ = G.pad('sole', .78, .046, p_sole)
    for k, sg in (('L', 1), ('R', -1)):
        fj, tj = J[B['foot' + k]], J[B['toe' + k]]; yw = np.arctan2(sg * .055, 1.); R = np.array([[cos(yw), 0, sin(yw)], [0, 1, 0], [-sin(yw), 0, cos(yw)]]); og = np.array([fj[0] - sg * .004, 0, fj[2] - .074]); at = lambda V: V @ R.T + og; wb = lambda V: (lambda z, y: (lambda t, s_: (lambda g: (g.__setitem__((slice(None), B['toe' + k]), t), g.__setitem__((slice(None), B['shin' + k]), s_), g.__setitem__((slice(None), B['foot' + k]), 1 - t - s_), g)[3])(np.zeros((len(V), NK))))(ss(.195, .235, z) * (y < .12), ss(.105, .165, y)))(V[:, 2], V[:, 1]); mm = np.array([sg, 1, 1]); FF = F if sg > 0 else F[:, ::-1]
        G.add('boots', 'boot', at(V * mm), FF, uv, pb, wb(V))
        # 밑창
        N2 = len(S1); lv = [(.024, .985, .0225), (.022, 1.05, .0175), (.012, 1.045, -.0), (.010, 1.035, -.004), (.0, 1.02, -.0205)]; Vs = []; us = []; per = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([S1, S1[:1]]), axis=0), axis=1))]); cz_ = np.array([.145, 0.])
        for y, kx, vv in lv:
            for i in range(N2 + 1): p = S1[i % N2]; q = cz_ + (p - cz_) * [1 + (kx - 1) * .5, kx]; hz = q[0]; yy = y - (.006 * ss(.085, .100, hz) * ss(.145, .120, hz) * 0) + (.010 * ss(.245, .295, hz)) + (.004 if (y < .001 and .088 < hz < .125) else 0); Vs.append([q[1], yy, hz]); us.append((per[i] - per[-1] / 2, vv))
        nb = len(Vs); Vs += [[p[1] * 1.0, .0 + .010 * ss(.245, .295, p[0]), p[0]] for p in S1[:]]; us += [(0, -.015)] * N2; m2 = N2 + 1; Fs = [(j * m2 + i, j * m2 + i + 1, (j + 1) * m2 + i + 1, (j + 1) * m2 + i) for j in range(len(lv) - 1) for i in range(N2)]; Fs += [(nb + i, nb + i + 1, nb + (N2 - i - 1) % N2, nb + (N2 - i) % N2) for i in range(N2 // 2)]; Vs, Fs = np.array(Vs), np.array(Fs); Fs = Fs if sg < 0 else Fs[:, ::-1]; G.add('boots', 'boot', at(Vs * mm), Fs, np.array(us), ps_, wb(Vs)); Vt = np.array([[p[1] * .99, .0225 + .010 * ss(.245, .295, p[0]), p[0]] for p in S1]); Ft = np.array([(i, i + 1, (N2 - i - 1) % N2, (N2 - i) % N2) for i in range(N2 // 2)]); G.add('boots', 'boot', at(Vt * mm), Ft, np.zeros((N2, 2)) + [0, .0135], ps_, wb(Vt))
        # 끈: 앞을 가로지르는 도막
        fr = np.array([(a[1][0], a[1][1]) for a in RB]); t_ = np.linspace(3.2, 9.6, 8)
        for i, t in enumerate(t_):
            q = np.array([np.interp(t, range(len(fr)), fr[:, k_]) for k_ in (0, 1)]); q2 = np.array([np.interp(t + .55, range(len(fr)), fr[:, k_]) for k_ in (0, 1)]); w = np.interp(t, range(len(RB)), [a[2] for a in RB]); X = []
            for s_ in np.linspace(-1, 1, 5): e_ = (q if i % 2 else q2) * (1 - (s_ + 1) / 2) + (q2 if i % 2 else q) * (s_ + 1) / 2; X.append([s_ * .029, e_[1] + .0022 - .006 * s_ * s_, e_[0] + .0030 - .010 * s_ * s_])
            Vl, Fl, ul, _ = tubeuv(X, .0026, 5, up=(0, 1, .1)); G.add('boots', 'boot', at(Vl * mm), Fl if sg > 0 else Fl[:, ::-1], ul, blk, wb(Vl))
    # ══ 장갑
    H = np.load(f'{WD}/hands.npz'); bn = list(H['bones']); SC = 1.
    def hp(c, O): h0 = H['H' + c][bn.index('wrist')]; q = O - h0; return q @ H['k' + c], q @ H['d' + c], q @ H['n' + c]
    fk, fd, fn_ = hp('R', H['HR']); tk, td, tn = hp('R', H['TR']); fi = lambda f, j: bn.index(f'finger{f}-{j}')
    def glove_paint(back):
        def f(p):
            X, Y = (p.X, p.Y + .070); p.cloth(.35, .5); p.H += .16 * np.sin(X / .0021 * 6.28) * np.sin(Y / .0021 * 6.28)
            seg = [(np.array([fk[fi(a, j)], fd[fi(a, j)]]), np.array([tk[fi(a, j)], td[fi(a, j)]])) for a in range(1, 6) for j in (1, 2, 3)]; sh = lambda q: (q[0], q[1] - .070)
            if back:
                for a in range(2, 6):
                    k1 = np.array([fk[fi(a, 1)], fd[fi(a, 1)]]); u = nz(np.array([tk[fi(a, 1)], td[fi(a, 1)]]) - k1); r_ = np.hypot(X - k1[0], (Y - k1[1] + .002) * .82) / .0125; p.raise_(ss(1.05, .95, r_), 1.6, tint=1., rough=-.2); p.H += 2.2 * np.sqrt(np.clip(1 - r_ ** 2, 0, 1)); p.A *= 1 + .30 * ss(1, .8, r_)
                    for j in (1, 2):
                        a0 = np.array([fk[fi(a, j)], fd[fi(a, j)]]); a1 = np.array([tk[fi(a, j)], td[fi(a, j)]]); c0, c1 = a0 + (a1 - a0) * .42, a0 + (a1 - a0) * .82; w_ = p.line([sh(c0), sh(c1)], .0105); p.raise_(w_, 1.3, a=.80); [p.H.__isub__(.9 * np.exp(-(((X - q[0]) * u[0] + (Y - q[1]) * u[1]) / .0008) ** 2) * w_) for q in (c0 + (c1 - c0) * .25, c0 + (c1 - c0) * .75)]
                    s_ = np.array([u[1], -u[0]]); [p.stitch([sh(k1 + u * .012 + s_ * o), sh(np.array([tk[fi(a, 3)], td[fi(a, 3)]]) + s_ * o * .8)], .9, 1.3) for o in (.0085, -.0085)]
                g = p.box(-.030, .030, -.060, -.012, .010); p.raise_(g, 1.0, a=.86); p.frame(-.028, .028, -.058, -.014, .009, col=1.3); [p.H.__isub__(.8 * p.line([(x, -.055), (x, -.017)], .0014)) for x in (-.015, 0, .015)]
                p.web(-.06, .06, -.088, -.066, 1.6, tint=0., a=.9); p.velcro(-.004, .032, -.087, -.067, .003, .75); p.H += 1.4 * p.box(-.1, .1, -.104, -.098, .001)
            else:
                g = ss(-.082, -.078, p.Y); p.raise_(g, .8, a=.72, rough=-.10); p.H += .4 * p.nz(3) * g; [p.stitch([sh(np.array([fk[fi(a, 1)], fd[fi(a, 1)] - .012])), sh(np.array([tk[fi(a, 3)], td[fi(a, 3)]]))], .8, 1.4) for a in range(2, 6)]; p.velcro(-.022, .022, -.060, -.030, .008, .9); p.web(-.06, .06, -.1, -.084, 1.4, tint=0., a=.9)
        return f
    gp = [G.pad('glob', .165, .285, glove_paint(True)), G.pad('glop', .165, .285, glove_paint(False))]
    for c in 'LR':
        V, F, W_, O = H['V' + c], H['F' + c], H['W' + c], H['O' + c]; k_, d_, n_ = hp(c, O); nn = nrm(O, F); vol = ((O - O.mean(0)) * nn).sum(); nn = nn if vol > 0 else -nn; nk = nn @ H['n' + c]; Np = nrm(V, F); Np = Np if ((V - V.mean(0)) * Np).sum() > 0 else -Np; own = W_[:, B['hand' + c]]; V = V + Np * (.0012 + .0022 * ss(.02, -.05, d_))[:, None]; keep = d_[F].min(1) > -.072; F = F[keep]; bk = nk[F].mean(1) < .12
        cu = d_ < -.030; 
        for side, pd in ((bk, gp[0]), (~bk, gp[1])):
            f = F[side]; u_ = np.stack([k_, d_ - .070], 1); q, i = np.unique(f, return_inverse=True); v, t, uu = decim_uv(V[q], i.reshape(-1, 4), u_[f], .44); t, uu, sc = split(t, uu); v = v[sc]; j = cKDTree(V).query(v)[1]; vn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); 
            if ((vn * Np[j[t[:, 0]]]).sum(1)).mean() < 0: t = t[:, ::-1]
            G.add('glove', 'glove', v, t, uu, pd, W_[j]); G.P['glove'][-1]['N'] = Np[j]
    G.w = {k: v for k, v in locals().items() if k != 'G'}; import manstory; manstory.more(G)
