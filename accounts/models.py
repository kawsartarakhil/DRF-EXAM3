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
    profile_picture = models.ImageField(upload_to="profile_pictures/", blank=True, null=True)
    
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

class InstructorRequest(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="instructor_requests")
    message = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.status}"