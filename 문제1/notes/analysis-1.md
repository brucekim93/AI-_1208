# 문제 1 원인 분석 — 상품 목록이 점점 느려진다

- 입력: `docs/request-1.md` · `docs/rules-1.md` · `notes/problems.md` 「요청 1」 · `harness/CONTRACT-1.md` 「문제 기록」
- 이번에는 코드를 고치지 않았다. 아래는 코드에서 읽은 근거(파일:줄)다.

## 1. 코드 따라가기 — 요청 주소 → 뷰 → 템플릿 → 모델

| 순서 | 위치 | 하는 일 | 쿼리 |
|---|---|---|---|
| 요청 주소 | `catalog/urls.py:9` `products/` | `views.product_list`로 보낸다 | — |
| 뷰 | `catalog/views.py:29` | 판매 중 상품을 `category__display_order, name` 순서로 고른다. 미리 읽기(`select_related` · `prefetch_related`)가 없다 | 상품 목록 1 |
| 뷰 | `catalog/views.py:33` | `?category=`가 있으면 그 종류를 읽는다 | 종류를 고를 때만 1 |
| 뷰 | `catalog/views.py:9-13` `category_nav` | 종류 필터(종류별 판매 중 상품 수) | 1 |
| 템플릿 | `templates/catalog/product_list.html:5` | `products|length` — 이미 읽은 목록을 센다 | 0 |
| 템플릿 행 | `product_list.html:20` `product.category.name` | 상품마다 종류를 읽는다 | 상품마다 1 |
| 템플릿 행 | `product_list.html:23` → `catalog/models.py:52-57` `ingredient_names` | `self.ingredients.order_by("name")` | 상품마다 1 |
| 템플릿 행 | `product_list.html:24` → `catalog/models.py:60-63` `stock_total` | 영업 매장 재고 합계 집계 | 상품마다 1 |
| 템플릿 행 | `product_list.html:27` → `catalog/models.py:66-72` `rating_summary` | 보이는 리뷰 합 · 수 집계. 한 줄에서 **두 번** 부른다(`class` 조건과 본문) | 상품마다 2 |
| 템플릿 행 | `product_list.html:22` 회원가 칸 | 골드 회원일 때만, 템플릿 필터 계산(쿼리 없음) — 문제 2 영역 | 0 |

## 2. 원인 — 잰 숫자와 맞춰 보기

상품 한 줄마다 종류 1 + 재료 1 + 재고 1 + 별점 2 = **5번**, 고정은 상품 목록 1 + 종류 필터 1 (+ 종류를 고르면 1).

| 화면 | 상품 수 | 코드로 계산 | 잰 값(`measure.py 1`) |
|---|---|---|---|
| 케이크 | 20 | 3 + 20 × 5 = 103 | 103 |
| 식빵·하드빵 | 120 | 3 + 120 × 5 = 603 | 603 |
| 전체 | 600 | 2 + 600 × 5 = 3,002 | 3,002 |

세 화면 모두 맞는다 → 원인은 **N+1 쿼리**(목록 1번 + 상품마다 5번)다. 상품이 늘면 쿼리와 시간이 함께 는다.

## 3. 고칠 방법 두 가지

| | 방법 A — 모델에서 미리 읽기(추천) | 방법 B — 뷰에서 묶어 계산 |
|---|---|---|
| 하는 일 | 목록용 쿼리셋에서 종류는 `select_related`, 재료는 가나다순 `Prefetch`, 영업 매장 재고 합 · 보이는 리뷰 수 · 별점 합은 상품마다 **하위 쿼리**로 붙인다. 모델 속성은 붙은 값이 있으면 쓰고 없으면 지금처럼 계산한다 | 뷰에서 재고 · 리뷰 · 재료를 상품 id별로 한 번씩 읽어 파이썬으로 묶고 계산해, 행마다 사전으로 템플릿에 넘긴다 |
| 쿼리 수 | 상품 수와 무관(약 3~4개) | 상품 수와 무관(약 5~6개) |
| 계산식(R3~R5) 위치 | 모델 한 곳 그대로 — 상세와 목록이 같은 식을 쓴다 | 뷰와 모델 두 곳 — 상세와 목록이 어긋날 위험 |
| 바꾸는 파일 | 3개(`views.py` · `models.py` · `product_list.html`) | 2~3개(`views.py` · `product_list.html`, 계산을 옮기면 `models.py`) |
| 위험 | 재고와 리뷰를 **한 쿼리에서 JOIN**해 합치면 행이 곱해져 값이 부푼다 → 하위 쿼리로 따로 센다. 재료 미리 읽기에서 정렬을 빠뜨리면 R3가 깨진다 | 반올림 · 숨김 리뷰 · 휴업 매장 조건을 다시 써야 해서 옮기다 틀리기 쉽다 |

- 쓸 수 없는 방법: 페이지 나누기(제약 1) · 화면 결과 캐시(제약 2, R7).
- 추천: **방법 A**. 화면에 보이는 값의 계산식을 한 곳에 그대로 두고, 바꾸는 파일 수도 3개로 적다.

## 4. 범위

- 바꿀 파일: `catalog/views.py` · `catalog/models.py` · `templates/catalog/product_list.html`
- 건드리지 않을 파일: `catalog/shop_views.py` · `catalog/templatetags/member.py` · `templates/catalog/product_detail.html` · `reservations/` · `catalog/seeding.py` · `bakery/diagnostics.py` · `harness/`의 `.py` · 제공 테스트 도구
- 고친 코드가 닿는 화면: 상품 목록(종류 선택 포함), 상품 상세(같은 `Product.rating_summary`를 `product_detail.html:21`에서 쓴다)
- 사용처 검색 결과: `ingredient_names` · `stock_total`은 `product_list.html`에서만, `rating_summary`는 `product_list.html:27`과 `product_detail.html:21` 두 곳에서 쓴다. `views.product_list`는 `catalog/urls.py:9` 한 곳에서만 쓴다.

## 5. 영향을 받는 기능(= 지킬 기능 후보)

| 바꿀 코드 | 영향을 받는 기능 | 근거 |
|---|---|---|
| `views.py:product_list` | 판매 중인 상품만 보인다 (R1) | `views.py:29` |
| `views.py:product_list` | 종류 순서 → 상품명 가나다순 (R2) | `views.py:29` |
| `views.py:product_list` | 재고 · 리뷰 변경이 다음 요청에 바로 보인다 (R7) | `views.py:27-40` — 캐시를 넣으면 깨진다 |
| `Product.ingredient_names` | 목록의 「주요 재료」 칸 (R3) | `product_list.html:23` |
| `Product.stock_total` | 목록의 「재고」 칸 · 「품절」 (R4) | `product_list.html:24-25` |
| `Product.rating_summary` | 목록의 「평균 별점」 칸 (R5) | `product_list.html:27` |
| `Product.rating_summary` | **상품 상세의 별점** (R5) — 화면만 보면 놓치는 기능 | `product_detail.html:21` |
| `product_list.html` 상품 행 | 상품명 링크 → 상세 (R6) | `product_list.html:19` |

- 체크리스트(`notes/keep-1.md`)에는 지금 예시 한 줄(품절)만 있다. 위 기능 모두, 특히 **상품 상세의 별점**을 ★ 줄로 더해야 한다.
