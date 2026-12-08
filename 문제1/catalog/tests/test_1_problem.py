"""문제 1 상품 목록 — 재현 테스트(고치기 전에는 실패가 정상, 고친 뒤 통과).

상품 수만 바꿔 같은 목록을 열고, 한 번 열 때의 쿼리 수가 상품 수와 무관한지 본다.
"""

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from catalog.tests.factories import make_category, make_products, make_store

LIST = "/products/"
LIMIT = 8


class ProductListQueryCountTest(TestCase):
    def count_queries(self):
        with CaptureQueriesContext(connection) as captured:
            response = self.client.get(LIST)
        self.assertEqual(response.status_code, 200)
        return len(captured.captured_queries), response.content.count(b"data-product=")

    # 기능: 목록을 여는 쿼리 수가 상품 수와 무관하다
    def test_g1_query_count_independent_of_product_count(self):
        category = make_category("대량", "bulk", display_order=1)
        stores = [make_store(), make_store(), make_store(is_open=False)]
        make_products(5, category=category, stores=stores)
        small, small_rows = self.count_queries()
        make_products(20, category=category, stores=stores)
        large, large_rows = self.count_queries()
        self.assertEqual((small_rows, large_rows), (5, 25), f"목록 행 수 {small_rows}개 · {large_rows}개 (기대 5개 · 25개)")
        message = (f"상품 5개 → 쿼리 {small}개, 상품 25개 → 쿼리 {large}개({large - small}개 증가) "
                   f"— 증가 0개 · {LIMIT}개 이하여야 한다")
        self.assertEqual(large, small, message)
        self.assertLessEqual(large, LIMIT, message)
