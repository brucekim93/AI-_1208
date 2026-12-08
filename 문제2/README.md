# 문제 2 — 골드 회원 금액이 화면마다 다르다 (복사된 회원가 규칙)

## 결론

화면마다 복사돼 있던 회원 할인 계산(하드코딩 할인율 포함)을 `catalog/pricing.py` 한 곳으로 모았다. 모든 화면이 설정(`MEMBER_DISCOUNT_RATES`)을 따르고 같은 금액을 보여 준다.

## 전후 비교 (`harness\check.py 2 --label after`)

| 항목 | 고치기 전 | 고친 뒤 |
|---|---|---|
| 장바구니 단가 (골드) | 3,920원 | 3,910원 |
| 할인 설정을 따르는 화면 | 2/5 | 5/5 |
| 설정 읽는 곳 / 하드코딩 | 2 / 3 | 1 / 0 |
| 할인율 15%로 바꿀 때 고칠 곳 | 4 | 1 |
| 뮤테이션 잡음 | 4/4 | 2/2 |
| `[범위]` | — | 통과 |

## 바꾼 앱 코드

- `catalog/pricing.py` (새 파일) — `discount_rate(tier)`, `member_price(price, tier)`: 할인 후 10원 미만 버림.
- `catalog/shop_views.py` — 자체 계산 대신 `pricing.member_price` 사용.
- `catalog/templatetags/member.py` — pricing 모듈에 위임.
- `catalog/context_processors.py` — `member_discount_rate` 제공.
- `templates/partials/header_extra.html` — `골드 회원 {{ member_discount_rate }}% 할인` (하드코딩 제거).
- 전체 변경: [`fix.patch`](fix.patch)

## 파일 안내

| 단계 | 파일 |
|---|---|
| 0 문제 식별 | `notes/problems-2.md` |
| 1–2 재현 · 원인 · 범위 | `notes/analysis-2.md`, `harness/CONTRACT-2.md`, `prompts/p2-analyze.md` |
| 3 기능 중심 테스트 | `notes/keep-2.md`, `catalog/tests/test_2_features.py`, `catalog/tests/test_2_problem.py`, `prompts/p2-tests.md` |
| 4 수정 | 위 앱 코드, `fix.patch`, `prompts/p2-fix.md` |
| 5 전후 비교 · 리뷰 | `harness/results/measure-*.json`, `notes/review-2.md` |

경로 A(내 스킬) — 스킬 파일은 `../문제1/.claude/skills/`에 있다.
