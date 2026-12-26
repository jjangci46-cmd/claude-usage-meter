#!/bin/bash
# 사람 다시 짓기. manall.sh 할일...   (할일: base hands sim civ bake gear put. 차례대로 여럿을 적을 수 있다. 처음부터면 "base hands sim civ bake gear put")
# 미리 잡을 것: PY(블렌더 파이썬), MH_DATA(MakeHuman 자료), WD(작업 폴더), BASE(manfix5.py 까지 돌린 man.json), GUN(총_uv.blend, hands 에만)
A=$(cd "$(dirname "$0")" && pwd); set -e; cd "$WD"
for t in "$@"; do case $t in
  base) $PY $A/manbase.py $BASE base.pkl;;                       # 예전 몸에서 투구 껍데기, 머리, 복면을 꺼낸다
  hands) $PY $A/manhand.py $GUN hands.npz;;                      # 총을 쥔 두 손
  sim) LV=2 KB=.08 $PY $A/mansim.py $A/pose/pose_rifle.json cloth_new.npz 52;;   # 천 풀이 4~5분
  civ) CIV=1 MID=.2 LV=2 KB=.10 $PY $A/mansim.py $A/pose/pose_civ.json cloth_civ.npz 48;;   # 윤 박사의 사복: 팔을 늘어뜨리고 선 자세로 한 번 더
  bake) $PY $A/manbake.py ${SIM:-cloth_new.npz};;                # 옷과 옷 그림 1분
  gear) $PY $A/mangear.py;;                                      # 장비와 장비 그림(manwear 까지) 40초
  put) $PY $A/manbuild.py $BASE $A/../data;;                     # 끼워 넣고 가림을 재서 man.json 과 그림 네 장 30초
esac; done 2>&1 | grep -v "^Info\|^00:"
