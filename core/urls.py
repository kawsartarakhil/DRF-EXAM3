from .views import *
from django.urls import path

urlpatterns = [
    path("categories/",CategoryList.as_view()),
    path("category/",CategoryCreate.as_view()),
    path("category/update/<int:pk>/",CategoryUpdate.as_view()),
    path("category/delete/<int:pk>/",CategoryDelete.as_view()),
    path("category/detail/<int:pk>/",CategoryDetail.as_view()),

    path("course/",CourseList.as_view()),
    path("course/create/",CourseCreate.as_view()),
    path("course/update/<int:pk>/",CourseUpdate.as_view()),
    path("course/delete/<int:pk>/",CourseDelete.as_view()),
    path("course/detail/<int:pk>/",CourseDetail.as_view()),

    path("lessons/",LessonList.as_view()),
    path("lesson/create/",LessonCreate.as_view()),
    path("lesson/update/<int:pk>/",LessonUpdate.as_view()),
    path("lesson/delete/<int:pk>/",LessonDelete.as_view()),
    path("lesson/detail/<int:pk>/",LessonDetail.as_view()),

    path("payments/",PaymentsList.as_view()),
    path("payment/create/",PaymentsCreate.as_view()),
    path("payment/update/<int:pk>/",PaymentsUpdate.as_view()),
    path("payment/delete/<int:pk>/",PaymentsDelete.as_view()),
    path("payment/detail/<int:pk>/",PaymentsDetail.as_view()),

    path("course/<int:pk>/approve/",ApproveCourse.as_view()),
    path("course/<int:pk>/reject/",RejectCourse.as_view()),

    path("profile/",ProfileView.as_view()),

    path("my-courses/", MyPurchasedCourses.as_view()),
path("my-created-courses/", MyCreatedCourses.as_view()),
]