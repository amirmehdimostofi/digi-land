"""Data assembly for the landing page — keeps views thin and apps decoupled."""

from __future__ import annotations

from django.db.models import Avg, Count, F, Q, Sum
from django.db.models.functions import Coalesce

from catalog.models import Category, Product
from reviews.models import Review

CATEGORY_ICONS = {
    "smartphones": "smartphone",
    "laptops": "laptop",
    "audio": "headphones",
    "wearables": "watch",
    "tablets": "tablet",
    "cameras": "camera",
    "gaming": "gamepad-2",
    "smart-home": "speaker",
    "drones": "radar",
}


def get_landing_context() -> dict:
    active_products = (
        Product.objects.filter(is_active=True)
        .select_related("category")
        .prefetch_related("reviews")
    )

    categories = list(
        Category.objects.annotate(
            product_count=Count("products", filter=Q(products__is_active=True))
        ).order_by("name")
    )
    for cat in categories:
        cat.icon = CATEGORY_ICONS.get(cat.slug, "sparkles")

    # Best sellers: prioritize real order volume, then rating, then curated order
    best_sellers = list(
        active_products.annotate(
            units_sold=Coalesce(Sum("order_items__quantity"), 0),
            avg_score=Coalesce(Avg("reviews__rating"), 0.0),
        ).order_by("-units_sold", "-avg_score", "id")[:8]
    )

    # Hot deals: on-sale products with highest absolute savings
    hot_deals = list(
        active_products.filter(sale_price__isnull=False, sale_price__lt=F("price"))
        .annotate(savings=F("price") - F("sale_price"))
        .order_by("-savings", "id")[:8]
    )

    # Recommended: diverse pick across categories (one per category first)
    recommended: list[Product] = []
    seen_categories: set[int | None] = set()
    for product in active_products.order_by("id"):
        if product.category_id not in seen_categories:
            recommended.append(product)
            seen_categories.add(product.category_id)
        if len(recommended) >= 8:
            break
    if len(recommended) < 8:
        used_ids = {p.id for p in recommended}
        recommended.extend(list(active_products.exclude(id__in=used_ids)[: 8 - len(recommended)]))

    new_arrivals = list(active_products.order_by("-created_at", "-id")[:8])

    hero_product = hot_deals[0] if hot_deals else (best_sellers[0] if best_sellers else None)

    # Positive real reviews (4★ and 5★)
    positive_reviews = list(
        Review.objects.filter(rating__gte=4, product__is_active=True)
        .select_related("product", "user")
        .order_by("-rating", "-created_at")[:6]
    )

    return {
        "categories": categories,
        "best_sellers": best_sellers,
        "recommended_products": recommended,
        "hot_deals": hot_deals,
        "new_arrivals": new_arrivals,
        "hero_product": hero_product,
        "positive_reviews": positive_reviews,
        "total_products": active_products.count(),
        "total_categories": len(categories),
    }
