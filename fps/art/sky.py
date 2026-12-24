"""하늘 사진(Poly Haven, CC0) → 웹용 띠 그림. python sky.py 낮.hdr 밤.hdr 출력폴더. 위로 90도, 아래로 6도까지만 담는다"""
import sys, os, numpy as np; from PIL import Image
def rgbe(f):
    b = open(f, 'rb').read(); i = b.index(b'\n\n') + 2; j = b.index(b'\n', i); r = b[i:j].split(); h, w = int(r[1]), int(r[3]); d = np.frombuffer(b[j + 1:], np.uint8); o = np.zeros((h, w, 4), np.uint8); p = 0
    for y in range(h):
        p += 4
        for c in range(4):
            x = 0
            while x < w:
                n = int(d[p]); p += 1
                if n > 128: n -= 128; o[y, x:x + n, c] = d[p]; p += 1
                else: o[y, x:x + n, c] = d[p:p + n]; p += n
                x += n
    return o[..., :3] * np.exp2(o[..., 3:].astype(float) - 136)
for f, n, W in ((sys.argv[1], 'day', 4096), (sys.argv[2], 'night', 4096)):
    a = rgbe(f); h, w = a.shape[:2]; a = a[:int(h * 96 / 180)]; l = a[:int(h * .45)].mean(2); m = np.median(l); y, x = np.unravel_index(a.mean(2).argmax(), a.shape[:2]); a = np.minimum(a / m, 60 if n == 'day' else 12); t = 1 - np.exp(-a * (.42 if n == 'day' else .30)); v = np.where(t <= .0031308, t * 12.92, 1.055 * np.maximum(t, 1e-6) ** (1 / 2.4) - .055); im = Image.fromarray((v * 255 + np.random.RandomState(1).rand(*v.shape[:2], 1)).clip(0, 255).astype(np.uint8)); im = im.resize((W, int(im.height * W / w)), Image.LANCZOS) if W != w else im; g = f'{sys.argv[3]}/sky_{n}.webp'; im.save(g, quality=int(os.environ.get('WQ', 80)), method=5); print(n, im.size, os.path.getsize(g) // 1024, 'KB', '해 방위(그림 가로 비율)', round(x / w, 4), '고도', round(90 - y / h * 180, 1), '가운데 밝기', m.round(4))
