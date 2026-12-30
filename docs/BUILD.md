# 빌드 방법

글꼴 파일과 원본 ROM, 에뮬레이터 코어는 저장소에 없으므로 아래처럼 준비합니다. (Windows 기준)

## 준비
폴더 하나(예: `game/`)를 만들고 그 안의 `work/`를 아래처럼 채웁니다.
- Python 3.11 이상, Pillow, NumPy, Numba
- `work/tools/` — 저장소의 `tools/`
- `work/ko/` — 저장소의 `translation/` 안의 글 파일
- `work/data/orig.sfc` — 원본 `Jikkyou Powerful Pro Yakyuu 3 (Japan) (Rev 1).sfc`(README의 해시와 일치)
- `work/data/blocks.json` — 저장소의 `meta/blocks.json`
- `work/` — `meta/observations.zip`을 풉니다. (`out/`, `data/` 폴더가 생깁니다)
- `work/fonts/` — `Galmuri7.ttf`, `Galmuri9.ttf`, `Galmuri11.ttf`, `Galmuri11-Bold.ttf`, `Galmuri11-Condensed.ttf`, `Galmuri14.ttf`
- `game/` — 나눔스퀘어 네오 `NanumSquareNeo-dEb.ttf`, `NanumSquareNeo-eHv.ttf`
- (화면 검사용) `work/tools/libretro/snes9x_libretro.dll` — libretro용 snes9x 코어

## 순서
1. `cd work/tools`
2. `python kgfxt.py w b n` → `work/out/kor.sfc`
3. 차분 파일: `xdelta3 -e -0 -f -s 원본.sfc out/kor.sfc Jikkyou_Powerful_Pro_Yakyuu_3_SFC_KO_v1.0.xdelta`

그림을 ROM에 놓는 순서가 빌드할 때마다 조금 달라져서, 결과 ROM의 MD5는 배포본과 같지 않습니다.

## 파일
- `kgfxt.py` — 메뉴와 그림 글자의 번역, 빌드 시작점
- `kgfx.py` — 타일 배치 계산, `ue.py`·`cov.py`·`rtv.py`·`mkm.py` — 함께 보이는 문구와 타일 기록
- `ktext.py` — 석세스 대사, `kname.py` — 선수 이름, `kkey.py` — 한글 조합형 자판
- `kcall.py`, `kelg.py` — 스프라이트와 큰 글자
- `kcore.py`, `klz.py`, `lists.py`, `wid.py` — 원본 자료 읽기와 압축, 배치
- `dis65.py`, `asm65.py` — 65816 역어셈블러와 어셈블러
- `emu.py`, `lib.py`, `ses.py`, `gl.py`, `aud.py`, `jpc.py`, `bgl.py`, `res.py`, `telall.py` — 화면 없는 에뮬레이터 검사 도구
- `prot.py`, `u2.py`, `mco.py` — `observations.zip`의 기록을 모은 도구
