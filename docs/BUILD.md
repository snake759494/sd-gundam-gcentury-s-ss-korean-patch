# 빌드 방법

글꼴 파일과 원본 디스크, 에뮬레이터 코어는 저장소에 없으므로 아래처럼 준비합니다. (Windows 기준)

## 준비
- Python 3.11 이상, Pillow, NumPy, PyAV
- `translation/` 폴더를 `kr`이라는 이름으로 복사
- `rom/` — 원본 bin 27개와 cue
- `work/fs/` — 디스크 안의 파일을 폴더 구조 그대로 꺼내 넣음 (`0.BIN`, `CG/`, `SYS/` 등)
- 빈 폴더 `work/krd`
- 갈무리 글꼴과 `SeoulHangangB.ttf`, `SeoulHangangEB.ttf` (경로는 `src/build.py`, `src/movie.py` 참고)
- (화면 검사용) `work/emu/core/yabause_libretro.dll`

## 순서
1. `python src/movie.py OP1`, `python src/movie.py ED1` — 오프닝·엔딩 자막
2. `python src/build.py work/krd/out.bin` → 결과 MD5가 README와 같아야 합니다.
3. `xdelta3 -e -0 -S none -f -s "SD Gundam - GCentury S (Japan) (Track 01).bin" work/krd/out.bin SD_Gundam_GCentury_S_SS_KO_v1.2.xdelta`

글꼴 판이나 Pillow·PyAV 판이 다르면 그림이 조금 달라져 MD5가 다를 수 있습니다.

## 검사 도구
`srv.py`·`c.py`(화면 없는 에뮬레이터 서버와 조작), `pk.py`(상태 파일의 메모리 고치기), `left.py`·`left2.py`(남은 일본어 찾기), `shdis.py`(SH-2 역어셈블)
