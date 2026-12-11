from django.contrib import admin
from .models import Appointment, Barber, GalleryImage, Service

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "duration", "order", "active"); list_editable = ("price", "duration", "order", "active")

@admin.register(Barber)
class BarberAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "order", "active"); list_editable = ("order", "active")

@admin.register(GalleryImage)
class GalleryAdmin(admin.ModelAdmin):
    list_display = ("__str__", "order"); list_editable = ("order",)

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("date", "start", "name", "phone", "service", "barber", "status")
    list_filter = ("status", "barber", "date"); date_hierarchy = "date"; search_fields = ("name", "phone", "email")
    actions = ["confirm", "cancel"]
    @admin.action(description="Mark selected as confirmed")
    def confirm(self, request, qs): qs.update(status="confirmed")
    @admin.action(description="Mark selected as cancelled")
    def cancel(self, request, qs): qs.update(status="cancelled")
