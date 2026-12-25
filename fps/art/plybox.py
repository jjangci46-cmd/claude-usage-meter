"""합판 운송 상자. 산업단지, 창고, 지하철역의 옛날식 궤짝(wooden_crate_02) 자리에 넣는다. 크기와 자리가 같아 부딪힘과 걷는 자리는 그대로다.
python plybox.py 받은재질폴더 글꼴 data폴더 맵 [맵 ...]
재질: Poly Haven 'Plywood', 'Raw Plank Wall' (CC0, 상업 이용 가능). 꼭짓점 빛은 원래 궤짝의 구운 값에서 가까운 점끼리 옮긴다."""
import sys, json, gzip, base64, numpy as np; from PIL import Image, ImageDraw, ImageFont; from scipy.ndimage import gaussian_filter; from scipy.spatial import cKDTree as KD
src, font, out = sys.argv[1:4]; MAPS = sys.argv[4:]; S = 1024; D = 640.                                   # 1m 에 640점
HX, HY, HZ = .2645, .464, .583; B = .060; T_ = .021                                                      # 반 폭, 높이, 반 길이, 각재 폭과 두께
SK = .046; LID = HY - .021                                                                               # 받침 각재 높이, 뚜껑 윗면
REG = dict(side=(0, 0, 704, 270), end=(706, 0, 318, 270), lid=(0, 272, 704, 300), metal=(706, 272, 318, 300)); STR = [(0, 576 + i * 44, 1024, 42) for i in range(10)]
R = np.random.RandomState(5); P, N, U, I = [], [], [], []

def quad(p, n, uv, nu=1, nv=1):
    """네 점 p[0..3] (아래왼쪽부터 반시계) 을 nu×nv 로 나눈 판"""
    p = np.array(p, float); uv = np.array(uv, float); b = len(P); s, t = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); s, t = s.ravel()[:, None], t.ravel()[:, None]; f = lambda q: q[0] * (1 - s) * (1 - t) + q[1] * s * (1 - t) + q[2] * s * t + q[3] * (1 - s) * t
    P.extend(f(p)); U.extend(f(uv)); N.extend([n] * len(s)); w = nu + 1; flip = np.dot(np.cross(p[1] - p[0], p[3] - p[0]), n) < 0
    for j in range(nv):
        for i in range(nu): a, c, d, e = b + j * w + i, b + j * w + i + 1, b + (j + 1) * w + i + 1, b + (j + 1) * w + i; q = [a, c, d, a, d, e]; I.extend(q[::-1] if flip else q)
def ruv(r, x0=0, x1=1, y0=0, y1=1): x, y, w, h = r; return [((x + 1 + (w - 2) * a) / S, (y + 1 + (h - 2) * b) / S) for a, b in ((x0, y1), (x1, y1), (x1, y0), (x0, y0))]
def bar(c, size, ax, skip=(), cham=.0035, metal=False):
    """모서리를 깎은 각재. ax: 결 방향"""
    c, h = np.array(c, float), np.array(size, float) / 2; L = size[ax]; st = STR[R.randint(len(STR))]; u0 = R.uniform(0, max(1e-3, 1 - L * D / S)); o = [i for i in range(3) if i != ax]; vid = {}
    for f in range(3):
        for s in (-1, 1):
            if (f, s) in skip: continue
            n = np.zeros(3); n[f] = s; a, b = [i for i in range(3) if i != f]
            for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                q = c.copy(); q[f] += s * h[f]; q[a] += sa * (h[a] - cham); q[b] += sb * (h[b] - cham); vid[(f, s, a, sa, b, sb)] = len(P); P.append(q); N.append(n)
                if metal: x, y, w, hh = REG['metal']; U.append(((x + 8 + (sa * .5 + .5) * min(w - 16, 2 * h[a] * D)) / S, (y + 8 + (sb * .5 + .5) * min(hh - 16, 2 * h[b] * D)) / S)); continue
                if f == ax: x, y, w, hh = st; U.append(((x + 4 + (sa * .5 + .5) * 18) / S, (y + 2 + (sb * .5 + .5) * (hh - 4)) / S)); continue
                t = sa if a == ax else sb; v = sb if a == ax else sa; x, y, w, hh = st; wide = size[b if a == ax else a] / max(size[o[0]], size[o[1]]); U.append((min(.999, u0 + (t * .5 + .5) * L * D / S), (y + 2 + (.5 + v * .5 * min(1, wide)) * (hh - 4)) / S))
            q = [vid[(f, s, a, sa, b, sb)] for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; fl = np.dot(np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]]), n) < 0; t = [q[0], q[1], q[2], q[0], q[2], q[3]]; I.extend(t[::-1] if fl else t)
    if cham <= .001: return
    g = lambda f, s, a, sa, b, sb: vid.get((f, s, a, sa, b, sb) if a < b else (f, s, b, sb, a, sa))
    for f in range(3):
        for h_ in range(f + 1, 3):
            e = 3 - f - h_
            for s in (-1, 1):
                for t in (-1, 1):
                    q = [g(f, s, h_, t, e, -1), g(f, s, h_, t, e, 1), g(h_, t, f, s, e, 1), g(h_, t, f, s, e, -1)]
                    if None in q: continue
                    n = np.zeros(3); n[f] = s; n[h_] = t; fl = np.dot(np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]]), n) < 0; k = [q[0], q[1], q[2], q[0], q[2], q[3]]; I.extend(k[::-1] if fl else k)
    for s in (-1, 1):
        for t in (-1, 1):
            for r in (-1, 1):
                q = [g(0, s, 1, t, 2, r), g(1, t, 0, s, 2, r), g(2, r, 0, s, 1, t)]
                if None not in q: fl = np.dot(np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]]), (s, t, r)) < 0; I.extend(q[::-1] if fl else q)

def build(lod=False):
    """x 폭, y 위, z 길이"""
    global R, P, N, U, I
    R = np.random.RandomState(5); P, N, U, I = [], [], [], []; c = 0 if lod else .0035; X, Z = HX - T_, HZ - T_; y0, y1 = SK, LID - T_; k = (1, 1) if lod else (6, 3)
    for s in (-1, 1):
        quad([(s * X, y0, s * Z), (s * X, y0, -s * Z), (s * X, y1, -s * Z), (s * X, y1, s * Z)], (s, 0, 0), ruv(REG['side']), *k)
        quad([(-s * X, y0, s * Z), (s * X, y0, s * Z), (s * X, y1, s * Z), (-s * X, y1, s * Z)], (0, 0, s), ruv(REG['end']), *((1, 1) if lod else (3, 3)))
    b = lambda ce, si, ax, sk=(): bar(ce, si, ax, sk if lod else (), c)
    ym, H = (y0 + y1) / 2, y1 - y0
    for s in (-1, 1):
        x = s * (HX - T_ / 2); i_ = ((0, -s),)
        for y in (y0 + B / 2, y1 - B / 2): b((x, y, 0), (T_, B, 2 * HZ), 2, i_)                              # 옆판의 위아래 띠
        for z in (-HZ + B / 2, 0, HZ - B / 2): b((x, ym, z), (T_, H - 2 * B, B), 1, i_ + ((1, 1), (1, -1)))   # 옆판의 기둥
        z = s * (HZ - T_ / 2); i_ = ((2, -s),)
        for y in (y0 + B / 2, y1 - B / 2): b((0, y, z), (2 * (HX - T_), B, T_), 0, i_ + ((0, 1), (0, -1)))
        for x in (-1, 1): b((x * (HX - T_ - B / 2), ym, z), (B, H - 2 * B, T_), 1, i_ + ((1, 1), (1, -1)))
        b((0, ym + .035, s * (HZ - T_ + .017)), (.20, .042, .034), 0, i_) if not lod else None                 # 손잡이 각재
    w = 2 * HX; L = 2 * HZ; yb = LID - T_ + .009                                                              # 뚜껑: 합판 한 장과 가로 각재 셋
    quad([(-HX, yb, HZ), (HX, yb, HZ), (HX, yb, -HZ), (-HX, yb, -HZ)], (0, 1, 0), [ruv(REG['lid'])[i] for i in (0, 3, 2, 1)], *((1, 1) if lod else (3, 6)))
    for s in (-1, 1): quad([(s * HX, y1, s * HZ), (s * HX, y1, -s * HZ), (s * HX, yb, -s * HZ), (s * HX, yb, s * HZ)], (s, 0, 0), ruv(REG['lid'], 0, 1, .0, .02)); quad([(-s * HX, y1, s * HZ), (s * HX, y1, s * HZ), (s * HX, yb, s * HZ), (-s * HX, yb, s * HZ)], (0, 0, s), ruv(REG['lid'], 0, .45, .0, .02))
    for z in (-HZ + .075, 0, HZ - .075): b((0, (yb + HY) / 2, z), (w, HY - yb, .075), 0, ((1, -1),))
    for z in (-HZ + .10, 0, HZ - .10): b((0, SK / 2, z), (w - .01, SK, .085), 0, ((1, -1),))                    # 받침
    quad([(-X, y0, -Z), (X, y0, -Z), (X, y0, Z), (-X, y0, Z)], (0, -1, 0), ruv(REG['side']))
    if not lod:                                                                                          # 모서리 쇠
        for sx in (-1, 1):
            for sz in (-1, 1):
                for y in (y0 + .034, y1 - .034): bar((sx * (HX + .0008), y, sz * (HZ - .024)), (.0016, .060, .050), 1, ((0, -sx),), 0, True); bar((sx * (HX - .024), y, sz * (HZ + .0008)), (.050, .060, .0016), 1, ((2, -sz),), 0, True)
    return np.array(P), np.array(N, float), np.array(U), np.array(I)

def paint():
    q = np.random.RandomState(9); L = lambda n: np.asarray(Image.open(f'{src}/{n}.jpg').convert('RGB')).astype(np.float32); pd, pn, pa = L('plywood_diff'), L('plywood_nor_gl'), L('plywood_arm'); wd, wn, wa = L('raw_plank_wall_diff'), L('raw_plank_wall_nor_gl'), L('raw_plank_wall_arm')
    A = np.full((S, S, 3), 110, np.float32); Nn = np.full((S, S, 3), (128, 128, 255), np.float32); O = np.full((S, S, 3), (255, 190, 0), np.float32)
    def noise(w, h, s, sy=None): a = gaussian_filter(q.rand(h, w), (sy or s, s), mode='wrap'); a -= a.min(); return a / a.max()
    def rs(a, w, h): return np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)).astype(np.float32)
    def screws(d, xs, ys):
        for x in xs:
            for y in ys: d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(92, 90, 86)); d.line([x - 2, y, x + 2, y], fill=(40, 38, 36)); d.line([x, y - 2, x, y + 2], fill=(40, 38, 36))
    for n, off, tint in (('side', 0, 1.36), ('end', 300, 1.30), ('lid', 560, 1.26)):
        x, y, w, h = REG[n]; k = .82; a = lambda t: rs(np.roll(t, -off, 0)[:int(h / k), :int(w / k)], w, h); c = a(pd) * tint; g = c.mean(-1, keepdims=True); c = c * .66 + g * .34 * np.array([1.08, 1.01, .88]); b = round(B * D); X, Y = np.meshgrid(np.arange(w), np.arange(h)); e = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)).astype(float)
        im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); m = Image.new('L', (w * 2, h * 2)); d = ImageDraw.Draw(m); F = lambda s: ImageFont.truetype(font, int(s * 2)); t = lambda x, y, s, z, an='mm': d.text((x * 2, y * 2), s, font=F(z), fill=255, anchor=an)
        def up(x, y, r): [(d.polygon([(2 * (x + o), 2 * (y - r)), (2 * (x + o + r * .5), 2 * (y - r * .35)), (2 * (x + o - r * .5), 2 * (y - r * .35))], fill=255), d.rectangle([2 * (x + o - r * .17), 2 * (y - r * .4), 2 * (x + o + r * .17), 2 * (y + r * .7)], fill=255)) for o in (-r * .62, r * .62)]; d.rectangle([2 * (x - r * 1.2), 2 * (y + r * .86), 2 * (x + r * 1.2), 2 * (y + r)], fill=255)
        if n == 'side': t(196, 118, '취급주의', 52); t(196, 164, 'HANDLE WITH CARE', 19); up(500, 118, 34); t(590, 104, 'NO. 0417', 21); t(590, 132, '총무게 86kg', 19); t(590, 158, '이 면을 위로', 19)
        if n == 'end': t(w / 2, 82, 'NO. 0417', 24)
        s_ = np.asarray(m.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255 * np.clip((noise(w, h, 1.2) * .5 + noise(w, h, 14) * .5 - .22) * 7, 0, 1) * .80; c = np.asarray(im).astype(np.float32); c = c * (1 - s_[..., None]) + np.array([34, 32, 30]) * s_[..., None]
        sh = 1.
        if n != 'lid': dd = np.minimum(np.minimum(e - b, 1e3), np.abs(X - w / 2) - b / 2 if n == 'side' else 1e3); sh = .62 + .38 * np.clip(dd / 15, 0, 1); sh = np.where(dd < 0, .5, sh)
        else: dd = np.minimum(np.minimum(np.abs(X - w / 2), np.abs(X - .075 * D)), np.abs(X - (w - .075 * D))) - .0375 * D; sh = .68 + .32 * np.clip(dd / 12, 0, 1)
        dirt = noise(w, h, 46) * .6 + noise(w, h, 9) * .4; wet = np.clip((noise(w, h, 26) - .60) * 5, 0, 1) * np.clip((Y / h - .25) * 1.6, 0, 1); c = c * sh[..., None] * (1.06 - .26 * dirt[..., None]); c = c * (1 - .30 * wet[..., None] * np.array([.9, 1., 1.05]))
        for _ in range(26): x0, y0 = q.uniform(0, w), q.uniform(0, h); an, l = q.normal(0, .5), q.uniform(10, 90); k_ = Image.new('L', (w, h)); ImageDraw.Draw(k_).line([x0, y0, x0 + l * np.cos(an), y0 + l * np.sin(an)], fill=int(q.uniform(50, 150)), width=1); k_ = np.asarray(k_)[..., None] / 255.; c = c * (1 - k_ * .5) + np.array([196, 170, 132]) * k_ * .5
        im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); A[y:y + h, x:x + w] = np.asarray(im); v = a(pn); Nn[y:y + h, x:x + w] = v; r = a(pa); O[y:y + h, x:x + w] = np.stack([np.clip(255 * sh, 0, 255), np.clip(r[..., 1] * .6 + 86, 150, 235), 0 * r[..., 2]], -1)
    rows = (24, 79, 128, 185, 244, 303, 358, 409, 465, 516, 566, 620, 676, 729, 779, 832, 886, 941)                                  # 널빤지 벽 사진의 이음매. 널 하나씩 떼어 쓴다
    for i, (x, y, w, h) in enumerate(STR):
        c0 = rows[(1, 3, 4, 6, 8, 10, 11, 13, 15, 16)[i]] + 5; tk = lambda t: rs(t[c0:c0 + 42], w, h)
        c = tk(wd); g = c.mean(); c = (c * (.70 + .30 * 150 / max(60, g))) * np.array([.86, .84, .80]); c = c * .62 + c.mean(-1, keepdims=True) * .38 * np.array([1.12, 1.03, .86]); Y = np.arange(h)[:, None]; ed = np.clip(np.minimum(Y, h - 1 - Y) / 3., 0, 1); c = c * (.72 + .28 * ed)[..., None] * (1.05 - .22 * noise(w, h, 30, 8)[..., None]); im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); screws(ImageDraw.Draw(im), range(14 + 9 * i, w, 118), (h * .3, h * .7)); A[y:y + h + 2, x:x + w] = np.asarray(im.resize((w, h + 2))); Nn[y:y + h, x:x + w] = tk(wn); O[y:y + h, x:x + w] = np.stack([np.full((h, w), 255.), np.clip(tk(wa)[..., 1] * .7 + 60, 150, 235), np.zeros((h, w))], -1)
    x, y, w, h = REG['metal']; f = noise(w, h, 14) * .6 + noise(w, h, 3) * .4; r = np.clip((noise(w, h, 9) * .6 + noise(w, h, 2.4) * .4 - .60) * 5, 0, .85)[..., None]; c = np.array([150, 152, 152]) * (.62 + .4 * f[..., None]) * (1 - r) + np.array([112, 66, 38]) * (.6 + .6 * f[..., None]) * r; A[y:y + h, x:x + w] = c; O[y:y + h, x:x + w] = np.concatenate([np.full((h, w, 1), 255.), 120 + 90 * r, 235 * (1 - r)], -1)
    im = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for i in range(6):
        for j in range(6): cx, cy = x + 8 + 8 + i * 32 - (i % 2) * 0, y + 8 + 8 + j * 23; d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(74, 72, 70)); d.point((cx, cy), fill=(200, 200, 200))
    sv = lambda a, n, k: (a if isinstance(a, Image.Image) else Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))).save(f'{out}/stage/plybox_{n}.webp', quality=k, method=5); sv(im, 'diff', 84); sv(Nn, 'nor_gl', 88); sv(O, 'arm', 80)

def nomark():
    """마을 궤짝(wooden_crate_02)에 새겨진 머리글자를 지운다. 위쪽의 같은 결을 옮겨 덮는다"""
    for n, k in (('diff', 84), ('arm', 80), ('nor_gl', 88)):
        f = f'{out}/stage/wooden_crate_02_{n}.webp'; a = np.asarray(Image.open(f).convert('RGB')).astype(np.float32); X, Y = np.meshgrid(np.arange(S), np.arange(S)); m = np.zeros((S, S), np.float32)
        for x0, x1, y0, y1 in ((22, 152, 738, 862), (246, 374, 746, 874)): m = np.maximum(m, np.clip(np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)) / 9., 0, 1))
        b = np.roll(a, 132, 0); Image.fromarray(np.clip(a * (1 - m[..., None]) + b * m[..., None], 0, 255).astype(np.uint8)).save(f, quality=k, method=5)

def swap(name, G, G2):
    f = f'{out}/map/{name}.json'; j = json.load(open(f)); B_ = bytearray(gzip.decompress(base64.b64decode(j['gz']))); q = j['props'].get('wooden_crate_02')
    if q is None: print(name, '이미 바뀌었다'); return
    def old(r): a = lambda k, t, w: np.frombuffer(bytes(B_[r[k][0]:r[k][0] + r[k][1] * np.dtype(t).itemsize]), t).reshape(-1, w); return a('p', '<u2', 3) / 65535 * r['k'] + np.array(r['lo']), a('n', '<i2', 3) / 32767
    def new(r, g):
        P, N, U, I = g; assert len(P) <= r['v'] and len(I) <= r['ix'][1], (name, len(P), r['v'], len(I), r['ix'][1]); lo, k = P.min(0), float((P.max(0) - P.min(0)).max()); ul, uk = U.min(0), float((U.max(0) - U.min(0)).max())
        for n, a in (('p', np.round((P - lo) / k * 65535).astype('<u2')), ('n', np.clip(np.round(N * 32767), -32767, 32767).astype('<i2')), ('uv', np.round((U - ul) / uk * 65535).astype('<u2')), ('ix', I.astype('<u2'))): b = a.tobytes(); B_[r[n][0]:r[n][0] + len(b)] = b; r[n] = [r[n][0], int(a.size)]
        r.update(v=len(P), lo=lo.round(5).tolist(), k=k, ul=ul.round(5).tolist(), uk=uk)
    M = len(q['at']) // 16; row = (q['row'], q['lod']['row']); n_ = q['v']; po, no = old(q); new(q, G); new(q['lod'], G2); q['mats'] = [[dict(base='plybox_diff', orm='plybox_arm', normal='plybox_nor_gl'), 0, len(G[3]), q['mats'][0][3]]]; q['lod']['g'] = [[0, len(G2[3])]]
    j['props'] = {('plybox' if k == 'wooden_crate_02' else k): v for k, v in j['props'].items()}; j['gz'] = base64.b64encode(gzip.compress(bytes(B_), 9)).decode(); OUT = [(f, j)]
    for t in ('day', 'night'):
        f2 = f'{out}/map/{name}_{t}.json'; l = json.load(open(f2)); b = bytearray(gzip.decompress(base64.b64decode(l['gz']))); o, sz = l['light']['d']; a = np.frombuffer(bytes(b[o:o + sz]), np.uint8).reshape(-1, 4).copy()
        src_ = a[row[0]:row[0] + n_ * M, :3].reshape(M, n_, 3).astype(np.float64); lv = src_.mean((0, 2)); C_ = {}
        for x in range(3):                                                                               # 방향마다 바깥 면의 점만 쓴다. 옛 궤짝의 안쪽과 틈에 숨은 점은 캄캄하다
            for s in (-1, 1): c = np.nonzero((no[:, x] * s > .75) & (po[:, x] * s > (po[:, x] * s).max() - .10))[0]; C_[x, s] = c[lv[c] > .6 * np.median(lv[c])] if s > 0 or x != 1 else c
        for r, g in zip(row, (G, G2)):
            v = np.zeros((M, len(g[0]), 3))
            for i, (p, n) in enumerate(zip(g[0], g[1])): x = int(np.abs(n).argmax()); c = C_[x, 1 if n[x] > 0 else -1]; d = np.linalg.norm((po[c] - p) * [1 if k != x else .2 for k in range(3)], axis=1); o_ = np.argsort(d)[:10]; w = 1 / (d[o_] ** 2 + 6e-4); v[:, i] = (src_[:, c[o_]] * (w / w.sum())[None, :, None]).sum(1)
            a[r:r + len(g[0]) * M, :3] = np.clip(np.round(v), 0, 255).reshape(-1, 3)
        b[o:o + sz] = a.tobytes(); l['gz'] = base64.b64encode(gzip.compress(bytes(b), 9)).decode(); OUT.append((f2, l))
    for f_, o in OUT: json.dump(o, open(f_, 'w'), separators=(',', ':'))
    print(name, M, '개', n_, '→', len(G[0]), '점')
if __name__ == '__main__':
    G, G2 = build(), build(True); print('점', len(G[0]), '삼각형', len(G[3]) // 3, '먼 것', len(G2[0]), len(G2[3]) // 3, '크기', G[0].min(0).round(3), G[0].max(0).round(3)); paint(); [nomark() if m == 'nomark' else swap(m, G, G2) for m in MAPS]
