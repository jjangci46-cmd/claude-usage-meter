#!/bin/bash
# 게임 자료를 모두 다시 만든다 (약 한 시간). 하나만 고쳤으면 그 줄만 돌리면 된다
# 필요한 것: bpy numpy scipy pillow embreex trimesh fast-simplification meshoptimizer fonttools brotli h5py, node, ffmpeg
# 밖에서 받아 둘 원본 (출처는 ../README.md)
#   VRM_DIR  VRoid 공식 샘플을 vrm.py 로 푼 a b c .glb     CMU      CMU 모션 캡처를 모은 h5
#   ADV      clips.mjs 로 뽑은 Quaternius 동작 JSON         BEAST    glb.mjs 로 푼 wolf.json stag.json
#   MH_DATA  npm ara3d-data 의 assets                       SYN,SF2  music/render.mjs 가 있는 폴더, GeneralUser GS   KIT  @fastmotion/sfx 의 sounds
set -e; cd "$(dirname "$0")"; O=../data; T=${TMPDIR:-/tmp}/ldg; mkdir -p $O/music $T; P=${PY:-python3}
$P textures.py $O/tiles.webp; $P clips.py $O/clips.json
$P people2.py $O; $P troops.py $O; $P cast.py $O props
$P giant.py $O/giant.json; $P giant.py $O/god.json god; $P dragon.py $O serion ashkad; $P airship.py $O; $P beasts3.py $O wolf stag horse; $P crow.py $O
export SKYD=$T; $P skydome.py $T/ch1.webp; mkdir -p $O/{ch0,ch1,ch2,ch3,ch4,ch5,camp,dawn}; cp $T/ch1.webp $O/ch1/sky.webp
for n in ch0 ch2 ch3 ch4 ch5 camp dawn; do $P skies.py $n $T/$n.webp; cp $T/$n.webp $O/$n/sky.webp; done
mkdir -p $O/ch9; NPY=$T/bell $P skies.py bell $T/bell.webp; cp $T/bell.webp $O/ch9/sky.webp; $P level9.py $O/ch9/level.json
SKY=$T/ch1.npy $P level1.py $O/ch1/level.json; for n in 0 2 3 4 5; do $P level$n.py $O/ch$n/level.json; done; for n in camp dawn; do $P level6.py $O/$n/level.json $n; done
$P music/compose.py $O/music; $P music/sfx.py $O
$P icons.py $O/swords.webp
$P finish.py   # 쓰는 글자만 남긴 글꼴, 파일 크기 표
