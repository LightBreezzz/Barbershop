from django.core.exceptions import ValidationError
from django.db import models


class Barber(models.Model):
    name = models.CharField("Имя мастера", max_length=150)
    photo = models.ImageField("Фото", upload_to="barbers/", blank=True)
    bio = models.TextField("О мастере", blank=True)
    is_active = models.BooleanField("Принимает записи", default=True)
    order = models.PositiveSmallIntegerField("Порядок", default=0)

    class Meta:
        verbose_name = "Барбер"
        verbose_name_plural = "Барберы"
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class TimeSlot(models.Model):
    """
    Фиксированный слот времени у мастера.
    # [УПРОЩЕНИЕ ДЛЯ КУРСОВОЙ] слоты создаются вручную в админке, без календаря и API
    """

    barber = models.ForeignKey(
        Barber,
        on_delete=models.CASCADE,
        related_name="time_slots",
        verbose_name="Мастер",
    )
    date = models.DateField("Дата")
    start_time = models.TimeField("Время начала")
    is_booked = models.BooleanField("Занят", default=False)

    class Meta:
        verbose_name = "Слот записи"
        verbose_name_plural = "Слоты записи"
        ordering = ["date", "start_time"]
        constraints = [
            models.UniqueConstraint(
                fields=["barber", "date", "start_time"],
                name="unique_barber_slot",
            ),
        ]

    def __str__(self):
        return f"{self.barber} — {self.date:%d.%m.%Y} {self.start_time:%H:%M}"


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Ожидает"
        CONFIRMED = "confirmed", "Подтверждена"
        CANCELLED = "cancelled", "Отменена"

    client_name = models.CharField("Имя клиента", max_length=150)
    phone = models.CharField("Телефон", max_length=30)
    email = models.EmailField("Email", blank=True)
    barber = models.ForeignKey(
        Barber,
        on_delete=models.PROTECT,
        related_name="bookings",
        verbose_name="Мастер",
    )
    time_slot = models.OneToOneField(
        TimeSlot,
        on_delete=models.PROTECT,
        related_name="booking",
        verbose_name="Слот",
    )
    services = models.ManyToManyField(
        "services.Service",
        related_name="bookings",
        verbose_name="Услуги",
        blank=True,
    )
    comment = models.TextField("Комментарий", blank=True)
    status = models.CharField(
        "Статус",
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField("Создана", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлена", auto_now=True)

    class Meta:
        verbose_name = "Запись"
        verbose_name_plural = "Записи"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.client_name} — {self.time_slot}"

    def clean(self):
        super().clean()
        if not self.time_slot_id or not self.barber_id:
            return
        if self.time_slot.barber_id != self.barber_id:
            raise ValidationError({"barber": "Выбранный мастер не совпадает со слотом."})
        # Слот занят другой записью (не этой)
        existing = getattr(self.time_slot, "booking", None)
        if self.time_slot.is_booked and existing and existing.pk != self.pk:
            raise ValidationError({"time_slot": "Этот слот уже занят."})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
        if self.status == self.Status.CANCELLED:
            self.release_slot()
        elif not self.time_slot.is_booked:
            self.time_slot.is_booked = True
            self.time_slot.save(update_fields=["is_booked"])

    def release_slot(self):
        """Освобождает слот при отмене записи."""
        if self.time_slot.is_booked:
            self.time_slot.is_booked = False
            self.time_slot.save(update_fields=["is_booked"])
