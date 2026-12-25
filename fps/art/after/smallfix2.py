import sys, bpy, numpy as np; from math import cos,sin,radians; from mvsign import *; from mathutils.bvhtree import BVHTree; from mathutils import Vector
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
# 1) 철제 통 벽을 뚫고 나온 고철을 감춘다
m=M('yard'); P=m.P; T=m.I.reshape(-1,3).copy().astype(int); G=np.zeros(len(T),int); nm=[g[0] for g in m.a['groups']]
for k,g in enumerate(m.a['groups']): G[g[1]//3:(g[1]+g[2])//3]=k
N=np.array(nm)[G]; tot=0
for x,y,r in ((18.2,88.4,8),(28.6,90.4,92),(-17.6,78.6,91)):
    c,s=cos(radians(r)),sin(radians(r)); X=P[:,0]-x; Y=-P[:,2]-y; lx=X*c+Y*s; ly=-X*s+Y*c; h=P[:,1]; near=(np.abs(lx)<3)&(np.abs(ly)<1.8)&(h>.6)&(h<1.6); f=np.where(near[T].all(1)&np.isin(N,['steel','pipe','containr','iron'])&(T[:,0]!=T[:,1]))[0]; t=T[f]; V,ix=np.unique(np.round(P[t.reshape(-1)]*1000).astype(np.int64),axis=0,return_inverse=True); I=ix.reshape(-1,3); e=np.concatenate([I[:,[0,1]],I[:,[1,2]]]); C=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),)*2),directed=False)[1][I[:,0]]
    for q in np.unique(C):
        k=f[C==q]; v=np.unique(T[k]); lim=1.5+.5*(h[v]-.12)/1.13-.06; ext=np.array([np.ptp(lx[v]),np.ptp(ly[v])])
        if ext.max()>1.9 or len(k)>14: continue
        if (np.abs(lx[v])>lim).any() and (h[v]<1.24).any() and (h[v].min()>.7) or (np.abs(ly[v])>.93).any(): 
            if N[k[0]]=='containr' and r==92 and np.ptp(h[v])<.12 and ext.max()>1.5: continue
            print('뚫음',x,N[k[0]],len(k),ext.round(2),h[v].min().round(2),h[v].max().round(2),np.abs(lx[v]).max().round(2)); T[k]=T[k][:,:1]; tot+=len(k)
o,l=m.a['ix']; bb=T.reshape(-1).astype('<u4').tobytes(); m.b[o:o+len(bb)]=bb; m.j['parts']['box']=[b for b in m.j['parts']['box'] if b[4]<.2]; m.save(); print('감춘 면',tot)
w=M('warehouse'); w.j['parts'].pop('box',None); w.save()
# 2) 바깥으로 내민 덧창의 빛 지도 자리를 바로 뒤 벽의 자리로 옮긴다
m=M('village'); P=m.P.astype(float); T=m.I.reshape(-1,3).astype(int); G=np.zeros(len(T),int); nm=[g[0] for g in m.a['groups']]
for k,g in enumerate(m.a['groups']): G[g[1]//3:(g[1]+g[2])//3]=k
N=np.array(nm)[G]; ok=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2]); W=np.where(ok&np.isin(N,['adobe','stucco','limew','ochre','clay']))[0]; bv=BVHTree.FromPolygons(P.tolist(),T[W].tolist()); u=m.g('u2','<u2').reshape(-1,2).astype(float); n=0; ct=P[T].mean(1); tim=ok&np.isin(N,['timber','doorb','doorg'])
for c in ((13.42,1.68,-50.6),(13.42,4.67,-50.6),(15.2,1.68,-45.42),(15.2,4.67,-45.42),(18.8,1.68,-45.42),(22.08,1.68,-47.6),(22.08,4.67,-47.6)):
    q=tim&(np.abs(ct-np.array(c))<=[.72,.85,.72]).all(1); vs=np.unique(T[q])
    for i in vs:
        co,no,f,d=bv.find_nearest(Vector(P[i])); t=T[W[f]]; a,b,e=P[t]; M_=np.stack([a-e,b-e],1); s=np.linalg.lstsq(M_,np.array(co)-e,rcond=None)[0]; bc=np.clip([s[0],s[1],1-s.sum()],0,1); u[i]=(bc[:,None]*u[t]).sum(0)/bc.sum(); n+=1
o,l=m.a['u2']; bb=np.round(u).astype('<u2').tobytes(); m.b[o:o+len(bb)]=bb; m.save(); print('빛 자리를 옮긴 점',n)
