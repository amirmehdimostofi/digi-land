from django import forms
from django.utils.translation import gettext_lazy as _
import phonenumbers

from .countries import get_country_choices, split_e164


class PhoneLoginForm(forms.Form):
    country = forms.ChoiceField(
        label=_("Country"),
        choices=get_country_choices,
        initial="NZ",
        widget=forms.Select(
            attrs={
                "class": "form-input country-select",
                "dir": "ltr",
                "id": "id_country",
            }
        ),
    )
    national_number = forms.CharField(
        label=_("Phone number"),
        max_length=20,
        widget=forms.TextInput(
            attrs={
                "placeholder": _("Phone number without country code"),
                "autocomplete": "tel-national",
                "inputmode": "tel",
                "dir": "ltr",
                "class": "form-input",
                "id": "id_national_number",
            }
        ),
    )

    def __init__(self, *args, **kwargs):
        initial = dict(kwargs.get("initial") or {})
        phone = initial.pop("phone", None)
        if phone and "country" not in initial and "national_number" not in initial:
            try:
                region, national = split_e164(str(phone))
                initial["country"] = region
                initial["national_number"] = national
            except phonenumbers.NumberParseException:
                pass
        kwargs["initial"] = initial
        super().__init__(*args, **kwargs)
        self.fields["country"].choices = get_country_choices()

    def clean_national_number(self):
        raw = self.cleaned_data.get("national_number", "")
        digits = "".join(ch for ch in raw if ch.isdigit())
        if not digits:
            raise forms.ValidationError(_("Enter your phone number."))
        return digits

    def clean(self):
        cleaned = super().clean()
        country = cleaned.get("country")
        national = cleaned.get("national_number")
        if not country or not national:
            return cleaned

        try:
            parsed = phonenumbers.parse(national, country)
        except phonenumbers.NumberParseException:
            raise forms.ValidationError(_("Invalid phone number for the selected country."))

        if not phonenumbers.is_possible_number(parsed):
            raise forms.ValidationError(_("This phone number does not look valid."))
        if not phonenumbers.is_valid_number(parsed):
            raise forms.ValidationError(_("Enter a valid mobile number for the selected country."))

        cleaned["phone"] = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        return cleaned


class OTPVerifyForm(forms.Form):
    phone = forms.CharField(widget=forms.HiddenInput())
    code = forms.CharField(
        label=_("Verification code"),
        max_length=5,
        min_length=5,
        widget=forms.TextInput(
            attrs={
                "placeholder": "•••••",
                "inputmode": "numeric",
                "autocomplete": "one-time-code",
                "dir": "ltr",
                "class": "form-input tracking-widest text-center",
                "maxlength": "5",
            }
        ),
    )
