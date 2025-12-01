"""
Custom Django Admin Index View for EV Charging Dashboard
Provides analytics data for the Lumina-style dashboard
"""

from django.contrib import admin
from django.shortcuts import render
from django.utils import timezone
from django.db.models import Sum, Count, Avg, Q
from datetime import datetime, timedelta
from charging.models import ChargingSession
from drivers.models import Driver


class EVChargingAdminSite(admin.AdminSite):
    """
    Custom Admin Site with analytics dashboard
    """
    site_header = "EV Charging Management"
    site_title = "EV Charging Admin"
    index_title = "Analytics Dashboard"
    
    def index(self, request, extra_context=None):
        """
        Override the default admin index to show custom dashboard
        """
        from .dashboard_service import get_dashboard_context
        
        # Get dashboard data from service
        dashboard_context = get_dashboard_context()
        app_list = self.get_app_list(request)
        
        # ============================================
        # CONTEXT DATA
        # ============================================
        
        context = {
            **self.each_context(request),
            'title': self.index_title,
            'app_list': app_list,
            **dashboard_context,  # Unpack dashboard data
        }
        
        # Merge with extra_context if provided
        if extra_context:
            context.update(extra_context)
        
        return render(request, 'admin/index.html', context)


# Create custom admin site instance
# Use name='admin' to replace the default admin site namespace
admin_site = EVChargingAdminSite(name='admin')
