"""구워 놓은 총 그림에서 구름 같은 얼룩(2cm 안팎의 거칠기·밝기 물결)을 눌러 준다. 조각(UV 섬)마다 따로 계산해서 옆 조각의 값이 번지지 않는다. python calm.py 총 ... """
import sys, os, json, gzip, base64, numpy as np; from PIL import Image, ImageDraw; from scipy.ndimage import gaussian_filter, find_objects, zoom; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/w/')
def labels(g, n):
    j = json.load(open(D + g + '.json')); b = gzip.decompress(base64.b64decode(j['gz'])); im = Image.new('I', (n, n), 0); d = ImageDraw.Draw(im); k = 1
    for m in j['mesh'].values():
        U = np.frombuffer(b[m['uv'][0]:m['uv'][0] + m['uv'][1] * 2], '<u2').reshape(-1, 2) / 65535 * m.get('uk', 1) + np.array(m.get('ul', (0, 0))); T = np.frombuffer(b[m['ix'][0]:m['ix'][0] + m['ix'][1] * m['w']], '<u2' if m['w'] == 2 else '<u4').reshape(-1, 3).astype(int); q = np.unique(np.round(U * 8192).astype(int), axis=0, return_inverse=True)[1].reshape(-1); t = q[T]; e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]]]); C = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(q.max() + 1,) * 2), directed=False)[1][t[:, 0]]
        for p, c in zip(U[T] * n, C): d.polygon([tuple(x) for x in p], fill=int(k + c))
        k += int(C.max()) + 1
    return np.asarray(im)
def calm(A, L, s0, s1, amt, lim, skip=()):
    out = A.copy()
    for i, o in enumerate(find_objects(L), 1):
        if o is None or i in skip: continue
        h, w = o[0].stop - o[0].start, o[1].stop - o[1].start
        if min(h, w) < 26 or max(h, w) < 60: continue
        M = (L[o] == i).astype(np.float32); pad = 8; M = np.pad(M, pad); a = np.pad(A[o], pad)
        if M.sum() < 2500: continue
        f = lambda s: gaussian_filter(a * M, s, mode='constant') / np.maximum(gaussian_filter(M, s, mode='constant'), 1e-4); d = np.clip(f(s0) - f(s1), -lim, lim) * amt; r = out[o]; r[M[pad:-pad, pad:-pad] > 0] -= d[pad:-pad, pad:-pad][M[pad:-pad, pad:-pad] > 0]
    return out
if __name__ == '__main__':
    for g in sys.argv[1:]:
        L = None; B = np.asarray(Image.open(D + f'{g}_base.webp').convert('RGB')).astype(np.float32); m = min(2048, B.shape[0]); s = B.shape[0] // m; B = B.reshape(m, s, m, s, 3).mean((1, 3)); L = labels(g, m); c_ = np.bincount(L.ravel()); C = np.stack([np.bincount(L.ravel(), B[..., k].ravel()) / np.maximum(c_, 1) for k in range(3)], 1); skip = set(np.where((C.max(1) - C.min(1)) / np.maximum(C.max(1), 1) > .30)[0].tolist())  # 나무와 놋쇠는 무늬를 그대로 둔다
        for kind in ('orm', 'base'):
            F = D + f'{g}_{kind}.webp'; I = np.asarray(Image.open(F).convert('RGB')).astype(np.float32); n = I.shape[0]; s = 2 if n >= 4096 else 1; m = n // s; L = labels(g, m) if L is None or L.shape[0] != m else L; v = L.max()
            for c in ((1, 2) if kind == 'orm' else (0, 1, 2)):
                a = I[..., c].reshape(m, s, m, s).mean((1, 3)); q = m / 2048; b = calm(a, L, 5 * q, 130 * q, .85 if kind == 'orm' else .8, 60. if kind == 'orm' else 14., skip); I[..., c] += np.repeat(np.repeat(b - a, s, 0), s, 1)
            Image.fromarray(I.clip(0, 255).round().astype(np.uint8)).save(F, quality=88, method=4); print(g, kind, n, '조각', int(v), os.path.getsize(F))
