"""어디에도 닿지 않고 떠 있는 조각 찾기: 이어진 덩어리마다, 3cm 안에 다른 덩어리의 면이 있는지 본다"""
import sys, bpy, numpy as np, pickle; from mvsign import *; from mathutils.bvhtree import BVHTree; from mathutils import Vector
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
mp=sys.argv[1]; m=M(mp); P=m.P.astype(float); T=m.I.reshape(-1,3).astype(int); G=np.zeros(len(T),int); nm=[g[0] for g in m.a['groups']]
for k,g in enumerate(m.a['groups']): G[g[1]//3:(g[1]+g[2])//3]=k
ok=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2]); skip={'yfol','ydec','fence','floodglow','lampglow'}; ok&=np.array([nm[g] not in skip and nm[g]!='hid' for g in G]); T=T[ok]; G=G[ok]
V,ix=np.unique(np.round(P[T.reshape(-1)]*1000).astype(np.int64),axis=0,return_inverse=True); I=ix.reshape(-1,3); V=V/1000.; e=np.concatenate([I[:,[0,1]],I[:,[1,2]]]); C=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),)*2),directed=False)[1][I[:,0]]
# 소품도 닿을 곳으로 친다
F=I.tolist(); VV=V.tolist(); n0=len(F); own=list(C); import json,gzip,base64
b=bytes(m.b)
for n,v in m.j['props'].items():
    q=np.frombuffer(b[v['p'][0]:v['p'][0]+v['p'][1]*2],'<u2').reshape(-1,3)/65535*v['k']+np.array(v['lo']); t=np.frombuffer(b[v['ix'][0]:v['ix'][0]+v['ix'][1]*v['w']],'<u2' if v['w']==2 else '<u4').reshape(-1,3).astype(int)
    if len(t)>6000: t=t[::3]
    for i in range(0,len(v['at']),16): A=np.array(v['at'][i:i+16]).reshape(4,4).T; o=len(VV); VV+=(q@A[:3,:3].T+A[:3,3]).tolist(); F+=(t+o).tolist(); own+=[-1-i]*len(t)
bv=BVHTree.FromPolygons(VV,F,epsilon=0.); own=np.array(own); cnt=np.bincount(C); out=[]
order=np.argsort(C,kind='stable'); st=np.concatenate([[0],np.cumsum(cnt)])
for c in range(len(cnt)):
    f=order[st[c]:st[c+1]]; p=V[np.unique(I[f])]; lo,hi=p.min(0),p.max(0)
    if np.linalg.norm(hi-lo)>4 or lo[1]>9: continue
    ctr=V[I[f]].mean(1); pts=np.concatenate([p,ctr]); pts=pts if len(pts)<400 else pts[::len(pts)//400+1]; hit=False
    for q in pts:
        for co,no,i,d in bv.find_nearest_range(Vector(q),.03):
            if own[i]!=c: hit=True; break
        if hit: break
    if not hit:
        E=np.unique(np.sort(np.concatenate([I[f][:,[0,1]],I[f][:,[1,2]],I[f][:,[2,0]]]),1),axis=0)[:300]
        for a,b_ in E:
            o=Vector(V[a]); d=Vector(V[b_])-o; L=d.length
            if L<1e-4: continue
            d.normalize(); s0=0.
            while s0<L:
                h=bv.ray_cast(o+d*s0,d,L-s0)
                if h[0] is None: break
                if own[h[2]]!=c: hit=True; break
                s0+=h[3]+.002
            if hit: break
    if not hit: out.append((nm[G[f[0]]],len(f),((lo+hi)/2).round(2).tolist(),(hi-lo).round(2).tolist()))
print(mp,'떠 있는 덩어리',len(out)); [print(' ',o) for o in out[:80]]; pickle.dump(out,open(f'floaty_{mp}.pkl','wb'))
