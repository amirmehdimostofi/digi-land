"""Shared site views (language switch, etc.)."""

from urllib.parse import urlsplit

from django.conf import settings
from django.http import HttpResponseRedirect
from django.urls import translate_url
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import activate, check_for_language, get_language_from_path
from django.views.decorators.http import require_POST


@require_POST
def set_language(request):
    """
    Language switch that works with i18n_patterns(prefix_default_language=False).

    Django's built-in set_language fails here: LocaleMiddleware forces the default
    language on unprefixed paths like /i18n/setlang/, so translate_url cannot
    resolve /fa/... and the user stays stuck in Persian.
    """
    next_url = request.POST.get("next") or request.GET.get("next") or "/"
    if not url_has_allowed_host_and_scheme(
        url=next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        referer = request.META.get("HTTP_REFERER")
        if url_has_allowed_host_and_scheme(
            url=referer,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            next_url = referer
        else:
            next_url = "/"

    lang_code = request.POST.get("language", "")
    if not (lang_code and check_for_language(lang_code)):
        return HttpResponseRedirect(next_url)

    # Activate the language of the page being left so prefixed URLs resolve.
    path_lang = get_language_from_path(urlsplit(next_url).path)
    if path_lang:
        activate(path_lang)

    next_url = translate_url(next_url, lang_code)
    response = HttpResponseRedirect(next_url)
    response.set_cookie(
        settings.LANGUAGE_COOKIE_NAME,
        lang_code,
        max_age=settings.LANGUAGE_COOKIE_AGE,
        path=settings.LANGUAGE_COOKIE_PATH,
        domain=settings.LANGUAGE_COOKIE_DOMAIN,
        secure=settings.LANGUAGE_COOKIE_SECURE,
        httponly=settings.LANGUAGE_COOKIE_HTTPONLY,
        samesite=settings.LANGUAGE_COOKIE_SAMESITE,
    )
    return response
