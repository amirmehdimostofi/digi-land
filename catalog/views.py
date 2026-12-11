from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import Avg, Count, DecimalField, F, Q, Sum
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404, render
from django.views import View

from reviews.forms import ReviewForm
from reviews.services import user_can_review_product

from .models import Category, Product


def _parse_decimal(raw: str) -> Decimal | None:
    raw = (raw or "").strip()
    if not raw:
        return None
    try:
        value = Decimal(raw)
        return value if value >= 0 else None
    except InvalidOperation:
        return None


class ProductListView(View):
    template_name = "catalog/product_list.html"

    def get(self, request):
        qs = (
            Product.objects.filter(is_active=True)
            .select_related("category")
            .prefetch_related("reviews")
            .annotate(
                effective_price=Coalesce(
                    "sale_price", "price", output_field=DecimalField(max_digits=10, decimal_places=2)
                ),
                avg_rating=Coalesce(Avg("reviews__rating"), 0.0),
                comments_count=Count("reviews", distinct=True),
                units_sold=Coalesce(Sum("order_items__quantity"), 0),
            )
        )

        categories = Category.objects.all()
        active_category = None
        category_slug = request.GET.get("category", "").strip()
        if category_slug:
            active_category = get_object_or_404(Category, slug=category_slug)
            qs = qs.filter(category=active_category)

        query = request.GET.get("q", "").strip()
        if query:
            qs = qs.filter(
                Q(title__icontains=query)
                | Q(title_fa__icontains=query)
                | Q(short_description__icontains=query)
                | Q(details__icontains=query)
            )

        min_price_raw = request.GET.get("min_price", "").strip()
        max_price_raw = request.GET.get("max_price", "").strip()
        min_price = _parse_decimal(min_price_raw)
        max_price = _parse_decimal(max_price_raw)
        if min_price is not None:
            qs = qs.filter(effective_price__gte=min_price)
        if max_price is not None:
            qs = qs.filter(effective_price__lte=max_price)

        min_rating_raw = request.GET.get("min_rating", "").strip()
        try:
            min_rating = float(min_rating_raw) if min_rating_raw else None
        except ValueError:
            min_rating = None
        if min_rating is not None and min_rating > 0:
            qs = qs.filter(avg_rating__gte=min_rating)

        on_sale = request.GET.get("on_sale") == "1"
        if on_sale:
            qs = qs.filter(sale_price__isnull=False, sale_price__lt=F("price"))

        in_stock = request.GET.get("in_stock") == "1"
        if in_stock:
            qs = qs.filter(stock__gt=0)

        has_reviews = request.GET.get("has_reviews") == "1"
        if has_reviews:
            qs = qs.filter(comments_count__gt=0)

        sort = request.GET.get("sort", "newest").strip()
        sort_map = {
            "newest": ("-created_at", "-id"),
            "price_asc": ("effective_price", "id"),
            "price_desc": ("-effective_price", "id"),
            "rating_desc": ("-avg_rating", "-comments_count", "id"),
            "most_reviewed": ("-comments_count", "-avg_rating", "id"),
            "best_selling": ("-units_sold", "-avg_rating", "id"),
        }
        qs = qs.order_by(*sort_map.get(sort, sort_map["newest"]))

        has_active_filters = any(
            [
                active_category,
                query,
                min_price is not None,
                max_price is not None,
                min_rating is not None and min_rating > 0,
                on_sale,
                in_stock,
                has_reviews,
                sort != "newest",
            ]
        )

        paginator = Paginator(qs, settings.PRODUCTS_PER_PAGE)
        page_obj = paginator.get_page(request.GET.get("page"))

        return render(
            request,
            self.template_name,
            {
                "page_obj": page_obj,
                "products": page_obj.object_list,
                "categories": categories,
                "active_category": active_category,
                "query": query,
                "min_price": min_price_raw,
                "max_price": max_price_raw,
                "min_rating": min_rating_raw,
                "on_sale": on_sale,
                "in_stock": in_stock,
                "has_reviews": has_reviews,
                "sort": sort,
                "has_active_filters": has_active_filters,
            },
        )


class ProductDetailView(View):
    template_name = "catalog/product_detail.html"

    def get(self, request, slug):
        product = get_object_or_404(
            Product.objects.prefetch_related("images", "reviews__user"),
            slug=slug,
            is_active=True,
        )
        gallery = list(product.images.all())
        if not gallery:
            gallery = [
                type(
                    "Img",
                    (),
                    {"image_url": product.cover_image_url, "alt_text": product.title},
                )()
            ]

        reviews_qs = product.reviews.select_related("user").all()
        paginator = Paginator(reviews_qs, settings.COMMENTS_PER_PAGE)
        comments_page = paginator.get_page(request.GET.get("comments_page"))

        can_review = user_can_review_product(request.user, product)
        review_form = ReviewForm() if can_review else None

        return render(
            request,
            self.template_name,
            {
                "product": product,
                "gallery": gallery,
                "comments_page": comments_page,
                "can_review": can_review,
                "review_form": review_form,
            },
        )
