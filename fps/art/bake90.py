import sys,os,time; sys.path.insert(0,'/tmp/claude-0/s/027124233555/scratchpad/man90'); sys.path.insert(0,'/home/user/claude-usage-meter/.claude/worktrees/agent-a4fabdb0d8d79ad72/fps/art')
from cloth90 import *; bpy.ops.wm.read_factory_settings(use_empty=True); t0=time.time()
d=dict(np.load(sys.argv[1])); n0=len(d['V0']); d['ip0']=d['ip'][:n0]; u,pid=panels(d); L,a,b=bake(d,u,pid); from PIL import Image
Image.fromarray(a).save('c0.png'); Image.fromarray(b).save('c1.png'); import pickle; pickle.dump(L,open('cloth.pkl','wb')); print(round(time.time()-t0),'초')
