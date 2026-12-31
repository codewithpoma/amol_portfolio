import time

from django import forms
from django.conf import settings
from django.core import signing

from .models import ContactMessage

TIMESTAMP_SALT = "portfolio.contact"
MESSAGE_MAX_LENGTH = 5000


def new_timestamp():
    """Signed time at which the form was shown, so that it cannot be forged."""
    return signing.dumps(time.time(), salt=TIMESTAMP_SALT)


class ContactForm(forms.ModelForm):
    message = forms.CharField(
        max_length=MESSAGE_MAX_LENGTH,
        widget=forms.Textarea(attrs={"rows": 6}),
    )
    # Hidden from people with CSS. Only automated senders fill it in.
    website = forms.CharField(
        required=False,
        label="Leave this field empty",
        widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}),
    )
    rendered_at = forms.CharField(
        required=False, widget=forms.HiddenInput, initial=new_timestamp
    )

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
        }

    @property
    def is_spam(self):
        """True when the hidden trap field was filled in."""
        return bool(self.cleaned_data.get("website"))

    def clean_subject(self):
        # The subject becomes an email header, which must stay on one line.
        return " ".join(self.cleaned_data["subject"].split())

    def clean(self):
        cleaned = super().clean()
        try:
            shown = signing.loads(
                cleaned.get("rendered_at") or "", salt=TIMESTAMP_SALT
            )
        except signing.BadSignature:
            # Give the visitor a fresh timestamp, so that sending again works.
            self.data = self.data.copy()
            self.data[self.add_prefix("rendered_at")] = new_timestamp()
            raise forms.ValidationError(
                "This form could not be verified. Please send it again."
            )
        if time.time() - shown < settings.CONTACT_MIN_SECONDS:
            raise forms.ValidationError(
                "That was very quick. Please wait a few seconds and send it again."
            )
        return cleaned
