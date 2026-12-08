# 차이 분석 — Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22 → Wagtail 8.1 · Django 6 · Python 3.12

- 결론: 셋 중 하나만 먼저 올릴 수 없다. Wagtail 8.1은 Python 3.11 이상 · Django 5.2 이상을, Django 6.0은 Python 3.12 이상을 요구한다. 지금의 Wagtail 2.16은 Django 4.0까지만, Pillow는 10 미만으로 묶는다. 앱 코드는 Wagtail 5.0 · 6.0에서 없어진 모듈을 13곳에서 import하므로 그대로는 시작하지 못한다.
- 읽은 것: `requirements/` · `bakerydemo/`(앱 코드 · 템플릿 · 설정) · `.venv`의 설치 목록과 패키지 METADATA · `bakerydemodb`(읽기 전용) · `notes/request.md` · `notes/keep.md`
- 공식 문서(2026-12-08 확인): [Upgrading Wagtail](https://docs.wagtail.org/en/latest/releases/upgrading.html) 지원 표 · [Wagtail 5.0](https://docs.wagtail.org/en/latest/releases/5.0.html) · [Wagtail 6.0](https://docs.wagtail.org/en/latest/releases/6.0.html) 릴리스 노트 · [Django 6.0](https://docs.djangoproject.com/en/6.0/releases/6.0/) 릴리스 노트
- 근거의 「확인」 = 파일 · 명령 출력 · 공식 문서로 직접 본 것. 「추측」 = 직접 확인하지 못한 것이다. 4부에서 실제로 설치하고 돌려 보며 확인한다.
- 「막나」: 막음 = 이것을 풀지 않으면 목표 판을 설치하지 못하거나 앱이 시작하지 못한다. 깨질 위험 = 올리면 `notes/keep.md`의 기능이 달라질 수 있다. 영향 없음 = 이번 범위의 기능에 닿지 않는다.

## 지원 표 (Upgrading Wagtail 발췌 — 확인)

| Wagtail | LTS | Django | Python |
|---|---|---|---|
| 2.16 (지금) | 아니오 | 3.2, 4.0 | 3.7–3.10 |
| 4.1 | 예 | 3.2, 4.0, 4.1 | 3.7–3.11 |
| 5.2 | 예 | 3.2, 4.1, 4.2, 5.0 | 3.8–3.12 |
| 6.3 | 예 | 4.2, 5.0, 5.1, 5.2 | 3.9–3.13 |
| 7.0 | 예 | 4.2, 5.1, 5.2 | 3.9–3.13 |
| 7.4 | 예 | 5.2, 6.0 | 3.10–3.14 |
| 8.1 (목표) | 아니오 | 5.2, 6.0, 6.1 | 3.11–3.15 |

- 공식 권장은 기능 판을 하나씩 차례로 올리는 것이다. 이 챌린지는 「목표 판으로 한 번에」 올리고, 막히면 기준점으로 돌아가 이 표의 LTS(4.1 → 5.2 → 6.3 → 7.0 → 7.4 → 8.1)로 나눠 올린다.
- Django 6.0은 Python 3.12 · 3.13 · 3.14만 지원한다(Django 6.0 릴리스 노트 — 확인). 그래서 Python 3.12가 먼저 있어야 한다.

## 차이 표

| 구분 | 번호 | 무엇 | 근거(파일:줄 · 명령 출력 · 문서) | 막나 | 닿는 지킬 기능(`keep.md`) | 확인 |
|---|---|---|---|---|---|---|
| 패키지 | P1 | Python 3.10.22 → 3.12. Wagtail 8.1은 3.11 이상, Django 6.0은 3.12 이상 | `runtime.txt:1` `python-3.10.2` · `.venv` = 3.10.22(교안 6쪽) · 지원 표 · Django 6.0 노트 | 막음 | 전부 | 확인 |
| 패키지 | P2 | Django `>=4.0,<4.1` 고정 — 목표는 6.x | `requirements/base.txt:1` · 설치 4.0.10(`kituv.py pip list -p .venv`) | 막음 | 전부 | 확인 |
| 패키지 | P3 | Wagtail `>=2.16,<2.17` 고정. wagtail 2.16.3이 `Django<4.1` · `Pillow<10` · `django-taggit<3` · `django-modelcluster<6` · `django-filter<22` · `djangorestframework<4`로 묶는다 | `requirements/base.txt:3` · `.venv/Lib/site-packages/wagtail-2.16.3.dist-info/METADATA` Requires-Dist | 막음 | 전부 | 확인 |
| 패키지 | P4 | Pillow 9.5.0 — Wagtail 2.16이 10 미만으로 묶고, 9.5에는 Python 3.12용 설치 파일이 없다 | `pip list` pillow 9.5.0 · wagtail METADATA `Pillow (<10.0.0,>=4.0.0)` · 교안 7쪽 | 막음 | 이미지가 나오는 모든 화면 · 이미지 API | METADATA는 확인 · 3.12 설치 파일 없음은 추측(교안 근거) |
| 패키지 | P5 | `wagtailfontawesome` 1.1.4 — `wagtail_hooks.py`가 Wagtail 5.0에서 없어진 `wagtail.core`와 `pkg_resources`(setuptools)를 import한다. 새 판 앱이 시작할 때 import 오류가 난다 | `requirements/base.txt:4` · `.venv/.../wagtailfontawesome/wagtail_hooks.py:2,10-13` · `settings/base.py:65` · 5.0 노트 「The modules `wagtail.core` … removed」 | 막음 | 모든 화면(P5 → T1) | import 대상은 확인 · 새 판에서 실제로 실패하는지는 추측 |
| 패키지 | P6 | django-debug-toolbar `>=3.2,<4` (설치 3.8.1) — Django 6 지원 판이 아니다. `urls.py`가 늘 import한다 | `requirements/base.txt:5` · `urls.py:5,24` · `settings/base.py:66,78` | 막음 | 전부(시작) | 추측(Django 6 지원 판은 PyPI에서 확인할 것) |
| 패키지 | P7 | Wagtail이 끌어오는 의존성(taggit 2.1.0 · modelcluster 5.3 · treebeard 4.7.1 · drf 3.15.1 · django-filter 21.1 · willow 1.4.1)은 Wagtail 8.1이 요구하는 판으로 함께 바뀐다 | `pip list` · wagtail METADATA | 막음(Wagtail과 함께 풀림) | 블로그 태그(taggit) · API(drf) | 판 범위는 추측 |
| 패키지 | P8 | production 의존성(elasticsearch 5.5.3 · boto3 1.9 · psycopg2 등) | `requirements/production.txt:1-17` | 영향 없음(dev 설정만 쓴다 — `manage.py:11` `bakerydemo.settings.dev`) | 없음 | 확인 |
| 코드 | C1 | `wagtail.core` import — Wagtail 5.0에서 모듈이 없어졌다(3.0부터 `wagtail`로 옮겨짐) | `urls.py:9` · `base/models.py:16-17` · `base/blocks.py:3` · `base/templatetags/navigation_tags.py:3` · `base/management/commands/load_initial_data.py:8` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9,11` · `search/views.py:5` · `settings/base.py:60`(INSTALLED_APPS `'wagtail.core'`) · 5.0 노트 | 막음 | 전부(시작) | 확인 |
| 코드 | C2 | `wagtail.admin.edit_handlers` · `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` — 5.0에서 없어졌다. `FieldPanel`로 바꾼다 | `base/models.py:8-15,19` · `blog/models.py:13,16,18` · `breads/models.py:7-9,14` · `locations/models.py:10,13` · 5.0 노트 | 막음 | 전부(시작) — 패널은 관리 화면용이지만 모델 import가 실패한다 | 확인 |
| 코드 | C3 | StreamField 정의 — 5.0은 `use_json_field=True`를 요구했고 6.0부터는 효과가 없다. 지금 DB는 본문을 text 칸에 저장하므로, 올리면 JSON 칸으로 바꾸는 마이그레이션이 생긴다 | `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142` · DB `base_formpage.body text`, `blog_blogpage.body text`(sqlite_master) · 5.0 · 6.0 노트 | 깨질 위험 | 모든 페이지 본문 · 데이터(페이지 31) | 정의 · DB 칸은 확인 · 변환이 데이터를 그대로 두는지는 추측 |
| 코드 | C4 | `wagtail.search.models.Query` — 6.0에서 `wagtail.contrib.search_promotions`로 옮겨졌다. 검색할 때마다 검색어를 기록하는 코드가 import 오류를 낸다 | `search/views.py:6,38-41` · `settings/base.py:44`(search_promotions는 이미 INSTALLED_APPS에 있다) · 6.0 노트 | 막음 | 검색 | 확인 |
| 코드 | C5 | `wagtail.contrib.modeladmin` — 6.0에서 없어졌다(별도 패키지 `wagtail-modeladmin` 또는 snippets의 ViewSet) | `settings/base.py:57` · `base/wagtail_hooks.py:1-2,71-72` · 6.0 노트 | 막음(관리 화면은 범위 밖이지만 앱 시작 때 import된다) | 전부(시작) | 확인 · `wagtail-modeladmin`의 8.1 · Django 6 지원은 추측 |
| 코드 | C6 | 검색 백엔드 `wagtail.search.backends.database` — 판마다 구현이 바뀌어 결과 순서 · 맞는 결과가 달라질 수 있다 | `settings/base.py:179-184` · `search/views.py:26-36`(결과를 `id__in`으로 다시 읽어 순서를 정하지 않는다) | 깨질 위험 | 검색(결과 6개와 순서) | 추측 |
| 코드 | C7 | 블로그 태그 단추 — `sorted(set(tags))`가 taggit `Tag` 객체끼리의 비교에 기댄다. 새 taggit에서 비교 방식이 바뀌면 순서가 바뀌거나 오류가 난다 | `blog/models.py:213-219` · `templates/blog/blog_index_page.html:16-18` | 깨질 위험 | 블로그 태그 단추 8개와 순서 | 추측 |
| 코드 | C8 | 태그 화면 — `@route(r'^tags/([\w-]+)/$')` 정규식 경로와 순서를 정하지 않는 `get_posts` | `blog/models.py:181-210` | 깨질 위험 | 태그를 누르면 그 태그의 글만(⚑ 저장 순서) | 추측(라우팅 방식 변화) |
| 코드 | C9 | 영업 상태 — `datetime.now()`(시간대 없는 현지 시각)와 `strftime('%a').upper()`(`TUE` · `THU`) ⚑ 화 · 목 늘 closed | `locations/models.py:185-197` · `locations/choices.py:2-10` · DB `locations_locationoperatinghours.day` = `TUES` · `THUR` | 깨질 위험(판보다는 시각에 따라 갈린다 — 테스트가 시각을 고정해야 한다) | 매장 영업 상태 문구 | 확인 |
| 코드 | C10 | 날짜 표시 형식 「Feb. 24, 2019」 — `USE_L10N`은 Django 5.0에서 없어졌고 지역화가 늘 켜진다 | `settings/base.py:150-154` · `templates/blog/blog_index_page.html:38-39` | 깨질 위험 | 블로그 날짜 · 저자 | 추측(출력은 같을 것으로 본다) |
| 코드 | C11 | API — `PagesAPIViewSet` · `ImagesAPIViewSet` · `DocumentsAPIViewSet`의 응답 `meta` 키가 판마다 늘거나 바뀔 수 있다 | `api.py:1-15` · 원본 응답(`keep.md` 「외부 연동 API」) | 깨질 위험 | 외부 연동 API 다섯 줄 | 추측 |
| 코드 | C12 | 문의 폼 — `AbstractEmailForm`이 메일을 보내고(dev는 콘솔 백엔드) 감사 화면을 그린다. Django 6.0은 `send_mail`의 위치 인수 사용을 경고한다 | `base/models.py:330-367` · `settings/dev.py:5` · `templates/base/form_page.html:27-51` · Django 6.0 노트 | 깨질 위험 | 문의를 보내면 감사 화면 · 저장 | 추측 |
| 코드 | C13 | `DEFAULT_AUTO_FIELD = AutoField`가 명시돼 있다 — Django 6.0의 기본값 변경(BigAutoField)이 닿지 않는다 | `settings/base.py:91` · Django 6.0 노트 | 영향 없음 | 없음 | 확인 |
| 코드 | C14 | `TEMPLATES['DIRS'] = ['bakerydemo/templates']` 상대 경로 — 저장소 폴더 밖에서 돌리면 템플릿을 못 찾는다 | `settings/base.py:97` · 다른 폴더에서 렌더링하면 `TemplateDoesNotExist: base/home_page.html`(2026-12-08 실행) | 영향 없음(테스트 · 서버는 저장소 폴더에서 돈다) | 없음 | 확인 |
| 코드 | C15 | 관리 화면 전용 — 아이콘 `fa-*`(6.0에서 아이콘 글꼴 제거), `classname="full"` · `"col6"` | `base/wagtail_hooks.py:43,51,64` · `base/blocks.py:48,59,66` · 모델의 `content_panels` | 영향 없음(관리 화면은 범위 밖) | 없음 | 확인 |
| 템플릿 | T1 | 모든 화면의 `<head>`가 `{% load wagtailfontawesome %}{% fontawesome_css %}`를 부른다 — P5를 빼면 모든 화면이 템플릿 오류로 500이 된다 | `templates/includes/head.html:30-31` · `templates/base.html:4` | 막음 | 모든 화면 | 확인 |
| 템플릿 | T2 | Font Awesome 아이콘 — 바닥글 링크 셋(`fa-github` · `fa-twitter` · `fa-link`)과 빵 부스러기 홈(`fa-home`)이 P5의 CSS · 글꼴에 기댄다 | `templates/includes/footer.html:9-29` · `templates/tags/breadcrumbs.html:11` · 원본 `<link href="/static/wagtailfontawesome/css/fontawesome.css">` | 깨질 위험 | 바닥글 아이콘 · 빵 부스러기 | 확인 |
| 템플릿 | T3 | `{% image %}` 렌디션 주소 — 판마다 파일 이름 규칙이 달라질 수 있다 | `templates/base/home_page.html:7,31,49,87,112` 외 | 깨질 위험(테스트가 그림 주소를 비교하면 깨진다) | 그림이 있는 화면 | 추측 |
| 프런트 | F1 | jQuery 1.12.4 · bootstrap.js 3.3.7 — ☰ 메뉴 접기(`data-toggle="collapse"`)가 기댄다. 정적 파일이라 패키지 판과 무관하다 | `templates/base.html:42-43` · `templates/includes/header.html:8` · `bakerydemo/static/js/` | 영향 없음(지원 끝난 JS라는 문제는 남는다) | ☰ 메뉴 | 확인 |
| 프런트 | F2 | IE8용 html5shiv · respond | `templates/includes/head.html:43-48` | 영향 없음 | 없음 | 확인 |
| 프런트 | F3 | Google 지도 — 설정 파일에 키가 들어 있고 외부 스크립트를 부른다 | `settings/base.py:176` · `templates/locations/location_page.html:88-109` | 영향 없음(판과 무관) | 매장 상세 지도 | 확인 |
| 데이터 | D1 | StreamField 본문 text → JSON 변환(C3) | DB 페이지 31 · 본문이 있는 페이지 종류 7(`base` 4 · blog · breads · locations) | 깨질 위험 | 데이터 · 모든 본문 | 추측 |
| 데이터 | D2 | 검색어 기록 — `wagtailsearch_query` 3건 · `wagtailsearch_querydailyhits` 3건. 5.0에서 `search_promotions`로 옮겨졌고, 일별 횟수는 `copy_daily_hits_from_wagtailsearch` 명령으로 옮긴다. 한 번에 올리면 그 명령을 돌릴 때가 지나 옛 표가 지워질 수 있다 → **올리기 전에 빼 두었다가 다시 넣는다** | DB 행 수(2026-12-08 읽기) · 5.0 노트 「`./manage.py copy_daily_hits_from_wagtailsearch`」 | 깨질 위험(유저 화면에는 안 보인다) | 데이터 「검색어 기록 3 · 일별 횟수 3」 | 행 수와 명령은 확인 · 옛 표가 지워지는 때는 추측 |
| 데이터 | D3 | 검색 색인 — 마이그레이션 뒤 `update_index`로 다시 만든다 | `base/management/commands/load_initial_data.py:42` · 교안 40쪽 | 깨질 위험 | 검색 | 확인 |
| 데이터 | D4 | `bakerydemodb`는 git이 추적하지 않는다 — git으로 되돌릴 수 없다 | `.gitignore:15` | 영향 없음(되돌릴 길은 DB 복사본) | 데이터 | 확인 |
| 데이터 | D5 | 렌디션 15건 · media 파일 — 새 판이 다시 만든다 | DB `wagtailimages_rendition` 15 | 영향 없음(원본 그림 37은 그대로) | 없음 | 추측 |
| 테스트 | X1 | 테스트 0개 — 올리다 깨져도 알려 줄 것이 없다 | 저장소에 `tests/` · `test*.py` 없음 | 막음(완료 조건을 확인할 수 없다) | 전부 | 확인 |

## 기능마다의 위험 (`notes/keep.md` 기준)

| 지킬 기능 | 위험 | 차이 표 번호 |
|---|---|---|
| 메뉴 여섯 · 로고 · 빵 부스러기 · 홈 | 앱이 시작하지 못하면 전부 깨진다. 메뉴 계산 자체(`navigation_tags.py`)는 import 경로만 바뀐다 | C1 · C2 · C5 · P5 · T1 |
| ☰ 메뉴 | 판과 무관(정적 JS). 템플릿을 건드리면 깨질 수 있다 | F1 |
| 바닥글 아이콘 · 빵 부스러기 홈 아이콘 | Font Awesome 패키지를 빼면 아이콘이 사라진다 | P5 · T2 |
| 블로그 목록 순서 · 날짜 형식 | 날짜 형식은 Django 지역화에 기댄다 | C10 |
| 블로그 태그 단추 · 태그 화면 | taggit 판과 라우팅 방식 | C7 · C8 · P7 |
| 빵 원산지 · 종류 · 쪽 번호 | 본문 변환 뒤에도 같은지 | C3 · D1 |
| 매장 영업시간 · 상태 문구 ⚑ | 시각 의존 — 판보다 테스트 설계 문제 | C9 |
| 검색 결과와 순서 | 검색 백엔드 구현 · 검색어 기록 import · 색인 재생성 | C4 · C6 · D3 |
| 문의 · 감사 화면 · 저장 | 폼 · 메일 API | C12 |
| 외부 연동 API | 응답 키 변화 | C11 · P7 |
| 데이터(페이지 31 · 이미지 37 · 검색어 기록) | 본문 변환 · 검색어 기록 이동 | D1 · D2 |
