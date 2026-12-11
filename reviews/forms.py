from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Review


class ReviewForm(forms.ModelForm):
    rating = forms.TypedChoiceField(
        label=_("Rating"),
        coerce=int,
        choices=[(i, f"{i}") for i in range(1, 6)],
        widget=forms.RadioSelect(attrs={"class": "rating-input"}),
    )

    class Meta:
        model = Review
        fields = ("rating", "body")
        widgets = {
            "body": forms.Textarea(
                attrs={
                    "rows": 4,
                    "class": "form-input",
                    "placeholder": _("Share your experience with this product…"),
                }
            ),
        }
        labels = {
            "body": _("Comment"),
        }
