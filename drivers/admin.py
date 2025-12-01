from django.contrib import admin
from django.utils import timezone
from django.core.exceptions import PermissionDenied

from uv_charging.admin import admin_site  # Import custom admin site
from .models import Driver


def user_in_group(user, group_name: str) -> bool:
    return user.groups.filter(name=group_name).exists()


@admin.action(description="Soft delete selected drivers")
def soft_delete(modeladmin, request, queryset):
    if user_in_group(request.user, "Attendant"):
        raise PermissionDenied("Attendants cannot delete drivers.")
    queryset.update(deleted_at=timezone.now())


@admin.action(description="Restore selected drivers")
def restore(modeladmin, request, queryset):
    if not (user_in_group(request.user, "Manager") or user_in_group(request.user, "Owner") or request.user.is_superuser):
        raise PermissionDenied("Only Manager or Owner can restore drivers.")
    queryset.update(deleted_at=None)


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "is_internal_driver", "deleted_at")
    list_filter = ("is_internal_driver", "deleted_at")
    search_fields = ("name", "phone")
    actions = [soft_delete, restore]

    # 🔒 Attendants cannot edit drivers at all
    def has_change_permission(self, request, obj=None):
        if user_in_group(request.user, "Attendant"):
            return False
        return super().has_change_permission(request, obj)

    # 🔒 Attendants cannot delete drivers
    def has_delete_permission(self, request, obj=None):
        if user_in_group(request.user, "Attendant"):
            return False
        return super().has_delete_permission(request, obj)

    # 🔒 Attendants can add drivers, but they must ALWAYS be external
    def save_model(self, request, obj, form, change):
        if user_in_group(request.user, "Attendant"):
            obj.is_internal_driver = False  # FORCE external
        super().save_model(request, obj, form, change)

    # 🔒 Hide ‘is_internal_driver’ field from attendants
    def get_fields(self, request, obj=None):
        fields = super().get_fields(request, obj)
        if user_in_group(request.user, "Attendant"):
            return [f for f in fields if f != "is_internal_driver"]
        return fields

    # 🔒 Make is_internal_driver readonly for attendants (safety)
    def get_readonly_fields(self, request, obj=None):
        if user_in_group(request.user, "Attendant"):
            return ("is_internal_driver",)
        return super().get_readonly_fields(request, obj)


# Register with custom admin site for analytics dashboard
admin_site.register(Driver, DriverAdmin)
