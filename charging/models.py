from django.db import models
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

from common.models import SoftDeleteModel


class Station(SoftDeleteModel):
    STATUS_ACTIVE = "Active"
    STATUS_OFFLINE = "Offline"
    STATUS_MAINTENANCE = "Maintenance"

    STATUS_CHOICES = [
        (STATUS_ACTIVE, "Active"),
        (STATUS_OFFLINE, "Offline"),
        (STATUS_MAINTENANCE, "Maintenance"),
    ]

    name = models.CharField(max_length=100, unique=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_ACTIVE,
    )
    location = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.name


class ChargingSession(SoftDeleteModel):
    vehicle = models.ForeignKey(
        "vehicles.Vehicle",
        on_delete=models.CASCADE,
        related_name="charging_sessions",
    )

    driver = models.ForeignKey(
        "drivers.Driver",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="charging_sessions",
    )

    start_time = models.DateTimeField()
    end_time = models.DateTimeField()

    # ---------------- PAYMENT FIELDS ----------------
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    kwh_dispensed = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0,
        help_text="Energy dispensed in kWh",
    )

    PAYMENT_MOMO = "MOMO"
    PAYMENT_CASH = "CASH"

    PAYMENT_METHOD_CHOICES = [
        (PAYMENT_MOMO, "MoMo"),
        (PAYMENT_CASH, "Cash"),
    ]

    payment_method = models.CharField(
        max_length=10,
        choices=PAYMENT_METHOD_CHOICES,
    )

    momo_reference = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Required only if MoMo is selected.",
    )
    # -------------------------------------------------

    recorded_by = models.ForeignKey(
        get_user_model(),
        on_delete=models.PROTECT,
        related_name="recorded_sessions",
    )

    station = models.ForeignKey(
        "charging.Station",
        on_delete=models.SET_NULL,
        related_name="sessions",
        null=True,
        blank=True,
        help_text="The station where this session took place.",
    )

    notes = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ["-start_time"]

    def clean(self):
        # Validate time range
        if self.end_time <= self.start_time:
            raise ValidationError("End time must be AFTER start time.")
        
        # MoMo validation
        if self.payment_method == self.PAYMENT_MOMO and not self.momo_reference:
            raise ValidationError("MoMo reference is required for MoMo payments.")

        # Driver must match the vehicle’s assigned driver
        if self.vehicle and self.driver:
            if self.vehicle.driver_id != self.driver.id:
                raise ValidationError(
                    f"This vehicle is assigned to driver '{self.vehicle.driver}'. "
                    f"You selected '{self.driver}'. They do not match."
                )


    def __str__(self):
        return f"{self.vehicle} [{self.start_time:%Y-%m-%d %H:%M}]"
