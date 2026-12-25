"""홀로그램 조준기 단추의 흰 글자를 낡은 회색으로 낮춘다. calm.py 다음에 한 번 돌린다"""
import json, gzip, base64, os, numpy as np; from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/w/'); j = json.load(open(D + 'attach.json')); b = gzip.decompress(base64.b64decode(j['gz'])); m = j['mesh']['optic/holo|main']; g = lambda k, t, w: np.frombuffer(b[m[k][0]:m[k][0] + m[k][1] * np.dtype(t).itemsize], t).reshape(-1, w)
P = g('p', '<u2', 3) / 65535 * m['k'] + np.array(m['lo']); U = g('uv', '<u2', 2) / 65535; T = g('ix', '<u2', 3).astype(int); I = np.asarray(Image.open(D + 'attach_base.webp').convert('RGB')).astype(float); n = I.shape[0]; c = P[T].mean(1); k = np.where((c[:, 2] > .03) & (c[:, 1] < .03) & (c[:, 1] > .005))[0]
w = np.random.RandomState(0).dirichlet([1, 1, 1], 30); px = np.clip((np.einsum('sk,tkd->tsd', w, U[T[k]]) * n).astype(int), 0, n - 1); mx = I[px[..., 1], px[..., 0]].mean(-1).max(1); M = np.zeros((n, n), bool)
for q in k[mx > 165]: a = U[T[q]] * n; lo = np.floor(a.min(0)).astype(int) - 4; hi = np.ceil(a.max(0)).astype(int) + 5; M[lo[1]:hi[1], lo[0]:hi[0]] = True
Y = I.mean(-1); z = M & (Y > 60); I[z] = I[z] * .30 + 12; print('글자 화소', int(z.sum())); Image.fromarray(I.clip(0, 255).round().astype(np.uint8)).save(D + 'attach_base.webp', quality=90, method=4)
