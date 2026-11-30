from .models import *
from rest_framework import serializers


class CatergorySerailizer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"


class CourseSerailizer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = "__all__"
        read_only_fields = ["author","status","created_at"]

    def to_representation(self, instance):
        course=super().to_representation(instance)
        course["author"] = instance.author.username
        course["category"] = instance.category.name if instance.category else None
        return course


class LessonSerailizer(serializers.ModelSerializer):
    video = serializers.FileField()

    class Meta:
        model = Lesson
        fields = "__all__"
        read_only_fields = ["author"]

    def to_representation(self, instance):
        lesson = super().to_representation(instance)
        lesson["author"] = instance.author.username
        lesson["course"] = instance.course.name
        return lesson
    
    
class PaymentsSerailizer(serializers.ModelSerializer):
    class Meta:
        model = Payments
        fields = "__all__"
        read_only_fields = ["user","created_at"]

    def to_representation(self, instance):
        payment = super().to_representation(instance)
        payment["user"] = instance.user.username
        payment["course"] = instance.course.name
        return payment



class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ["username", "profile_picture"]