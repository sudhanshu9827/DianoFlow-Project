from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import generics, status, filters
from rest_framework.permissions import IsAdminUser, AllowAny, IsAuthenticated
from django.contrib.auth import login
from .serializers import AdminLoginSerializer, UserSerializer, UserListSerializer, AdminChangePasswordSerializer, UserProfileSerializer, UserCreateSerializer
from django.contrib.auth import get_user_model
from common.pagination import CustomPagination
from django.utils.translation import gettext as _
User = get_user_model()


class AdminLoginView(generics.GenericAPIView):
    serializer_class = AdminLoginSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]
        # Fetch profile picture URL
        profile_pic_url = None
        if hasattr(user, "user_profile") and user.user_profile.profile_pic:
            profile_pic_url = request.build_absolute_uri(
                user.user_profile.profile_pic.url)

        return Response(
            {
                "user": {
                    "id": user.id,
                    "full_name": user.full_name,
                    "email": user.email,
                    "profile_pic": profile_pic_url,
                },
                "accessToken": serializer.get_token(user),
            },
            status=status.HTTP_200_OK,
        )


class UserCreateView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserCreateSerializer
    permission_classes = [IsAdminUser]


class UserListView(generics.ListAPIView):
    serializer_class = UserListSerializer
    permission_classes = [IsAdminUser]
    pagination_class = CustomPagination
    queryset = User.objects.filter(
        role="patient", is_deleted=False).order_by("-created_at")

    filter_backends = [filters.SearchFilter]
    search_fields = ["full_name", "email", "phone_number"]


class UserRetrieveUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]
    queryset = User.objects.filter(role="patient", is_deleted=False)
    lookup_field = "id"

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(
            instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {
                "message": _("User updated successfully"),
                "user": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.delete()
        return Response(
            {"message": _("User has been deleted successfully.")},
            status=status.HTTP_200_OK,
        )


class AdminChangePasswordView(generics.GenericAPIView):
    serializer_class = AdminChangePasswordSerializer
    permission_classes = [IsAdminUser]

    def post(self, request, *args, **kwargs):
        user = request.user
        serializer = self.get_serializer(data=request.data)

        serializer.is_valid(raise_exception=True)

        if not user.check_password(serializer.validated_data["old_password"]):
            return Response({"old_password": _("Old password is incorrect.")}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(serializer.validated_data["new_password"])
        user.save()

        return Response({"detail": _("Password changed successfully.")}, status=status.HTTP_200_OK)


class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
