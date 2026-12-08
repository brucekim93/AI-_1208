"""문제 2 회원가 — 회귀 테스트(지킬 기능: 고치기 전후 모두 통과).

기대 금액은 업무 규칙(docs/rules-2.md)으로 계산한 값이다. 지금 화면 금액을 베끼지 않았다.
할인율은 설정에서 읽어 식으로 계산한다 — 설정값이 바뀌어도 규칙대로인지 본다.

    호두 깜빠뉴 4,350원  골드 10%: 4,350 × 90 ÷ 100 = 3,915 → 10원 미만 버림 3,910원 (버릴 끝자리 있음)
    버터 브레드 5,000원  골드 10%: 4,500원 (버릴 끝자리 없음)
    우유 식빵   2,990원  골드 10%: 2,691 → 2,690원
    바게트      3,000원  두 상품을 함께 담는 합계 확인용

장바구니 단가는 재현 테스트 C1(알려진 버그)이 본다. 여기서는 장바구니의 줄 금액 · 합계 관계(P3)와 일반 등급만 본다.
"""

import re

from django.conf import settings
from django.test import TestCase

from catalog.tests.factories import make_category, make_product
from catalog.tests.pages import read_rows
from catalog.tests.pricing_flow import screen_prices, set_tier

PRICES = {"walnut-campagne": 4350, "butter-bread": 5000, "milk-loaf": 2990, "baguette": 3000}


def won(text):
    return int(text.replace(",", "").replace("원", ""))


def gold_price(price):
    """P2: 정가 × (100 − 할인율) ÷ 100, 10원 미만 버림."""
    discounted = price * (100 - settings.MEMBER_DISCOUNT_RATES["gold"]) // 100
    return discounted // 10 * 10


def fmt(amount):
    return f"{amount:,}원"


class MemberPriceFeatureTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        bread = make_category("식빵·하드빵", "bread", display_order=1)
        make_product("호두 깜빠뉴", bread, slug="walnut-campagne", price=4350)
        make_product("버터 브레드", bread, slug="butter-bread", price=5000)
        make_product("우유 식빵", bread, slug="milk-loaf", price=2990)
        make_product("바게트", bread, slug="baguette", price=3000)

    # 기능: 일반 등급에는 모든 화면에서 정가가 보인다
    def test_p1_basic_sees_list_price_everywhere(self):
        for slug, price in [("walnut-campagne", 4350), ("milk-loaf", 2990)]:
            with self.subTest(slug=slug):
                seen = screen_prices(self.client, slug, quantity=2, tier="basic")
                expected = {"list": fmt(price), "detail": fmt(price), "cart_unit": fmt(price), "cart_line": fmt(price * 2),
                            "cart_total": fmt(price * 2), "order_unit": fmt(price), "order_total": fmt(price * 2), "banner": ""}
                self.assertEqual(seen, expected, f"일반 등급 {slug} 화면 금액 {seen} (기대 {expected})")

    # 기능: 골드 회원가는 정가에서 할인율만큼 깎고 10원 미만을 버린 값이다
    def test_p2_gold_member_price(self):
        for slug in ["walnut-campagne", "butter-bread", "milk-loaf"]:
            expected = fmt(gold_price(PRICES[slug]))
            with self.subTest(slug=slug):
                seen = screen_prices(self.client, slug, quantity=2, tier="gold")
                shown = {k: seen[k] for k in ("list", "detail", "order_unit")}
                self.assertEqual(shown, {"list": expected, "detail": expected, "order_unit": expected},
                                 f"골드 {slug} 목록 · 상세 · 주문 단가 {shown} (기대 {expected})")
                self.assertNotEqual(seen["list"], fmt(PRICES[slug]), f"골드 {slug} 목록에 정가가 보인다")

    # 기능: 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다
    def test_p3_line_and_total(self):
        for tier, quantity in [("basic", 3), ("gold", 2)]:
            with self.subTest(tier=tier):
                seen = screen_prices(self.client, "walnut-campagne", quantity=quantity, tier=tier)
                self.assertEqual(won(seen["cart_line"]), won(seen["cart_unit"]) * quantity,
                                 f"{tier} 장바구니 줄 금액 {seen['cart_line']} ≠ 단가 {seen['cart_unit']} × {quantity}개")
                self.assertEqual(seen["cart_total"], seen["cart_line"], f"{tier} 장바구니 합계 {seen['cart_total']} ≠ 줄 금액 {seen['cart_line']}")
                self.assertEqual(won(seen["order_total"]), won(seen["order_unit"]) * quantity,
                                 f"{tier} 주문 금액 {seen['order_total']} ≠ 단가 {seen['order_unit']} × {quantity}개")
        # 일반 등급 3개: 4,350원 × 3 = 13,050원 / 골드 2개: 3,910원 × 2 = 7,820원
        seen = screen_prices(self.client, "walnut-campagne", quantity=3, tier="basic")
        self.assertEqual(seen["cart_line"], "13,050원", f"일반 3개 줄 금액 {seen['cart_line']} (기대 13,050원)")
        seen = screen_prices(self.client, "walnut-campagne", quantity=2, tier="gold")
        self.assertEqual(seen["order_total"], fmt(gold_price(4350) * 2), f"골드 2개 주문 금액 {seen['order_total']}")

    # 기능: 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다
    def test_p3_total_of_two_products(self):
        set_tier(self.client, "basic")
        self.client.post("/cart/clear/")
        self.client.post("/cart/add/walnut-campagne/", {"quantity": 2})
        self.client.post("/cart/add/baguette/", {"quantity": 1})
        cart = self.client.get("/cart/").content.decode("utf-8")
        rows = read_rows(cart.replace("<tr data-line=", "<tr data-product="))
        lines = {r["slug"]: r["line_total"] for r in rows}
        self.assertEqual(lines, {"walnut-campagne": "8,700원", "baguette": "3,000원"}, f"장바구니 줄 금액 {lines}")
        total = re.search(r'id="cart-total"[^>]*>(.*?)</', cart).group(1)
        self.assertEqual(total, "11,700원", f"장바구니 합계 {total} (기대 8,700 + 3,000 = 11,700원)")

    # 기능: 헤더 배너의 할인율은 실제로 적용하는 할인율과 같다
    def test_p4_banner_rate(self):
        rate = settings.MEMBER_DISCOUNT_RATES["gold"]
        gold = screen_prices(self.client, "butter-bread", quantity=1, tier="gold")
        self.assertEqual(gold["banner"], f"골드 회원 {rate}% 할인", f"골드 배너 「{gold['banner']}」")
        # 배너의 할인율로 정가를 깎으면 실제 회원가가 나와야 한다(5,000원은 끝자리 버림이 없어 할인율이 그대로 드러난다)
        shown_rate = int(re.search(r"(\d+)%", gold["banner"]).group(1))
        self.assertEqual(won(gold["detail"]), 5000 * (100 - shown_rate) // 100,
                         f"배너 {shown_rate}%와 상세 회원가 {gold['detail']}가 맞지 않는다")
        basic = screen_prices(self.client, "butter-bread", quantity=1, tier="basic")
        self.assertEqual(basic["banner"], "", f"일반 등급에 배너 「{basic['banner']}」가 보인다")
