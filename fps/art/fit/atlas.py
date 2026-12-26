"""세간에 쓰는 무늬판 하나(2048): 나무, 천, 쇠, 골판지의 결과 서류, 달력, 화면, 책등처럼 그린 것들.
python atlas.py 무늬폴더(Poly Haven, CC0) 글꼴.ttf 받는폴더 → fit_base.webp, fit_nr.webp(RG 요철, B 거칠기 배수), fitcells.json"""
import sys, os, json, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter; from math import *
TX, FN, OUT = sys.argv[1:4]; S = 2048; B = Image.new('RGB', (S, S), (128, 128, 128)); H = np.zeros((S, S), np.float32); RG = np.full((S, S), .5, np.float32); CELL = {}; R = np.random.RandomState(8); F = lambda s: ImageFont.truetype(FN, int(s)); PAD = 4
ITEM = []
def put(n, im, size=1., h=None, k=0., ro=.5):
    """n 칸에 그림을 놓는다. size: 칸의 가로가 나타내는 길이(m), h: 높이 그림(없으면 밝기로), k: 요철 세기, ro: 거칠기 배수의 절반"""
    im = im.convert('RGB'); ITEM.append((n, im, size, (np.asarray(im.convert('L')).astype(np.float32) / 255 if h is None else np.asarray(h, np.float32)) * k, ro))
def layout():
    """키가 큰 것부터 줄 맞춰 놓는다"""
    SH = []
    for n, im, size, g, ro in sorted(ITEM, key=lambda q: (-q[1].height, -q[1].width)):
        w, hh = im.size; W, HH = w + 2 * PAD, hh + 2 * PAD; q = next((q for q in SH if q[1] >= HH and q[2] + W <= S), None)
        if q is None: y = SH[-1][0] + SH[-1][1] if SH else 0; assert y + HH <= S, ('자리가 없다', n, y); q = [y, HH, 0]; SH.append(q)
        x, y = q[2], q[0]; q[2] += W; a = np.pad(np.asarray(im), ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'); B.paste(Image.fromarray(a), (x, y)); H[y:y + HH, x:x + W] = np.pad(g, PAD, 'edge'); RG[y:y + HH, x:x + W] = np.pad(np.broadcast_to(np.asarray(ro, np.float32), (hh, w)), PAD, 'edge'); CELL[n] = [(x + PAD) / S, (y + PAD) / S, (x + PAD + w) / S, (y + PAD + hh) / S, [size, size * hh / w]]
    return SH[-1][0] + SH[-1][1]
def tx(n, s, m='Color', crop=1.): i = Image.open(f'{TX}/{n}/{m}.jpg').convert('RGB'); c = int(i.width * crop); return i.crop((0, 0, c, c)).resize((s, s), Image.LANCZOS)
def neutral(im, mean=.62, con=1., sat=0.):
    """빛깔을 빼고 밝기만 남긴다. 점마다 빛깔을 곱해 쓴다"""
    a = (np.asarray(im).astype(np.float32) / 255) ** 2.2; l = a @ [.3, .6, .1]; l = l / l.mean(); q = a / a.mean((0, 1)); o = np.clip((l[..., None] * (1 - sat) + q * sat - 1) * con + 1, .05, 2.2) * mean; return Image.fromarray((np.clip(o, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
def noise(w, h, f, o=4, sd=0):
    r = np.random.RandomState(sd); a = np.zeros((h, w), np.float32); k = 1.
    for i in range(o): g = r.rand(max(2, int(f * h / w) + 2), int(f) + 2).astype(np.float32); a += np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC)) * k; f *= 2.1; k *= .55
    return (a - a.min()) / (a.max() - a.min())
def worn(im, amt=.10, sd=1, yellow=.06):
    """종이: 누렇게 바래고 접힌 자국이 있다"""
    a = np.asarray(im.convert('RGB')).astype(np.float32); h, w = a.shape[:2]; n = noise(w, h, 3, 4, sd)[..., None]; u, v = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1.4, h)); e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1.4 - v)); e = np.clip(1 - e * 9, 0, 1)[..., None]; a *= 1 - amt * n - amt * .9 * e; a *= np.array([1, 1 - yellow * .55, 1 - yellow * 2]); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def text(d, s, x, y, z, c, an='la'): d.text((x, y), s, font=F(z), fill=c, anchor=an)
def lines(d, x, y, w, n, dy, c=(96, 98, 100), th=1, sd=0):
    r = np.random.RandomState(sd)
    for i in range(n):
        u = x; e = x + w * (r.uniform(.55, 1.) if r.rand() < .35 else r.uniform(.92, 1.))
        while u < e: k = r.uniform(4, 15); d.rectangle([u, y + i * dy, min(e, u + k), y + i * dy + th], fill=c); u += k + r.uniform(2, 4)
# ---- 결 ----
put('wood', neutral(tx('plywood', 384), .60, 1.15, .35), 1.0, k=2.2, ro=.5)
put('plank', neutral(tx('brown_planks_03', 384), .50, 1.2, .3), 1.3, k=5., ro=.5)
def metalp(s=384, th=.80):
    """칠한 쇠: 긁힌 자국, 손때, 모서리에서 일어난 녹"""
    n = noise(s, s, 5, 5, 3); m = noise(s, s, 60, 2, 4); a = .81 + .07 * (n - .5) + .035 * (m - .5); im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert('L'); d = ImageDraw.Draw(im); r = np.random.RandomState(5)
    for i in range(70): x, y, t, l = r.rand() * s, r.rand() * s, r.normal(0, .5) + (pi / 2 if r.rand() < .4 else 0), r.exponential(26); v = int(r.uniform(150, 245)); d.line([x, y, x + cos(t) * l, y + sin(t) * l], fill=v, width=1)
    im = im.filter(ImageFilter.GaussianBlur(.5)); o = np.asarray(im).astype(np.float32)[..., None].repeat(3, 2); q = noise(s, s, 14, 4, 9); ch = np.clip((q - th) * 26, 0, 1)[..., None]; ed = np.clip((q - th + .025) * 26, 0, 1)[..., None]; o = o * (1 - ed * .28); o = o * (1 - ch) + np.array([92, 58, 38.]) * (0.7 + .6 * m[..., None]) * ch; return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)), 1 - ch[..., 0], .46 + .10 * n + .30 * ch[..., 0]
m, h, r_ = metalp(384, .93); put('metal', m, 1.1, h, 3., r_); m, h, r_ = metalp(256, .84); put('metalw', m, .9, h, 3., r_)
put('rust', tx('rusty_metal_02', 256), .8, k=3.4, ro=.62); put('galv', neutral(tx('corrugated_iron', 256, crop=.16), .62, .8), .5, k=.8, ro=.5)
def spir():
    """나선으로 말아 만든 바람 통로: 한 칸이 둘레 한 바퀴와 길이 1.2m"""
    w, h = 128, 252; u, v = np.meshgrid(np.arange(w) / w, np.arange(h) / h); q = (v * 9 + u) % 1; d = np.abs(q - .5) * h / 9; e = np.clip(1.6 - np.abs(d - 0) * .55, 0, 1); im = np.asarray(neutral(tx('corrugated_iron', 256, crop=.16), .60, .8).resize((w, h))).astype(np.float32); st = noise(w, h, 5, 4, 77)[..., None]; im = im * (1 - .30 * np.clip(np.abs(d - 3.2) < 1.2, 0, 1)[..., None]) * (.86 + .22 * st); return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)), e
m, h = spir(); put('spir', m, 1., h, 2.2, .5)
put('linen', neutral(tx('rough_linen', 256, crop=.42), .62, 1.1), .40, k=5., ro=.62); put('sack', neutral(tx('hessian_230', 256, crop=.6), .56, 1.05, .4), .36, k=6., ro=.62)
def tiled(im, n): a = np.asarray(im.resize((im.width // n, im.height // n), Image.LANCZOS)); return Image.fromarray(np.tile(a, (n, n, 1)))
put('burlap', neutral(tiled(tx('hessian_230', 255), 3), .58, 1.0, .4), 1.1, k=4., ro=.62); put('vinyl', neutral(tx('fabric_leather_02', 256, crop=.7), .60, .8), .7, k=1.6, ro=.44)
def ribs(s, n, d): x = np.arange(s) / s; return np.broadcast_to((.5 + .5 * np.cos(x * n * TAU))[None] if d else (.5 + .5 * np.cos(x * n * TAU))[:, None], (s, s))
TAU = 2 * pi
def card(s=256): n = noise(s, s, 6, 5, 12); g = noise(s, s, 90, 2, 13); q = ribs(s, 52, 0); a = np.array([171, 132, 88.])[None, None] * (.90 + .13 * n[..., None] + .05 * (g[..., None] - .5) + .018 * (q[..., None] - .5)); st = noise(s, s, 3, 4, 14); a *= (1 - .22 * np.clip((st - .62) * 5, 0, 1))[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
put('card', card(), .7, k=1.6, ro=.55); put('plaster', neutral(tx('white_plaster_02', 256), .62, .9), 1.2, k=2.5, ro=.56); put('conc', neutral(tx('concrete_floor_worn_001', 256), .60, 1.2), 1.4, k=4., ro=.56); put('chk', neutral(tx('metal_plate', 192, crop=.5), .5, 1.), .5, k=6., ro=.5)
def mat(s=256):
    """갈대 돗자리"""
    y, x = np.mgrid[0:s, 0:s] / s; w = .5 + .5 * np.cos(x * 40 * TAU); v = np.sign(np.sin(y * 12 * TAU)) * np.sign(np.sin(x * 20 * TAU)); n = noise(s, s, 8, 5, 20); g = np.random.RandomState(3).rand(1, s).repeat(s, 0); a = np.array([176, 146, 92.]) * (.62 + .30 * w[..., None] + .08 * v[..., None] + .16 * (n[..., None] - .5) + .10 * (g[..., None] - .5)); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), w * .8 + v * .2
m, h = mat(); put('mat', m, .6, h, 5., .6); put('tarp', neutral(tx('rough_linen', 192, crop=.3), .62, .5), .35, k=2., ro=.42); put('flat', Image.new('RGB', (48, 48), (255, 255, 255)), 9., k=0, ro=.5)
# ---- 천의 무늬 ----
def cloth(im, f=1.): a = np.asarray(im).astype(np.float32); h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]; q = .5 + .25 * np.sin(x * 2.3) + .25 * np.sin(y * 2.3); n = noise(w, h, 5, 5, 31); a *= (.84 + .10 * q + .22 * (n - .5))[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), q
def rug(w, h, pal, sd):
    """매듭 깔개: 겹테와 마름모 셋"""
    r = np.random.RandomState(sd); im = Image.new('RGB', (w, h), pal[0]); d = ImageDraw.Draw(im); q = [int(v * w) for v in (.03, .06, .15, .17, .20)]
    for i, k in enumerate(q): d.rectangle([k, k, w - k, h - k], fill=pal[(1, 2, 3, 1, 0)[i]])
    st = int(w * .055); m = (q[1] + q[2]) // 2
    for x in range(q[2], w - q[2], st):
        for y in (m, h - m): d.polygon([(x, y - st * .42), (x + st * .42, y), (x, y + st * .42), (x - st * .42, y)], fill=pal[(x // st) % 2 * 3 + 1])
    for y in range(q[2], h - q[2], st):
        for x in (m, w - m): d.polygon([(x, y - st * .42), (x + st * .42, y), (x, y + st * .42), (x - st * .42, y)], fill=pal[(y // st) % 2 * 3 + 1])
    n = max(1, round((h - 2 * q[4]) / (w * .42))); cy = [q[4] + (i + .5) * (h - 2 * q[4]) / n for i in range(n)]
    for i, y in enumerate(cy):
        for k, c in ((.27, 3), (.235, 1), (.18, 2), (.12, 0), (.07, 3), (.03, 1)): a = w * k; b = min(a * 1.1, (h - 2 * q[4]) / n * .5); z = [(w / 2 + a * cos(t) * (1 if j % 2 else .86), y + b * sin(t) * (1 if j % 2 else .86)) for j, t in enumerate(np.linspace(0, TAU, 17)[:-1])]; d.polygon(z, fill=pal[c])
        for e in (-1, 1): x = w / 2 + e * w * .29; d.polygon([(x, y - w * .05), (x + e * w * .03, y), (x, y + w * .05), (x - e * w * .03, y)], fill=pal[2])
    a = np.asarray(im).astype(np.float32); k = 1 + (np.repeat(r.rand(h // 3 + 1), 3)[:h, None, None] - .5) * .16; return Image.fromarray(np.clip(a * k, 0, 255).astype(np.uint8))
K1 = [(122, 30, 26), (30, 38, 62), (196, 160, 104), (212, 196, 160), (160, 92, 40)]; K2 = [(44, 70, 82), (118, 36, 28), (206, 188, 150), (182, 128, 62), (28, 32, 42)]
for n, w, h, p, sd in (('rug1', 256, 400, K1, 1), ('rug2', 200, 320, K2, 2)): m, q = cloth(rug(w, h, p, sd)); put(n, m, 1., q, 2.4, .62)
def stripes(w, h, L, sd):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im); y = 0; r = np.random.RandomState(sd)
    while y < h:
        for t, c in L:
            d.rectangle([0, y, w, y + t], fill=c)
            if t > 13:
                for x in range(0, w, 14): d.polygon([(x + 7, y + 2), (x + 12, y + t / 2), (x + 7, y + t - 2), (x + 2, y + t / 2)], fill=L[(L.index((t, c)) + 2) % len(L)][1])
            y += t
    return im
m, q = cloth(stripes(256, 256, [(20, (150, 44, 34)), (5, (222, 204, 160)), (9, (34, 54, 78)), (5, (222, 204, 160)), (18, (190, 122, 44)), (6, (38, 38, 40)), (12, (206, 190, 156))], 1)); put('blan1', m, .9, q, 3., .62)
m, q = cloth(stripes(256, 256, [(26, (196, 184, 158)), (4, (70, 84, 78)), (4, (196, 184, 158)), (4, (70, 84, 78)), (30, (176, 160, 128)), (6, (118, 70, 48))], 2)); put('blan2', m, .9, q, 3., .62)
def mink(s=256):
    """꽃무늬 담요"""
    im = Image.new('RGB', (s, s), (124, 34, 44)); d = ImageDraw.Draw(im); r = np.random.RandomState(4)
    for i in range(9):
        x, y = r.rand(2) * s; z = r.uniform(24, 44)
        for q in range(7): t = q * .9 + r.rand(); l = z * 1.7; d.ellipse([x + cos(t) * l - z * .4, y + sin(t) * l - z * .22, x + cos(t) * l + z * .4, y + sin(t) * l + z * .22], fill=(54, 74, 52))
        for g in range(4):
            c = [(226, 170, 164), (206, 112, 112), (232, 196, 178), (176, 60, 66)][g]
            for q in range(6): t = q * 1.05 + g * .5; l = z * (.62 - g * .15); e = z * (.44 - g * .09); d.ellipse([x + cos(t) * l - e, y + sin(t) * l - e, x + cos(t) * l + e, y + sin(t) * l + e], fill=c)
    return im.filter(ImageFilter.GaussianBlur(1.6))
m, q = cloth(mink()); put('blan3', m, .9, noise(256, 256, 70, 2, 5), 1.4, .64); m, q = cloth(tx('fabric_pattern_05', 192)); put('chkr', m, .6, q, 2., .62); m, q = cloth(tx('fabric_pattern_07', 160)); put('ging', m, .5, q, 2., .62)
def cush(s, a, b, c):
    im = Image.new('RGB', (s, s), a); d = ImageDraw.Draw(im)
    for k, q in ((.44, b), (.38, a), (.30, c), (.22, b), (.12, a), (.05, c)): r = s * k; d.polygon([(s / 2, s / 2 - r), (s / 2 + r, s / 2), (s / 2, s / 2 + r), (s / 2 - r, s / 2)], fill=q)
    for x in range(0, s, 16):
        for y in (6, s - 6): d.ellipse([x + 4, y - 4, x + 12, y + 4], fill=c)
    return im
for i, p in enumerate((((132, 40, 32), (214, 188, 132), (36, 52, 72)), ((58, 82, 88), (206, 178, 124), (140, 52, 34)), ((176, 124, 52), (92, 34, 28), (224, 206, 166)))): m, q = cloth(cush(144, *p)); put(f'cush{i}', m, .45, q, 2.4, .62)
# ---- 종이 ----
W_, H_ = 118, 166
def doc(k):
    r = np.random.RandomState(40 + k); bg = [(236, 234, 226), (240, 238, 232), (232, 228, 214), (238, 236, 230), (226, 232, 236), (236, 226, 200), (238, 238, 236), (230, 228, 220)][k]; im = Image.new('RGB', (W_, H_), bg); d = ImageDraw.Draw(im); ink = (62, 64, 68)
    if k == 0: text(d, '작업 일지', W_ / 2, 8, 12, ink, 'ma'); [d.line([8, 30 + i * 12, W_ - 8, 30 + i * 12], fill=(120, 124, 128)) for i in range(11)]; [d.line([x, 30, x, 150], fill=(120, 124, 128)) for x in (8, 34, 78, W_ - 8)]; [lines(d, 38, 35 + i * 12, 36, 1, 1, (70, 80, 130), 1, i) for i in range(8)]
    elif k == 1: text(d, '출고 전표', 10, 8, 11, (150, 40, 34)); d.rectangle([W_ - 34, 6, W_ - 8, 24], outline=(150, 40, 34)); lines(d, 10, 32, 98, 5, 6, ink, 1, 1); d.rectangle([10, 66, W_ - 10, 150], outline=(150, 60, 54)); [d.line([10, 66 + i * 12, W_ - 10, 66 + i * 12], fill=(190, 120, 114)) for i in range(7)]; lines(d, 14, 71, 60, 6, 12, (60, 70, 130), 1, 2)
    elif k == 2: lines(d, 10, 12, 98, 22, 6.6, (84, 84, 86), 1, 3)
    elif k == 3:
        text(d, '도면 A-3', 8, 150, 8, ink); d.rectangle([5, 5, W_ - 5, H_ - 5], outline=ink); d.rectangle([18, 22, 92, 76], outline=ink); d.ellipse([34, 32, 70, 68], outline=ink); d.line([52, 20, 52, 80], fill=(150, 60, 50)); d.line([16, 50, 96, 50], fill=(150, 60, 50)); d.rectangle([22, 92, 88, 130], outline=ink); d.line([22, 92, 88, 130], fill=ink)
    elif k == 4: [d.line([6, 18 + i * 9, W_ - 6, 18 + i * 9], fill=(172, 190, 206)) for i in range(16)]; [lines(d, 10, 14 + i * 9, 90, 1, 1, (44, 56, 120), 1, 60 + i) for i in range(11)]
    elif k == 5: text(d, '메 모', 10, 8, 13, ink); [d.line([10, 40 + i * 15, 60 + r.randint(44), 38 + i * 15 + r.randint(5)], fill=(50, 50, 56), width=2) for i in range(5)]
    elif k == 6: text(d, '재고 현황', W_ / 2, 8, 11, ink, 'ma'); [d.rectangle([14 + i * 15, 100 - v, 24 + i * 15, 100], fill=(76, 112, 150)) for i, v in enumerate((24, 40, 58, 36, 66, 50))]; d.line([10, 100, W_ - 10, 100], fill=ink); lines(d, 10, 112, 96, 6, 7, ink, 1, 6)
    else: text(d, '점검표', W_ / 2, 8, 12, ink, 'ma'); [(d.rectangle([10, 32 + i * 13, 18, 40 + i * 13], outline=ink), lines(d, 24, 35 + i * 13, 74, 1, 1, ink, 1, 70 + i), i % 3 and d.line([11, 36 + i * 13, 14, 39 + i * 13, 20, 30 + i * 13], fill=(180, 40, 30), width=2)) for i in range(9)]
    return worn(im, .12, 50 + k, .02 + .05 * (k % 3))
for k in range(8): put(f'doc{k}', doc(k), .21, k=0, ro=.58)
def news():
    w, h = 190, 270; im = Image.new('RGB', (w, h), (214, 208, 192)); d = ImageDraw.Draw(im); text(d, '해안일보', w / 2, 6, 24, (26, 26, 28), 'ma'); d.line([8, 38, w - 8, 38], fill=(40, 40, 40), width=2); text(d, '항만 파업 열흘째', 10, 44, 17, (30, 30, 32)); d.rectangle([10, 72, 108, 138], fill=(120, 118, 112)); g = noise(98, 66, 6, 4, 7); im.paste(Image.fromarray((70 + g * 120).astype(np.uint8)), (10, 72)); [lines(d, x, y, 50, n, 5, (92, 90, 86), 1, x + y) for x, y, n in ((116, 74, 34), (10, 146, 22), (64, 146, 22))]; text(d, '날씨', 118, 250, 9, (40, 40, 40)); return worn(im, .16, 77, .10)
put('news', news(), .4, k=0, ro=.6)
def cal():
    w, h = 176, 250; im = Image.new('RGB', (w, h), (240, 238, 232)); d = ImageDraw.Draw(im); q = noise(w, 104, 4, 5, 21); y = np.linspace(0, 1, 104)[:, None]; sk = np.stack([np.interp(y, [0, 1], [96, 206]), np.interp(y, [0, 1], [142, 210]), np.interp(y, [0, 1], [184, 204])], -1).repeat(w, 1); m = 54 + 34 * noise(w, 8, 5, 3, 22)[0] - 16; mm = np.arange(104)[:, None] > m[None]; sk[mm] = (np.array([64, 88, 60]) * (.6 + .7 * q[..., None]))[mm]; sk[90:] = sk[90:] * .4 + np.array([70, 110, 130]) * .6; im.paste(Image.fromarray(np.clip(sk, 0, 255).astype(np.uint8)), (0, 0)); text(d, '10', 12, 108, 38, (170, 40, 34)); text(d, '한빛기공', w - 10, 124, 13, (60, 62, 66), 'ra')
    for i in range(7): text(d, '일월화수목금토'[i], 18 + i * 23.4, 156, 10, (180, 40, 34) if i == 0 else (70, 72, 76), 'ma')
    for n in range(31): i = n + 3; text(d, str(n + 1), 18 + (i % 7) * 23.4, 170 + (i // 7) * 14, 11, (190, 44, 36) if i % 7 == 0 else (50, 52, 56), 'ma')
    for n in (4, 11, 18): i = n + 3; x, y = 18 + (i % 7) * 23.4, 177 + (i // 7) * 14; d.ellipse([x - 8, y - 7, x + 8, y + 6], outline=(40, 60, 160), width=2)
    return worn(im, .08, 78, .03)
put('cal', cal(), .35, k=0, ro=.56)
def vcal():
    w, h = 150, 210; im = Image.new('RGB', (w, h), (232, 222, 196)); d = ImageDraw.Draw(im); y = np.linspace(0, 1, 100)[:, None]; sk = np.stack([np.interp(y, [0, 1], [70, 224]), np.interp(y, [0, 1], [126, 190]), np.interp(y, [0, 1], [170, 140])], -1).repeat(w, 1); im.paste(Image.fromarray(sk.astype(np.uint8)), (0, 0)); d.polygon([(0, 100), (0, 74), (40, 60), (86, 80), (150, 58), (150, 100)], fill=(168, 112, 62)); d.ellipse([98, 22, 118, 42], fill=(244, 222, 160)); [(d.line([x, 96, x + 3, 64], fill=(60, 44, 30), width=3), [d.line([x + 3, 64, x + 3 + 18 * cos(t), 64 + 10 * sin(t)], fill=(46, 72, 40), width=3) for t in np.linspace(-.4, 3.5, 8)]) for x in (30, 116)]; [text(d, str(n + 1), 16 + (n % 7) * 20, 112 + n // 7 * 18, 12, (60, 50, 40) if n % 7 != 5 else (170, 50, 30), 'ma') for n in range(30)]; return worn(im, .2, 79, .10)
put('vcal', vcal(), .3, k=0, ro=.58)
def poster(k):
    if k == 0: w, h = 190, 268; im = Image.new('RGB', (w, h), (236, 196, 52)); d = ImageDraw.Draw(im); d.rectangle([8, 8, w - 8, h - 8], outline=(28, 28, 30), width=5); text(d, '안전모', w / 2, 20, 44, (28, 28, 30), 'ma'); d.pieslice([46, 84, 144, 182], 180, 360, fill=(240, 240, 236), outline=(28, 28, 30), width=4); d.rounded_rectangle([34, 130, 156, 144], 6, fill=(240, 240, 236), outline=(28, 28, 30), width=4); d.rectangle([90, 84, 100, 130], fill=(60, 120, 80)); text(d, '반드시 착용', w / 2, 166, 28, (150, 30, 24), 'ma'); lines(d, 24, 212, 142, 5, 9, (40, 40, 42), 2, 4)
    elif k == 1: w, h = 260, 186; im = Image.new('RGB', (w, h), (230, 228, 216)); d = ImageDraw.Draw(im); text(d, '공장 배치도', 12, 8, 17, (40, 44, 50)); [d.rectangle(q, fill=c, outline=(70, 74, 78), width=2) for q, c in (((20, 40, 96, 124), (196, 208, 214)), ((150, 36, 236, 92), (214, 200, 184)), ((86, 138, 176, 172), (204, 212, 190)), ((150, 104, 236, 132), (220, 214, 170)))]; d.line([122, 34, 122, 176], fill=(150, 152, 150), width=14); d.ellipse([112, 60, 130, 78], outline=(180, 40, 34), width=3); [text(d, s, x, y, 11, (50, 52, 56), 'mm') for s, x, y in (('창고', 58, 82), ('사무동', 193, 64), ('차고', 131, 155), ('야적장', 193, 118))]
    elif k == 2:
        w, h = 180, 250; im = Image.new('RGB', (w, h), (198, 214, 216)); d = ImageDraw.Draw(im); text(d, '5S 운동', w / 2, 12, 32, (24, 70, 96), 'ma'); [(d.rounded_rectangle([14, 62 + i * 36, w - 14, 92 + i * 36], 5, fill=(240, 242, 238)), text(d, s, 24, 66 + i * 36, 18, (150, 40, 34)), lines(d, 74, 72 + i * 36, 80, 2, 8, (90, 92, 96), 2, i)) for i, s in enumerate(('정리', '정돈', '청소', '청결', '습관'))]
    return worn(im, .12, 80 + k, .03)
for k in range(3): put(f'post{k}', poster(k), .5, k=0, ro=.5)
def board():
    w, h = 400, 210; im = Image.new('RGB', (w, h), (228, 231, 230)); d = ImageDraw.Draw(im); q = noise(w, h, 5, 4, 90); a = np.asarray(im).astype(np.float32) * (1 - .10 * q[..., None]); im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im); bl, rd, bk = (44, 62, 130), (170, 48, 42), (50, 52, 56); text(d, '10월 생산 계획', 16, 10, 22, bk); d.line([14, 40, 190, 42], fill=rd, width=3); [d.line([16, 60 + i * 24, 230, 60 + i * 24 + (i % 2)], fill=(120, 124, 130), width=1) for i in range(6)]; [d.line([x, 58, x + 1, 182], fill=(120, 124, 130)) for x in (16, 70, 124, 178, 230)]; [text(d, ['3동', '4동', '출하', '정비'][i], 24, 88 + i * 24, 15, bk) for i in range(4)]; [text(d, str(v), 82 + (i % 3) * 54, 88 + i // 3 * 24, 15, bl) for i, v in enumerate((120, 135, 90, 80, 95, 110, 6, 4, 9, 2, 1, 3))]; d.ellipse([264, 60, 360, 124], outline=bl, width=3); d.line([312, 124, 312, 160], fill=bl, width=3); d.line([304, 150, 312, 162, 321, 149], fill=bl, width=3); text(d, '점검!', 312, 92, 22, rd, 'mm'); text(d, '금요일까지', 262, 170, 18, bk); return im
put('board', board(), 1.2, k=0, ro=.24)
def photo(k):
    w, h = 110, 84; q = noise(w, h, 4, 5, 100 + k); y = np.linspace(0, 1, h)[:, None, None]; a = (np.array([168, 156, 128]) * (1 - y) + np.array([104, 84, 62]) * y) * (.75 + .4 * q[..., None]); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); L = ((30, 40), (52, 34), (74, 42)) if k == 0 else ((40, 30), (68, 36))
    for x, y0 in L: d.ellipse([x - 7, y0 - 9, x + 7, y0 + 8], fill=(116, 84, 62)); d.pieslice([x - 16, y0 + 8, x + 16, y0 + 70], 180, 360, fill=(52, 50, 56) if x % 3 else (128, 112, 92))
    return worn(im.filter(ImageFilter.GaussianBlur(.8)), .15, 110 + k, .06)
put('photo0', photo(0), .2, k=0, ro=.3); put('photo1', photo(1), .2, k=0, ro=.3)
# ---- 기계의 얼굴 ----
def screen():
    w, h = 220, 176; y, x = np.mgrid[0:h, 0:w]; q = noise(w, h, 4, 5, 120); a = np.array([15, 18, 21.]) * (1 + .8 * (1 - y / h)[..., None]) + 13 * np.clip(1 - np.abs((x / w - .25 - y / h * .35)) * 6, 0, 1)[..., None] + 18 * (np.clip((q - .55) * 3, 0, 1) * (.3 + .7 * y / h))[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), .22 + .5 * np.clip((q - .5) * 2, 0, 1) * .8
m, r_ = screen(); put('scr', m, .4, k=0, ro=r_)
def cctv():
    w, h = 240, 176; im = Image.new('RGB', (w, h), (6, 8, 8)); d = ImageDraw.Draw(im)
    for i in range(4):
        x, y = (i % 2) * 120 + 2, (i // 2) * 88 + 2; g = noise(116, 84, 5, 4, 130 + i); yy = np.linspace(.4, 1.3, 84)[:, None]; a = np.clip((26 + 80 * g) * yy, 0, 255); q = Image.fromarray(np.stack([a * .72, a * .95, a * .86], -1).astype(np.uint8)); e = ImageDraw.Draw(q); e.polygon([(58, 24), (62, 24), (100, 84), (16, 84)], fill=(66, 84, 78)); e.rectangle([8, 18, 40, 56], fill=(36, 48, 46)); e.rectangle([76, 20, 110, 50], fill=(48, 62, 58)); text(e, f'{i + 1}번 10-18 02:4{i}', 4, 70, 9, (214, 232, 222)); im.paste(q, (x, y))
    a = np.asarray(im).astype(np.float32); a *= (.84 + .16 * (np.arange(h) % 2))[:, None, None]; return Image.fromarray(a.astype(np.uint8))
put('cctv', cctv(), .4, k=0, ro=.2)
def keyb():
    w, h = 300, 100; im = Image.new('RGB', (w, h), (58, 58, 58)); d = ImageDraw.Draw(im); hh = np.zeros((h, w), np.float32); r = np.random.RandomState(6)
    for j in range(6):
        x = 5
        for i in range(21):
            k = 13; k = 58 if j == 5 and i == 4 else 20 if (j, i) in ((2, 0), (3, 0), (4, 0), (3, 12), (4, 11)) else 13
            if x + k > w - 5: break
            y = 6 + j * 15 + (3 if j else 0); v = int(r.uniform(188, 204)); d.rounded_rectangle([x, y, x + k - 2, y + 12], 2, fill=(v, v - 2, v - 10)); d.rectangle([x + 4, y + 4, x + 7, y + 6], fill=(90, 90, 92)); hh[y + 1:y + 12, x + 1:x + k - 2] = 1; x += k + (5 if i in (13, 16) else 0)
    return worn(im, .14, 121, .06), hh
m, h = keyb(); put('keyb', m, .44, h, 3., .5)
def dial():
    im = Image.new('RGB', (96, 96), (74, 76, 76)); d = ImageDraw.Draw(im); [(d.rounded_rectangle([12 + i % 3 * 26, 8 + i // 3 * 21, 32 + i % 3 * 26, 23 + i // 3 * 21], 3, fill=(212, 210, 202)), text(d, '123456789*0#'[i], 22 + i % 3 * 26, 15 + i // 3 * 21, 12, (40, 40, 44), 'mm')) for i in range(12)]; return im
put('dial', dial(), .1, k=2., ro=.5)
def pc():
    w, h = 104, 236; im = Image.new('RGB', (w, h), (206, 202, 190)); d = ImageDraw.Draw(im); [d.rounded_rectangle([7, 8 + i * 30, w - 7, 34 + i * 30], 2, fill=(196, 192, 180), outline=(150, 147, 138)) for i in range(3)]; d.rectangle([12, 26, w - 12, 28], fill=(110, 108, 102)); d.rectangle([w - 22, 28, w - 14, 32], fill=(150, 147, 140)); d.rounded_rectangle([14, 104, w - 14, 122], 2, fill=(180, 176, 166), outline=(130, 128, 120)); d.rectangle([22, 111, w - 22, 114], fill=(40, 40, 42)); d.ellipse([w / 2 - 11, 134, w / 2 + 11, 156], fill=(170, 168, 160), outline=(120, 118, 112), width=2); d.ellipse([22, 142, 27, 147], fill=(50, 96, 60)); d.ellipse([22, 151, 27, 156], fill=(120, 84, 40)); [d.rectangle([14, 170 + i * 7, w - 14, 172 + i * 7], fill=(120, 117, 110)) for i in range(8)]; return worn(im, .14, 122, .06)
put('pc', pc(), .2, k=2.4, ro=.5)
def prn(): im = Image.new('RGB', (128, 64), (190, 188, 180)); d = ImageDraw.Draw(im); d.rectangle([8, 10, 52, 28], fill=(40, 58, 48)); text(d, '대기 중', 30, 19, 10, (150, 196, 140), 'mm'); [d.rounded_rectangle([60 + i * 16, 12, 72 + i * 16, 22], 2, fill=(120, 124, 128)) for i in range(4)]; [d.ellipse([60 + i * 12, 34, 68 + i * 12, 42], fill=c) for i, c in enumerate(((60, 130, 70), (196, 150, 40), (170, 50, 40)))]; return worn(im, .1, 123, .04)
put('prn', prn(), .2, k=1., ro=.5)
def gauge(k): im = Image.new('RGB', (96, 96), (30, 30, 32)); d = ImageDraw.Draw(im); d.ellipse([3, 3, 93, 93], fill=(230, 228, 218)); [d.line([48 + 34 * cos(t), 48 + 34 * sin(t), 48 + (42 if i % 5 else 28) * cos(t), 48 + (42 if i % 5 else 28) * sin(t)], fill=(30, 30, 32), width=2) for i, t in enumerate(np.linspace(2.4, 7.0, 26))]; d.arc([10, 10, 86, 86], 60 - 30, 50, fill=(180, 40, 34), width=5); t = [3.4, 4.6][k]; d.line([48 - 8 * cos(t), 48 - 8 * sin(t), 48 + 34 * cos(t), 48 + 34 * sin(t)], fill=(170, 34, 28), width=3); d.ellipse([43, 43, 53, 53], fill=(40, 40, 42)); text(d, ['MPa', 'V'][k], 48, 68, 12, (40, 40, 42), 'mm'); return worn(im, .12, 124 + k, .06)
put('gau0', gauge(0), .1, k=0, ro=.3); put('gau1', gauge(1), .1, k=0, ro=.3)
def brk():
    w, h = 150, 210; im = Image.new('RGB', (w, h), (176, 178, 172)); d = ImageDraw.Draw(im); d.rectangle([10, 10, w - 10, h - 34], fill=(150, 152, 148), outline=(90, 92, 90), width=2)
    for i in range(12): x, y = 18 + (i % 2) * 60, 20 + i // 2 * 25; d.rounded_rectangle([x, y, x + 54, y + 20], 2, fill=(44, 45, 48)); d.rectangle([x + (30 if i % 5 else 12), y + 4, x + (44 if i % 5 else 26), y + 16], fill=(196, 196, 190) if i % 5 else (190, 60, 46)); d.rectangle([x + 3, y + 5, x + 10, y + 15], fill=(220, 216, 200))
    text(d, '분전반 L-2', w / 2, h - 24, 13, (40, 42, 46), 'ma'); return worn(im, .16, 126, .04)
put('brk', brk(), .3, k=3., ro=.5)
def spines(n, w, h, sd, kind):
    im = Image.new('RGB', (w, h), (20, 20, 22)); d = ImageDraw.Draw(im); r = np.random.RandomState(sd); x = 0; hh = np.zeros((h, w), np.float32); P = [(38, 62, 104), (32, 34, 38), (122, 38, 34), (48, 88, 62), (96, 98, 102), (152, 128, 74)] if kind else [(110, 40, 34), (46, 68, 96), (150, 132, 96), (52, 82, 62), (70, 60, 78), (178, 168, 144), (36, 38, 44), (142, 92, 42)]
    for i in range(n):
        k = w / n if kind else r.uniform(.65, 1.35) * w / n; k = min(k, w - x); c = np.array(P[r.randint(len(P))]) * r.uniform(.85, 1.15); t = 0 if kind else int(r.uniform(0, h * .14)); d.rectangle([x + 1, t, x + k - 2, h], fill=tuple(int(v) for v in np.clip(c, 0, 255))); hh[t:, int(x) + 2:int(x + k) - 2] = 1
        if kind: d.rectangle([x + 5, 24, x + k - 6, 96], fill=(232, 230, 220)); [text(d, ch, x + k / 2, 30 + q * 15, 13, (50, 50, 56), 'ma') for q, ch in enumerate(('입출고', '장비철', '급여철', '안전', '거래처', '도면철', '검수', '영수증')[i % 8][:4])]; d.ellipse([x + k / 2 - 7, h - 40, x + k / 2 + 7, h - 26], fill=(14, 14, 16), outline=(180, 182, 184), width=2)
        else: q = (214, 190, 130) if r.rand() < .5 else (226, 222, 210); d.rectangle([x + 2, t + 14, x + k - 3, t + 17], fill=q); d.rectangle([x + 2, h - 22, x + k - 3, h - 19], fill=q); lines(d, x + k * .3, t + 28, k * .4, int((h - t - 60) / 5), 5, q, 2, i)
        x += k
        if x >= w - 3: break
    return worn(im, .16, sd, .02), hh
m, h = spines(8, 336, 200, 7, 1); put('bind', m, .60, h, 3.5, .5); m, h = spines(17, 336, 150, 8, 0); put('books', m, .50, h, 3., .52)
def tag(s, w, h, bg, fg, z, sub=None):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); text(d, s, w / 2, h * (.40 if sub else .5), z, fg, 'mm'); sub and text(d, sub, w / 2, h * .76, z * .42, fg, 'mm'); return worn(im, .10, w, .03)
for n, a in dict(tag0=('경리과', 128, 40, (226, 224, 214), (40, 44, 50), 24), tag1=('자재과', 128, 40, (226, 224, 214), (40, 44, 50), 24), tag2=('소장실', 128, 40, (46, 60, 84), (232, 232, 226), 24), tag3=('휴게실', 128, 40, (226, 224, 214), (40, 44, 50), 24), tag4=('탈의실', 128, 40, (226, 224, 214), (40, 44, 50), 24), tag5=('문서고', 128, 40, (226, 224, 214), (40, 44, 50), 24), tag6=('회의실', 128, 40, (226, 224, 214), (40, 44, 50), 24), tag7=('전산실', 128, 40, (226, 224, 214), (40, 44, 50), 24), hyd=('소화전', 150, 60, (168, 32, 26), (240, 238, 230), 34), plate=('17 가 4082', 150, 40, (226, 226, 216), (34, 62, 44), 27), plate2=('서해 82 자 1960', 150, 40, (28, 74, 52), (232, 234, 226), 19), wbot=('맑은샘', 120, 80, (52, 118, 168), (238, 242, 244), 32, '먹는 물 18.9L'), coffee=('아침커피', 110, 76, (112, 60, 30), (244, 226, 186), 24, '100 개입'), ramen=('얼큰라면', 110, 70, (186, 40, 26), (248, 226, 120), 25, '20 봉'), kraft=('취급 주의', 128, 80, (176, 138, 92), (142, 34, 26), 25, '깨지기 쉬움'), grain=('밀  25', 150, 170, (206, 190, 152), (52, 84, 120), 34, 'KG'), lamp=(' ', 64, 40, (168, 24, 18), (0, 0, 0), 8), lampo=(' ', 64, 40, (214, 116, 26), (0, 0, 0), 8), bio=('위험물', 100, 60, (222, 190, 40), (30, 30, 32), 26)).items(): put(n, tag(*a), .3, k=0, ro=.42)
def outlet(): im = Image.new('RGB', (72, 72), (224, 220, 206)); d = ImageDraw.Draw(im); d.rounded_rectangle([5, 5, 67, 67], 6, outline=(180, 176, 164), width=2); d.ellipse([16, 16, 56, 56], fill=(206, 202, 188), outline=(150, 147, 138), width=2); [d.ellipse([x - 3, 33, x + 3, 39], fill=(20, 20, 22)) for x in (28, 44)]; return worn(im, .14, 9, .06)
put('outl', outlet(), .08, k=2.5, ro=.5)
def wheel():
    """승용차 바퀴 덮개"""
    s = 160; im = Image.new('RGB', (s, s), (24, 24, 25)); d = ImageDraw.Draw(im); c = s / 2; d.ellipse([4, 4, s - 4, s - 4], fill=(126, 128, 130)); d.ellipse([12, 12, s - 12, s - 12], fill=(154, 156, 158))
    for i in range(9): t = i / 9 * TAU; q = [(c + r * cos(t + a), c + r * sin(t + a)) for r, a in ((30, -.16), (64, -.20), (64, .20), (30, .16))]; d.polygon(q, fill=(34, 35, 37))
    d.ellipse([c - 24, c - 24, c + 24, c + 24], fill=(140, 142, 144), outline=(90, 92, 94), width=2); d.ellipse([c - 10, c - 10, c + 10, c + 10], fill=(80, 82, 86)); return worn(im, .2, 11, .04)
put('whl', wheel(), .4, k=5., ro=.42)
def grille(): im = Image.new('RGB', (200, 60), (20, 21, 22)); d = ImageDraw.Draw(im); [d.rectangle([4, 6 + i * 9, 196, 9 + i * 9], fill=(84, 86, 88)) for i in range(6)]; [d.rectangle([20 + i * 40, 4, 22 + i * 40, 56], fill=(60, 62, 64)) for i in range(5)]; return im
put('grl', grille(), .7, k=4., ro=.45)
def headl(): im = Image.new('RGB', (110, 60), (150, 154, 156)); d = ImageDraw.Draw(im); [d.line([x, 0, x, 60], fill=(176, 180, 182)) for x in range(0, 110, 5)]; d.ellipse([12, 6, 60, 54], fill=(206, 210, 210), outline=(120, 124, 126), width=2); d.ellipse([28, 22, 44, 38], fill=(240, 240, 232)); d.rectangle([84, 0, 110, 60], fill=(196, 112, 34)); return worn(im, .16, 12, .06)
put('hdl', headl(), .3, k=2., ro=.24)
# ---- 요철과 거칠기 ----
TOP = layout()
gx = np.zeros_like(H); gy = np.zeros_like(H); gx[:, 1:-1] = (H[:, 2:] - H[:, :-2]) / 2; gy[1:-1] = (H[2:] - H[:-2]) / 2; n = np.stack([-gx, gy, np.ones_like(H)], -1); n /= np.linalg.norm(n, axis=2)[..., None]; NR = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, np.clip(RG, 0, 1)], -1)
os.makedirs(OUT, exist_ok=True); B.save(OUT + '/fit_base.webp', quality=86, method=6); Image.fromarray((NR * 255).round().astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(OUT + '/fit_nr.webp', quality=88, method=6); json.dump(CELL, open(OUT + '/fitcells.json', 'w')); B.save(OUT + '/fit_base.png'); print(len(CELL), '칸, 쓴 높이', TOP, [os.path.getsize(f'{OUT}/{f}') for f in ('fit_base.webp', 'fit_nr.webp')])
