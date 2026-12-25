"""떠 있는 작은 조각을 감추고, 철제 통 모서리와 컨베이어 모터를 parts.box 로 다시 놓는다"""
import sys, pickle, numpy as np; from math import cos,sin,radians; from mvsign import *
def hide(mp, sel, parts=None):
    m=M(mp); P=m.P; T=m.I.reshape(-1,3).copy(); G=np.zeros(len(T),int); nm=[g[0] for g in m.a['groups']]
    for k,g in enumerate(m.a['groups']): G[g[1]//3:(g[1]+g[2])//3]=k
    n=0
    for mat,cnt,c,s in sel:
        a=np.array(c)-np.array(s)/2-.012; b=np.array(c)+np.array(s)/2+.012; k=np.array([nm[g]==mat for g in G])&((P[T]>=a)&(P[T]<=b)).all((1,2)); T[k]=T[k][:,:1]; n+=int(k.sum())
    t=m.I.dtype; o,l=m.a['ix']; w=m.a.get('w',4); bb=T.reshape(-1).astype('<u4' if w==4 else '<u2').tobytes(); m.b[o:o+len(bb)]=bb
    if parts: q=m.j.setdefault('parts',{}); q.update(parts)
    m.save(); print(mp,'감춘 면',n)
fl=lambda mp,f: [o for o in pickle.load(open(f'floaty_{mp}.pkl','rb')) if f(o)]
hide('village', fl('village', lambda o:o[0]=='dark'))
R=lambda x,y,r,X,Y: (X*cos(radians(r))-Y*sin(radians(r))+x, X*sin(radians(r))+Y*cos(radians(r))+y)
box=[]
for x,y,r,c in ((18.2,88.4,8,'#1f5a35'),(28.6,90.4,92,'#93271f'),(-17.6,78.6,91,'#24617f')):
    for a in (-2.,2.):
        for b in (-1.,1.): X,Y=R(x,y,r,a,b); box.append([round(X,4),1.25,round(-Y,4),r,.098,.098,.098,c])
def motor(x,y,r,L,h): X,Y=R(x,y,r,L*.42+.25,-.545); return [round(X,4),h-.24,round(-Y,4),r,.46,.24,.26,'#7d2a22']
hide('yard', fl('yard', lambda o:o[0]=='containr' and o[2][1]<1), dict(box=box+[motor(-30.4,22.5,90,8.0,.92)]))
hide('warehouse', fl('warehouse', lambda o:o[0]=='containr'), dict(box=[motor(7.4,3.6,90,6.4,.92)]))
