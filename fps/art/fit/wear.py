"""벽과 바닥에 붙이는 헌 자국의 무늬판(2048, 알파 있음): 금, 물 흐른 자국, 녹물, 벗겨진 칠, 드러난 벽돌, 곰팡이, 기름, 바퀴 자국, 테이프와 찢긴 종이.
python wear.py 무늬폴더(Poly Haven, CC0) 받는폴더 → wear_base.webp, wear_nr.webp, wearcells.json"""
import sys, os, json, numpy as np; from PIL import Image, ImageDraw, ImageFilter; from math import *
TX, OUT = sys.argv[1:3]; S = 2048; C = np.zeros((S, S, 4), np.float32); C[..., :3] = .3; H = np.zeros((S, S), np.float32); RG = np.full((S, S), .85, np.float32); CELL = {}; ITEM = []; R = np.random.RandomState(12); PAD = 6; TAU = 2 * pi
def noise(w, h, f, o=5, sd=0, p=.55):
    r = np.random.RandomState(sd); a = np.zeros((h, w), np.float32); k = 1.
    for i in range(o): g = r.rand(max(3, int(f * h / w) + 3), int(f) + 3).astype(np.float32); a += np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC)) * k; f *= 2.13; k *= p
    return (a - a.min()) / (a.max() - a.min())
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def grid(w, h): return np.meshgrid((np.arange(w) + .5) / w * 2 - 1, (np.arange(h) + .5) / h * 2 - 1)
def soft(w, h, e=.12, p=6): x, y = grid(w, h); return 1 - st(1 - e * 2.2, 1, (np.abs(x) ** p + np.abs(y) ** p) ** (1 / p))
def put(n, rgb, a, h=None, ro=.85, k=1.): ITEM.append((n, np.clip(rgb, 0, 1).astype(np.float32), np.clip(a, 0, 1).astype(np.float32), (np.zeros_like(a) if h is None else h) * k, ro))
def col(c, w, h): return np.broadcast_to(np.array(c, np.float32), (h, w, 3)).copy()
def tx(n, w, h, crop=1., ox=0, oy=0): i = Image.open(f'{TX}/{n}/Color.jpg').convert('RGB'); s = int(i.width * crop); x, y = int(ox * i.width), int(oy * i.width); return (np.asarray(i.crop((x, y, x + s, y + int(s * h / w))).resize((w, h), Image.LANCZOS)).astype(np.float32) / 255) ** 2.2
# 금: 갈라져 나가는 가지
def crack(sd, w=420, h=420, n=1, web=False):
    r = np.random.RandomState(sd); s = 3; im = Image.new('L', (w * s, h * s), 0); d = ImageDraw.Draw(im)
    def go(x, y, t, l, wd, dep=0):
        while l > 0 and 4 < x < w - 4 and 4 < y < h - 4:
            q = r.uniform(5, 13); t += r.normal(0, .32); nx, ny = x + cos(t) * q, y + sin(t) * q; d.line([x * s, y * s, nx * s, ny * s], fill=255, width=max(1, int(wd * s * r.uniform(.6, 1.3)))); x, y = nx, ny; l -= q; wd *= .985
            if dep < 3 and r.rand() < .10: go(x, y, t + r.choice([-1, 1]) * r.uniform(.5, 1.3), l * r.uniform(.25, .7), wd * .6, dep + 1)
    if web: [go(w / 2 + r.normal(0, 14), h / 2 + r.normal(0, 14), t + r.uniform(-.3, .3), w * .5, 1.7) for t in np.linspace(0, TAU, 8)[:-1]]
    else: go(w * r.uniform(.35, .65), 6, pi / 2, h * 1.3, 2.1); r.rand() < .6 and go(w * r.uniform(.2, .8), h * .5, r.uniform(0, 6), h * .6, 1.4)
    a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255; g = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32) / 255; f = soft(w, h, .06); chip = st(.80, .84, noise(w, h, 26, 3, sd + 5)) * st(.10, .30, g); return a, g, f, np.maximum(a, chip)
for i in range(5):
    a, g, f, c = crack(20 + i, web=i == 4); rgb = col((.055, .05, .045), 420, 420); put(f'crack{i}', rgb, np.clip(c * .95 + g * .28, 0, 1) * f, -np.maximum(a, c * .6) - g * .4, .95, 5.)
# 물이 흘러내린 자국
for i in range(4):
    w, h = 250, 460; r = np.random.RandomState(40 + i); x, y = np.meshgrid(np.arange(w) / w, np.arange(h) / h); a = np.zeros((h, w), np.float32)
    for k in range(16): u = r.uniform(.08, .92); wd = r.uniform(.006, .05); L = r.uniform(.3, 1.); wob = .006 * np.sin(y * r.uniform(8, 20) + r.rand() * 6); a += np.exp(-((x - u - wob) / wd) ** 2) * st(L, L * .35, y) * r.uniform(.2, .8)
    a *= .65 + .6 * noise(w, h, 9, 5, 50 + i); a *= st(0, .03, y) * st(0, .06, x) * st(1, .94, x); put(f'drip{i}', col([(.060, .052, .040), (.075, .070, .058), (.050, .045, .036), (.085, .062, .040)][i], w, h), np.clip(a * .62, 0, .82), None, .8)
for i in range(2):
    w, h = 200, 420; r = np.random.RandomState(60 + i); x, y = np.meshgrid(np.arange(w) / w, np.arange(h) / h); a = np.zeros((h, w), np.float32)
    for k in range(7): u = .5 + r.normal(0, .15); wd = r.uniform(.010, .055); L = r.uniform(.4, 1.); a += np.exp(-((x - u - .008 * np.sin(y * 13 + k)) / wd) ** 2) * st(L, L * .2, y) * r.uniform(.4, 1.)
    n = noise(w, h, 14, 5, 70 + i); a *= (.6 + .7 * n) * st(0, .05, x) * st(1, .95, x) * st(0, .012, y); rgb = col((.205, .082, .030), w, h) * (.55 + .8 * n)[..., None]; put(f'rust{i}', rgb, np.clip(a * .8, 0, .88), None, .85)
# 벗겨진 칠: 밑바탕이 드러나고 가장자리가 말려 있다
def peel(i, w=360, h=360, base='white_plaster_02', br=1.):
    x, y = grid(w, h); n = noise(w, h, 4, 7, 80 + i, .6); d = .86 - np.sqrt(x * x + y * y) - .95 * (n - .42); m = st(0, .012, d); e = st(-.03, 0, d) * (1 - m); lip = st(0, .012, d) * st(.05, .014, d); t = tx(base, w, h, .4, .1 * i, .05); t = t / t.mean() * .34 * br; t = t * .35 + t.mean(2, keepdims=True) * .65; g = noise(w, h, 40, 3, 90 + i); rgb = t * (.78 + .4 * g[..., None]); rgb *= (1 - .55 * lip)[..., None]; rgb = np.where((e > .01)[..., None], .62, rgb); fl = st(.70, .74, noise(w, h, 11, 4, 95 + i)) * m; rgb = rgb * (1 - fl[..., None] * .35); return rgb, np.clip(m + e * .55, 0, 1) * soft(w, h, .03), (1 - m) * 1. + e * .5
for i in range(5): rgb, a, hh = peel(i, base=['white_plaster_02', 'grey_plaster_02', 'concrete_floor_worn_001', 'white_plaster_02', 'rough_concrete'][i], br=[1, .85, .8, 1.1, .9][i]); put(f'peel{i}', rgb, a, hh, .92, 3.4)
# 회가 떨어져 드러난 벽돌
for i in range(2):
    w, h = 420, 340; x, y = grid(w, h); n = noise(w, h, 5, 6, 130 + i, .6); d = .86 - np.sqrt(x * x * 1.05 + y * y * 1.1) - .95 * (n - .45); m = st(0, .010, d); lip = m * st(.075, .015, d); t = tx('red_brick_03', w, h, .46, .1 + .3 * i, .2); rgb = t * 1.05 * (1 - .72 * lip)[..., None]; e = st(-.035, 0, d) * (1 - m); rgb = np.where((e > .01)[..., None], .42, rgb); lum = t @ [.3, .6, .1]; put(f'brick{i}', rgb, np.clip(m + e * .8, 0, 1), (1 - m) * 1.2 + lum * .9 * m, .93, 4.)
# 얼룩, 곰팡이, 물때 테
for i in range(3):
    w = h = 300; x, y = grid(w, h); n = noise(w, h, 4, 6, 140 + i); d = 1 - np.sqrt(x * x + y * y) - .8 * (n - .5); rng = np.exp(-((d - .10) / .035) ** 2) * .75 + np.exp(-((d - .30) / .05) ** 2) * .35; a = st(.02, .3, d) * .34 * (.5 + n) + rng * .5; put(f'ring{i}', col([(.16, .10, .045), (.13, .095, .06), (.10, .085, .065)][i], w, h), np.clip(a, 0, .7) * soft(w, h, .1, 2), None, .8)
for i in range(2): w, h = 340, 260; x, y = grid(w, h); n = noise(w, h, 5, 7, 150 + i, .68); g = noise(w, h, 48, 3, 155 + i); a = st(.50, .70, n * .80 + g * .30 - .26 * np.sqrt(x * x + y * y)) * .85; put(f'mold{i}', col((.030, .036, .026), w, h) * (.7 + .8 * g[..., None]), a * soft(w, h, .1), None, .95)
# 바닥 기름과 물 자국, 바퀴 자국
for i in range(3): w = h = 300; x, y = grid(w, h); n = noise(w, h, 3.4, 5, 160 + i); d = .86 - np.sqrt(x * x + y * y) - .9 * (n - .5); sp = st(.80, .83, noise(w, h, 17, 3, 165 + i)) * st(1.0, .5, np.sqrt(x * x + y * y)); a = np.maximum(st(-.12, .5, d) * (.35 + .5 * n), sp * .8) * soft(w, h, .06, 2); put(f'oil{i}', col((.020, .018, .016), w, h), a, None, .32 + .3 * n)
for i in range(2):
    w, h = 200, 480; x, y = np.meshgrid(np.arange(w) / w, np.arange(h) / h); n = noise(w, h, 8, 6, 170 + i); a = np.zeros((h, w), np.float32)
    for u in (.30, .70): q = x - u - .04 * np.sin(y * 3 + i); a += np.exp(-(q / .085) ** 4) * (.55 + .45 * (np.abs(q * 34 % 1 - .5) > .16))
    put(f'skid{i}', col((.022, .021, .021), w, h), a * st(.25, .7, n) * .7 * st(0, .25, y) * st(1, .7, y), None, .8)
# 벽 밑의 때: 옆으로 이어 붙인다
w, h = 1000, 110; y = np.arange(h)[:, None] / h; n = np.tile(noise(500, h, 14, 5, 180), 2); put('foot', col((.055, .048, .040), w, h), np.clip(st(.15 + .55 * (1 - n), 1., y) * .8, 0, .85) * st(0, .04, np.arange(w)[None] / w) * st(1, .96, np.arange(w)[None] / w), None, .9)
# 긁힌 자국, 손때, 못 구멍, 찢긴 종이와 테이프
def scuff():
    w, h = 340, 170; r = np.random.RandomState(9); im = Image.new('L', (w * 2, h * 2), 0); d = ImageDraw.Draw(im)
    for _ in range(44): x, y, t, l = r.rand() * w * 2, r.rand() * h * 2, r.normal(0, .22), r.exponential(60); d.line([x, y, x + cos(t) * l, y + sin(t) * l], fill=int(r.uniform(60, 230)), width=int(r.uniform(1, 5)))
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255 * soft(w, h, .14), w, h
a, w, h = scuff(); put('scuff', col((.05, .046, .042), w, h), a * .8, None, .7); w, h = 200, 240; x, y = grid(w, h); n = noise(w, h, 7, 5, 190); put('hand', col((.085, .070, .052), w, h), st(.35, .8, n) * .42 * np.exp(-(x * x + y * y) * 1.9), None, .5)
def holes():
    w = h = 240; r = np.random.RandomState(4); im = Image.new('L', (w * 3, h * 3), 0); d = ImageDraw.Draw(im); g = Image.new('L', (w * 3, h * 3), 0); e = ImageDraw.Draw(g)
    for _ in range(9): x, y, q = r.uniform(.1, .9) * w * 3, r.uniform(.1, .9) * h * 3, r.uniform(4, 9); d.ellipse([x - q, y - q, x + q, y + q], fill=255); z = q * r.uniform(1.8, 3.4); e.polygon([(x + z * cos(t) * r.uniform(.6, 1.2), y + z * sin(t) * r.uniform(.6, 1.2)) for t in np.linspace(0, TAU, 11)[:-1]], fill=255)
    return [np.asarray(q.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255 for q in (im, g)] + [w]
a, g, w = holes(); rgb = np.where(a[..., None] > .4, .03, .46).repeat(3, 2); put('holes', rgb, np.maximum(a, g * .9), -a * 1.4 - g * .5, .95, 4.)
def torn(i):
    w, h = 200, 260; x, y = grid(w, h); n = noise(w, h, 6, 6, 200 + i, .62); a = np.zeros((h, w), np.float32); rgb = col((.66, .63, .54), w, h); r = np.random.RandomState(i)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        if r.rand() < .25: continue
        d = r.uniform(.25, .8) - np.hypot((x - sx * .92) * .9, (y - sy * .92) * .9) - .5 * (n - .5); a = np.maximum(a, st(0, .015, d) * (np.abs(x) < .93) * (np.abs(y) < .93)); t = (np.abs((x - sx * .78) * sx * .7 + (y - sy * .80) * sy * .7) < .06) & (np.hypot(x - sx * .78, y - sy * .80) < .30); a = np.where(t, np.maximum(a, .8), a); rgb[t] = (.62, .50, .26)
    ln = (np.abs(x) < .8) & ((y * 11 % 1) < .28) & (noise(w, h, 60, 1, 210 + i) > .3); rgb = np.where((ln & (rgb[..., 0] > .63))[..., None], .25, rgb); return rgb * (.82 + .25 * n[..., None]), a
for i in range(3): rgb, a = torn(i); put(f'torn{i}', rgb, a, a, .85, 1.6)
# 지붕: 방수포 이음, 물 고인 자국, 이끼, 덧댄 자리
w, h = 460, 460; x, y = grid(w, h); n = noise(w, h, 3.2, 6, 220); d = .85 - np.sqrt(x * x + y * y * 1.3) - .8 * (n - .5); put('pool', col((.075, .070, .060), w, h) * (.8 + .5 * n[..., None]), np.clip(st(0, .4, d) * .55 + np.exp(-((d - .02) / .03) ** 2) * .55, 0, .85) * soft(w, h, .05, 2), None, .55); n = noise(w, h, 9, 7, 221, .66); put('moss', col((.045, .060, .026), w, h) * (.6 + .9 * noise(w, h, 60, 2, 222)[..., None]), st(.60, .74, n * .9 + .16 - .28 * np.sqrt(x * x + y * y)) * .9 * soft(w, h, .1), noise(w, h, 60, 2, 222) * .5, .97, 2.)
w, h = 420, 300; x, y = grid(w, h); n = noise(w, h, 5, 5, 230); m = soft(w, h, .015, 14); ed = m * (1 - soft(w, h, .055, 14)); put('patch', col((.105, .108, .108), w, h) * (.75 + .5 * n[..., None]) * (1 - .4 * ed[..., None]), m * .96, m + ed * .7, .8, 3.); w, h = 900, 70; x, y = np.meshgrid(np.arange(w) / w, np.arange(h) / h * 2 - 1); n = noise(w, h, 40, 4, 231); put('seam', col((.05, .05, .048), w, h) * (.7 + .7 * n[..., None]), st(.62, .45, np.abs(y) + (n - .5) * .35) * .85, st(.6, .2, np.abs(y)), .75, 2.)
KS = .85; rz = lambda q, w, h: np.asarray(Image.fromarray(q.astype(np.float32)).resize((w, h), Image.LANCZOS))
def small(it): n, rgb, a, hh, ro = it; h, w = a.shape; W, HH = int(w * KS), int(h * KS); return n, np.stack([rz(rgb[..., k], W, HH) for k in range(3)], -1).clip(0, 1), rz(a, W, HH).clip(0, 1), rz(np.broadcast_to(hh, (h, w)), W, HH), (rz(np.broadcast_to(ro, (h, w)), W, HH) if np.ndim(ro) else ro)
ITEM = [small(q) for q in ITEM]; SH = []
for n, rgb, a, hh, ro in sorted(ITEM, key=lambda q: (-q[2].shape[0], -q[2].shape[1])):
    h, w = a.shape; W, HH = w + 2 * PAD, h + 2 * PAD; q = next((q for q in SH if q[1] >= HH and q[2] + W <= S), None)
    if q is None: y = SH[-1][0] + SH[-1][1] if SH else 0; assert y + HH <= S, ('자리가 없다', n, y); q = [y, HH, 0]; SH.append(q)
    x, y = q[2], q[0]; q[2] += W; pd = ((PAD, PAD), (PAD, PAD)); C[y:y + HH, x:x + W, :3] = np.pad(rgb, pd + ((0, 0),), 'edge'); C[y + PAD:y + PAD + h, x + PAD:x + PAD + w, 3] = a; H[y:y + HH, x:x + W] = np.pad(hh, pd, 'edge'); RG[y:y + HH, x:x + W] = np.pad(np.broadcast_to(np.asarray(ro, np.float32), (h, w)), pd, 'edge'); CELL[n] = [(x + PAD) / S, (y + PAD) / S, (x + PAD + w) / S, (y + PAD + h) / S]
gx = np.zeros_like(H); gy = np.zeros_like(H); gx[:, 1:-1] = (H[:, 2:] - H[:, :-2]) / 2; gy[1:-1] = (H[2:] - H[:-2]) / 2; k = .45; n = np.stack([-gx * k, gy * k, np.ones_like(H)], -1); n /= np.linalg.norm(n, axis=2)[..., None]; NR = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, np.clip(RG, 0, 1)], -1)
C[..., :3] = np.where(C[..., :3] <= .0031308, C[..., :3] * 12.92, 1.055 * np.maximum(C[..., :3], 1e-9) ** (1 / 2.4) - .055); os.makedirs(OUT, exist_ok=True); im = Image.fromarray((np.clip(C, 0, 1) * 255).round().astype(np.uint8), 'RGBA'); im.save(OUT + '/wear_base.webp', quality=84, method=6, exact=True); Image.fromarray((NR * 255).round().astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(OUT + '/wear_nr.webp', quality=86, method=6); json.dump(CELL, open(OUT + '/wearcells.json', 'w')); bg = Image.new('RGBA', (S, S), (190, 186, 172, 255)); bg.alpha_composite(im); bg.convert('RGB').resize((1500, 1500)).save(OUT + '/wear_v.jpg', quality=86); print(len(CELL), '칸, 쓴 높이', SH[-1][0] + SH[-1][1], [os.path.getsize(f'{OUT}/{f}') for f in ('wear_base.webp', 'wear_nr.webp')])
