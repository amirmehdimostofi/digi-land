from django.contrib import messages
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext as _
from django.views import View

from .forms import ContactForm
from .services import get_landing_context


class HomeView(View):
    template_name = "pages/home.html"

    def get(self, request):
        context = get_landing_context()
        context["contact_form"] = ContactForm()
        return render(request, self.template_name, context)


class ContactView(View):
    template_name = "pages/contact.html"

    def get(self, request):
        return render(request, self.template_name, {"contact_form": ContactForm()})

    def post(self, request):
        form = ContactForm(request.POST)
        next_url = request.POST.get("next") or ""
        is_home_submit = next_url.endswith("#contact")

        if form.is_valid():
            form.save()
            messages.success(
                request,
                _("Thanks for reaching out! Our team will get back to you shortly."),
            )
            if next_url and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
            ):
                return redirect(next_url)
            return redirect("pages:contact")

        messages.error(request, _("Please check the contact form fields and try again."))
        if is_home_submit:
            context = get_landing_context()
            context["contact_form"] = form
            return render(request, "pages/home.html", context)
        return render(request, self.template_name, {"contact_form": form})
