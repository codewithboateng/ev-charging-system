from django.urls import path
from .views import daily_report, monthly_report, yearly_report

urlpatterns = [
    path("daily/", daily_report, name="daily-report"),
    path("monthly/<int:year>/<int:month>/", monthly_report, name="monthly-report"),
    path("yearly/<int:year>/", yearly_report, name="yearly-report"),
]
