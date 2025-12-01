from django.db import models
from common.models import SoftDeleteModel


class Vehicle(SoftDeleteModel):
    registration_number = models.CharField(max_length=50, unique=True)
    model = models.CharField(max_length=255, blank=True, null=True)
    belongs_to_company = models.BooleanField(default=False)

    driver = models.ForeignKey(
        "drivers.Driver",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["registration_number"]

    def __str__(self):
        return self.registration_number
