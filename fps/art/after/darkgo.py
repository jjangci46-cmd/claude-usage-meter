import sys,json,gzip,base64,numpy as np
D='/home/user/claude-usage-meter/fps/data/map/'
for m,t in [a.split(':') for a in sys.argv[1:]]:
    f=f'{D}{m}_{t}.json'; l=json.load(open(f)); b=bytearray(gzip.decompress(base64.b64decode(l['gz']))); o,sz=l['light']['d']; S=np.frombuffer(bytes(b[o:o+sz]),np.uint8).reshape(-1,4).copy(); R=np.nan_to_num(np.array(json.load(open(f'dark_{m}_{t}.json')),float))
    if not len(R): print(m,t,'없음'); continue
    k=R[:,0].astype(int); x=np.sqrt(np.clip(R[:,1:]*.85/(l['lmk']*np.pi),0,1)); c=np.where(x<=.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-9),1/2.4)-.055); v=np.round(c*255).clip(0,255); was=S[k,:3].mean(); S[k,:3]=np.maximum(S[k,:3],v).astype(np.uint8); b[o:o+sz]=S.tobytes(); l['gz']=base64.b64encode(gzip.compress(bytes(b),9)).decode(); json.dump(l,open(f,'w'),separators=(',',':')); print(m,t,len(k),'점, 밝기',round(float(was),1),'→',round(float(S[k,:3].mean()),1),'보통',np.median(S[:,:3].mean(1)))
