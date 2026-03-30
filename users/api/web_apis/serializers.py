import re
from rest_framework import serializers
from django.utils.timezone import now
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model
from users.models import UserOtp, UserProfile, UserNotification
from utils.email_service import send_otp
from rest_framework_simplejwt.tokens import RefreshToken
from common.serializers import Base64ImageField
from django.db import transaction
from reports_app.models import Report, BioMarkLabReportDetails, GroupData_NormalBiomarker, GroupData_AbnormalBiomarker, OtherBiomarker
from core.models import Suggestion, TestCatalogCategory,TestCatalog
User = get_user_model()


class UserProfileDetailSerializer(serializers.ModelSerializer):
    profile_pic = Base64ImageField(
        max_length=None,
        use_url=True,
        required=False,
        allow_null=True,
        allow_empty_file=True,
    )

    class Meta:
        model = UserProfile
        fields = ['profile_pic', 'height', 'weight', 'bmi']


class UserProfileWebSerializer(serializers.ModelSerializer):
    profile = UserProfileDetailSerializer(source="user_profile")

    class Meta:
        model = User
        fields = ['id', 'full_name', 'email', 'ic_number', 'gender',
                  'date_of_birth', 'age', 'phone_number', 'address',
                  'role', 'is_blocked', 'profile']
        read_only_fields = ['email', 'role', 'is_blocked']

    def update(self, instance, validated_data):
        profile_data = validated_data.pop('user_profile', None)

        with transaction.atomic():
            # Update User instance
            for attr, value in validated_data.items():
                setattr(instance, attr, value)
            instance.save()

            # Handle UserProfile update or creation
            if profile_data:
                user_profile, created = UserProfile.objects.get_or_create(
                    user=instance)
                for attr, value in profile_data.items():
                    setattr(user_profile, attr, value)
                user_profile.save()

        return instance


class UserLoginWebSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=False, allow_blank=True)
    phone_number = serializers.CharField(required=False, allow_blank=True)
    receive_otp_on_whatsapp = serializers.BooleanField(required=False)

    class Meta:
        model = User
        fields = ["email", "phone_number", "receive_otp_on_whatsapp"]

    def validate(self, data):
        email = data.get("email", "").strip()
        phone_number = data.get("phone_number", "").strip()

        if not email and not phone_number:
            raise serializers.ValidationError(
                _("Either email or phone number is required."))

        if email and phone_number:
            raise serializers.ValidationError(
                _("Provide either email or phone number, not both."))

        user = None
        method = None

        if email:
            user = User.objects.filter(email=email).first()
            if not user:
                raise serializers.ValidationError(
                    _("No user found with this email."))
            method = "email"

        if phone_number:
            if not re.match(r"^\+?\d{10,15}$", phone_number):
                raise serializers.ValidationError(
                    _("Invalid phone number format."))
            user = User.objects.filter(phone_number=phone_number).first()
            if not user:
                raise serializers.ValidationError(
                    _("No user found with this phone number."))
            method = "phone"

        if user and user.is_blocked:
            raise serializers.ValidationError(
                _("Your account has been blocked. Please contact support."))

        otp_entry = UserOtp.create_otp(user)
        send_otp(user, otp_entry.otp_code, method, receive_otp_on_whatsapp=data.get("receive_otp_on_whatsapp"))

        return {"message": "OTP sent successfully."}


class UserOTPVerificationSerializer(serializers.Serializer):
    otp_code = serializers.CharField(max_length=4)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone_number = serializers.CharField(required=False, allow_blank=True)

    def validate(self, data):
        otp_code = data.get("otp_code")
        email = data.get("email", "").strip().lower()
        phone_number = data.get("phone_number", "").strip()

        if not email and not phone_number:
            raise serializers.ValidationError(
                _("Provide either email or phone number."))

        user = None
        if email:
            user = User.objects.filter(email=email).first()
        if phone_number:
            user = User.objects.filter(phone_number=phone_number).first()

        if not user:
            raise serializers.ValidationError(_("User not found."))

        # Fetch OTP
        otp_entry = getattr(user, "otp", None)

        if not otp_entry or otp_entry.otp_code != otp_code or otp_entry.is_expired():
            raise serializers.ValidationError(_("Invalid or expired OTP."))

        # OTP is valid, delete it
        otp_entry.delete()

        # ✅ Update last_login timestamp
        user.last_login = now()
        user.save(update_fields=["last_login"])

        # Generate access & refresh tokens
        refresh = RefreshToken.for_user(user)
        return {
            "message": "OTP verified successfully.",
            "access_token": str(refresh.access_token),
        }


class DashboardLabReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = BioMarkLabReportDetails
        fields = ['id', 'external_id', 'patient_name', 'date_of_result']


class DashboardReportSuggestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Suggestion
        fields = ['suggestion_name',
                  'suggestion_description', 'suggestion_type', 'suggestion_image']


class UserDashboardWebSerializer(serializers.ModelSerializer):
    lab_report = DashboardLabReportSerializer(read_only=True)
    suggestion = serializers.SerializerMethodField()
    biomarkers = serializers.SerializerMethodField()
    doctor_info = serializers.SerializerMethodField()
    insights = serializers.SerializerMethodField()

    class Meta:
        model = Report
        fields = ['id', 'lab_report', 'suggestion',
                  'biomarkers', 'doctor_info' , 'insights']
        ref_name = "WebUserDashboardSerializer"

    def get_insights(self, obj):
        lab_report = obj.lab_report
        if lab_report:

            normal_group = GroupData_NormalBiomarker.objects.filter(
                biomarker_normal__lab_report=lab_report
            ).values_list('code', flat=True)
            abnormal_group = GroupData_AbnormalBiomarker.objects.filter(
                biomarker_abnormal__lab_report=lab_report
            ).values_list('code', flat=True)

            all_codes = list(normal_group) + list(abnormal_group)
            print(f"All codes: {all_codes}")

            test_catalogs = TestCatalog.objects.filter(code__in=all_codes)

            # Map code to TestCatalog
            code_to_catalog = {tc.code: tc for tc in test_catalogs}

            insights = []
            for code in all_codes:
                catalog = code_to_catalog.get(code)
                if catalog:
                    thresholds = catalog.thresholds.all()
                    for threshold in thresholds:
                        if threshold.insight:
                            insights.append(threshold.insight)

            return insights if insights else None

        return None

    def get_suggestion(self, obj):
        remark = getattr(obj, 'remarks', None)
        if remark:
            suggestions = remark.suggestions.all()
            return DashboardReportSuggestionSerializer(suggestions, many=True).data
        return []

    def get_doctor_info(self, obj):
        request = self.context.get("request")
        admin_user = User.objects.filter(
            is_superuser=True).select_related("user_profile").first()

        if not admin_user:
            return None

        profile_pic = getattr(admin_user.user_profile, "profile_pic", None)
        profile_url = (
            request.build_absolute_uri(
                profile_pic.url) if profile_pic and request else None
        )

        return {
            "doctor_name": admin_user.full_name,
            "doctor_profile": profile_url,
        }

    def get_biomarkers(self, obj):
        lab_report = obj.lab_report
        if not lab_report:
            return {
                "total_biomarkers": 0,
                "normal_biomarker": 0,
                "abnormal_biomarker": 0,
                "other_biomarker": 0,

            }

        # Use prefetching-friendly reverse relations and aggregation
        normal_group_count = GroupData_NormalBiomarker.objects.filter(
            biomarker_normal__lab_report=lab_report
        ).count()

        abnormal_group_count = GroupData_AbnormalBiomarker.objects.filter(
            biomarker_abnormal__lab_report=lab_report
        ).count()

        other_biomarker_count = lab_report.other_biomarkers.count()

        total_biomarkers = normal_group_count + \
            abnormal_group_count + other_biomarker_count

        return {
            "total_biomarkers": total_biomarkers,
            "normal_biomarker": normal_group_count,
            "abnormal_biomarker": abnormal_group_count,
            "other_biomarker": other_biomarker_count,

        }


class UserDashboardDetailWebSerializer(serializers.ModelSerializer):
    suggestion = serializers.SerializerMethodField()
    report_id = serializers.SerializerMethodField()
    lab_ref_id = serializers.SerializerMethodField()

    class Meta:
        model = Report
        fields = ['id', 'suggestion', 'report_id', 'lab_ref_id']

    def get_suggestion(self, obj):
        request = self.context.get("request")
        remark = getattr(obj, 'remarks', None)
        if remark:
            suggestions = remark.suggestions.all()
            return DashboardReportSuggestionSerializer(suggestions, many=True, context={"request": request}).data
        return []

    def get_report_id(self, obj):
        return obj.lab_report.external_id if obj.lab_report else None

    def get_lab_ref_id(self, obj):
        return obj.lab_report.lab_ref_id if obj.lab_report else None


class GetTestCatalogCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = TestCatalogCategory
        fields = ['id', 'name']
        ref_name = "WebGetTestCatalogCategorySerializer"


class UserRecommendationWebSerializer(serializers.ModelSerializer):
    test_catalog_category = GetTestCatalogCategorySerializer(read_only=True)

    class Meta:
        model = Suggestion
        fields = ['suggestion_name', 'suggestion_description',
                  'suggestion_type', 'suggestion_image', 'test_catalog_category']
        ref_name = "WebUserRecommendationSerializer"


class UserNotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserNotification
        fields = ['id', 'message', 'is_read',
                  'notification_type','report_id', 'created_at']
    