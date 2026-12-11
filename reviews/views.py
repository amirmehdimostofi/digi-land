from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from catalog.models import Product

from .forms import ReviewForm
from .services import user_can_review_product


@require_POST
@login_required
def create_review(request, product_id: int):
    product = get_object_or_404(Product, pk=product_id, is_active=True)

    if not user_can_review_product(request.user, product):
        messages.error(
            request,
            _("Only customers who purchased this product can leave a review."),
        )
        return redirect(product.get_absolute_url() + "#comments")

    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.product = product
        review.user = request.user
        review.save()
        messages.success(request, _("Thank you! Your review was published."))
    else:
        messages.error(request, _("Please check your rating and comment."))

    return redirect(product.get_absolute_url() + "#comments")


def review_gate(request, product_id: int):
    """Send anonymous users to login, then back to the product comments section."""
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    next_url = product.get_absolute_url() + "#comments"
    if request.user.is_authenticated:
        return redirect(next_url)
    login_url = reverse("accounts:login")
    return redirect(f"{login_url}?next={next_url}")
