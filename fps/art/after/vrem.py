from mvsign import *; import json
m=M('village'); T=m.I.reshape(-1,3).copy(); P=m.P; G=np.concatenate([np.full(g[2]//3,k) for k,g in enumerate(m.a['groups'])]); nm=np.array([g[0] for g in m.a['groups']]); st=np.where(np.isin(nm[G],['doorb','doorg','steel']))[0]; cs=P[T[st]]; n=0
A=np.linalg.norm(np.cross(cs[:,1]-cs[:,0],cs[:,2]-cs[:,0]),axis=1)
for a in json.load(open('vdoors.json')):
    e0=np.array(a[:2]); e1=np.array(a[2:4]); d=e1-e0; L=np.linalg.norm(d); d/=L; q=cs[:,:,[0,2]]-e0; al=q@d; pe=np.abs(q[...,0]*-d[1]+q[...,1]*d[0]); ok=((al>-.12)&(al<L+.12)&(pe<.10)&(cs[:,:,1]<2.25)).all(1)&(A>1e-7); T[st[ok]]=T[st[ok]][:,:1]; n+=int(ok.sum())
print('더 뺀 면',n); o,c=m.a['ix'][:2]; m.b[o:o+c*4]=T.reshape(-1).astype('<u4').tobytes(); m.save()
