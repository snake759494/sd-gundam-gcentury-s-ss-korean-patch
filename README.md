# SD건담 G센추리 S (세가새턴) 비공식 한글패치

세가새턴 일본판 **SD건담 G센추리 S (SDガンダム GCENTURY S, 반다이 1998)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 번역, 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본과 일본어 원문은 포함하지 않습니다. 모든 문장은 직접 번역했습니다.

![타이틀](docs/images/01_title.png)

## 게임 소개
육각형 칸 지도에서 턴을 주고받으며 기지를 점령하고 모빌슈츠와 전함을 생산해 싸우는 SD건담 전략 게임입니다. 유닛끼리 부딪치면 직접 조작하는 액션 전투가 벌어집니다. 1년전쟁부터 Z·ZZ, 역습의 샤아, F91, V, G건담, W까지 여러 시대의 싸움을 다룹니다.

- **시나리오 모드** — 원작의 전투를 따라가는 39개 시나리오. 청군·적군 어느 쪽이 이겨도 저마다 후일담이 나옵니다
- **싱글 / 월드 모드** — 지도와 참가 세력을 골라 자유롭게 대전
- **센추리 모드** — 8개 스테이지를 이어서 돌파
- **액션 배틀** — 전투만 골라서 즐기는 대전
- **오리지널 편성** — 생산할 유닛 목록을 직접 편성

## 적용 방법
1. 아래 해시와 일치하는 **원본 `SD Gundam - GCentury S (Japan) (Track 01).bin`**을 준비합니다. 파일명이 달라도 내용이 같으면 됩니다.
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\SD Gundam - GCentury S (Japan) (Track 01).bin'`
2. xdeltaUI 같은 도구로 원본 Track 01에 `SD_Gundam_GCentury_S_SS_KO_v1.0.xdelta`를 적용합니다. (Patch = xdelta, Source File = 원본 Track 01, Output File = `SD Gundam - GCentury S (Korean) (Track 01).bin`)
   - 명령줄: `xdelta3 -d -s "SD Gundam - GCentury S (Japan) (Track 01).bin" SD_Gundam_GCentury_S_SS_KO_v1.0.xdelta "SD Gundam - GCentury S (Korean) (Track 01).bin"`
3. Track 02~27(음악 트랙)은 바뀌지 않으므로 원본 그대로 씁니다. 릴리즈의 `SD_Gundam_GCentury_S_SS_KO_v1.0.cue`를 같은 폴더에 두고 이 파일을 에뮬레이터에서 엽니다. (한글판 Track 01과 원본 Track 02~27을 가리키는 텍스트 파일입니다)

| 항목 | 값 |
| --- | --- |
| 제품번호 | T-13324G V1.001 (1997-12-11) |
| 원본 Track 01 크기 | 194,588,016 바이트 |
| 원본 Track 01 CRC32 | `f289c5b8` |
| 원본 Track 01 MD5 | `d71008c770156c5d2da7740919d99b0c` |
| 원본 Track 01 SHA-1 | `fecbf8ca5a41c6e3fb1717e6a8db8182cd15fbdf` |
| 원본 Track 01 SHA-256 | `b466d208defe8493873d1f5d26a51e17650e5e8199eaa241561deaa8a4cc0822` |
| xdelta 크기 | 4,448,163 바이트 |
| xdelta SHA-256 | `164275503c69eb5beaafffd45cfd9db3ecfc8652b979b799c2bb833d91363220` |
| 결과 Track 01 크기 | 194,588,016 바이트 |
| 결과 Track 01 MD5 | `1af830d762c2009b1b8bdc555f5bc3f0` |
| 결과 Track 01 SHA-256 | `c8efb1cfb1828237b09320b701dfd301d2cc1e94ff39d08c532d9825d866bc94` |

## 주의
- 원본에서 만든 **상태저장(세이브 스테이트)**은 쓰지 말고 한글판에서 새로 시작하세요.
- 원본에서 직접 지은 유닛 이름이 든 게임 세이브는 이름이 깨져 보일 수 있습니다.
- 새턴 실기와 광학드라이브 에뮬레이터(ODE)에서는 동작을 확인하지 않았습니다.

## 한글화 내용
- 시나리오 39개의 이름·스테이지 제목·도입 글과 **청군·적군 승리 후일담 전부**
- 전투 직전 파일럿 대사
- 유닛·무기·파일럿·지형·기지 이름
- 지도 메뉴와 명령, 안내창, 생산·격납고 화면, 유닛표·점령표·유닛 상세 정보, 저장·불러오기
- **한글 이름 입력**: 유닛표의 「이름」에서 한글 5쪽을 L/R 버튼으로 넘기며 고릅니다
- 오프닝 동영상의 기체 이름에 **한글 자막**
- 타이틀: 원본 로고를 가리지 않게 아래에 작은 한글 자막 「SD건담 G센추리 S」를 넣음
- 글꼴: **갈무리7·11·14**(늘리거나 줄이지 않은 원래 크기), 스테이지 제목과 동영상 자막은 서울한강체

## 그대로 둔 것
- 타이틀 로고, 음성·음악·효과음
- `Mode Select`, `Turn End`, `VICTORY`, `STAGE CLEAR`, `PRESS START BUTTON`, 능력치 약어(`Eng`, `Pro`, `NT` 등)처럼 원래 영어인 글자
- 원래 영문인 스태프롤과 글자가 `THE END`뿐인 엔딩 동영상

## 검증 범위
yabause 코어를 화면 없이 구동해 확인했습니다. 자동 조작 도구를 함께 썼습니다.
- 시나리오 39개를 **모두 게임 안에서 열어** 제목·도입 글·첫 턴을 여러 차례 확인했고, 청군·적군 승리 화면 78개도 모두 띄워 보았습니다. 승리 화면은 메모리 값을 **고쳐서** 바로 이기게 한 것이며, 끝까지 직접 싸워 이긴 것은 아닙니다.
- 센추리 모드도 같은 방법으로 8스테이지까지 이어서 깨고 스태프롤, 엔딩 동영상, 타이틀 복귀까지 확인했습니다.
- 실제 턴 진행은 센추리 모드 1스테이지에서 여러 턴 동안 확인했습니다(점령·수용·생산·전투·대사).
- 조건을 맞추기 어려운 안내창(콜로니 낙하, 핵로켓, 강하, 발사 등)은 문구를 강제로 띄워 확인했습니다.
- 전투 대사는 일부만 실제 화면에서 보았고, 나머지는 글자 수와 줄 수를 도구로 점검했습니다.

**실기 동작은 확인하지 않았습니다.** 문제를 발견하면 Issues에 알려 주세요. 스크린샷을 함께 올려 주시면 빨리 고칠 수 있습니다.

## 스크린샷
| | |
| --- | --- |
| ![모드 선택](docs/images/02_mode.png)<br>모드 선택 | ![오프닝 동영상 자막](docs/images/03_opening.png)<br>오프닝 동영상 자막 |
| ![시나리오 선택](docs/images/04_scenario.png)<br>시나리오 선택 | ![스테이지 제목](docs/images/05_stage.png)<br>스테이지 제목 |
| ![시나리오 도입 글](docs/images/06_intro.png)<br>시나리오 도입 글 | ![지도와 메뉴](docs/images/07_map.png)<br>지도와 메뉴 |
| ![유닛 생산 (성능)](docs/images/08_produce.png)<br>유닛 생산 (성능) | ![유닛 생산 (무기)](docs/images/09_weapon.png)<br>유닛 생산 (무기) |
| ![전투 직전 대사](docs/images/10_talk.png)<br>전투 직전 대사 | ![액션 전투](docs/images/11_battle.png)<br>액션 전투 |
| ![유닛 상세 정보](docs/images/12_unit.png)<br>유닛 상세 정보 | ![유닛표](docs/images/13_table.png)<br>유닛표 |
| ![한글 이름 입력](docs/images/14_name.png)<br>한글 이름 입력 | ![승리 화면과 후일담](docs/images/15_victory.png)<br>승리 화면과 후일담 |

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — 디스크 구조와 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 직접 빌드하는 방법
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
