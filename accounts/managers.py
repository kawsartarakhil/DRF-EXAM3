from .models import CustomUser
from django.contrib.auth.models import BaseUserManager
from rest_framework.response import Response

class CustomUserManager(BaseUserManager):
    def create_user(self,email,password,**extra_fields):
        if not email:
            return Response("Email fields is required")

        email = self.normalize_email(email=email)
        user = CustomUser.objects.create_user(email=email,password=password,**extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    def create_user(self,email,password,**extra_fields):
        extra_fields.setdefault("is_staff",False)
        extra_fields.setdefault("is_active",False)
        extra_fields.setdefault("is_superuser",False)

        return CustomUser.objects.create_user(email=email,password=password,**extra_fields)

    def create_superuser(self,email,password,**extra_fields):
        extra_fields.setdefault("is_staff",True)
        extra_fields.setdefault("is_active",True)
        extra_fields.setdefault("is_superuser",True)
        
        return CustomUser.objects.create_user(email=email,password=password,**extra_fields)

