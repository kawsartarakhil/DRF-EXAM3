from django.urls import path
from .views import *

urlpatterns = [
    path("register/",Register_view.as_view()),
    path("login/",Login_view.as_view()),
    path("logout/",Logout_view.as_view()),
    path("verify-email/",VerifyEmail_view.as_view()),
    path("change-password/",ChangePassword_view.as_view()),
    path("password-reset/",PasswordReset_view.as_view()),
    path("password-reset-confirm/",PasswordResetConfirm_view.as_view()),
]
