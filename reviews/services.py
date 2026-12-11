from cart.models import Order, OrderItem


def user_has_purchased_product(user, product) -> bool:
    if not user.is_authenticated:
        return False
    return OrderItem.objects.filter(
        order__user=user,
        order__status=Order.STATUS_COMPLETED,
        product=product,
    ).exists()


def user_can_review_product(user, product) -> bool:
    return user_has_purchased_product(user, product)
