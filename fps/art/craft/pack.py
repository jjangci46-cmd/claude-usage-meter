# 작은 자료 여럿을 한 파일로 묶는다: pack.py 나갈곳.json a.json b.json ... (이름이 열쇠가 된다)
import json, sys, os
json.dump({os.path.basename(p)[:-5]: json.load(open(p)) for p in sys.argv[2:]}, open(sys.argv[1], 'w'), separators=(',', ':')); print(sys.argv[1], os.path.getsize(sys.argv[1]) // 1024, 'KB')
