from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    balance = models.IntegerField(null=True,blank=True)
    # REQUIRED_FIELDS = ("email",)
    # USERNAME_FIELD="email"

    def __str__(self):
        return self.username