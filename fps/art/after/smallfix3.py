import sys, bpy, numpy as np; from math import cos,sin,radians; from mvsign import *; from mathutils.bvhtree import BVHTree; from mathutils import Vector
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
def load(mp):
    m=M(mp); P=m.P; T=m.I.reshape(-1,3).astype(int); G=np.zeros(len(T),int); nm=[g[0] for g in m.a['groups']]
    for k,g in enumerate(m.a['groups']): G[g[1]//3:(g[1]+g[2])//3]=k
    return m,P,T,np.array(nm)[G]
m,P,T,N=load('yard')
for x,y,r in ((18.2,88.4,8),(28.6,90.4,92),(-17.6,78.6,91)):
    c,s=cos(radians(r)),sin(radians(r)); X=P[:,0]-x; Y=-P[:,2]-y; lx=X*c+Y*s; ly=-X*s+Y*c; v=np.unique(T[N=='trim']); v=v[(np.abs(lx[v])<2)&(np.abs(ly[v])<1.1)&(np.abs(P[v,1]-.8)<.02)]; a=lx[v]*1.70/1.85; b=ly[v]*.90/.95; P[v,0]=a*c-b*s+x; P[v,2]=-(a*s+b*c+y); print(x,'쓰레기 판 점',len(v))
m.P=P; m.save()
# 마을: 비스듬히 기댄 각목의 아랫끝이 땅에 닿는가
m,P,T,N=load('village'); ok=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2]); f=np.where(ok&(N=='timber'))[0]; t=T[f]; V,ix=np.unique(np.round(P[t.reshape(-1)]*1000).astype(np.int64),axis=0,return_inverse=True); I=ix.reshape(-1,3); e=np.concatenate([I[:,[0,1]],I[:,[1,2]]]); C=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),)*2),directed=False)[1][I[:,0]]
gr=BVHTree.FromPolygons(P.tolist(),T[ok&np.isin(N,['sand','fstone','mud','adobe','stucco','clay','reed','steel'])].tolist()); n=0
for q in np.unique(C):
    v=np.unique(t[C==q]); p=P[v]; e=np.ptp(p,axis=0); L=np.linalg.norm(e)
    if L<1.5 or e[1]<.4 or e[1]/L>.985 or max(e[0],e[2])<.5: continue
    lo=p[p[:,1]<p[:,1].min()+.12].mean(0); h=gr.ray_cast(Vector((lo[0],p[:,1].min()+.6,lo[2])),Vector((0,-1,0)),5); gap=None if h[0] is None else p[:,1].min()-h[0][1]; print('기댄 나무',p.mean(0).round(2),'길이',L.round(2),'아랫끝 틈',None if gap is None else round(gap,3))
    if gap is not None and .02<gap<.6: # 아랫끝만 내린다
        k=(p[:,1]-p[:,1].min())/e[1]; P[v,1]-=(gap+.03)*(1-k); n+=1
m.P=P; m.save(); print('내린 것',n)
