from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext as _
from django.views import View

from cart.services import merge_session_cart_into_user

from .forms import OTPVerifyForm, PhoneLoginForm
from .models import User
from .services import (
    OTPCooldownError,
    OTPError,
    OTPExpiredError,
    OTPInvalidError,
    normalize_phone,
    request_otp,
    verify_otp,
)


def _otp_sent_message(code: str | None = None) -> str:
    if settings.DEBUG and code:
        return _("Verification code sent. Development code: %(code)s") % {"code": code}
    return _("Verification code sent. Check your phone / server terminal.")


def _safe_next(request, fallback_name: str = "catalog:product_list") -> str:
    candidate = request.POST.get("next") or request.GET.get("next") or ""
    if candidate and url_has_allowed_host_and_scheme(
        candidate, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return candidate
    return reverse(fallback_name)


class LoginView(View):
    template_name = "accounts/login.html"

    def get(self, request):
        if request.user.is_authenticated:
            return redirect(_safe_next(request))
        return render(
            request,
            self.template_name,
            {
                "phone_form": PhoneLoginForm(),
                "otp_form": None,
                "step": "phone",
                "next": request.GET.get("next", ""),
            },
        )

    def post(self, request):
        next_url = _safe_next(request)
        action = request.POST.get("action", "send_otp")

        if action == "send_otp":
            phone_form = PhoneLoginForm(request.POST)
            if not phone_form.is_valid():
                return render(
                    request,
                    self.template_name,
                    {
                        "phone_form": phone_form,
                        "otp_form": None,
                        "step": "phone",
                        "next": next_url,
                    },
                )
            try:
                phone = normalize_phone(phone_form.cleaned_data["phone"])
                otp = request_otp(phone)
            except OTPCooldownError as exc:
                active_code = getattr(exc, "active_code", None)
                messages.warning(request, _(exc.message))
                if settings.DEBUG and active_code:
                    messages.info(
                        request,
                        _("Development code (still valid): %(code)s") % {"code": active_code},
                    )
                otp_form = OTPVerifyForm(initial={"phone": str(phone)})
                return render(
                    request,
                    self.template_name,
                    {
                        "phone_form": phone_form,
                        "otp_form": otp_form,
                        "step": "otp",
                        "phone_display": str(phone),
                        "next": next_url,
                    },
                )
            except (ValueError, OTPError) as exc:
                messages.error(request, _(str(exc)))
                return render(
                    request,
                    self.template_name,
                    {
                        "phone_form": phone_form,
                        "otp_form": None,
                        "step": "phone",
                        "next": next_url,
                    },
                )

            messages.success(request, _otp_sent_message(otp.code))
            otp_form = OTPVerifyForm(initial={"phone": str(phone)})
            return render(
                request,
                self.template_name,
                {
                    "phone_form": PhoneLoginForm(initial={"phone": str(phone)}),
                    "otp_form": otp_form,
                    "step": "otp",
                    "phone_display": str(phone),
                    "next": next_url,
                },
            )

        # verify_otp
        otp_form = OTPVerifyForm(request.POST)
        phone_form = PhoneLoginForm(initial={"phone": request.POST.get("phone", "")})
        if not otp_form.is_valid():
            return render(
                request,
                self.template_name,
                {
                    "phone_form": phone_form,
                    "otp_form": otp_form,
                    "step": "otp",
                    "phone_display": request.POST.get("phone", ""),
                    "next": next_url,
                },
            )

        try:
            phone = normalize_phone(otp_form.cleaned_data["phone"])
            verify_otp(phone, otp_form.cleaned_data["code"])
        except OTPExpiredError as exc:
            messages.error(request, _(exc.message))
            return render(
                request,
                self.template_name,
                {
                    "phone_form": PhoneLoginForm(initial={"phone": str(otp_form.cleaned_data["phone"])}),
                    "otp_form": None,
                    "step": "phone",
                    "next": next_url,
                },
            )
        except OTPInvalidError as exc:
            messages.error(request, _(exc.message))
            return render(
                request,
                self.template_name,
                {
                    "phone_form": phone_form,
                    "otp_form": otp_form,
                    "step": "otp",
                    "phone_display": request.POST.get("phone", ""),
                    "next": next_url,
                },
            )
        except ValueError as exc:
            messages.error(request, _(str(exc)))
            return render(
                request,
                self.template_name,
                {
                    "phone_form": PhoneLoginForm(),
                    "otp_form": None,
                    "step": "phone",
                    "next": next_url,
                },
            )

        user, created = User.objects.get_or_create(phone=phone)
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        merge_session_cart_into_user(request, user)

        if created:
            messages.success(request, _("Welcome to Digi Land! Your profile was created."))
        else:
            messages.success(request, _("Welcome back!"))

        return redirect(next_url)


class LogoutView(View):
    def post(self, request):
        logout(request)
        messages.info(request, _("You have been signed out."))
        return redirect("catalog:product_list")

    def get(self, request):
        return self.post(request)
