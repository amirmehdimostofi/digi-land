from django import template
from django.utils.translation import get_language

register = template.Library()


@register.inclusion_tag("components/button.html")
def ui_button(
    label,
    href="",
    type="button",
    variant="primary",
    size="md",
    extra_class="",
    name="",
    value="",
    attrs="",
):
    """Shared button used across pages — change once, update everywhere."""
    return {
        "label": label,
        "href": href,
        "type": type,
        "variant": variant,
        "size": size,
        "extra_class": extra_class,
        "name": name,
        "value": value,
        "attrs": attrs,
    }


@register.inclusion_tag("components/product_card.html", takes_context=True)
def product_card(context, product):
    return {
        "product": product,
        "request": context.get("request"),
    }


@register.inclusion_tag("components/pagination.html", takes_context=True)
def ui_pagination(context, page_obj, page_param="page"):
    return {
        "page_obj": page_obj,
        "page_param": page_param,
        "request": context.get("request"),
    }


@register.simple_tag
def localized(obj, field: str) -> str:
    """Return ``field_fa`` when language is Persian and value exists."""
    lang = get_language() or "en"
    if lang.startswith("fa"):
        fa_value = getattr(obj, f"{field}_fa", "") or ""
        if fa_value:
            return fa_value
    return getattr(obj, field, "") or ""


@register.filter
def stars(value) -> str:
    try:
        rating = float(value)
    except (TypeError, ValueError):
        return "☆☆☆☆☆"
    filled = int(round(rating))
    filled = max(0, min(5, filled))
    return "★" * filled + "☆" * (5 - filled)


@register.filter
def money(value) -> str:
    try:
        return f"${float(value):,.2f}"
    except (TypeError, ValueError):
        return "$0.00"
