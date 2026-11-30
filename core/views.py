from django.shortcuts import render
from .models import *
from rest_framework.generics import ListAPIView,CreateAPIView,UpdateAPIView,RetrieveAPIView,DestroyAPIView
from .pagination import CustomPagination
from .serializers import *
from rest_framework.permissions import AllowAny
from drf_spectacular.utils import extend_schema
from .permissions import *
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from .filters import CategoryFilter,CourseFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter,OrderingFilter
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser

@extend_schema(request=CatergorySerailizer)
class CategoryList(ListAPIView):
    permission_classes = [AllowAny]
    queryset = Category.objects.all()
    serializer_class = CatergorySerailizer
    pagination_class = CustomPagination
    filterset_class = CategoryFilter
    filter_backends = [DjangoFilterBackend]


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
    queryset = Course.objects.filter(status="approved").select_related("author","category").order_by("id")
    serializer_class = CourseSerailizer
    pagination_class = CustomPagination
    filterset_class = CourseFilter
    filter_backends = [DjangoFilterBackend,SearchFilter,OrderingFilter]
    search_fields = ["name","desc","author__username"]
    ordering_fields = ["price","created_at","name"]


@extend_schema(request=CourseSerailizer)
class CourseCreate(CreateAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerailizer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

@extend_schema(request=CourseSerailizer)
class CourseUpdate(UpdateAPIView):
    permission_classes = [IsCourseOwner]
    queryset= Course.objects.all()
    serializer_class = CourseSerailizer


@extend_schema(request=CourseSerailizer)
class CourseDelete(DestroyAPIView):
    permission_classes = [IsCourseOwner]
    queryset= Course.objects.all()
    serializer_class = CourseSerailizer


@extend_schema(request=CourseSerailizer)
class CourseDetail(RetrieveAPIView):
    permission_classes = [AllowAny]
    queryset = Course.objects.filter(status="approved").select_related("author","category")
    serializer_class = CourseSerailizer


@extend_schema(request=LessonSerailizer)
class LessonList(ListAPIView):
    permission_classes = [AllowAny]
    queryset = Lesson.objects.filter(course__status="approved").select_related("author","course")
    serializer_class = LessonSerailizer
    pagination_class = CustomPagination


@extend_schema(request={"multipart/form-data": LessonSerailizer})
class LessonCreate(CreateAPIView):
    queryset= Lesson.objects.all()
    serializer_class = LessonSerailizer
    pagination_class = CustomPagination

    def perform_create(self, serializer):
        course_id = self.request.data.get("course")
        course = Course.objects.filter(id=course_id,author=self.request.user).first()
        if course is None:
            raise ValidationError("You can only add lessons to your own courses")
        serializer.save(author=self.request.user,course=course)


@extend_schema(request={"multipart/form-data": LessonSerailizer})
class LessonUpdate(UpdateAPIView):
    permission_classes = [IslessonOwner]
    queryset = Lesson.objects.all()
    serializer_class = LessonSerailizer


@extend_schema(request=LessonSerailizer)
class LessonDelete(DestroyAPIView):
    permission_classes = [IslessonOwner]
    queryset= Lesson.objects.all()
    serializer_class = LessonSerailizer

@extend_schema(request=LessonSerailizer)
class LessonDetail(RetrieveAPIView):
    permission_classes = [AllowAny]
    queryset = Lesson.objects.filter(course__status="approved").select_related("author","course")
    serializer_class = LessonSerailizer


@extend_schema(request=PaymentsSerailizer)
class PaymentsList(ListAPIView):
    queryset= Payments.objects.all()
    serializer_class = PaymentsSerailizer
    pagination_class = CustomPagination

    def get_queryset(self):
        if self.request.user.is_superuser:
            return Payments.objects.select_related("user","course").order_by("id")
        return Payments.objects.filter(user=self.request.user).select_related("user","course").order_by("id")


@extend_schema(request=PaymentsSerailizer)
class PaymentsCreate(CreateAPIView):
    queryset= Payments.objects.all()
    serializer_class = PaymentsSerailizer

    def perform_create(self, serializer):
        course_id = self.request.data.get("course")
        course = Course.objects.filter(id=course_id,status="approved").first()
        if course is None:
            raise ValidationError("Course not found or not approved")
        if Payments.objects.filter(user=self.request.user,course=course).exists():
            raise ValidationError("You already purchased this course")
        user = self.request.user
        if user.balance < course.price:
            raise ValidationError("Not enough balance")
        user.balance -= course.price
        user.save()
        serializer.save(user=user,course=course,type="balance")


@extend_schema(request=PaymentsSerailizer)
class PaymentsUpdate(UpdateAPIView):
    permission_classes = [is_superuser]
    queryset= Payments.objects.all()
    serializer_class = PaymentsSerailizer

@extend_schema(request=PaymentsSerailizer)
class PaymentsDelete(DestroyAPIView):
    permission_classes = [IsPaymentOwner]
    queryset= Payments.objects.all()
    serializer_class = PaymentsSerailizer

@extend_schema(request=PaymentsSerailizer)
class PaymentsDetail(RetrieveAPIView):
    permission_classes = [IsPaymentOwner]
    queryset = Payments.objects.select_related("user","course")
    serializer_class = PaymentsSerailizer


@extend_schema(request=None)
class ApproveCourse(APIView):
    permission_classes = [is_superuser]

    def post(self,request,pk):
        course = Course.objects.filter(id=pk).first()
        if course is None:
            return Response("Course not found",status=404)

        course.status = "approved"
        course.save()
        return Response("Course approved")


@extend_schema(request=None)
class RejectCourse(APIView):
    permission_classes = [is_superuser]

    def post(self,request,pk):
        course = Course.objects.filter(id=pk).first()
        if course is None:
            return Response("Course not found",status=404)

        course.status = "rejected"
        course.save()
        return Response("Course rejected")


@extend_schema(request={"multipart/form-data": ProfileSerializer})
class ProfileView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def get(self,request):
        user = request.user
        created_courses = Course.objects.filter(author=user).select_related("author","category")
        purchased_courses = Course.objects.filter(payments__user=user).select_related("author","category")

        profile_picture = None
        if user.profile_picture:
            profile_picture = request.build_absolute_uri(user.profile_picture.url)

        return Response({
            "username":user.username,
            "email":user.email,
            "balance":user.balance,
            "profile_picture":profile_picture,
            "created_courses":CourseSerailizer(created_courses,many=True).data,
            "purchased_courses":CourseSerailizer(purchased_courses,many=True).data
        })

    def patch(self,request):
        serializer = ProfileSerializer(request.user,data=request.data,partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "message":"Profile picture updated",
                "profile_picture":request.build_absolute_uri(request.user.profile_picture.url)
            })
        return Response(serializer.errors,status=400)


class MyPurchasedCourses(ListAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerailizer
    pagination_class = CustomPagination

    def get_queryset(self):
        return Course.objects.filter(
            payments__user=self.request.user
        ).select_related("author", "category").order_by("id").distinct()


class MyCreatedCourses(ListAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerailizer
    pagination_class = CustomPagination

    def get_queryset(self):
        return Course.objects.filter(
            author=self.request.user
        ).select_related("author", "category").order_by("id")