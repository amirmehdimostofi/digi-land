from django.conf import settings


def site_branding(request):
    return {
        "SITE_NAME": getattr(settings, "SITE_NAME", "Digi Land"),
        "SITE_TAGLINE": getattr(settings, "SITE_TAGLINE", "Any gadget any time"),
    }
