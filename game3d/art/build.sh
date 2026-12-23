#!/bin/bash
# 게임 자료를 모두 다시 만든다. 필요한 것: bpy numpy scipy pillow embreex trimesh fast-simplification meshoptimizer fonttools brotli
# MH_DATA: npm 패키지 ara3d-data 의 assets 폴더(MakeHuman, CC0) / ADV: clips.mjs 로 뽑은 동작 JSON(Quaternius, CC0)
set -e; cd "$(dirname "$0")"; O=../data; T=${TMPDIR:-/tmp}/ldg; mkdir -p $O $T; P=${PY:-python3}
$P textures.py $O/tiles.webp & $P clips.py $O/clips.json & $P giant.py $O/giant.json & $P skydome.py $T/sky.webp & wait
cp $T/sky.webp $O/sky.webp; for n in hero soldier rifle shield knight captain king props; do echo $n; done | xargs -P4 -I{} $P cast.py $O {}
SKY=$T/sky.webp.npy $P level.py $O/level.json; $P finish.py
