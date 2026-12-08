# 지킬 기능 체크리스트 — 올린 뒤에도 그대로여야 하는 유저 기능과 외부 연동 API

- 한 줄 = 기능 하나 = 「유저가 하는 일 → 보이는 결과」. 결과가 갈리는 값은 줄 끝에 `— 값`으로 적는다. 4부에서 이 한 줄이 테스트 하나가 된다.
- 값은 **2022년 원본(.venv, 태그 `legacy-start`)이 실제로 낸 출력**이다. 2026-12-08에 `bakerydemodb`를 복사한 사본으로 원본 화면 · API를 렌더링해 옮겼다(실제 DB는 건드리지 않았다).
- ⚑ = 원본의 버그나 이상한 동작이다. 고치지 않고 **지금 동작 그대로** 지킨다(바꾸려면 내가 정하고 `notes/decisions.md`에 적는다).
- 관리 화면(`/admin/`)은 범위 밖이다.
- [ ] 칸 = 내가 브라우저(http://127.0.0.1:8040/)에서 직접 해 보고 체크한다. 요청의 여덟 줄은 「(요청)」으로 표시했다.

## 메뉴 · 공통 화면

- [ ] (요청) 홈 위 메뉴에 여섯 항목이 이 순서로 보이고, 누르면 그 화면이 열린다 — Breads `/breads/` · Locations `/locations/` · Blog `/blog/` · Gallery `/gallery/` · Contact Us `/contact-us/` · About `/about/`
- [ ] (요청) 창을 좁히면 메뉴가 접히고, ☰ 단추를 누르면 메뉴가 열린다 — 단추 `data-target="#main-navigation"`, 접힌 메뉴 `nav#main-navigation.collapse` (열고 닫히는 동작은 브라우저에서만 확인된다)
- [ ] 어느 화면에서든 로고 「The Wagtail Bakery」를 누르면 홈으로 간다 — `href="/"`
- [ ] 하위 화면에서는 빵 부스러기가 보이고 앞 단계를 누르면 그 화면으로 간다 — `/blog/wild-yeast/`: Home › Blog › Tracking Wild Yeast
- [ ] 홈에 제목과 안내 단추가 보인다 — 「Welcome to the Wagtail Bakery!」, 단추 「Learn more about Wagtail」 → `/about/`
- [ ] 홈의 세 섹션에 하위 페이지가 정해진 수만큼 보인다 — Breads 4개(Anadama, Anpan, Appam, Arepa) · Locations 3개(Hof, Reykjavik, Vik) · Blog 6개(Tracking Wild Yeast, Bread and Circuses, The Great Icelandic Baking Show, The Joy of (Baking) Soda, The Greatest Thing Since Sliced Bread, Desserts with Benefits)
- [ ] 모든 화면 아래에 바닥글 아이콘 링크 셋과 저작권 문구가 보인다 — GitHub · Twitter · wagtail.org 아이콘(Font Awesome), 「Copyright The Wagtail Bakery , 2019. All rights reserved.」
- [ ] 없는 주소를 열면 404가 뜬다 — `/nope/` → 404

## 블로그

- [ ] (요청) 블로그 목록이 게시일 최신순으로 나온다 — The Great Icelandic Baking Show(March 21, 2019) · Desserts with Benefits(Feb. 24) · Bread and Circuses(Feb. 14) · The Joy of (Baking) Soda(Feb. 8) · The Greatest Thing Since Sliced Bread(Feb. 2) · Tracking Wild Yeast(Jan. 12)
- [ ] 글마다 게시일과 저자가 「날짜 by 저자」로 보인다 — 「March 21, 2019 by Lightnin' Hopkins」, 「Feb. 8, 2019 by Lightnin' Hopkins, Roberta Johnson」
- [ ] 블로그 목록 위에 글에 붙은 태그만 알파벳순 단추로 보인다 — 8개: baking, dessert, fermentation, fire, grain, sandwich, soda, yeast (DB의 태그 13개 가운데 글에 붙은 것만)
- [ ] (요청) 태그를 누르면 그 태그의 글만 남고 「Viewing all blog posts by 태그」가 보인다 — yeast → Tracking Wild Yeast, Bread and Circuses, The Joy of (Baking) Soda · fermentation → Tracking Wild Yeast, The Great Icelandic Baking Show
- [ ] ⚑ 태그 화면의 글 순서는 게시일순이 아니라 저장 순서다 — yeast 화면: Tracking Wild Yeast(Jan. 12)가 먼저
- [ ] ⚑ 태그 단추의 링크는 끝 `/`가 없어 한 번 넘겨진다 — `/blog/tags/baking` → 301 → `/blog/tags/baking/`
- [ ] 없는 태그 주소를 열면 블로그 목록으로 돌아가고 안내 문구가 보인다 — `/blog/tags/nosuch/` → 302 `/blog/`, 「There are no blog posts tagged with "nosuch"」
- [ ] 글 화면에 게시일 · 저자 · 태그 링크가 보인다 — `/blog/wild-yeast/`: 「Jan. 12, 2019」, Roberta Johnson, 태그 yeast · fermentation

## 빵

- [ ] (요청) 빵 목록에 빵마다 원산지(Origin)와 종류(Type)가 보인다 — Bolani: Afghanistan / Flatbread · Anpan: Japan / Sweet bun · Appam: 「India (Kerala) Sri Lanka」(원산지 두 줄) / Varies widely
- [ ] 빵 목록은 최근에 게시한 빵부터 11개가 한 화면에 나온다 — Bolani, Black bread, Bhakri, Bazin, Bammy, Baguette, Bagel, Arepa, Appam, Anpan, Anadama
- [ ] ⚑ 빵이 한 쪽뿐이어도 쪽 번호가 보인다 — 「previous」 · 「1 (current)」 · 「next」 (조건이 쪽 수가 아니라 빵 수 > 1이다)
- [ ] 빵을 누르면 상세에 원산지 · 종류 · 재료가 보인다 — `/breads/anpan/`: Origin Japan, Type Sweet bun

## 매장

- [ ] 매장 목록이 이름순으로 주소와 지도 링크와 함께 나온다 — Akranes, Hof, Höfn, Reykjavik, Selfoss, Vik · Reykjavik 「Laugavegur 36, 101 Reykjavík, Iceland」, Map → `https://google.com/maps/?q=64.144018, -21.950953`
- [ ] (요청) 매장 상세에 요일별 영업시간 일곱 줄이 보인다 — Reykjavik: 「MON : 9 a.m. - 6 p.m.」 … 「SAT : 9 a.m. - 1 p.m.」 · 「SUN : Closed」
- [ ] (요청) 매장 상세에 지금 영업 중인지 문구가 보인다 — 영업시간 안: 「This location is currently open」 · 밖: 「Sorry, this location is currently closed」 (시각은 서버 PC의 현지 시각 기준 — 테스트는 시각을 고정한다)
- [ ] ⚑ 화요일 · 목요일에는 영업시간 안이어도 늘 「closed」다 — 코드는 요일을 `TUE` · `THU`로 만들고 DB에는 `TUES` · `THUR`로 저장돼 있다(`locations/models.py:188`, `locations/choices.py:4,6`). 2026-12-08(화) 16:32에 Reykjavik(화 9–20시) → closed

## 검색

- [ ] (요청) 검색하면 맞는 글 · 빵 · 매장이 종류 표시와 함께 나온다 — bread → 「Bread Bagel」, 「Bread Black bread」, 「Blog post: Bread and Circuses」, 「Blog post: The Great Icelandic Baking Show」, 「Blog post: The Joy of (Baking) Soda」, 「Blog post: The Greatest Thing Since Sliced Bread」 (6개, 이 순서) · yeast → 「Blog post: Tracking Wild Yeast」
- [ ] 머리글 검색창에서 검색하면 결과 화면으로 넘어간다 — `/search?q=bread` → 301 `/search/?q=bread`
- [ ] 맞는 것이 없거나 빈 검색이면 안내 문구가 보인다 — 「No results found」 · 「You didn’t search for anything!」
- [ ] 검색 결과의 제목을 누르면 그 화면으로 간다

## 문의 · 그 밖의 화면

- [ ] 문의 화면에 입력 칸 다섯이 보인다 — subject, your_name, your_email, purpose(고르기), body
- [ ] (요청) 문의를 보내면 감사 화면이 뜨고, 보낸 문의가 저장된다 — 문의 기록 1건 → 2건
- [ ] 갤러리에 그림 11장이 제목과 함께 나온다 — Breads 1 … Breads 6, Yeast, Bedouins, Ølandshvedebrød, Soda Bread, Sandwich Bread
- [ ] About 화면이 열린다 — 제목 「About」

## 외부 연동 API

- [ ] (요청) `/api/v2/pages/`의 항목 이름과 값이 그대로다 — `meta.total_count` 30 · 항목 키 `id, meta, title` · `meta` 키 `type, detail_url, html_url, slug, first_published_at, locale` · 첫 항목 id 60 `base.HomePage` 「Welcome to the Wagtail Bakery!」 `first_published_at` 「2019-02-10T16:24:31.388000Z」
- [ ] 페이지 상세 API의 `meta` 키가 그대로다 — `/api/v2/pages/60/`: `type, detail_url, html_url, slug, show_in_menus, seo_title, search_description, first_published_at, alias_of, parent, locale`
- [ ] 종류로 거르면 그 종류만 나온다 — `?type=blog.BlogPage` → 6개
- [ ] ⚑ 페이지별 필드는 API에 없다 — `?fields=date_published` → 400 「unknown fields: date_published」 · `?limit=50` → 400(최대 20)
- [ ] 이미지 · 문서 API가 그대로다 — `/api/v2/images/` total_count 37, `meta` 키 `type, detail_url, tags, download_url` · `/api/v2/documents/` 0

## 데이터

- [ ] (요청) DB의 페이지와 이미지가 그대로다 — 페이지 31(공개 31) · 이미지 37 · 컬렉션 4
- [ ] 화면 뒤의 데이터가 그대로다 — 문의 기록 1 · 태그 13 · 사람 4 · 매장 영업시간 42줄 · 검색어 기록 3 · 검색어 일별 횟수 3
- [ ] 사이트맵에 공개 페이지 주소가 모두 나온다 — `/sitemap.xml` 주소 30개
