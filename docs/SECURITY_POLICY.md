# 보안 정책 — Gain dB (GaindB)

Status: approved (2026-12-24) | 수준: 기본 | 갱신: 2026-12-24
<!-- PRD와 함께 승인한다. 바꾸려면 PRD 변경 절차(discover.md §7)를 따른다. -->
<!-- 작성 기준은 metarche references/security.md. 항목 끝에 출처 [U]·[X]·[AI]와 근거 D###. -->

## 1. 범위
- 수준과 이유: 기본. 로컬 단일 사용자 도구(CLI·GUI)로 계정·서버가 없고 앱은 네트워크를 쓰지 않는다(PRD §5). macOS 빌드 스크립트(PRD F13)만 설치할 때 인터넷에서 받는다. 그래서 비밀값·외부 입력·의존성만 다룬다. [U] (D051)
- 서비스 지역·적용 규제: 해당 없음. 개인 데이터를 수집·전송하지 않는다. [U] (D052)
- 이 정책이 다루지 않는 것: 인증·권한·세션·웹 보안(해당 구성요소 없음), ffmpeg 자체의 취약점(사용자가 설치·갱신), 사용자 PC의 다른 계정이 이미 관리자 권한을 가진 경우. [AI]

## 2. 구성요소와 신뢰 경계
| 구성요소 | 배포 위치 | 인터넷 노출 | 들어오는 입력 | 이 경계의 통제 |
|---|---|---|---|---|
| CLI (`gaindb_cli.py`) | 사용자 PC (소스 실행) | 아니오 | 명령줄 인자, MP3 파일 | 인자 검증, 파일별 오류 후 계속 [X] |
| GUI (`gui/`) | 사용자 PC (Windows exe onedir, macOS는 직접 빌드한 앱 또는 소스) | 아니오 | 사용자 조작, MP3 파일, 드래그한 폴더 | 코어와 같은 검증 [X] |
| 코어 (`gaindb/`) | CLI·GUI 안 | 아니오 | MP3 바이트(프레임·태그) | 신뢰하지 않는 입력으로 파싱한다 (§4) [AI] |
| ffmpeg / ffprobe (외부 프로그램) | 사용자가 설치 | 아니오 | 코어가 넘기는 파일 경로 | PATH → 후보 폴더 순서로 찾음(PRD F6). 출력은 신뢰하지 않는 입력 [X][AI] |
| macOS 빌드 스크립트 (PRD F13) | 사용자 Mac (설치·갱신 때만) | 아니오 (밖으로 받기만) | GitHub·python.org·evermeet.cx·Homebrew·PyPI에서 받는 파일 | HTTPS, 서명·SHA-256 확인 (§4) [AI] (D143) |

알려진 위험 (수용): Windows 후보 폴더 `C:\ffmpeg\bin`은 C:\ 상속 ACL(Authenticated Users 수정) 때문에 로컬 사용자 누구나 만들고 바꿀 수 있다. PATH에 ffmpeg가 없을 때만 쓰이고 단일 사용자 PC가 기준이라 그대로 둔다. 여러 사람이 쓰는 PC면 ffmpeg를 PATH에 두도록 안내한다. [U][X] (D053, 2026-10-29 `icacls C:\` 확인)

## 3. 데이터 분류
| 데이터 | 등급 | 저장 위치 | 저장 보호 | 전송 | 로그·화면 | 보존 기간 | 규제 |
|---|---|---|---|---|---|---|---|
| 사용자 MP3 파일·태그 | 내부 | 사용자가 고른 위치 | 운영체제 권한 | 없음 | 경로·수치 표시 | 사용자가 관리 | 없음 |
| GUI 로그 3종 (파일 경로, dB, 오류) | 내부 (경로에 OS 사용자 이름이 들어갈 수 있음) | 사용자가 켜고 위치를 정한 경우만 [X] (gui/logging.py) | 운영체제 권한 | 없음 | 제한 없음 | 사용자가 지움 | 없음 |
| GUI 설정 (언어, 창·컬럼, 트레이) | 내부 | QSettings ("GaindB") [X] | 운영체제 권한 | 없음 | - | 사용자가 지움 | 없음 |

인증정보·민감·고위험 등급 데이터는 다루지 않는다. 새로 다루게 되면 PRD 변경 절차로 이 정책부터 고친다. [AI]

## 4. 외부 입력 규칙
- MP3 파일은 깨졌거나 악의적일 수 있다고 본다. 파싱 실패는 그 파일만 오류로 끝낸다. [AI]
- 게인 적용과 ID3v2 태그 쓰기는 같은 폴더의 임시 파일에 쓴 뒤 교체한다 (`gaindb/writer.py`의 `replace_contents`, D146). APE 태그는 파일 끝만 제자리에서 고친다. 취소 후 무결성은 수동 회귀로 확인한다 (PRD §6). [X]
- 외부 프로그램은 인자 배열로 실행하고 `shell=True`나 문자열 이어 붙이기를 쓰지 않는다 (`gaindb/decode.py`, `gui/main_window.py`). [X]
- macOS 빌드 스크립트: 모두 HTTPS로 받는다. 직접 받는 설치 파일과 프로그램은 서명(python.org)이나 고정한 SHA-256(evermeet.cx)이 맞을 때만 설치한다. 함수로 감싸 끝까지 받은 뒤에만 실행되게 한다. 관리자 권한은 Python 설치와 `/usr/local/bin`에 넣을 때만 쓴다. GainDB 소스는 GitHub, Homebrew와 PyPI 패키지는 각 도구의 확인에 맡긴다. [AI] (D143)
- ffmpeg·ffprobe의 실패·빈 출력은 DecodeError로 그 파일만 실패시킨다 (`gaindb/decode.py`). [X] (PRD F6)

## 5. 서버 규칙
해당 없음 (서버 없음). [U] (D051)

## 6. 암호화
해당 없음 (암호화·서명으로 보호하는 데이터 없음). 무손실 판정의 SHA-256은 보안 용도가 아니다. [X]

## 7. 비밀값
| 이름 | 쓰는 곳 | 보관 (개발 / 운영) | 노출 시 교체 방법 |
|---|---|---|---|
| GitHub 인증 (gh CLI) | `gh release`로 배포물 게시 | 개발 PC의 gh 자격 저장소 / 없음. 저장소에 커밋하지 않는다 | `gh auth logout` 후 GitHub에서 토큰 폐기, 재로그인 [AI] |

런타임 비밀값은 없다. `.env`·`*.pem`·`*.key`는 저장소에 두지 않는다. [X][AI]

## 8. 의존성
- 취약점 검사 명령: 릴리스 빌드(`build_release.ps1`) 전 `pip-audit -r requirements.txt`를 수동 실행. 취약점이 나오면 릴리스 전에 판단한다. [U][AI] (D054)
- lock 파일: 두지 않는다. `requirements.txt`·`pyproject.toml`의 하한 범위(`>=`)만 둔다. [U][X] (D054)
- macOS 빌드 스크립트의 PyInstaller와 evermeet.cx ffmpeg는 버전을 고정한다. ffmpeg 버전을 올릴 때 SHA-256도 함께 바꾼다. [AI] (D143)

## 9. 사고 대응
- 연락·결정할 사람: 사용자 본인 (metapbl). [U] (D056)
- 절차: security.md §7 기본 절차를 따른다. [U] (D056)

## 10. Claude Code 적용
- deny 규칙: `Read(.env)`, `Read(.env.*)`, `Read(!.env.example)`, `Read(*.pem)`, `Read(*.key)` (`.claude/settings.json`). [X]
- security-guidance 플러그인: 미사용 (인증·서버 코드 없음). [U] (D055)
- 편집 때 보안 검사: 없음. `.py` 편집 때는 `py_compile`만 돈다(D040). [X]
