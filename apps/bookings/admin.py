import csv

from django.contrib import admin, messages
from django.http import HttpResponse

from .models import Barber, Booking, TimeSlot


class TimeSlotInline(admin.TabularInline):
    model = TimeSlot
    extra = 2
    fields = ("date", "start_time", "is_booked")
    ordering = ("date", "start_time")


@admin.register(Barber)
class BarberAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active", "order")
    list_editable = ("is_active", "order")
    list_filter = ("is_active",)
    search_fields = ("name",)
    inlines = [TimeSlotInline]


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ("barber", "date", "start_time", "is_booked")
    list_filter = ("barber", "date", "is_booked")
    date_hierarchy = "date"
    ordering = ("-date", "start_time")
    search_fields = ("barber__name",)


@admin.action(description="Экспорт выбранных в CSV")
def export_bookings_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="bookings.csv"'
    response.write("\ufeff")  # BOM для корректного открытия в Excel
    writer = csv.writer(response)
    writer.writerow(
        [
            "ID",
            "Клиент",
            "Телефон",
            "Email",
            "Мастер",
            "Дата",
            "Время",
            "Услуги",
            "Статус",
            "Создана",
        ]
    )
    qs = queryset.select_related("barber", "time_slot").prefetch_related("services")
    for booking in qs:
        services = ", ".join(s.name for s in booking.services.all())
        slot = booking.time_slot
        writer.writerow(
            [
                booking.pk,
                booking.client_name,
                booking.phone,
                booking.email,
                booking.barber.name,
                slot.date.strftime("%d.%m.%Y"),
                slot.start_time.strftime("%H:%M"),
                services,
                booking.get_status_display(),
                booking.created_at.strftime("%d.%m.%Y %H:%M"),
            ]
        )
    return response


@admin.action(description="Подтвердить")
def confirm_bookings(modeladmin, request, queryset):
    count = 0
    for booking in queryset.exclude(status=Booking.Status.CANCELLED):
        if booking.status != Booking.Status.CONFIRMED:
            booking.status = Booking.Status.CONFIRMED
            booking.save(update_fields=["status", "updated_at"])
            count += 1
    modeladmin.message_user(request, f"Подтверждено записей: {count}", messages.SUCCESS)


@admin.action(description="Отменить")
def cancel_bookings(modeladmin, request, queryset):
    count = 0
    for booking in queryset.exclude(status=Booking.Status.CANCELLED):
        booking.status = Booking.Status.CANCELLED
        booking.save(update_fields=["status", "updated_at"])
        count += 1
    modeladmin.message_user(request, f"Отменено записей: {count}", messages.WARNING)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "client_name",
        "phone",
        "barber",
        "slot_datetime",
        "status",
        "created_at",
    )
    list_filter = ("status", "barber", "time_slot__date")
    search_fields = ("client_name", "phone", "email")
    date_hierarchy = "created_at"
    filter_horizontal = ("services",)
    readonly_fields = ("created_at", "updated_at")
    actions = [confirm_bookings, cancel_bookings, export_bookings_csv]
    autocomplete_fields = ("barber", "time_slot")

    fieldsets = (
        ("Клиент", {"fields": ("client_name", "phone", "email")}),
        ("Запись", {"fields": ("barber", "time_slot", "services", "status", "comment")}),
        ("Служебное", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )

    @admin.display(description="Дата и время")
    def slot_datetime(self, obj):
        slot = obj.time_slot
        return f"{slot.date:%d.%m.%Y} {slot.start_time:%H:%M}"

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("barber", "time_slot")
