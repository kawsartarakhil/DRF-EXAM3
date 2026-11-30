from django.shortcuts import render
from .serializers import RegisterSerailizer,LoginSerailizer,LogoutSerializer,EmailVerificationSerializer,PasswordResetSerializer,ChangePasswordSerializer,PasswordResetConfirmSerializer,InstructorRequestSerializer
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema
from rest_framework.response import  Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from django.core.mail import send_mail
import random
from .models import *
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from datetime import timedelta



class Register_view(APIView):
    permission_classes = [AllowAny]
    @extend_schema(request=RegisterSerailizer, responses=201)
    def post(self,request):
        serializer = RegisterSerailizer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user=serializer.save()
        code = str(random.randint(100000,999999))
        EmailVerification.objects.create(user=user,code=code)

        send_mail(
            "Email Verification",
            f"Your verification code is {code}",
            None,
            [user.email],
            fail_silently=False
        )

        return Response("Registration successful. Check your email.",status=201)

class VerifyEmail_view(APIView):
    permission_classes = [AllowAny]
    @extend_schema(request=EmailVerificationSerializer)
    def post(self,request):
        serializer = EmailVerificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        code = serializer.validated_data["code"]
        user = CustomUser.objects.filter(email=email).first()
        if user is None:
            return Response("User not found",status=404)
        verification = EmailVerification.objects.filter(user=user,code=code).first()
        if verification is not None:
            user.is_active = True
            user.save()
            verification.delete()
            return Response("Email verified successfully")

        return Response("Invalid verification code",status=400)

    
class Login_view(APIView):
    permission_classes =[AllowAny]
    @extend_schema(request=LoginSerailizer)
    def post(self,request):
        serializer = LoginSerailizer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]
        user=authenticate(request,email=email,password=password)
        if user is not None:
            refresh = RefreshToken.for_user(user)
            return Response({
                "refresh":str(refresh),
                "access":str(refresh.access_token),
                "user_balance":user.balance,
                "role":user.role,
                "username":user.username
            })
    
        return Response("invalid crediantials")

class Logout_view(APIView):
    @extend_schema(request=LogoutSerializer)
    def post(self,request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        refresh=RefreshToken(serializer.validated_data["refresh"])
        refresh.blacklist()
        return Response("logout successfull")
    
class ChangePassword_view(APIView):
    @extend_schema(request=ChangePasswordSerializer)
    def post(self,request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        old_password = serializer.validated_data["old_password"]
        new_password = serializer.validated_data["new_password"]
        if not request.user.check_password(old_password):
            return Response("Old password is incorrect",status=400)
        validate_password(new_password,request.user)
        request.user.set_password(new_password)
        request.user.save()

        return Response("Password changed successfully")



class PasswordReset_view(APIView):
    permission_classes = [AllowAny]
    @extend_schema(request=PasswordResetSerializer)
    def post(self,request):
        serializer = PasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        user = CustomUser.objects.filter(email=email,is_active=True).first()
        if user is None:
            return Response("If the account exists, a reset code will be sent.")
        PasswordReset.objects.filter(user=user).delete()
        code = str(random.randint(100000,999999))
        PasswordReset.objects.create(user=user,code=code)
        send_mail(
            "Password Reset",
            f"Your password reset code is {code}. It expires in 10 minutes.",
            None,
            [user.email],
            fail_silently=False
        )
        return Response("If the account exists, a reset code will be sent.")


class PasswordResetConfirm_view(APIView):
    permission_classes = [AllowAny]
    @extend_schema(request=PasswordResetConfirmSerializer)
    def post(self,request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        code = serializer.validated_data["code"]
        new_password = serializer.validated_data["new_password"]
        user = CustomUser.objects.filter(email=email,is_active=True).first()
        if user is None:
            return Response("Invalid or expired reset code",status=400)
        reset = PasswordReset.objects.filter(user=user,code=code).first()
        if reset is None:
            return Response("Invalid or expired reset code",status=400)
        if timezone.now() > reset.created_at + timedelta(minutes=10):
            reset.delete()
            return Response("Reset code expired",status=400)
        validate_password(new_password,user)
        user.set_password(new_password)
        user.save()
        reset.delete()
        return Response("Password reset successfully")

class InstructorRequestView(APIView):

    def post(self,request):
        serializer = InstructorRequestSerializer(data=request.data,context={"request":request})
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data,status=201)
        return Response(serializer.errors,status=400)

    def get(self,request):
        instructor_request = InstructorRequest.objects.filter(user=request.user).order_by("-created_at")
        serializer = InstructorRequestSerializer(instructor_request,many=True)
        return Response(serializer.data)


class InstructorRequestListView(APIView):

    def get(self,request):
        if request.user.role != "admin":
            return Response("Only admins can view requests",status=403)

        requests = InstructorRequest.objects.filter(status="pending").select_related("user").order_by("-created_at")
        serializer = InstructorRequestSerializer(requests,many=True)
        return Response(serializer.data)


class InstructorRequestUpdateView(APIView):

    def post(self,request,pk):
        if request.user.role != "admin":
            return Response("Only admins can approve or reject requests",status=403)

        instructor_request = InstructorRequest.objects.filter(id=pk,status="pending").first()
        if instructor_request is None:
            return Response("Pending request not found",status=404)

        action = request.data.get("action")

        if action == "approve":
            instructor_request.status = "approved"
            instructor_request.user.role = "instructor"
            instructor_request.user.save()
            instructor_request.save()
            return Response("Instructor request approved")

        elif action == "reject":
            instructor_request.status = "rejected"
            instructor_request.save()
            return Response("Instructor request rejected")

        return Response("Invalid action. Use approve or reject",status=400)



