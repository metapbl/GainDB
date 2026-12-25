# REFERENCE — Gain dB (GaindB)
<!-- 필요할 때 검색해 읽는다. 참조는 R§n, 코드 위치는 파일 > 함수. -->

## R§1 아키텍처
- 흐름: 분석 = ffmpeg 디코딩(PCM, 스트리밍) → ReplayGain 히스토그램 → dB → 스텝. 적용 = 프레임 global_gain ±N(디코딩 불필요) → 태그 갱신.
- 두 경로를 혼동하지 않는다: 디코딩은 분석에만 필요하다.
- `gaindb/frame.py` — 프레임 헤더·사이드 정보 파싱, global_gain 위치 (원본 개작)
- `gaindb/writer.py` — global_gain ±N 무손실 적용 + CRC 재계산, `scan_gain`·`apply_gain` (원본 개작)
- `gaindb/decode.py` — ffmpeg/ffprobe subprocess, `decode_pcm`·`decode_pcm_streaming`, `DecodeError`·`DecodeCancelled`
- `gaindb/analysis.py` — ReplayGain(equal-loudness + RMS + 95퍼센타일), Track/Album, `db_to_steps` (Robinson/Sawyer 고지)
- `gaindb/id3.py`·`gaindb/tag.py` — ID3v2(RVA2+TXXX)·APEv2 태그 읽기/쓰기/제거, undo (원본 개작)
- `gaindb/api.py` — `analyze_file`(비파괴), `recompute_target`. CLI·GUI·AVD 공유 진입점
- `gaindb/apply_gain.py` — 게인 적용(수동/auto/album)
- `gaindb_cli.py` — mp3gain 옵션 체계, recalc 비트마스크로 디코딩 스킵 (원본 개작)
- `gui/main_window.py` — 메인 창 배선 · `gui/workers.py` — QThread 워커(TagScan/Analyze/Apply) · `gui/model.py` — FileTableModel
- `gui/dialogs/help_window.py` — 도움말 창(F1). 굵은 메뉴 이름은 화면 번역과 같아야 함(`tests/test_gui_help.py`)
- `gui/i18n.py`·`gui/translations/` — en(원문)+ko(.qm), lupdate → .ts → lrelease
- `GainDB.spec`·`build_release.ps1` — PyInstaller onedir, 라이선스 복사·검증 · `licenses/qt/` — Qt LGPL/GPL 전문 고정본

## R§2 외부 사양·제약
- mp3gain 원본: https://github.com/Sound-Linux-More/mp3gain (원조 https://sourceforge.net/projects/mp3gain/). C·VB 소스와 exe는 `_local/mp3gain/`. exe는 MSYS2 UCRT64 DLL 필요(이 PC엔 없음). 원본 GUI는 VB로 CLI를 호출하는 프런트엔드 — 화면·동작만 참고.
- ReplayGain 사양(David Robinson, replaygain.org): 44.1k·48k 계수만 수치 공개, 그 외 샘플레이트는 공개 표준값 전사 (D004). 목표 89dB.
- 무손실 원리: 디코더가 샘플에 2^(gain/4)을 곱하므로 1스텝 ≈ 1.5dB. Track Gain 제수는 정밀값 5·log10(2) (D008).
- 태그 필드: REPLAYGAIN_TRACK_GAIN/_PEAK, REPLAYGAIN_ALBUM_GAIN/_PEAK, (ID3) RVA2·replaygain_reference_loudness, MP3GAIN_MINMAX, MP3GAIN_ALBUM_MINMAX, MP3GAIN_UNDO. 적용 시 undo 누적, gain에서 dB 차감, peak에 2^(N/4) 곱, minmax에 N 가감.
- ffmpeg/ffprobe: 외부 프로세스, 동봉 안 함. Windows는 `creationflags=CREATE_NO_WINDOW` (T10). 찾는 위치는 PRD F6.
- PySide6(LGPLv3)·numpy(BSD-3). scipy는 1.5부터 개발 의존성만(D119). exe는 onedir 필수(Qt DLL 교체 가능성 = LGPLv3) (D020).
- 원본 저작권 헤더가 있는 파일: frame·id3·tag·writer·analysis·gaindb_cli. 라이선스 상세는 `_local/LICENSE_REVIEW.md`(로컬 전용).
- 새 소스 파일을 추가하면 저작권 감사(원본 유래 식별 → 중립화 → 테스트 통과 → 커밋)를 거치고 `_local/LICENSE_REVIEW.md`에 기록한다. 기존 트리(코어·CLI·GUI·tests)는 감사 완료.
- AVD가 `gaindb/` 코어를 소비할 때는 LGPL 의무(고지·해당 모듈 소스 제공·교체 가능성)도 함께 진다. 소비 방식(vendoring·pip)을 정할 때 다시 검토한다 (D012).

## R§3 설계 근거
<!-- 내용은 docs/discovery/DECISIONS.md에 있다. 여기는 색인만. -->
- D001 — MP3 전용
- D002 — mp3gain 결과 일치, 축소는 합의 후
- D004 — 저샘플레이트 계수는 공개 표준값
- D005 — 허용오차 0.1dB
- D006 — 전체 LGPL-2.1-or-later, 서술 금지어
- D007 — GUI는 코어 직접 import
- D008 — 표시=적용 일치 (db_to_steps 공용)
- D009 — 취소는 청크 경계 + ffmpeg kill, write 전에만
- D010 — 스트리밍 분석
- D011 — CLI 영문, GUI만 다국어
- D012 — GaindB 정본, AVD는 코어 소비
- D019 — 검증: 합성 fixture, tempfile, audio_body_sha256
- D020 — PyInstaller onedir
- D022 — 255 클램프 경고 안 함
- D027 — "읽고 리팩토링한 개작" 서술
- D028 — ffmpeg는 PATH + 알려진 설치 위치
- D029·D038 — 성공 기준과 CI mp3gain 대조
- D039 — CI 3개 OS
- D044·D045 — v0.6.0, Windows zip만

## R§4 함정 대장
<!-- 근거 칸의 "legacy 9"는 삭제한 이관 전 문서 §9: git show 7957ae1:docs/legacy/CLAUDE.md -->
| ID | 증상 | 원인 | 대처 | 근거 |
|---|---|---|---|---|
| T1 | mono 곡 라우드니스가 정확히 3dB 낮음 | ffmpeg `-ac 2` 업믹스가 채널당 1/√2 감쇠 | ffprobe로 채널 수 조회, mono는 `-ac 1` 디코딩 후 코드에서 복제 | legacy 9 |
| T2 | 적용 후 Track Gain이 0으로 수렴 안 함 / 거짓 clip | 표시 수식 오류: Volume=89−raw, 적용 후 raw는 −steps×DB_PER_STEP, peak도 ×2^(steps/4) | 세 식 모두 지킴. `recompute_target`은 peak를 건드리지 않음 | legacy 9, test_gui_pure |
| T3 | fixture 오염(재발) | 검증 명령에 원본 경로 직접 사용 | tempfile 사본만, `FixtureGuard` | legacy 9 |
| T4 | undo 후 파일 해시가 다름 | `MP3GAIN_UNDO 0,0` APE 태그가 남음 | 전체 해시 대신 audio_body_sha256 | legacy 9 |
| T5 | 앨범 워커 전멸, "ambiguous" 예외 | numpy 배열을 `or`/`if`에 사용 | `x if x is not None else []`, `len(x)` | legacy 9 |
| T6 | 초장시간 곡에서 시스템 얼어붙음 | 곡 전체 PCM 적재 | 스트리밍 분석, 청크 경계 취소 | D010 |
| T7 | Track Gain 이중 디코딩 | 이미 계산한 값을 버림 | seed 값 주입 시 decode 생략, seed peak None이면 폴백 | legacy 9 |
| T8 | 적용 중 취소가 안 먹음 | scan/apply 순수 파이썬 순회에 확인 지점 없음 | `_CALLBACK_INTERVAL`(4096)마다 should_cancel, write 전에만 | D009 |
| T9 | round-trip 복원 실패 | 0/255 클램프는 비가역 | 음수 스텝 먼저(−3→+3). 클램프는 값 단위 테스트로 | test_clamp_reversibility |
| T10 | exe에서 곡마다 콘솔 창 깜빡임 | `--windowed` exe는 자식에게 새 콘솔 할당 | subprocess에 CREATE_NO_WINDOW (94bed9f) | legacy 9 |
| T11 | PyInstaller 빌드 실패 | 아이콘 .png는 Pillow 필요 | `gui/assets/GainDB.ico` 사용 | legacy 9 |
| T12 | global_gain 값이 엉뚱함 | 사이드 정보 비트 오프셋이 MPEG 버전·채널 모드별로 다름 | frame.py 파서 기준, 샘플레이트 테스트로 고정 | legacy 9 |
| T13 | Linux·macOS에서 클리핑 질문에 파이프로 준 `y`가 무시됨 (Windows는 정상) | ffmpeg/ffprobe가 부모 stdin을 물려받아 키 입력용으로 먼저 읽음 | 자식 프로세스는 `stdin=subprocess.DEVNULL` (dd4c421) | test_clip_integration (CI Ubuntu) |
| T14 | 전체 테스트가 위젯 테스트에서 0xC0000409로 죽음 (단독 실행은 통과) | discover가 모든 모듈을 먼저 import하는데, test_gui_pure가 그때 `QCoreApplication`을 만들어 위젯 생성 불가 | 테스트의 Qt 앱은 offscreen `QApplication`으로 통일 | test_gui_pure, test_ffmpeg_locate |
| T15 | 편집한 Windows 경로에 `\f`·`\b` 제어 문자가 들어감 | Bash heredoc으로 넘긴 Python 문자열에서 `\\`가 `\`로 바뀜 | 백슬래시가 든 편집은 Edit 도구로. 편집 뒤 제어 문자 검사 | 작업 3 (2026-10-25) |
| T16 | exe 용량(≈215MB)을 `.spec` excludes로 줄이면 앱이 깨지거나 효과 없음 | scipy.signal이 fft·spatial 등에 의존, Qt 모듈은 훅이 DLL을 그대로 가져옴 | 근본 절감은 scipy `lfilter`를 numpy로 대체하는 것뿐 → 1.5에서 함(numpy 블록 IIR, D118~D121). 1.4.1 dist 225MB 중 scipy 48MB·scipy.libs 20MB | legacy 10.1 |
| T17 | `build_release.ps1`이 실패했는데 출력 끝부분만 보고 놓칠 뻔함 | 실행 중인 GainDB.exe가 `dist`를 잠금 / .venv 밖에서 실행해 PyInstaller 없음 | 빌드 전 `Get-Process GainDB` 없음 확인, `.venv\Scripts\Activate.ps1` 먼저, 성공은 출력 전체에서 `BUILD OK`로 판정 | v1.0.0 (2026-11-09~10), v1.1.1 재발 (2026-11-11, CLAUDE.md 명령에 반영) |
| T18 | 원본 mp3gain.exe를 돌렸는데 파일이 그대로라 "원본도 같다"고 잘못 판단 | 이 PC에 C 런타임 DLL이 없어 exe가 시작조차 못 함(0xC0000135, Git Bash는 dll 오류). 출력·종료 코드를 버려서 못 봄 | 원본 대조는 CI의 mp3gain(test_mp3gain_parity)으로. 로컬에서 exe를 쓰면 종료 코드와 파일 해시 변화를 먼저 확인 | v1.1 작업 1 (2026-11-10) |
| T19 | 계획 자기 검토에 "F9 인수 기준은 작업 2~8의 테스트"라고 적었지만 기준 1·3·6·7은 테스트가 없었고, 인수 때 명세 검토에서야 드러남 | 인수 기준과 테스트를 이름으로 짝짓지 않고 "덮었다"고만 적음 | 계획에 기준마다 테스트 이름(`파일::테스트`)을 적고, 인수 때 그 이름이 실제로 있는지 확인. 언어 저장 테스트는 `gui.main_window`와 `gui.i18n` 양쪽 QSettings 이름을 GaindBTest로 바꿔야 사용자 설정을 덮지 않음 | v1.2 작업 11 (2026-11-21) |
| T20 | 앱 글꼴(`_apply_platform_font`)과 클래스별 글꼴을 지정해도 표 경로의 `\`가 계속 `₩`로 렌더됨 | Windows가 창을 띄울 때와 테마를 바꿀 때마다 표·머리글 위젯에 시스템 글꼴(한국어 Windows는 맑은 고딕)을 따로 준다. offscreen은 글꼴이 없어 글자가 네모로 나와 확인도 안 됨 | 글꼴은 위젯(`table`, `horizontalHeader()`)에 직접, 테마를 바꿀 때마다 다시 지정. 화면 확인은 실제 플랫폼 렌더 + 확대 이미지로 | README 스크린샷 작업 1 (2026-11-23, D099) |
| T21 | 셸 heredoc의 Python으로 파일을 고쳤더니 `Album\01`이 제어 문자(0x01)로 바뀌어 계획 파일·docstring이 두 번 깨짐 재발 2026-11-24: heredoc Python·`sed` 치환에 넣은 `"\n"`이 실제 줄바꿈이 되어 코드·테스트가 세 번 깨짐 | 일반 문자열 리터럴 안의 `\0`·`\M` 등이 이스케이프로 해석됨(SyntaxWarning을 흘려 봄) | 백슬래시가 든 텍스트는 Edit 도구나 raw 문자열(`r"..."`)로 쓰고, 쓴 뒤 `repr`로 확인. SyntaxWarning이 나오면 멈추고 결과를 본다 코드 속 `\n`·`\` 가 든 수정은 처음부터 Edit 도구로 한다. 재발 2026-12-02: heredoc Python 안의 Windows 경로 `\U`가 유니코드 이스케이프로 읽혀 SyntaxError → 스크립트가 실행되지 않은 채 다음 `git commit`이 돌아 기록 일부만 커밋됨. 여러 줄 Python은 파일로 써서 실행하고, 성공을 확인한 뒤에 커밋한다(`&&`로 잇기) | README 스크린샷 작업 1·인수 (2026-11-23) |
| T22 | CLI `-x`가 출력 값은 mp3gain과 같았지만 태그는 달랐음(Track 진폭·min/max 누락, Album gain 0 기록). 1.2까지 대조 테스트가 없어 못 봄 | 원본 대조가 `-x` 출력만 보고 뒤이은 태그 표(`-s c -o`)는 보지 않음 | 옵션을 대조할 때 출력과 함께 그 뒤 태그 표까지 비교한다(`test_max_amp_and_constant_gain_match`). 표의 NA 칸도 비교 (D108) | CI run 45187522187 |
| T23 | 1.3.0의 Max No-clip을 두 번 적용하면 클리핑 (게시 뒤 명세 검토가 찾음) | 새 기능이 결과 dict의 `peak`를 읽었는데, 게인 변경 뒤 표시값을 옮기는 `shift_after_apply`는 원래 쓰던 `curr_max_amp`만 옮기고 `peak`는 그대로 둠. 테스트는 매번 파일을 다시 분석해 옛 값을 쓰는 경로를 못 봄 | 결과 dict의 필드를 새로 읽을 때는 그 값을 바꾸는 함수(`shift_after_apply`·`recompute_target`)가 그 필드도 갱신하는지 확인하고, "적용 → 표시값으로 다시 적용" 테스트를 둔다 (D109) | 1.3.0 명세 검토 |
| T24 | 창을 기본 폭-100으로 줄이는 GUI 테스트가 Windows에선 통과, Linux·macOS CI에선 세 번 실패(800 != 754) | Windows 오프스크린은 글꼴이 상자라 언어마다 머리글 폭이 같지만, Linux·macOS 오프스크린은 실제 글꼴이라 러시아어 머리글이 더 넓어 컬럼이 넓어짐 → 창이 화면 폭(오프스크린 800px)까지 넓어짐. 테스트가 '넓어질 컬럼 없음'을 가정함 | 글꼴 폭에 기대는 GUI 테스트는 전제를 직접 만든다(예: 컬럼을 미리 넓혀 둠). 창 크기는 `show()`·`processEvents()` 뒤 실제 `width()`로 비교한다. Windows 로컬 통과만으로 끝내지 않는다 | 1.4.1 CI run 45513928813 |
| T25 | 1.5 속도 기준을 가장 긴 fixture(2.5초)로 재니 +2~4%로 통과, 240초 곡에선 +19~37% | 짧은 곡은 ffmpeg 시작 등 고정비가 대부분이라 필터 차이가 묻힘. 따로 실행한 측정은 실행마다 ±15% 흔들림 | 성능 비교는 실제 길이 곡으로, 같은 프로세스에서 옛·새 코드를 번갈아 여러 번 돌린 중앙값으로 | Q078 |
| T26 | scipy 대조 테스트가 빈 입력(n=0)에서만 실패(zf 4.9e+233 등) | scipy `lfilter`는 빈 입력에 zi를 주면 초기화 안 된 zf를 돌려줌 | 빈 입력은 scipy를 기준으로 쓰지 않고 "출력 0개·상태 그대로"를 직접 확인 | 1.5 작업 1 |
| T27 | Arche 2.x 테마로 바꾼 뒤 GUI 테스트 87건 실패(`KeyError: 'line2'`), 이어서 테마 메뉴 테스트가 `'light' != 'dark'` | Arche는 OS 팔레트에서 색을 읽어 `apply_theme` 전에는 색이 없다(1.x는 다크 기본값을 돌려줌). offscreen 플랫폼은 `setColorScheme(Dark)`에도 팔레트가 밝아 `current()`가 늘 light | GUI 테스트는 `tests._support.gui_app()`으로 창 전에 테마를 적용한다. offscreen 테스트에서 `current()`·색 값의 다크/라이트를 단언하지 않고, 메뉴가 넘긴 mode처럼 앱 동작을 확인한다 | 1.6 작업 1 |
| T28 | 1.6.1 첫 빌드에 1.6.0에 없던 `api-ms-win-*`·`ucrtbase` DLL 40개가 섞임(`BUILD OK`는 나옴) | PyInstaller가 PATH에 있는 다른 프로그램(Ultimate Vocal Remover 6) 폴더에서 DLL을 가져옴 | 빌드 프로세스의 PATH에서 그 폴더를 빼고 빌드한다. 게시 전에 zip 파일 목록을 이전 Release zip과 비교한다 | v1.6.1 (2026-12-22), 재발 v1.7.2 (2026-12-24, 게시 전에 찾음) |
| T29 | 릴리스 빌드가 `dist/GainDB`에 있던 사용자 로그(analysis·change·error.log)를 지움 | `build_release.ps1`이 `dist`를 통째로 지우는데, exe는 로그를 자기 폴더에 씀 | 빌드 전 `dist/GainDB/*.log`가 있으면 먼저 다른 곳에 복사한다 | v1.6.1 (2026-12-22) |
| T30 | 도움말 창의 단축키 주제에 세로 스크롤이 생김(사용자 지적) | 최대화 옵션을 켜면 단축키가 3줄 늘어나는데 창 높이가 고정이었고, 옵션을 끈 상태로만 확인함 | 화면은 옵션을 모두 켠 상태로 확인한다. 창 높이는 가장 긴 주제에 맞춘다(`HelpWindow._fit_height`, D135) | v1.7.0 (2026-12-22) |
| T31 | CI의 macOS 작업이 테스트 없이 실패·취소로 끝남(두 번) | GitHub가 macOS 실행기를 배정하지 못함(`The job was not acquired by Runner of type hosted`). 테스트 실패가 아님 | `gh run view <id>`의 ANNOTATIONS를 먼저 보고, 이 문구면 `gh run rerun <id> --failed`로 그 작업만 다시 실행한다. 2026-12-24에 다섯 번 연속 취소돼 CI를 `macos-15-intel`로 바꿈(D150). Homebrew에 Intel용 ffmpeg 패키지가 없어 `brew install ffmpeg`는 쓰지 않는다 | CI run 51069381778, 51193171293 |
| T32 | macOS에서 도움말 단축키를 Cmd+?로 바꿨더니 눌러도 아무 일이 없음(사용자 확인). offscreen 테스트는 통과 | Shift+Cmd+/는 시스템 단축키 "도움말 메뉴 보기"라 앱보다 먼저 처리되고, Qt는 Help 메뉴를 `NSApp.helpMenu`로 알리지 않음 | 앱 단축키로 받지 말고 메뉴를 시스템에 알린다(`register_macos_help_menu`, D137). 시스템 단축키와 겹치는 키는 실제 macOS에서 눌러 확인한다 | macOS 13, 2026-12-23 |
| T33 | GitHub macos-26-intel 실행기에서 GainDB 창이 8~10분 뒤에 뜸. 종료 요청에도 답하지 않아 멈춘 것처럼 보임 | 앱의 첫 창에서 Qt가 macOS 아이콘 서비스(IconServices)를 부르는데 답이 늦음. GainDB 설치 전의 작은 프로그램도 45초 걸린 적이 있어 실행기 문제로 봄(다른 실행기는 0초). 사용자의 macOS 26 가상 머신에서는 창이 뜸(걸린 시간은 모름) | 창이 뜰 때까지 기다리고, 늦으면 `sample`로 멈춘 위치를 남긴다(`macos-build.yml`). 실행기 결과만으로 앱 고장이라고 판단하지 않는다 | run 51462316005·51467498230·51469134304, 2026-12-24 · run 51692037351(600초 안에 안 뜸, 작은 프로그램도 60초 무응답), 2026-12-25 |
| T34 | macOS 빌드 시험의 ffmpeg 다운로드가 HTTP 429로 막힘 | evermeet.cx가 같은 주소의 반복 다운로드를 제한함 | 시험은 받은 zip을 GitHub 캐시에 두고 다시 쓴다. 스크립트는 `--retry`로 기다린다. 캐시는 압축 방식(gzip·zstd)도 같아야 찾으므로 캐시 단계의 PATH를 `/usr/bin:/bin:/usr/sbin:/sbin`으로 맞춘다 | run 51392224417·51458308001, 2026-12-24, CI run 51621108645 |
| T35 | Album Gain을 두 번 누르거나 Track Gain 뒤에 누르면 게인이 두 번 적용됨 | 앨범 씨앗(`_album_raws`)을 목록이 바뀔 때만 비우고 게인 적용 뒤에는 비우지 않음. 테스트는 워커만 봐서 놓침 | 파일의 음량을 바꾸는 모든 완료 슬롯에서 씨앗을 비운다. 창에서 버튼을 두 번 누르는 테스트를 둔다 | `StaleValueTest`, 2026-12-24 |
| T36 | 손상된 MP3를 분석하면 영원히 멈추고 취소도 안 됨 | ffmpeg stderr를 파이프로 받고 끝난 뒤에만 읽음. Windows 파이프는 몇 KB면 가득 차 서로 기다림 | stderr는 임시 파일로 받는다 | `test_many_decoder_errors_do_not_hang`, 2026-12-24 |
| T37 | Windows에서 `os.replace`로 파일을 바꾸면 만든 날짜가 새로 바뀜 | 새 파일이 옛 파일의 자리를 차지함 | `ReplaceFileW`를 쓴다(D146) | `test_creation_time_kept_on_windows`, 2026-12-24 |
| T38 | 목표를 바꿔 Track Gain을 두 번 하면 태그 MP3GAIN_MINMAX가 틀림 | `shift_after_apply`가 옛 min/max를 그대로 넘겨 다음 적용의 씨앗이 됨 (T23·T35와 같은 종류) | 적용 뒤 min/max를 비우고 다음 적용 때 `scan_gain`으로 읽는다 | `test_minmax_tag_right_after_second_track_gain`, 2026-12-24 |
| T39 | 1.7.2에서 오디오 앞에 쓰레기 데이터(둘째 ID3v2 태그의 그림 등)가 있으면 게인이 거의 적용되지 않는데 성공으로 나옴 | 첫 프레임과 형식이 다른 헤더를 버리는 규칙(T35와 같은 때 넣음)이 가짜 첫 헤더를 기준으로 삼음. 테스트는 쓰레기가 뒤나 가운데 있는 경우만 봄 | 첫 프레임은 다음 헤더까지 확인한다(D148). 프레임 찾기를 바꾸면 쓰레기가 앞·가운데·뒤에 있는 경우를 모두 시험한다 | `test_junk_before_the_first_frame`, 2026-12-24 |

## R§5 환경·도구
- 개발 PC: Windows 11, PowerShell 7, Python 3.15 (`py` launcher; `python`은 스토어 별칭). `.venv`는 재생성 필요(D046).
- ffmpeg 9.0.1: winget `Gyan.FFmpeg.Essentials`, `%LOCALAPPDATA%\Microsoft\WinGet\Links\` (2026-10-24 설치).
- PowerShell: `>`는 UTF-16 LE BOM으로 쓴다. 파일은 `[IO.File]::WriteAllText(..., [Text.UTF8Encoding]::new($false))`. 새 경로는 `Join-Path`.
- `_local/`: `mp3gain/`(원본 소스·exe), `test_audio/`(합성 fixture), `compare_gaindb_vs_mp3gain_exe.py`(원본 exe 대조, MSYS2 필요), `LICENSE_REVIEW.md`, `GaindB.zip`.
- 원격: https://github.com/metapbl/GainDB (main만 사용, `genspark_ai_developer`는 삭제 예정 D042).
