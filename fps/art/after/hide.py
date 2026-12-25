"""맵 자료의 거친 물건(트레일러 바퀴, 쇠 두루마리)을 그리지 않는 조각('hid')으로 옮긴다. 부딪힘은 남는다. 새 모형을 놓을 자리는 j.parts 에 적는다. hide.py [go]"""
import sys; from mvsign import *; from math import cos,sin,radians
TR=eval(open('/tmp/claude-0/s/027124233555/scratchpad/trailers.txt').read()); m=M('yard'); assert not any(g[0]=='hid' for g in m.a['groups']); P=m.P; T=m.I.reshape(-1,3).copy(); G=np.zeros(len(T),int); nm=[g[0] for g in m.a['groups']]
for k,g in enumerate(m.a['groups']): G[g[1]//3:(g[1]+g[2])//3]=k
B=np.stack([P[:,0],-P[:,2],P[:,1]],1); sel=np.zeros(len(T),bool); parts=dict(wheel=[],coil=[]); N=np.array(nm)[G]
def loc(x,y,r): c,s=cos(radians(r)),sin(radians(r)); q=B-[x,y,0]; return np.stack([q[:,0]*c+q[:,1]*s,-q[:,0]*s+q[:,1]*c,q[:,2]],1)
def world(x,y,r,p): c,s=cos(radians(r)),sin(radians(r)); return [round(p[0]*c-p[1]*s+x,4),round(p[2],4),round(-(p[0]*s+p[1]*c+y),4)]
for (x,y,r,*L) in TR:
    l=loc(x,y,r); load=L[0] if L else 'box'; n0=sel.sum()
    for a in (-3.9,-2.7):
        for e in (-1,1):
            for off,w in ((.98,.26),(.70,.24)):
                c=np.array([a,e*off,.5]); d=np.hypot(l[:,0]-c[0],l[:,2]-c[2]); ok=(d<.512)&(np.abs(l[:,1]-c[1])<w/2+.075); t=ok[T].all(1)&np.isin(N,['dark','steel','pipe']); ax=(l[T][:,:,1].max(1)-l[T][:,:,1].min(1)); big=np.array([d[q].min() for q in T[t]]) if t.any() else []; t&=~((N=='steel')&(np.abs(l[T][:,:,2]-.5).max(1)<.051)&(ax>.3)); sel|=t; parts['wheel'].append([*world(x,y,r,c),r+(180 if e>0 else 0),w])
    if load=='coil':
        for a in (-2.2,.4,2.8): c=np.array([a,0,1.12+.03+.62]); d=np.hypot(l[:,0]-c[0],l[:,2]-c[2]); ok=(d<.64)&(np.abs(l[:,1])<.63); t=ok[T].all(1)&(N=='shutter'); sel|=t; parts['coil'].append([*world(x,y,r,c),r])
    print((x,y,r,load),'고른 면',int(sel.sum()-n0))
from collections import Counter; print(Counter(N[sel]),len(parts['wheel']),len(parts['coil']))
if 'go' in sys.argv:
    hid=T[sel].reshape(-1).copy(); T[sel]=T[sel][:,:1]; ix=np.concatenate([T.reshape(-1),hid]).astype('<u4'); m.a['groups'].append(['hid',len(T)*3,len(hid)]); pad=(4-len(m.b)%4)%4; m.b+=b'\0'*pad; m.a['ix']=[len(m.b),len(ix)]; m.b+=ix.tobytes(); m.j['parts']=parts; m.save()
