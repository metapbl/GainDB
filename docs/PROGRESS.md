# PROGRESS — Gain dB (GaindB)

## 상태
- 단계: 8 구현 · 활성 계획 없음 (`docs/plans/2026-12-24-v172-macos-build.md` done)
- 버전: 1.7.3 게시 (태그 v1.7.3 = ad0bcfb, zip SHA-256 15e15792…) · 테스트 315건, 약 1분 반 (로컬 OK, skip 6 / CI 3개 OS 초록, run 51709592053 at 4ae3319, macOS는 Intel 15 실행기 D150)
- 갱신: 2026-12-25 · 1.7.2의 F13(macOS 직접 빌드)과 점검 수정, 1.7.3의 회귀 수정(D148·T39)까지 마침. 1.7.2 Release 노트에 1.7.3 안내를 넣음. 그 뒤 테스트 쪽 결함 2건 수정, CI의 macOS를 Intel 실행기로 바꿈(D150), CI의 `actions/*`를 Node.js 24용으로 올림(ed1aa60). `macos-gui.yml`과 캡처 스크립트를 고쳐 Apple Silicon 실행기에서 끝까지 통과(run 51709591463 at 4ae3319)

## 다음 할 일
- 대기: 정해진 작업 없음. 새 범위는 사용자가 정한다
- 코어(`gaindb/`)를 바꾸면 AVD 동기화를 알린다(D012). 지금 AVD 사본은 v1.7.3과 같음(AVD 9b32789, push함. AVD 릴리스에는 아직 없음)
- 릴리스 빌드 전에 PATH에서 Ultimate Vocal Remover 폴더를 뺀다. 1.7.2 첫 빌드에 DLL 40개가 섞였다(T28)
- 릴리스 전에 `macos-build.yml`을 수동으로 돌린다. push 때 도는 CI는 Apple Silicon을 시험하지 않는다(D150)

## 참고
- 참고: 1.7.2로 잘못된 파일은 Undo하면 음량이 틀어지므로 태그를 지우고 다시 분석해 적용한다(CLI와 창에서 확인, 1.7.3 노트에 적음)
- 참고: 테마는 Arche 2.1.3(2026-12-24 갱신, 앱에서 직접 고친 곳 없음, Windows 라이트·다크 창 캡처가 2.0.3과 같음. macOS에서 꺼진 글자가 검게 나오던 것이 회색으로 바뀜, macOS 26 가상 머신에서 꺼진 버튼 글자가 회색인 것을 확인(다크). 1.7.2에는 없고 1.7.3에 들어감. `gui/theme.py` 하나, 아이콘은 실행 중 임시 폴더에 그림). `apply_theme` 전에 색을 물으면 KeyError라 GUI 테스트는 `tests._support.gui_app()`을 쓴다. offscreen에서는 다크가 칠해지지 않는다
- 참고: 1.4.0을 처음 실행하면 창 크기·위치·최대화 상태·컬럼 폭이 한 번 초기화됨(`_LAYOUT_VERSION` 2, D116). 정렬·옵션·언어는 유지
- 참고: GUI 테스트는 Windows 오프스크린(상자 글꼴)과 Linux·macOS 오프스크린(실제 글꼴)에서 폭이 다르다. 글꼴 폭에 기대는 테스트는 전제를 직접 만든다 (T24)
- 참고: README 스크린샷은 주 창이 바뀌면 AGENTS.md 명령으로 다시 만들고, 내용이 바뀌면 파일 이름 버전(-v4 등)을 올린다 (D098·D099). 스크립트는 전용 설정 이름을 써서 사용자 설정과 무관. 생성 중 `M:` 드라이브가 잠시 보임
- 참고: 중·일·스페인·러시아어 번역의 원어민 검수는 할 수 없다(검수자 없음, D138). 할 일이나 확인 대기에 넣지 않는다. 검수 안 된 AI 번역 상태로 둔다
- 참고: 이 PC(한국어 Windows)에서 중·일 화면과 표·머리글은 한국어 글꼴로 대체 표시되고 `\`가 `₩`로 보임 (D089)
- 참고: 로컬 `_local/mp3gain/src/mp3gain.exe`는 DLL이 없어 실행 불가(0xC0000135). 원본 대조는 CI에서만
- 참고: 직접 확인할 수 있는 Mac은 Intel macOS 26 가상 머신 하나, 나머지는 GitHub 실행기(D145). Apple Silicon 실행기는 자주 못 받고, macos-26-intel은 창이 늦게 뜨거나 연결이 끊긴다(T33). 앱 오류와 구분한다

## 미해결
- 게시본 1.7.3의 macOS 빌드 시험(run 51598583083): 15-intel 통과, 26-intel은 연결 끊김, Apple Silicon 2종은 실행기를 못 받음. 같은 코드는 run 51589545112에서 4종 통과, Intel 26은 사용자가 게시본으로 확인
- `actions/*`를 올린 뒤의 macOS 빌드 시험(run 51699318792 at 59f4e4e): 15·15-intel·26 통과. 26-intel은 600초 안에 창이 안 뜸. GainDB 설치 전에도 러너의 아이콘 서비스가 60초 동안 답하지 않아 러너 문제로 본다(T33). 새 버전에서 캐시를 새로 저장하는 경우는 확인 안 함
- CI의 Intel 실행기는 임시 방법이다(D150). Homebrew는 Intel 지원을 끝냈고 GitHub는 2027년에 Intel 실행기를 없앤다고 한다(Homebrew 안내). 그 전에 Apple Silicon으로 되돌린다

## 확인 대기 (사람만 확인 가능)
- Linux 실제 화면: 도움말 창과 단축키를 눌러 본 기록 없음(미확인). CI의 offscreen 테스트만 통과. 기기가 생기면 확인
- 빌드 스크립트의 "If you closed that window…" 안내(18759a0): Apple 도구가 없는 Mac에서 실제로 나오는지 못 봄
<!-- head:end — 이 줄 위(40줄 이내)만 자동 주입된다. 갱신은 이 위만 고친다. -->

## 완료 기록
<!-- 한 줄씩: YYYY-MM-DD 무엇을 (커밋 hash). 50줄을 넘으면 docs/history/로 옮긴다. -->
- ~2026-08 1~8단계 완료: 프레임 파서·writer, ReplayGain 분석, ffmpeg 디코드, APE/ID3 태그, CLI, 전 샘플레이트, 라이선스 검토, GUI (이관 이전, 세부는 `git show 7957ae1:docs/legacy/CLAUDE.md` 10.2)
- 테스트 fixture 합성 전환 (43d9b4e) · tests 저작권 감사 (1ad8015~dfabadf)
- README(en/ko)·pyproject·requirements (ccc2cf1) · SPDX 헤더 (faeb9e4)
- 0.5.0 승격 (3615722) · M3G_ERR_→ID3_ERR_ (c04ee35) · 버전 단일 출처 (bc8707a) · About 다이얼로그 (af750f8)
- exe 빌드 레시피·라이선스 동봉 (2bcbdb3, aa68563) · exe 콘솔 깜빡임 수정 (94bed9f)
- 2026-08 Apache-2.0 → LGPL-2.1-or-later 전환 (3dd1a72) · 0.5.1 (4b9abb4)
- 2026-10-25 metarche 이관·venv 재생성 (7957ae1) · 서술 정리 (78eb02f)
- 2026-10-25 F6 ffmpeg 찾기 (bda35e8~4ca74e6) · GUI Gain 버튼 확인 (7a62dae) · stdin 가로채기 수정 (dd4c421)
- 2026-10-25 mp3gain·GUI 대조 테스트 (2c9ea54, 403ceb0, 01234bf) · CI 3개 OS (b65e07c)
- 2026-10-25 v0.6.0 Release (97f4c31, 태그 6811d44) — 계획 2026-10-25-v060-release done
- 2026-11-05 metarche upgrade U1~U4 (42186ef) · 보안 정책 D051~D056 (153b096) · pip-audit 도입 (9d604d9)
- 2026-11-10 v1.0.0 Release: Graphite/Paper 테마·UX 개선·로그 기본 경로 (태그 a386935) — 계획 2026-11-05-v100-theme-ux done
- 2026-11-11 v1.1.0 Release: CLI -p 수정 (2e1e609), GUI 옵션 3개 (34bceaf, 506037d, 8effe42), 테마 1.4.0~1.4.3 (태그 4afa542) — 계획 2026-11-10-v110-original-options done
- 2026-11-11 AVD 사본 1.1.0 동기화 확인 (AVD d6bc06c) · v1.1.1 Release: Re-calculate 메뉴 이동 (64cea24, 태그 71e4901) · AVD 사본 1.1.1 동기화 확인 (AVD 94418c2)
- 2026-11-11 원본 D067 확인(두 번 분석해도 로그 한 줄) → 분석 로그 행당 한 번 (c86784e, D076) · v1.1.2 Release (태그 9a6adaf) · 1.1.2 exe 사용자 확인 · AVD 사본 1.1.2 동기화 확인 (AVD 3278b23)
- 2026-11-20 metarche upgrade U8·U1·U6·U7 (824e874) · PRD 1.2 변경 승인 (fd91a87) · 계획 (6eef201)
- 2026-11-21 1.2 작업 1~7: 언어 표·번역 검사 (f2bb9d9) · 로케일 규칙·메뉴 (b049a58) · zh_CN (d578764) · ja (26a213a) · es (e5b97f7) · ru (47e2948) · 6개 언어 가로 스크롤 테스트 (ca5719a)
- 2026-11-21~23 1.2 작업 8~12: README 6개 언어 (5440e03, d61807e) · 1.2.0 버전·노트 (68d9437) · 빌드 (792d40b) · F9 테스트 보강 (cbb07b7, 1b15441) · v1.2.0 Release (태그 9f2cbbe)
- 2026-11-23 README 스크린샷: PRD 변경 (dc14d79) · 계획 (f188238) · 생성 스크립트 (fb257a3) · 6개 언어 절 (9759e43) · 실제 경로·-v2 (5526e3c) · 함정 T19 (aaa4e58)
- 2026-11-23~24 1.3: PRD 변경·계획 (b289ca4, 98f9382) · steps==0 건너뛰기 (1eec000, 988eb68) · api 진입점 (c4020af) · CLI `-x` 태그 수정 (c61c233, D108·T22) · Constant Gain GUI (e672880) · Maximizing·컬럼 (77b9742) · Max No-clip 적용 (fc5db35) · v1.3.0 Release (태그 6215ffd)
- 2026-11-24 1.3.1: 명세 검토 → 진폭 갱신 버그 수정 (fc5d1fc, D109·T23) · v1.3.1 Release (태그 cac4261) · 사용자 exe 실제 파일 확인
- 2026-11-24~25 1.4: PRD 변경·시안 확정 (6e31d72, Q075) · 줄바꿈 함수 (61cf034) · 두 줄 머리글·좁은 폭 (44335f5) · 잘림 수정 (e96d382) · Maximizing 창 넓히기 (093828c) · 선택 메뉴 (bebedc1) · System default (5697ffa) · README·스크린샷 -v3·스크립트 설정 분리 (4d0479b) · v1.4.0 Release (태그 cff5fc1)
- 2026-11-25 1.4.1: 명세 검토 지적 6건 (d11d634, D117) · CI 테스트 전제 수정 (040ac5b, 6b38b4d, 51a0086, T24) · v1.4.1 Release (태그 51a0086) · Designarche 테마 최신 확인
- 2026-11-25 1.5: PRD 변경·계획 (082e873, Q077·D118~D121) · scipy 대조 테스트 (b9e58d2) · numpy 블록 IIR (6896731) · 속도 최적화·측정 (5a68ae6, Q078) · requirements-dev.txt (4d9bc6e) · 문서·1.5.0 (8c3cca0) · 빌드·exe 확인 (e0a4488) · v1.5.0 Release (태그 e0a4488)
- 2026-11-25 1.5.1: 명세 검토 → NOTICE·About SciPy 고지 제거 (31d0f61) · 버전·노트 (7a01aa4) · v1.5.1 Release (태그 b7f470c) — 계획 2026-11-25-v150-remove-scipy done (d0b5ed2)
- 2026-11-25 1.5.2: Designarche 화면 점검 반영 (87e3267, 45a0b52) · 버전·노트 (b1b346f) · v1.5.2 Release (태그 b1b346f, zip 65665438 bytes)
- 2026-12-02 1.6: PRD 변경·계획 (7331cf5, Q079·D123~D126) · Arche 2.0.0 (de70ef9) · 고대비 메뉴 (91c6aa2) · 번역 (2a05412) · 스크린샷 -v6 (68a8145) · 1.6.0 노트 (26508c0) · Arche 2.0.1 (546191a) · 2.0.2 (94fcb9a) · v1.6.0 Release (태그 e9c3b07)
- 2026-12-03 Arche 2.0.3 코드 갱신 (a8c3f75, 기록 98eeaf1·1f72217)
- 2026-12-07 1.6.0 남은 화면 확인 기록: 고대비 수생·황혼·hover 점 통과, macOS 미확인 (80aa3f2)
- 2026-12-07 PRD §6 테스트 수치 갱신 139건·3분 → 283건·1분 (d136a8c)
- 2026-12-21~22 1.6.1: 깨진 APE 머리 수정 (8f29ac4, D127, Lysync 요청) · 버전·노트 (5d565b6) · v1.6.1 Release (태그 5d565b6)
- 2026-12-22~23 1.7.0: 도움말 창·메뉴 툴팁 (1b67d56, 90db3a4, 17bd5dd) · 버전·노트 (d8a6e05) · v1.7.0 Release (태그 17bd5dd, 기록 976a786)
- 2026-12-23 1.7.1: 도움말 문구 수정 (a2e37d4)·이름 일치 테스트 (93e9a7d)·macOS 도움말 캡처 (dea608f) · 버전·노트 (51eb1b1) · v1.7.1 Release
- 2026-12-23 도움말 단축키: Cmd+? 시도 (c42cf7d, D136) → 시스템 단축키라 동작하지 않아 F1 유지·macOS 도움말 메뉴 등록 (ce2fd5d, D137·T32) · macOS 13 확인 기록 (1ecf7e7, b723f69) · README macOS 13 안내 (0157ecc) · 원어민 검수 불가 (85dfaeb, D138) · Metarche·Designarche·AVD에 전달
- 2026-12-24 1.7.2: PRD F13·보안 정책·계획 (D139~D145) · 빌드 스크립트·`.app`·README 6개 언어 · 저장소 점검 12건과 태그 min/max 수정 (98f5f92, c226c5a, D146·D147, T35~T38) · v1.7.2 Release (태그 ec6ac82)
- 2026-12-24 metarche upgrade U1·U10 (ee53e3b) · Arche 2.1.2 (438d7d9)·2.1.3 (0e54e38)
- 2026-12-24 1.7.3: 1.7.2 회귀 수정 (299da65, D148·T39) · 빌드 스크립트의 앱 교체 (22a2ce5) · 버전·노트 (c0fe096) · v1.7.3 Release (태그 ad0bcfb)
- 2026-12-24 1.7.3 뒤 정리: F13 인수 완료, 사용자 확인 (7420b3a) · Apple 도구 창 안내 (18759a0) · 1.7.2 노트 안내·명세 검토 정리 (83d9fae, D149) · AVD 사본 1.7.3 동기화 (AVD 9b32789) — 계획 2026-12-24-v172-macos-build done
- 2026-12-24 `tests.test_i18n` 단독 실행 실패와 스크린샷 스크립트의 임시 폴더 잔류 수정 (fd8a056)
- 2026-12-25 CI의 macOS 작업을 Intel 실행기로 (f4aa000, D150) · ffmpeg 캐시 (995c25d, a231642, T34) · `actions/*` Node.js 24용으로 (ed1aa60)
- 2026-12-25 GUI 캡처 스크립트가 사용자 설정을 열지 않고 임시 폴더를 남기지 않게 (dcc55bd) · `macos-gui.yml`에 Pillow 추가 (4ae3319) · macOS 빌드 시험 기록 (0e8255f)
- 2026-10-25 metarche 이관: PRD 승인, 결정 46개 기록 (커밋 전)
