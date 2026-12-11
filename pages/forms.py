from django import forms
from django.utils.translation import gettext_lazy as _

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ("name", "contact", "subject", "message")
        labels = {
            "name": _("Your name"),
            "contact": _("Email or phone"),
            "subject": _("Subject"),
            "message": _("Message"),
        }
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": _("e.g. Alex Morgan"),
                }
            ),
            "contact": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": _("you@example.com or +64…"),
                    "dir": "ltr",
                }
            ),
            "subject": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": _("Order inquiry, product question…"),
                }
            ),
            "message": forms.Textarea(
                attrs={
                    "rows": 4,
                    "class": "form-input",
                    "placeholder": _("Tell us how we can help…"),
                }
            ),
        }
