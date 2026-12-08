import re

from django import forms

# Accepts 09171234567, 639171234567 or +639171234567 (Philippine mobile numbers),
# or any other international number already written as +<country code><digits>.
PH_MOBILE = re.compile(r"^(?:\+63|63|0)(9\d{9})$")
INTERNATIONAL = re.compile(r"^\+[1-9]\d{7,14}$")

MAX_MESSAGE_LENGTH = 480  # about 3 SMS segments


def normalize_phone(raw):
    """Return the number in E.164 format (+639...) or raise ValueError."""
    cleaned = re.sub(r"[\s\-().]", "", raw or "")
    match = PH_MOBILE.match(cleaned)
    if match:
        return "+63" + match.group(1)
    if INTERNATIONAL.match(cleaned):
        return cleaned
    raise ValueError("Enter a valid mobile number, for example 09171234567 or +639171234567.")


class SMSForm(forms.Form):
    phone = forms.CharField(
        label="Recipient phone number",
        max_length=20,
        error_messages={"required": "Please enter the recipient's phone number."},
        widget=forms.TextInput(attrs={"placeholder": "09171234567", "autocomplete": "off"}),
    )
    message = forms.CharField(
        label="Message",
        max_length=MAX_MESSAGE_LENGTH,
        error_messages={"required": "The message cannot be empty."},
        widget=forms.Textarea(attrs={"rows": 5, "id": "id_message"}),
    )

    def clean_phone(self):
        try:
            return normalize_phone(self.cleaned_data["phone"])
        except ValueError as exc:
            raise forms.ValidationError(str(exc))

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if not message:
            raise forms.ValidationError("The message cannot be empty.")
        return message
