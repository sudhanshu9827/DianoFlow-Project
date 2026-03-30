from rest_framework import serializers
from reports_app.models import Report, ReportRemarks, ReportSendLog, BioMarkLabReportDetails,GroupData_AbnormalBiomarker,GroupData_NormalBiomarker
from core.models import Suggestion
from django.contrib.auth import get_user_model
from reports_app.api.web_apis.serializers import LabReportWebSerializer
User = get_user_model()


class UserInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", 'full_name', 'email',
                  'ic_number', 'gender', 'phone_number']


class SuggestionDetailsSerializer(serializers.ModelSerializer):

    class Meta:
        model = Suggestion
        fields = '__all__'


class ReportRemarksSerializer(serializers.ModelSerializer):
    suggestions = SuggestionDetailsSerializer(
        many=True, read_only=True)
    suggestion_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Suggestion.objects.all(),
        write_only=True,
        source='suggestions'
    )

    class Meta:
        model = ReportRemarks
        fields = ['id', 'report', 'email_context',
                  'comments', 'suggestions', "suggestion_ids"]


class BioMarkLabReportAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = BioMarkLabReportDetails
        fields = ('id', 'external_id', 'patient_name', 'lab_ref_id', 'date_of_test',
                  'date_of_result', 'status', 'verified', 'has_pdf', 'mode',
                  'lab_state', 'doctor_code', 'email', 'created_at', 'updated_at')


class ReportSerializer(serializers.ModelSerializer):
    user = UserInfoSerializer()
    is_user_found = serializers.SerializerMethodField()
    lab_report = BioMarkLabReportAdminSerializer()
    remarks = serializers.SerializerMethodField()

    class Meta:
        model = Report
        fields = ['id', 'first_name', 'last_name',
                  'report_status', 'comments', 'generated_date', 'reviewed_date', 'sent_report_date',
                  'created_at', "is_user_found",  "pdf", 'user', "lab_report", "remarks"]

    def get_is_user_found(self, obj):
        return obj.user is not None

    def get_remarks(self, obj):
        try:
            remark = ReportRemarks.objects.get(report=obj)
            return ReportRemarksSerializer(remark).data
        except ReportRemarks.DoesNotExist:
            return None


class ReportDetailSerializer(serializers.ModelSerializer):
    user = UserInfoSerializer()
    lab_report = LabReportWebSerializer()
    remarks = serializers.SerializerMethodField()

    class Meta:
        model = Report
        fields = ['id', 'first_name', 'last_name',
                  'report_status', 'comments', 'generated_date', 'reviewed_date', 'sent_report_date',
                  'created_at', "pdf", 'user', "lab_report", "remarks"]

    def get_remarks(self, obj):
        try:
            remark = ReportRemarks.objects.get(report=obj)
            return ReportRemarksSerializer(remark).data
        except ReportRemarks.DoesNotExist:
            return None


class ReportStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = ['report_status']


class AssignReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = ['user']


class ReportSendSerializer(serializers.Serializer):
    report_id = serializers.UUIDField(required=True)
    send_to_guest = serializers.BooleanField()
    guest_user_email = serializers.EmailField(required=False)
    guest_user_name = serializers.CharField(required=False)
    guest_user_number = serializers.CharField(required=False)

    def validate(self, data):
        if data['send_to_guest']:
            if not data.get('guest_user_email'):
                raise serializers.ValidationError("Guest email is required.")

        report_id = data.get('report_id')
        try:
            report = Report.objects.get(id=report_id)
            if not report.user:
                raise serializers.ValidationError(
                    "report is not assigned to any user.")
        except Report.DoesNotExist:
            raise serializers.ValidationError("Report does not exist.")

        return data


class ReportSendLogSerializer(serializers.ModelSerializer):
    user = UserInfoSerializer()

    class Meta:
        model = ReportSendLog
        fields = ("id", "report", "is_failed",
                  "sent_to_guest_user", "guest_user_name", "guest_user_email", "guest_user_number", "error_message", "created_at", "user", )


class MonthlyReportStatSerializer(serializers.Serializer):
    month = serializers.CharField()
    count = serializers.IntegerField()


class DashboardReportSendSummarySerializer(serializers.Serializer):
    total_reports_sent = serializers.IntegerField()
    monthly_data = MonthlyReportStatSerializer(many=True)


class GroupDataAbnormalAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = GroupData_AbnormalBiomarker
        fields = ['biomarker_abnormal', 'name',
                  'unit', 'code', 'type_name', 'full_name', 'observation_value', 'reference_range', 'boundaries']


class GroupDataNormalAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = GroupData_NormalBiomarker
        fields = ['biomarker_normal', 'name',
                  'unit', 'code', 'type_name', 'full_name', 'observation_value', 'reference_range', 'boundaries']
