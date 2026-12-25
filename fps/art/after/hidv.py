"""틀에 가려진 꼭짓점 때문에 넓은 판이 까맣게 보이는 소품을 찾아 빛을 고친다. hidv.py 맵 [go]"""
import bpy,sys,json,gzip,base64,numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector
D='/home/user/claude-usage-meter/fps/data/map/'; m=sys.argv[1]; go='go' in sys.argv
j=json.load(open(D+m+'.json')); B=gzip.decompress(base64.b64decode(j['gz'])); L={}
for t in ('day','night'): l=json.load(open(f'{D}{m}_{t}.json')); b=bytearray(gzip.decompress(base64.b64decode(l['gz']))); o,sz=l['light']['d']; L[t]=[l,b,o,sz,np.frombuffer(bytes(b[o:o+sz]),np.uint8).reshape(-1,4).copy()]
q=np.random.RandomState(1); H=q.normal(size=(48,3)); H/=np.linalg.norm(H,axis=1)[:,None]
def ao(bv,p,n,far):
    h=np.where((H@n)[:,None]<0,-H,H)*.95+n*.05; w=np.maximum(0,h@n); s=0
    for d,k in zip(h,w): s+=k*(bv.ray_cast(Vector(p+n*.004),Vector(d),far)[0] is None)
    return s/w.sum()
tot=0
for name,r0 in j['props'].items():
    M=len(r0['at'])//16
    for lev,r in (('',r0),('먼',r0.get('lod'))):
        if not r: continue
        g=lambda k,t,w:np.frombuffer(B[r[k][0]:r[k][0]+r[k][1]*np.dtype(t).itemsize],t).reshape(-1,w); P=g('p','<u2',3)/65535*r['k']+np.array(r['lo']); N=g('n','<i2',3)/32767; T=g('ix','<u2' if r['w']==2 else '<u4',3).astype(int); N=N/np.maximum(np.linalg.norm(N,axis=1),1e-6)[:,None]
        X=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); A=np.linalg.norm(X,axis=1)/2; big=np.nonzero(A>max(.004,A.sum()*.004))[0]
        if not len(big): continue
        bv=BVHTree.FromPolygons(P.tolist(),T.tolist()); far=float(r['k'])*.6; hid={}; op={}
        for t in big:
            c=P[T[t]].mean(0); fn=X[t]/(2*A[t]); fn=fn if (N[T[t]]@fn).sum()>0 else -fn; ac=ao(bv,c,fn,far)
            for v in T[t]:
                if v not in op: op[v]=ao(bv,P[v],N[v],far)
                if ac>.5 and op[v]<.35*ac: hid[v]=max(hid.get(v,0),ac)
        if not hid: continue
        hv=np.array(sorted(hid)); S=L['day'][4]; lit=S[r['row']:r['row']+M*len(P),:3].reshape(M,-1,3).astype(float); lm=lit.mean((0,2)); good={}
        fix=[]
        for v in hv:
            c=np.nonzero(N@N[v]>.8)[0]; c=c[~np.isin(c,hv)]; c=c[lm[c]>.5*np.median(lm[c])] if len(c) else c
            if len(c)<2: continue
            d=np.linalg.norm(P[c]-P[v],axis=1); o_=np.argsort(d)[:12]; w=1/(d[o_]**2+1e-3); n=(lit[:,c[o_]]*(w/w.sum())[None,:,None]).sum(1); 
            if n.mean()>1.6*lm[v]+6: fix.append((v,c[o_],w/w.sum()))
        if not fix: continue
        a_=sum(A[t] for t in big if set(T[t])&{f[0] for f in fix}); tot+=len(fix)*M; print(f'{m} {name}{lev} {M}개: 가려진 점 {len(fix)}/{len(P)}, 까맣던 면 {a_/A.sum()*100:.0f}%, 밝기 {np.mean([lm[f[0]] for f in fix]):.0f} → {np.mean([(lm[f[1]]*f[2]).sum() for f in fix]):.0f}',flush=True)
        if go:
            for t in L:
                a=L[t][4]; x=a[r['row']:r['row']+M*len(P),:3].reshape(M,-1,3).astype(float); y=x.copy()
                for v,c,w in fix: y[:,v]=np.maximum(x[:,v],(x[:,c]*w[None,:,None]).sum(1))
                a[r['row']:r['row']+M*len(P),:3]=np.round(y).clip(0,255).reshape(-1,3).astype(np.uint8)
print(m,'고칠 점',tot)
if go and tot:
    for t in L: l,b,o,sz,a=L[t]; b[o:o+sz]=a.tobytes(); l['gz']=base64.b64encode(gzip.compress(bytes(b),9)).decode(); json.dump(l,open(f'{D}{m}_{t}.json','w'),separators=(',',':'))
