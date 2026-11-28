from django.urls import path
from .views import *

urlpatterns = [
    path("dashboard/",DashboardView.as_view()),
    path("users/",AdminUserList.as_view()),
    path("user/<int:pk>/",AdminUserDetail.as_view()),
    path("user/update/<int:pk>/",AdminUserUpdate.as_view()),
    path("courses/",AdminCourseList.as_view()),
    path("payments/",AdminPaymentList.as_view()),
]