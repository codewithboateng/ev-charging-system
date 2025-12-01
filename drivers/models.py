from django.db import models
from common.models import SoftDeleteModel


class Driver(SoftDeleteModel):
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20)
    is_internal_driver = models.BooleanField(default=False)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
