"""자판기 앞면 두 장을 다시 그린다: 어두운 진열창 안에 둥글게 음영이 진 병과 캔(상표는 지어낸 무늬). python vend.py 글꼴.ttf"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../data/tile/sign_base.webp'); F = lambda s: ImageFont.truetype(sys.argv[1], int(s)); K = 3; W, H = 416 * K, 832 * K; lin = lambda a, b, x: a + (b - a) * x
PAL = [(150, 26, 22), (18, 58, 118), (196, 132, 22), (24, 92, 48), (96, 44, 106), (196, 192, 180), (52, 34, 24), (204, 88, 24), (54, 128, 150), (128, 146, 40), (210, 60, 70), (24, 26, 30)]
def prof(kind, n):
    """높이별 반지름(0~1), 위에서 아래로"""
    t = np.linspace(0, 1, n)
    if kind == 'can': r = np.interp(t, [0, .02, .08, .92, .98, 1], [.80, .84, 1, 1, .88, .82])
    elif kind == 'slim': r = np.interp(t, [0, .015, .07, .94, 1], [.82, .86, 1, 1, .86])
    else: r = np.interp(t, [0, .001, .075, .08, .14, .30, .34, .62, .66, .97, 1], [.36, .38, .38, .30, .34, .92, 1, 1, .95, 1, .90])
    return r
def drink(im, cx, yb, w, h, kind, c, c2, q):
    r = prof(kind, h); X = np.arange(-w // 2, w // 2 + 1); A = np.asarray(im).astype(float).copy(); cap = kind == 'pet'
    for i in range(h):
        R = r[i] * w / 2; u = np.clip(X / max(R, 1), -1, 1); on = np.abs(X) <= R; t = i / h; base = np.array(c, float)
        if cap and t < .078: base = np.array(c2, float) * (.86 if (np.arange(1)[0] + i) % 2 else 1)
        elif cap and (t < .30): base = np.array(c, float) * .8 + 28                                           # 비치는 음료
        elif kind != 'pet' and (t < .035 or t > .965): base = np.array((176, 178, 180), float)
        lab = (.34 < t < .62) if cap else (.30 < t < .62); col = np.repeat(base[None], len(X), 0)
        if lab: band = np.sin(u * 1.4 * q[0] + t * 34 * q[1]) > q[2]; col = np.where(band[:, None], np.array(c2, float), np.array((228, 224, 212), float) if cap or q[1] > .5 else base)
        if (.33 < t < .345 or .615 < t < .63): col = np.repeat(np.array(c2, float)[None] * .7, len(X), 0)
        s = .20 + .86 * np.sqrt(np.clip(1 - u * u, 0, 1)) ** .9; sp = np.exp(-((u + .46) / .10) ** 2) * .55 + np.exp(-((u - .62) / .07) ** 2) * .22; v = col * s[:, None] + 235 * sp[:, None] * (.5 if lab else .9); y = yb - h + i; xs = (cx + X)[on]; ok = (xs >= 0) & (xs < A.shape[1]); A[y, xs[ok]] = v[on][ok]
    return Image.fromarray(np.clip(A, 0, 255).astype(np.uint8))
def vend(sd):
    q = np.random.RandomState(sd * 11 + 3); cold = sd == 1; bg = (188, 193, 196) if cold else (124, 24, 20); im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im); S = lambda v: int(v * K)
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None]; im = Image.fromarray(np.clip(np.array(bg)[None, None] * (1.04 - .16 * y - .08 * x ** 2)[..., None], 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, S(66)], fill=(22, 62, 104) if cold else (70, 12, 10)); d.text((W / 2, S(33)), '시원한 음료' if cold else '따뜻한 커피', font=F(S(40)), fill=(238, 240, 238) if cold else (244, 226, 190), anchor='mm')
    x0, y0, x1, y1 = S(20), S(78), W - S(20), S(526); d.rounded_rectangle([x0 - S(6), y0 - S(6), x1 + S(6), y1 + S(6)], S(9), fill=(30, 32, 34)); g = np.linspace(0, 1, y1 - y0)[:, None]; back = np.repeat((np.array((58, 60, 62))[None, None] * (1.25 - .8 * ((g * 3) % 1)[..., None])), x1 - x0, 1); im.paste(Image.fromarray(np.clip(back, 0, 255).astype(np.uint8)), (x0, y0)); d = ImageDraw.Draw(im); rh = (y1 - y0) // 3
    for r_ in range(3):
        sy = y0 + (r_ + 1) * rh - S(34); d.rectangle([x0, y0 + r_ * rh, x1, y0 + r_ * rh + S(5)], fill=(226, 232, 236))                       # 칸마다 위에 등
        im = Image.fromarray(np.clip(np.asarray(im).astype(float), 0, 255).astype(np.uint8)); n = 7
        for c_ in range(n):
            cx = x0 + int((c_ + .5) * (x1 - x0) / n); k = ('pet' if q.rand() < .62 else 'slim') if cold else ('slim' if q.rand() < .55 else 'can'); c = PAL[q.randint(12)]; c2 = PAL[q.randint(12)]; hh, ww = {'pet': (108, 39), 'slim': (84, 34), 'can': (68, 38)}[k]
            sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).ellipse([cx - S(24), sy - S(5), cx + S(24), sy + S(5)], fill=150); im.paste((14, 14, 15), (0, 0), sh.filter(ImageFilter.GaussianBlur(S(3)))); im = drink(im, cx, sy, S(ww), S(hh), k, c, c2, (q.uniform(.6, 3.2), q.uniform(0, 1), q.uniform(-.4, .5)))
        d = ImageDraw.Draw(im); d.rectangle([x0, sy, x1, sy + S(5)], fill=(150, 154, 156)); d.rectangle([x0, sy + S(5), x1, sy + S(34)], fill=(212, 214, 212) if cold else (196, 190, 180)); d.rectangle([x0, sy + S(32), x1, sy + S(34)], fill=(96, 98, 100))
        for c_ in range(n):
            cx = x0 + int((c_ + .5) * (x1 - x0) / n); off = q.rand() < .3; d.rounded_rectangle([cx - S(20), sy + S(8), cx + S(20), sy + S(17)], S(2), fill=(248, 248, 240)); d.text((cx, sy + S(12.6)), ['1,000', '1,200', '900', '1,500'][q.randint(4)], font=F(S(8.4)), fill=(28, 30, 32), anchor='mm'); d.rounded_rectangle([cx - S(17), sy + S(19), cx + S(17), sy + S(30)], S(4), fill=(70, 74, 78)); d.rounded_rectangle([cx - S(15.5), sy + S(20.2), cx + S(15.5), sy + S(28.6)], S(3.4), fill=(150, 26, 18) if off else (44, 96, 160)); d.line([(cx - S(12), sy + S(22)), (cx + S(12), sy + S(22))], fill=(226, 120, 104) if off else (150, 192, 232), width=S(1))
    # 유리에 비친 빛
    gl = Image.new('L', im.size, 0); e = ImageDraw.Draw(gl); e.polygon([(x0 + S(40), y0), (x0 + S(120), y0), (x0 + S(10), y1), (x0 - S(70), y1)], fill=34); e.polygon([(x0 + S(150), y0), (x0 + S(172), y0), (x0 + S(62), y1), (x0 + S(40), y1)], fill=24); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rectangle([x0, y0, x1, y1], fill=255); gl = Image.fromarray(np.minimum(np.asarray(gl.filter(ImageFilter.GaussianBlur(S(2)))), np.asarray(m))); im.paste((232, 240, 246), (0, 0), gl); d = ImageDraw.Draw(im)
    # 돈 넣는 곳, 안내, 꺼내는 곳
    d.rounded_rectangle([W - S(124), S(546), W - S(24), S(704)], S(7), fill=(28, 30, 32)); d.rounded_rectangle([W - S(121), S(549), W - S(27), S(701)], S(6), fill=(74, 78, 82)); d.rounded_rectangle([W - S(112), S(558), W - S(36), S(590)], S(3), fill=(10, 14, 10)); d.text((W - S(42), S(574)), '1,000', font=F(S(20)), fill=(116, 214, 92), anchor='rm'); d.rounded_rectangle([W - S(108), S(602), W - S(40), S(626)], S(4), fill=(40, 43, 46)); d.rectangle([W - S(100), S(612), W - S(48), S(616)], fill=(4, 4, 4)); d.text((W - S(74), S(634)), '지폐', font=F(S(9)), fill=(214, 216, 214), anchor='mm'); d.ellipse([W - S(104), S(646), W - S(78), S(672)], fill=(132, 136, 138), outline=(26, 28, 30), width=S(1.5)); d.rectangle([W - S(93), S(651), W - S(89), S(667)], fill=(8, 8, 8)); d.ellipse([W - S(66), S(648), W - S(44), S(670)], fill=(150, 30, 20), outline=(26, 28, 30), width=S(1.5)); d.text((W - S(74), S(686)), '동전      반환', font=F(S(8.5)), fill=(214, 216, 214), anchor='mm')
    d.rounded_rectangle([S(28), S(552), S(262), S(640)], S(5), fill=(232, 230, 220)); d.text((S(40), S(572)), '이용 안내', font=F(S(15)), fill=(30, 34, 38), anchor='lm'); [d.text((S(40), S(594 + i * 15)), s, font=F(S(9.6)), fill=(70, 74, 78), anchor='lm') for i, s in enumerate(('1. 돈을 넣고 불이 들어온 단추를 누릅니다', '2. 아래에서 음료를 꺼냅니다', '고장 신고  역무실 417'))]
    d.rounded_rectangle([S(34), S(712), W - S(34), S(806)], S(7), fill=(18, 19, 20)); d.rounded_rectangle([S(46), S(720), W - S(46), S(778)], S(5), fill=(46, 49, 52)); d.rectangle([S(52), S(724), W - S(52), S(730)], fill=(92, 96, 100)); d.text((W / 2, S(752)), '꺼내는 곳  ·  미세요', font=F(S(13)), fill=(196, 198, 196), anchor='mm'); d.rectangle([S(46), S(778), W - S(46), S(798)], fill=(5, 5, 6))
    n = np.random.RandomState(sd).normal(0, 1.6, (H, W, 1)); A = np.asarray(im).astype(float) + n; dirt = 1 - .30 * np.clip((y - .82) / .18, 0, 1) ** 1.5; A *= dirt[..., None]
    return Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).resize((416, 832), Image.LANCZOS)
I = Image.open(D).convert('RGB'); I.paste(vend(1), (0, 480)); I.paste(vend(2), (416, 480)); I.save(D, quality=88, method=6); print(os.path.getsize(D)); I.crop((0, 480, 832, 1312)).save('/tmp/claude-0/s/027124233555/scratchpad/vend.png')
