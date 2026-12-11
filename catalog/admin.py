from django.contrib import admin

from .models import Category, Product, ProductImage


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "name_fa", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "price", "sale_price", "is_active", "stock")
    list_filter = ("is_active", "category")
    search_fields = ("title", "title_fa")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ProductImageInline]
