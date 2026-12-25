"""사막 마을 담 밖 집들의 검은 창 자리를 j.parts.win 에 적는다: [x, y, z, 너비, 높이, 법선 x, 법선 z]. 인방, 창틀, 덧창은 js/parts.js 가 단다. 맵을 다시 구우면 다시 돌린다"""
import json, gzip, base64, numpy as np
F = '/home/user/claude-usage-meter/fps/data/map/village.json'; j = json.load(open(F)); a = j['arch']; b = gzip.decompress(base64.b64decode(j['gz'])); g = lambda k, t: np.frombuffer(b, t, a[k][1], a[k][0]); P = g('pf', '<f4').reshape(-1, 3); I = g('ix', '<u4').reshape(-1, 3); W = []
for q in a['groups']:
    if q[0] != 'dark': continue
    k = q[1] // 3; e = (q[1] + q[2]) // 3
    while k < e - 1:
        s = sorted(set(I[k]) | set(I[k + 1]))
        if len(s) != 4: k += 1; continue
        p = P[s]; d = np.ptp(p, 0); w = float(np.hypot(d[0], d[2])); h = float(d[1]); n = np.cross(P[I[k][1]] - P[I[k][0]], P[I[k][2]] - P[I[k][0]]); n = n / (np.linalg.norm(n) + 1e-9); c = p.mean(0); k += 2
        if abs(n[1]) < .05 and .45 < h < 1.8 and .4 < w < 1.8 and (abs(c[0]) > 40 or c[2] > 3 or c[2] < -78): W.append([round(float(v), 3) for v in (*c, w, h, n[0], n[2])])
j.setdefault('parts', {})['win'] = W; json.dump(j, open(F, 'w'), separators=(',', ':')); print('창', len(W))
