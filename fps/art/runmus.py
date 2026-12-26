import sys; PT=sys.argv[1] if len(sys.argv)>1 else ''
from music import *; import time
src=open('fx2.py').read(); ns=dict(globals()); exec(src[src.index('PAD = .08'):src.index("if __name__ == '__main__' or 1:")],ns)
fi='mus/info.json'; I=json.load(open(fi)) if os.path.exists(fi) else {}
for k,f in MU.items():
    if k in I and not (PT and re.match(PT,k)): continue
    if PT and not re.match(PT,k): continue
    t=time.time(); x=f(); assert np.isfinite(x).all(),k; loop=k not in('mu_sad','mu_end'); np.save(f'mus/{k}.npy',x.astype(np.float32)); ns['save'](k,x,len(x)/SR if loop else 0,f'mus/{k}.mp3',br='112k'); I=json.load(open(fi)) if os.path.exists(fi) else {}; I[k]=[round(len(x)/SR,5),.08] if loop else [round(len(x)/SR,2)]; json.dump(I,open(fi,'w')); print(k,I[k],'LUFS %.1f 최대 %.2f 좌우상관 %.2f %.0fs'%(lufs(x),np.abs(x).max(),np.corrcoef(x[:,0],x[:,1])[0,1],time.time()-t),flush=True)
if all(k in I for k in MU): print('묶음',ns['pack'](MU,'mus',WT+'/data/mus',I)//1024,'KB')
