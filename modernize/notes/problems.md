# 풀 문제 — 올리기를 막는 줄과 지킬 기능을 깨뜨릴 수 있는 줄만

- 출처: `notes/gap.md`의 차이 표(번호 P · C · T · F · D · X), 지킬 기능은 `notes/keep.md`.
- 문제마다 넷을 적는다: 문제 · 근거 · 완료 상태 · 확인 방법. 「추측」인 근거는 4부에서 실제로 돌려 보고 확정한다.
- 명령은 `modernize\bakerydemo` 명령 창 기준이다. `.venv312` = 4부에서 만드는 새 가상환경.

## 얽힘 — 함께 풀어야 하는 묶음

- **문제 1 ~ 4는 한 묶음이다.** 목표 판을 설치(1)해야 import 오류(2)가 보이고, 앱이 시작해야 Font Awesome(3)과 본문 변환(4)을 확인할 수 있다. 「목표 판으로 한 번에」 올리는 단위가 이 묶음이다.
- 문제 5 · 6은 실제 DB를 올릴 때(교안 24쪽 「실제 DB 올리기」) 함께 푼다. 5의 백업은 6보다 먼저 한다.
- 문제 7 ~ 10은 위 묶음을 푸는 동안 테스트가 지킨다. 실패하면 그때 원인부터 묻는다.
- 문제 0(테스트)은 모든 문제의 확인 수단이라 가장 먼저다(4부 「기능 고정」).

## 문제 0 — 기능을 지켜 줄 테스트가 없다

- 문제: 테스트가 0개라 올리다 무엇이 깨졌는지 알 수 없다. 완료 조건 「유저 기능 그대로」를 확인할 수단이 없다.
- 근거: gap X1 — 저장소에 `tests/`도 `test*.py`도 없다.
- 완료 상태: `notes/keep.md`의 줄마다 테스트가 하나씩 있고, 원본(`.venv`)에서 모두 통과하며, 일부러 넣은 버그마다 FAIL한다. 테스트와 `tests/expected/`가 커밋 · 태그되어 있다.
- 확인 방법: `.\.venv\Scripts\python.exe manage.py test` → 모두 OK, 테스트 수 = keep.md 줄 수. `git tag`에 기준점 태그.

## 문제 1 — 목표 판을 설치할 수 없다(묶인 의존성)

- 문제: Python 3.10에는 Django 6을 설치할 수 없고, Wagtail 2.16이 Django · Pillow 등을 옛 판으로 묶는다. 하나만 먼저 올릴 수 없다.
- 근거: gap P1(`runtime.txt:1`) · P2(`requirements/base.txt:1`) · P3(`requirements/base.txt:3`, wagtail 2.16.3 METADATA) · P4(Pillow 9.5) · P6(`requirements/base.txt:5` debug-toolbar `<4` — Django 6 지원은 추측) · P7
- 완료 상태: 키트 Python 3.12.16으로 만든 `.venv312`에 Wagtail 8.1.x · Django 6.x가 깔려 있고 의존성 충돌이 없다. `requirements/base.txt`의 범위가 목표 판을 가리킨다.
- 확인 방법: `.\.venv312\Scripts\python.exe --version` → 3.12.16 · `.\.venv312\Scripts\python.exe -m pip show wagtail django` → 8.1.x · 6.x · `.\.venv312\Scripts\python.exe -m pip check` → 「No broken requirements found.」

## 문제 2 — 새 판에서 앱이 시작하지 못한다(없어진 모듈)

- 문제: Wagtail 5.0 · 6.0에서 없어진 모듈을 import해서 설정을 읽는 순간 오류가 난다. 관리 화면 코드(modeladmin)도 시작 때 import되므로 범위 밖이어도 풀어야 한다.
- 근거: gap C1(`wagtail.core` — `urls.py:9`, `settings/base.py:60` 외 11곳) · C2(`edit_handlers` · `*ChooserPanel` · `StreamFieldPanel` — `base/models.py:8-19` 외) · C4(`search/views.py:6` `wagtail.search.models.Query`) · C5(`settings/base.py:57`, `base/wagtail_hooks.py:1-2` modeladmin)
- 완료 상태: `.venv312`에서 Django 점검이 문제 0개이고, 서버를 켜면 1부의 화면이 모두 200으로 열린다. 관리 화면의 메뉴 묶음(Bread Categories · Bakery Misc)은 어떤 방식으로 남겼는지 `notes/decisions.md`에 적혀 있다.
- 확인 방법: `.\.venv312\Scripts\python.exe manage.py check` → 「System check identified no issues」 · `.\.venv312\Scripts\python.exe -Wa manage.py test` → 모두 OK, 남은 지원 중단 경고는 decisions.md에.

## 문제 3 — Font Awesome 패키지가 새 판에서 깨진다

- 문제: `wagtailfontawesome`이 없어진 `wagtail.core`와 `pkg_resources`를 import한다. 패키지를 그냥 빼면 모든 화면의 `<head>`가 템플릿 오류를 내고, CSS를 빼면 바닥글 아이콘 셋과 빵 부스러기 홈 아이콘이 사라진다.
- 근거: gap P5(`.venv/.../wagtailfontawesome/wagtail_hooks.py:2,10-13`) · T1(`templates/includes/head.html:30-31`) · T2(`templates/includes/footer.html:9-29`, `templates/tags/breadcrumbs.html:11`)
- 완료 상태: 새 판에서 모든 화면이 열리고, 바닥글에 GitHub · Twitter · wagtail.org 아이콘이, 빵 부스러기에 홈 아이콘이 원본처럼 보인다. 아이콘을 어디서 가져오는지(정적 파일로 옮김 · 다른 패키지)는 decisions.md에 적혀 있다.
- 확인 방법: 새 서버에서 `/`와 `/blog/wild-yeast/`를 열어 원본 화면과 나란히 본다 · 바닥글 아이콘 테스트 통과.

## 문제 4 — 본문(StreamField)의 저장 형식이 바뀐다

- 문제: 지금 DB는 본문을 text 칸에 저장한다. 새 판은 JSON 칸을 쓰므로 변환 마이그레이션이 필요하다. 잘못 만들면 모든 페이지 본문이 깨지거나 사라진다.
- 근거: gap C3(`base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`, DB `body text`) · D1 — 변환이 데이터를 그대로 두는지는 추측
- 완료 상태: 빠진 마이그레이션이 없고, 올린 뒤 페이지 31개의 본문이 원본과 같은 글로 보인다.
- 확인 방법: `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` → 「No changes detected」 · 본문이 나오는 화면(홈 · About · 블로그 글 · 빵 상세 · 매장 상세) 테스트 통과.

## 문제 5 — 검색어 기록이 옮겨지는 동안 지워질 수 있다

- 문제: 검색어 기록 모델이 5.0에서 `search_promotions`로 옮겨졌다. 일별 횟수는 따로 명령으로 옮겨야 하는데, 한 번에 올리면 그 때를 지나쳐 옛 표가 지워질 수 있다.
- 근거: gap D2 — DB `wagtailsearch_query` 3건 · `wagtailsearch_querydailyhits` 3건(확인), 5.0 노트의 `copy_daily_hits_from_wagtailsearch`(확인), 옛 표가 지워지는 때(추측)
- 완료 상태: 올린 뒤 검색어 기록 3건(chocolate · london · circus)과 일별 횟수 3건이 새 자리에 있다. 또는 버리기로 내가 정하고 decisions.md에 적었다.
- 확인 방법: 실제 DB를 올리기 전후로 두 표의 행 수와 값을 견준다(Claude 보고 + 내가 `manage.py shell`이나 관리 화면 「Search Terms」에서 본다).

## 문제 6 — 실제 DB를 올리고 검색 색인을 다시 만들어야 한다

- 문제: 테스트는 테스트 DB에서 돈다. 실제 `bakerydemodb`는 따로 마이그레이션해야 하고, git이 추적하지 않아 되돌릴 길은 복사본뿐이다. 마이그레이션 뒤 검색 색인을 다시 만들지 않으면 검색 결과가 달라진다.
- 근거: gap D3(`load_initial_data.py:42` `update_index`) · D4(`.gitignore:15`)
- 완료 상태: 올리기 전에 `..\bakerydemodb.before`가 있고, 올린 뒤 페이지 31 · 이미지 37 · 문의 기록 1이 그대로이며 `/search/?q=bread`가 원본과 같은 6개를 낸다.
- 확인 방법: `Test-Path ..\bakerydemodb.before` · Claude의 전후 수 표 · 새 서버에서 1부 화면 다시 보기.

## 문제 7 — 블로그 태그 단추와 태그 화면이 달라질 수 있다

- 문제: 태그 단추 정렬이 taggit `Tag` 객체 비교에 기대고, 태그 화면은 정규식 경로와 순서 없는 목록을 쓴다.
- 근거: gap C7(`blog/models.py:213-219`) · C8(`blog/models.py:181-210`) · P7 — 추측
- 완료 상태: 태그 단추 8개가 같은 순서로, yeast · fermentation 태그 화면이 같은 글 · 같은 순서(⚑ 저장 순서)로 나온다.
- 확인 방법: 블로그 태그 테스트 통과 · `/blog/`와 `/blog/tags/yeast/` 화면 비교.

## 문제 8 — 검색 결과와 순서가 달라질 수 있다

- 문제: 검색 백엔드(database) 구현이 판마다 바뀌고, 뷰가 결과 순서를 정하지 않는다.
- 근거: gap C6(`settings/base.py:179-184`, `search/views.py:26-36`) — 추측
- 완료 상태: bread → 6개 같은 순서, yeast → 1개, 없는 말 · 빈 검색의 안내 문구가 같다. 순서만 다르면 받아들일지 내가 정한다.
- 확인 방법: 검색 테스트 통과 · 새 서버에서 `/search/?q=bread`.

## 문제 9 — 외부 연동 API 응답의 항목이 바뀔 수 있다

- 문제: Wagtail API의 `meta` 키가 판마다 늘거나 바뀔 수 있다. 외부 시스템이 항목 이름에 기댄다.
- 근거: gap C11(`api.py:1-15`) · P7(drf) — 추측
- 완료 상태: `/api/v2/pages/` · 상세 · `?type=` · 이미지 · 문서 API의 키와 값이 원본 기록(`tests/expected/`)과 같다. 키가 늘기만 했으면 받아들일지 내가 정한다.
- 확인 방법: API 테스트 통과 · 새 서버에서 `/api/v2/pages/`.

## 문제 10 — 시각과 지역화에 따라 갈리는 출력

- 문제: 매장 영업 상태는 서버 PC의 현지 시각에 따라 바뀌고(⚑ 화 · 목 늘 closed), 블로그 날짜 형식은 Django 지역화에 기댄다. 시각을 고정하지 않은 테스트는 날마다 결과가 달라진다.
- 근거: gap C9(`locations/models.py:185-197`, DB `TUES` · `THUR`) · C10(`settings/base.py:150-154`)
- 완료 상태: 시각을 고정한 테스트로 open · closed · ⚑ 화요일 closed가 원본과 같고, 날짜가 「Feb. 24, 2019」 형식으로 같다.
- 확인 방법: 매장 · 블로그 테스트 통과.

## 올리지 않은 줄

| gap 번호 | 줄 | 올리지 않은 이유 |
|---|---|---|
| F1 | jQuery 1.12.4 · bootstrap.js 3.3.7 | 지원 끝난 JS라는 문제는 맞지만 패키지 판을 올리는 일을 막지 않고, 올려도 깨지지 않는다(정적 파일). ☰ 메뉴는 테스트로 지키고, 바꾸는 일은 올린 뒤 따로 정한다 |
| F2 | IE8용 html5shiv · respond | 막지도 깨지지도 않는다 |
| F3 | Google 지도 키 · 외부 스크립트 | 판과 무관하다. 키가 설정 파일에 있는 것은 보안 정리 때 따로 다룬다 |
| P8 | production 의존성 | dev 설정만 쓰는 이 챌린지의 범위 밖이다 |
| C13 | `DEFAULT_AUTO_FIELD` | 명시돼 있어 Django 6.0 변경이 닿지 않는다(확인) |
| C14 | 템플릿 상대 경로 | 서버 · 테스트를 저장소 폴더에서 돌리면 문제없다. CLAUDE.md에 실행 위치로 적는다 |
| C15 | 관리 화면 아이콘 · `classname` | 관리 화면은 범위 밖이다. 오류가 아니라 모양 문제다(시작을 막는 modeladmin import는 문제 2에 넣었다) |
| D5 | 렌디션 · media | 새 판이 다시 만든다. 원본 그림 37개는 문제 6이 센다 |
| C12 | 문의 메일 | 문제로 따로 두지 않고 문의 테스트가 지킨다. 실패하면 그때 원인부터 묻는다 |
