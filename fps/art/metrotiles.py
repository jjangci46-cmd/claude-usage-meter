"""지하철역 무늬 → 웹용. 타일, 테라조, 화강석, 콘크리트, 자갈은 Poly Haven(CC0). 스테인리스는 직접 만든다. python metrotiles.py 1k폴더 안내판.webp 출력폴더"""
import sys, os, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter
a, sg, out = sys.argv[1:4]; t = 0
def save(k, c, n, o, q=84):
    global t
    c.save(f'{out}/{k}_base.webp', quality=q, method=5); n.save(f'{out}/{k}_normal.webp', quality=88, method=5); o.save(f'{out}/{k}_orm.webp', quality=80, method=5); z = sum(os.path.getsize(f'{out}/{k}_{x}.webp') for x in ('base', 'normal', 'orm')) // 1024; t += z; print(k, z, 'KB')
for k, n, s in (('wtile', 'long_white_tiles', 1024), ('terr', 'terrazzo_tiles', 1024), ('gran', 'granite_tile_03', 512), ('mosa', 'square_tiles_03', 512), ('conc', 'concrete_layers_02', 1024), ('ball', 'gravel_stones', 1024)):
    f = lambda q, m='RGB': Image.open(f'{a}/{n}/{q}.jpg').convert(m).resize((s, s), Image.LANCZOS); z = np.zeros((s, s), np.uint8); save(k, f('Color'), f('Normal'), Image.fromarray(np.dstack([np.asarray(f('AO', 'L')), np.asarray(f('Rough', 'L')), z])))
# 솔질한 스테인리스: u 쪽으로 긴 결
s = 512; R = np.random.RandomState(7); w = lambda x, y: gaussian_filter(R.normal(size=(s, s)), (y, x), mode='wrap'); u = lambda v: (v - v.mean()) / v.std(); h = u(w(40, .6)) * .6 + u(w(14, .5)) * .4; sm = u(w(22, 22)); sc = np.zeros((s, s))
for _ in range(26):                                                                                # 긁힌 자국
    x, y, l, d = R.randint(s), R.randint(s), R.randint(20, 120), R.uniform(-.5, .5)
    for i in range(l): sc[int(y + d * i) % s, (x + i) % s] = R.uniform(.4, 1)
sc = gaussian_filter(sc, .6, mode='wrap'); b = np.clip(178 + h * 7 + sm * 5 + sc * 40, 0, 255); g = h * .5 + sc * 2; dy = np.roll(g, -1, 0) - np.roll(g, 1, 0); dx = np.roll(g, -1, 1) - np.roll(g, 1, 1); nz = np.dstack([-dx * .05, dy * .05, np.ones((s, s))]); nz /= np.linalg.norm(nz, axis=2, keepdims=True); ro = np.clip(82 + h * 8 + sm * 16 + sc * 30, 0, 255)
I = lambda x: Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)); save('stain', I(np.dstack([b] * 3)), I(nz * 127.5 + 127.5), I(np.dstack([np.full((s, s), 255), ro, np.zeros((s, s))])))
save('sign', Image.open(sg), Image.new('RGB', (16, 16), (128, 128, 255)), Image.new('RGB', (16, 16), (255, 255, 0)), 88); print('합', t, 'KB')
