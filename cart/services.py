"""Cart operations kept here so views stay thin and apps stay decoupled."""

from __future__ import annotations

from decimal import Decimal

from django.db import transaction
from django.http import HttpRequest

from catalog.models import Product

from .models import Cart, CartItem, Order, OrderItem


def _ensure_session(request: HttpRequest) -> str:
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def get_or_create_cart(request: HttpRequest) -> Cart:
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return cart

    session_key = _ensure_session(request)
    cart, _ = Cart.objects.get_or_create(session_key=session_key, user=None)
    return cart


def add_to_cart(request: HttpRequest, product: Product, quantity: int = 1) -> CartItem:
    quantity = max(1, int(quantity))
    cart = get_or_create_cart(request)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product, defaults={"quantity": quantity})
    if not created:
        item.quantity += quantity
        item.save(update_fields=["quantity"])
    cart.save(update_fields=["updated_at"])
    return item


def update_cart_item(request: HttpRequest, product_id: int, quantity: int) -> None:
    cart = get_or_create_cart(request)
    try:
        item = cart.items.get(product_id=product_id)
    except CartItem.DoesNotExist:
        return
    if quantity <= 0:
        item.delete()
    else:
        item.quantity = quantity
        item.save(update_fields=["quantity"])
    cart.save(update_fields=["updated_at"])


def remove_from_cart(request: HttpRequest, product_id: int) -> None:
    cart = get_or_create_cart(request)
    cart.items.filter(product_id=product_id).delete()
    cart.save(update_fields=["updated_at"])


@transaction.atomic
def merge_session_cart_into_user(request: HttpRequest, user) -> None:
    session_key = request.session.session_key
    if not session_key:
        return

    try:
        guest_cart = Cart.objects.prefetch_related("items").get(session_key=session_key, user=None)
    except Cart.DoesNotExist:
        return

    user_cart, _ = Cart.objects.get_or_create(user=user)
    for item in guest_cart.items.all():
        existing = user_cart.items.filter(product_id=item.product_id).first()
        if existing:
            existing.quantity += item.quantity
            existing.save(update_fields=["quantity"])
        else:
            item.cart = user_cart
            item.save(update_fields=["cart"])

    guest_cart.delete()
    user_cart.save(update_fields=["updated_at"])


@transaction.atomic
def checkout_cart(request: HttpRequest) -> Order:
    if not request.user.is_authenticated:
        raise PermissionError("Login required to checkout")

    cart = get_or_create_cart(request)
    items = list(cart.items.select_related("product"))
    if not items:
        raise ValueError("Cart is empty")

    total = Decimal("0.00")
    order = Order.objects.create(user=request.user, status=Order.STATUS_COMPLETED, total_amount=Decimal("0.00"))
    for item in items:
        unit = item.unit_price
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            unit_price=unit,
        )
        total += unit * item.quantity

    order.total_amount = total
    order.save(update_fields=["total_amount"])
    cart.items.all().delete()
    return order
