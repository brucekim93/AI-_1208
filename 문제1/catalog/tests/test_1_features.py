"""문제 1 상품 목록 — 회귀 테스트(지킬 기능: 고치기 전후 모두 통과).

기대값은 업무 규칙(docs/rules-1.md)으로 계산한 값이다. 지금 화면 값을 베끼지 않았다.
데이터는 기능마다 맞는 코드와 틀린 코드에서 결과가 갈리는 것만 담았다(상품 6개).

    종류: 식빵(2)을 케이크(1)보다 먼저 만든다 — 저장 순서와 표시 순서가 다르게
    매장: 본점 · 강남점(영업), 수원점(휴업)
    호두 롤(케이크)     재료 5개(넣은 순서 ≠ 가나다순) · 재고 3 + 4 + 휴업 10 · 리뷰 4, 4, 5, 4 + 숨김 1
    녹차 롤(케이크)     재료 딱 3개(넣은 순서 ≠ 가나다순) · 영업 재고 1개 · 리뷰 1개
    가나슈 케이크(케이크) 재료 없음 · 영업 재고 0 + 휴업 5 · 숨김 리뷰만 1개
    단팥빵(케이크)      판매 중지
    우유 식빵(식빵)     재료 4개 · 강남 재고 2 · 리뷰 없음
    바게트(식빵)       재료 2개 · 영업 매장 재고 0 + 0 · 리뷰 3, 4 + 숨김 5
"""

import re

from django.test import TestCase

from catalog.models import Review, Stock
from catalog.tests.factories import make_category, make_product, make_store
from catalog.tests.pages import by_name, names, read_rows

LIST = "/products/"
RATING_HEAD = re.compile(r"<h2>리뷰\s*<span[^>]*>(.*?)</span>", re.S)


class ProductListFeatureTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        bread = make_category("식빵", "bread", display_order=2)  # 먼저 만들어 저장 순서 ≠ 표시 순서
        cake = make_category("케이크", "cake", display_order=1)
        cls.main = make_store("본점")
        cls.gangnam = make_store("강남점")
        cls.suwon = make_store("수원점", is_open=False)
        # 같은 종류 안에서도 이름순과 다르게 넣는다(호두 → 녹차 → 가나슈)
        cls.walnut = make_product(
            "호두 롤", cake, slug="walnut-roll", price=4350,
            ingredients=["호두", "버터", "밀가루", "설탕", "달걀"],
            stocks=[(cls.main, 3), (cls.gangnam, 4), (cls.suwon, 10)],
            reviews=[4, 4, 5, 4, (1, True)],
        )
        cls.greentea = make_product(
            "녹차 롤", cake, slug="greentea-roll",
            ingredients=["우유", "녹차", "밀가루"],
            stocks=[(cls.main, 1)],
            reviews=[5],
        )
        cls.ganache = make_product(
            "가나슈 케이크", cake, slug="ganache-cake",
            stocks=[(cls.main, 0), (cls.suwon, 5)],
            reviews=[(2, True)],
        )
        make_product("단팥빵", cake, slug="redbean-bun", is_active=False, stocks=[(cls.main, 9)], reviews=[5])
        cls.milk = make_product(
            "우유 식빵", bread, slug="milk-bread",
            ingredients=["우유", "밀가루", "버터", "설탕"],
            stocks=[(cls.gangnam, 2)],
        )
        cls.baguette = make_product(
            "바게트", bread, slug="baguette",
            ingredients=["밀가루", "소금"],
            stocks=[(cls.main, 0), (cls.gangnam, 0)],
            reviews=[3, 4, (5, True)],
        )

    def rows(self, url=LIST):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, f"{url} 응답 코드 {response.status_code}")
        return by_name(read_rows(response.content))

    def detail_rating(self, slug):
        html = self.client.get(f"/products/{slug}/").content.decode("utf-8")
        found = RATING_HEAD.search(html)
        self.assertIsNotNone(found, f"/products/{slug}/ 에서 리뷰 머리의 별점을 찾지 못함")
        return " ".join(found.group(1).split())

    # 기능: 판매 중인 상품만 목록에 보인다
    def test_r1_inactive_hidden(self):
        listed = names(read_rows(self.client.get(LIST).content))
        self.assertNotIn("단팥빵", listed, "판매 중지 상품 「단팥빵」이 전체 목록에 보인다")
        self.assertEqual(len(listed), 5, f"판매 중 5개여야 하는데 {len(listed)}줄")
        cake = names(read_rows(self.client.get(f"{LIST}?category=cake").content))
        self.assertNotIn("단팥빵", cake, "판매 중지 상품 「단팥빵」이 케이크 목록에 보인다")
        self.assertEqual(len(cake), 3, f"케이크 판매 중 3개여야 하는데 {len(cake)}줄")

    # 기능: 종류 순서대로, 같은 종류 안에서는 상품명 가나다순으로 나열한다
    def test_r2_order(self):
        listed = names(read_rows(self.client.get(LIST).content))
        expected = ["가나슈 케이크", "녹차 롤", "호두 롤", "바게트", "우유 식빵"]
        self.assertEqual(listed, expected, f"나열 순서가 {listed} (기대 {expected})")

    # 기능: 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_ingredients(self):
        rows = self.rows()
        cases = {
            "호두 롤": "달걀, 밀가루, 버터 외 2개",   # 5개 → 3개 + 외 2개, 가나다순
            "녹차 롤": "녹차, 밀가루, 우유",          # 딱 3개 → 줄이지 않는다(경계)
            "우유 식빵": "밀가루, 버터, 설탕 외 1개",  # 4개 → 외 1개(경계 한 칸 넘음)
            "바게트": "밀가루, 소금",
            "가나슈 케이크": "",
        }
        for name, expected in cases.items():
            with self.subTest(name=name):
                self.assertEqual(rows[name]["ingredients"], expected,
                                 f"{name} 재료 칸 「{rows[name]['ingredients']}」 (기대 「{expected}」)")

    # 기능: 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_stock_open_stores_only(self):
        rows = self.rows()
        cases = {
            "호두 롤": "7개",        # 3 + 4, 휴업 수원점 10은 뺀다
            "녹차 롤": "1개",        # 경계: 1개면 품절이 아니다
            "우유 식빵": "2개",
            "가나슈 케이크": "품절",   # 영업 0 + 휴업 5 → 품절
            "바게트": "품절",        # 영업 매장 0 + 0 → 품절(경계)
        }
        for name, expected in cases.items():
            with self.subTest(name=name):
                self.assertEqual(rows[name]["stock"], expected,
                                 f"{name} 재고 칸 「{rows[name]['stock']}」 (기대 「{expected}」)")

    # 기능: 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_stock_in_category_list(self):
        rows = self.rows(f"{LIST}?category=cake")
        self.assertEqual(rows["호두 롤"]["stock"], "7개", f"케이크 목록 호두 롤 재고 「{rows['호두 롤']['stock']}」 (기대 「7개」)")
        self.assertEqual(rows["가나슈 케이크"]["stock"], "품절", "케이크 목록 가나슈 케이크가 품절이 아니다")

    # 기능: 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_rating_in_list(self):
        rows = self.rows()
        cases = {
            "호두 롤": "4.3 (4)",        # (4+4+5+4)/4 = 4.25 → 5 이상 올림 4.3, 숨김 1개 뺌
            "녹차 롤": "5.0 (1)",        # 리뷰 1개(경계)
            "바게트": "3.5 (2)",         # (3+4)/2, 숨김 5 뺌
            "가나슈 케이크": "리뷰 없음",   # 숨김 리뷰만 있다
            "우유 식빵": "리뷰 없음",      # 리뷰 0개(경계)
        }
        for name, expected in cases.items():
            with self.subTest(name=name):
                self.assertEqual(rows[name]["rating"], expected,
                                 f"{name} 별점 칸 「{rows[name]['rating']}」 (기대 「{expected}」)")

    # 기능: 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_rating_in_detail(self):
        cases = {"walnut-roll": "4.3 (4)", "greentea-roll": "5.0 (1)", "baguette": "3.5 (2)",
                 "ganache-cake": "리뷰 없음", "milk-bread": "리뷰 없음"}
        for slug, expected in cases.items():
            with self.subTest(slug=slug):
                shown = self.detail_rating(slug)
                self.assertEqual(shown, expected, f"상품 상세 {slug} 별점 「{shown}」 (기대 「{expected}」)")

    # 기능: 상품명을 누르면 그 상품의 상세 화면으로 간다
    def test_r6_name_links_to_detail(self):
        for row in read_rows(self.client.get(LIST).content):
            with self.subTest(name=row["name"]):
                self.assertEqual(row["href"], f"/products/{row['slug']}/",
                                 f"{row['name']} 링크 {row['href']} (기대 /products/{row['slug']}/)")
                response = self.client.get(row["href"])
                self.assertEqual(response.status_code, 200, f"{row['href']} 응답 코드 {response.status_code}")
                self.assertIn(f'<h1 id="product-name">{row["name"]}</h1>', response.content.decode("utf-8"),
                              f"{row['href']} 가 {row['name']} 상세가 아니다")

    # 기능: 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다
    def test_r7_changes_show_on_next_request(self):
        before = self.rows()
        self.assertEqual(before["호두 롤"]["stock"], "7개")
        Stock.objects.filter(store=self.main, product=self.walnut).update(quantity=8)
        Stock.objects.filter(store=self.main, product=self.baguette).update(quantity=5)
        Review.objects.create(product=self.milk, rating=4)
        Review.objects.create(product=self.walnut, rating=1)
        after = self.rows()
        self.assertEqual(after["호두 롤"]["stock"], "12개", f"본점 재고 3 → 8 뒤 「{after['호두 롤']['stock']}」 (기대 「12개」)")
        self.assertEqual(after["바게트"]["stock"], "5개", f"품절이던 바게트 재고 0 → 5 뒤 「{after['바게트']['stock']}」 (기대 「5개」)")
        self.assertEqual(after["우유 식빵"]["rating"], "4.0 (1)", f"리뷰를 단 뒤 「{after['우유 식빵']['rating']}」 (기대 「4.0 (1)」)")
        # (4+4+5+4+1)/5 = 3.6
        self.assertEqual(after["호두 롤"]["rating"], "3.6 (5)", f"리뷰를 단 뒤 「{after['호두 롤']['rating']}」 (기대 「3.6 (5)」)")
        self.assertEqual(self.detail_rating("walnut-roll"), "3.6 (5)", "리뷰를 단 뒤 상세 별점이 바로 바뀌지 않았다")
