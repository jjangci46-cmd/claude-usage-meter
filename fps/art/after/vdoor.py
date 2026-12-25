from mvsign import *; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
m=M('village'); T=m.I.reshape(-1,3); P=m.P; G=np.concatenate([np.full(g[2]//3,k) for k,g in enumerate(m.a['groups'])]); nm=np.array([g[0] for g in m.a['groups']]); sel=np.where(np.isin(nm[G],['doorb','doorg']))[0]; c=P[T[sel]].mean(1); pr=cKDTree(c).query_pairs(.22,output_type='ndarray'); C=connected_components(coo_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),shape=(len(c),)*2),directed=False)[1]; out=[]
for k in np.unique(C):
    t=sel[C==k]; V=P[np.unique(T[t])]; h=np.ptp(V[:,1]); 
    if h<1.75 or V[:,1].min()>4: continue
    q=V[:,[0,2]]; mc=q.mean(0); u,s,vt=np.linalg.svd(q-mc,full_matrices=False); d=vt[0]; a=(q-mc)@d; e0=mc+d*a.min(); e1=mc+d*a.max(); out.append((nm[G[t[0]]],e0.round(2).tolist(),e1.round(2).tolist(),round(float(np.ptp(a)),2),round(float(np.ptp((q-mc)@vt[1])),3),round(float(V[:,1].min()),2),round(float(V[:,1].max()),2),len(t)))
for o in out: print(o)
print(len(out))
import sys,json
D=[]
for a in out:
    if a[3]>2: continue
    if any(np.hypot(a[1][0]-b[1][0],a[1][1]-b[1][1])<.15 for b in D): continue
    D.append(a)
print('문',len(D)); json.dump([[*a[1],*a[2],a[3],a[0]] for a in D],open('vdoors.json','w'),default=str)
if 'go' in sys.argv:
    st=np.where(nm[G]=='steel')[0]; T2=T.copy(); n=0
    for k in np.unique(C):
        t=sel[C==k]; V=P[np.unique(T[t])]
        if np.ptp(V[:,1])<1.75 or V[:,1].min()>4 or np.ptp(V[:,0])+np.ptp(V[:,2])>3: continue
        T2[t]=T2[t][:,:1]; n+=len(t)
    cs=P[T[st]]; 
    for a in D:
        e0=np.array(a[1]); e1=np.array(a[2]); d=e1-e0; L=np.linalg.norm(d); d/=L; q=cs[:,:,[0,2]]-e0; al=q@d; pe=np.abs(q[...,0]*-d[1]+q[...,1]*d[0]); ok=((al>-.1)&(al<L+.1)&(pe<.09)&(cs[:,:,1]<2.2)).all(1); T2[st[ok]]=T2[st[ok]][:,:1]; n+=int(ok.sum())
    print('뺀 면',n); o,c=m.a['ix'][:2]; m.b[o:o+c*4]=T2.reshape(-1).astype('<u4').tobytes(); m.save()
