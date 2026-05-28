from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET

from .emails import send_booking_notification_to_admin
from .forms import BookingForm
from .models import TimeSlot


@require_GET
def barber_slots_json(request, barber_id):
    """Свободные слоты мастера (JSON для формы записи)."""
    slots = TimeSlot.objects.filter(barber_id=barber_id, is_booked=False).order_by(
        "date", "start_time"
    )
    return JsonResponse([{"id": s.pk, "label": str(s)} for s in slots], safe=False)


def booking_create(request):
    """Отдельная страница формы записи (опционально)."""
    barber_id = request.GET.get("barber") or request.POST.get("barber")

    if request.method == "POST":
        form = BookingForm(request.POST, barber_id=barber_id)
        if form.is_valid():
            booking = form.save()
            mail_sent = send_booking_notification_to_admin(booking)
            messages.success(request, "Запись принята!")
            if not mail_sent:
                messages.warning(
                    request,
                    "Письмо админу не отправлено — см. EMAIL_USE_CONSOLE в .env.",
                )
            return redirect(reverse("core:index") + "#booking")
        messages.error(request, "Исправьте ошибки в форме.")
    else:
        form = BookingForm(barber_id=barber_id)

    return render(request, "bookings/booking_form.html", {"booking_form": form})
