"""넓은 판의 꼭짓점이 모두 가려져 새까맣게 구워진 소품 찾기: 판 가운데가 열려 있는데(ac>.45) 구운 밝기가 같은 물건의 열린 점들보다 훨씬 어두운 면. hidv2.py 맵 [go]"""
import bpy,sys,json,gzip,base64,numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector
D='/home/user/claude-usage-meter/fps/data/map/'; m=sys.argv[1]; go='go' in sys.argv
j=json.load(open(D+m+'.json')); B=gzip.decompress(base64.b64decode(j['gz'])); L={}
for t in ('day','night'): l=json.load(open(f'{D}{m}_{t}.json')); b=bytearray(gzip.decompress(base64.b64decode(l['gz']))); o,sz=l['light']['d']; L[t]=[l,b,o,sz,np.frombuffer(bytes(b[o:o+sz]),np.uint8).reshape(-1,4).copy()]
q=np.random.RandomState(1); H=q.normal(size=(40,3)); H/=np.linalg.norm(H,axis=1)[:,None]; tot=0
def ao(bv,p,n,far):
    h=np.where((H@n)[:,None]<0,-H,H)*.95+n*.05; w=np.maximum(0,h@n); return sum(k*(bv.ray_cast(Vector(p+n*.004),Vector(d),far)[0] is None) for d,k in zip(h,w))/w.sum()
for name,r0 in j['props'].items():
    M=len(r0['at'])//16
    for lev,r in (('',r0),('먼',r0.get('lod'))):
        if not r: continue
        g=lambda k,t,w:np.frombuffer(B[r[k][0]:r[k][0]+r[k][1]*np.dtype(t).itemsize],t).reshape(-1,w); P=g('p','<u2',3)/65535*r['k']+np.array(r['lo']); N=g('n','<i2',3)/32767; T=g('ix','<u2' if r['w']==2 else '<u4',3).astype(int); N=N/np.maximum(np.linalg.norm(N,axis=1),1e-6)[:,None]
        X=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); A=np.linalg.norm(X,axis=1)/2; big=np.nonzero(A>max(.0025,A.sum()*.002))[0]
        if not len(big): continue
        S=L['day'][4]; lit=S[r['row']:r['row']+M*len(P),:3].reshape(M,-1,3).astype(float); lm=lit.mean((0,2)); ref=np.percentile(lm,75)
        dark=[t for t in big if lm[T[t]].min()<.55*ref]
        if not dark: continue
        bv=BVHTree.FromPolygons(P.tolist(),T.tolist()); far=float(r['k'])*.6; op={}; fix={}; a_=0
        for t in dark:
            c=P[T[t]].mean(0); fn=X[t]/(2*A[t]); fn=fn if (N[T[t]]@fn).sum()>0 else -fn; ac=ao(bv,c,fn,far)
            W=np.array(r0['at']).reshape(-1,16); wy=(W[:,1]*fn[0]+W[:,5]*fn[1]+W[:,9]*fn[2])/np.linalg.norm(W[:,4:7],axis=1)
            if ac>.45 and np.mean(wy)>-.45: 
                h=[v for v in T[t] if lm[v]<.55*ref and op.setdefault(v,None) is None and op.__setitem__(v,ao(bv,P[v],N[v],far)) is None or op.get(v) is not None]; h=[v for v in h if op[v]<.4*ac and lm[v]<.55*ref]
                if h: a_+=A[t]; [fix.__setitem__(v,max(fix.get(v,0),ac)) for v in h]
        if not fix or a_/A.sum()<.01: continue
        good=np.nonzero((lm>.6*ref))[0]; tot+=len(fix)*M; cnt=0
        if go:
            for v,ac in fix.items():
                w=np.maximum(0,N[good]@N[v])**2+.03; d=np.linalg.norm(P[good]-P[v],axis=1); w=w/(d+.05*r['k']); w/=w.sum()
                for t in L:
                    a=L[t][4]
                    for k in range(M): i=r['row']+k*len(P); n=(a[i+good,:3]*w[:,None]).sum(0)*(.55+.4*ac); a[i+v,:3]=np.maximum(a[i+v,:3],n.clip(0,255)).round().astype(np.uint8)
        print(f'{m} {name}{lev} {M}개: 까만 판 {a_/A.sum()*100:.0f}%, 점 {len(fix)}, 밝기 {np.mean([lm[v] for v in fix]):.0f} / 보통 {ref:.0f}',flush=True)
print(m,'점',tot)
if go and tot:
    for t in L: l,b,o,sz,a=L[t]; b[o:o+sz]=a.tobytes(); l['gz']=base64.b64encode(gzip.compress(bytes(b),9)).decode(); json.dump(l,open(f'{D}{m}_{t}.json','w'),separators=(',',':'))
