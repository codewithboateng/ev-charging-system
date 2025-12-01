from django.contrib import admin
from django.utils import timezone

from uv_charging.admin import admin_site  # Import custom admin site
from .models import Vehicle


@admin.action(description="Soft delete selected vehicles")
def soft_delete(modeladmin, request, queryset):
    queryset.update(deleted_at=timezone.now())


@admin.action(description="Restore selected vehicles")
def restore(modeladmin, request, queryset):
    queryset.update(deleted_at=None)


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ("registration_number", "belongs_to_company", "driver", "deleted_at")
    list_filter = ("belongs_to_company", "deleted_at")
    search_fields = ("registration_number",)
    actions = [soft_delete, restore]


# Register with custom admin site for analytics dashboard
admin_site.register(Vehicle, VehicleAdmin)
