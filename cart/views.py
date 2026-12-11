from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views import View
from django.views.decorators.http import require_POST

from catalog.models import Product

from .services import add_to_cart, checkout_cart, get_or_create_cart, remove_from_cart, update_cart_item


class CartDetailView(View):
    template_name = "cart/cart_detail.html"

    def get(self, request):
        cart = get_or_create_cart(request)
        items = cart.items.select_related("product").all()
        return render(
            request,
            self.template_name,
            {
                "cart": cart,
                "items": items,
            },
        )


@require_POST
def add_item(request, product_id: int):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    quantity = int(request.POST.get("quantity", 1) or 1)
    add_to_cart(request, product, quantity=quantity)
    cart = get_or_create_cart(request)
    msg = _("“%(title)s” was added to your cart.") % {"title": product.truncated_title}

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse(
            {
                "ok": True,
                "message": msg,
                "cart_count": cart.total_quantity,
            }
        )

    messages.success(request, msg)
    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER") or reverse("catalog:product_list")
    return redirect(next_url)


@require_POST
def update_item(request, product_id: int):
    quantity = int(request.POST.get("quantity", 1) or 1)
    update_cart_item(request, product_id, quantity)
    messages.success(request, _("Cart updated."))
    return redirect("cart:detail")


@require_POST
def remove_item(request, product_id: int):
    remove_from_cart(request, product_id)
    messages.info(request, _("Item removed from cart."))
    return redirect("cart:detail")


@login_required
@require_POST
def checkout(request):
    try:
        order = checkout_cart(request)
    except ValueError:
        messages.warning(request, _("Your cart is empty."))
        return redirect("cart:detail")
    messages.success(
        request,
        _("Purchase completed! Order #%(id)s — you can now review purchased products.")
        % {"id": order.pk},
    )
    return redirect("cart:detail")
