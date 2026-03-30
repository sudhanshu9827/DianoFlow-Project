from django.db import models
from django.utils.translation import gettext as _
from django.contrib.auth.models import PermissionsMixin, AbstractUser, Group, Permission
from django.utils import timezone
import random

from common.model import BaseModel
from users.manager import CustomAccountManager


class User(BaseModel, AbstractUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('patient', 'Patient'),
    ]
    username = None
    first_name = None
    last_name = None
    full_name = models.CharField(
        max_length=150, blank=False, null=False, verbose_name=(_("Full Name")))
    email = models.EmailField(
        max_length=150, unique=True, blank=True, null=True, verbose_name=(_("Email")), db_index=True
    )
    ic_number = models.CharField(
        unique=True, max_length=50, blank=True, null=True)
    gender = models.CharField(max_length=10, choices=[(
        'Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')])
    date_of_birth = models.DateField(null=True, blank=True)
    age = models.CharField(max_length=50, null=True, blank=True)
    phone_number = models.CharField(max_length=15, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    role = models.CharField(
        max_length=10, choices=ROLE_CHOICES, default='patient')
    is_blocked = models.BooleanField(default=False)

    objects = CustomAccountManager()

    EMAIL_FIELD = "email"
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    groups = models.ManyToManyField(
        Group, related_name="custom_user_groups", blank=True)
    user_permissions = models.ManyToManyField(
        Permission, related_name="custom_user_permissions", blank=True
    )

    class Meta:
        verbose_name = _("user")
        verbose_name_plural = _("users")

    def __str__(self) -> str:
        return self.full_name


class UserProfile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="user_profile")
    profile_pic = models.ImageField(
        upload_to="user-profiles", null=True, blank=True)
    height = models.CharField(max_length=50, null=True, blank=True)
    weight = models.CharField(max_length=50, null=True, blank=True)
    bmi = models.CharField(max_length=50, null=True, blank=True)

    def __str__(self) -> str:
        return str(self.user)


class UserOtp(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="otp")
    otp_code = models.CharField(max_length=4)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def is_expired(self):
        return timezone.now() > self.expires_at

    @staticmethod
    def generate_otp():
        return str(random.randint(1000, 9999))

    @staticmethod
    def create_otp(user):
        otp_code = UserOtp.generate_otp()
        expiration_time = timezone.now() + timezone.timedelta(minutes=5)

        # Update or create OTP entry
        otp_entry, created = UserOtp.objects.update_or_create(
            user=user,
            defaults={"otp_code": otp_code, "expires_at": expiration_time}
        )
        return otp_entry


class UserNotification(BaseModel):
    SCREENING_REPORT = 'screening_report'
    DOCTOR_NOTE = 'doctor_note'

    NOTIFICATION_TYPES = [
        (SCREENING_REPORT, 'Screening Report Ready'),
        (DOCTOR_NOTE, 'Doctor Note Added'),
    ]

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="notifications")
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    report_id = models.CharField(max_length=200, null=True, blank=True)
    notification_type = models.CharField(
        max_length=50, choices=NOTIFICATION_TYPES)

    def __str__(self) -> str:
        return f"{self.user.full_name} - {self.notification_type}"

    class Meta:
        verbose_name = _("User Notification")
        verbose_name_plural = _("User Notifications")
        ordering = ['-created_at']
