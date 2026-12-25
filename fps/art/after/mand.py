import json,gzip,base64,numpy as np
F='/home/user/claude-usage-meter/fps/data/man.json'
class Man:
    def __init__(s): s.j=json.load(open(F)); s.b=bytearray(gzip.decompress(base64.b64decode(s.j['gz'])))
    def g(s,m,k,t,w=1): o,n=s.j[m][k]; return np.frombuffer(bytes(s.b[o:o+n*np.dtype(t).itemsize]),t).reshape(-1,w).copy()
    def P(s,m): return s.g(m,'p','<u2',3)/65535*s.j[m]['k']+np.array(s.j[m]['lo'])
    def T(s,m): return s.g(m,'ix','<u4' if s.j[m]['w']==4 else '<u2',3).astype(int)
    def part(s,m,n): a,c=s.j[m]['parts'][n]; return s.T(m)[a//3:(a+c)//3]
    def put(s,m,k,a): o,n=s.j[m][k]; assert a.size==n; b=a.tobytes(); s.b[o:o+len(b)]=b
    def setP(s,m,P): s.put(m,'p',np.round((P-np.array(s.j[m]['lo']))/s.j[m]['k']*65535).clip(0,65535).astype('<u2').reshape(-1))
    def setN(s,m,N): s.put(m,'n',np.round(N*32767).clip(-32767,32767).astype('<i2').reshape(-1))
    def save(s): s.j['gz']=base64.b64encode(gzip.compress(bytes(s.b),9)).decode(); json.dump(s.j,open(F,'w'),separators=(',',':'))
def comps(T,P):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
    V=np.unique(T); mp=np.full(T.max()+1,-1); mp[V]=np.arange(len(V)); pr=cKDTree(P[V]).query_pairs(2e-4,output_type='ndarray'); e=np.concatenate([pr,mp[T][:,[0,1]],mp[T][:,[1,2]]]); C=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),)*2),directed=False)[1]; return V,C,C[mp[T[:,0]]]
