# 문제 1 — 상품 목록이 점점 느려진다 (N+1 쿼리)

## 결론

상품 목록에서 상품마다 재고 · 리뷰 · 재료를 따로 조회하던 N+1 쿼리를 Subquery 주석과 prefetch로 묶었다. 화면은 그대로이고 쿼리 수는 상품 수와 관계없이 일정해졌다.

## 전후 비교 (`harness\check.py 1 --label after`)

| 항목 | 고치기 전 | 고친 뒤 |
|---|---|---|
| 쿼리 수 (페이지 3종) | 103 / 603 / 3,002 | 4 / 4 / 3 |
| 전체 목록 응답 | 약 4,928 ms | 약 259 ms |
| 화면 해시 동일 | — | 4/4 페이지 |
| 회귀 · 재현 테스트 | 재현 실패(정상) | 모두 통과 |
| 뮤테이션 잡음 | 7/7 | 6/6 |
| `[범위]` | — | 통과 (바꿀 파일만 변경) |

## 바꾼 앱 코드

- `catalog/models.py` — `ProductQuerySet.with_list_values()`: `select_related("category")`, 재료 이름순 Prefetch, 재고 합계 · 공개 리뷰 수 · 별점 합계 Subquery 주석. 속성은 주석이 있으면 그 값을 쓴다.
- `catalog/views.py` — 목록이 `.with_list_values()`를 쓴다.
- `templates/catalog/product_list.html` — `{% with rating=product.rating_summary %}`로 한 번만 계산.
- 전체 변경: [`fix.patch`](fix.patch) (`git diff baseline-1 <수정 커밋>`, notes 제외)

## 파일 안내

| 단계 | 파일 |
|---|---|
| 0 문제 식별 | `notes/problems-1.md` |
| 하네스 · 스킬 | `.claude/skills/*/SKILL.md`, `.claude/settings.local.json`, `prompts/harness.md`, `prompts/skill-*.md` |
| 1–2 재현 · 원인 · 범위 | `notes/analysis-1.md`, `harness/CONTRACT-1.md`, `prompts/p1-analyze.md` |
| 3 기능 중심 테스트 | `notes/keep-1.md`, `catalog/tests/test_1_features.py`, `catalog/tests/test_1_problem.py`, `prompts/p1-tests.md` |
| 4 수정 | 위 앱 코드, `fix.patch`, `prompts/p1-fix.md` |
| 5 전후 비교 · 리뷰 | `harness/results/measure-*.json`, `notes/review-1.md` |

스킬 네 개(`analyze-cause` · `feature-tests` · `fix-issue` · `review-diff`)는 문제 2 · 3에서도 그대로 쓴다.
경로는 실습 앱(`app/`) 기준 상대 경로다.
