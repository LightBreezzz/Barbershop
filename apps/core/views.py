from django.contrib import messages
from django.db.models import Prefetch
from django.shortcuts import redirect, render
from django.urls import reverse

from apps.bookings.forms import BookingForm
from apps.bookings.models import Barber
from apps.bookings.emails import send_booking_notification_to_admin
from apps.reviews.models import Review
from apps.services.models import Product, Service, ServiceCategory

from .forms import ContactForm
from .models import AboutPage, BlogPost, Branch


def _index_context(request, booking_form=None, contact_form=None):
    barber_id = request.GET.get("barber") or request.POST.get("barber")
    categories = ServiceCategory.objects.prefetch_related(
        Prefetch("services", queryset=Service.objects.filter(is_active=True))
    )
    return {
        "about": AboutPage.objects.filter(is_active=True).first(),
        "categories": categories,
        "products": Product.objects.filter(is_active=True)[:12],
        "reviews": Review.objects.filter(is_published=True)[:6],
        "blog_posts": BlogPost.objects.filter(is_published=True)[:3],
        "branches": Branch.objects.filter(is_active=True),
        "barbers": Barber.objects.filter(is_active=True),
        "booking_form": booking_form or BookingForm(barber_id=barber_id),
        "contact_form": contact_form or ContactForm(),
    }


def index(request):
    """Главная: все секции + формы записи и обратной связи."""
    barber_id = request.GET.get("barber")

    if request.method == "POST":
        if request.POST.get("form_type") == "booking":
            booking_form = BookingForm(request.POST, barber_id=barber_id)
            contact_form = ContactForm()
            if booking_form.is_valid():
                booking = booking_form.save()
                mail_sent = send_booking_notification_to_admin(booking)
                messages.success(
                    request,
                    "Запись принята! Мы свяжемся с вами для подтверждения.",
                )
                if not mail_sent:
                    messages.warning(
                        request,
                        "Запись сохранена в системе. Уведомление на почту не ушло — "
                        "проверьте пароль приложения mail.ru в .env или включите EMAIL_USE_CONSOLE=True.",
                    )
                return redirect(reverse("core:index") + "#booking")
            messages.error(request, "Исправьте ошибки в форме записи.")
            return render(
                request,
                "core/index.html",
                _index_context(request, booking_form=booking_form, contact_form=contact_form),
            )

        if request.POST.get("form_type") == "contact":
            contact_form = ContactForm(request.POST)
            booking_form = BookingForm(barber_id=barber_id)
            if contact_form.is_valid():
                contact_form.save()
                messages.success(request, "Сообщение отправлено. Спасибо!")
                return redirect(reverse("core:index") + "#contacts")
            messages.error(request, "Исправьте ошибки в форме обратной связи.")
            return render(
                request,
                "core/index.html",
                _index_context(request, booking_form=booking_form, contact_form=contact_form),
            )

    return render(request, "core/index.html", _index_context(request))


def page_not_found(request, exception):
    return render(request, "404.html", status=404)


def server_error(request):
    return render(request, "500.html", status=500)
