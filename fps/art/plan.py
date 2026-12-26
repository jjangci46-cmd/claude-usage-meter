"""작전 지도 네 장을 걷는 자리 자료(nav)에서 그린다 → data/plans.webp (2×2 칸, 칸마다 800px). 자리와 배율은 js/chart.js 의 PLAN 과 같아야 한다
python plan.py. 맵을 다시 구우면 다시 돌린다"""
import json, gzip, base64, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/'); N = 800; K = 2; OUT = Image.new('RGBA', (N * 2, N * 2)); info = {}
C = dict(floor=(46, 50, 44), room=(66, 70, 60), low=(104, 104, 86), wall=(214, 206, 180), solid=(24, 27, 23), grid=(255, 255, 255))
for i, m in enumerate(('warehouse', 'yard', 'village', 'metro')):
    j = json.load(open(f'{D}map/{m}.json')); b = gzip.decompress(base64.b64decode(j['gz'])); n = j['nav']; w, h, st, x0, z0 = n['w'], n['h'], n['st'], n['x0'], n['z0']; A = lambda k: np.frombuffer(b, np.uint8, n[k][1], n[k][0]).reshape(h, w).astype(float)
    d, top, g = A('d'), A('top') / n.get('tk', 100), A('gnd') / n.get('gk', 200); walk = d > 0; far, (iy, ix) = nd.distance_transform_edt(~walk, return_indices=True); rel = top - g[iy, ix]
    # 걸어서 닿는 가장 큰 땅만 남긴다
    lab, k = nd.label(walk); big = np.argmax(np.bincount(lab.ravel())[1:]) + 1; size = np.bincount(lab.ravel()); keep = (lab == big) | (walk & (size[lab] > 300)); far = nd.distance_transform_edt(~keep); tall = ~keep & (rel > 1.45); low = ~keep & ~tall; wall = tall & (far < 3.6); deep = tall & (far >= 3.6)
    room = np.zeros_like(walk); lev = np.zeros_like(walk, float)
    for z in j['zones']:
        if z[0] == 'out' or (m == 'metro' and z[0] == 'under') or m == 'warehouse': continue
        a, b_, c, e = z[1:5]; X = slice(max(0, int((a - x0) / st)), max(0, int((b_ - x0) / st))); Y = slice(max(0, int((c + z0) / st)), max(0, int((e + z0) / st))); room[Y, X] = True
    im = np.zeros((h, w, 4)); im[...] = (*C['solid'], 0)
    def put(M, c, a=235): im[M] = (*c, a)
    put(keep, C['floor'], 228); put(keep & room.astype(bool), C['room'], 235)
    if m == 'metro': put(keep & (g < .7), (38, 40, 46), 232); put(keep & (g > .7) & (g < 2.4), (58, 66, 62), 235)
    put(low, C["low"], 240); edge_ = nd.label(~keep)[0]; sz_ = np.bincount(edge_.ravel()); put(low & (sz_[edge_] > 9000), C['solid'], 90); put(low & (sz_[edge_] > 9000) & (far < 3.6), C['wall'], 255); put(deep, C['solid'], 205); put(wall, C['wall'], 255); edge = low & (nd.binary_dilation(keep) & low); put(edge, (150, 148, 122), 245)
    Q = Image.fromarray(im.astype(np.uint8), 'RGBA').transpose(Image.FLIP_TOP_BOTTOM); s = 760 / max(w, h); W, H = round(w * s), round(h * s); Q = Q.resize((W * K, H * K), Image.LANCZOS if s * K < 1 else Image.BICUBIC); dr = ImageDraw.Draw(Q, 'RGBA'); px = s * K / st
    for q in range(0, int(w * st) + 10, 10): u = (np.ceil(x0 / 10) * 10 + q - x0) * px; dr.line([(u, 0), (u, H * K)], fill=(255, 255, 255, 13), width=2)
    for q in range(0, int(h * st) + 10, 10): v = H * K - (q + z0) * px; dr.line([(0, v), (W * K, v)], fill=(255, 255, 255, 13), width=2)
    Q = Q.resize((W, H), Image.LANCZOS); ox, oy = (i % 2) * N + (N - W) // 2, (i // 2) * N + (N - H) // 2; OUT.paste(Q, (ox, oy)); info[m] = [ox, oy, W, H, x0, z0, round(s / st, 4)]
OUT.save(D + 'plans.webp', quality=82, method=6); print(os.path.getsize(D + 'plans.webp')); print(json.dumps(info)); OUT.convert('RGB').save('/tmp/claude-0/s/027124233555/scratchpad/plans.png')
