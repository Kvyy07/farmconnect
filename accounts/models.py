from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        FARMER = "farmer", "Farmer"
        CUSTOMER = "customer", "Customer"

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.CUSTOMER)
    phone = models.CharField(max_length=15, blank=True)
    location = models.CharField("village / city", max_length=100, blank=True)
    is_verified = models.BooleanField("verified farmer", default=False)

    @property
    def is_farmer(self):
        return self.role == self.Role.FARMER