from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from .emails import send_booking_status_to_client
from .models import Booking


@receiver(pre_save, sender=Booking)
def remember_booking_status(sender, instance, **kwargs):
    if instance.pk:
        instance._previous_status = (
            Booking.objects.filter(pk=instance.pk).values_list("status", flat=True).first()
        )
    else:
        instance._previous_status = None


@receiver(post_save, sender=Booking)
def email_client_after_status_change(sender, instance, created, **kwargs):
    if created:
        return
    previous = getattr(instance, "_previous_status", None)
    if previous and previous != instance.status:
        send_booking_status_to_client(instance)
