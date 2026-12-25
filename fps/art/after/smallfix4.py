import sys, numpy as np; from mvsign import *; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
m=M('metro'); P=m.P; T=m.I.reshape(-1,3).copy().astype(int); n=0
for g in m.a['groups']:
    if g[0]!='rubber': continue
    s=slice(g[1]//3,(g[1]+g[2])//3); t=T[s]; V,i=np.unique(np.round(P[t.reshape(-1)]*2000).astype(int),axis=0,return_inverse=True); i=i.reshape(-1,3); e=np.concatenate([i[:,[0,1]],i[:,[1,2]]]); C=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),)*2),directed=False)[1][i[:,0]]
    for c in np.unique(C):
        k=C==c; p=P[t[k]].reshape(-1,3); d=np.ptp(p,axis=0)
        if d[1]>1.2 and max(d[0],d[2])<.013: t[k]=t[k][:,:1]; n+=1
    T[s]=t
o,l=m.a['ix']; bb=T.reshape(-1).astype('<u4' if m.a.get('w',4)==4 else '<u2').tobytes(); m.b[o:o+len(bb)]=bb; m.save(); print('없앤 홈',n)
