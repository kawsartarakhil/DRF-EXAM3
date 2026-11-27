from django.shortcuts import render
from .serializers import RegisterSerailizer,LoginSerailizer,LogoutSerializer
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema
from rest_framework.response import  Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from rest_framework_simplejwt.serializers import TokenRefreshSerializer



class Register_view(APIView):
    permission_classes = [AllowAny]

    def post(self,request):
        serializer = RegisterSerailizer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors)

class Login_view(APIView):

    def post(self,request):
        serializer = LoginSerailizer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            username = request.data.get("username")
            email = request.data.get("email")
            password = request.data.get("password")
            user=authenticate(request,username=username,email=email,password=password)
            print(user)
            if user is not None:
                balance=request.user.balance=100
                refresh = RefreshToken.for_user(user)
                return Response({
                    "refresh":str(refresh),
                    "access":str(refresh.access_token),
                    "user_balance":balance
                })
    
        return Response("invalid crediantials")

class Logout_view(APIView):
    def post(self,request):
        serializer = LogoutSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            refresh = request.data.get("refresh")
            refresh.blacklist()
            return Response("logout successfull")
        return Response("invalid or expired token")

        