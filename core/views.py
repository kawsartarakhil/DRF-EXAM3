from django.shortcuts import render
from .models import *
from rest_framework.generics import ListAPIView,CreateAPIView,UpdateAPIView,RetrieveAPIView,DestroyAPIView
from .pagination import CustomPagination
from .serializers import *
from rest_framework.permissions import AllowAny
from drf_spectacular.utils import extend_schema
from .permissions import *


@extend_schema(request=CatergorySerailizer)
class CategoryList(ListAPIView):
    permission_classes = [AllowAny]
    queryset = Category.objects.all()
    serializer_class = CatergorySerailizer
    pagination_class = CustomPagination


@extend_schema(request=CatergorySerailizer)
class CategoryCreate(CreateAPIView):
    permission_classes = [is_superuser]
    queryset= Category.objects.all()
    serializer_class = CatergorySerailizer


@extend_schema(request=CatergorySerailizer)
class CategoryUpdate(UpdateAPIView):
    permission_classes = [is_superuser]
    queryset= Category.objects.all()
    serializer_class = CatergorySerailizer


@extend_schema(request=CatergorySerailizer)
class CategoryDelete(DestroyAPIView):
    permission_classes = [is_superuser]
    queryset= Category.objects.all()
    serializer_class = CatergorySerailizer


@extend_schema(request=CatergorySerailizer)
class CategoryDetail(RetrieveAPIView):
    permission_classes = [AllowAny]
    queryset= Category.objects.all()
    serializer_class = CatergorySerailizer

@extend_schema(request=CourseSerailizer)
class CourseList(ListAPIView):
    permission_classes = [AllowAny]
    queryset=Course.objects.all()
    serializer_class = CourseSerailizer
    pagination_class = CustomPagination


@extend_schema(request=CourseSerailizer)
class CourseCreate(CreateAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerailizer



@extend_schema(request=CourseSerailizer)
class CourseUpdate(UpdateAPIView):
    permission_classes = [IsCourseOwner]
    queryset= Course.objects.all()
    serializer_class = CatergorySerailizer


@extend_schema(request=CourseSerailizer)
class CourseDelete(DestroyAPIView):
    permission_classes = [IsCourseOwner]
    queryset= Course.objects.all()
    serializer_class = CourseSerailizer


@extend_schema(request=CourseSerailizer)
class CourseDetail(RetrieveAPIView):
    permission_classes = [AllowAny]
    queryset= Course.objects.all()
    serializer_class = CourseSerailizer


@extend_schema(request=LessonSerailizer)
class LessonList(ListAPIView):
    permission_classes = [AllowAny]
    queryset= Lesson.objects.all()
    serializer_class = LessonSerailizer
    pagination_class = CustomPagination


@extend_schema(request=LessonSerailizer)
class LessonCreate(CreateAPIView):
    permission_classes = [IslessonOwner]
    queryset= Lesson.objects.all()
    serializer_class = CatergorySerailizer
    pagination_class = CustomPagination


@extend_schema(request=LessonSerailizer)
class LessonUpdate(UpdateAPIView):
    permission_classes = [IslessonOwner]
    queryset= Lesson.objects.all()
    serializer_class = LessonSerailizer


@extend_schema(request=LessonSerailizer)
class LessonDelete(DestroyAPIView):
    permission_classes = [IslessonOwner]
    queryset= Lesson.objects.all()
    serializer_class = LessonSerailizer

@extend_schema(request=LessonSerailizer)
class LessonDetail(RetrieveAPIView):
    permission_classes = [IslessonOwner]
    queryset= Lesson.objects.all()
    serializer_class = LessonSerailizer


@extend_schema(request=PaymentsSerailizer)
class PaymentsList(ListAPIView):
    permission_classes = [IsCourseOwner]
    queryset= Payments.objects.all()
    serializer_class = PaymentsSerailizer
    pagination_class = CustomPagination


@extend_schema(request=PaymentsSerailizer)
class PaymentsCreate(CreateAPIView):
    permission_classes = [IsPaymentOwner]
    queryset= Payments.objects.all()
    serializer_class = PaymentsSerailizer


@extend_schema(request=PaymentsSerailizer)
class PaymentsUpdate(UpdateAPIView):
    permission_classes = [IsPaymentOwner]
    queryset= Payments.objects.all()
    serializer_class = PaymentsSerailizer

@extend_schema(request=PaymentsSerailizer)
class PaymentsDelete(DestroyAPIView):
    permission_classes = [IsPaymentOwner]
    queryset= Lesson.objects.all()
    serializer_class = PaymentsSerailizer

@extend_schema(request=PaymentsSerailizer)
class PaymentsDetail(RetrieveAPIView):
    permission_classes = [IsPaymentOwner]
    queryset= Payments.objects.all()
    serializer_class = PaymentsSerailizer