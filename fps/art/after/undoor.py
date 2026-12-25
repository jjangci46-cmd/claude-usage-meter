"""붙박이로 열려 있던 문짝을 맵 자료에서 뺀다 (여닫는 문으로 바꿀 자리). undoor.py [go]"""
import sys; from mvsign import *; from math import cos,sin,radians
U,PF=4.4,1.1; L=[(-24.24,25.08,U,188,1.02),(-24.24,9.62,U,168,1.02),(-36.22,18.02,U,172,1.02),(-36.0,12.68,U,12,1.02),(-24.24,5.12,U,170,1.02),(33.22,11.68,U,10,1.02),(24.24,17.08,U,8,1.02),(24.24,24.02,U,-6,1.02),(5.02,33.78,PF,250,1.02),(11.68,33.78,PF,280,1.02)]+eval(open('/tmp/claude-0/s/027124233555/scratchpad/undoor_more.txt').read())
m=M('metro'); P=m.P; T=m.I.reshape(-1,3); G=np.zeros(len(T),int); nm=[g[0] for g in m.a['groups']]
for k,g in enumerate(m.a['groups']): G[g[1]//3:(g[1]+g[2])//3]=k
B=np.stack([P[:,0],-P[:,2],P[:,1]],1); tot=0
for x,y,z,a,w in L:
    c,s=cos(radians(a)),sin(radians(a)); q=B-[x,y,z]; l=np.stack([q[:,0]*c+q[:,1]*s,-q[:,0]*s+q[:,1]*c,q[:,2]],1); ok=(l[:,0]>-.03)&(l[:,0]<w+.03)&(np.abs(l[:,1])<.10)&(l[:,2]>-.005)&(l[:,2]<2.12); t=np.nonzero(ok[T].all(1))[0]; from collections import Counter; C=Counter(nm[k] for k in G[t]); print((x,y,round(z,1),a),len(t),dict(C),'폭',l[np.unique(T[t]),0].max().round(3) if len(t) else None); tot+=len(t)
    if 'go' in sys.argv: T[t]=T[t][:,:1]
print('합',tot)
if 'go' in sys.argv: m.save({'ix':T.reshape(-1).astype('<u4' if m.a.get('w',4)==4 else '<u2')})
