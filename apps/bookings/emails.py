import logging

from django.conf import settings
from django.core.mail import send_mail
from django.db.models import QuerySet

logger = logging.getLogger(__name__)


def _services_list(services: QuerySet) -> str:
    return ", ".join(s.name for s in services) or "—"


def _safe_send_mail(subject: str, message: str, recipient_list: list[str]) -> bool:
    """
    Отправка письма без падения сайта при ошибке SMTP.
    # [УПРОЩЕНИЕ ДЛЯ КУРСОВОЙ] при сбое запись в БД уже сохранена — пользователь видит успех
    """
    if not recipient_list or not recipient_list[0]:
        return False
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            recipient_list,
            fail_silently=False,
        )
        return True
    except Exception as exc:
        logger.warning("Письмо не отправлено (%s): %s", recipient_list, exc)
        return False


def send_booking_notification_to_admin(booking) -> bool:
    """Письмо админу при новой записи. Возвращает True, если отправлено."""
    recipient = settings.ADMIN_BOOKING_EMAIL
    if not recipient:
        return False

    slot = booking.time_slot
    services = _services_list(booking.services.all())
    subject = f"Новая запись: {booking.client_name}"
    message = (
        f"Клиент: {booking.client_name}\n"
        f"Телефон: {booking.phone}\n"
        f"Email: {booking.email or '—'}\n"
        f"Мастер: {booking.barber}\n"
        f"Дата: {slot.date:%d.%m.%Y} {slot.start_time:%H:%M}\n"
        f"Услуги: {services}\n"
        f"Комментарий: {booking.comment or '—'}\n"
        f"Статус: {booking.get_status_display()}\n"
    )
    return _safe_send_mail(subject, message, [recipient])


def send_booking_status_to_client(booking) -> bool:
    """Письмо клиенту при смене статуса записи."""
    if not booking.email:
        return False

    slot = booking.time_slot
    subject = f"Запись в барбершоп — {booking.get_status_display()}"
    message = (
        f"Здравствуйте, {booking.client_name}!\n\n"
        f"Статус вашей записи изменён: {booking.get_status_display()}.\n"
        f"Мастер: {booking.barber}\n"
        f"Дата и время: {slot.date:%d.%m.%Y} {slot.start_time:%H:%M}\n\n"
        f"Телефон салона уточняйте на сайте.\n"
    )
    return _safe_send_mail(subject, message, [booking.email])
