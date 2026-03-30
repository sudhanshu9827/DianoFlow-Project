from django.urls import path
from .views import (UserProfileWebView, UserOTPVerificationAPIView, UserLoginAPIView,
                    UserDashboardWebView, UserDashboardDetailWebView, UserRecommendationWebView,
                    UserNotificationListAPIView, UserNotificationMarkReadAPIView, UserNotificationMarkAllReadAPIView)

urlpatterns = [
    path("profile/", UserProfileWebView.as_view(), name="user-profile"),
    path("login/", UserLoginAPIView.as_view(), name="user-login"),
    path("verify-otp/", UserOTPVerificationAPIView.as_view(),
         name="otp-verification"),
    path("dashboard/", UserDashboardWebView.as_view(), name="user-dashboard"),
    path("dashboard/<uuid:id>/details/",
         UserDashboardDetailWebView.as_view(), name="user-dashboard-detail"),
    path("recommendations/", UserRecommendationWebView.as_view(),
         name="user-recommendations"),
    path("notifications/", UserNotificationListAPIView.as_view(),
         name="user-notifications"),
    path("notifications/<uuid:id>/mark-read/", UserNotificationMarkReadAPIView.as_view(),
         name="user-notification-mark-read"),
    path("notifications/mark-all-read/", UserNotificationMarkAllReadAPIView.as_view(),
         name="user-notification-mark-all-read"),
]
