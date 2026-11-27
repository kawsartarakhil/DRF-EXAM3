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

    def to_representation(self, instance):
        course=super().to_representation(instance)
        course["author"] = instance.author.username



class LessonSerailizer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = "__all__"

    def to_representation(self, instance):
        lesson= super().to_representation(instance)
        lesson["author"] = instance.author.username
        lesson["course"] = instance.course.name
    
    
class PaymentsSerailizer(serializers.ModelSerializer):
    class Meta:
        model = Payments
        fields = "__all__"

    def to_representation(self, instance):
        lesson= super().to_representation(instance)
        lesson["author"] = instance.author.username
        lesson["course"] = instance.course.name


