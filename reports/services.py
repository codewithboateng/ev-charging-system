from datetime import date, datetime, timedelta
from django.db.models import Sum, Count
from charging.models import ChargingSession
import csv
from django.http import HttpResponse


class ReportService:
    @staticmethod
    def daily(date_value=None):
        date_value = date_value or date.today()
        sessions = ChargingSession.objects.filter(
            start_time__date=date_value,
            deleted_at__isnull=True
        )

        return {
            "date": date_value,
            "total_revenue": sessions.aggregate(Sum("amount_paid"))["amount_paid__sum"] or 0,
            "total_sessions": sessions.count(),
            "momo_count": sessions.filter(payment_method="MOMO").count(),
            "cash_count": sessions.filter(payment_method="CASH").count(),
            "internal_sessions": sessions.filter(vehicle__belongs_to_company=True).count(),
            "external_sessions": sessions.filter(vehicle__belongs_to_company=False).count(),
        }

    @staticmethod
    def range(start, end):
        sessions = ChargingSession.objects.filter(
            start_time__date__gte=start,
            start_time__date__lte=end,
            deleted_at__isnull=True
        )

        return {
            "start": start,
            "end": end,
            "total_revenue": sessions.aggregate(Sum("amount_paid"))["amount_paid__sum"] or 0,
            "total_sessions": sessions.count(),
            "internal_revenue": sessions.filter(vehicle__belongs_to_company=True)
                                        .aggregate(Sum("amount_paid"))["amount_paid__sum"] or 0,
            "external_revenue": sessions.filter(vehicle__belongs_to_company=False)
                                        .aggregate(Sum("amount_paid"))["amount_paid__sum"] or 0,
            "payment_breakdown": sessions.values("payment_method")
                                         .annotate(count=Count("id"), total=Sum("amount_paid"))
                                         .order_by("-count"),
        }

    @staticmethod
    def monthly(year, month):
        from calendar import monthrange
        start = date(year, month, 1)
        end = date(year, month, monthrange(year, month)[1])
        return ReportService.range(start, end)

    @staticmethod
    def quarterly(year, q):
        QUARTERS = {
            1: (1, 3),
            2: (4, 6),
            3: (7, 9),
            4: (10, 12),
        }
        start_month, end_month = QUARTERS[q]
        return ReportService.range(date(year, start_month, 1),
                                   date(year, end_month, 1).replace(day=28) + timedelta(days=4))

    @staticmethod
    def yearly(year):
        return ReportService.range(date(year, 1, 1), date(year, 12, 31))


    @staticmethod
    def export_sessions(queryset):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = "attachment; filename=sessions.csv"

        writer = csv.writer(response)
        writer.writerow([
            "Date", "Vehicle", "Driver", "Amount", "Method", "Internal/External"
        ])

        for s in queryset:
            writer.writerow([
                s.start_time,
                s.vehicle.registration_number,
                s.driver.name if s.driver else "",
                s.amount_paid,
                s.payment_method,
                "Internal" if s.vehicle.belongs_to_company else "External",
            ])

        return response
