# 사각지대 (1인칭 총격전)

PC 키보드와 마우스로 하는 짧은 FPS. `index.html` 을 웹 서버로 열면 된다.

- `js/` 게임: `game` 진행과 조작, `arms` 총 다루는 동작, `gun` `hands` 총과 손의 재질, `world` 창고, `man` 적의 몸, `foes` 적의 판단, `fx` 자국과 불꽃, `snd` 소리, `view` 화면
- `art/` 만드는 과정(블렌더 파이썬): `m4` 소총 → `bake` → `export` → `pack`, `glove` → `glovebake`, `stage` → `stagebake` → `stageexport`, `soldier` → `soldierexport`, `sounds`
- `bench.html`, `world.html` 재질과 무대 시험용

## 쓴 자료
- three.js (MIT, `lib/three-LICENSE.txt`)
- Poly Haven 재질, 소품 모형, 환경 사진 (CC0)
- MakeHuman 인체와 옷본 (CC0)
- 동작 녹화: mocap.cs.cmu.edu (NSF EIA-0196217 지원으로 만든 자료)
- 총의 외형은 미 육군 PEO Soldier 공개 사진을 보고 직접 만들었다. 실제 제조사 표식은 없다. 겉모습만 있고 작동 구조는 없다.
