from users.models import UserProfile, UserOtp, UserNotification
from django.contrib import admin
from django.contrib.auth import get_user_model
User = get_user_model()

# Register your models here.


class UserNotificationAdmin(admin.ModelAdmin):
    model = UserNotification
    list_display = ("user", "message", "notification_type",
                    "is_read", "created_at")
    list_filter = ("notification_type", "is_read")
    search_fields = ("user__email", "message")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)

    # def has_add_permission(self, request):
    #     return False


admin.site.register(UserNotification, UserNotificationAdmin)


class UserProfileAdmin(admin.StackedInline):
    model = UserProfile
    extra = 0
    can_delete = False
    verbose_name_plural = 'User Profiles'


class UserOtpAdmin(admin.StackedInline):
    model = UserOtp
    extra = 0
    can_delete = False
    verbose_name_plural = 'User otps'


class CustomUserAdmin(admin.ModelAdmin):
    model = User
    inlines = [UserProfileAdmin, UserOtpAdmin]  # Add the inline here
    list_display = ("email", "full_name", "role",
                    "is_active", "is_blocked", "is_deleted")
    list_filter = ("role", "is_active", "is_blocked")
    ordering = ("email",)
    search_fields = ("email", "full_name", "phone_number")


admin.site.register(User, CustomUserAdmin)
