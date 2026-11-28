from rest_framework.generics import ListAPIView,RetrieveAPIView,UpdateAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.filters import SearchFilter,OrderingFilter
from django.db.models import Sum
from drf_spectacular.utils import extend_schema
from accounts.models import CustomUser
from core.models import Course,Lesson,Payments
from core.serializers import CourseSerailizer,PaymentsSerailizer
from .serializers import AdminUserSerializer,AdminUserUpdateSerializer
from .permissions import IsAdminPanelUser
from core.pagination import CustomPagination

@extend_schema(responses=dict)
class DashboardView(APIView):
    permission_classes = [IsAdminPanelUser]

    def get(self,request):
        return Response({
            "total_users":CustomUser.objects.count(),
            "total_courses":Course.objects.count(),
            "pending_courses":Course.objects.filter(status="pending").count(),
            "approved_courses":Course.objects.filter(status="approved").count(),
            "rejected_courses":Course.objects.filter(status="rejected").count(),
            "total_lessons":Lesson.objects.count(),
            "total_payments":Payments.objects.count(),
            "total_revenue":Payments.objects.aggregate(total=Sum("course__price"))["total"] or 0
        })

@extend_schema(responses=AdminUserSerializer(many=True))
class AdminUserList(ListAPIView):
    permission_classes = [IsAdminPanelUser]
    queryset = CustomUser.objects.all()
    serializer_class = AdminUserSerializer
    pagination_class = CustomPagination
    filter_backends = [SearchFilter,OrderingFilter]
    search_fields = ["username","email"]
    ordering_fields = ["username","email","balance"]

@extend_schema(responses=AdminUserSerializer)
class AdminUserDetail(RetrieveAPIView):
    permission_classes = [IsAdminPanelUser]
    queryset = CustomUser.objects.all()
    serializer_class = AdminUserSerializer

@extend_schema(request=AdminUserUpdateSerializer,responses=AdminUserSerializer)
class AdminUserUpdate(UpdateAPIView):
    permission_classes = [IsAdminPanelUser]
    queryset = CustomUser.objects.all()
    serializer_class = AdminUserUpdateSerializer

@extend_schema(responses=CourseSerailizer(many=True))
class AdminCourseList(ListAPIView):
    permission_classes = [IsAdminPanelUser]
    queryset = Course.objects.all().select_related("author","category").order_by("id")
    serializer_class = CourseSerailizer
    pagination_class = CustomPagination
    filter_backends = [SearchFilter,OrderingFilter]
    search_fields = ["name","author__username"]
    ordering_fields = ["price","created_at","name"]

@extend_schema(responses=PaymentsSerailizer(many=True))
class AdminPaymentList(ListAPIView):
    permission_classes = [IsAdminPanelUser]
    queryset = Payments.objects.all().select_related("user","course").order_by("id")
    serializer_class = PaymentsSerailizer
    pagination_class = CustomPagination
    filter_backends = [OrderingFilter]
    ordering_fields = ["created_at"]