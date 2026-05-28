from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Field, Layout

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ("name", "email", "phone", "message")
        widgets = {
            "message": forms.Textarea(attrs={"rows": 4, "placeholder": "Ваш вопрос или пожелание"}),
            "name": forms.TextInput(attrs={"placeholder": "Имя"}),
            "email": forms.EmailInput(attrs={"placeholder": "email@example.com"}),
            "phone": forms.TextInput(attrs={"placeholder": "Телефон (необязательно)"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["phone"].required = False

        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.form_class = "form-dark"
        self.helper.layout = Layout(
            Field("name"),
            Field("email"),
            Field("phone"),
            Field("message"),
        )
