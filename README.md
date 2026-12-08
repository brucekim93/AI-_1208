# Claude Code 통합 모듈 실습 산출물 요약

| 폴더 | 문제 | 결과 |
|---|---|---|
| [문제1](문제1/) | 상품 목록이 점점 느려진다 (N+1 쿼리) | 쿼리 3,002 → 3, 응답 약 4.9초 → 0.26초 |
| [문제2](문제2/) | 골드 회원 금액이 화면마다 다르다 | 설정을 따르는 화면 2/5 → 5/5 |
| [문제3](문제3/) | 받으면 안 되는 픽업 예약이 들어온다 | 규칙과 같은 결과 2/5 → 5/5 |

워크플로: 문제 식별 → 재현 → 원인 · 범위 → 기능 중심 테스트(베이스라인) → 수정 → 전후 비교.
`check.py all` 세 문제 모두 통과, `check.py harness` 10/10.

각 폴더의 파일 경로는 실습 앱(`app/`) 기준이다. 실습 앱 · 데이터는 강의용 가상 자료이고, 세 문제는 강의용으로 일부러 넣은 구조다.

# 종합 실습 — 레거시 현대화 챌린지

| 폴더 | 과제 | 결과 |
|---|---|---|
| [modernize](modernize/) | 2022년에 멈춘 Wagtail 예제 사이트 bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다 | 1~3부 완료: 지킬 기능 40줄 · 차이 분석 31줄 · 풀 문제 11개 · 하네스(CLAUDE.md · 권한 · 스킬 5 · 검증 기준). 4부(테스트 · 올리기)는 아직 하지 않았다 |

워크플로: 요청 정리 → 지킬 기능 · 차이 분석 → 풀 문제 고르기 → 하네스 설계(CLAUDE.md · 권한 · 스킬 · 검증 기준) → (4부) 기능 고정 → 한 번에 올리기 → 완료 확인.
앱 코드 · 가상환경 · DB는 아직 원본 그대로다.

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
- **본문 저장 형식이 바뀐다** — StreamField 본문이 text 칸에서 JSON 칸으로 바뀐다(페이지 31개).
- **데이터가 사라질 수 있다** — 검색어 기록 3건과 일별 횟수 3건은 새 자리로 옮겨지는 동안 지워질 수 있어, 올리기 전에 빼 두었다가 다시 넣는다.
- **원본 버그(⚑)도 지킨다** — 화 · 목요일에는 매장이 늘 「closed」로 나온다(코드는 요일을 `TUE` · `THU`로 만들고 DB에는 `TUES` · `THUR`가 저장돼 있다). 태그 화면의 글 순서, 한 쪽뿐인 빵 목록의 쪽 번호 등도 원본 동작 그대로 지킨다.
- 기대값은 DB 복사본을 원본 판으로 렌더링해 얻었다(화면 · API · 데이터 수). 기준값: 페이지 31 · 이미지 37 · API `total_count` 30.

## 풀 문제 (`modernize/notes/problems.md`)

| 번호 | 문제 | 묶음 |
|---|---|---|
| 0 | 테스트 0개 — 기능을 지켜 줄 것이 없다 | 가장 먼저(4부 기능 고정) |
| 1 ~ 4 | 목표 판 설치 · 없어진 모듈 · Font Awesome · 본문 변환 | 한 번에 올리는 묶음 |
| 5 · 6 | 검색어 기록 이동 · 실제 DB 마이그레이션과 검색 색인 | 실제 DB 올릴 때 |
| 7 ~ 10 | 블로그 태그 · 검색 결과 순서 · API 응답 키 · 시각 · 지역화 출력 | 테스트가 지킨다 |

올리기를 막지도 깨지지도 않는 줄(jQuery · bootstrap.js, IE8 지원 스크립트, 관리 화면 아이콘 등)은 「올리지 않은 줄」로 이유와 함께 모았다.

## 하네스

- `CLAUDE.md` — 목표 · 실행 명령(`.venv` 원본 / `.venv312` 올린 판) · 폴더 규칙 · 공통 규칙(한 번에 올린다, 테스트가 실패하면 테스트와 기대값은 두고 멈춘다, 커밋은 사람이 한다) · 보고 틀
- `.claude/settings.json` — allow(git 조회 · 테스트 · 점검) · ask(의존성 파일 · 설치 · 가상환경 · 실제 DB 마이그레이션) · deny(기대값 · 검증 기준 · 원본 `.venv` · git commit/tag/push/reset/clean), Bash · PowerShell 두 벌
- 스킬 — 모듈에서 가져와 바꾼 넷(`analyze-cause` · `feature-tests` · `fix-issue` · `review-diff`)과 공개 스킬 `upgrade-wagtail`(원본 그대로)
- `harness/CONTRACT.md` — 목표 · 유지할 기능 K1~K40 · 완료 기준 넷 · 변경 범위 · 하네스 점검. 찾은 구멍 다섯(명령으로 기대값을 쓰는 길, 서버를 쓰기만 해도 실제 DB의 검색어 · 문의 기록이 늘어나는 것 등)은 고치지 않고 막을 규칙만 제안했다

## 파일 안내 (`modernize/`)

| 교안 단계 | 파일 |
|---|---|
| 1부 요청 | `notes/request.md` |
| 2부 지킬 기능 · 차이 분석 · 문제 고르기 | `notes/keep.md` · `notes/gap.md` · `notes/problems.md` |
| 3부 CLAUDE.md · 권한 파일 | `CLAUDE.md` · `.claude/settings.json` · `.claude/settings.local.json` |
| 3부 스킬 | `.claude/skills/*/SKILL.md` |
| 3부 검증 기준 · 하네스 점검 | `harness/CONTRACT.md` |

경로는 실습 저장소(`lab\modernize\bakerydemo`) 기준이다. 다음 단계는 4부 기능 고정(`/feature-tests`) → `tests-baseline` 태그 → `.venv312`로 한 번에 올리기다.
