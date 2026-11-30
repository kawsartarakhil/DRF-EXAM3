from rest_framework import serializers
from .models import *
from django.contrib.auth.password_validation import validate_password


class RegisterSerailizer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    password2 = serializers.CharField(write_only=True)
    email = serializers.EmailField()

    class Meta:
        model = CustomUser
        fields = ["username","email","password","password2","balance"]
        read_only_fields = ["balance","role"]

    def validate(self,data):
        if data["password"] != data["password2"]:
            raise serializers.ValidationError("Passwords do not match")
        if CustomUser.objects.filter(email=data["email"]).exists():
            raise serializers.ValidationError("This email already exists")
        validate_password(data["password"])
        return data

    def create(self, validated_data):
        validated_data.pop("password2")
        validated_data["is_active"] = False
        return CustomUser.objects.create_user(**validated_data)


class LoginSerailizer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)



class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()



class EmailVerificationSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=6)


class PasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()

class PasswordResetConfirmSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField()
    new_password = serializers.CharField(write_only=True)
    new_password2 = serializers.CharField(write_only=True)
    def validate(self,data):
        if data["new_password"] != data["new_password2"]:
            raise serializers.ValidationError("Passwords do not match")
        validate_password(data["new_password"])
        return data

class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)
    new_password2 = serializers.CharField(write_only=True)

    def validate(self,data):
        if data["new_password"] != data["new_password2"]:
            raise serializers.ValidationError("Passwords do not match")
        validate_password(data["new_password"])
        return data


class InstructorRequestSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = InstructorRequest
        fields = ["id", "username", "email", "message", "status", "created_at"]
        read_only_fields = ["id", "username", "email", "status", "created_at"]

    def validate(self, attrs):
        user = self.context["request"].user

        if user.role != "student":
            raise serializers.ValidationError("Only students can request instructor access")

        if InstructorRequest.objects.filter(user=user, status="pending").exists():
            raise serializers.ValidationError("You already have a pending request")

        return attrs