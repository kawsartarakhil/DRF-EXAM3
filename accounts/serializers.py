from rest_framework import serializers
from .models import CustomUser

class RegisterSerailizer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ["username","email","password","password2","balance"]
        read_only_fields = ["balance"]

    def validate(self,data):
        if data["password"] != data["password2"]:
            raise serializers.ValidationError("Passwords do not match")
        if CustomUser.objects.filter(email=data["email"]).exists():
            raise serializers.ValidationError("This email already exists")
        return data

    def create(self, validated_data):
        validated_data.pop("password2")
        return CustomUser.objects.create_user(**validated_data)


class LoginSerailizer(serializers.Serializer):
    email = serializers.CharField()
    password = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ["username","password"]


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()

    