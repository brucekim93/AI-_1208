"""문제 2 회원가 — 재현 테스트(고치기 전에는 실패가 정상, 고친 뒤 통과).

C1: 장바구니 단가가 상세 회원가와 같은가(지금 알려진 버그: 3,920원 ≠ 3,910원)
G1: 할인율을 15%로 덮어쓰면 다섯 화면이 모두 따라가는가
G2: 할인율을 설정 한 곳에서만 읽고 화면 코드에 숫자가 없는가
"""

from django.test import TestCase, override_settings

from catalog.tests.factories import make_category, make_product
from catalog.tests.pricing_flow import screen_prices
from harness.problems.p2_member_price import describe_follow, follow_report, source_report


class MemberPriceProblemTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        bread = make_category("식빵·하드빵", "bread", display_order=1)
        make_product("호두 깜빠뉴", bread, slug="walnut-campagne", price=4350)

    # 기능: 장바구니 단가도 상세 화면의 회원가와 같다
    def test_c1_cart_unit_equals_detail(self):
        seen = screen_prices(self.client, "walnut-campagne", quantity=2, tier="gold")
        # 규칙(P2 · P3): 4,350 × 90 ÷ 100 = 3,915 → 3,910원, 2개 = 7,820원
        self.assertEqual((seen["cart_unit"], seen["cart_total"]), ("3,910원", "7,820원"),
                         f"장바구니 단가 {seen['cart_unit']} · 상세 회원가 {seen['detail']} / 장바구니 합계 {seen['cart_total']} · "
                         f"주문 금액 {seen['order_total']} (기대 3,910원 · 7,820원)")
        self.assertEqual(seen["cart_unit"], seen["detail"], f"장바구니 단가 {seen['cart_unit']} · 상세 회원가 {seen['detail']}")
        self.assertEqual(seen["cart_total"], seen["order_total"], f"장바구니 합계 {seen['cart_total']} · 주문 금액 {seen['order_total']}")

    # 기능: 할인율 설정만 바꾸면 다섯 화면이 모두 따라간다
    def test_g1_screens_follow_setting(self):
        with override_settings(MEMBER_DISCOUNT_RATES={"basic": 0, "gold": 15}):
            report = follow_report(screen_prices(self.client, "walnut-campagne", quantity=2, tier="gold"))
        following = sum(ok for ok, _ in report.values())
        self.assertEqual(following, len(report), describe_follow(report))

    # 기능: 할인율은 설정 한 곳에서만 읽고, 화면 코드에 숫자를 적지 않는다
    def test_g2_single_setting_read_no_literals(self):
        found = source_report()
        reads, literals = found["setting_reads"], found["literals"]
        self.assertEqual((len(reads), len(literals)), (1, 0),
                         f"설정 참조 {len(reads)}곳 · 하드코딩 {len(literals)}곳 (기대 1곳 · 0곳) — 참조 {reads} · 하드코딩 {literals}")
