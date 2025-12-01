from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from uv_charging.admin import admin_site  # Import custom admin site

# Unregister the default Django User admin
admin.site.unregister(User)

# Re-register with your custom admin
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "first_name", "last_name", "is_staff")
    list_filter = ("is_staff", "is_superuser", "is_active", "groups")
    search_fields = ("username", "email", "first_name", "last_name")


# Register with custom admin site for analytics dashboard
admin_site.register(User, UserAdmin)
