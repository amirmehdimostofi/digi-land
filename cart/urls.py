from django.urls import path

from . import views

app_name = "cart"

urlpatterns = [
    path("", views.CartDetailView.as_view(), name="detail"),
    path("add/<int:product_id>/", views.add_item, name="add"),
    path("update/<int:product_id>/", views.update_item, name="update"),
    path("remove/<int:product_id>/", views.remove_item, name="remove"),
    path("checkout/", views.checkout, name="checkout"),
]
