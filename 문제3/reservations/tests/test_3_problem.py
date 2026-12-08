"""문제 3 픽업 예약 — 재현 테스트(고치기 전에는 실패가 정상, 고친 뒤 통과).

공통: 본점 08:00~20:00 · 월요일 휴무, 호두 깜빠뉴, 지금 = 2026-12-01(화) 14:00(서울).
C1: 휴무 요일(월요일)은 거절, 휴무가 아닌 일요일은 받는다.
C2: 하루 한도 12개 — 같은 날 11:00에 10개가 있으면 12:00에는 2개까지만 받는다.
"""

from django.test import TestCase

from catalog.tests.factories import make_category, make_product
from reservations.models import DailyCapacity, Reservation
from reservations.tests.flow import at, frozen_now, make_pickup_store, reserve, saved_counts

NOW = "2026-12-01 14:00"
SLUG = "walnut-campagne"
MSG_CLOSED = "선택한 날(월요일)은 본점 휴무일입니다."
MSG_OVER = "선택한 날의 예약 가능 수량을 넘었습니다(남은 수량 2개)."


class PickupProblemTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.store = make_pickup_store("본점", opens=8, closes=20, closed_weekday=0)
        cls.product = make_product("호두 깜빠뉴", make_category("식빵·하드빵", "bread"), slug=SLUG, price=4350)

    def try_reserve(self, quantity, day, time):
        with frozen_now(NOW):
            return reserve(self.client, self.store, SLUG, quantity, day, time)

    def with_prior_10_at_11(self):
        DailyCapacity.objects.create(store=self.store, product=self.product, daily_limit=12)
        Reservation.objects.create(store=self.store, product=self.product, quantity=10,
                                   pickup_at=at("2026-12-02 11:00"), created_at=at(NOW))

    # 기능: 휴무 요일에는 거절하고, 휴무가 아닌 요일에는 받는다
    def test_c1_monday_closed(self):
        result = self.try_reserve(2, "2026-12-07", "11:00")  # E2 월요일
        self.assertEqual(result["message"], MSG_CLOSED, f"월요일 12-07 11:00 2개: 「{result['message']}」 (기대 「{MSG_CLOSED}」)")
        self.assertEqual(saved_counts(), {"reservations": 0, "notifications": 0}, f"휴무일 거절인데 저장 {saved_counts()}")

    # 기능: 휴무 요일에는 거절하고, 휴무가 아닌 요일에는 받는다
    def test_c1_sunday_open(self):
        result = self.try_reserve(2, "2026-12-06", "11:00")  # E3 일요일
        self.assertTrue(result["ok"], f"일요일 12-06 11:00 2개: 「{result['message']}」 (기대 예약 완료)")
        self.assertEqual(saved_counts(), {"reservations": 1, "notifications": 1}, f"저장 {saved_counts()}")

    # 기능: 하루 한도는 시각이 달라도 그날 합계로 센다
    def test_c2_other_time_over_limit(self):
        self.with_prior_10_at_11()
        result = self.try_reserve(3, "2026-12-02", "12:00")  # E8: 10 + 3 > 12
        self.assertEqual(result["message"], MSG_OVER, f"11:00에 10개가 있는 날 12:00 3개: 「{result['message']}」 (기대 「{MSG_OVER}」)")
        self.assertEqual(saved_counts()["reservations"], 1, f"한도 초과 거절인데 예약 {saved_counts()['reservations']}건(기대 먼저 있던 1건)")

    # 기능: 하루 한도는 시각이 달라도 그날 합계로 센다
    def test_c2_other_time_exact_fill(self):
        self.with_prior_10_at_11()
        result = self.try_reserve(2, "2026-12-02", "12:00")  # E9: 10 + 2 = 12
        self.assertTrue(result["ok"], f"11:00에 10개가 있는 날 12:00 2개: 「{result['message']}」 (기대 예약 완료)")
        # 다른 날의 예약은 세지 않는다
        result = self.try_reserve(10, "2026-12-03", "11:00")
        self.assertTrue(result["ok"], f"다른 날 12-03 11:00 10개: 「{result['message']}」 (기대 예약 완료)")
