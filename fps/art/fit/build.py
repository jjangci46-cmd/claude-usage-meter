"""세간을 놓는다. python build.py 맵 작업폴더(무늬판, 모형이 든 곳) → 작업폴더/맵.npz (모양), 맵_box.json (부딪힘, 그늘, 덩어리)
놓는 자리는 put_맵.py 에 적혀 있다. 걷는 길과 이야기 자리를 막으면 알려 준다"""
import sys, os, json, importlib, re, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *; from mapio import *
name, W = sys.argv[1:3]; b = Bag(json.load(open(W + '/at/fitcells.json'))); b.MD = np.load(W + '/at/fitmodels.npz'); m = Map(name); b.map = m; importlib.import_module('put_' + name).put(b, m)
# 이야기와 임무의 자리에서 45cm 안에 큰 물건이 들어오면 알린다
S = open(ROOT + '/js/missions.js').read(); s = S[S.index(name + ': {'):]; s = s[:s.index('exit')]; Q = [(float(a), float(c)) for a, c in re.findall(r'\[(-?[\d.]+), (-?[\d.]+)(?=[,\]])', s)]
for c in range(1, 10):
    t = open(f'{ROOT}/js/ch{c}.js').read()
    if f"'{name}'" in t: Q += [(float(a), float(d)) for a, d in re.findall(r'\[(-?[\d.]+), (-?[\d.]+)(?=[,\]])', t)]; Q += [(float(a), float(d)) for a, d in re.findall(r'\[(-?[\d.]+), -?[\d.]+, (-?[\d.]+)\]', t)]
bad = set()
for x, z in set(Q):
    if m.free(x, z) < .2: continue
    g = m.ground(x, z)
    for q in b.boxes:
        if not q['walk']: continue
        p = np.array([x, q['c'][1], z]) - q['c']; l = q['R'].T @ p / (np.linalg.norm(q['R'][:, 0]) ** 2); lo = q['c'][1] - q['h'][1]
        if lo < g + 1.6 and q['c'][1] + q['h'][1] > g + .3 and abs(l[0]) < q['h'][0] + .42 and abs(l[2]) < q['h'][2] + .42: bad.add((x, z, q['tag']))
print('막힌 자리' if bad else '막힌 자리 없음', sorted(bad))
tags = list(dict.fromkeys((q['tag'], q.get('sheet', 0)) for q in b.L)); ch = []; o = i0 = 0; P, N, U, C, K, CL, I = [], [], [], [], [], [], []
for t, sh in tags:
    v0, j0 = o, i0
    for q in b.L:
        if (q['tag'], q.get('sheet', 0)) != (t, sh): continue
        P.append(q['P']); N.append(q['N']); U.append(q['U']); C.append(q['C']); K.append(q['K']); CL.append(q['Q']); I.append(q['I'] + o); o += len(q['P']); i0 += len(q['I'])
    ch.append([t, sh, v0, o - v0, j0, i0 - j0])
P, N, U, C, K, CL, I = map(np.concatenate, (P, N, U, C, K, CL, I)); np.savez(f'{W}/{name}.npz', P=P.astype(np.float32), N=N.astype(np.float32), U=U.astype(np.float32), C=C.astype(np.float32), K=K.astype(np.float32), Q=CL, I=I.astype(np.int32))
json.dump(dict(chunk=ch, box=[dict(c=q['c'].round(4).tolist(), R=q['R'].round(5).tolist(), h=q['h'].round(4).tolist(), mat=q['mat'], walk=q['walk'], tag=q['tag']) for q in b.boxes], foot=np.round(b.foot, 3).tolist(), hide=m.hide, cut=getattr(b, 'cut', []), extra=dict(keep=b.keeps, **getattr(b, 'extra', {}))), open(f'{W}/{name}_box.json', 'w')); print(name, '점', len(P), '삼각형', len(I), {f'{c[0]}{"*" if c[1] else ""}': c[5] for c in ch}, '상자', len(b.boxes))
