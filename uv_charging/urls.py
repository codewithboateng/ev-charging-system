from django.urls import path, include
from common.views import landing_page, service_worker
from uv_charging.admin import admin_site  # Import custom admin site

urlpatterns = [
    path("", landing_page, name="landing"),
    path("service-worker.js", service_worker, name="service-worker"),
    path("reports/", include("reports.urls")),
    path('admin/', admin_site.urls),  # Use custom admin site with analytics dashboard
    path("admin/reports/", include("reports.urls")),

]
