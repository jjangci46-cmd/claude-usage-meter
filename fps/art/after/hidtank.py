"""산업단지 연료 탱크의 몸통과 끝판(재질 tankw)을 'hid' 로 옮기고, 새 둥근 탱크 자리를 j.parts.tank 에 적는다. hidtank.py [go]"""
import sys; from mvsign import *; m=M('yard'); P=m.P; T=m.I.reshape(-1,3).copy(); G=np.zeros(len(T),int); nm=[g[0] for g in m.a['groups']]; print(nm)
for k,g in enumerate(m.a['groups']): G[g[1]//3:(g[1]+g[2])//3]=k
N=np.array(nm)[G]; sel=N=='tankw'; print('면',sel.sum()); C=P[T[sel]].mean(1); print(C.min(0),C.max(0)); L=[[-31.8,2.15,-y,7.8,1.45] for y in (76.6,81.9,87.2)]
for q in L:
    k=(np.abs(C[:,2]-q[2])<1.6)&(np.abs(C[:,0]-q[0])<4.6); print(q,k.sum())
if 'go' in sys.argv:
    h=m.a['groups'][nm.index('hid')]; old=T[h[1]//3:(h[1]+h[2])//3].reshape(-1); new=T[sel].reshape(-1).copy(); T[sel]=T[sel][:,:1]
    assert h[1]+h[2]==T.size,'hid 가 끝이 아니다'; ix=np.concatenate([T.reshape(-1),new]).astype('<u4'); h[2]+=len(new); pad=(4-len(m.b)%4)%4; m.b+=b'\0'*pad; m.a['ix']=[len(m.b),len(ix)]; m.b+=ix.tobytes(); m.j['parts']['tank']=L; m.save(); print('했다')
