from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.exceptions import ValidationError
from common.serializers import Base64ImageField
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from datetime import date
from django.utils.timezone import now
from users.models import UserProfile
User = get_user_model()


class AdminLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get("email")
        password = data.get("password")

        user = User.objects.filter(email=email).first()
        if not user:
            raise serializers.ValidationError(_("No such user exists"))

        if user.is_blocked:
            raise serializers.ValidationError(_("User account is blocked"))

        if not user.is_superuser:  # Check if the user is a super admin
            raise serializers.ValidationError(
                _("You do not have permission to log in"))

        user = authenticate(email=email, password=password)
        if not user:
            raise serializers.ValidationError(_("Invalid credentials"))

         # ✅ Update last_login timestamp
        user.last_login = now()
        user.save(update_fields=["last_login"])

        data["user"] = user
        return data

    def get_token(self, user):
        token = RefreshToken.for_user(user)
        return str(token.access_token)


class AdminChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True, required=True)
    new_password = serializers.CharField(
        write_only=True, required=True, min_length=8)
    confirm_new_password = serializers.CharField(
        write_only=True, required=True)

    def validate(self, data):
        """Ensure new password and confirm password match."""
        if data["new_password"] != data["confirm_new_password"]:
            raise serializers.ValidationError(
                {"confirm_new_password": _("New passwords do not match.")})
        return data


class UserCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "full_name", "email", "ic_number", "gender", "date_of_birth",
                  "age", "phone_number", "address", "is_active", "is_blocked"]

    def validate(self, attrs):
        email = attrs.get('email', '').strip() or None
        phone_number = attrs.get('phone_number', '').strip() or None

        if not (email or phone_number):
            raise serializers.ValidationError(
                "At least one of 'email' or 'phone number' must be provided."
            )

        attrs['email'] = email.lower()
        attrs['phone_number'] = phone_number
        return attrs

    def create(self, validated_data):
        user = User.objects.create(**validated_data)
        user.set_unusable_password()
        user.save()
        return user


class UserListSerializer(serializers.ModelSerializer):
    total_reports = serializers.SerializerMethodField()
    age = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "full_name", "email", "phone_number", "ic_number",
                  "address", "date_of_birth", "gender", "is_active", "last_login", "is_blocked", "total_reports", "age",]

    def get_total_reports(self, obj):
        return obj.reports.filter(report_status='sent').count()

    def get_age(self, obj):
        if obj.date_of_birth:
            today = date.today()
            age = today.year - obj.date_of_birth.year - (
                (today.month, today.day) < (
                    obj.date_of_birth.month, obj.date_of_birth.day)
            )
            return age
        return None


class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ["id", "full_name", "email", "phone_number", "ic_number",
                  "address", "date_of_birth", "gender", "age", "is_active", "is_blocked"]


class ProfileDetailsSerializer(serializers.ModelSerializer):
    profile_pic = Base64ImageField(
        max_length=None,
        use_url=True,
        required=False,
        allow_null=True,
        allow_empty_file=True,
    )

    class Meta:
        model = UserProfile
        fields = ["profile_pic", "height", "weight", "bmi"]


class UserProfileSerializer(serializers.ModelSerializer):
    profile = ProfileDetailsSerializer(source="user_profile")

    class Meta:
        model = User
        fields = ["id", "full_name", "email",
                  "phone_number", 'profile', 'last_login']
        read_only_fields = ["last_login"]

    def update(self, instance, validated_data):
        profile_data = validated_data.pop("user_profile", {})

        # Update User model fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        # Update UserProfile model fields
        user_profile, _ = UserProfile.objects.get_or_create(user=instance)
        profile_serializer = ProfileDetailsSerializer(
            instance=user_profile, data=profile_data, partial=True)
        profile_serializer.is_valid(raise_exception=True)
        profile_serializer.save()

        return instance
