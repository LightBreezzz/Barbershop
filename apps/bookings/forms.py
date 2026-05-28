from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import HTML, Column, Field, Layout, Row

from apps.services.models import Service

from .models import Barber, Booking, TimeSlot


class BookingForm(forms.ModelForm):
    """Форма онлайн-записи с выбором мастера и свободного слота."""

    services = forms.ModelMultipleChoiceField(
        queryset=Service.objects.filter(is_active=True),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Услуги",
    )

    class Meta:
        model = Booking
        fields = ("client_name", "phone", "email", "barber", "time_slot", "comment")
        widgets = {
            "comment": forms.Textarea(attrs={"rows": 3, "placeholder": "Пожелания к записи"}),
            "client_name": forms.TextInput(attrs={"placeholder": "Иван"}),
            "phone": forms.TextInput(attrs={"placeholder": "+7 (999) 000-00-00"}),
            "email": forms.EmailInput(attrs={"placeholder": "email@example.com"}),
        }

    def __init__(self, *args, barber_id=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["barber"].queryset = Barber.objects.filter(is_active=True)
        self.fields["barber"].empty_label = "Выберите мастера"

        selected_barber = barber_id
        if not selected_barber and self.data.get("barber"):
            selected_barber = self.data.get("barber")

        if selected_barber:
            self.fields["time_slot"].queryset = TimeSlot.objects.filter(
                barber_id=selected_barber,
                is_booked=False,
            ).order_by("date", "start_time")
        else:
            self.fields["time_slot"].queryset = TimeSlot.objects.none()

        self.fields["time_slot"].empty_label = "Сначала выберите мастера"

        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.form_class = "form-dark"
        self.helper.layout = Layout(
            Row(
                Column(Field("client_name"), css_class="col-12 col-md-6"),
                Column(Field("phone"), css_class="col-12 col-md-6"),
            ),
            Field("email"),
            Row(
                Column(Field("barber"), css_class="col-12 col-md-6"),
                Column(Field("time_slot"), css_class="col-12 col-md-6"),
            ),
            Field("services"),
            Field("comment"),
            HTML('<p class="text-secondary small mb-0">Выберите мастера — доступное время подгрузится автоматически.</p>'),
        )

    def clean(self):
        cleaned = super().clean()
        barber = cleaned.get("barber")
        time_slot = cleaned.get("time_slot")
        if barber and time_slot and time_slot.barber_id != barber.pk:
            raise forms.ValidationError("Выбранный слот не принадлежит этому мастеру.")
        return cleaned

    def save(self, commit=True):
        booking = super().save(commit=commit)
        if commit:
            booking.services.set(self.cleaned_data.get("services", []))
        return booking
