# 사각지대 (1인칭 총격전)

PC 키보드와 마우스로 하는 FPS. `index.html` 을 웹 서버로 열면 된다.

## 게임 (`js/`)
- 이야기(처음 화면): `tale` 진행기. 장마다의 각본(`ch1`~`ch9`, 묶음은 `chapters`)을 async 함수로 차례로 돌린다. 각본은 도구 `t` 로 기다리고(`wait`, `until`, `reach`, `dead`), 말하고(`say`), 목표를 주고(`goal`, `foes`), 카메라를 잡는다(`cine`, `cam`). 시간은 게임 시계로 흐르고, 쓰러지면 그 대목(`parts`)의 처음부터 다시 한다 / `script` 대사 표(한국어 자막과 영어 음성) / `sets` 특별 장면(공중 지원기 `Gunship`, 헬기 옆문 `DoorGun`, 박격포 `Mortar`, 드론 `Drone`, 저격 자리 `Perch`)과 탈것(`Truck`, `Heli`, `Rocket`) / `props` 상자, 문 폭약과 돌입, 파수꾼의 심장, 하늘에서 볼 때의 바깥 땅 / `craft` 탈것 모형 / `audio2` 대사, 음악, 이야기 효과음
- `game` 진행, 조작, 화면 / `way` 목표 이름표와 바닥 길 안내 / `course` 시간 재는 사격 코스 / `missions` 맵, 작전(소탕, 점령, 침투, 생존, 사격장), 적 배치 / `ops` 폭탄 해체, 동시 해체(되감아 지난 나와 짝을 함께 끈다), 표적 제거 / `score` 등급과 점수, 특별 규칙, 오늘의 작전, 총 숙련도 / `run` 연속 작전(다섯 판을 이어서 하고 사이마다 능력을 고른다) / `bench` 무기 작업대
- `armory` 총과 부품의 성질표 / `weapon` 부품을 자리에 끼워 총 한 자루를 만든다(조준기 유리, 배율 조준경 포함) / `arms` 총 다루는 동작 / `gun` `hands` `lit` 총과 손의 재질과 빛
- `world` 무대(구운 빛, 낮과 밤, 방마다 다른 반사, 하늘) / `solid` 총알 판정과 길 찾기 / `view` 화면(햇살, 야간투시경, 섬광)
- `man` 적의 몸과 내려다볼 때 보이는 내 다리 / `foes` 적의 판단과 병종(섬광탄 던지고 밀기, 연막 치고 건너기는 `trick`) / `record` 기록, 도전 과제, 작전 등급표 / `nades` 수류탄, 섬광탄, 연막탄 / `fx` 자국과 불꽃 / `noise` 연기와 먼지의 결 / `snd` 소리

## 만드는 과정 (`art/`, 블렌더 파이썬)
- 총: `guns/<이름>.py` → `guns/pipe.py build, uv, bake, export, pack` → `data/w/`. 규격은 `guns/SPEC.md`. 손 자세는 `poses.py` 가 첫 자세를 잡고 `grip90.py` 가 총 표면까지의 거리 판으로 손목과 마디의 각을 한꺼번에 풀어 실제로 감싸게 다듬는다. 총에 새긴 글씨와 닳은 정도는 그림이 아니라 `js/weapon.js` 의 `MARK`, `LOOK` 에 있다
- 맵: `stage.py`(폐창고), `yard.py`(산업단지) → `stagebake.py`(낮, 밤) → `stageexport.py` → `data/map/`. 하늘은 `sky.py`, 무늬는 `tiles.py`, 소품은 `props.py`
- 산업단지와 폐창고에 채워 넣은 것: `cards.py`(풀과 나무 모형을 옆에서 찍어 오려 낸 그림으로) → `yardsigns.py`(표지와 담 너머 건물의 겉 `ysign`, 풀·나무·철조망·철탑 `yfol`, 바닥 얼룩 `ydec`. 회사 이름은 모두 지어냈다) → `yardkit.py`(흄관, H빔, 트레일러, 고철 통, 문형 크레인, 전봇대, 기계, 담 너머 풍경을 짓는 도구)를 `yard.py` 의 `fill` 과 `stage.py` 의 `fill` 이 쓴다. 이 세 재질은 걷는 땅, 총알, 적의 눈에는 없는 것이다
- 사막 마을: `villageprops.py`(소품 모으기, 야자수와 모래주머니 만들기) → `village.py`(집을 둥근 모서리의 판으로 짓기) → `stagebake.py` → `stageexport.py 마을.blend … village geo|day|night`. 높이가 다른 땅(계단, 옥상)은 `stageexport.py` 의 `flood` 가 찾는다
- 지하철역: `metrosigns.py`(지어낸 안내판, 광고, 자판기 그림) → `metrotiles.py`(무늬) → `metroprops.py`(소품) → `metroplant.py`(화분) → `metro.py`(대합실, 승강장, 전동차, 선로, 뒷길) → `stagebake.py` → `stageexport.py 역.blend … metro geo|day|night`. `day` 는 전등 켜짐, `night` 는 정전. 하늘과 해가 없고, 칸마다 보이는 큰 구역만 그린다. 불꽃과 물방울은 `js/metro.js`
- 방의 세간, 문틀, 서 있는 차, 지붕 위 물건, 벽의 헌 자국(`fit/`): 블렌더로 맵 전체를 다시 굽지 않고 다 된 맵 자료(`data/map/맵.json`) 위에 얹는다. 작업폴더 하나에서 차례로 `atlas.py`(나무·천·쇠의 결과 서류·달력·화면을 그린 무늬판) → `models.py`(받은 모형을 줄여 한 판으로) → `wear.py`(금·물때·벗겨진 칠의 무늬판) → `holes.py 맵 작업폴더`(문과 창 구멍 찾기) → `build.py 맵 작업폴더`(놓기. 자리는 `put_맵.py`, 모양은 `kit.py`·`things.py`·`cars.py`. 임무와 이야기 자리를 막으면 알려 준다) → `bake.py 맵 작업폴더 표본수 day night`(점마다 받는 빛) → `decal.py 맵 작업폴더`(헌 자국을 면에 맞춰 잘라 붙이기) → `pack.py 맵 작업폴더`(`data/map/맵_fit.json` 으로 묶고 걷는 자리와 숨길 소품을 맵 자료에 적는다). `round.py 맵`은 깎인 관과 기둥의 법선을 이어 둥글게 보이게 한다. `plan.py`는 평면도를 그린다. 그리는 쪽은 `js/fit.js`
- 사람: `soldier`(몸과 기본 장비) + `outfit`(병종마다 다른 차림. `OUT` 이 부품 묶음) → `soldierexport`, 무늬와 얼굴 살결 `mankit`(MakeHuman CC0), 동작 `mocap`
- 사람의 옷과 장비(2차, 위의 것이 만든 `man.json` 에 덧입힌다): `manall.sh base hands sim civ bake gear put`. `mansim`(MakeHuman 몸의 면으로 옷본을 떠 앉았다 일어나 총을 드는 동안 천으로 흘러내리게 한다) → `manbake`/`mancloth`(주름을 법선과 그늘 그림으로 굽고 재봉선·주머니·지퍼를 새긴다. 다리통, 바짓단도 여기) → `mangear`/`manwear`(조끼, 탄창 주머니, 허리띠, 권총집, 무릎 보호대, 체스트 리그, 투구, 목도리, 군화, 장갑을 둥근 상자와 끈으로 짓고 `mansheet` 의 그림판에 높이로 무늬를 새긴다) → `manbuild`(부품을 갈아 끼우고 차림마다 가림을 재서 `data/man.json`, `data/man/*.webp`). 밑바탕 `BASE` 는 `soldierexport` 뒤 `manfix`~`manfix5` 까지 돌린 man.json(커밋 fcdc1d8 의 것). 옷 색은 `js/man.js` 의 `WEAR`, 그림 네 장의 뜻은 `sheets()` 위 주석에 있다 이야기 인물 둘(윤 박사, 등대지기)의 차림은 `manstory` 에 있고, 윤 박사의 옷은 `civ` 단계에서 팔을 늘어뜨린 자세로 따로 풀이한다.
- 1인칭 장갑: `glove90.py data폴더` 하나로 모형과 그림을 다 만든다(살은 `hand.py`, 소매 모형만 옛 `glove.py sleeve` → `glovebake.py` 의 것을 그대로 쓴다). `glove.json` 의 `ex` 는 꺾이는 마디에서 반만 도는 뼈다
- 소리: `voices.py 날소리 받는곳`(병사 목소리, Kokoro 와 pyworld 필요) → `sounds.py 받는곳 [이름]`(녹음 자리는 GUNSRC, FXSRC, MXSRC, VOX 환경 변수) → `data/snd.mp3`, `data/snd.json`
- 처음 화면의 장 그림: 게임 화면 아홉 장을 `chapters.py 1.png … 9.png` 로 한 줄(`data/chapters.jpg`)에 잇는다
- 이야기 대사: `KM=모형폴더 HEAR=검사도구폴더 lines.py 작업폴더 [이름]` → `js/script.js` 의 표를 읽어 바뀐 줄만 새로 만들고 `data/vo.mp3`, `data/vo.json`(`{이름: [시작, 길이, 초, 지문]}`)으로 잇는다. HEAR 는 없어도 된다. 음악(`mus`)과 이야기 효과음(`fx2`)의 표는 고리 곡이면 넷째 칸이 고리가 시작하는 초다. 내는 쪽은 `js/audio2.js`
- 탈것과 장비(`js/craft.js`): `craft/ck.py`(모양 도구. 꼭짓점마다 여섯 방향의 트임과 되튐을 구워 넣는다) 를 `craft/heli.py`(헬기) `heliskin.py`(겉판 그림) `minigun.py` `truck.py` `apc.py` `mortar.py` `small.py`(드론, 조종기, 손목 장치) `rocket.py` `wreck.py`(헬기 잔해) `heart.py`(되감기 심장) `case.py`(운반 상자, 문에 붙이는 틀) 가 쓴다. 심장은 고리 넷에서 꼭짓점마다 닿는 빛의 양도 함께 구워(`light` 의 `emit`) 고리 색이 바뀌면 몸통과 바닥이 같이 물든다. 글자는 `KFONT` 환경 변수의 글꼴로 만든 얇은 모형이다. `python heli.py ../../data/craft/heli.json` 처럼 부르고, 작은 것 다섯은 `pack.py` 로 `data/craft/small.json` 하나에 묶는다. 빛 광선 수는 환경 변수 R
- `range.html`, `bench.html`, `world.html` 은 개발용이라 게임에 넣지 않는다

## 쓴 자료
- three.js (MIT, `lib/three-LICENSE.txt`)
- Poly Haven 재질, 소품 모형, 하늘 사진 (CC0)
  - 산업단지와 폐창고에 더한 소품: exterior_aircon_unit, water_manhole_cover, garden_hose_wall_mounted_01, bench_vice_01, spray_paint_bottles, wall_clock, plastic_container, wooden_ladder, trashbag, security_light
  - 세간으로 더한 모형(한 판 `data/tile/fit2_*.webp` 에 모음): boombox, cassette_player, drawer_cabinet, SchoolDesk_01, multi_cleaner_5_litre, multi_cleaner_bottle, WetFloorSign_01, wooden_broom, medical_box, alarm_clock_01, pipe_wrench, crowbar_01, sledgehammer_01, Drill_01, garden_gloves_01, potted_plant_04, sofa_02, brass_pan_01, wooden_bowl_01/02, carved_wooden_plate, food_apple_01, food_pomegranate_01, food_lime_01, sweet_potato, Lantern_01, vintage_oil_lamp, brass_goblets, brass_diya_lantern, ceramic_vase_02/03/04, brass_vase_01/04, folding_wooden_stool, chinese_stool, treasure_chest, trowel_01, hatchet, painted_wooden_nightstand, wooden_bucket_02, dirty_football, electric_stove, vintage_cabinet_01, wooden_hammer_01
  - 세간과 헌 자국 무늬판(`fit_*`, `wear_*`)에 쓴 재질: plywood, brown_planks_03, rusty_metal_02, corrugated_iron, rough_linen, hessian_230, fabric_leather_02, fabric_pattern_05/07, white_plaster_02, grey_plaster_02, concrete_floor_worn_001, rough_concrete, metal_plate, red_brick_03 (서류, 달력, 간판, 화면, 깔개 무늬는 직접 그렸고 이름은 모두 지어냈다. 책상 위 물건, 사물함, 승용차, 승합차, 오토바이, 펌프, 물탱크 들은 직접 만들었다. 차의 겉모습은 Open Images 에 실린 사진(CC BY 2.0)을 보고 옆모습만 참고했고 사진은 쓰지 않았다)
  - 풀과 나무 그림의 원본: grass_medium_01/02, dandelion_01, nettle_plant, shrub_02, tree_small_02, island_tree_01/02
  - 사막 마을 무늬: dry_ground_rocks, sandstone_cracks, cracked_concrete_wall, patterned_clay_plaster, stone_pathway, rough_wood, weathered_planks, bamboo_wall, rough_linen, rustic_stone_wall, palm_tree_bark
  - 사막 마을 하늘: kloofendal_43d_clear_puresky
  - 사막 마을 소품: antique_ceramic_vase_01, brass_pot_01, brass_vase_03, ceramic_vase_01, jug_01, wicker_basket_01/02, wooden_bucket_01, wine_barrel_01, wooden_table_02, WoodenTable_01, wooden_stool_01, tea_set_01, planter_pot_clay, plastic_crate_01, painted_wooden_chair_01/table/stool/shelves/cabinet, Ottoman_01, wooden_display_shelves_01, GothicBed_01, wooden_ladder, watering_can_metal_01, dead_tree_trunk_02, dry_branches_medium_01, rock_07, stone_01, namaqualand_boulder_02, quiver_tree_02 (야자수 잎과 모래주머니 모형은 직접 만들었다)
  - 지하철역 무늬: long_white_tiles, terrazzo_tiles, granite_tile_03, square_tiles_03, concrete_layers_02, gravel_stones (스테인리스 무늬와 안내판, 광고, 노선도는 직접 만들었다. 역 이름은 모두 지어냈다)
  - 지하철역 소품: CashRegister_01, classic_laptop, desk_lamp_arm_01, metal_stool_01/02, plastic_monobloc_chair_01, portable_generator, security_camera_02, street_rat, tool_cart, trashbag, vintage_suitcase (변기, 소변기, 세면기, 의자, 개찰구, 안전문, 전동차, 자판기는 직접 만들었다)
- 안내판 글꼴: IBM Plex Sans KR (SIL OFL)
- MakeHuman 인체와 옷본, 여자 얼굴과 살결, 머리 모양 셋 (CC0)
- 동작 녹화: mocap.cs.cmu.edu (NSF EIA-0196217 지원으로 만든 자료)
- 총소리, 메아리, 먼 총소리: The Free Firearm Sound Library, Ben Jaszczak, Brian Nelson, Kevin Heras, Matthew Nanney (CC0, github.com/blkpanfa/sidekick-sounds 에서 받음)
- 발소리, 쇳소리, 새, 바람, 비: Kenney, OpenGameArt 작가들 (CC0, npm game-sound-effects 0.2.5), SFX Kit by Wyzowl (CC0, npm @fastmotion/sfx 0.7.0)
- 이야기 효과음(`data/fx2.mp3`): 위의 총 녹음과 CC0 녹음(OpenGameArt 의 헬기·차 사고·쇠·심장, Kenney 의 충격음, SFX Kit by Wyzowl 의 영화 충격음·기계음)을 뼈대로, 엔진·폭발의 저음·호각·경고음·울림은 계산으로 만들어 겹쳤다
- 병사 목소리: Kokoro-82M 음성 합성 (모형 Apache-2.0, kokoro-onnx MIT). 합성 목소리 둘씩을 섞어 만든 것으로 실제 사람의 목소리가 아니다. 가공은 WORLD(pyworld, MIT)
- 이야기 대사(`data/vo.mp3`): 같은 Kokoro-82M (`kokoro-v1.0.onnx`, Apache-2.0). 여덟 사람의 음색은 합성 목소리 둘씩을 섞은 것이고 실제 사람의 목소리가 아니다. 음높이 곡선, 세기, 쉼은 대사마다 직접 고쳤다. 말이 또렷한지는 Whisper small.en(MIT, sherpa-onnx 배포본)에게 받아 적게 해서 확인했다(검사에만 쓰고 배포물에는 없다)
- 이야기 음악(`data/mus.mp3`): 직접 지은 곡. 악기 소리는 GeneralUser GS 1.471 (S. Christian Collins, License v2.0: 상업 음악에 제한 없이 쓸 수 있음. 만든이는 안에 든 녹음 가운데 일부의 출처를 다 확인하지는 못했다고 밝혀 두었다)를 FluidSynth 로 울렸고, 북 일부는 SFX Kit by Wyzowl(CC0), 나머지 저음·톱니 현·북·잡음·울림은 계산이다. 음원 파일 자체는 담지 않았다
- 병사의 옷차림과 장비는 Open Images 에 실린 군인 사진(CC BY 2.0)에서 특징만 보고 모두 직접 만들었다. 사진은 쓰지 않았고 실제 부대, 나라, 회사의 표시는 없다
- 총의 외형은 위키미디어 공용과 미 육군 PEO Soldier 의 공개 사진을 보고 직접 만들었다. 쌍열 산탄총과 레버액션 소총은 스미스소니언 국립미국사박물관 사진(CC0, AF*33182, AF*43502), 대물 저격총·우지·불펍은 Open Images 에 실린 사진(CC BY 2.0: Isbi Armor, Laineema, Peter Stevens, Zachi Evenor)을 보고 만들었다. 사진 자체는 쓰지 않았다. 실제 제조사 표식은 없다. 겉모습만 있고 작동 구조는 없다.
- 1인칭 장갑과 권총 쥐는 법, 산탄총 윗면의 갈빗대와 탄 걸이는 Open Images 에 실린 사진(CC BY 2.0: Mesa Tactical, U.S. Army Europe Images, SevenSeventyFive)을 보고 직접 만들었다. 사진 자체는 쓰지 않았다. 총에 새긴 글씨는 구경과 지어낸 번호뿐이다
- 탈것과 장비의 외형: 수송 헬기, 회전 기관총, 무장 픽업, 장갑 수송차, 박격포, 드론은 Open Images 에 실린 사진(CC BY 2.0: The U.S. Army, Kārlis Dambrāns, Major Nelson, ResoluteSupportMedia, Public.Resource.Org, Program Executive Office Soldier, JGSDF, ilikewaffles11, morebyless, sv1ambo, TuRbO_J, David J, mbtrama 등이 올린 것)을 여러 각도로 보고 직접 만들었다. 사진 자체는 쓰지 않았다. 특정 기종의 이름, 부대 표식, 상표는 없고 무기는 겉모습만 있다. 손목 되감기 장치는 지어낸 물건이다.
- 되감기 심장(지어낸 물건)과 운반 상자의 외형: Open Images 에 실린 사진(CC BY 2.0: Patrick Finnegan 의 가속기 실험실, Samantha Cristoforetti 의 진공 용기, wyinoue 의 고압 솥, Western Area Power 의 변압기 애자, Jim Linwood, Don DeBold 의 기관실 계기와 밸브, Les Chatfield 의 밸브 손잡이, William Warby 의 압력계, Martin Dougiamas, Bradley Stemke, lungstruck 의 군용 궤짝 등)을 보고 직접 만들었다. 사진 자체는 쓰지 않았다. 경고판과 이름표의 글은 지어냈고 글꼴은 IBM Plex Sans KR (SIL OFL). 문에 붙이는 틀은 겉모양만 있다
