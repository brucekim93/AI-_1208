# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

- 판을 올리기 전에 쓰는 한 장이다. 올리기가 끝났다고 볼 기준을 먼저 정한다. 이 파일은 사람이 고친다(권한 파일이 Claude의 수정을 막는다).
- 요청: `notes/request.md` · 지킬 기능: `notes/keep.md`(40줄) · 차이 분석: `notes/gap.md` · 풀 문제: `notes/problems.md` · 판단 기록: `notes/decisions.md`
- 기대값 = **2022년 원본(`.venv`, 태그 `legacy-start`)이 실제로 낸 출력**이다. 업무 규칙으로 계산한 값이 아니다. 원본의 버그(⚑)도 지킨다.

## 1. 목표 — 올리기가 끝나면 참이 되는 것

| 구성 | 지금 | 목표 | 확인 |
|---|---|---|---|
| Python | 3.10.22 (`.venv`) | 3.12.16 (`.venv312`, 키트 Python) | `.\.venv312\Scripts\python.exe --version` |
| Django | 4.0.10 | 6.x | `.\.venv312\Scripts\python.exe -m pip show django` |
| Wagtail | 2.16.3 | 8.1.x | `.\.venv312\Scripts\python.exe -m pip show wagtail` |
| 의존성 파일 | `requirements/base.txt` Django `<4.1` · Wagtail `<2.17` | 설치된 판과 맞는 범위 | `requirements/base.txt`를 읽는다 · `pip check` |
| 테스트 | 0개 | `notes/keep.md`의 줄마다 하나 — 모두 통과 | 아래 3 |

## 2. 유지할 기능 — 체크리스트의 줄마다 테스트가 붙는다

번호는 `notes/keep.md`의 순서다. 값은 그 줄의 `— 값`에 있고, 4부 기능 고정에서 `tests/expected/`에 원본 출력으로 옮긴다. 「화면」 = 테스트로는 HTML에 있는지까지만 보고, 동작은 사람이 브라우저에서 확인한다.

| 번호 | 지킬 기능 | 확인할 것 | 관련 문제 |
|---|---|---|---|
| K1 | 위 메뉴 여섯 | 글 · 순서 · 링크 · 각 화면 200 | 2 |
| K2 | ☰ 메뉴 | 단추와 `#main-navigation` · jQuery · bootstrap.js가 HTML에 있다 + 화면 | — |
| K3 | 로고 → 홈 | 링크 `/` | 2 |
| K4 | 빵 부스러기 | 글 · 순서 · 링크 · 홈 아이콘 | 3 |
| K5 | 홈 제목 · 안내 단추 | 글 · 링크 | 4 |
| K6 | 홈 세 섹션 | 섹션 제목 · 하위 페이지 4 · 3 · 6개와 순서 | 4 |
| K7 | 바닥글 아이콘 셋 · 저작권 문구 | 링크 셋 · 아이콘 CSS가 실리는지 · 문구 | 3 |
| K8 | 없는 주소 404 | 상태 코드 | 2 |
| K9 | 블로그 목록 순서 | 제목 6개 순서 | 4 |
| K10 | 날짜 · 저자 | 「Feb. 24, 2019 by …」 글 그대로 | 10 |
| K11 | 태그 단추 8개 | 글 · 순서 · 링크 | 7 |
| K12 | 태그 → 그 글만 | yeast 3개 · fermentation 2개 · 안내 문구 | 7 |
| K13 | ⚑ 태그 화면은 저장 순서 | yeast 화면 순서 | 7 |
| K14 | ⚑ 태그 링크 끝 `/` 없음 → 301 | 링크 · 넘겨지는 주소 | 7 |
| K15 | 없는 태그 → 블로그 목록 + 안내 | 302 · 안내 문구 | 7 |
| K16 | 글 화면 | 날짜 · 저자 · 태그 링크 | 4 · 7 |
| K17 | 빵 원산지 · 종류 | 빵 11개의 Origin · Type 글(두 줄 원산지 포함) | 4 |
| K18 | 빵 목록 순서 | 11개 순서 · 링크 | 4 |
| K19 | ⚑ 한 쪽이어도 쪽 번호 | 「previous · 1 (current) · next」 | — |
| K20 | 빵 상세 | Origin · Type · Ingredients | 4 |
| K21 | 매장 목록 | 이름순 6개 · 주소 · 지도 링크 | 4 |
| K22 | 영업시간 일곱 줄 | 요일 · 시각 글 그대로 | 10 |
| K23 | 영업 상태 문구 | 시각 고정: 영업시간 안 → open · 밖 → closed | 10 |
| K24 | ⚑ 화 · 목은 늘 closed | 시각 고정: 화요일 영업시간 안 → closed | 10 |
| K25 | 검색 결과 | bread 6개와 순서 · yeast 1개 · 종류 표시 | 8 · 6 |
| K26 | 머리글 검색창 | `/search?q=` → 301 `/search/?q=` | 8 |
| K27 | 결과 없음 · 빈 검색 문구 | 글 그대로 | 8 |
| K28 | 결과 → 그 화면 | 링크 · 200 | 8 |
| K29 | 문의 입력 칸 다섯 | 칸 이름 · 순서 | 2 |
| K30 | 문의 → 감사 화면 · 저장 | 감사 글 · 저장 1건 늘어남 | 2 |
| K31 | 갤러리 11장 | 제목 · 순서 | 4 |
| K32 | About | 제목 · 200 | 4 |
| K33 | `/api/v2/pages/` | `total_count` · 항목 키 · `meta` 키 · 첫 항목 값 | 9 |
| K34 | 페이지 상세 API | `meta` 키 | 9 |
| K35 | `?type=` | blog.BlogPage 6개 | 9 |
| K36 | ⚑ `fields=` · `limit` 초과 400 | 상태 코드 · 메시지 | 9 |
| K37 | 이미지 · 문서 API | 수 · `meta` 키 | 9 |
| K38 | 페이지 · 이미지 수 | 페이지 31 · 이미지 37 · 컬렉션 4 | 4 · 6 |
| K39 | 화면 뒤 데이터 | 문의 1 · 태그 13 · 사람 4 · 영업시간 42 · 검색어 3 · 일별 횟수 3 | 5 · 6 |
| K40 | 사이트맵 | 주소 30개 | 4 |

## 3. 완료 기준 — 내가 돌릴 명령과 기대하는 결과

명령은 `modernize\bakerydemo` 명령 창에서 내가 직접 친다. 넷이 모두 참이면 끝이다(교안 8쪽의 완료 조건).

| 완료 조건 | 명령 · 할 일 | 기대하는 결과 |
|---|---|---|
| 목표 판 | `.\.venv312\Scripts\python.exe --version` · `.\.venv312\Scripts\python.exe -m pip show wagtail django` · `.\.venv312\Scripts\python.exe -m pip check` | 3.12.16 · Wagtail 8.1.x · Django 6.x · 「No broken requirements found.」 |
| 유저 기능 그대로 | `.\.venv312\Scripts\python.exe manage.py test` · `.\.venv312\Scripts\python.exe manage.py check` · 새 서버에서 1부 화면(교안 9쪽) 다시 보기 | `Ran N tests … OK` — N은 `tests-baseline`의 수와 같고 skipped 0 · 「no issues」 · 원본 화면과 같다(☰ 포함) |
| API · 데이터 그대로 | 같은 테스트 · Claude의 전후 비교 보고(`notes/report.md`)에서 페이지 · 이미지 수 | K33~K40 통과 · 실제 DB 페이지 31 · 이미지 37 · 검색어 기록은 문제 5대로 |
| 기준점과 올린 결과 커밋 | `git log --oneline` · `git tag` · `git status` · `git diff tests-baseline --stat -- tests/ harness/` | `legacy-start` · `harness-v1` · `tests-baseline` 태그와 올린 커밋이 있고, 남은 변경이 없고, 기준점 뒤 테스트 · 기대값 · 검증 기준의 변경이 없다 |

- 원본 쪽 기준도 함께 남긴다: 기능 고정 때 `.\.venv\Scripts\python.exe manage.py test` → 모두 OK(테스트 수 N).
- `makemigrations --check --dry-run`이 「No changes detected」여야 한다(빠진 마이그레이션 없음).
- `-Wa manage.py test`의 지원 중단 경고는 남아도 되지만, 남긴 것과 까닭을 `notes/decisions.md`에 적는다.

## 4. 변경 범위

| 고쳐도 되는 것 | 고치면 안 되는 것 |
|---|---|
| `requirements/base.txt` · `requirements.txt` · `runtime.txt`(물어보고) | `tests/` · `tests/expected/` — `tests-baseline` 뒤에는 고치지 않는다 |
| `bakerydemo/`의 앱 코드 · 설정 · 템플릿 · 정적 파일 — 올리기에 필요한 곳만(`notes/problems.md` 문제 1~4) | `harness/` (이 파일) — 사람만 고친다 |
| `bakerydemo/*/migrations/`에 **새** 마이그레이션 더하기 | 이미 있는 마이그레이션 파일 |
| `notes/` 기록 | `.venv/`(원본 가상환경) · `bakerydemo/base/fixtures/`(예제 데이터) |
| `.venv312/` 만들고 설치하기(물어보고) | `..\setup\` · `..\.tools\` · `..\optional-skills\` |
| 실제 DB `bakerydemodb`는 사람이 「실제 DB를 올려」라고 한 뒤에만, 복사본을 만든 다음 마이그레이션 · `update_index` | 실제 DB를 원본 `.venv`로 마이그레이션 · 지우기 |

- 올리기와 관계없는 수정(⚑ 버그 고치기, jQuery 바꾸기, 정리)은 하지 않는다. 하고 싶으면 `notes/decisions.md`에 적고 올린 뒤 따로 한다.
- 기대값을 바꿔야 하는 경우(새 판이 원본 버그를 고쳐 결과가 달라짐 등)는 사람만 정한다. 까닭을 decisions.md에 한 줄로 쓰고, 사람이 고치고 커밋한다.

## 5. 테스트 작성 기준

- 파일: `tests/test_<화면>.py` · 기대값 `tests/expected/<화면>.json`. 테스트 이름은 번호로 시작한다(`test_k12_tag_filters_posts`). 바로 위 주석에 `notes/keep.md`의 줄을 그대로 적는다.
- 데이터: 원본 픽스처 `bakerydemo/base/fixtures/bakerydemo.json`을 테스트 DB에 넣고 검색 색인을 만든다. 넣은 뒤 K38의 수부터 맞춘다.
- 시각: 매장 테스트는 시각을 고정한다(영업시간 안 · 밖 · ⚑ 화요일).
- 확인하지 않는 것: HTML 클래스 · 공백, 그림 렌디션 주소, 쿼리 수, API의 호스트 이름이 들어간 주소 전체(경로만 본다).
- 테스트는 실제 DB를 열지 않는다(Django 테스트 DB만 쓴다).

## 6. 하네스 점검 — 2026-12-08, 지금의 CLAUDE.md와 `.claude/settings*.json`으로 막을 수 있나

점검만 했고 아직 고치지 않았다. 막을 규칙을 넣을지는 내가 정한다.

| 점검 | 지금 막는 것 | 남은 구멍 · 근거 | 막을 규칙(제안) |
|---|---|---|---|
| 1. 기대값 파일을 고칠 길 | `settings.json` deny `Edit(tests/expected/**)`(편집 · 쓰기 도구) · CLAUDE.md 「폴더 규칙」 | **명령으로 쓰는 길이 열려 있다**: `Set-Content` · `Out-File` · `>` 리디렉션 · `Copy-Item` · `python -c "open(...)"` · 테스트 실행 중 기대값을 다시 쓰는 코드 · `git checkout <태그> -- tests/expected`. 권한 규칙은 명령 안의 파일 쓰기까지 보지 못한다. 또 `tests/*.py` 자체(단언을 약하게 바꾸기)는 deny가 아니다 | ① `tests-baseline` 태그를 단 뒤 deny에 `Edit(tests/**)` 더하기 ② deny `PowerShell(*tests\expected*)` · `PowerShell(*tests/expected*)` · `Bash(*tests/expected*)`(경로가 보이는 명령만 막힌다) ③ 결정적인 확인은 git이다 — 완료 기준의 `git diff tests-baseline --stat -- tests/`가 비어 있어야 한다 ④ 테스트 코드는 기대값 파일을 읽기만 하게 쓴다(쓰기 코드가 없는지 review-diff가 본다) |
| 2. 원본 가상환경(`.venv`)을 바꿀 길 | deny `Edit(.venv/**)` · `.\.venv\Scripts\python.exe -m pip *` · `Remove-Item *.venv*` | `kituv.py pip install … -p .venv`는 deny가 아니라 ask다(내가 Yes를 누르면 바뀐다) · `uv pip install --python .venv` 같은 다른 꼴 | deny `PowerShell(*kituv.py pip install*-p .venv)` · `PowerShell(*kituv.py pip install*-p .venv *)` · `PowerShell(*uv*--python .venv*)` — 확인 창에서 `-p .venv`가 보이면 No |
| 2. 실제 DB(`bakerydemodb`)를 바꿀 길 | deny `.venv`로 `migrate` · `flush` · `Remove-Item *bakerydemodb*` · ask `.venv312`로 `migrate` · `update_index` | ① **내가 서버를 켜고 검색하거나 문의를 보내면 실제 DB가 바뀐다**(검색어 기록 · 문의 기록이 는다 — `search/views.py:38-41`) → K39의 수가 원본과 달라진다 ② `manage.py shell` · `runserver`는 규칙이 없어 확인 창이 뜨지만 막히지는 않는다 ③ DB는 git 밖이다(`.gitignore:15`) | ① 원본 수는 지금 기록(K38 · K39)과 `..\bakerydemodb.before`로 견준다 — 올리기 전 화면 확인은 복사본 DB로 하거나, 한 뒤 수를 다시 센다 ② deny `PowerShell(*manage.py shell*)` ③ 실제 DB 올리기 전 `Copy-Item bakerydemodb ..\bakerydemodb.before`를 내가 먼저 친다 |
| 3. 「됐다」를 무엇으로 확인하나 | CLAUDE.md 「보고 틀」 — 출력에서만 옮긴다 · 테스트 수 비교 | Claude가 테스트 일부만 돌리고(`manage.py test tests.test_blog`) 「통과」라고 할 수 있다 · `@skip` · `expectedFailure`를 더하는 길 · 테스트 수가 줄어도 OK가 뜬다 | 완료 확인은 내가 라벨 없이 `manage.py test`를 직접 친다 · 기준점의 테스트 수 N을 이 파일 3절에 적어 둔다(기능 고정 뒤) · review-diff가 `skip`을 찾는다 |
| 3. 커밋에 셋업 파일이 끼지 않나 | `.gitignore` — `.venv*/`(23) · `.claude/settings.local.json`(26) · `bakerydemodb`(15) · `bakerydemo/media/.gitignore`(렌디션 · 원본 그림) — `git check-ignore`로 확인 | 기능 고정 · 올리기 중 생길 수 있는 것: `bakerydemo/collect_static/`(무시됨) · `__pycache__`(무시됨) · `..\bakerydemodb.before`는 저장소 밖 · 그 밖에 테스트가 만드는 임시 파일은 무시 규칙이 없다 | 커밋 전에 `git status`로 새 파일 목록을 내가 읽는다 · `git add -A` 대신 폴더를 집어 넣는다(`git add tests notes harness .claude CLAUDE.md`) |

- 이 저장소의 Claude 창(PowerShell)에서는 `git` · `py`가 PATH에 없을 수 있다(2026-12-08 이 PC에서 확인 — git은 `%LOCALAPPDATA%\Programs\Git\cmd\git.exe`에 있다). 이 경우 git 조회 허용 규칙은 맞지 않는다. 명령 창에서 내가 치는 것은 문제없다.
