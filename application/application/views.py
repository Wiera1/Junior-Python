from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .forms import UserRegisterForm, UserCreationForm
from django.contrib.auth.models import User
from .serializers import RegisterSerializers, UserSerializers
from django.contrib.auth.hashers import check_password
import jwt
from django.conf import settings
from rest_framework.permissions import IsAuthenticated
from .authentication import SimpleTokenAuthentication
from .permissions import CustomAccessPermission


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializers(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializers(user).data, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")
        if not email or password:
            return Response({"detail": "Provide email and password"}, status=401)

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"detail": "Invalid credentials"}, status=401)

        if not user.is_active:
            return Response({"detail": "User account is disables"}, status=401)

        if not check_password(password, user.password):
            return Response({"detail": "Invalid credentials"})

        token_paylod = {
            "user_id": user.id,
        }
        token = jwt.encode(token_paylod, settings.SECRETKEY, algorithm='HS256')
        return Response({"token": token})


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [SimpleTokenAuthentication]

    def post(self, request):
        return Response({"detail": "Logged out"}, status=status.HTTP_200_OK)


class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [SimpleTokenAuthentication]

    def get(self, request):
        return Response(UserSerializers(request.user).data)

    def put(self, request):
        serializer = UserSerializers(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request):
        request.user.soft_delete()
        return Response({"detail": "User soft_deleted"}, status=status.HTTP_204_NO_CONTENT)


class MockResourceView(APIView):
    permission_classes = [IsAuthenticated, CustomAccessPermission]
    authentication_classes = [SimpleTokenAuthentication]
    renderer_classes = "mock_resource"
    required_permission = "view_resource"

    def get(self, request):
        object = [{"id": 1, "name": "Объект 1"}, {"id": 2, "name": "Объект 2"}]
        return Response(object)


def register(request):
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("profile")
    else:
        form = UserRegisterForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_active:
            login(redirect, user)
            return redirect("profile")
        else:
            return render(request, "login.html")


@login_required
def profile_view(request):
    return render(request, "profile.html", {"user": request.user})


@login_required
def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def delete_account_view(request):
    user = request.user
    user.is_active = False
    user.save()
    logout(request)
    return redirect("login")