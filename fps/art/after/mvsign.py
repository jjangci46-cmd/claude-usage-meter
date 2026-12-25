"""간판 자리 고치기: 맵 자료 안의 간판 면을 찾아 옮기고 줄인다 (빛 지도 자리는 그대로)"""
import sys,json,gzip,base64,numpy as np
F='/home/user/claude-usage-meter/fps/data/map/%s.json'
class M:
    def __init__(s,n):
        s.n=n; s.j=json.load(open(F%n)); s.a=s.j['arch']; s.b=bytearray(gzip.decompress(base64.b64decode(s.j['gz']))); g=lambda k,t:np.frombuffer(s.b,t,s.a[k][1],s.a[k][0]).copy()
        s.P=g('pf','<f4').reshape(-1,3); s.I=g('ix','<u4' if s.a.get('w',4)==4 else '<u2').astype(np.uint32); print(n,{k:v for k,v in s.a.items() if k not in('groups',)}); s.g=g
    def quads(s,mat):
        for n,o,c in [g[:3] for g in s.a['groups']]:
            if n==mat:
                for t in range(o,o+c,6): yield sorted(set(s.I[t:t+6].tolist()))
    def find(s,mat,c,r=.5,amin=.08):
        o=[]
        for q in s.quads(mat):
            p=s.P[q]; d=np.abs(p.mean(0)-np.array(c)).max(); e=p.max(0)-p.min(0)
            if d<r and np.sort(e)[1]*np.sort(e)[2]>amin: o.append(q)
        return o
    def near(s,lo,hi):
        """상자 안에 온전히 든 삼각형들의 점과 재질"""
        T=s.I.reshape(-1,3); ok=((s.P[T]>=lo)&(s.P[T]<=hi)).all((1,2)); G=np.zeros(len(T),int); 
        for k,(n,o,c) in enumerate([g[:3] for g in s.a['groups']]): G[o//3:(o+c)//3]=k
        return np.unique(T[ok]),{s.a['groups'][k][0]:int((G[ok]==k).sum()) for k in np.unique(G[ok])}
    def save(s,extra={}):
        for k,(arr) in {'pf':s.P.astype('<f4'),**extra}.items(): o=s.a[k][0]; bb=arr.tobytes(); s.b[o:o+len(bb)]=bb
        s.j['gz']=base64.b64encode(gzip.compress(bytes(s.b),9)).decode(); json.dump(s.j,open(F%s.n,'w'),separators=(',',':')); print('씀',s.n,s.j['lay'])
