from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from .services import ReportService


@staff_member_required
def daily_report(request):
    data = ReportService.daily()
    return render(request, "reports/daily.html", {"data": data})


@staff_member_required
def monthly_report(request, year, month):
    data = ReportService.monthly(year, month)
    return render(request, "reports/monthly.html", {"data": data})


@staff_member_required
def yearly_report(request, year):
    data = ReportService.yearly(year)
    return render(request, "reports/yearly.html", {"data": data})
