"""병사가 두르는 것의 무늬 넷과 얼굴 살결. python mankit.py data폴더 → stage/man_kit.webp, stage/man_skin.webp
무늬(512 넷을 세로로): 0 몰리 띠(15.2 x 15cm) 1 주머니 앞면 2 구김 3 삼베·털 가닥. 빨강·초록 = 법선, 파랑 = 밝기. 모두 계산으로 그렸다
살결: MakeHuman(CC0) 살 그림의 머리 부분 넷을 옆으로 붙이고 눈썹을 심었다"""
import sys, os, numpy as np; from PIL import Image, ImageDraw, ImageFilter; from scipy.ndimage import gaussian_filter, map_coordinates
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); out = sys.argv[1]; S = 512; R = np.random.RandomState(3); y, x = np.mgrid[0:S, 0:S] + .5
G = lambda a, s: gaussian_filter(a, s, mode='wrap')
def noise(s, seed): n = G(np.random.RandomState(seed).normal(size=(S, S)), s); return n / n.std()
def pack(h, k, c, mx=.42): gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2; return np.dstack([.5 - np.clip(gx * k, -mx, mx), .5 - np.clip(gy * k, -mx, mx), np.clip(c, 0, 1)])
ss = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((t - a) / (b - a), 0, 1))
def weave(p=6, q=6): return np.sin(x / p * 2 * np.pi) * np.sin(y / q * 2 * np.pi)
def molle():
    mm = S / 152.; u, v = (x / mm) % 38, (y / (S / 150.)) % 50; st = ss(0, 1.2, v - 11) * ss(0, 1.2, 36.2 - v); bar = np.exp(-((u - 19) / 1.7) ** 2); bulge = (1 - np.exp(-((u - 19) / 6.) ** 2)) ; rib = .10 * np.sin((v) * 2 * np.pi / 1.55); thr = (np.sin(v * 2 * np.pi / 1.1) > 0) * np.exp(-((u - 19) / 1.1) ** 2)
    edge = np.exp(-((v - 13.2) / .5) ** 2) + np.exp(-((v - 34.) / .5) ** 2); h = st * (1.6 + 1.1 * bulge + rib - .35 * edge) + (1 - st) * (.16 * weave(7, 7) + .18 * noise(9, 5)) + st * bar * -.3 + .10 * noise(3, 6); ao = G(st, 5) * (1 - st); c = .50 + .10 * st - .30 * ao + .10 * st * thr - .10 * st * bar * (1 - thr) + .022 * noise(1.2, 7) + .035 * noise(18, 8); return pack(G(h, .7), .32, c)
def pouch():
    u, v = x / S, y / S; b = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); bind = ss(.045, .030, b); fl = ss(.40, .392, v + .03 * ((u - .5) * 2) ** 2); flh = np.exp(-(((v + .03 * ((u - .5) * 2) ** 2) - .405) / .012) ** 2); dash = lambda d, t: np.exp(-(d / .0035) ** 2) * (np.sin(t * 150) > -.3); st = dash(b - .055, u + v) + dash(v + .03 * ((u - .5) * 2) ** 2 - .372, u) * (b > .05); web = lambda c, w: ss(w + .006, w - .006, abs(v - c)) * (b > .05); wb = np.maximum(web(.60, .052), web(.79, .052)); tack = sum(np.exp(-((u - t) / .008) ** 2) for t in (.14, .32, .5, .68, .86)); tab = ss(.105, .095, abs(u - .5)) * ss(.30, .29, abs(v - .36) + .13)
    h = 2.2 * bind + 2.6 * fl + 1.7 * wb * (1 - fl) - 1.0 * wb * tack * (1 - fl) + 1.9 * tab + .35 * noise(26, 11) + .16 * weave(5, 5) + .5 * noise(48, 13); c = .5 + .05 * bind - .24 * flh * (1 - fl) + .05 * wb * (1 - fl) - .10 * wb * tack * (1 - fl) + .16 * st + .07 * tab + .025 * noise(1.2, 12) + .05 * noise(30, 14) - .10 * ss(.10, .0, b); return pack(G(h, 1.1), .30, c)
def crumple():
    w1, w2 = noise(34, 21) * 26, noise(34, 22) * 26; q = lambda s, a, sd: map_coordinates(noise(s, sd), [(y + w1 * a) % S, (x + w2 * a) % S], order=1, mode='wrap'); h = -np.abs(q(30, 1, 23)) ** .8 * 4.4 - np.abs(q(15, .8, 24)) ** .85 * 1.9 + q(40, 1, 25) * 1.8 + .10 * noise(1., 27); h = G(h, 2.2); c = .5 + .07 * (h - G(h, 14)) + .02 * noise(1.1, 26); return pack(h, 1.25, c)
def strand():
    n = R.normal(size=(S, S)); a = gaussian_filter(n, (26, 1.1), mode='wrap'); a /= a.std(); b = gaussian_filter(R.normal(size=(S, S)), (60, 3.4), mode='wrap'); b /= b.std(); xx = (x + 5 * noise(44, 31)) % S; h = map_coordinates(a * .7 + b * .9, [y - .5, xx - .5], order=1, mode='wrap'); return pack(h, .40, .5 + .13 * h)
im = np.concatenate([molle(), pouch(), crumple(), strand()]); os.makedirs(f'{out}/stage', exist_ok=True); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(f'{out}/stage/man_kit.webp', quality=88, method=6); print('무늬', os.path.getsize(f'{out}/stage/man_kit.webp') // 1024, 'KB')
# ── 얼굴
import bpy, mh; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from mathutils.interpolate import poly_3d_calc
P = mh.male(.62, .6); FB, FU, uv, reg = mh.faces(); k = [i for i in range(len(FB)) if (reg[FB[i]] < 255).all() and P[FB[i]].mean(0)[1] > P[:, 1].max() - .32]; T = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(map(int, FB[i])) for i in k])
def at(p):
    h = T.find_nearest(Vector(p)); f = k[h[2]]; w = poly_3d_calc([Vector(P[i]) for i in FB[f]], h[0]); q = (np.array(w)[:, None] * uv[FU[f]]).sum(0); return np.array([q[0] * 2048 - 1280, (1 - q[1]) * 2048 - 340])
def brow(im, col, wide, amt, seed):
    """눈썹 털을 한 올씩 그린다. 안쪽 털은 위로, 바깥 털은 옆으로 눕는다"""
    q = np.random.RandomState(seed); H, W = im.shape[:2]; Z = 4; A = Image.new('L', (W * Z, H * Z)); dr = ImageDraw.Draw(A); e = mh.joints(P)['eye.L'][0]; path = lambda t: np.array([np.interp(t, [0, .3, .65, 1], [.0135, .026, .045, .064]), e[1] + np.interp(t, [0, .3, .65, 1], [.0185, .0235, .0255, .0155]), .18])
    for sg in (1, -1):
        for _ in range(int(560 * wide)):
            t = q.uniform() ** .9; w = .0056 * wide * np.interp(t, [0, .12, .5, 1], [.75, 1., .85, .30]); o = q.uniform(-1, 1); p = path(t) + [0, o * w, 0]; d = path(min(1.05, t + .05)) - path(t - .05 if t > .05 else 0); d /= np.linalg.norm(d); up = np.interp(t, [0, .25, .6, 1], [1.5, .75, .25, -.05]) - .35 * o * (t > .3); d = d + [0, up, 0]; d /= np.linalg.norm(d); ln = q.uniform(.0035, .0070) * np.interp(t, [0, .2, 1], [.8, 1., .8]); a, b = (at((p + d * k) * [sg, 1, 1]) * Z for k in (0, ln))
            if np.linalg.norm(a - b) < 60 * Z: dr.line([tuple(a), tuple(b)], fill=int(q.uniform(110, 235)), width=3)
    A = np.asarray(A.filter(ImageFilter.GaussianBlur(1.6)).resize((W, H), Image.LANCZOS)).astype(float) / 255; S_ = gaussian_filter(A, 5) * .35; A = np.clip((A + S_) * amt, 0, .74)[..., None]; return im * (1 - A) + np.array(col) * A
def face(n, wd, col, tan, k, rd=.62, amt=.80):
    a = np.asarray(Image.open(f'{mh.DATA}/textures/skin_{n}.jpg').convert('RGB').crop((1280, 340, 2048, 1760))).astype(float) / 255; red = np.clip((a[..., 0] - a[..., 1] - gaussian_filter(a[..., 0] - a[..., 1], 60)) * 4 - .25, 0, 1); red = gaussian_filter(red, 2)[..., None]; g = a.mean(-1, keepdims=True); a = a * (1 - red * rd) + (a.mean((0, 1)) * g / a.mean() * .84) * red * rd                                                   # 입술의 지나친 붉은 기를 뺀다
    a = a * np.array(tan); hp = a - np.dstack([gaussian_filter(a[..., i], 7) for i in range(3)]); a = np.clip(a + hp * .55, 0, 1); a = brow(a, col, wd, amt, k); return Image.fromarray((a * 255 + .5).astype(np.uint8)).resize((512, 944), Image.LANCZOS)
os.makedirs(f'{out}/man', exist_ok=True); face('young_asian_female', .62, (.060, .046, .042), (.80, .745, .70), 9, .30, .74).save(f'{out}/man/skin_f.webp', quality=88, method=6)             # 두루미(여자) 한 장
if len(sys.argv) > 2: sys.exit()                                                                  # python mankit.py data폴더 f : 여자 얼굴만
L = [face(*a, k) for k, a in enumerate((('young_caucasian_male', 1.0, (.16, .10, .07), (.80, .74, .70)), ('middleage_asian_male', 1.05, (.06, .048, .045), (.76, .71, .66)), ('young_african_male', 1.05, (.022, .018, .016), (1.02, 1., 1.)), ('old_caucasian_male', 1.25, (.26, .24, .22), (.72, .66, .62))))]
w = Image.new('RGB', (2048, 944)); [w.paste(i, (k * 512, 0)) for k, i in enumerate(L)]; w.save(f'{out}/stage/man_skin.webp', quality=86, method=6); print('살결', os.path.getsize(f'{out}/stage/man_skin.webp') // 1024, 'KB')
