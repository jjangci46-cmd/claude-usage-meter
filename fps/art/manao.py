"""차림마다 실제로 걸친 것만으로 가림(AO)을 다시 구한다. 없는 장비 밑이 검게 남지 않게. manao.py [go]"""
import bpy,sys,json,gzip,base64,numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from scipy.spatial import cKDTree as KD
import os; F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data','man.json'); j=json.load(open(F)); B=bytearray(gzip.decompress(base64.b64decode(j['gz']))); j.pop('aoL',None)
if 'aoB' in j: B=B[:j.pop('aoB')]
RAYS=56; rs=np.random.RandomState(5); D=rs.normal(size=(RAYS,3)); D/=np.linalg.norm(D,axis=1,keepdims=True); base0=len(B); aoL={}
for lev in ('body','far'):
    b=j[lev]; g=lambda k,t:np.frombuffer(bytes(B[b[k][0]:b[k][0]+b[k][1]*np.dtype(t).itemsize]),t); P=g('p','<u2').reshape(-1,3)/65535*b['k']+np.array(b['lo']); N=g('n','<i2').reshape(-1,3)/32767; N=N/np.maximum(np.linalg.norm(N,axis=1),1e-6)[:,None]; I=g('ix','<u4' if b['w']==4 else '<u2').astype(int); ao=g('ao','u1').astype(float); PT={k:I[a:a+n].reshape(-1,3) for k,(a,n) in b['parts'].items()}; allp=set(PT); done={}
    for look,Ls in j['looks'].items():
        for vi,L in enumerate(Ls):
            L=[q for q in L if q in PT and len(PT[q])]; key=tuple(sorted(L)); T=np.concatenate([PT[q] for q in L]); have=np.unique(T); miss=np.unique(np.concatenate([PT[q] for q in allp-set(L) if len(PT[q])]+[np.zeros((0,3),int)])); d,_=KD(P[miss]).query(P[have],distance_upper_bound=.16); c=have[(ao[have]<205)&(d<.16)]; tr=BVHTree.FromPolygons(P.tolist(),T.tolist()); out=ao.copy(); n=0
            for i in c:
                e=D+N[i]*1.03; e/=np.linalg.norm(e,axis=1,keepdims=True); p=Vector(P[i]+N[i]*.0015); s=0.
                for x in e: h=tr.ray_cast(p,Vector(x),.35); s+=1. if h[0] is None else min(1.,h[3]/.35)**.6
                v=s/RAYS*255
                if v>ao[i]+6: out[i]=v; n+=1
            # 겨드랑이: 팔을 반쯤 내린 자세로 재서 캄캄한데, 총을 들면 드러난다
            u=np.clip(1-np.abs(np.abs(P[:,0])-.165)/.085,0,1)*np.clip(1-np.abs(P[:,1]-1.335)/.19,0,1); u=np.clip(u*3,0,1); out=np.maximum(out,150*u+ao*(1-u))
            aoL.setdefault(look,[]).append({} if len(aoL.get(look,[]))==vi else None) if len(aoL.get(look,[]))<=vi else None
            q=np.clip(np.round(out),0,255).astype(np.uint8); df=(q.astype(int)-ao.astype(int)).clip(0,255).astype(np.uint8); while_=(4-len(B)%4)%4; B+=b'\0'*while_; aoL[look][vi][lev]=[len(B),len(df)]; B+=df.tobytes(); print(lev,look,vi,'다시 잰 점',len(c),'밝아진 점',n,flush=True)
if 'go' in sys.argv:
    j['aoL']=aoL; j['aoB']=base0; j['gz']=base64.b64encode(gzip.compress(bytes(B),9)).decode(); json.dump(j,open(F,'w'),separators=(',',':')); print('씀',len(j['gz'])//1024,'KB')
