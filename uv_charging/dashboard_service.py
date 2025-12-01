import calendar
from datetime import datetime, timedelta

from django.utils import timezone
from django.db.models import Sum, Count, Q, DecimalField
from django.db.models.functions import Coalesce

from charging.models import ChargingSession, Station
from drivers.models import Driver

def get_dashboard_context():
    """
    Calculates all analytics data for the dashboard.
    Returns a dictionary suitable for the template context.
    """
    # Get today's date
    today = timezone.now().date()
    current_period_start = today - timedelta(days=6)
    previous_period_start = today - timedelta(days=13)
    previous_period_end = today - timedelta(days=7)
    
    # Get all active sessions (not soft-deleted)
    all_sessions = ChargingSession.objects.filter(deleted_at__isnull=True).select_related(
        "vehicle",
        "driver",
        "station",
    )
    # ============================================
    # KPI CALCULATIONS
    # ============================================
    
    # Total Revenue
    total_revenue = all_sessions.aggregate(
        total=Sum('amount_paid')
    )['total'] or 0
    
    # Total Sessions
    total_sessions = all_sessions.count()
    
    # Total kWh Dispensed (real value from sessions)
    total_kwh = all_sessions.aggregate(
        total=Sum("kwh_dispensed")
    )["total"] or 0

    # Period-over-period changes (current 7 days vs previous 7 days)
    current_sessions = all_sessions.filter(
        start_time__date__gte=current_period_start,
        start_time__date__lte=today,
    )
    previous_sessions = all_sessions.filter(
        start_time__date__gte=previous_period_start,
        start_time__date__lte=previous_period_end,
    )

    current_revenue = current_sessions.aggregate(total=Sum("amount_paid"))["total"] or 0
    previous_revenue = previous_sessions.aggregate(total=Sum("amount_paid"))["total"] or 0
    revenue_change_display, revenue_trend = _calc_change(current_revenue, previous_revenue)

    current_session_count = current_sessions.count()
    previous_session_count = previous_sessions.count()
    sessions_change_display, sessions_trend = _calc_change(current_session_count, previous_session_count)

    current_kwh = current_sessions.aggregate(total=Sum("kwh_dispensed"))["total"] or 0
    previous_kwh = previous_sessions.aggregate(total=Sum("kwh_dispensed"))["total"] or 0
    kwh_change_display, kwh_trend = _calc_change(current_kwh, previous_kwh)
    
    # Internal vs External Sessions
    internal_sessions = all_sessions.filter(
        vehicle__belongs_to_company=True
    ).count()
    external_sessions = all_sessions.filter(
        vehicle__belongs_to_company=False
    ).count()
    
    # Calculate percentage
    internal_percentage = 0
    if total_sessions > 0:
        internal_percentage = round((internal_sessions / total_sessions) * 100, 1)
    
    # ============================================
    # PAYMENT BREAKDOWN
    # ============================================
    
    momo_data = all_sessions.filter(payment_method='MOMO').aggregate(
        revenue=Sum('amount_paid'),
        count=Count('id')
    )
    
    cash_data = all_sessions.filter(payment_method='CASH').aggregate(
        revenue=Sum('amount_paid'),
        count=Count('id')
    )
    
    momo_revenue = momo_data['revenue'] or 0
    momo_count = momo_data['count'] or 0
    cash_revenue = cash_data['revenue'] or 0
    cash_count = cash_data['count'] or 0
    
    # ============================================
    # CHART DATA (Week/Month/Year)
    # ============================================
    chart_week = _build_week_chart(today, all_sessions)
    chart_month = _build_month_chart(today, all_sessions)
    chart_year = _build_year_chart(today, all_sessions)
    chart_data = {
        "week": chart_week,
        "month": chart_month,
        "year": chart_year,
    }
    
    # ============================================
    # RECENT SESSIONS
    # ============================================
    
    recent_sessions_qs = all_sessions.select_related(
        "vehicle",
        "driver",
        "station",
    ).order_by("-start_time")[:10]
    
    recent_sessions = []
    for session in recent_sessions_qs:
        # Calculate time ago
        time_diff = timezone.now() - session.start_time
        if time_diff.days > 0:
            time_ago = f"{time_diff.days} day{'s' if time_diff.days > 1 else ''} ago"
        elif time_diff.seconds >= 3600:
            hours = time_diff.seconds // 3600
            time_ago = f"{hours} hour{'s' if hours > 1 else ''} ago"
        elif time_diff.seconds >= 60:
            minutes = time_diff.seconds // 60
            time_ago = f"{minutes} minute{'s' if minutes > 1 else ''} ago"
        else:
            time_ago = "Just now"
        
        recent_sessions.append({
            "vehicle": session.vehicle.registration_number,
            "driver_type": "internal" if session.vehicle.belongs_to_company else "external",
            "time_ago": time_ago,
            "kwh": float(session.kwh_dispensed),
            "amount": float(session.amount_paid),
        })
    
    # ============================================
    # STATION PERFORMANCE & LEADERBOARD
    # ============================================
    stations_qs = Station.objects.filter(deleted_at__isnull=True)

    stations_with_stats = stations_qs.annotate(
        total_sessions=Count("sessions", filter=Q(sessions__deleted_at__isnull=True)),
        sessions_today=Count(
            "sessions",
            filter=Q(
                sessions__deleted_at__isnull=True,
                sessions__start_time__date=today,
            ),
        ),
        total_kwh=Coalesce(
            Sum("sessions__kwh_dispensed", filter=Q(sessions__deleted_at__isnull=True)),
            0,
            output_field=DecimalField(max_digits=10, decimal_places=2),
        ),
        total_revenue=Coalesce(
            Sum("sessions__amount_paid", filter=Q(sessions__deleted_at__isnull=True)),
            0,
            output_field=DecimalField(max_digits=12, decimal_places=2),
        ),
    )
    stations_with_stats = list(stations_with_stats)

    stations = []
    for station in stations_with_stats:
        stations.append({
            "name": station.name,
            "status": station.status,
            "sessions_today": station.sessions_today,
            "kwh_dispensed": f"{station.total_kwh:,.2f}",
            "revenue": f"{station.total_revenue:,.2f}",
            "uptime": 99 if station.status == Station.STATUS_ACTIVE else 80 if station.status == Station.STATUS_MAINTENANCE else 0,
        })

    top_stations_qs = stations_qs.annotate(
        revenue_today=Coalesce(
            Sum(
                "sessions__amount_paid",
                filter=Q(
                    sessions__deleted_at__isnull=True,
                    sessions__start_time__date=today,
                ),
            ),
            0,
            output_field=DecimalField(max_digits=12, decimal_places=2),
        ),
        sessions_today=Count(
            "sessions",
            filter=Q(
                sessions__deleted_at__isnull=True,
                sessions__start_time__date=today,
            ),
        ),
    ).filter(
        Q(revenue_today__gt=0) | Q(sessions_today__gt=0)
    ).order_by("-revenue_today", "-sessions_today")[:5]

    top_stations = [
        {
            "name": station.name,
            "revenue": f"{station.revenue_today:,.2f}",
            "sessions": station.sessions_today,
        }
        for station in top_stations_qs
    ]
    
    # ============================================
    # ANALYTICS STATS
    # ============================================
    
    # Peak hour calculation (Real Data)
    peak_hour = "N/A"
    if all_sessions.exists():
        hours = [session.start_time.hour for session in all_sessions]
        if hours:
            most_common_hour = max(set(hours), key=hours.count)
            peak_hour = datetime.strptime(str(most_common_hour), "%H").strftime("%I:00 %p")
    
    # Most used station
    most_used_station = "N/A"
    if stations:
        top_station = max(stations_with_stats, key=lambda s: s.total_sessions or 0)
        if (top_station.total_sessions or 0) > 0:
            most_used_station = top_station.name
    
    # Unique drivers
    unique_drivers = Driver.objects.filter(
        charging_sessions__deleted_at__isnull=True
    ).distinct().count()
    
    return {
        # KPI Cards
        "total_revenue": f"{total_revenue:,.2f}",
        "total_sessions": total_sessions,
        "total_kwh": f"{total_kwh:,.2f}",
        "revenue_change_display": revenue_change_display,
        "revenue_trend": revenue_trend,
        "sessions_change_display": sessions_change_display,
        "sessions_trend": sessions_trend,
        "kwh_change_display": kwh_change_display,
        "kwh_trend": kwh_trend,
        "internal_sessions": internal_sessions,
        "external_sessions": external_sessions,
        "internal_percentage": internal_percentage,
        
        # Payment Breakdown
        "momo_revenue": f"{momo_revenue:,.2f}",
        "momo_count": momo_count,
        "cash_revenue": f"{cash_revenue:,.2f}",
        "cash_count": cash_count,
        
        # Chart Data
        "chart_data": chart_data,
        
        # Station Data
        "stations": stations,
        
        # Recent Sessions
        "recent_sessions": recent_sessions,
        
        # Top Stations
        "top_stations": top_stations,
        
        # Analytics
        "peak_hour": peak_hour,
        "most_used_station": most_used_station,
        "unique_drivers": unique_drivers,
    }


def _build_week_chart(today, all_sessions):
    labels = []
    internal_counts = []
    external_counts = []

    for i in range(6, -1, -1):
        date = today - timedelta(days=i)
        labels.append(date.strftime("%a"))

        day_sessions = all_sessions.filter(start_time__date=date)
        internal_counts.append(
            day_sessions.filter(vehicle__belongs_to_company=True).count()
        )
        external_counts.append(
            day_sessions.filter(vehicle__belongs_to_company=False).count()
        )

    return {
        "labels": labels,
        "internal": internal_counts,
        "external": external_counts,
    }


def _build_month_chart(today, all_sessions):
    """
    Last 4 weeks grouped by calendar week.
    """
    labels = []
    internal_counts = []
    external_counts = []

    start_of_week = today - timedelta(days=today.weekday())
    for weeks_back in range(3, -1, -1):
        week_start = start_of_week - timedelta(weeks=weeks_back)
        week_end = week_start + timedelta(days=6)
        week_sessions = all_sessions.filter(
            start_time__date__gte=week_start,
            start_time__date__lte=week_end,
        )
        labels.append(week_start.strftime("Week of %b %d"))
        internal_counts.append(
            week_sessions.filter(vehicle__belongs_to_company=True).count()
        )
        external_counts.append(
            week_sessions.filter(vehicle__belongs_to_company=False).count()
        )

    return {
        "labels": labels,
        "internal": internal_counts,
        "external": external_counts,
    }


def _build_year_chart(today, all_sessions):
    """
    Last 12 months grouped by month.
    """
    labels = []
    internal_counts = []
    external_counts = []

    month_start = today.replace(day=1)
    for months_back in range(11, -1, -1):
        target_month = _shift_month(month_start, -months_back)
        next_month = _shift_month(target_month, 1)

        month_sessions = all_sessions.filter(
            start_time__date__gte=target_month,
            start_time__date__lt=next_month,
        )
        labels.append(calendar.month_abbr[target_month.month])
        internal_counts.append(
            month_sessions.filter(vehicle__belongs_to_company=True).count()
        )
        external_counts.append(
            month_sessions.filter(vehicle__belongs_to_company=False).count()
        )

    return {
        "labels": labels,
        "internal": internal_counts,
        "external": external_counts,
    }


def _shift_month(date_obj, months):
    """
    Shift a date by a number of months, keeping the day at 1.
    """
    month = date_obj.month - 1 + months
    year = date_obj.year + month // 12
    month = month % 12 + 1
    return date_obj.replace(year=year, month=month, day=1)


def _calc_change(current_value, previous_value):
    """
    Return a display string and trend class based on percentage change.
    """
    if previous_value in (None, 0):
        if current_value in (None, 0):
            return "0%", "neutral"
        return "New", "positive"

    delta = current_value - previous_value
    pct = (delta / previous_value) * 100
    pct_rounded = round(pct, 1)

    if pct_rounded > 0:
        return f"+{pct_rounded}%", "positive"
    if pct_rounded < 0:
        return f"{pct_rounded}%", "negative"
    return "0%", "neutral"
