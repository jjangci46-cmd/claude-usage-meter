"""애니메이션풍 인물: VRoid 공식 샘플의 몸과 머리를 게임 뼈대로 옮긴다. 머리는 그림 한 장(아틀라스)을 쓰는 별도 모형으로 저장한다."""
import numpy as np, rig, people, forge, cast, vrm
from numpy import sin, cos, pi, radians
from rig import B, NB, nz, V, axis, frame, PAR
from forge import rgb
from PIL import Image
HUM = dict(hips='hips', spine='spine', chest='chest', upperChest='chest', neck='neck', head='head', jaw='head', leftEye='head', rightEye='head')
for c, s in (('L', 'left'), ('R', 'right')): HUM.update({s + 'Shoulder': 'clav' + c, s + 'UpperArm': 'arm' + c, s + 'LowerArm': 'fore' + c, s + 'Hand': 'hand' + c, s + 'UpperLeg': 'thigh' + c, s + 'LowerLeg': 'shin' + c, s + 'Foot': 'foot' + c, s + 'Toes': 'toe' + c})
_ref = None


def ref():
    global _ref
    if _ref is None: _ref = people.body()[0]
    return _ref


def load(name, tall=1.78, grip=True):
    """(뼈대, 부분들). 부분: 재질 이름별 정점(게임의 쉬는 자세), 무게, UV, 표정"""
    m = vrm.Vrm(name); H = m.H; N = m.j['nodes']; par = {c: i for i, x in enumerate(N) for c in x.get('children', [])}; node = {i: HUM[k] for k, i in m.hid.items() if k in HUM}
    def bone(i):
        while i >= 0 and i not in node: i = par.get(i, -1)
        return B[node[i]] if i in node else 0
    parts = [(me, ma, d) for me, ma, d in m.prims()]; top = max(d['v'][np.unique(d['f'])][:, 1].max() for me, ma, d in parts if 'Hair' in me); k = tall / top
    P = {HUM[a]: b * k for a, b in H.items() if a in HUM and a not in ('upperChest', 'jaw', 'leftEye', 'rightEye')}
    if 'chest' not in P: P['chest'] = H['upperChest'] * k
    for c in 'LR': P.setdefault('toe' + c, P['foot' + c] + V(0, -P['foot' + c][1] * .75, .13))
    # 손가락으로 손의 방향을 잡고 주먹을 쥔다
    fin = {}; hands = {}
    for c, s in (('L', 'left'), ('R', 'right')):
        g = lambda f, q: H[f'{s}{f}{q}'] * k; a, l, w = g('Index', 'Proximal'), g('Little', 'Proximal'), P['hand' + c]; f = nz((a + l) / 2 - w); t = nz(a - l); t = nz(t - f * (t @ f)); hands[c] = (f, t); palm = np.cross(f, t) * (1 if c == 'L' else -1); ax = np.cross(f, palm)
        for fn in ('Index', 'Middle', 'Ring', 'Little', 'Thumb'):
            M0 = np.eye(4)
            for q, ang in zip(('Proximal', 'Intermediate', 'Distal'), (62, 84, 50) if fn != 'Thumb' else (26, 30, 24)):
                h = g(fn, q); a0 = ax if fn != 'Thumb' else nz(ax * .55 + f * (.9 if c == 'L' else -.9)); R = axis(a0, radians(ang if grip else ang * .3)); T = np.eye(4); T[:3, :3] = R; T[:3, 3] = h - R @ h; M0 = M0 @ T; fin[m.hid[f'{s}{fn}{q}']] = M0.copy()
    # T자세 → 게임의 쉬는 자세
    F0 = ref().F; R = {n: np.eye(3) for n in rig.BONES}; z = V(0, 0, 1); kx = V(1, 0, 0)
    for c in 'LR':
        u, l = nz(P['fore' + c] - P['arm' + c]), nz(P['hand' + c] - P['fore' + c]); n = nz(np.cross(u, z)); f, t = hands[c]; R['arm' + c] = F0['arm' + c] @ frame(u, n).T; R['fore' + c] = F0['fore' + c] @ frame(l, n).T; R['hand' + c] = F0['hand' + c] @ frame(f, np.cross(f, t)).T
        u, l = nz(P['shin' + c] - P['thigh' + c]), nz(P['foot' + c] - P['shin' + c]); R['thigh' + c] = F0['thigh' + c] @ frame(u, kx).T; R['shin' + c] = F0['shin' + c] @ frame(l, kx).T
    Q = {}
    for i, n in enumerate(rig.BONES[:21]): p = PAR[i]; Q[n] = P[n].copy() if p < 0 else Q[rig.BONES[p]] + R[rig.BONES[p]] @ (P[n] - P[rig.BONES[p]])
    low = min(Q['footL'][1] - P['footL'][1], 0); Q = {n: q - V(0, low, 0) for n, q in Q.items()}; T = np.zeros((NB, 4, 4)); T[:] = np.eye(4)
    for n in rig.BONES[:21]: T[B[n], :3, :3] = R[n]; T[B[n], :3, 3] = Q[n] - R[n] @ P[n]
    out = []
    for me, ma, d in parts:
        sk = np.array(d['sk']); bj = np.array([bone(i) for i in sk]); M = np.array([T[bj[q]] @ fin.get(i, np.eye(4)) for q, i in enumerate(sk)]); w = d['w'] / np.maximum(d['w'].sum(1, keepdims=True), 1e-9); v = np.concatenate([d['v'] * k, np.ones((len(d['v']), 1))], 1); A = np.einsum('nk,nkij->nij', w, M[d['j']]); W = np.zeros((len(v), NB)); [np.add.at(W, (np.arange(len(v)), bj[d['j'][:, q]]), w[:, q]) for q in range(4)]
        ren = lambda x: x.split('.')[-1].split('Fcl_')[-1]; mo = {ren(n): turn(m.acc(i).astype(float)) * k for n, (turn, i) in d['morph'].items() if ren(n) in ('EYE_Close', 'MTH_A', 'ALL_Angry', 'ALL_Sorrow', 'ALL_Joy')}
        out.append(dict(me=me, ma=ma, t=d['v'] * k, tn=d['n'], v=np.einsum('nij,nj->ni', A, v)[:, :3], n=np.einsum('nij,nj->ni', A[:, :3, :3], d['n']), uv=d['uv'], f=d['f'], W=W, im=m.image(d['mat']), morph=mo))
    J = {n: Q[n] for n in rig.BONES[:21]}; hd, ft = {}, {}
    for c in 'LR': f, t = hands[c]; hd[c] = (R['hand' + c] @ f, R['hand' + c] @ t); ft[c] = V(0, 0, .13) + V(Q['toe' + c][0] - Q['foot' + c][0], 0, 0) * 0; J['wpn' + c] = Q['hand' + c] + hd[c][0] * .075
    h, C = J['hips'], J['chest']; J.update(skF=h + V(0, .02, .1), skB=h + V(0, .02, -.1), skL=h + V(.12, .02, 0), skR=h + V(-.12, .02, 0), cape1=V(0, J['neck'][1] - .02, C[2] - .10), cape2=V(0, h[1] + .1, C[2] - .15), cape3=V(0, J['shinL'][1] + .12, C[2] - .19))
    r = rig.Rig(J, hd, ft); r.k = J['hips'][1] / ref().hip_h; r.grip = .075; eye = {c: (H[s + 'Eye'] * k) + (Q['head'] - P['head']) for c, s in (('L', 'left'), ('R', 'right'))}; return r, out, eye


class Figure(cast.Figure):
    """옷을 입힐 몸은 VRoid의 피부, 머리는 따로"""
    def __init__(s, name, tall=1.78, bulk=0.0):
        s.r, s.parts, s.eyes = load(name, tall); s.m = forge.Mesh(); s.J = s.r.p; v, f, W, n0 = [], [], [], 0
        for p in s.parts:
            if 'Body' in p['ma'] and 'SKIN' in p['ma']: u, g = np.unique(p['f'], return_inverse=True); v.append(p['v'][u]); W.append(p['W'][u]); f.append(g.reshape(-1, 3) + n0); n0 += len(u)
        v, W, f = np.concatenate(v), np.concatenate(W), np.concatenate(f); _, a, b = np.unique(np.round(v * 5000), axis=0, return_index=True, return_inverse=True); v, W, f = v[a], W[a], b.ravel()[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; s.b = forge.Body(v, f, s.r, W); s.b.P = v + s.b.N * bulk; s.b = forge.Body(s.b.P, f, s.r, W); s.P, s.W = s.b.P, W; s.an = None
    def r_eye(s, c): return s.eyes[c]




# ── 색칠: 그림의 점마다 '몸의 어디인지'를 알아내 위치를 기준으로 칠한다 ──
def raster(p, w, h, box=(0, 0, 1, 1)):
    """UV 삼각형을 펼쳐 점마다 T자세 위치와 법선을 적는다. 반환: 위치, 법선, 덮인 곳"""
    P = np.zeros((h, w, 3)); N = np.zeros((h, w, 3)); M = np.zeros((h, w), bool); u0, v0, u1, v1 = box; uv = (p['uv'] - [u0, v0]) / [u1 - u0, v1 - v0] * [w, h]
    for t in p['f']:
        a, b, c = uv[t]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int) - 1; x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 2; x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h); D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if x1 <= x0 or y1 <= y0 or abs(D) < 1e-9: continue
        Y, X = np.mgrid[y0:y1, x0:x1] + .5; e1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / D; e2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / D; e0 = 1 - e1 - e2; m = (e0 > -.12) & (e1 > -.12) & (e2 > -.12); ins = (e0 >= 0) & (e1 >= 0) & (e2 >= 0); m &= ins | ~M[y0:y1, x0:x1]
        if not m.any(): continue
        B_ = np.stack([e0, e1, e2], -1)[m]; P[y0:y1, x0:x1][m] = B_ @ p['t'][t]; N[y0:y1, x0:x1][m] = B_ @ p['tn'][t]; q = M[y0:y1, x0:x1]; q[ins] = True
    return P, N, M


def fold(im, w, h, box=(0, 0, 1, 1), sig=26):
    """원래 그림의 주름만 뽑는다 (둘레 평균과의 비율)"""
    from scipy.ndimage import gaussian_filter as gf
    q = im.crop(tuple(int(round(a * b)) for a, b in zip(box, (im.width, im.height) * 2))).resize((w, h), Image.LANCZOS); a = np.asarray(q, float) / 255; al = a[..., 3]; l = a[..., :3] @ [.3, .59, .11]; m = al > .5; k = gf(l * m, sig) / np.maximum(gf(m.astype(float), sig), 1e-3); return np.where(m, np.clip(l / np.maximum(k, .02), .35, 2.4), 1.0), al, a[..., :3]


class Paint:
    """한 벌의 옷 그림. 색은 #rrggbb 로 준다"""
    def __init__(s, p, w, h, box): s.P, s.N, s.M = raster(p, w, h, box); s.f, s.a, s.src = fold(p['im'], w, h, box); s.c = np.zeros((h, w, 3)); s.A = s.M.astype(float); s.x, s.y, s.z = s.P[..., 0], s.P[..., 1], s.P[..., 2]; s.th = np.degrees(np.arctan2(s.x, s.z)); s.ax = np.abs(s.x); s.w, s.h = w, h; s.shine = np.zeros((h, w))
    def fill(s, col, m=None): s.c[s.M if m is None else (m & s.M)] = rgb(col); return s
    def band(s, col, d, w, edge=None, m=None):
        """|d|<w 인 띠. edge 색으로 테두리"""
        m = s.M if m is None else (m & s.M); q = np.abs(d) < w
        if edge: s.c[m & (np.abs(d) < w + .0028)] = rgb(edge)
        s.c[m & q] = rgb(col); return s
    def dots(s, col, pts, r, edge='#1a1208'):
        for q in pts: d = np.linalg.norm(s.P - np.array(q), axis=-1); s.c[s.M & (d < r + .002)] = rgb(edge); s.c[s.M & (d < r)] = rgb(col); k = np.linalg.norm(s.P - np.array(q) - [-r * .3, r * .35, 0], axis=-1) < r * .35; s.c[s.M & k] = np.minimum(1, rgb(col) * 1.6)
        return s
    def out(s, gain=.55, folds=None):
        f = s.f if folds is None else s.f * folds; c = np.clip(s.c * (1 + (f[..., None] - 1) * gain), 0, 1); return Image.fromarray((np.concatenate([c, s.A[..., None]], -1) * 255).round().astype(np.uint8), 'RGBA')


# ── 그림 한 장(2048)에 모으기 ──
RECT = dict(tops=(0, 0, 1024, 1024), face=(1024, 0, 1024, 1024), bottoms=(0, 1024, 768, 768), hair=(768, 1024, 512, 512), body=(1280, 1024, 512, 512), shoes=(1792, 1024, 256, 256), scalp=(1792, 1280, 256, 256), iris=(768, 1536, 512, 256), high=(1280, 1536, 256, 128), white=(1536, 1536, 128, 64), mouth=(1664, 1536, 128, 128), extra=(1792, 1536, 64, 64), brow=(1280, 1664, 256, 64), lash=(1280, 1728, 256, 64), line=(1280, 1792, 256, 64))
ORDER = ['body', 'scalp', 'bottoms', 'shoes', 'tops', 'white', 'extra', 'iris', 'high', 'mouth', 'face', 'line', 'lash', 'brow', 'hair']
SKINK = dict(face=1.0, body=1.0, hair=.5, scalp=.5)


def kind(p):
    n = p['ma']
    if 'HAIR' in n: return 'hair'
    for a, b in (('Tops', 'tops'), ('Bottoms', 'bottoms'), ('Shoes', 'shoes'), ('Iris', 'iris'), ('Highlight', 'high'), ('EyeWhite', 'white'), ('Eyelash', 'lash'), ('Eyeline', 'line'), ('Brow', 'brow'), ('Mouth', 'mouth'), ('EyeExtra', 'extra'), ('Face_00_SKIN', 'face')):
        if a in n: return b
    if 'Body_00_SKIN' in n: return 'scalp' if len(p['f']) < 260 and 'Hair' not in p['me'] and p['v'][np.unique(p['f'])][:, 1].min() > 1.2 else 'body'
    return None


def ramp(im, stops, gamma=1.0, keep=0.0):
    """밝기를 새 색 띠로 바꾼다"""
    a = np.asarray(im, float) / 255; l = a[..., :3] @ [.3, .59, .11]; m = a[..., 3] > .5; lo, hi = (np.percentile(l[m], 2), np.percentile(l[m], 98)) if m.any() else (0, 1); t = np.clip((l - lo) / max(hi - lo, 1e-3), 0, 1) ** gamma; x = np.linspace(0, 1, len(stops)); c = np.stack([np.interp(t, x, [rgb(s)[i] for s in stops]) for i in range(3)], -1); out = a.copy(); out[..., :3] = c * (1 - keep) + a[..., :3] * keep; return Image.fromarray((out * 255).round().astype(np.uint8), 'RGBA')


def strands(root, mid, tip, seed=3, light=.10, glow=None):
    """머리카락 그림: 뿌리에서 끝으로 색이 바뀌고 결과 윤기 띠가 있다"""
    from scipy.ndimage import gaussian_filter as gf
    r = np.random.RandomState(seed); W, H = 256, 512; n = gf(r.normal(size=(H, W)), (90, 1.0), mode='wrap'); n /= n.std(); n2 = gf(r.normal(size=(H, W)), (140, 4), mode='wrap'); n2 /= n2.std(); t = np.linspace(0, 1, H)[:, None] + n2 * .02; c = np.zeros((H, W, 3)); K = [rgb(q) for q in (root, mid, tip)]
    for i in range(3): c[..., i] = np.interp(np.broadcast_to(t, (H, W)), [0, .38, 1], [k[i] for k in K])
    band = np.exp(-((t - .27 - n * .018) / .045) ** 2) * .55 + np.exp(-((t - .47 - n * .02) / .03) ** 2) * .25; c = c * (1 + light * n[..., None] + .05 * n2[..., None]) + band[..., None] * .22
    if glow: c = c * (1 - np.clip((t - .80) / .2, 0, 1)[..., None] * .7) + rgb(glow) * np.clip((t - .80) / .2, 0, 1)[..., None] * .7
    return Image.fromarray((np.clip(np.concatenate([c, np.ones((H, W, 1))], -1), 0, 1) * 255).astype(np.uint8), 'RGBA')


class Person(cast.Figure):
    """VRoid 몸 + 새로 칠한 옷 + 그 위에 얹는 갑옷(두 번째 모형)"""
    def __init__(s, name='c', tall=1.78, hair=None, drop=()):
        s.r, s.parts, s.eyes = load(name, tall); s.name = name; s.m = forge.Mesh(); s.J = s.r.p; s.k = {}; s.edit = {}; s.drop = set(drop); s.hairtex = None; s.moved = []
        if hair and hair != name:                                                       # 다른 사람의 머리 모양을 가져온다
            r2, p2, e2 = load(hair, tall); a, b = (s.eyes['L'] + s.eyes['R']) / 2, (e2['L'] + e2['R']) / 2; w = lambda ps: np.ptp(np.concatenate([p['v'][np.unique(p['f'])] for p in ps if 'Face_00' in p['ma']])[:, 0]); q = w(s.parts) / w(p2); s.parts = [p for p in s.parts if 'Hair' not in p['me']] + [dict(p, v=(p['v'] - b) * q + a) for p in p2 if 'Hair' in p['me']]
        P = {k: [p for p in s.parts if kind(p) == k] for k in RECT}; s.P_ = P; v, f, W, n0 = [], [], [], 0
        for k, keep in (('tops', lambda q: q[:, 1] > .86), ('bottoms', lambda q: q[:, 1] < 1.0), ('body', lambda q: np.abs(q[:, 0]) > .5)):
            for p in P[k]:
                g = p['f'][keep(p['t'])[p['f']].all(1)]
                if k == 'tops': g = g[~np.isin(np.argmax(p['W'], 1), [B['head']])[g].any(1)]
                if not len(g): continue
                u, i = np.unique(g, return_inverse=True); v.append(p['v'][u]); W.append(p['W'][u]); f.append(i.reshape(-1, 3) + n0); n0 += len(u)
        s.b = forge.Body(np.concatenate(v), np.concatenate(f), s.r, np.concatenate(W)); s.P, s.W = s.b.P, s.b.W
    def r_eye(s, c): return s.eyes[c]
    def paint(s, k, w=1024, h=1024):
        """옷 그림을 새로 칠하기 시작한다"""
        q = Paint(s.P_[k][0], w, h, (0, 0, 1, 1)); s.edit[k] = q; return q
    def skirt_weights(s, y0=1.0, y1=.42, z0=0.0):
        """허리 아래 코트가 자락 뼈를 따라 흔들리게 무게를 새로 준다"""
        p = s.P_['tops'][0]; v = p['v']; t = cast.sm(y0, y1, v[:, 1]); low = (p['t'][:, 1] < y0) & (p['t'][:, 0].__abs__() < .45); h = np.arctan2(v[:, 0], v[:, 2] - z0); a = np.stack([np.maximum(0, np.cos(h)), np.maximum(0, -np.cos(h)), np.maximum(0, np.sin(h)), np.maximum(0, -np.sin(h))], 1) ** 1.6; a /= a.sum(1, keepdims=True); W = p['W'].copy(); k = np.clip(t * 1.6, 0, 1); N = np.zeros_like(W); N[:, B['hips']] = 1 - k; N[:, [B['skF'], B['skB'], B['skL'], B['skR']]] = a * k[:, None]; W[low] = N[low]; p['W'] = W; return s
    def skin(s, out, iris=None, brow=None, tint=None, angry=0.0, sway=1.0, size=2048, face=None, neck=.10, lash=None, whole=False):
        """그림 한 장과 모형 하나로 합친다"""
        at = Image.new('RGBA', (2048, 2048), (0, 0, 0, 0)); V_, N_, U_, W_, F_, M0, M1 = [[] for _ in range(7)]; n0 = 0; hy = s.J('head')[1]; done = set(); MX = dict(ALL_Angry=[], ALL_Sorrow=[], ALL_Joy=[])
        for k in ORDER:
            for p in s.P_[k]:
                if k in s.drop: continue
                f = p['f']; x, y, w, h = RECT[k]; own = np.argmax(p['W'], 1)
                if k == 'body':
                    t = p['t']; hand = np.abs(t[:, 0]) > .55; nk = (t[:, 1] > s.J('neck')[1] - neck) & (np.abs(t[:, 0]) < .13); f = f if whole else f[(hand | nk)[f].all(1)]
                if k == 'tops' and isinstance(s.edit.get('tops'), Paint):                                         # 다 투명한 면은 버린다
                    A = s.edit['tops'].A; q = np.clip((p['uv'] * [A.shape[1], A.shape[0]]).astype(int), 0, A.shape[0] - 1); c = (p['uv'][f].mean(1) * [A.shape[1], A.shape[0]]).astype(int).clip(0, A.shape[0] - 1); vis = (A[q[:, 1], q[:, 0]][f] > .4).any(1) | (A[c[:, 1], c[:, 0]] > .4); f = f[vis]
                if not len(f): continue
                u, g = np.unique(f, return_inverse=True); uv = p['uv'][u].copy()
                if k == 'hair': uv[:, 0] -= np.floor(uv[:, 0].min()); uv[:, 0] /= 2.0
                if k not in done:
                    done.add(k); im = p['im']
                    if k in s.edit: im = s.edit[k].out() if isinstance(s.edit[k], Paint) else s.edit[k]
                    elif k == 'hair': q = (s.hairtex or im).resize((w // 2, h), Image.LANCZOS); im = Image.new('RGBA', (w, h)); im.paste(q, (0, 0)); im.paste(q, (w // 2, 0))
                    elif k == 'iris' and iris: im = ramp(im, iris)
                    elif k == 'brow' and brow: im = ramp(im, brow)
                    elif k == 'lash' and lash: im = ramp(im, lash)
                    if k == 'face' and face: im = face(im, p) or im
                    if k == 'scalp':
                        q = np.asarray(im, float) / 255; lo, hi = p['uv'][u].min(0), p['uv'][u].max(0)
                        if s.hairtex: q = np.asarray(s.hairtex.resize((64, 64)), float) / 255; q = np.broadcast_to(q[:14].mean((0, 1)), (64, 64, 4)).copy(); im = Image.fromarray((q * 255).astype(np.uint8), 'RGBA')
                    im = im.resize((w, h), Image.LANCZOS) if im.size != (w, h) else im; at.paste(im, (x, y))
                uv = np.clip(uv, .0015, .9985) * [w, h] + [x, y]; v = p['v'][u].copy(); mo = p['morph']; z = np.zeros_like(v); v += mo['ALL_Angry'][u] * angry if 'ALL_Angry' in mo else 0; m0 = mo['EYE_Close'][u] if 'EYE_Close' in mo else z
                sw = np.zeros(len(u)) if k != 'hair' else (np.clip((hy + .13 - v[:, 1]) / .30, 0, 1) ** 1.4 * .8 + np.clip(np.linalg.norm(v - (s.J('head') + V(0, .09, .02)), axis=1) - .11, 0, .3) * 2.2) * sway
                V_.append(v); N_.append(p['n'][u]); U_.append(uv / 2048); W_.append(p['W'][u]); M0.append(np.column_stack([m0, sw])); [MX[q].append(np.column_stack([mo[q][u] if q in mo else z, np.zeros(len(u))])) for q in MX]; M1.append(np.column_stack([mo['MTH_A'][u] if 'MTH_A' in mo else z, np.full(len(u), SKINK.get(k, .25 if k in ('tops', 'bottoms', 'shoes') else 0.0))])); F_.append(g.reshape(-1, 3) + n0); n0 += len(u)
        s.an = dict(v=np.concatenate(V_), n=np.concatenate(N_), uv=np.concatenate(U_), W=np.concatenate(W_), m0=np.concatenate(M0), m1=np.concatenate(M1), f=np.concatenate(F_), **{f'm{i + 2}': np.concatenate(MX[q]) for i, q in enumerate(MX)}); a = np.asarray(at, float) / 255
        if tint: x, y, w, h = RECT['face']; a[y:y + h, x:x + w, :3] *= tint; x, y, w, h = RECT['body']; a[y:y + h, x:x + w, :3] *= tint
        # 투명한 곳의 색을 이웃 색으로 채워 가장자리에 검은 줄이 생기지 않게 한다
        from scipy.ndimage import distance_transform_edt as edt
        m = a[..., 3] > .02; i = edt(~m, return_distances=False, return_indices=True); a[..., :3] = a[i[0], i[1], :3]; im = Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8), 'RGBA'); im = im.resize((size, size), Image.LANCZOS) if size != 2048 else im; im.save(out, quality=86, method=6, exact=True, alpha_quality=80); return s
    def save(s, path, lo=None):
        import os; q3, c = encode(s.an); meta = dict(skin=q3, rest=[[round(float(x), 5) for x in p] for p in s.r.J], eye=((s.eyes['L'] + s.eyes['R']) / 2).tolist()); a = {'sk_' + k: v for k, v in c.items()}
        if s.m.N:
            d = cast.clean(s.m.join())
            if getattr(s, 'slim', 0) and len(d['f']) > s.slim: d = forge.simplify(d, s.slim); d['n'] = cast.renormal(d)
            d['ao'] = cast.shade(d); q, b = forge.encode(d); meta['mesh'] = q; a.update(b)
        meta.update(getattr(s, 'meta', {})); f = s.an['f']; import meshoptimizer as mo
        if len(f) < 16000: dst = np.zeros(f.size, np.uint32); k = mo.simplify(dst, f.ravel().astype(np.uint32), s.an['v'].astype(np.float32), target_index_count=int(f.size * .34), target_error=.05); a['sl_idx'] = dst[:k].astype('<u2'); meta['sl'] = k // 3
        if s.m.N and lo is None and meta['mesh']['tris'] > 3000: e = forge.simplify(d, 2600); e['n'] = cast.renormal(e); q2, b2 = forge.encode(e); meta['lo'] = q2; a.update({'lo_' + k2: v for k2, v in b2.items()})
        n = forge.save(path, meta, a); print(os.path.basename(path), '몸', q3['tris'], '멀리', meta.get('sl'),  '갑옷', meta.get('mesh', {}).get('tris'), f'{n // 1024}KB', flush=True)


def encode(d):
    """몸 모형을 정수 배열로"""
    v = d['v']; lo, hi = v.min(0), v.max(0); c, h = (lo + hi) / 2, float((hi - lo).max() / 2); n = len(v); j, w = forge.top4(d['W']); w = forge.u8(w); w[:, 0] = np.clip(255 - w[:, 1:].astype(int).sum(1), 0, 255); q = lambda m: np.column_stack([np.clip(np.round(m[:, :3] / .03 * 127), -127, 127), np.round(np.clip(m[:, 3], 0, 1) * 127)]).astype('i1'); nn = d['n'] / np.maximum(np.linalg.norm(d['n'], axis=1, keepdims=True), 1e-9)
    return dict(center=c.tolist(), half=h, verts=n, tris=len(d['f'])), dict(pos=np.column_stack([np.round((v - c) / h * 32767), np.zeros(n)]).astype('<i2'), nrm=np.column_stack([np.round(nn * 127), np.zeros(n)]).astype('i1'), uv=np.round(d['uv'] * 32767).astype('<i2'), jnt=j.astype(np.uint8), wgt=w, mo0=q(d['m0']), mo1=q(d['m1']), **({f'mo{i}': q(d[f'm{i}']) for i in (2, 3, 4)} if 'm2' in d else {}), idx=d['f'].ravel().astype('<u2'))
