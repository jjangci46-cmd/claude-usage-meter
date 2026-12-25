"""창고 셔터 밖 바닥판을 멀리 늘인다. 담과 콘크리트 바닥은 js/world.js 의 YOUT 재질이 그린다"""
import sys, os; from mvsign import *
m = M('warehouse'); g = [g for g in m.a['groups'] if g[0] == 'ground'][0]; t = np.unique(m.I[g[1]:g[1] + g[2]]); assert len(t) == 4; k = t[m.P[t][:, 2] < -59]; m.P[k, 2] = -120
for i in t:
    if m.P[i, 2] < -100: m.P[i, 0] = np.sign(m.P[i, 0]) * 40
m.P[t[m.P[t][:, 2] > -50], 2] = -45.94; print(m.P[t]); m.save()
