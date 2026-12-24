# PRD — Gain dB (GaindB)

Status: approved (2026-12-24) | 단계: 5 확정 | 갱신: 2026-12-24
<!-- 상태가 approved (YYYY-MM-DD)가 되기 전에는 코드·뼈대·의존성 설치를 하지 않는다. -->
<!-- 모든 항목 끝에 출처를 단다: [U] 사용자 · [X] 기존 코드·문서 · [AI] AI 기본값. 근거 결정은 (D###). -->

## 1. 목적
- 해결할 문제: MP3 파일들의 음량을 재인코딩 없이(무손실) 고르게 맞춘다. mp3gain과 같은 결과를 내는 Python 재구현으로, Windows·macOS GUI까지 제공한다. [X] (D002)
- 사용자 (누가, 몇 명, 어떤 기기): 개발자 본인(AVD로 받은 MP3의 후속 처리) + GitHub 공개 사용자. Windows·macOS 데스크톱. [X]
- 성공 기준 (관찰 가능한 장면 하나): 폴더의 MP3를 GUI에서 Album 분석·적용하면 원본 mp3gain과 같은 dB·태그가 나오고, undo 하면 오디오가 원본과 비트 단위로 같게 돌아온다. [U] (D029)
  - "같다"의 정의: dB는 0.1dB 이내(D005), global gain 최솟값·최댓값과 적용 스텝은 정확히 같음, 태그는 `-s c -o`로 읽은 REPLAYGAIN_*·MP3GAIN_* 값이 같음(dB 필드는 0.1dB 이내, peak 필드는 상대 1e-4 이내 — D049), undo 뒤 audio_body_sha256 같음. 대조 대상은 CI 러너의 패키지 mp3gain(버전은 CI 로그에 기록). [AI]
- 기한과 수명 (언제까지, 다 쓰면 폐기/유지): 공개 후 계속 유지. 이후 AVD와 연계해 다기능 유틸리티로 발전. [X] (D012)

## 2. 범위
### 2.1 필수
- 무손실 음량 조정(global_gain ±N), Track/Album 분석·적용, APEv2/ID3v2 태그 읽기·쓰기·갱신·제거·undo, mp3gain 호환 CLI 옵션 전부, PySide6 GUI. [X] (D002)
- 이번 작업 (순서대로): [U] (D033, D028, D038, D039, D031)
  1. 서술 정리 — 완료 기준: 추적 파일에서 "독립 재구현", "independent re-implementation", 파생 영역에 대한 "independent implementation"이 검색되지 않는다. 계수 출처를 말하는 "여러 독립 구현이 공유하는 공개 표준 수치"는 사실이라 유지. 바꿀 문구: "mp3gain 소스를 읽고 Python으로 리팩토링한 재구현(일부 모듈은 원본 개작, LGPL 유지)". [AI]
  2. F6 ffmpeg 찾기 (§3).
  3. CI 추가 (§6) — 완료 기준: main push에서 3개 OS 작업이 모두 초록. [AI]
  4. 정식 GitHub Release — 완료 기준: GitHub Releases에 태그·릴리스 노트·Windows onedir zip이 올라가 있고 zip 안에 LICENSE·NOTICE·THIRD_PARTY_LICENSES·licenses/qt가 있다. 버전 0.6.0, 첨부물은 Windows onedir zip만(D044, D045). 릴리스 노트는 AI 초안 → 사용자 승인 후 게시. 같은 태그가 이미 있거나 빌드·라이선스 검증이 실패하면 멈추고 보고. [AI]
- 1.0 작업 (순서대로): [U] (D057~D063)
  1. macOS 러너 검증 경로 추가 (§6).
  2. F7 테마와 UX (§3).
  3. 1.0.0 GitHub Release — 완료 기준: 태그 v1.0.0·릴리스 노트·Windows onedir zip이 올라가 있고 zip 안에 LICENSE·NOTICE·THIRD_PARTY_LICENSES·licenses/qt가 있다. 노트는 AI 초안 → 사용자 승인 후 게시. 빌드 전 pip-audit. 같은 태그가 있거나 검증이 실패하면 멈추고 보고. [U][AI] (D062, D054)
- 1.1 작업 (순서대로): [U] (D071~D074)
  1. CLI `-p` 수정 — 완료 기준: 날짜를 바꿔 둔 사본에 `-r -c -p`·`-a -c -p`·`-u -p`를 실행하면 날짜가 그대로다(원본 소스 changeGain 근거, CI mp3gain 대조로 확인). 수치·태그는 그대로. [U][AI] (D071)
  2. F8 원본 GUI 옵션 (§3).
  3. 1.1.0 GitHub Release — 완료 기준은 1.0.0과 같고, 빌드 결과 다크·라이트 캡처로 테마 1.4.3을 확인한다. [U][AI]
- 1.2 작업 (순서대로): [U] (D077~D082)
  1. F9 GUI 6개 언어 (§3).
  2. README 갱신 — 6개 언어(README.md 영문 기본, README.ko·zh-CN·ja·es·ru.md), readme 표준 구성: 가운데 언어 줄, 번역본 머리에 AI 번역 안내, 링크 달린 flat-square 배지(버전·라이선스·Python·OS), 120자 이하 한 줄 설명(GitHub About과 같음), 절 순서 정리·라이선스 절 끝. 완료 기준: 언어 줄의 파일이 모두 있고 번역본의 `##` 수·배지 수가 영문과 같다, 설치·사용 명령을 실제로 실행했다, 상대 링크 대상과 언어별 `#ffmpeg` 절 앵커가 모두 있다, 배지 이미지가 뜬다, 비밀·내부 경로가 없다. [U][AI] (D080, D081)
  3. 1.2.0 GitHub Release — 완료 기준은 1.0.0과 같고, 빌드 결과 zip에 6개 언어 .qm이 있고 exe를 ja로 띄운 캡처로 확인한다. [U][AI] (D082)
- README 스크린샷 작업: [U][AI] (D096~D098)
  1. 스크린샷 생성 스크립트 — 합성 샘플 MP3를 넣고 Album 분석을 마친 주 창을 라이트·다크 PNG로 `docs/images/`에 쓴다. 완료 기준: 명령 한 번으로 두 파일이 다시 만들어지고, 각 2 MB 이하이며, 화면에 로컬 경로·사용자 이름·실제 파일 이름이 없다. [AI] (D098)
  2. README 갱신 — 6개 언어 README 기능 절 바로 뒤에 `## Screenshots` 절(라이트 왼쪽·다크 오른쪽 표, alt 텍스트). 완료 기준: readme 표준 §6 검사(§7 항목 포함) 통과. 릴리스 없이 main에만 반영 (D097). [U][AI] (D096, D097)
- 1.3 작업 (순서대로): [U] (D100, D104)
  1. F10 원본 GUI 게인 기능 (§3): Constant Gain, Max No-clip, steps==0 건너뛰기.
  2. 1.3.0 GitHub Release — 완료 기준은 1.0.0과 같고, 빌드 결과 exe에서 Constant Gain과 Maximizing 메뉴를 띄운 캡처로 확인한다. [U][AI] (D104)
  3. 그다음 범위: scipy 제거(용량 절감)는 1.3.0 뒤 별도 PRD 변경으로 다룬다. [U] (D100)
  4. 1.3.1 버그 수정 — 게인 변경 뒤 진폭 표시 갱신(진폭만 분석한 행 포함), Max No-clip analysis는 진폭을 모르는 파일만, 진폭 1e6 이상이면 Max Noclip 칸 비움. 완료 기준: Max No-clip 적용을 두 번 해도 두 번째는 0 스텝이고 클리핑이 없다, 1.3.0과 같은 릴리스 검증. [U][AI] (D109)
- 1.4 작업 (순서대로): [U] (D110)
  1. F11 창 폭·머리글·선택·언어 (§3).
  2. README 갱신 — GUI 문단에 선택 메뉴·시스템 기본값. 주 창 모습이 바뀌면 스크린샷을 다시 만들고 파일 이름 버전을 올린다(D098). [AI]
  3. 1.4.0 GitHub Release — 완료 기준은 1.0.0과 같고, 빌드 exe를 es로 띄워 머리글이 잘리지 않은 캡처로 확인한다. [U][AI]
  4. 1.4.1 — 명세 검토 지적 6건(작업 중 선택 메뉴 끄기, 시작 포커스, 테스트·스크립트 설정 분리, 언어 변경 뒤 창 넓히기, PRD 문구, 러시아어 번역). 완료 기준: 1.4.0과 같은 릴리스 검증. [U][AI] (D117)
  5. 그다음 범위: scipy 제거 (D100).
- 1.5 작업 (순서대로): [U] (D118~D121)
  1. scipy 제거 — 분석 필터(`lfilter`)를 numpy만으로 만든 블록 IIR로 바꾼다. 필터 입력을 블록 단위로 버퍼링해 스트리밍과 통짜의 히스토그램이 완전히 같다(D010 유지). 실행 의존성은 numpy·PySide6, scipy는 `requirements-dev.txt`(fixture 생성용, CI만 설치)로 옮긴다. README 6개 언어의 의존성·감사 문구와 THIRD_PARTY_LICENSES에서 SciPy를 뺀다. 코어 변경이라 AVD 동기화 대상(D012). [U][AI] (D118~D120)
  2. 1.5.0 GitHub Release — 완료 기준: fixture 전체에서 게인·peak·적용 스텝이 1.4.1 결과와 정확히 같음, CI 원본 mp3gain 대조 통과, 곡당 분석 시간(디코드 포함, 같은 PC·가장 긴 fixture·3회 중앙값) 증가 10% 이내, 빌드 zip·폴더 용량을 재서 릴리스 노트에 기록(목표치 없음), 나머지는 1.0.0과 같음. [U][AI] (D121)
- 1.6 작업 (순서대로): [U] (D123~D126)
  1. F7 테마를 Arche Light/Dark 2.0.0으로 교체하고 고대비를 따른다 (§3 F7). 1.5.2 뒤 도구 모음 구분선 `@line2` 포함.
  2. README 스크린샷 -v6 (D098).
  3. 1.6.0 GitHub Release — 완료 기준은 1.0.0과 같고, 빌드 exe를 고대비 수생·사막에서 사용자가 확인한다(테마 메뉴 비활성 포함). [U][AI] (D126)
- 1.7 작업 (순서대로): [U][AI] (D128~D131)
  1. F12 도움말 창과 F1, 메뉴 툴팁 (§3 F12).
  2. 1.7.0 GitHub Release — 완료 기준은 1.0.0과 같고, 빌드 exe에서 F1·도움말·메뉴 툴팁을 사용자가 확인한다. 게시 전에 zip 파일 목록을 1.6.1과 비교한다(T28). [AI] (D131)
- 1.7.2 작업 (순서대로): [U][AI] (D139~D143)
  1. F13 macOS 앱 직접 빌드 (§3 F13).
  2. README 갱신 — 6개 언어에 macOS 빌드 안내(readme 표준 §8 순서: 명령 앞 준비 사항, 명령, 뒤 설명, 소스 실행 방법). 시험에 통과한 macOS 버전과 CPU만 확인됨으로 적는다. 완료 기준: readme 표준 §6 검사 통과. [AI]
  3. 1.7.2 GitHub Release — 완료 기준은 1.0.0과 같고, 첨부물은 Windows zip만이다(D045). macOS 도움말 메뉴 수정(D137)을 포함한다. 게시 뒤 README의 명령을 도구가 없는 새 macOS 가상 머신에서 사용자가 실행해 확인한다. [U][AI] (D141)
### 2.2 있으면 좋음
- 없음. 보류 목록(2.3)이 그 역할. [U] (D034)
### 2.3 이번에는 안 함
- AVD 연계 (다른 세션에서 진행). [U] (D032)
### 2.4 반목표 (절대 그렇게 되면 안 되는 동작)
- 타 포맷 지원. [X] (D001)
- mp3gain 기능을 합의 없이 축소·단순화. [X] (D002)
- 255 클램프 사전 경고 추가(원본 동작 이탈). [X] (D022)
- 테스트가 fixture 원본을 건드림. [X] (D019)
- 파생 사실을 부인하는 서술. [X] (D006)
### 2.5 나중을 위해 구조만 준비
- AVD가 소비할 공유 진입점 `gaindb/api.py`(analyze_file, 비파괴). [X] (D012)
### 2.6 제약 (법·라이선스·비용·개인정보)
- 전체 LGPL-2.1-or-later, 원본 저작권 헤더 6파일 고지 의무. mp3gain 소스를 읽고 리팩토링한 개작임을 밝힌다. 변호사 검토 완료. 세부는 `_local/LICENSE_REVIEW.md`(로컬 전용). [X][U] (D006, D026, D027, D025)
- ffmpeg 미동봉(사용자 설치). PySide6 LGPLv3 → exe는 onedir. [X][U] (D028, D020)
- 보안: 수준 기본(로컬 단일 사용자, 계정·서버·네트워크 없음), 규제 해당 없음. 상세는 `docs/SECURITY_POLICY.md`. [U] (D051~D056)

## 3. 기능
<!-- adopt: 흐름은 기존 문서, 인수 기준은 기존 테스트(tests/)에서 추출. F6은 새로 작성. -->
### F1 음량 분석 (Track/Album)
- 정상 흐름: ffmpeg로 PCM 스트리밍 디코딩 → ReplayGain(equal-loudness + RMS + 95퍼센타일) → 목표 89dB 대비 스텝 산출. Album은 히스토그램 누적. [X] (D010)
- 예외: mono는 `-ac 1` 디코딩 후 복제(3dB 버그 교훈). 취소 시 청크 경계에서 ffmpeg kill. [X] (D009)
- 상태별 동작: 완전한 태그가 있으면 재분석 때 디코딩을 건너뜀. [X]
- 인터페이스: `gaindb.api.analyze_file` (CLI/GUI/AVD 공유, 비파괴). [X]
- 인수 기준: [X]
  - Given 44.1k 스테레오 MP3 / When 옵션 없이 CLI 실행 / Then 파일은 바뀌지 않고, 제안 Track dB가 코어 분석값과 같다 (test_analysis_integration)
  - Given 32k~8k·mono MP3 / When 분석 / Then 기준값과 0.1dB 이내 (test_samplerate_expansion)
  - Given 같은 파일 / When 청크 크기를 바꿔 스트리밍 분석 / Then 히스토그램·gain·peak가 통짜 분석과 비트 단위로 같다 (test_streaming_analysis)
  - Given 완전한 게인 태그가 있는 파일 / When 다시 분석 / Then 디코딩하지 않고 같은 값을 낸다 (test_recalc_decode_skip)
- 확인 방법: 자동 테스트 [X] (D005, D019)
### F2 무손실 게인 적용·undo
- 정상 흐름: 프레임 global_gain ±N, CRC 재계산, 디코딩 불필요. [X]
- 예외: 0/255 클램프는 비가역(경고 없음, 원본 일치). 취소는 write 전 순회에서만 → 원본 무손상. [X] (D009, D022)
- 인수 기준: [X]
  - Given 스테레오·조인트스테레오·mono MP3 / When -3스텝 적용 후 undo / Then 오디오 본문 해시가 원본과 같다 (test_roundtrip_options, test_tag_integration)
  - Given global_gain 254인 프레임 / When +3 / Then 255로 잘리고 되돌려도 원래 값이 안 된다 (test_clamp_reversibility)
  - Given 적용하면 클리핑이 나는 파일 / When `-r -k` / Then 클리핑이 안 나는 만큼 낮춰 적용한다 (test_clip_integration)
  - Given 클리핑 확인 질문이 뜬 상태 / When n 또는 입력 없음(EOF) / Then 적용하지 않는다 (test_clip_integration)
  - Given mono 또는 조인트스테레오 파일 / When 한 채널만 조정(`-l`) / Then 거부한다 (test_roundtrip_options)
- 확인 방법: 자동 테스트 [X]
### F3 태그 (APEv2 기본, ID3v2 `-s i`)
- 정상 흐름: ReplayGain 표준 필드 + MP3GAIN_MINMAX/ALBUM_MINMAX/UNDO 기록·읽기·갱신·제거. [X]
- 인수 기준: [X]
  - Given 태그 없는 파일 / When `-r` 적용 / Then APE에 게인 필드가 기록되고 `-s c`로 같은 값이 읽힌다 (test_tag_integration)
  - Given APE 태그가 있는 파일 / When `-s i`로 적용 / Then ID3에 기록되고 옛 APE는 제거된다 (test_useid3_migration)
  - Given 태그가 있는 파일 / When `-s d` / Then 태그만 지워지고 오디오는 그대로다 (test_tag_integration)
  - Given 태그가 있는 파일 / When `-s c` / Then 파일은 바뀌지 않는다 (test_cli_misc)
- 확인 방법: 자동 테스트 [X]
### F4 CLI (`gaindb_cli.py`)
- 정상 흐름: mp3gain 옵션 체계 전부 재현, 영문만, recalc 비트마스크로 디코딩 스킵. [X] (D011)
- 인수 기준: [X]
  - Given `-a`와 `-r`을 함께 / When 실행 / Then Album(`-a`)이 우선한다 (test_options_parsing)
  - Given 모르는 옵션 / When 실행 / Then 경고하고 나머지를 계속 처리한다 (test_options_parsing)
  - Given `-o` / When 분석 / Then 탭 구분 형식으로 출력하고, `-s c -o`는 11열이다 (test_analysis_integration, test_cli_misc)
  - Given `-v` 또는 `-h` / When 실행 / Then 버전·사용법을 출력한다 (test_roundtrip_options)
- 확인 방법: 자동 테스트 [X]
### F5 GUI (`python -m gui`)
- 정상 흐름: 파일/폴더 목록, Track/Album 분석·게인, 우클릭(Clear Analysis/Undo/Remove Tags/Play), 취소, 컬럼 저장, 로그, 트레이, 다국어(F9), About. [X] (D007, D013~D017, D024)
- 인수 기준:
  - Given 하위 폴더가 있는 폴더 / When 재귀 추가 / Then 확장자 대소문자와 무관하게 MP3만 모인다 [X] (test_gui_pure)
  - Given 분석된 행 / When 목표 dB만 바꿈 / Then 파일은 바뀌지 않고 Volume(=89−raw)은 그대로, 스텝만 바뀐다 [X] (test_gui_pure)
  - Given 분석된 행 / When Track Gain 적용 / Then 스텝이 0이 되고 peak가 2^(스텝/4)배로 바뀐다 [X] (test_gui_pure)
  - Given 로그 꺼짐 / When 분석 / Then 로그 파일에 아무것도 쓰지 않는다 [X] (test_logging)
  - Given 폴더의 MP3들 / When GUI에서 Album 분석·적용 후 undo / Then 적용 직후 dB·태그가 원본 mp3gain과 같고, undo 뒤 오디오가 원본과 같다 [U] (D029, 성공 기준)
- 확인 방법: 순수부는 자동 테스트. 마지막 항목은 AI가 확인: CI에서 원본 mp3gain CLI와 dB·태그·undo 해시 대조 + GUI Album 워커 offscreen 실행 결과를 CLI와 대조. [U][AI] (D038)
### F6 ffmpeg 찾기 (변경)
- 정상 흐름: PATH에서 ffmpeg·ffprobe를 먼저 찾고, 없으면 OS별 후보 폴더를 아래 순서로 본다. 동봉하지 않는다. [U] (D028)
  - Windows: `%LOCALAPPDATA%\Microsoft\WinGet\Links` → `C:\ffmpeg\bin` → `%ProgramFiles%\ffmpeg\bin` [AI]
  - macOS: `/opt/homebrew/bin` → `/usr/local/bin` [AI]
  - Linux: PATH만 (지원 대상 아님, CI용. apt는 /usr/bin에 설치) [AI]
- 예외: [AI]
  - ffmpeg·ffprobe는 같은 출처(PATH, 또는 같은 후보 폴더)에서 둘 다 찾았을 때만 쓴다. 섞지 않는다. 하나라도 없으면 다음 후보로 간다.
  - 파일은 있으나 실행이 실패하면 지금처럼 DecodeError(해당 파일만 실패).
  - 어디에도 없으면 DecodeError, 메시지에 찾아본 위치 전부.
  - ffmpeg가 필요 없는 작업(게인 적용·undo·`-s c`·`-s d`·디코딩을 건너뛰는 재분석)은 막지 않는다.
- 상태별 동작: CLI는 지금처럼 파일마다 오류를 출력하고 다음 파일로 계속, 종료 코드 1 [X] (gaindb_cli.py). GUI는 Track/Album 분석을 시작할 때, 그리고 Track/Album Gain이 분석할 파일을 포함할 때 한 번 확인하고, 못 찾으면 대화상자를 한 번 띄운 뒤 작업을 시작하지 않는다(파일 미변경). 이미 분석된 파일에 대한 적용은 막지 않는다. [AI][U] (7a62dae)
- 인터페이스: `gaindb/decode.py`에 찾기 함수(찾은 두 경로를 돌려줌, 못 찾으면 DecodeError)를 추가하고 디코딩이 이를 쓴다. GUI는 분석 시작 전에 이 함수를 부른다. `analyze_file` 등 기존 함수의 모양은 그대로. [AI]
- 인수 기준: [U][AI]
  - Given PATH와 후보 폴더 양쪽에 ffmpeg·ffprobe 있음 / When 찾기 / Then PATH의 경로를 돌려준다
  - Given PATH에는 없고 두 번째 후보 폴더에만 둘 다 있음 / When 찾기 / Then 그 폴더의 경로를 돌려준다
  - Given PATH에 ffmpeg만 있고 첫 후보 폴더에 둘 다 있음 / When 찾기 / Then 첫 후보 폴더의 두 경로를 돌려준다
  - Given 어디에도 없음 / When CLI로 파일 2개 분석 / Then 파일마다 영문 오류(찾아본 위치 포함), 종료 코드 1, 두 파일 모두 바뀌지 않는다
  - Given 어디에도 없음 / When GUI에서 Album 분석 시작 / Then 대화상자가 한 번 뜨고 README 설치 안내 링크가 있으며, 분석 워커는 시작되지 않는다
  - Given 어디에도 없음 / When CLI로 `-s c` / Then 정상 출력 (ffmpeg 불필요)
- 링크 대상: GUI 언어의 README "ffmpeg 설치" 절 (F9, D088로 대체. 이전: ko면 README.ko.md, 아니면 README.md). [AI][U]
- 확인 방법: 자동 테스트(PATH와 후보 폴더를 임시 폴더로 주입해 찾기 함수의 반환값 확인, GUI 확인은 offscreen에서 대화상자 호출 횟수 확인) + CI macOS 러너(Homebrew ffmpeg, PATH를 /usr/bin:/bin으로 줄여 Finder 실행 흉내). macOS 실기기 확인은 없음. [U][AI] (D037, D039)
### F7 테마와 UX (1.0)
- 정상 흐름: GUI가 Arche Light/Dark 테마로 뜬다(색은 실행 중 OS 팔레트에서 읽음, 1.6부터. 1.0~1.5는 Graphite/Paper). [U] (D123)
- Options > Theme에서 System/Dark/Light를 고르면 즉시 바뀌고 다음 실행에도 유지된다. 기본은 System. 배치·컬럼·수치·파일 결과는 그대로다. [U] (D057, D059)
- 고대비: Windows 고대비가 켜지면 OS 대비 색을 쓰고 System/Dark/Light는 비활성, 메뉴 맨 위에 비활성 안내 한 줄(6개 언어). 끄면 저장된 모드로 돌아간다. PySide6 6.10 미만은 고대비를 감지하지 못한다. [U][AI] (D124)
- 파일: `gui/theme.py`(생성물, 직접 고치지 않음. 체크·라디오·화살표 아이콘은 실행 중 임시 폴더에 그림). 앱 고유 규칙은 창 QSS. MIT 고지는 테마 파일 머리와 THIRD_PARTY_LICENSES. [AI]
- UX: [U] (D060, D061)
  - clip 색: possible=accent, definite=danger.
  - 상태바 문구를 문장 단위로 번역한다. ko에서 영문 조각이 남지 않는다. 로그·오류 원문은 영문 유지(D011).
  - 실패한 행은 파일 이름이 danger 색이고 툴팁에 오류가 있다.
  - 파일을 바꾸는 작업(게인 적용·undo·태그 제거) 중 창을 닫으면 취소를 요청하고 끝날 때까지 기다린다. 강제 종료하지 않는다.
  - Delete와 Backspace 모두 선택 행을 목록에서 지운다(파일 미변경). 툴팁 단축키 표기는 OS에 맞춘다.
  - 앱 이름은 Gain dB.
  - Clear Analysis·Undo 메뉴는 선택이 있을 때만 켜진다.
  - 빈 목록에 끌어다 놓기 안내(`muted` 색, D125), 진행률 막대 옆에 퍼센트 라벨.
  - Remove Tags는 실행 전 확인한다. 취소하면 파일을 바꾸지 않는다.
  - 로그 창: 기본 경로(문서\Gain dB\GainDB-*.log)가 미리 보이고, 체크하기 전에는 경로칸·찾아보기가 비활성이다. 찾아보기로 파일을 고르면 경로가 들어간다. 파일은 첫 기록 때 만든다. [U] (D066, D068)
  - 분석 로그: Track Analysis 대상 중 이미 값이 있는 파일도 한 줄 남긴다. 같은 파일은 행당 한 번이고, Clear Analysis·Remove Tags·태그 재스캔 뒤에 다시 남긴다. TrackdB 는 소수 둘째 자리. [U] (D067, D076)
  - 처음 창은 가로 스크롤이 없고 세로는 가로/1.618. 숫자 컬럼 폭은 헤더 글자에 맞춘다. [U] (D069)
- 인수 기준: [AI]
  - Given 저장값 없음 / When 시작 / Then System 모드로 뜨고 `Could not parse stylesheet` 경고가 없다
  - Given Dark / When Options > Theme > Light / Then 재시작 없이 바뀌고 재시작 뒤에도 Light다
  - Given 언어 ko / When 분석·적용·undo 완료 / Then 상태바에 번역 안 된 영문 조각이 없다 (번역 파일 대조 테스트)
  - Given 깨진 MP3 / When 분석 / Then 그 행 이름이 danger 색이고 툴팁에 오류가 있다
  - Given 게인 적용 중 / When 창 닫기 / Then terminate를 부르지 않고 워커가 끝난 뒤 닫힌다
  - Given Remove Tags 확인창 / When 취소 / Then audio_body_sha256과 태그가 그대로다
  - Given 고대비 켜짐 / When 시작 / Then 창이 OS 대비 색이고 Options > Theme의 3개 항목이 비활성이며 안내 줄이 보인다. 고대비를 끄면 저장된 모드로 돌아가고 3개 항목이 켜진다 (D124)
  - Given 테마 적용 / When Album 분석·적용 후 undo / Then F5 성공 기준(D029)이 그대로 통과한다
- 확인 방법: 자동 테스트, 양 테마 캡처(소스·빌드), macOS 러너(D063), 대화상자·메뉴와 고대비(수생·사막)는 Windows 실기기 사용자 확인. [U][AI] (D126)
### F8 원본 GUI 옵션 (1.1)
- 정상 흐름: Options 메뉴에 원본 mp3gain GUI 1.3.4의 체크 항목 3개를 넣는다. 설정에 저장되고 기본은 모두 꺼짐. [U] (D070, D072, D073)
  - Preserve file date/time: Track/Album Gain·Undo·Remove Tags가 파일 날짜를 지킨다.
  - Don't clip when doing Track Gain: Track Gain 적용 스텝 = min(제안 스텝, 클리핑 없는 최대 스텝). 제안이 0이어도 최대 스텝이 음수면 낮춘다. 최대 스텝 = floor(4·log2(32767/현재 최대 진폭)), 진폭을 모르면 낮추지 않는다. Album Gain에는 쓰지 않는다(원본 GUI와 같음, CLI `-k`와 다름).
  - Re-calculate (do not read tags): Options 바로 아래(원본은 Tags 하위 메뉴, 항목이 하나뿐이라 올림, D075). 파일 추가 때 태그를 읽지 않는다. 그래서 적용 때 태그 값을 쓰지 않고 새로 분석한다.
- 범위 밖: 원본 "Ignore (do not read or write tags)". Max No-clip GUI는 F10에서 다룬다. [U] (D102)
- 코어 변경: 날짜 보존과 Track no-clip이 코어 api에 들어가 AVD 동기화 대상이다. [U] (D074)
- 인수 기준: [AI]
  - Given 옵션 켬, 날짜를 바꿔 둔 사본 / When Track Gain·Album Gain·Undo·Remove Tags / Then 날짜가 그대로다
  - Given 클리핑이 나는 사본, 옵션 켬 / When Track Gain / Then 적용 스텝이 클리핑 없는 최대 스텝이다. 옵션을 끄면 지금과 같다
  - Given 태그가 있는 사본, 재계산 켬 / When 추가 / Then 값 칸이 비고, Track Gain이 디코딩해 계산한다
  - Given 옵션 3개 / When 재시작 / Then 체크 상태가 유지된다
- 확인 방법: 자동 테스트(tempfile 사본), 날짜 유지는 CI의 mp3gain 대조 테스트. [AI]
### F9 GUI 6개 언어 (1.2)
- 정상 흐름: Language 메뉴에서 English·한국어·简体中文·日本語·Español·Русский 중 하나를 고르면 재시작 없이 바뀌고 다음 실행에도 유지된다. 메뉴 항목은 각 언어 자기 이름이고 번역하지 않는다. Qt 표준 버튼(OK·Cancel 등)도 같은 언어(PySide6 내장 qtbase_*.qm). [U][X] (D077, D084)
- 시작 언어 (저장값 없을 때 시스템 로케일): ko→ko, zh_CN·zh_SG→zh-CN, ja→ja, es_*→es, ru→ru, 번체(zh_TW·zh_HK 등)와 그 밖은 en. [U] (D083)
- 번역 범위: GUI 문자열 전부(상태바 문장 단위 포함, F7). CLI 출력·로그·오류 원문은 영문 유지. dB·ReplayGain·mp3gain·APEv2·ID3v2·ffmpeg·ffprobe는 번역하지 않는다. 컬럼 머리글은 번역한다. AI 번역, ko만 사용자 검수. [U] (D078, D079, D091)
- 배치: 6개 언어 모두 첫 창에 가로 스크롤이 없다(D069). 한중일 글꼴은 동봉하지 않고 OS 기본 글꼴. [U][AI] (D086, D089)
- ffmpeg 안내 링크: GUI 언어의 README "ffmpeg 설치" 절(en은 README.md). F6 링크 대상을 대체. [U] (D088)
- 예외: 해당 언어 .qm이 없거나 로드에 실패하면 지금처럼 영문 원문으로 동작한다. 저장값이 지원 목록 밖이면 로케일 규칙으로 정한다. [X] (gui/i18n.py)
- 파일: `gui/translations/gaindb_{ko,zh_CN,ja,es,ru}.ts`·`.qm`, `GainDB.spec`에 6개 .qm을 모두 넣는다. [X][AI]
- 인수 기준: [U][AI]
  - Given 저장값 없음, 로케일 ja_JP / When 시작 / Then 日本語로 뜨고 OK·Cancel도 일본어다
  - Given 저장값 없음, 로케일 zh_TW / When 시작 / Then English로 뜬다
  - Given 어떤 언어 / When Language > Русский / Then 재시작 없이 바뀌고 재시작 뒤에도 Русский다. 메뉴 항목 6개의 이름은 언어와 관계없이 같다
  - Given 5개 .ts / When 번역 파일 검사 / Then 미번역 0, %1 등 자리표시자·& 단축 문자·단축키가 원문과 일치, 보존 용어가 그대로다
  - Given 6개 언어 각각 / When offscreen으로 첫 창 / Then 가로 스크롤이 없다
  - Given 언어 es, ffmpeg 없음 / When Album 분석 시작 / Then 대화상자 링크가 README.es.md의 ffmpeg 절이다
  - Given 언어 ru / When 분석·적용·undo 완료 / Then 상태바에 번역 안 된 영문 조각이 없다(보존 용어 제외)
- 확인 방법: 자동 테스트(offscreen, 번역 파일 검사), 언어별 캡처 한 번, ko 새 문구는 사용자 검수. [U][AI] (D086, D087)
### F10 원본 GUI 게인 기능 (1.3)
- Constant Gain: Modify Gain > Apply Constant Gain...(Ctrl+O). 대화상자는 원본처럼 슬라이더 -8~+8 스텝(1 스텝 = 1.5 dB, dB는 소수 1자리로 함께 표시)과 "한 채널에만 적용"(왼쪽/오른쪽). OK면 선택 파일 전부에 분석 없이 적용하고 undo할 수 있다. 결과(오디오·태그)는 CLI `-g i`·`-l c i`와 같다. 0 스텝이면 아무것도 하지 않는다. [U][X] (D103, frmGetGain.frm)
- Maximizing: Options에 "Enable \"Maximizing\" features" 체크 항목(기본 꺼짐, 설정 저장). 켤 때 원본처럼 "최대화는 음량 정규화가 아니다" 안내 창을 한 번 띄운다. 켜면 아래 메뉴와 Max Noclip 컬럼이 나타나고, 끄면 숨는다. [U] (D101)
  - Analysis > Max No-clip analysis(Ctrl+M): 음량 분석 없이 최대 진폭만 구한다(CLI `-x` 경로). [U] (D102)
  - Max Noclip 컬럼: 클리핑 없는 최대 스텝. [U] (D102)
  - Modify Gain > Apply Max No-clip Gain for Each file(Ctrl+X): 곡마다 자기 최대 스텝을 적용. [U] (D102)
  - Modify Gain > Apply Max No-clip Gain for Album(Ctrl+L): 앨범 묶음마다 공통 스텝(묶음에서 가장 작은 최대 스텝)을 적용. [U][AI] (D102)
  - 수치·태그는 원본 exe 실행 결과를 기준으로 맞춘다. 최대 진폭을 모르는 곡은 먼저 최대 진폭만 구한다. [U][AI] (D102)
- steps==0 건너뛰기 (원본 GUI 조건): 값을 태그 스캔으로 얻은 곡이 Track Gain에서 0 스텝(no-clip 켬·최대 스텝<0이면 제외)이거나 Album Gain에서 앨범 0 스텝이면 워커에 넘기지 않고 태그도 다시 쓰지 않는다. 디코딩 분석으로 값을 얻은 곡은 지금처럼 코어로 보내 태그를 기록한다(원본은 분석 때 태그를 씀). 태그 항목 일부가 빠진 곡도 채우지 않는다(CLI `-r`과는 다름). [U][X] (D107)
- 공통: 새 항목은 주 메뉴에만 넣는다(표 우클릭 메뉴 제외). 새 문자열은 F9 규칙으로 6개 언어 번역, ko만 사용자 검수. Maximizing 기본 꺼짐이라 README 스크린샷은 그대로다. 단축키 Ctrl+O·M·X·L은 지금 쓰는 키와 겹치지 않는다. [AI] (D106)
- 코어 변경: Constant Gain·최대 진폭 분석·Max No-clip 적용의 GUI용 진입점이 `gaindb/api.py`에 들어가면 AVD 동기화 대상이다. [X] (D012)
- 인수 기준: [AI]
  - Given 사본 2개 / When Constant Gain +3 / Then 두 파일 결과가 CLI `-g 3`과 같고, Undo로 원래 오디오(audio_body_sha256)로 돌아온다
  - Given 스테레오 사본 / When Constant Gain 한 채널(오른쪽) -2 / Then 결과가 CLI `-l 1 -2`와 같다
  - Given Maximizing 꺼짐 / When 시작 / Then Max No-clip 메뉴 3개와 Max Noclip 컬럼이 보이지 않는다. 켜면 안내 창 뒤 보이고, 재시작 뒤에도 유지된다
  - Given 사본 / When Max No-clip analysis / Then Max Amp·Max Noclip 칸이 채워지고 음량 칸은 그대로이며, 값이 원본 exe(또는 CLI `-x`)와 같다
  - Given 앨범 사본 3개 / When Apply Max No-clip Gain for Each file·for Album / Then 적용 스텝과 태그가 원본 exe 실행 결과와 같고 클리핑이 없다
  - Given 태그 스캔 값이 0 스텝인 곡과 디코딩 분석 값이 0 스텝인 곡이 섞인 사본 / When Track Gain·Album Gain / Then 앞 곡은 워커에 가지 않고 파일 바이트가 그대로다. 뒤 곡은 지금처럼 태그가 기록된다. no-clip 켬·최대 스텝<0인 태그 곡은 건너뛰지 않고 낮춘다
  - Given 6개 언어 / When 새 메뉴·대화상자 / Then 번역 파일 검사 통과, 첫 창 가로 스크롤 없음
- 확인 방법: 자동 테스트(tempfile 사본, offscreen), 원본 exe 대조는 CI mp3gain 대조 테스트 또는 로컬 exe 실행 결과, ko 문구 사용자 검수. [AI]
### F11 창 폭·머리글·선택·언어 (1.4)
- 머리글 잘림 수정: 언어를 바꿀 때와 저장된 폭을 복원할 때, 머리글(+30px)보다 좁은 숫자 컬럼만 넓힌다. 사용자가 더 넓혀 둔 폭은 그대로다. [U][AI] (D111)
- 두 줄 머리글과 좁은 컬럼(시안 확정): 숫자 컬럼 머리글은 나눌 곳이 있으면 모두 두 줄로, 두 줄 중 긴 줄이 가장 짧아지는 곳에서 나눈다. 나눌 곳은 띄어쓰기·괄호 앞, 일본어는 문자 종류가 바뀌는 곳, 한자 연속은 두 글자 단위이고, 한글·라틴 문자 단어 안에서는 나누지 않는다. 숫자 컬럼 기본 폭은 머리글 긴 줄+30과 값("-12.0") 폭+16 중 큰 값, Path\File 기본 폭은 300(긴 경로는 지금처럼 가운데를 줄임). 시안 창 폭: en 825, ko 758, zh 742, ja 958, es 920, ru 924. [U][AI] (D115)
- 창 넓히기: 실행 중 Maximizing을 켜거나 언어를 바꿔 컬럼이 넓어지면, 창이 최대화 상태가 아닐 때 화면 안에서 가로 스크롤이 없어지는 폭까지 창을 넓힌다. [U][AI] (D115, D117)
- 선택 메뉴: 파일 메뉴의 폴더 추가 뒤 구분선 다음에 Select All Files(Ctrl+A)·Select No Files(Ctrl+N)·Invert selection(Ctrl+V). 원본 GUI처럼 작업 중에는 꺼진다. 시작 포커스는 파일 표에 둔다. 툴바 버튼은 없다. [U][X] (D113, D117)
- 언어 시스템 기본값: 언어 메뉴 맨 위에 "System default"(번역)와 구분선. 고르면 저장된 언어를 지우고 D083 로케일 규칙으로 바로 바꾼다. 저장된 언어가 없으면 이 항목이 체크된다. [U][AI] (D114)
- 새 문자열은 F9 규칙으로 6개 언어 번역, ko만 사용자 검수. [AI]
- 인수 기준: [AI]
  - Given en 폭으로 저장된 설정 / When ru로 바꾸거나 ru로 다시 실행 / Then 모든 숫자 컬럼이 머리글+30px 이상이다. 사용자가 더 넓힌 컬럼은 그대로다
  - Given 6개 언어 / When 저장값 없이 첫 창 / Then 가로 스크롤이 없고, 창 폭이 1.3.1보다 20% 이상 좁다. 머리글이 잘리지 않고 한글·라틴 문자 단어 중간에서 줄이 바뀌지 않는다
  - Given 최대화가 아닌 기본 창 / When Maximizing 켬 / Then 가로 스크롤이 없다(화면이 충분할 때)
  - Given 파일 3개 / When Select All Files·Select No Files·Invert selection(하나 선택 뒤) / Then 선택이 3·0·2개다. 단축키가 지금 쓰는 키와 겹치지 않는다
  - Given 저장된 언어 ru, 로케일 ja_JP / When 언어 > System default / Then 바로 日本語가 되고 저장값이 없으며, 다시 실행해도 日本語이고 System default가 체크돼 있다
- 확인 방법: 자동 테스트(offscreen + 실제 글꼴 폭 측정), 6개 언어 캡처, ko 새 문구 사용자 검수. [AI]
### F12 도움말 창 (1.7)
- 여는 방법: Help 메뉴 맨 위 "Gain dB Help"(F1), 그 아래 구분선과 About. 작업 중에도 열 수 있다. 대화상자(About·로그·고정 게인 등)가 떠 있는 동안에는 F1이 동작하지 않는다. macOS에서는 시스템 단축키 Shift+Cmd+/가 메뉴 막대의 Help 메뉴를 펼친다. [U][AI] (D128, D129, D137)
- 창: 앱 안의 별도 창 하나이고, 열어 둔 채로 주 창을 쓸 수 있다. 이미 열려 있으면 새로 만들지 않고 앞으로 가져온다. Esc와 닫기로 닫고, 주 창을 닫으면 함께 닫힌다. 인터넷 없이 열린다. [AI] (D129)
- 주제: 빠른 시작, 목표 볼륨, 목록의 열 읽기, 트랙 분석과 트랙 게인, 앨범 분석과 앨범 게인, 고정 게인, 최대화 기능, 클리핑 표시, 되돌리기와 태그, 문제가 생겼을 때, ffmpeg 설치, 단축키. 내용은 메타르케 도움말 표준(references/help.md), 화면은 Designarche의 Help window 규칙을 따르고, 문구와 배치는 여기에 적지 않는다. 검색·그림·CLI 설명은 넣지 않는다. [U] (D128, D133, D135)
- 언어와 테마: 6개 언어(F9 규칙, ko만 사용자 검수). AI 번역임은 README와 릴리스 노트에 밝히고 도움말 창에는 넣지 않는다 (D134). 창이 열려 있을 때 언어나 테마를 바꾸면 바로 따르고 보던 주제를 유지한다. 고대비에서는 시스템 색을 쓴다. [AI] (D129)
- 메뉴 툴팁: 메뉴 항목에 이미 있는 설명 문구가 마우스를 올리면 보이게 한다. 새 문구는 없다. macOS 네이티브 메뉴에서는 보이지 않을 수 있다. [AI] (D130)
- 코어는 바꾸지 않으므로 AVD 동기화 대상이 아니다. [X] (D012)
- 인수 기준: [AI]
  - Given 주 창 / When F1 또는 Help > Gain dB Help / Then 도움말 창이 열리고 주 창을 계속 쓸 수 있다. 다시 F1을 눌러도 창은 하나다
  - Given 분석·적용 중 / When F1 / Then 도움말이 열리고 작업은 계속된다
  - Given 6개 언어 / When 도움말 창 / Then 모든 주제를 볼 수 있고, 제목과 본문이 그 언어로 나오며, 본문의 메뉴 이름이 화면의 이름과 같다. 가로 스크롤이 없고, 창이 화면에 들어가는 한 세로 스크롤도 없다
  - Given 도움말 창이 열림 / When 언어 또는 테마 변경 / Then 내용과 색이 바로 바뀌고 보던 주제가 그대로다
  - Given 도움말 창 / When Esc / Then 도움말만 닫힌다. When 주 창을 닫음 / Then 앱이 끝난다
  - Given 메뉴 / When 설명이 있는 항목에 마우스를 올림 / Then 설명이 보인다
- 확인 방법: 자동 테스트(offscreen), 6개 언어·라이트·다크 캡처, ko 문구와 빌드 exe의 F1·메뉴 툴팁 사용자 확인. [AI]
### F13 macOS 앱 직접 빌드 (1.7.2)
- 사용자는 README의 명령 하나를 터미널에 붙여넣는다. 스크립트가 없는 도구를 설치하고, 최신 릴리스의 소스를 받아 `GainDB.app`을 만들고, 응용 프로그램 폴더에 넣고 연다. 다시 실행하면 갱신된다. 완성된 앱은 배포하지 않는다. [U] (D139, D141)
- 지원: macOS 15 이상, Apple Silicon과 Intel. 그보다 낮은 버전은 소스로 실행한다. [U] (D144)
- 설치하는 것: Apple 명령줄 도구, Python(3.13 이상이 없을 때 python.org 설치 파일), ffmpeg·ffprobe(없을 때). ffmpeg는 Apple Silicon에서 Homebrew로, Intel에서 evermeet.cx의 정해 둔 버전을 `/usr/local/bin`에 넣는다. 이미 있으면 건드리지 않는다. Mac 암호를 물을 수 있다. [U][AI] (D142, D143)
- 받은 파일 확인: python.org 설치 파일은 서명, evermeet.cx 파일은 스크립트에 적어 둔 SHA-256과 대조한다. 다르면 멈춘다. [AI] (D143)
- 멈추는 경우: macOS가 아님, macOS 15 미만, GainDB가 실행 중, Apple Silicon에 ffmpeg도 Homebrew도 없음, 다운로드·확인·빌드 실패. 이유를 영문 한 줄로 알리고, 이미 설치된 앱은 그대로 둔다. [AI] (D143)
- 소스 폴더 안에서 실행하면 그 소스를 빌드한다(릴리스 전 시험용). [AI] (D143)
- `/Applications`에 쓸 수 없는 계정이면 `~/Applications`에 넣는다. [U] (D149)
- 설정은 지금처럼 앱 밖(QSettings)에 있어 다시 빌드해도 남는다. 코어는 바꾸지 않으므로 AVD 동기화 대상이 아니다. [X][AI] (D012, D142)
- 인수 기준: [AI]
  - Given Python 3.13 이상과 ffmpeg가 없는 Mac(Apple Silicon은 Homebrew 있음) / When 명령 실행 / Then `GainDB.app`이 응용 프로그램 폴더에 있고 열린다
  - Given 그 앱을 Finder에서 켬 / When MP3를 분석 / Then ffmpeg를 찾아 dB 값이 나온다
  - Given 언어를 바꿔 둔 앱 / When 명령을 다시 실행 / Then 앱이 갱신되고 언어 설정이 그대로다
  - Given GainDB 실행 중 / When 명령 실행 / Then 앱을 끄라는 안내와 함께 멈추고 설치된 앱은 그대로다
  - Given 받은 ffmpeg의 SHA-256이 다름 / When 명령 실행 / Then 설치하지 않고 멈춘다
- 확인 방법: GitHub의 macOS 15·26 Apple Silicon·Intel 실행기에서 이미 있는 Python·ffmpeg를 숨기고 자동 확인. Intel 가상 머신의 macOS 26은 사용자 확인. [AI]
## 4. 기술 결정
| 항목 | 선택 | 버린 안 (이유) | 근거 |
|---|---|---|---|
| 언어 | Python ≥3.13 | - | D023 |
| 신호처리 | numpy (scipy는 fixture 생성용 개발 의존성만) | scipy lfilter 유지 (exe 용량) | D023, D119 |
| 디코딩 | ffmpeg 외부 호출, PATH + 알려진 설치 위치 | mpglib 이식 (실용성) / PATH만 (macOS) | D028 |
| GUI | PySide6, 코어 직접 import | exe subprocess | D007 |
| 배포 | PyInstaller onedir | onefile (LGPLv3) | D020 |
| 라이선스 | LGPL-2.1-or-later | Apache-2.0 / MIT 혼합 | D006 |
| 테마 | Arche Light/Dark 생성물(`gui/theme.py`, OS 팔레트에서 색), Fusion 기반, PySide6 ≥6.8(고대비 감지는 6.10+) | 직접 만든 QSS / 팔레트 위임 유지 / Graphite/Paper 고정 색(고대비 미대응, 1.5까지) | D057, D058, D123, D124 |
| CI | GitHub Actions (Windows·macOS·Ubuntu), mp3gain CLI 대조 포함 | 수동 대조만 | D038, D039 |

## 5. 비기능 요구
- 실행 환경 (OS, 언어 버전, 네트워크): Windows·macOS(직접 빌드한 앱은 15 이상, D144), Python ≥3.13 (개발 PC는 3.15), ffmpeg/ffprobe는 F6대로 찾음, 네트워크 불필요(F13 빌드 때만 필요). [X][U]
- 성능 (시작 시간, 반응 속도, 자원): 수 시간 곡도 메모리 폭증 없이 분석(스트리밍). [X] (D010)
- 배포 형태: GitHub 소스 + Windows exe(onedir, 로컬에서 build_release.ps1로 빌드). macOS는 배포물 없음(D045), 사용자가 자기 Mac에서 명령 하나로 앱을 빌드하거나(F13) 소스로 실행한다. 법률 관문은 해소. [X][U][AI] (D020, D026, D139)
- 로그 (위치, 형식, 상세 모드): GUI 로그 파일, ISO 8601, 영문. [X] (D016)
- 공개 저장소: GitHub 공개. README는 일반 사용자 대상, 6개 언어(English 기본·한국어·简体中文·日本語·Español·Русский). [X][U] (D080)
- README 스크린샷: GUI 주 창(Album 분석 후)을 라이트·다크로, 저장소 스크립트가 샘플 데이터로 생성한다(손 캡처 안 함). [U][AI] (D096, D098)

## 6. 검증과 운영
- 자동 테스트 대상 / 실기기 확인 대상과 결과 전달 방식: 코어·CLI·GUI 순수부는 unittest. 원본 mp3gain 대조는 CI에서 자동(Ubuntu·macOS의 mp3gain CLI). 실클릭 회귀(취소 후 무결성)는 수동. [X][U] (D019, D038, D039)
- CI: GitHub Actions, main push와 수동 실행. Windows·macOS·Ubuntu × Python 3.13(최소 지원). 각 러너는 ffmpeg 설치 → `requirements-dev.txt` 설치 → `tests/_gen_fixtures.py`로 합성 fixture 생성 → 전체 unittest. Ubuntu(apt)·macOS(brew)는 mp3gain을 설치해 성공 기준 대조 스크립트도 실행. mp3gain 설치 실패나 대조 불일치는 실패로 처리. GUI Album offscreen 대조 테스트는 새로 작성. [AI] (D038, D039)
- 전체 테스트 명령과 걸리는 시간: `python -m unittest discover -s tests` (294건, skip 4). 약 1분 반 (84초, Python 3.15.1, 2026-12-22 측정, D046). [X]
- 편집 때 자동 검사 (확장자별 린터·타입 검사 명령): `.py` → `python -m py_compile <파일>`. [U] (D040)
- 응답 끝 검사 (프로젝트 전체 검사 명령): 없음. 전체 테스트가 약 1분 넘게 걸려 응답마다 돌리지 않고 작업마다 직접 실행. [U]
- 위험한 명령 (실행 전 확인 대상): git push, git tag, gh release, build_release.ps1, `_local/` 삭제. [U] (D041)
- macOS 검증: GitHub Actions macOS 러너에서 실제 플랫폼 실행, 양 테마 캡처, 조작 자동 실행, PyInstaller 결과 실행, F13 빌드 스크립트 실행. 네이티브 메뉴·파일 대화상자·Finder 드래그는 확인하지 못하며 릴리스 노트에 밝힌다. [U] (D063)
- 의존성 취약점 검사: 릴리스 빌드 전 `pip-audit -r requirements.txt` 수동 실행. lock 파일 없음. [U][AI] (D054)
- 버전 관리 (커밋 단위, 메시지 형식): 의미 단위마다 커밋, Conventional Commits, 신원 metapbl / ggoyong2@gmail.com. [X] 브랜치는 main 하나. [U] (D030)

## 7. 미결
→ `docs/discovery/OPEN.md`

## 8. 변경 이력
| 날짜 | 변경 | 근거 |
|---|---|---|
| 2026-10-24 | adopt: 기존 CLAUDE.md·README·코드에서 초안 역추출 | Q001~Q022 |
| 2026-10-25 | 질의응답 반영, PRD 검사 보완 | Q023~Q043, D026~D046 |
| 2026-10-25 | 구현 반영: peak 허용 오차(§1), F6 GUI 확인 시점에 Gain 버튼 추가 | Q046~Q048, D048~D050, 실기기 확인 |
| 2026-10-29 | 보안 정책 추가 (§2.6, §6, `docs/SECURITY_POLICY.md`) | Q049, D051~D056 |
| 2026-11-05 | 1.0 범위: F7 테마와 UX, macOS 러너 검증, 1.0.0 릴리스 (§2.1, §3, §4, §6) | Q050, Q051, D057~D063 |
| 2026-11-05 | F7에 로그 창 수정 추가 | Q055, D066 |
| 2026-11-09 | F7에 로그 기본 경로·분석 로그·기본 창 크기 추가 | Q056, D067~D070 |
| 2026-11-10 | 1.1 범위: CLI `-p` 수정, F8 원본 GUI 옵션, 1.1.0 릴리스 (§2.1, §3). discover 결과가 저장되지 않아 사용자 승인으로 직접 수정 | Q057, D071~D074 |
| 2026-11-11 | F8 Re-calculate를 Tags 하위 메뉴에서 Options 바로 아래로 (§3). 사용자 승인으로 직접 수정 | D075 |
| 2026-11-11 | F7 분석 로그를 행당 한 번으로 (§3). 사용자 승인으로 직접 수정 | D076 |
| 2026-11-20 | metarche upgrade U6: 응답 끝 검사 항목 추가 (§6, 명령 없음). 사용자 승인으로 직접 수정 | upgrade U6 |
| 2026-11-20 | 1.2 범위: F9 GUI 6개 언어, README 6개 언어·표준 구성, 1.2.0 릴리스 (§2.1, §3, §5). F6 링크 대상 대체 | Q058~Q060, D077~D089 |
| 2026-11-20 | F9 보존 용어에서 '컬럼 약어'를 빼고 머리글 번역 (§3). 사용자 승인으로 직접 수정 | Q063, D091 |
| 2026-11-23 | README 스크린샷 작업 추가: 생성 스크립트, 6개 언어 Screenshots 절, 릴리스 없음 (§2.1, §5) | Q064~Q065, D096~D098 |
| 2026-11-23 | 1.3 범위: F10 Constant Gain·Max No-clip GUI·steps==0 건너뛰기, 1.3.0 릴리스 (§2.1, §2.3, §3 F8·F10). scipy 제거는 그 뒤 | Q067~Q070, D100~D106 |
| 2026-11-23 | F10 steps==0 건너뛰기를 원본 GUI 조건(태그에서 읽은 값만)으로 (§3). 사용자 승인으로 직접 수정 | Q071, D107 |
| 2026-11-24 | 1.3.1 버그 수정 작업 추가 (§2.1). 명세 검토 지적, 사용자 승인으로 직접 수정 | Q073, D109 |
| 2026-11-24 | 1.4 범위: F11 창 폭·머리글·선택·언어, 1.4.0 릴리스 (§2.1, §3) | Q074, D110~D114 |
| 2026-11-24 | F11 머리글을 1안(모든 머리글 두 줄·좁은 컬럼·Path\File 300)으로, 시안 확정 (§3) | Q075, D115 |
| 2026-11-25 | 1.4.1: F11 창 넓히기 문구·언어 변경, 선택 메뉴 작업 중 끄기·시작 포커스 (§2.1, §3). 명세 검토 지적, 사용자 승인으로 직접 수정 | Q076, D117 |
| 2026-11-25 | 1.5 범위: scipy 제거(numpy 블록 IIR, scipy는 개발 의존성), 1.5.0 릴리스 (§2.1, §2.3, §4, §6) | Q077, D118~D121 |
| 2026-12-02 | 1.6 범위: Arche 2.0.0 테마·고대비, 빈 목록 안내 muted, README 스크린샷 -v6, 1.6.0 릴리스 (§2.1, §3 F7, §4) | Q079, D123~D126 |
| 2026-12-07 | §6 테스트 수치 갱신(139건·약 3분 → 283건·약 1분). 사용자 승인으로 직접 수정 | - |
| 2026-12-22 | 1.7 범위: 도움말 창·F1, 메뉴 툴팁, 1.7.0 릴리스 (§2.1, §3 F12). §6 테스트 수치 285건 | Q080, D128~D131 |
| 2026-12-22 | F12 도움말 내용을 절반 정도로 줄임(제목 6개). 실제 창을 보며 정함, 사용자 승인 | Q081, D132 |
| 2026-12-22 | F12를 주제별 도움말로 바꿈. 문구·배치는 PRD에서 빼고 두 스킬의 표준을 따름, AI 번역 표시 위치 정함. 사용자 승인 | Q082, D133, D134 |
| 2026-12-22 | F12 주제를 12개로 늘리고 설명을 보강, 세로 스크롤 없음. 사용자 승인 | Q083, D135 |
| 2026-12-23 | F12 도움말 단축키를 macOS에서는 Cmd+?로 (§3). 사용자 승인으로 직접 수정 | Q084, D136 |
| 2026-12-23 | 위 변경을 되돌리고 macOS에서도 F1로 엶. Shift+Cmd+/는 Help 메뉴를 펼침(시스템 단축키라 앱이 받을 수 없음, macOS 13에서 확인) (§3) | Q085, D137 |
| 2026-12-24 | 1.7.2 범위: F13 macOS 앱 직접 빌드, README 안내, 1.7.2 릴리스 (§2.1, §3, §5, §6). 보안 정책 §1·§2·§4·§8에 빌드 스크립트 추가 | Q087~Q089, D139~D143 |
| 2026-12-24 | F13 지원 버전을 macOS 13 이상에서 15 이상으로 (§3, §5). macOS 13을 더는 확인할 수 없음, 사용자 승인으로 직접 수정 | Q090, Q091, D144 |
| 2026-12-24 | F13에 `/Applications`에 쓸 수 없을 때의 설치 위치를 적음 (§3). 이미 있던 동작, 사용자 승인으로 직접 수정 | D149 |
