# 문제 3 — 받으면 안 되는 픽업 예약이 들어온다

## 결론

`reservations/views.py` 하나만 고쳤다. 휴무 요일 비교를 설정과 같은 기준(`weekday()`, 0 = 월요일)으로 맞추고, 하루 한도를 픽업 시각이 아니라 그날(서울 0시 ~ 다음 날 0시 전) 합계로 센다.

## 전후 비교 (`harness\check.py 3 --label after`)

| 항목 | 고치기 전 | 고친 뒤 |
|---|---|---|
| 규칙과 같은 결과 (경우 5개) | 2/5 | 5/5 |
| 회귀 테스트 | 7/7 | 7/7 |
| 재현 테스트 | 실패(정상) | 2/2 |
| 뮤테이션 잡음 | 6/6 | 6/6 |
| `[범위]` | — | 통과 (`reservations/views.py` 1개) |

추가 확인: 같은 날 08:00에 10개가 있을 때 12:00 3개 → 「남은 수량 2개」로 거절 (서울/UTC 날짜 경계 확인).

## 바꾼 앱 코드

- `reservations/views.py:51` — `pickup_date.weekday() == setting.closed_weekday`
- `reservations/views.py:65-73` — `pickup_at__gte=day_start, pickup_at__lt=day_end`로 그날 합계
- 전체 변경: [`fix.patch`](fix.patch)

## 파일 안내

| 단계 | 파일 |
|---|---|
| 0 문제 식별 | `notes/problems-3.md` |
| 1–2 재현 · 원인 · 범위 | `notes/analysis-3.md`, `harness/CONTRACT-3.md`, `prompts/p3-analyze.md` |
| 3 기능 중심 테스트 | `notes/keep-3.md`, `reservations/tests/test_3_features.py`, `reservations/tests/test_3_problem.py`, `prompts/p3-tests.md` |
| 4 수정 | 위 앱 코드, `fix.patch`, `prompts/p3-fix.md` |
| 5 전후 비교 · 리뷰 | `harness/results/measure-*.json`, `notes/review-3.md` |

경로 A(내 스킬) — 스킬 파일은 `../문제1/.claude/skills/`에 있다.
