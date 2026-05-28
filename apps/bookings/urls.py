from django.urls import path

from . import views

app_name = "bookings"

urlpatterns = [
    path("create/", views.booking_create, name="create"),
    path("slots/<int:barber_id>/", views.barber_slots_json, name="slots"),
]
