from django.db import models

class ReportsDashboard(models.Model):
    """
    A fake model to allow Django Admin to display a custom dashboard.
    No database table is created (managed=False).
    """

    class Meta:
        managed = False
        verbose_name = "Analytics Dashboard"
        verbose_name_plural = "Analytics Dashboard"
