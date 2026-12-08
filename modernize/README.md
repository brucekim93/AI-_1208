# 레거시 현대화 챌린지 — bakerydemo 2022 → Wagtail 8.1 · Django 6 · Python 3.12

## 결론

2022년에 멈춘 Wagtail 공식 예제 사이트(bakerydemo, 태그 `legacy-start`)를 현행 판으로 올리기 위한 **1~3부 산출물**이다. 1부에서 요청을 정리하고, 2부에서 지킬 기능과 차이 분석을 하고 풀 문제를 골랐다. 3부에서는 하네스(CLAUDE.md · 권한 · 스킬 · 검증 기준)를 만들었다. 4부(기능 고정 · 한 번에 올리기)는 아직 하지 않았다 — 앱 코드 · 가상환경 · DB는 원본 그대로다.

## 현재 상황 → 목표

| 구성 | 지금 | 목표 | 상태 |
|---|---|---|---|
| Python | 3.10.22 | 3.12 | Wagtail 8.1은 3.11 이상, Django 6은 3.12 이상을 요구한다 |
| Django | 4.0.10 | 6.x | `requirements/base.txt`가 `<4.1`로 묶는다 |
| Wagtail | 2.16.3 | 8.1 | 2.16이 Django `<4.1` · Pillow `<10`으로 묶는다 |
| 테스트 | 0개 | 지킬 기능 40줄마다 하나 | 4부에서 만든다 |

셋 중 하나만 먼저 올릴 수 없다(Wagtail 공식 「Upgrading Wagtail」 지원 표로 확인).

## 분석에서 찾은 것

- **새 판에서는 앱이 시작하지 못한다** — Wagtail 5.0 · 6.0에서 없어진 모듈을 13곳에서 import한다(`wagtail.core`, `edit_handlers`와 옛 패널, `wagtail.search.models.Query`, `wagtail.contrib.modeladmin`).
- **`wagtailfontawesome`이 깨진다** — 없어진 `wagtail.core`와 `pkg_resources`를 import한다. 모든 화면의 `<head>`가 이 패키지를 부르므로, 그냥 빼면 모든 화면이 오류가 나고 바닥글 · 빵 부스러기 아이콘도 사라진다.
- **본문 저장 형식이 바뀐다** — StreamField 본문이 text 칸에서 JSON 칸으로 바뀐다(모든 페이지 31개).
- **데이터가 사라질 수 있다** — 검색어 기록 3건과 일별 횟수 3건은 새 자리로 옮겨지는 동안 지워질 수 있어, 올리기 전에 빼 두었다가 다시 넣는다.
- **원본 버그(⚑)도 지킨다** — 화 · 목요일에는 매장이 늘 「closed」로 나온다(코드는 요일을 `TUE` · `THU`로 만들고 DB에는 `TUES` · `THUR`가 저장돼 있다). 태그 화면의 글 순서, 한 쪽뿐인 빵 목록의 쪽 번호 등도 원본 동작 그대로 지킨다.
- 기대값은 DB 복사본을 원본 판으로 렌더링해 얻었다(화면 · API · 데이터 수). 기준값은 페이지 31 · 이미지 37 · API `total_count` 30이다.

## 풀 문제 (`notes/problems.md`)

| 번호 | 문제 | 묶음 |
|---|---|---|
| 0 | 테스트 0개 — 기능을 지켜 줄 것이 없다 | 가장 먼저(4부 기능 고정) |
| 1 ~ 4 | 목표 판 설치 · 없어진 모듈 · Font Awesome · 본문 변환 | 한 번에 올리는 묶음 |
| 5 · 6 | 검색어 기록 이동 · 실제 DB 마이그레이션과 검색 색인 | 실제 DB 올릴 때 |
| 7 ~ 10 | 블로그 태그 · 검색 결과 순서 · API 응답 키 · 시각 · 지역화 출력 | 테스트가 지킨다 |

올리기를 막지도 깨지지도 않는 줄(jQuery · bootstrap.js, IE8 지원 스크립트, 관리 화면 아이콘 등)은 「올리지 않은 줄」로 이유와 함께 모았다.

## 하네스

- `CLAUDE.md` — 목표 · 실행 명령(`.venv` 원본 / `.venv312` 올린 판) · 폴더 규칙 · 공통 규칙(한 번에 올린다, 테스트가 실패하면 테스트와 기대값은 두고 멈춘다, 커밋은 사람이 한다) · 보고 틀
- `.claude/settings.json` — allow(git 조회 · 테스트 · 점검) · ask(의존성 파일 · 설치 · 가상환경 · 실제 DB 마이그레이션) · deny(기대값 · 검증 기준 · 원본 `.venv` · git commit/tag/push/reset/clean). Bash와 PowerShell 두 벌로 넣었다
- 스킬 — 모듈에서 가져와 이 저장소에 맞게 바꾼 넷(`analyze-cause` · `feature-tests` · `fix-issue` · `review-diff`)과 공개 스킬 `upgrade-wagtail`(원본 그대로 복사)
- `harness/CONTRACT.md` — 목표 · 유지할 기능 K1~K40 · 완료 기준 넷 · 변경 범위 · 하네스 점검. 점검에서 찾은 구멍 다섯(명령으로 기대값을 쓰는 길, 서버를 쓰기만 해도 실제 DB의 검색어 · 문의 기록이 늘어나는 것 등)은 고치지 않고 막을 규칙만 제안했다

## 파일 안내

| 교안 단계 | 파일 |
|---|---|
| 1부 요청 | `notes/request.md` |
| 2부 지킬 기능 | `notes/keep.md` |
| 2부 차이 분석 | `notes/gap.md` |
| 2부 문제 고르기 | `notes/problems.md` |
| 3부 CLAUDE.md | `CLAUDE.md` |
| 3부 권한 파일 | `.claude/settings.json`, `.claude/settings.local.json` |
| 3부 스킬 | `.claude/skills/*/SKILL.md` |
| 3부 검증 기준 · 하네스 점검 | `harness/CONTRACT.md` |

경로는 실습 저장소(`lab\modernize\bakerydemo`) 기준 상대 경로다. 다음 단계는 4부 기능 고정(`/feature-tests`) → `tests-baseline` 태그 → `.venv312`로 한 번에 올리기다.
