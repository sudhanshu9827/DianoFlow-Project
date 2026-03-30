from django.urls import path
from .views import AdminLoginView, UserListView, UserRetrieveUpdateDeleteView, AdminChangePasswordView, UserProfileView, UserCreateView

urlpatterns = [
    path('login/', AdminLoginView.as_view(), name='user-login'),
    path('', UserListView.as_view(), name='users-list'),
    path('create/', UserCreateView.as_view(), name='user-create'),
    path('<uuid:id>/', UserRetrieveUpdateDeleteView.as_view(),
         name='user-update-delete'),
    path('change-password/', AdminChangePasswordView.as_view(),
         name='change-password'),
    path("profile/", UserProfileView.as_view(), name="user-profile"),
]
