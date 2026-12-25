"""벽 속에 반쯤 묻힌 창문·덧창 찾기 (사막 마을). buried.py [go] : 묻힌 만큼 바깥으로 내민다"""
import sys, bpy, numpy as np; from mvsign import *; from mathutils.bvhtree import BVHTree; from mathutils import Vector
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
m=M('village'); P=m.P.astype(float); T=m.I.reshape(-1,3).astype(int); G=np.zeros(len(T),int); nm=[g[0] for g in m.a['groups']]
for k,g in enumerate(m.a['groups']): G[g[1]//3:(g[1]+g[2])//3]=k
N=np.array(nm)[G]; ok=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2]); W=ok&np.isin(N,['adobe','stucco','limew','ochre','clay','mudroof']); bv=BVHTree.FromPolygons(P.tolist(),T[W].tolist()); D=np.where(ok&np.isin(N,['doorb','doorg']))[0]
t=T[D]; V,ix=np.unique(np.round(P[t.reshape(-1)]*500).astype(np.int64),axis=0,return_inverse=True); I=ix.reshape(-1,3); e=np.concatenate([I[:,[0,1]],I[:,[1,2]]]); C=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),)*2),directed=False)[1][I[:,0]]
# 가까운 판자끼리 한 창으로 묶는다
cen=np.array([P[t[C==c]].reshape(-1,3).mean(0) for c in range(C.max()+1)]); pr=cKDTree(cen).query_pairs(.55,output_type='ndarray'); L=connected_components(coo_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),shape=(len(cen),)*2),directed=False)[1]; dirs=[Vector(d) for d in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1))]; out=[]
for l in range(L.max()+1):
    f=D[np.isin(C,np.where(L==l)[0])]; c=P[T[f]].mean(1); lo,hi=P[T[f]].reshape(-1,3).min(0),P[T[f]].reshape(-1,3).max(0); best=(0,0,0)
    if hi[1]-lo[1]>1.75 or hi[1]-lo[1]<.5: continue
    for k,d in enumerate(dirs):
        h=[]; 
        for q in c:
            r=bv.ray_cast(Vector(q),d,.4)
            if r[0] is not None and r[1].dot(d)>.4: h.append(r[3])
        if len(h)>best[0]: best=(len(h),k,max(h))
    if best[0]/len(c)>.12: out.append((round(best[0]/len(c),2),best[1],round(best[2],3),((lo+hi)/2).round(2).tolist(),(hi-lo).round(2).tolist(),f))
print('덧창 묶음',L.max()+1,'묻힌 것',len(out)); [print(o[:5]) for o in out]
if 'go' in sys.argv:
    done=np.zeros(len(P),bool); n=0
    tim=ok&np.isin(N,['timber','doorb','doorg','dark','steel']); ct=P[T].mean(1)
    for fr,k,dep,cc,sz,f in out:
        d=np.array(dirs[k]); half=np.array(sz)/2+[.16,.22,.16]; half=np.where(np.abs(d)>.5,.30,half); q=tim&(np.abs(ct-np.array(cc))<=half).all(1); vs=np.unique(T[q]); far=P[vs]; vs=vs[(np.abs(far-np.array(cc))<=half+.12).all(1)&~done[vs]]; P[vs]+=d*(dep+.035); done[vs]=True; n+=len(vs)
    m.P=P.astype(np.float32); m.save(); print('옮긴 점',n)
