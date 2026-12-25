"""병사 → 웹. python soldierexport.py 폴더 총_uv.blend data폴더 : 몸, 뼈대, 손 위치, 사람 동작 녹화(CMU), 가벼운 총"""
import sys, os, json, gzip, base64, pickle, bpy, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mh, rig, mocap; from rig import B, NB, to_q; from PIL import Image; from scipy.ndimage import gaussian_filter
tmp, gun, out = sys.argv[1:4]; d = np.load(f'{tmp}/soldier.npz'); q = pickle.load(open(f'{tmp}/soldier.pkl', 'rb')); K = 1.83 / 2.205; P = mh.male(.62, .6); P[:, 1] -= P[:, 1].min(); r = rig.human(P * K, K * 1.02); A = []; off = 0
def put(a):
    global off
    b = a.tobytes(); pad = (4 - len(b) % 4) % 4; A.append(b + b'\0' * pad); o = off; off += len(b) + pad; return [o, int(a.size)]
enc = lambda v: np.clip(np.round(v * 32767), -32767, 32767).astype(np.int16)
def mesh(V, N, U, F, ex={}): lo = V.min(0); k = float((V.max(0) - lo).max()); return dict(v=len(V), lo=lo.round(5).tolist(), k=k, p=put(np.round((V - lo) / k * 65535).astype(np.uint16)), n=put(enc(N)), uv=put(np.round(np.clip(U, 0, 1) * 65535).astype(np.uint16)), ix=put(F.astype(np.uint16 if len(V) < 65536 else np.uint32).ravel()), w=2 if len(V) < 65536 else 4, **ex)
def person(d):
    """점은 모두 함께 쓰고, 면은 부품끼리 모아 parts 에 [시작, 개수] 를 적는다"""
    o = np.argsort(d['FG'], kind='stable'); FG = d['FG'][o]; parts = {str(n): [int(np.searchsorted(FG, i)) * 3, int((FG == i).sum()) * 3] for i, n in enumerate(d['names'])}; W = d['W']; b = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, b, 1); w /= w.sum(1, keepdims=True); U = d['U'] * [1, -1] + [0, 1]; return mesh(d['V'], d['N'], U, d['F'][o], dict(parts=parts, x=put(np.round(np.clip(d['X'], 0, 1) * 255).astype(np.uint8)), b=put(b.astype(np.uint8)), bw=put(np.round(w * 255).astype(np.uint8)), m=put(d['M'].astype(np.uint8)), ao=put(np.round(np.clip(d['ao'], 0, 1) * 255).astype(np.uint8))))
body, far, mini = person(d), person(np.load(f'{tmp}/soldier_lo.npz')), person(np.load(f'{tmp}/soldier_mi.npz')); print('몸', body['v'], '먼 몸', far['v'], '아주 먼 몸', mini['v']); import outfit
# 옷의 주름: 법선 그림과, 주름에서 뽑은 밝고 어두움
T = mh.DATA + '/textures/outfit_male_casualsuit03'; n = np.asarray(Image.open(T + '_normal.jpg').convert('RGB').resize((1024, 1024), Image.LANCZOS)).astype(float) / 255; c = np.asarray(Image.open(T + '.jpg').convert('L').resize((1024, 1024), Image.LANCZOS)).astype(float) / 255; nx, ny = n[..., 0] - .5, n[..., 1] - .5; dv = np.gradient(gaussian_filter(nx, 2.), axis=1) - np.gradient(gaussian_filter(ny, 2.), axis=0); dv = np.clip(.5 - dv * 9, 0, 1); hp = c - gaussian_filter(c, 9); den = np.zeros((1024, 1024)); den[:600, :850] = 1; g = np.clip(dv + hp * 1.1 * den, 0, 1); im = np.dstack([n[..., 0], n[..., 1], g]); os.makedirs(f'{out}/man', exist_ok=True); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(f'{out}/man/fold.webp', quality=88, method=5)
C = np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float)                                          # 총 좌표 → 게임 좌표
# 걸음과 달리기
clips = {}; run = mocap.walks(r)
for n in ('walk', 'run', 'sprint', 'runB', 'runL', 'runR'): (R, H, fps), info = run[n]; Q = np.array([[to_q(R[t, i]) for i in range(23)] for t in range(len(R))]); clips[n] = dict(n=len(R), v=info['v'], q=put(enc(Q)), h=put(np.float32(H))); print(n, len(R), '장', info)
S = lambda **k: r.solve({**rig.REST, **k}); st = dict(stand=S(hip=(0, -.045, 0), hrot=(-22, 0, 0), spine=(-6, 8, 0), lf=(.13, 0, .17, 12, 0), rf=(-.15, 0, -.17, -38, 0)), crouch=S(hip=(0, -.40, -.03), hrot=(-30, 6, 0), spine=(-8, 12, 0), lf=(.15, 0, .26, 10, 0), rf=(-.17, .02, -.20, -24, 38)))
for n, (R, h) in st.items(): clips[n] = dict(n=1, v=0, q=put(enc(np.array([[to_q(R[i]) for i in range(23)]]))), h=put(np.float32(h[None])))
hd = {k: dict(R=(C @ R).round(5).ravel().tolist(), p=(C @ np.array(p) * .001).round(5).tolist()) for k, (R, p) in q['hp'].items()}
json.dump(dict(about='적 병사. 몸 바탕 MakeHuman(CC0), 동작 CMU Mocap', bones=rig.BONES[:23], par=rig.PAR[:23], J=r.J[:23].round(5).tolist(), F={k: np.array(v).round(5).ravel().tolist() for k, v in r.F.items()}, hand=hd, body=body, far=far, mini=mini, looks=outfit.OUT, clips=clips, gz=base64.b64encode(gzip.compress(b''.join(A), 9)).decode()), open(f'{out}/man.json', 'w')); print(os.path.getsize(f'{out}/man.json') // 1024, 'KB', os.path.getsize(f'{out}/man/fold.webp') // 1024, 'KB', '뼈', len(r.J), '팔', round(r.la, 3), round(r.lf, 3), '어깨', r.J[B['armR']].round(3))
