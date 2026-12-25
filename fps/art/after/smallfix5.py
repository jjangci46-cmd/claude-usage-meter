import sys, numpy as np; from mvsign import *; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
for mp in ('metro',):
    m=M(mp); P=m.P; T=m.I.reshape(-1,3).copy().astype(int); n=0; L=[]
    for g in m.a['groups']:
        if g[0]!='glass': continue
        s=slice(g[1]//3,(g[1]+g[2])//3); t=T[s]; al=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2]); V,i=np.unique(np.round(P[t.reshape(-1)]*2000).astype(int),axis=0,return_inverse=True); i=i.reshape(-1,3); e=np.concatenate([i[:,[0,1]],i[:,[1,2]]]); C=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),)*2),directed=False)[1][i[:,0]]
        for c in np.unique(C[al]):
            k=(C==c)&al; u=np.unique(i[k])
            if len(u)==3 and np.ptp(P[t[k]].reshape(-1,3),axis=0)[1]>.02: p=P[t[k]].reshape(-1,3); L.append((p.mean(0).round(2).tolist(),np.ptp(p,axis=0).round(2).tolist())); t[k]=t[k][:,:1]; n+=1
        T[s]=t
    print(mp,'유리 조각',n,L[:6])
    if n and 'go' in sys.argv: o,l=m.a['ix']; bb=T.reshape(-1).astype('<u4' if m.a.get('w',4)==4 else '<u2').tobytes(); m.b[o:o+len(bb)]=bb; m.save()
