# 문제 2 원인 분석 — 골드 회원 금액이 화면마다 다르다

- 입력: `docs/request-2.md` · `docs/rules-2.md` · `notes/problems.md` 「요청 2」 · `harness/CONTRACT-2.md` 「문제 기록」
- 코드는 고치지 않았다. 근거는 파일:줄이다.

## 1. 코드 따라가기 — 화면마다 금액을 만드는 곳

| 화면 | 요청 → 뷰 | 금액을 만드는 코드 | 할인율을 어디서 | 끝자리 |
|---|---|---|---|---|
| 목록 회원가 | `catalog/urls.py:9` → `views.product_list` → `product_list.html:22` `member_price` 필터 | `catalog/templatetags/member.py:14-18` | 설정 `MEMBER_DISCOUNT_RATES` (:16) | 10원 미만 버림 |
| 상세 회원가 | `catalog/urls.py:10` → `shop_views.product_detail` | `catalog/shop_views.py:17-19` | 설정 (:17) | 버림 |
| 장바구니 단가 | `catalog/urls.py:12` → `shop_views.cart_view` | `catalog/shop_views.py:68-70` | **`0.9` 직접** | **10원 단위 반올림**(`ROUND_HALF_UP`) |
| 주문 단가 · 금액 | `catalog/urls.py:15` → `shop_views.order_create` → `order_complete` | `catalog/shop_views.py:91-92` | **`0.9` 직접** | 버림 |
| 헤더 배너 | 모든 화면 `base.html:57` → `partials/header_extra.html:11` | 글자 「골드 회원 10% 할인」 | **「10%」 직접** | — |

- 일반 등급: 목록 · 상세는 `show_member_price`가 거짓이라 정가 칸만 보이고(`context_processors.py:11`), 장바구니 · 주문은 `tier == "gold"`가 아니면 정가를 쓴다(`shop_views.py:68-72, 91-94`). 지금 P1을 지킨다.
- 줄 금액 · 합계: 장바구니 `shop_views.py:73-74`, 주문 `shop_views.py:95-98` 모두 단가 × 수량, 합은 줄 금액의 합 — P3을 지킨다(단, 장바구니 단가 자체가 틀림).

## 2. 원인 — 본 두 금액을 계산으로

| 화면 | 계산 | 결과 | 본 값 |
|---|---|---|---|
| 상세 | 4,350 × (100 − 10) // 100 = 3,915 → 3,915 − 5 = 3,910 | 3,910원 | 3,910원 |
| 장바구니 | `Decimal(4350 × 0.9)` = 3915 → `quantize(1E1, ROUND_HALF_UP)` = 3,920 | 3,920원, × 2 = 7,840원 | 3,920원 / 7,840원 |
| 주문 | `int(4350 × 0.9)` = 3915 → // 10 × 10 = 3,910 | 3,910원, × 2 = 7,820원 | 7,820원 |

→ 원인은 **회원가 규칙이 네 곳에 복사되어 있고, 장바구니만 버림 대신 반올림을 쓴다**는 것이다. 업무 규칙 P2는 「10원 미만 버림」이다. 끝자리가 5 이상일 때만 차이가 나므로 5,000원(→ 4,500원)처럼 끝자리가 0인 상품에서는 드러나지 않는다.

## 3. 15%로 바꾸려면 지금 몇 곳을 고치나 — 4곳

| 고칠 곳 | 까닭 |
|---|---|
| `bakery/settings.py:69` 설정 | 운영팀이 바꾸는 한 줄 |
| `catalog/shop_views.py:70` 장바구니 `0.9` | 설정을 읽지 않는다 |
| `catalog/shop_views.py:92` 주문 `0.9` | 설정을 읽지 않는다 |
| `templates/partials/header_extra.html:11` 배너 「10%」 | 글자로 적었다 |

- 설정 참조 2곳(`shop_views.py:17` · `member.py:16`), 하드코딩 3곳(`shop_views.py:70` · `:92` · `header_extra.html:11`). 측정(`measure.py 2`)도 같다: 15%로 덮어쓰면 목록 · 상세만 따라온다(2/5).

## 4. 고칠 방법 두 가지

| | 방법 A — 금액 규칙 모듈 `catalog/pricing.py`(추천) | 방법 B — 템플릿 필터 `member.py`를 규칙의 자리로 |
|---|---|---|
| 하는 일 | `discount_rate(tier)`(설정을 읽는 유일한 곳) · `member_price(price, tier)`(할인 + 10원 미만 버림)를 둔다. 목록 필터 · 상세 · 장바구니 · 주문이 `member_price`를, 컨텍스트 프로세서가 `discount_rate`를 불러 배너에 넘긴다 | `member.py`의 함수를 뷰와 컨텍스트 프로세서가 가져다 쓴다 |
| 설정 참조 · 하드코딩 | 1곳 · 0곳 | 1곳 · 0곳 |
| 바꾸는 파일 | 5개(새 파일 1) | 4개 |
| 위험 · 단점 | 파일이 하나 는다 | 화면 표시용 템플릿 태그가 주문 저장 금액의 주인이 된다 — 다음 사람이 「표시만 하는 곳」으로 알고 고칠 위험 |

- 추천: **방법 A**. 금액 규칙의 자리가 이름으로 드러나고, 뷰 · 필터 · 배너가 같은 함수를 부른다.
- 쓰면 안 되는 방법: 설정값 변경(제약 3), 템플릿에서 할인율 숫자를 계산 · 적기(제약 2), 금액 표시 형식 변경(제약 4).

## 5. 범위

- 바꿀 파일: `catalog/pricing.py`(새 파일) · `catalog/shop_views.py` · `catalog/templatetags/member.py` · `catalog/context_processors.py` · `templates/partials/header_extra.html`
- 건드리지 않을 파일: `bakery/settings.py` · `catalog/views.py` · `catalog/models.py` · `templates/catalog/*.html` · `catalog/templatetags/bakery_format.py` · `reservations/` · seed · 검증 도구 · 제공 테스트 도구
- 고친 코드가 닿는 화면: 목록(회원가 칸) · 상세 · 장바구니 · 주문 완료 · 모든 화면의 헤더 배너
- 사용처 검색: `member_price` 필터는 `product_list.html:22`에서만, `header_extra.html`은 `base.html:57`에서(모든 화면), 컨텍스트 프로세서 `member`는 `bakery/settings.py:43`에서 모든 템플릿에 넣는다.

## 6. 영향을 받는 기능(= 지킬 기능 후보)

| 기능 | 번호 | 지금 |
|---|---|---|
| 일반 등급은 모든 화면에서 정가(목록 · 상세 · 장바구니 · 주문), 배너 없음 | P1 | 맞음 |
| 골드 회원가 = 할인 + 10원 미만 버림(목록 · 상세 · 주문) | P2 | 맞음 |
| 줄 금액 = 단가 × 수량, 합계 = 줄 금액의 합(장바구니 · 주문) | P3 | 맞음 |
| 헤더 배너의 할인율 = 실제 할인율 | P4 | 맞음(10%일 때만) |
| 장바구니 단가 = 상세 회원가 | C1 | **틀림** |
| 설정만 바꾸면 다섯 화면이 따라감 | G1 | **틀림**(2/5) |
| 설정 한 곳에서만 읽고 하드코딩 없음 | G2 | **틀림**(2곳 · 3곳) |

- 체크리스트(`notes/keep-2.md`)에는 예시 한 줄(일반 등급 정가)만 있다. P2 · P3 · P4와 일반 등급의 장바구니 · 주문 · 배너 줄을 더해야 한다.
