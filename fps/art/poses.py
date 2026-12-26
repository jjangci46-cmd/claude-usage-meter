"""총마다 손 자세를 만든다. 총 모형 표면에 손바닥을 대고 손가락을 닿을 때까지 굽힌다
python poses.py make m4,ak         → fps/data/w/poses.json 에 합친다
python poses.py show ak 이름 자세,자세 [방위,높이]   → $W/pose_이름.png   (환경 N 표본수)"""
import sys, os, json, numpy as np; from math import radians
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); W = os.environ.get('W', '/tmp/claude-0/s/027124233555/scratchpad/guns'); ROOT = os.path.dirname(A)
from hand import Hand, rot, nz; from grip90 import Field, fit; import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
C = np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float); a3 = lambda *v: np.array(v, float); X, Y, Z = np.eye(3)


def tree(V, F):
    T = BVHTree.FromPolygons([tuple(p) for p in V], [list(map(int, f)) for f in F])
    def hit(P):
        o = np.empty(len(P))
        for i, p in enumerate(P): p = Vector(p); c, n, _, d = T.find_nearest(p); o[i] = d if d > 13 or (p - c).dot(n) >= 0 else -d
        return o
    return hit
def both(*H): return lambda P: np.min([h(P) for h in H], 0)


def close(h, hit, fingers, gap, lim=((1.45, 1.75, 1.15),) * 5, step=radians(2.)):
    """마디마다 닿을 때까지 굽힌다. 이미 닿아 있으면 더 파고들지 않는 동안은 계속 굽힌다"""
    b = h.bones.index; own = np.argmax(h.W, 1)
    for f in fingers:
        for k in (1, 2, 3):
            i = b(f'finger{f}-{k}'); seg = [b(f'finger{f}-{j}') for j in range(k, 4)]; m = np.isin(own, seg if k == 3 else seg[:2] if k == 1 else seg[:1]); last = hit(h.skin()[m]).min(); floor = min(gap, last - .9)                      # 스치는 정도는 봐준다
            while h.ang[i, 0] < lim[f - 1][k - 1]:
                h.ang[i, 0] += step; q = hit(h.skin()[m]).min()
                if q < floor and q < last - .02: h.ang[i, 0] -= step; break
                last = q
    return h
Hand.close = close


class Gun:
    def __init__(s, gid):
        import importlib.util
        s.id = gid; q = importlib.util.spec_from_file_location('g_' + gid, f'{A}/guns/{gid}.py'); sys.path.insert(0, f'{A}/guns'); s.M = importlib.util.module_from_spec(q); q.loader.exec_module(s.M); sys.path.pop(0); bpy.ops.wm.open_mainfile(filepath=f'{W}/{gid}.blend'); s.O = {o.name[4:].split('.')[0]: o for o in bpy.data.objects if o.type == 'MESH' and '|' in o.name}; s.S = {k: a3(-v[0], v[1], v[2]) for k, v in getattr(s.M, 'SOCKETS', {}).items()}; s.D = dict(getattr(s.M, 'DEFAULT', {})); s.act = dict(m4='ar', scar='ar', p90='p90', ak='ak', mp5='mp5', m870='pump', m24='bolt', m249='lmg', svd='ak', m1014='semi', mgl='mgl', python='rev', m82='ak', uzi='mp5', aug='mp5', bull='mp5', dbl='brk', lever='lever').get(gid, 'pistol'); s.mem = {}
    def mesh(s, names, at=(0, 0, 0)):
        V, F, n = [], [], 0
        for k in names:
            o = s.O[k]; q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', q); V.append(q.reshape(-1, 3) + at); F += [[i + n for i in p.vertices] for p in o.data.polygons]; n += len(V[-1])
        return np.concatenate(V), F
    def names(s, skip=('rounds', 'dust'), **kw):
        D = {**s.D, **kw}; K = {'body'} | {f'{a}/{b}' for a, b in D.items() if b}; return [k for k in s.O if k.split('|')[0] in K and k.split('|')[1] not in skip]
    def hit(s, only=None, skip=(), **kw):
        n = [k for k in (only or s.names(**kw)) if k.split('|')[0].split('/')[0] not in skip]; key = str(n); s.mem.setdefault(key, None)
        if s.mem[key] is None: s.mem[key] = tree(*s.mesh(n))
        return s.mem[key]
    def field(s, c, r=(150, 100, 115), only=None, extra=(), skip=(), **kw):
        """c 둘레의 거리판. extra 는 함께 볼 다른 물건 [(점, 면)]"""
        n = [k for k in (only or s.names(**kw)) if k.split('|')[0].split('/')[0] not in skip]; key = str((n, np.round(c, 1).tolist(), r)); F = s.mem.get(key) or s.mem.setdefault(key, Field([s.mesh(n)], np.array(c) - r, np.array(c) + r)); return F.union(Field(list(extra), np.array(c) - r, np.array(c) + r)) if extra else F
    def pick(s, k, ax, sg, th=5.):
        """부품에서 한쪽으로 가장 튀어나온 끝의 가운데"""
        V, _ = s.mesh([k]); q = V[:, ax] * sg; m = q > q.max() - th; return (V[m].min(0) + V[m].max(0)) / 2


def strip(P, w=5.):
    """옆모습 (m, z) 을 반폭 w 로 두껍게 한 벽. 레버의 고리에서 손가락이 감는 위쪽 띠"""
    k = len(P); return tree(np.array([(-m, y, z) for y in (-w, w) for m, z in P], float), [list(range(k)), list(range(2 * k - 1, k - 1, -1))] + [[i, i + k, (i + 1) % k + k, (i + 1) % k] for i in range(k)])
def near(VF, G, E):
    """손잡이 둘레의 면만 (개머리판에 손이 걸리지 않게)"""
    V, F = VF; a = nz(G - E); L = np.linalg.norm(G - E); c = np.array([V[list(f)].mean(0) for f in F]); t = (c - E) @ a; d = np.linalg.norm((c - E) - np.outer(t, a), axis=1); return tree(V, [f for f, k in zip(F, (t > -6) & (t < L + 10) & (d < 42)) if k])


PALM = lambda h: np.isin(np.argmax(h.W, 1), [h.bones.index(b) for b in ('wrist', 'metacarpal1', 'metacarpal2', 'metacarpal3', 'metacarpal4', 'finger1-1')])
FLAT = lambda h: np.isin(np.argmax(h.W, 1), [h.bones.index(b) for b in ('wrist', 'metacarpal2', 'metacarpal3', 'metacarpal4')])      # 엄지 뿌리를 뺀 손바닥
def press(h, hit, at, d, n, arm, way, gap=1.4, far=60., mask=None):
    """손바닥이 표면에 닿을 때까지 way 쪽으로 민다"""
    way = nz(np.array(way, float)); m = PALM(h) if mask is None else mask(h); at = np.array(at, float); f = lambda t: (h.place(at + way * t, d, n, arm), hit(h.skin()[m]).min())[1]; t = -far
    while t < far and f(t + 4) >= gap: t += 4
    for s in (2, 1, .5):
        if f(t + s) >= gap: t += s
    f(t); return t


def gather(h, k):
    """벌어진 가운뎃손가락과 새끼손가락을 약손가락 쪽으로 모은다"""
    c = h.pad(4)[0]
    for f in (3, 5): i = h.bones.index(f'finger{f}-1'); q = []; [(h.ang.__setitem__((i, 1), v), q.append((np.linalg.norm(h.pad(f)[0] - c), v))) for v in (-k, k)]; h.ang[i, 1] = min(q)[1]
def grip(side, hit, G, E, thumb=19.5, turn=-9, roll=4, back=66., low=20., out=18.5, arm=(-.80, -.36, -.48), fingers=(3, 4, 5), th=(17., 20.), only=None, up=None, rise=0., pinch=0.):
    """권총손잡이를 감싼다. G 손잡이 윗부분, E 아랫부분. up 은 곧은 개머리판처럼 손잡이가 누웠을 때 손이 서는 쪽"""
    e = -1 if side == 'R' else 1; a = nz(G - E) if up is None else nz(up); f = nz(np.cross(Y, a)); f = f if f[0] > 0 else -f; h = Hand(side); q = rot(a, radians(turn * -e)); f0 = q @ f; n0 = rot(f0, radians(roll * -e)) @ (q @ (Y * -e)); ar = a3(arm[0], arm[1] * -e, arm[2]); src = only or hit; best = None
    for o in (out, out + 4, out + 8, out + 12) if up is None else ():                                                    # 손바닥이 옆면에 걸리면 조금씩 비켜서 다시 민다
        at = G - f * back + Y * e * o - a * low; t = press(h, src, at, f0, n0, ar, f0, gap=.4, far=44.)
        if best is None or t > best[0] + 6: best = (t, at, o)
        if t > -16: break
    if up is not None: way = -Y * e; o = 0; at = G - f * back + Z * rise; t = press(h, hit, at, f0, n0, ar, way, gap=-1.2, far=70.); h.place(at + way * t, f0, n0, ar)               # 누운 손잡이: 높이를 정하고 옆에서 붙인다
    else: t, at, o = best; h.place(at + f0 * min(t, 14), f0, n0, ar)
    print('  손잡이', side, '밀기', round(t, 1), '옆', o, '파고듦', round(hit(h.skin()).min(), 1)); pinch and gather(h, pinch); h.close(hit, fingers, 1.5); h.reach(1, G + f * th[0] - Y * e * thumb + a * th[1], f * .97 + Y * e * -.05, hit, x0=(.1, .1, .2, 0.), hi=(.7, .7, .7, .5), k=10.); return h


def cup(hit, H, zc, d=(.93, -.36, .06), n=(-.36, -.93, .02), off=(-52, 66, -86), arm=(-.74, .42, -.52), th=(38, 24, -36), away=(.95, -.1, .25), way=(0, -.62, .78)):
    """앞덮개를 왼쪽 아래에서 받쳐 쥔다. H 받치는 자리, zc 덮개 가운데 높이"""
    h = Hand('L'); c = a3(H[0], 0, zc); t = press(h, hit, c + off, d, n, arm, way); u = a3(*way) * t; print('  덮개', H.round(0), '밀기', round(t, 1)); h.close(hit, (2, 3, 4, 5), 1.5); h.reach(1, c + th + u * .8, away, hit, x0=(.1, .1, .2, 0.), hi=(.8, .8, .8, .6), k=8.); return h


def dense(V, F, s=7.):
    """긴 면에는 점이 드물다. 모서리를 따라 점을 채운다"""
    E = np.array(sorted({(min(a, b), max(a, b)) for f in F for a, b in zip(f, list(f[1:]) + [f[0]])})); A, B = V[E[:, 0]], V[E[:, 1]]; n = np.maximum(1, np.ceil(np.linalg.norm(B - A, axis=1) / s)).astype(int); i = np.repeat(np.arange(len(n)), n); t = (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)) / n[i]; return A[i] + (B[i] - A[i]) * t[:, None]
def forend(hit, V, x, d=(.40, -.90, .16), n=(.02, .14, .99), arm=(-.68, .44, -.58), reach_=94., far=26., over=None, gap=.6, slim=False):
    """덮개를 밑에서 받쳐 쥔다: 손바닥이 위를 보고, 네 손가락은 오른쪽 옆을 감아 올라가고, 엄지는 왼쪽 옆에 붙어 앞을 본다. V 는 덮개의 점들, x 는 받치는 자리"""
    m = np.abs(V[:, 0] - x) < 22; q = V[m]; core = q[np.abs(q[:, 1]) < 40]; zb = np.percentile(core[:, 2], 2); low = core[core[:, 2] < zb + 46]; yl, yr = np.percentile(low[:, 1], 98), np.percentile(low[:, 1], 2); zt = np.percentile(core[:, 2], 97); d = nz(a3(*d)); best = None
    th = (a3(x + 34, yl + 7.5, zb + min(30, (zt - zb) * .55)), (.97, -.04, .16)); thumb = lambda h: h.reach(1, *th, hit, x0=(.1, .1, .2, 0.), hi=(.8, .8, .8, .6), k=9.); side = [d] if over is not None and not slim else [nz(a3(*q)) for q in ((.58, -.79, .18),)]
    for d in side:                                                                                 # 손을 앞으로 틀수록 엄지 뿌리가 옆면에 붙는다. 엄지와 총 사이가 가장 덜 뜨는 각을 고른다
        for r in ((reach_ - 14, reach_ - 7, reach_, reach_ + 7) if over is not None and not slim else (reach_ - 35, reach_ - 14)):                       # 손가락 뿌리가 오른쪽 아래 모서리에 오게. 조금씩 옮겨 보며 제일 잘 감기는 자리를 고른다
            h = Hand('L'); at = a3(x + 6, yr + 2, zb - 14) - d * r; press(h, hit, at, d, n, arm, (0, 0, 1), gap=gap, far=far); h.close(hit, (2, 3, 4, 5), 1.0); P = h.skin(); own = np.argmax(h.W, 1); tip = [hit(P[own == h.bones.index(f'finger{f}-3')]).min() for f in (2, 3, 4, 5)]; up = np.mean([P[own == h.bones.index(f'finger{f}-3')][:, 2].mean() for f in (2, 3, 4)]) - zb; pen = min(0, hit(P).min() + 2.5); up = up if over is None else min(up, zt - zb + over) - max(0, up - (zt - zb) - over) * 2; s = up * .6 - sum(max(0, t - 3) for t in tip) * 1.6 + pen * 6; web = 0
            if over is None or slim: thumb(h); Q = h.skin(); web = np.clip(np.sort(hit(Q[np.isin(own, [h.bones.index('finger1-1'), h.bones.index('finger1-2')])]))[:60], 0, 40).mean(); s -= web * float(os.environ.get("WEB", 2.4))
            if best is None or s > best[0]: best = (s, snap(h), tip, up, r, web, d)
    h = back(best[1]); print('  받침', round(x), '점수', round(best[0], 1), '손끝', np.round(best[2], 1), '올라감', round(best[3], 1), '거리', best[4], '폭', round(yl - yr), '높이', round(zt - zb), '엄지 틈', round(float(best[5]), 1), '방향', best[6].round(2)); over is not None and not slim and thumb(h); return h


def march(F, z, x0, sg, y=0., far=170.):
    """x0 에서 sg 쪽으로 가며 처음 겉에 닿는 x"""
    X_ = x0 + sg * np.arange(0, far, .8); q = F(np.stack([X_, np.full(len(X_), y), np.full(len(X_), z)], 1)); i = np.nonzero(q < .6)[0]; return X_[i[0]] if len(i) else None
def under(G):
    h = Hand('R'); d = nz(a3(.86, .34, .38)); h.place(G + (6, -29, -18) - d * 119, d, (-.35, .93, .0), (-.62, -.40, -.68)); i = h.bones.index; [h.ang.__setitem__((i(f'finger{f}-{k}'), 0), v) for f in (3, 4, 5) for k, v in ((1, .5), (2, 1.1), (3, .6))]; return h
def right(g, h, G, E, T, side, st, kw):
    """오른손을 다듬는다: 손아귀를 손잡이 목에 바짝 올리고 세 손가락이 앞을 감는다. 방아쇠에 건 자세와 살짝 뗀 자세를 돌려준다"""
    c = (G + E) / 2 + (8, 0, 22); F = g.field(c, (125, 85, 105), **kw); i = h.bones.index; h.ang[i('finger2-1')] = (radians(12), 0, 0); a = nz(G - E); f = nz(np.cross(Y, a)); f = f if f[0] > 0 else -f; ox = (8.5, 1.5, -5) if side else (9.5, 1.5, -7)
    if side:
        B = [(march(F, z, G[0] - 75, 1), z) for z in np.arange(G[2] + 4, min(G[2] + 48, -2, g.S['irons'][2] - 46), 2.)]; B = [b for b in B if b[0] is not None]; tg = max(B); P = dict(pins=(('web', a3(tg[0] - 5, 2, tg[1] - 1), 1.6),), zones=dict(mid=.8, thenar=.5), thumb=(a3(T[0] - 22, 24., min(T[2] + 22, -13)), (.98, -.10, .12), 2.2), arm=(-.84, -.16, -.50), low=tg[1] - 27, turn=4., move=.06, it=80)
    else:
        B = [(march(F, z, G[0] - 34, 1, far=60.), z) for z in np.arange(G[2] - 34, min(G[2] + 40, 4), 2.) if F(np.array([[G[0] - 34, 0, z]]))[0] > 4]; B = [b for b in B if b[0] is not None]; tg = max(B[-6:]) if B else None; P = dict(zones=dict(mid=.9, thenar=.5, **({} if tg else dict(web=.8))), thumb=(G + f * 20 + Y * 21 + a * 10, f * .97 - Y * .10 - a * .10, 1.), pins=(('web', a3(tg[0] - 6, 1, tg[1] - 9), 1.),) if tg else (), turn=4., pen=2.4, it=70, fore=95. if g.act in ('pump', 'semi') and st != 'grip' else 0., arm=(-.60, -.42, -.68)); print('  목', tg)
    fit(h, F, touch=(3, 4, 5), tips={2: (T + ox, (.15, .97, -.05), 1.6)}, **P); fire = snap(h); fit(h, F, touch=(), zones={}, tips={2: (T + ((17, 5, -3) if side else (19, 5.5, -3)), (.45, .89, .0), 1.6)}, hold=(1, 3, 4, 5), still=True, it=25, say=False); return fire, snap(h)
def left(g, r, G, E, T):
    """권총의 왼손: 오른손가락 위를 비스듬히 감고 두 엄지가 나란히 앞을 본다"""
    c = (G + E) / 2 + (8, 0, 22); F0 = g.field(c, (125, 85, 105)); F = F0.union(Field([(r.skin(), r.F)], c - (125, 85, 105), c + (125, 85, 105))); q = F0(np.stack([np.full(60, T[0] + 6), np.zeros(60), T[2] - 50 + np.arange(60.)], 1)); bot = T[2] - 50 + np.nonzero(q < .6)[0][0]; h = Hand('L'); i = h.bones.index; ph = radians(28); d = nz(a3(np.cos(ph), .0, -np.sin(ph))); rv = g.act == 'rev'; h.place(a3(T[0] - (22 if rv else 8), 50, bot - (22 if rv else 45)) - d * 112, d, a3(.06, -.97, -.02), (-.70, .30, -.65))
    for f in (2, 3, 4, 5):
        for k, v in ((1, .85), (2, 1.0), (3, .6)): h.ang[i(f'finger{f}-{k}'), 0] = v
    h.ang[i('finger1-1')] = (-.44, 0, 0); h.ang[i('finger1-2'), 0] = h.ang[i('finger1-3'), 0] = 0; K = dict(touch=(2, 3, 4, 5), thumb=(a3(T[0] + 30, 27., T[2] + 6), (.99, .0, .03), 3.6), arm=(-.80, .26, -.54), pen=2.2); print('  방아쇠울 바닥', bot); fit(h, F, zones=dict(heel=.6, mid=.6), still=True, keep=.5, it=40, **K); return fit(h, F, zones=dict(heel=2.6, thenar=1.2, mid=.6, pad=.5), move=.08, turn=6., keep=.6, it=80, **K)                 # 왼손 뒤꿈치가 손잡이의 빈 옆면을 메운다
def tidy(g, h, c, touch=(2, 3, 4, 5), r=(150, 100, 115), only=None, extra=(), skip=(), kw={}, **P):
    """왼손의 나머지 자세를 다듬는다. 엄지는 첫 자세가 바라보던 곳을 지킨다"""
    p, v = h.pad(1); P = {**dict(zones=dict(mid=1., pad=.7, thenar=.3), thumb=(p, v, .5), move=.10, turn=9., pen=2.), **P}; return fit(h, g.field(np.array(c, float), r, only=only, extra=extra, skip=skip, **kw), touch=touch, **P)


def poses(g):
    """{'L': {이름: 손}, 'R': {...}}"""
    L, R = {}, {}; S, i = g.S, g.id
    if i in ('attach', 'nades'): return special(g)
    G, E, T = S.get('grip'), S.get('gripend'), S['trigger']; side = g.act in ('pistol', 'rev'); stocks = [k.split('/')[1].split('|')[0] for k in g.O if k.startswith('stock/') and k.endswith('|main')]; vary = {st: (S[f'stock/{st}:grip'], S[f'stock/{st}:gripend']) for st in stocks if f'stock/{st}:grip' in S}                 # 개머리판마다 손잡이가 다를 때
    for st in (vary or [None]):
        kw = dict(stock=st) if st else {}; h_ = g.hit(**kw); hg = both(g.hit(only=[k for k in g.names(**kw) if k != 'body|lever']), strip(g.M.TOPS)) if g.act == 'lever' else h_; g0, e0 = vary[st] if st else (G, E); slope = nz(g0 - e0)[2]; o = dict(turn=-9, roll=4) if slope > .8 else dict(turn=-6, roll=10, low=8., back=60.); o = dict(turn=2, roll=8, back=112., rise=-12., pinch=.20, up=nz(g0 - e0) + Z * 1.25) if g.act == 'lever' else dict(turn=2, roll=8, back=153., rise=-30., pinch=.10, up=nz(g0 - e0) + Z * 2.) if slope < .5 else o; h = grip('R', hg, g0, e0, only=near(g.mesh([k for k in g.names(**kw) if k.startswith('body|main') or ((st or i == 'svd') and k.startswith('stock/'))]), g0, e0), **({**o, 'th': (22., 26.), 'thumb': 17., 'arm': (-.60, -.20, -.77)} if side else o)); p = f'{i}/{st}' if st else i
        if g.act in ('pump', 'semi') and st != 'grip' and slope > .8: h = under(g0)               # 손잡이 바로 뒤가 개머리판이라 오른쪽 아래에서 들어와 감는다
        if g.act == 'lever': f = 2; k = h.bones.index('finger2-1'); h.ang[k] = (radians(10), 0, 0); h.reach(2, T + (9.5, 1.5, -7), (.12, .98, -.05), h_, gap=.6); R[p + ':fire'] = snap(h); h.reach(2, T + (19, 5.5, -3), (.45, .89, .0), h_, gap=.6); R[p + ':hold'] = snap(h); g.right = h
        else: R[p + ':fire'], R[p + ':hold'] = right(g, h, g0, e0, T, side, st, kw); g.right = back(R[p + ':fire'])
        if g.act == 'lever' and i + ':lever' not in R:                                             # 고리를 꺾을 때: 세 손가락은 고리에 두고 엄지는 옆으로 푼다
            f = nz(a3(g0[0] - e0[0], 0, g0[2] - e0[2])); h.reach(1, g0 + f * 18 - Y * 34 - Z * 8, f, h_, x0=(0, .1, .1, 0.), hi=(.4, .4, .4, .6), k=10.); R[i + ':lever'] = snap(h)
    if side:                                                                                       # 권총: 오른손 위에 왼손을 겹친다
        L[i + ':hold'] = snap(left(g, g.right, G, E, T))
    else:
        for k in [k for k in S if k.endswith(':hold') and k.startswith('front/')]:
            fr = k.split('/')[1].split(':')[0]; H = S[k]
            if f'front/{fr}:grip' in S:                                                              # 앞에 따로 있는 굽은 손잡이: 왼쪽 뒤에서 들어와 앞을 감는다
                c = (S[f'front/{fr}:grip'] + S[f'front/{fr}:gripend']) / 2; h = Hand('L'); d = nz(a3(.92, -.24, -.18)); h.place(c + (-6, 32, 2) - d * 112, d, (.14, -.97, .0), (-.74, .42, -.52)); q = h.bones.index; [h.ang.__setitem__((q(f'finger{f}-{k}'), 0), v) for f in (2, 3, 4, 5) for k, v in ((1, .7), (2, .9), (3, .5))]; L[f'{i}/{fr}:hold'] = snap(tidy(g, h, c, r=(130, 100, 105), kw=dict(front=fr), skip=('mag',), arm=(-.74, .42, -.52), thumb=(c + (18, 22, 26), (.95, -.15, .25), .5), it=80)); continue
            V, _ = g.mesh([q for q in g.names(front=fr) if q.startswith(('front/', 'body|pump'))]); m = np.abs(V[:, 0] - H[0]) < 14; zt = np.percentile(V[m][:, 2], 96) if m.any() else H[2] + 58; zc = max(H[2] + 20, min((H[2] + zt) / 2, H[2] + 29)); up = dict(d=(.94, -.30, .16), n=(-.20, -.40, .89), off=(-58, 34, -96), arm=(-.80, .34, -.50), th=(34, 26, -8), way=(0, 0, 1)) if g.act in ('bolt', 'lever') else {}; h = cup(g.hit(front=fr), H, zc, **(up | (dict(off=(-58, 50, -96), th=(34, 22, -4)) if g.act == 'lever' else {}))) if up else forend(g.hit(front=fr), dense(*g.mesh([q for q in g.names(front=fr) if not q.startswith('mag/')])), H[0], **(dict(reach_=119., over=-2., gap=1.5, slim=True) if g.act == 'lever' else dict(reach_=112.) if g.act == 'brk' else {})); L[f'{i}/{fr}:hold'] = snap(tidy(g, h, H + (6, 0, 14), kw=dict(front=fr), skip=('mag',)))
        for k in [k for k in S if k.endswith(':hold') and k.startswith('stock/')]: st = k.split('/')[1].split(':')[0]; H = S[k]; h = forend(g.hit(stock=st), dense(*g.mesh([q for q in g.names(stock=st) if not q.startswith('mag/')])), H[0]); L[f'{i}/{st}:sup'] = snap(tidy(g, h, H + (6, 0, 14), kw=dict(stock=st), skip=('mag',)))
    M = S.get('maggrab')
    if M is not None and g.act not in ('pump', 'semi', 'mgl', 'brk', 'lever'):
        mg = [k for k in g.names() if k.startswith('mag/')]; mh = g.hit(only=mg); h = Hand('L')
        if side or i == 'uzi': press(h, mh, M + (-8, 26, -92), (.10, -.12, .98), (.05, -.98, -.12), (-.62, .30, -.74), (0, -.3, 1)); h.close(mh, (2, 3, 4, 5), 1.5); h.reach(1, M + (-14, -4, -2), (.2, -.3, .9), mh, x0=(.1, .2, .2, 0.), hi=(.8, .8, .8, .6), k=5.)
        elif g.act == 'lmg': press(h, mh, M + (-20, 70, -100), (.55, -.30, .78), (.10, -.93, .36), (-.66, .36, -.66), (0, -1, .15)); h.close(mh, (2, 3, 4, 5), 1.5); h.reach(1, M + (-40, 40, -10), (.1, -.3, .95), mh, x0=(.1, .2, .2, 0.), hi=(.8, .8, .8, .6), k=5.)
        elif g.act == 'p90': press(h, mh, M + (-34, 52, 44), (.62, -.62, -.25), (.10, -.25, -.96), (-.62, .55, -.50), (0, -.2, -1)); h.close(mh, (2, 3, 4, 5), 1.5); h.reach(1, M + (-6, 20, -6), (.7, -.4, -.4), mh, x0=(.1, .2, .2, 0.), hi=(.8, .8, .8, .6), k=5.)
        else: press(h, mh, M + (3, 44, -86), (.42, -.10, .90), (.05, -1., -.10), (-.62, .36, -.70), (0, -1, 0)); h.close(mh, (2, 3, 4, 5), 1.5); h.reach(1, M + (-13, 6, -18), (.1, -.3, .95), mh, x0=(.1, .2, .2, 0.), hi=(.8, .8, .8, .6), k=5.)
        L[i + ':mag'] = snap(tidy(g, h, M, only=mg, r=(120, 100, 130), touch=(1, 2, 3, 4, 5), zones=dict(mid=.8, pad=1.), it=45))
    def rest(h, a=.35): [h.ang.__setitem__((h.bones.index(f'finger{f}-{k}'), 0), a) for f in range(2, 6) for k in (1, 2)]; h.ang[h.bones.index('finger1-2'), 0] = .3; return h
    def fist(h, L): [h.ang.__setitem__((h.bones.index(f'finger{f}-{k}'), 0), v) for f in L for k, v in ((1, 1.35), (2, 1.6), (3, .9))]; h.ang[h.bones.index('finger1-1'), 0] = .35; h.ang[h.bones.index('finger1-2'), 0] = .5; h.ang[h.bones.index('finger1-3'), 0] = .4; return h
    if g.act == 'ak': K = g.pick('body|bolt', 1, -1); g.K = K; h = rest(Hand('L'), .15); h.place(K + (24, 82, -78), (-.05, -.76, .64), (-.98, -.05, -.10), (-.55, .60, -.58)); fist(h, (4, 5)); h.close(g.hit(), (2, 3), 1.0, lim=((.6, .9, .6),) * 5); L[i + ':rack'] = snap(h)
    if g.act == 'ar' and i != 'm4': h = Hand('L'); [h.ang.__setitem__((h.bones.index(f'finger{f}-{k}'), 0), v) for f in range(2, 6) for k, v in ((1, .15), (2, .25), (3, .1))]; h.place(T + (-41, 82, -6), (.80, -.50, .33), (-.35, -.93, -.05), (-.70, .45, -.55)); L[i + ':slap'] = snap(h)
    if i == 'uzi': K = a3(-194, 0, 44); h = rest(Hand('L'), .15); h.place(K + (25, 112, 3), (-.04, -.99, -.05), (-.97, .04, -.24), (-.55, .62, -.56)); fist(h, (4, 5)); h.close(g.hit(), (2, 3), 1.0, lim=((.5, .8, .6),) * 5); L[i + ':rack'] = snap(h)                 # 위에 달린 장전 손잡이를 앞에서 건다
    elif g.act in ('mp5', 'p90'): K = g.pick('body|charge', 1, 1); g.K = K; h = rest(Hand('L'), .2); h.place(K + (20, 82, -34), (-.06, -.94, .34), (-.98, .06, -.05), (-.55, .62, -.56)); fist(h, (4, 5)); h.close(g.hit(), (2, 3), 1.0, lim=((.8, 1.0, .7),) * 5); L[i + ':rack'] = snap(h)
    if g.act == 'pistol':
        V, _ = g.mesh(['body|bolt']); K = a3(V[:, 0].min() + 26, 0, V[:, 2].max()); h = Hand('L'); press(h, g.hit(), K + (-6, 66, 30), (.22, -.96, -.06), (.02, -.10, -.99), (-.58, .62, -.52), (0, -.05, -1)); h.close(g.hit(), (2, 3, 4, 5), 1.2); h.reach(1, K + (6, 17, -14), (.5, -.6, -.6), g.hit(), x0=(.1, .1, .2, 0.), hi=(.8, .8, .8, .6), k=5.); L[i + ':rackp'] = snap(tidy(g, h, K, r=(110, 100, 100), touch=(1, 2, 3, 4, 5), zones=dict(pad=1., mid=.3), it=45))
    if g.act == 'rev':                                                                             # 왼손으로 틀을 받치고 엄지로 통을 민다
        c = S['cylrear'] + (18, 0, 0); h = Hand('L'); press(h, g.hit(), c + (-46, 58, -74), (.62, -.42, .66), (.10, -.86, .50), (-.66, .34, -.67), (0, -.62, .78)); h.close(g.hit(), (2, 3, 4, 5), 1.4); h.reach(1, c + (4, 26, 6), (.6, -.5, .6), g.hit(), x0=(.1, .1, .2, 0.), hi=(.8, .8, .8, .6), k=6.); L[i + ':open'] = snap(tidy(g, h, c, r=(130, 100, 110), zones=dict(mid=.6, pad=.6), it=45))
        K = M if M is not None else S['cylrear']; h = Hand('L'); mh = g.hit(only=[k for k in g.names() if k.startswith('mag/')]); press(h, mh, K + (-96, 26, 16), (.93, -.30, -.20), (.10, -.45, -.89), (-.80, .42, -.42), (.5, -.4, -.77), gap=1.); h.close(mh, (2, 3, 4, 5), 1.2, lim=((1.2, 1.5, .9),) * 5); h.reach(1, K + (-14, 8, -14), (.7, -.3, .6), mh, x0=(.1, .2, .2, 0.), hi=(.9, .9, .9, .6), k=5.); L[i + ':mag'] = snap(tidy(g, h, K, only=[k for k in g.names() if k.startswith('mag/')], r=(100, 90, 90), touch=(1, 2, 3, 4), zones={}, it=45))
    if g.act == 'bolt':
        K = g.pick('body|bolt', 1, -1, 9.); g.K = K; h = Hand('R'); st = list(vary)[0] if vary else None; hk = g.hit(only=['body|bolt']); h.place(K + (-66, -34, -62), (.72, .30, .62), (.10, .84, .30), (-.80, -.36, -.48)); rest(h, .5); h.reach(2, K + (9, -2, 2), (-.1, .9, .3), hk, gap=.8, k=6.); h.reach(1, K + (-9, 3, 0), (.6, .5, .5), hk, gap=.8, x0=(.2, .2, .2, 0.), hi=(.9, .9, .9, .6), k=4.); L_ = snap(h); L_['K'] = K; R[i + ':bolt'] = L_
    if g.act == 'mgl':                                                                             # 유탄 한 발을 뒤에서 쥐고, 왼쪽으로 젖혀진 통의 위 칸에 넣는다
        V, F = g.mesh(['body|rounds']); K = a3(-446, 82.2, 12.2); V = V + K; mh = tree(V, F); h = Hand('L'); press(h, mh, K + (-78, 52, -30), (.90, -.34, .26), (.16, -.86, .48), (-.72, .34, -.60), (.2, -.8, .56), gap=1.); h.close(mh, (2, 3, 4, 5), 1.2, lim=((1.3, 1.5, .9),) * 5); h.reach(1, K + (6, 14, 18), (.9, -.3, -.2), mh, x0=(.1, .2, .2, 0.), hi=(.9, .9, .9, .6), k=5.); fit(h, Field([(V, F)], K - (110, 90, 90), K + (110, 90, 90)), touch=(1, 2, 3, 4), zones=dict(pad=.5), move=.12, turn=10., it=45); q = snap(h); q['obj'] = K; L[i + ':shell'] = q
        c = S['maggrab']; h = Hand('L'); press(h, g.hit(), c + (-40, 128, -10), (.55, -.72, .42), (.10, -.94, -.32), (-.62, .52, -.58), (0, -1, 0)); h.close(g.hit(), (2, 3, 4, 5), 1.4); L[i + ':open'] = snap(h)
    if g.act == 'brk':                                                                             # 산탄 두 발을 쥐고, 꺾여 올라온 약실 뒤에 갖다 댄다
        V, F = g.mesh(['body|rounds']); H = S['hinge']; b = S['breech'] - H; q = rot(Y, -.66); q = q if (q @ b)[2] > b[2] else q.T; K = q @ b + H; W2 = [(V @ q.T) + K + Y * s for s in (-11.2, 11.2)]; mh = tree(np.concatenate(W2), F + [[i + len(V) for i in f] for f in F]); h = Hand('L'); press(h, mh, K + (-44, 74, -24), (.62, -.66, .42), (.42, -.18, -.88), (-.60, .62, -.50), (.15, -.72, -.55), gap=1.); h.Tg = h.Tg + a3(-6, 26, -4); h.close(mh, (2, 3, 4, 5), 1.2, lim=((1.2, 1.4, .9),) * 5); h.reach(1, K + (-2, 20, -14), (.75, -.6, -.1), mh, x0=(.1, .2, .2, 0.), hi=(.9, .9, .9, .6), k=5.); fit(h, Field([(np.concatenate(W2), F + [[i + len(V) for i in f] for f in F])], K - (110, 90, 90), K + (110, 90, 90)), touch=(1, 2, 3, 4), zones=dict(pad=.4), move=.12, turn=10., it=45); q_ = snap(h); q_['obj'] = K; L[i + ':shell'] = q_
    if g.act == 'lever':                                                                           # 탄 한 발을 손끝에 쥐고 몸통 밑에서 밀어 올린다
        K = S['port'] + (-15, 0, -7); V, F = g.mesh(['body|rounds']); mh = both(tree(V + K, F), g.hit()); h = Hand('L'); press(h, mh, K + (2, 92, -44), (.12, -.90, .42), (-.12, .25, .95), (-.55, .62, -.56), (0, -.35, .93), gap=1.); h.close(mh, (2, 3, 4, 5), 1.2, lim=((1.1, 1.3, .8),) * 5); h.reach(1, K + (12, 13, -3), (.35, -.85, .3), mh, x0=(.1, .2, .2, 0.), hi=(.9, .9, .9, .6), k=5.); q = snap(h); q['obj'] = K; L[i + ':shell'] = q
    if g.act in ('pump', 'semi'):
        K = S.get('port', S['eject'] * (1, 0, 0) + (10, 0, -34)); h = rest(Hand('L'), .55); h.place(K + (-58, 52, -88), (.78, -.46, .42), (.06, -.42, .90), (-.66, .46, -.60)); [h.ang.__setitem__((h.bones.index(f'finger{f}-{k}'), 0), v) for f in (4, 5) for k, v in ((1, 1.0), (2, 1.35), (3, .8))]; O_ = K + (22, 0, -14); V, F = g.mesh(['body|rounds']); fit(h, g.field(O_ + (0, 0, -20), (110, 90, 80)).union(Field([(V + O_, F)], O_ + (0, 0, -20) - (110, 90, 80), O_ + (0, 0, -20) + (110, 90, 80))), Ft=Field([(V + O_, F)], O_ + (0, 0, -20) - (110, 90, 80), O_ + (0, 0, -20) + (110, 90, 80)), touch=(1, 2, 3), zones={}, tips={1: (O_ + (4, 7, -9), (.75, -.55, .35), .8), 2: (O_ + (26, -7, -9), (.80, -.10, .55), .6)}, move=.06, turn=6., it=70, pen=2.4); q = snap(h); q['obj'] = O_; L[i + ':shell'] = q
    if g.act == 'lmg': V, _ = g.mesh(['body|cover']); K = (V.min(0) + V.max(0)) / 2; K[2] = V[:, 2].max(); h = Hand('L'); press(h, g.hit(), K + (-30, 74, 34), (.30, -.94, -.05), (.0, -.12, -.99), (-.22, .74, -.63), (0, -.05, -1)); h.close(g.hit(), (2, 3, 4, 5), 1.2, lim=((.9, .9, .6),) * 5); L[i + ':cover'] = snap(h)
    return dict(L=L, R=R)


def special(g):
    L = {}
    if g.id == 'attach':
        m = Gun('m4'); under = m.S['front/std:under']; V0, F0 = m.mesh([k for k in m.O if k.startswith('front/std')], -under); a = Gun('attach')
        for n in ('vert', 'stub', 'angle', 'grip2'):
            if f'under/{n}|main' not in a.O: continue
            V1, F1 = a.mesh([f'under/{n}|main']); hit = tree(np.concatenate([V1, V0]), F1 + [[i + len(V1) for i in f] for f in F0]); lo, hi = V1.min(0), V1.max(0); q = V1[V1[:, 2] < lo[2] + (hi[2] - lo[2]) * .55]; c = (q.min(0) + q.max(0)) / 2; H = hi[2] - lo[2]
            if n in ('angle', 'grip2'): h = forend(hit, np.concatenate([dense(V1, F1), dense(V0, F0)]), c[0], far=34.)
            else: t = V1[(V1[:, 2] < hi[2] - 14) & (V1[:, 2] > hi[2] - 34)]; t = (t.min(0) + t.max(0)) / 2; h = grip('L', hit, a3(t[0], 0, -26 if n == 'vert' else -18), a3(c[0], 0, lo[2] + 4), thumb=17., turn=-14, back=62., low=12., out=20., arm=(-.72, -.44, -.54), th=(14., 34.))
            c = np.array([c[0], 0, -30.]); p, v = h.pad(1); fit(h, Field([(V1, F1), (V0, F0)], c - (140, 95, 110), c + (140, 95, 100)), zones=dict(mid=1., pad=.7, web=.3), thumb=(p, v, .5), move=.10, turn=9., pen=2.); L['att:' + n] = snap(h)
    else:
        for n, k in (('nade', 'frag'), ('knife', 'knife')):
            if not any(q.startswith(k + '|') for q in g.O): print('없음', k); continue
            nm = [q for q in g.O if q.startswith(k + '|') and q.split('|')[1] in ('main', 'lever')]; V, F = g.mesh(nm); hit = tree(V, F); lo, hi = V.min(0), V.max(0); G = getattr(g.M, 'HOLD', {}).get(k); c = a3(*G) if G else (lo + hi) / 2; h = Hand('L')
            if n == 'nade': press(h, hit, c + (-60, 26, -40), (.80, -.18, .56), (.12, -.95, -.12), (-.72, .20, -.66), (.1, -1, 0)); h.close(hit, (2, 3, 4, 5), 1.2); h.reach(1, c + (-6, 12, 22), (.6, -.6, .5), hit, x0=(.1, .1, .2, 0.), hi=(.8, .8, .8, .6), k=4.)
            else:                                                                                  # 칼: 칼날이 앞, 손바닥이 오른쪽을 보게 쥔다
                m = V[:, 0] < lo[0] + 105; q = V[m]; c = a3(lo[0] + 58, (q[:, 1].min() + q[:, 1].max()) / 2, (q[:, 2].min() + q[:, 2].max()) / 2); d_, n_ = (.42, -.30, .86), (.10, -.94, -.38); press(h, hit, c + (-44, 34, -78), d_, n_, (-.70, .34, -.62), (0, -.8, .35), gap=.8); h.close(hit, (2, 3, 4, 5), 1.0, lim=((1.6, 1.8, 1.2),) * 5); h.reach(1, c + (26, 4, 16), (.95, -.25, .15), hit, x0=(.2, .3, .3, 0.), hi=(.9, .9, .9, .6), k=5.)
            fit(h, Field([(V, F)], c - (120, 95, 95), c + (120, 95, 95)), touch=(1, 2, 3, 4, 5), zones=dict(mid=.8, pad=.8), move=.10, turn=9., it=50); q = snap(h); q['obj'] = a3(0, 0, 0); L[n] = q
    return dict(L=L, R={})


def snap(h): return dict(h=h, ang=h.ang.copy(), Rg=h.Rg.copy(), Tg=h.Tg.copy(), arm=h.arm.copy())
def back(q): h = q['h']; h.ang, h.Rg, h.Tg, h.arm = q['ang'], q['Rg'], q['Tg'], q['arm']; return h
def pack(q):
    h = back(q); M = h.fk(); w = h.bones.index('wrist'); loc = [(C @ (M[w][0] if b == 'wrist' else M[w][0].T @ M[0][0] if i == 0 else M[h.par[i]][0].T @ M[i][0]) @ C.T).round(5).ravel().tolist() for i, b in enumerate(h.bones)]; at = C @ (M[w][0] @ h.head[w] + M[w][1]) * .001; r = dict(at=at.round(6).tolist(), loc=loc)
    if 'obj' in q: r['obj'] = ((C @ q['obj']) * .001 - (at if h.side == 'L' and np.allclose(q['obj'], 0) else 0)).round(5).tolist()
    return r


def store(J, P):
    """적과 분대원도 같은 표에서 오른손과 탄창 쥔 손의 각을 빌려 간다(js/man.js). 그들의 손은 굳은 모양이라, 다듬은 1인칭 자세는 이름에 ! 를 붙여 따로 둔다"""
    for s in 'LR':
        for k, q in P[s].items(): b = (s == 'R' and '/' not in k and k.split(':')[-1] in ('fire', 'hold')) or (s == 'L' and (k.split(':')[-1] in ('mag', 'shell') or k.startswith('p90/'))); i = k.replace('/', '!/', 1) if '/' in k else k.replace(':', '!:', 1); J[s][i if b else k] = q; b and J[s].setdefault(k, q)


def show(gid, name, want, view):
    from kit import obj, smooth
    g = Gun(gid); P = poses(g); al = [(s, k) for s in 'LR' for k in P[s]]; print(al); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('N', 4)); sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 640, 460; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .78, .82, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.1; mt = {n: bpy.data.materials.new(n) for n in 'gLR'}; [setattr(m, 'diffuse_color', (1, 1, 1, 1)) for m in mt.values()]
    for n, c in dict(g=(.06, .06, .065), L=(.55, .33, .2), R=(.25, .4, .6)).items(): mt[n].use_nodes = True; mt[n].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1); mt[n].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .55
    fr = []
    for j, combo in enumerate(want.split(',')):
        for o in list(bpy.data.objects):
            if o.name.startswith('h_'): bpy.data.objects.remove(o)
        ks = combo.split('+'); kw = {}; cen = []
        for k in ks:
            sd = 'L' if k in P['L'] and k not in P['R'] else 'R' if k in P['R'] and k not in P['L'] else None; sd = sd or 'LR'[k.startswith('R!')]; k = k.replace('R!', '').replace('L!', ''); h = back(P[sd][k]); V = h.skin(); o = obj('h_' + sd, V, [tuple(f) for f in h.F], 'x'); o.name = 'h_' + sd; m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = 1; smooth(o, 180); o.data.materials.clear(); o.data.materials.append(mt[sd]); cen.append(V[h.bones and PALM(h)].mean(0))
            if '/' in k: a_ = k.split('/')[1].split(':')[0]; kw['front' if f'front/{a_}|main' in g.O and k.endswith('hold') and sd == 'L' else 'stock'] = a_
        nm = set(g.names(**kw)) if gid not in ('attach', 'nades') else {q for q in g.O if ks[0].split(':')[-1] in q or (ks[0] == 'nade' and q.startswith('frag'))}
        for k, o in g.O.items(): o.hide_render = k not in nm; o.data.materials.clear(); o.data.materials.append(mt['g']); [setattr(p, 'material_index', 0) for p in o.data.polygons]
        for vi, vw in enumerate(view.split(';')):
            az, el = (radians(float(v)) for v in vw.split('/')); d = Vector((np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el))); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = 1; cam.data.clip_end = 9000; cam.data.angle = radians(34); cam.location = Vector(np.mean(cen, 0)) + d * (430 if len(ks) == 1 else 900); cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); f = f'{W}/pose_{name}_{j}{vi}.png'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); fr.append(f)
    from PIL import Image
    n = len(view.split(';')); a = [Image.open(f).convert('RGB') for f in fr]; w_, h_ = a[0].size; s = Image.new('RGB', (w_ * n, h_ * (len(a) // n))); [s.paste(x, ((i % n) * w_, (i // n) * h_)) for i, x in enumerate(a)]; s.save(f'{W}/pose_{name}.jpg', quality=88); [os.remove(f) for f in fr]


if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'make':
        f = f'{ROOT}/data/w/poses.json'
        for i in sys.argv[2].split(','):
            P = poses(Gun(i)); J = json.load(open(f)) if os.path.exists(f) else dict(L={}, R={})
            store(J, {s: {k: pack(q) for k, q in P[s].items()} for s in 'LR'})
            json.dump(J, open(f, 'w'), separators=(',', ':')); print(i, {s: list(P[s]) for s in P}, os.path.getsize(f) // 1024, 'KB', flush=True)
    else: show(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else '-90/10;90/10')
