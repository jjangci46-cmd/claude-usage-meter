# 총 부품 규격

게임용 **겉모습**만 만든다. 작동하는 내부 구조, 제작 치수, 실제 제조사 이름·로고·각인은 넣지 않는다.
참고 사진을 보고 만든다. 기억으로 만들지 않는다. 둥근 곳은 둥글게, 모서리에는 모따기(`fin`, `bevel`)를 준다.

## 파일
- `guns/<id>.py` 하나가 총 하나(또는 부착물 묶음 하나). 본보기는 `guns/m4.py` 와 `art/m4.py`.
- 모양 도구는 `art/kit.py`: `prism`(옆모습을 두께로), `bar`(단면을 총열 방향으로), `lathe`(회전체), `box`, `loft`, `cut`, `join`, `bevel`, `weighted`, `picatinny`, `text`, `group`.
- 도구를 고치지 말고, 모자라면 자기 파일 안에 함수를 만든다. `kit.py`, `bake.py`, `pipe.py` 는 다른 사람도 쓴다.

## 좌표 (mm)
- x 앞, y 왼쪽, z 위. **총열 축이 z=0**, 점은 `(m, z)` 로 적고 m 은 기준점에서 **뒤로** 잰 거리(x = -m).
- m 의 기준은 기본 총열의 끝 근처. 총마다 자유지만 한 총 안에서는 하나로 통일한다.

## 모듈
`build()` 는 `{'body': {부분: 물체목록}, 'front/std': {'main': [...]}, ...}` 를 돌려준다. 움직이는 부분은 따로 이름을 주고, 돌아가는 축이 있으면 `(물체목록, (x, y, z))`.

- `body`: 받침부(리시버), 손잡이, 방아쇠울. 부분 이름: `main`, `bolt`(뒤로 밀리는 노리쇠·슬라이드·장전 손잡이가 붙은 것), `charge`(따로 있는 장전 손잡이), `trigger`, `selector`, `dust`(덮개), `catch`, `rounds`(탄 한 발, 끝이 x=0 이고 뒤로 놓인 것), `hammer`, `pump`(산탄총 앞손잡이), `cyl`
- `front/<이름>`: 총열과 총열 덮개, 가늠쇠. 짧은 것과 긴 것 등 2~3가지. 총구 끝은 **소염기를 뺀** 맨 총열(나사산 느낌의 얇은 끝 약 14mm)
- `stock/<이름>`: 개머리판 2~3가지 / `mag/<발수>`: 탄창 2~3가지 / `iron/std`: 떼어 낼 수 있는 가늠자(없으면 생략)
- `DEFAULT = dict(front='std', stock=..., mag=..., iron='std')`, `NAME = '한국어 이름'`

## 자리 SOCKETS = {이름: (m, y, z)}
- `optic`: 조준기를 얹는 레일 **윗면** 가운데. `optic0`, `optic1`: 앞뒤로 옮길 수 있는 양 끝. 레일이 없는 총은 레일을 하나 얹어 만든다(옆 받침이든 윗덮개든 실물 방식으로)
- `irons`: 가늠자로 볼 때 눈높이 선(가늠자 위치의 m, 0, z). `eject`: 탄피가 나가는 곳. `butt`: 개머리판 끝 가운데
- `grip`, `gripend`: 권총손잡이 윗부분과 끝의 **가운데**(손이 감싸는 축). `trigger`: 방아쇠 앞면 가운데. `maggrab`: 탄창을 손으로 잡을 자리 가운데
- `front/<이름>:muzzle` 총구 끝(소염기가 끼워지는 어깨), `:under` 아래 레일 겉면, `:right` `:left` 옆 레일 겉면, `:top` 앞쪽 윗레일 겉면, `:hold` 부착물이 없을 때 왼손이 받치는 바닥면 가운데
- 레일 규격은 `picatinny` 를 쓴다. 윗면 높이가 소켓 z 와 같아야 한다

## 부착물 `guns/attach.py` (ATTACH = True)
원점이 곧 끼우는 자리다. 조준기: 레일 윗면이 z=0, 앞뒤 가운데가 x=0. 총구 부착물: 어깨가 x=0 이고 앞(+x)으로 뻗는다(뒤로 14mm 는 총열을 덮는 소켓). 아래 부착물: 레일 겉면이 z=0 이고 아래로. 옆 부착물: 레일 겉면이 z=0 이고 **위로** 만들어 두면 게임이 눕혀 단다.

## 재질 이름
`anod` 검은 알루미늄, `phos` 인산염 강철, `blued` 짙푸른 강철, `steel`, `stainless`, `poly` 검은 플라스틱, `polytex` 오돌토돌한 플라스틱, `checker` 격자 새김 플라스틱(옆면), `tan` `tantex` 모래색, `od` 국방색, `wood` `wooddark`, `rubber`, `magal` 알루미늄 탄창, `optic` 조준기 몸통, `mirror` 전등 반사판, `glassy` 새까만 유리, `brass`, `copper`, `paint` 흰 글자, `redshell` `greenshell`, `redplug`, `olive`, `yellow`, `white`

## 양
총 하나 전체(모든 모듈 합)에 삼각형 6만~11만, 부착물 하나에 3천~1만2천. 손에 든 총은 화면을 가득 채우므로 실루엣과 모서리가 곱게 나와야 한다.

## 확인
```
. /tmp/claude-0/s/027124233555/scratchpad/env.sh; cd /home/user/claude-usage-meter/fps/art
$PY guns/pipe.py build <id>
N=8 $PY guns/pipe.py show <id> t side,left,q,ql,rear        # 한 장에 몇 초. 그림은 $S/guns/<id>_t_<각도>.png
N=8 $PY guns/pipe.py show <id> t z:450/0/0/400/-60/15       # 확대: m/y/z/거리/방위/높이 (방위 -90 이 오른쪽 옆, 0 이 앞)
N=8 $PY guns/pipe.py show <id> t q front=short stock=pdw    # 다른 조합
```
사진과 옆모습을 나란히 놓고 특징을 하나씩 대조한다. 다르면 고친다. 뒤집힌 면, 틈, 떠 있는 부품이 없는지 가까이서 본다.
