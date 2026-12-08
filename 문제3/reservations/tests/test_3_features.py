"""문제 3 픽업 예약 — 회귀 테스트(지킬 기능: 고치기 전후 모두 통과).

기대 결과는 업무 규칙(docs/rules-3.md)으로 정한 결과다. 지금 화면을 베끼지 않았다.
공통: 본점 08:00~20:00 · 월요일 휴무, 호두 깜빠뉴, 지금 = 2026-12-01(화) 14:00(서울).
픽업 날짜는 화~토만 쓴다 — 월요일 · 일요일은 이번에 고칠 휴무 요일 판단(재현 테스트 C1)이 걸려 있다.
숫자가 있는 규칙은 받는 값과 한 칸 넘은 값을 둘 다 넣었다.
"""

from django.test import TestCase

from catalog.tests.factories import make_category, make_product
from reservations.models import DailyCapacity, Reservation
from reservations.tests.flow import at, frozen_now, make_pickup_store, reserve, saved_counts

NOW = "2026-12-01 14:00"  # 화요일
SLUG = "walnut-campagne"
MSG_HOURS = "픽업 시각은 08:00~19:30 사이여야 합니다."
MSG_LEAD = "픽업은 지금부터 2시간 뒤부터 예약할 수 있습니다."
MSG_DAYS = "픽업은 오늘부터 7일 이내로만 예약할 수 있습니다."
MSG_QTY = "한 번에 1~10개까지 예약할 수 있습니다."


def msg_over(left):
    return f"선택한 날의 예약 가능 수량을 넘었습니다(남은 수량 {left}개)."


class PickupFeatureTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.store = make_pickup_store("본점", opens=8, closes=20, closed_weekday=0)
        cls.product = make_product("호두 깜빠뉴", make_category("식빵·하드빵", "bread"), slug=SLUG, price=4350)

    def try_reserve(self, quantity, day, time):
        with frozen_now(NOW):
            return reserve(self.client, self.store, SLUG, quantity, day, time)

    def assert_result(self, quantity, day, time, expected):
        """expected가 None이면 예약 완료, 아니면 그 안내 문구로 거절되고 아무것도 저장하지 않아야 한다."""
        before = saved_counts()
        result = self.try_reserve(quantity, day, time)
        if expected is None:
            self.assertTrue(result["ok"], f"{day} {time} {quantity}개: 「{result['message']}」 (기대 예약 완료)")
            after = saved_counts()
            self.assertEqual((after["reservations"] - before["reservations"], after["notifications"] - before["notifications"]), (1, 1),
                             f"{day} {time} {quantity}개 예약 완료인데 저장 {before} → {after} (기대 예약 1건 · 알림 1건)")
        else:
            self.assertEqual(result["message"], expected, f"{day} {time} {quantity}개: 「{result['message']}」 (기대 「{expected}」)")
            self.assertEqual(saved_counts(), before, f"{day} {time} {quantity}개 거절인데 저장이 늘었다")

    def add_prior(self, day_time, quantity):
        Reservation.objects.create(store=self.store, product=self.product, quantity=quantity,
                                   pickup_at=at(day_time), created_at=at(NOW))

    # 기능: 규칙을 모두 지킨 예약은 받고, 예약 1건과 매장 알림 1건을 저장한다
    def test_ok_saves_reservation_and_notification(self):
        result = self.try_reserve(2, "2026-12-02", "11:00")  # E1
        self.assertTrue(result["message"].startswith("예약 완료: 확인 번호 P"), f"결과 「{result['message']}」")
        self.assertEqual(saved_counts(), {"reservations": 1, "notifications": 1}, f"저장 {saved_counts()} (기대 예약 1건 · 알림 1건)")
        reservation = Reservation.objects.get()
        self.assertEqual((reservation.quantity, reservation.pickup_at), (2, at("2026-12-02 11:00")), "저장된 예약 내용이 다르다")
        self.assertIn(reservation.confirmation_code, result["message"], "확인 번호가 결과 문구에 없다")

    # 기능: 픽업 시각은 영업시간 안, 마감 30분 전까지만 받는다
    def test_rp2_business_hours(self):
        self.assert_result(2, "2026-12-02", "19:30", None)       # 마감 30분 전 — 받는다(경계)
        self.assert_result(2, "2026-12-02", "19:31", MSG_HOURS)  # 1분 넘음
        self.assert_result(2, "2026-12-02", "19:45", MSG_HOURS)  # E4
        self.assert_result(2, "2026-12-03", "08:00", None)       # 여는 시각 — 받는다(경계)
        self.assert_result(2, "2026-12-03", "07:59", MSG_HOURS)  # 1분 이름

    # 기능: 픽업은 지금부터 2시간 뒤부터 받는다
    def test_rp3_lead_time(self):
        self.assert_result(2, "2026-12-01", "16:00", None)       # 정확히 2시간 뒤 — 받는다(경계)
        self.assert_result(2, "2026-12-01", "15:59", MSG_LEAD)   # 1분 이름
        self.assert_result(2, "2026-12-01", "15:30", MSG_LEAD)   # E5

    # 기능: 픽업 날짜는 오늘부터 7일 이내만 받는다
    def test_rp4_within_7_days(self):
        self.assert_result(2, "2026-12-08", "11:00", None)       # 7일째(화) — 받는다(경계)
        self.assert_result(2, "2026-12-09", "11:00", MSG_DAYS)   # 8일째(수) — E6
        self.assert_result(2, "2026-11-28", "11:00", MSG_DAYS)   # 지난 날(토)

    # 기능: 한 번에 1~10개만 받는다
    def test_rp5_quantity(self):
        self.assert_result(0, "2026-12-02", "11:00", MSG_QTY)
        self.assert_result(1, "2026-12-02", "11:00", None)
        self.assert_result(10, "2026-12-03", "11:00", None)
        self.assert_result(11, "2026-12-02", "11:00", MSG_QTY)   # E7

    # 기능: 같은 시각에 몰린 예약이 하루 한도를 넘으면 남은 수량을 안내하고 거절한다
    def test_rp6_same_time_limit(self):
        DailyCapacity.objects.create(store=self.store, product=self.product, daily_limit=12)
        self.add_prior("2026-12-02 11:00", 10)
        self.assert_result(3, "2026-12-02", "11:00", msg_over(2))  # 10 + 3 > 12
        self.assert_result(2, "2026-12-02", "11:00", None)         # 10 + 2 = 12 — 한도를 딱 채운다(경계)
        self.assert_result(1, "2026-12-02", "11:00", msg_over(0))  # 이제 남은 수량 0개
        # 한도 행이 없는 상품은 설정의 기본 한도 20개
        DailyCapacity.objects.all().delete()
        self.add_prior("2026-12-04 11:00", 10)
        self.assert_result(10, "2026-12-04", "11:00", None)        # 10 + 10 = 20
        self.assert_result(1, "2026-12-04", "11:00", msg_over(0))  # 21 > 20

    # 기능: 여러 규칙을 함께 어기면 우선순위가 가장 높은 안내 하나만 보인다
    def test_prio_one_message_by_priority(self):
        DailyCapacity.objects.create(store=self.store, product=self.product, daily_limit=12)
        self.add_prior("2026-12-01 15:00", 12)
        cases = [
            (11, "2026-12-09", "19:45", MSG_QTY),    # 수량 · 날짜 · 영업시간 → 수량(RP5)
            (2, "2026-12-09", "07:00", MSG_DAYS),    # 날짜 · 영업시간 → 날짜(RP4)
            (2, "2026-12-01", "07:00", MSG_HOURS),   # 영업시간 · 2시간 → 영업시간(RP2)
            (2, "2026-12-01", "15:00", MSG_LEAD),    # 2시간 · 한도 → 2시간(RP3)
        ]
        for quantity, day, time, expected in cases:
            with self.subTest(case=f"{day} {time} {quantity}개"):
                self.assert_result(quantity, day, time, expected)
