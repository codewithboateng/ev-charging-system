from django.contrib import admin
from django.urls import path
from django.http import JsonResponse
from django.utils import timezone
from django.core.exceptions import PermissionDenied

from uv_charging.admin import admin_site  # Import custom admin site
from .models import ChargingSession, Station
from vehicles.models import Vehicle


def user_in_group(user, group_name: str) -> bool:
    return user.groups.filter(name=group_name).exists()


def get_user_station(user):
    """
    Return the station assigned to the user, if any.
    Checks common patterns: direct FK on user or on a profile.
    """
    if hasattr(user, "station"):
        return user.station
    profile = getattr(user, "profile", None)
    if profile and hasattr(profile, "station"):
        return profile.station
    return None


@admin.action(description="Soft delete selected sessions (Manager/Owner only)")
def soft_delete(modeladmin, request, queryset):
    if not (
        user_in_group(request.user, "Manager")
        or user_in_group(request.user, "Owner")
        or request.user.is_superuser
    ):
        raise PermissionDenied("Only Manager or Owner can soft delete sessions.")
    queryset.update(deleted_at=timezone.now())


@admin.action(description="Restore selected sessions (Owner only)")
def restore(modeladmin, request, queryset):
    if not (
        user_in_group(request.user, "Owner")
        or request.user.is_superuser
    ):
        raise PermissionDenied("Only Owner can restore sessions.")
    queryset.update(deleted_at=None)


@admin.action(description="Hard delete selected sessions (Owner only)")
def hard_delete(modeladmin, request, queryset):
    if not (
        user_in_group(request.user, "Owner")
        or request.user.is_superuser
    ):
        raise PermissionDenied("Only Owner can hard delete sessions.")
    for obj in queryset.all():
        obj.hard_delete()


@admin.register(ChargingSession)  # Keep for default admin if needed
class ChargingSessionAdmin(admin.ModelAdmin):
    list_display = (
        "vehicle",
        "driver",
        "station",
        "start_time",
        "end_time",
        "kwh_dispensed",
        "amount_paid",
        "payment_method",
        "recorded_by",
        "deleted_at",
    )

    list_filter = (
        "station",
        "payment_method",
        "vehicle__belongs_to_company",
        "deleted_at",
        "start_time",
    )

    search_fields = (
        "vehicle__registration_number",
        "driver__name",
        "momo_reference",
    )

    readonly_fields = ("recorded_by",)

    actions = [soft_delete, restore, hard_delete]

    # 👉 Load our custom JS from charging/static/charging/js/autofill_driver.js
    class Media:
        js = ("charging/js/autofill_driver.js",)

    # 👉 Admin-side AJAX endpoint used by the JS
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                "get-driver/<int:vehicle_id>/",
                self.admin_site.admin_view(self.get_driver),
                name="charging_chargingsession_get_driver",
            ),
        ]
        return custom_urls + urls

    def get_driver(self, request, vehicle_id: int):
        try:
            vehicle = Vehicle.objects.get(pk=vehicle_id)
            return JsonResponse({"driver_id": vehicle.driver_id})
        except Vehicle.DoesNotExist:
            return JsonResponse({"driver_id": None})

    def save_model(self, request, obj, form, change):
        if not change or obj.recorded_by_id is None:
            obj.recorded_by = request.user

        # Server-side safety: if driver is still empty, use vehicle.driver
        if obj.vehicle and not obj.driver:
            obj.driver = obj.vehicle.driver

        # Default station to user's assigned station if not set
        if obj.station is None:
            user_station = get_user_station(request.user)
            if user_station:
                obj.station = user_station

        super().save_model(request, obj, form, change)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """
        Limit station choices for non-owners to their assigned station.
        """
        if db_field.name == "station":
            user_station = get_user_station(request.user)
            if user_station and not (
                user_in_group(request.user, "Owner") or request.user.is_superuser
            ):
                kwargs["queryset"] = Station.objects.filter(pk=user_station.pk)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def has_change_permission(self, request, obj=None):
        if user_in_group(request.user, "Attendant") and obj is not None:
            return False
        return super().has_change_permission(request, obj)


    def has_delete_permission(self, request, obj=None):
        if user_in_group(request.user, "Attendant"):
            return False
        return super().has_delete_permission(request, obj)


# Register with custom admin site for analytics dashboard
admin_site.register(ChargingSession, ChargingSessionAdmin)


@admin.register(Station)
class StationAdmin(admin.ModelAdmin):
    list_display = ("name", "status", "location")
    list_filter = ("status",)
    search_fields = ("name", "location")

    def has_add_permission(self, request):
        if user_in_group(request.user, "Owner") or request.user.is_superuser:
            return True
        return False


# Register station with the custom admin site
admin_site.register(Station, StationAdmin)
