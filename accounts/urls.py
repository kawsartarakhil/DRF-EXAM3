from django.urls import path
from .views import *

urlpatterns = [
    path("register/",Register_view.as_view()),
    path("login/",Login_view.as_view()),
    path("logout/",Logout_view.as_view())
]
