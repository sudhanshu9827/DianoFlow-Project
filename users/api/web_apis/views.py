from rest_framework import generics, status, permissions
from rest_framework.response import Response
from reports_app.models import Report
from core.models import Suggestion
from users.models import UserNotification
from users.api.web_apis.serializers import UserNotificationSerializer
from rest_framework import filters
from .serializers import (UserProfileWebSerializer, UserLoginWebSerializer,
                          UserOTPVerificationSerializer, UserDashboardWebSerializer, UserDashboardDetailWebSerializer,
                          UserRecommendationWebSerializer)


class UserProfileWebView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileWebSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserLoginAPIView(generics.GenericAPIView):
    serializer_class = UserLoginWebSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)


class UserOTPVerificationAPIView(generics.GenericAPIView):
    serializer_class = UserOTPVerificationSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)


class UserDashboardWebView(generics.ListAPIView):
    serializer_class = UserDashboardWebSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Report.objects.filter(user=self.request.user, report_status="sent").order_by('-created_at')


class UserDashboardDetailWebView(generics.RetrieveAPIView):
    queryset = Report.objects.all()
    serializer_class = UserDashboardDetailWebSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'id'


class UserRecommendationWebView(generics.ListAPIView):
    serializer_class = UserRecommendationWebSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ["test_catalog_category__name", "suggestion_name"]

    def get_queryset(self):
        return Suggestion.objects.filter(
            reportremarks__report__user=self.request.user,
            reportremarks__report__report_status="sent"
        ).select_related(
            'test_catalog_category'
        ).prefetch_related(
            'test_catalog'
        ).distinct()


''' ==================== notification views ==================== '''


class UserNotificationListAPIView(generics.ListAPIView):
    serializer_class = UserNotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserNotification.objects.filter(user=self.request.user).order_by('-created_at')


class UserNotificationMarkReadAPIView(generics.UpdateAPIView):
    serializer_class = UserNotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'id'

    def get_queryset(self):
        return UserNotification.objects.filter(user=self.request.user)

    def update(self, request, *args, **kwargs):
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response({"detail": "Notification marked as read."}, status=status.HTTP_200_OK)


class UserNotificationMarkAllReadAPIView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserNotificationSerializer
    

    def post(self, request):
        updated = UserNotification.objects.filter(
            user=request.user, is_read=False).update(is_read=True)
        return Response({"detail": f"{updated} notifications marked as read."}, status=status.HTTP_200_OK)
