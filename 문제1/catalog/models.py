"""상품 카탈로그: 종류 · 재료 · 매장 · 상품 · 재고 · 리뷰."""

from decimal import ROUND_HALF_UP, Decimal

from django.db import models
from django.db.models import Count, IntegerField, OuterRef, Prefetch, Subquery, Sum
from django.db.models.functions import Coalesce


class Category(models.Model):
    """상품 종류(케이크, 식빵 ...). display_order 순서로 목록에 나온다."""

    name = models.CharField(max_length=50)
    slug = models.SlugField(unique=True)
    display_order = models.PositiveIntegerField()

    class Meta:
        ordering = ["display_order"]

    def __str__(self):
        return self.name


class Ingredient(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Store(models.Model):
    """매장. is_open=False는 휴업 중인 매장(재고가 있어도 팔 수 없다)."""

    name = models.CharField(max_length=50, unique=True)
    is_open = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class ProductQuerySet(models.QuerySet):
    def with_list_values(self):
        """목록 화면용: 종류 · 재료(가나다순) · 영업 매장 재고 합계 · 보이는 리뷰의 수와 별점 합을 미리 읽는다.

        상품이 몇 개든 쿼리 수가 같다(상품 1번 + 재료 1번). 재고와 리뷰는 상품마다 따로 센 하위 쿼리로 붙인다 —
        한 쿼리에서 재고와 리뷰를 함께 JOIN하면 행이 서로 곱해져 합계가 부풀기 때문이다.
        """
        open_stock = (
            Stock.objects.filter(product=OuterRef("pk"), store__is_open=True)
            .values("product")
            .annotate(total=Sum("quantity"))
            .values("total")
        )
        visible_reviews = Review.objects.filter(product=OuterRef("pk"), is_hidden=False).values("product")
        return (
            self.select_related("category")
            .prefetch_related(Prefetch("ingredients", queryset=Ingredient.objects.order_by("name"), to_attr="sorted_ingredients"))
            .annotate(
                open_stock_total=Coalesce(Subquery(open_stock, output_field=IntegerField()), 0),
                visible_review_count=Coalesce(
                    Subquery(visible_reviews.annotate(n=Count("id")).values("n"), output_field=IntegerField()), 0
                ),
                visible_rating_total=Coalesce(
                    Subquery(visible_reviews.annotate(s=Sum("rating")).values("s"), output_field=IntegerField()), 0
                ),
            )
        )


class Product(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    price = models.PositiveIntegerField(help_text="정가(원)")
    is_active = models.BooleanField(default=True, help_text="False면 판매 중지")
    ingredients = models.ManyToManyField(Ingredient, related_name="products", blank=True)

    objects = ProductQuerySet.as_manager()

    def __str__(self):
        return self.name

    # 아래 세 값은 목록에서 with_list_values()로 미리 읽은 값이 있으면 그것을 쓰고(쿼리 없음),
    # 없으면(상품 상세 등) 그 자리에서 계산한다. 규칙(R3~R5)은 두 경우 모두 같은 식을 쓴다.

    @property
    def ingredient_names(self):
        """재료 이름을 가나다순으로 최대 3개, 나머지는 '외 N개'로 줄인다. (요구사항 R3)"""
        if hasattr(self, "sorted_ingredients"):
            names = [i.name for i in self.sorted_ingredients]
        else:
            names = [i.name for i in self.ingredients.order_by("name")]
        if len(names) <= 3:
            return ", ".join(names)
        return f"{', '.join(names[:3])} 외 {len(names) - 3}개"

    @property
    def stock_total(self):
        """영업 중인 매장의 재고만 더한다. 휴업 매장 재고는 팔 수 없으므로 빼야 한다. (요구사항 R4)"""
        if hasattr(self, "open_stock_total"):
            return self.open_stock_total
        total = self.stocks.filter(store__is_open=True).aggregate(total=Sum("quantity"))["total"]
        return total or 0

    @property
    def rating_summary(self):
        """숨김 리뷰를 뺀 평균 별점을 소수 첫째 자리까지(둘째 자리에서 반올림) 보여 준다. (요구사항 R5)"""
        if hasattr(self, "visible_review_count"):
            total, count = self.visible_rating_total, self.visible_review_count
        else:
            agg = self.reviews.filter(is_hidden=False).aggregate(total=Sum("rating"), count=Count("id"))
            total, count = agg["total"], agg["count"]
        if not count:
            return "리뷰 없음"
        average = (Decimal(total) / Decimal(count)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        return f"{average} ({count})"


class Stock(models.Model):
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name="stocks")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="stocks")
    quantity = models.PositiveIntegerField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["store", "product"], name="unique_stock_per_store")]


class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    rating = models.PositiveSmallIntegerField(help_text="1~5")
    body = models.CharField(max_length=200, blank=True)
    is_hidden = models.BooleanField(default=False, help_text="True면 운영자가 숨긴 리뷰(평균에서 뺀다)")


class Order(models.Model):
    """주문. 회원 등급과 주문 금액(원)을 저장한다."""

    tier = models.CharField(max_length=10, help_text="주문할 때의 회원 등급(basic/gold)")
    total = models.PositiveIntegerField(help_text="주문 금액(원)")
    created_at = models.DateTimeField(auto_now_add=True)


class OrderLine(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="lines")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="order_lines")
    quantity = models.PositiveIntegerField()
    unit_price = models.PositiveIntegerField(help_text="주문할 때 적용한 단가(원)")
    line_total = models.PositiveIntegerField()
