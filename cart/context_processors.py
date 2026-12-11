from .services import get_or_create_cart


def cart_summary(request):
    try:
        cart = get_or_create_cart(request)
        count = cart.total_quantity
    except Exception:
        count = 0
    return {"cart_item_count": count}
