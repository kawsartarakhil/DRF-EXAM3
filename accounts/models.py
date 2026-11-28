from django.db import models
from django.contrib.auth.models import AbstractUser
from .managers import CustomUserManager

class CustomUser(AbstractUser):
    ROLE_CHOICES = [
    ("student","Student"),
    ("instructor","Instructor"),
    ("admin","Admin"),
]

    role = models.CharField(max_length=20,choices=ROLE_CHOICES,default="student")
    email = models.EmailField(unique=True)
    balance = models.IntegerField(default=100)
    
    USERNAME_FIELD="email"
    REQUIRED_FIELDS = ["username"]
    objects = CustomUserManager()

    def __str__(self):
        return self.username

class EmailVerification(models.Model):
    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.email



class PasswordReset(models.Model):
    user = models.ForeignKey(CustomUser,on_delete=models.CASCADE)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.email
