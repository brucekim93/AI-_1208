"""회원가 규칙(업무 규칙 docs/rules-2.md P1 · P2)을 정하는 유일한 곳.

목록 필터 · 상품 상세 · 장바구니 · 주문 · 헤더 배너가 모두 이 모듈을 부른다.
할인율은 운영 설정 MEMBER_DISCOUNT_RATES에서만 읽는다(제약 1). 화면 코드에는 할인 숫자 · 끝자리 처리를 적지 않는다(제약 2).
"""

from django.conf import settings


def discount_rate(tier):
    """회원 등급의 할인율(%). 모르는 등급은 할인하지 않는다."""
    return settings.MEMBER_DISCOUNT_RATES.get(tier, 0)


def member_price(price, tier):
    """정가(원)와 회원 등급으로 회원가(원)를 계산한다: 정가 × (100 − 할인율) ÷ 100, 10원 미만 버림(P2).

    할인율이 0인 등급(일반)은 정가 그대로다(P1).
    """
    rate = discount_rate(tier)
    if not rate:
        return price
    discounted = price * (100 - rate) // 100
    return discounted - discounted % 10  # 10원 미만 버림
