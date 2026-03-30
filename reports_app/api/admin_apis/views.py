from rest_framework import generics, filters, status
from rest_framework.views import APIView
from rest_framework.permissions import IsAdminUser
from reports_app.models import Report, ReportRemarks, ReportSendLog , GroupData_AbnormalBiomarker, GroupData_NormalBiomarker
from reports_app.api.admin_apis.serializers import (ReportSerializer, AssignReportSerializer, ReportRemarksSerializer,
                                                    ReportStatusUpdateSerializer, ReportSendSerializer, ReportSendLogSerializer,
                                                    DashboardReportSendSummarySerializer, ReportDetailSerializer,GroupDataNormalAdminSerializer,GroupDataAbnormalAdminSerializer)
from common.pagination import CustomPagination
from utils.biomark import fetch_and_store_patients
from django.utils.translation import gettext_lazy as _
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from utils.email_service import send_report_via_email
from django.core.files.storage import default_storage
from utils.reports import get_report_send_summary
from .filters import ReportFilter
from django_filters.rest_framework import DjangoFilterBackend
from utils.notifications import notify_screening_report_ready
from utils.sms_service import send_report_url_via_sms


class ReportListView(generics.ListAPIView):
    serializer_class = ReportSerializer
    permission_classes = [IsAdminUser]
    queryset = Report.objects.filter(
        is_deleted=False).order_by("-created_at")
    pagination_class = CustomPagination

    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = ReportFilter
    search_fields = ["first_name", "last_name", "report_status"]


class ReportRetrieveView(generics.RetrieveDestroyAPIView):
    serializer_class = ReportDetailSerializer
    permission_classes = [IsAdminUser]
    queryset = Report.objects.filter(is_deleted=False)
    lookup_field = "id"

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response(
            {"message": _("Report has been soft deleted successfully.")},
            status=status.HTTP_200_OK,
        )


class UpdateReportStatusAPIView(generics.UpdateAPIView):
    queryset = Report.objects.filter(is_deleted=False)
    serializer_class = ReportStatusUpdateSerializer
    permission_classes = [IsAdminUser]
    lookup_field = 'id'


class AssignReportView(generics.UpdateAPIView):
    queryset = Report.objects.filter(is_deleted=False)
    serializer_class = AssignReportSerializer
    permission_classes = [IsAdminUser]
    lookup_field = "id"


class ReportRemarksCreateAPIView(generics.CreateAPIView):
    queryset = ReportRemarks.objects.all()
    serializer_class = ReportRemarksSerializer
    permission_classes = [IsAdminUser]


class ReportRemarksDetailAPIView(generics.RetrieveUpdateAPIView):
    queryset = ReportRemarks.objects.all()
    serializer_class = ReportRemarksSerializer
    permission_classes = [IsAdminUser]

    def get_object(self):
        report_id = self.kwargs.get('report_id')
        return get_object_or_404(ReportRemarks, report__id=report_id)


class FetchReportsAPIView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        """Triggers fetching data and storing it in the database."""
        try:
            response = fetch_and_store_patients()
            return response
        except Exception as e:
            return Response({"error": str(e)}, status=500)


class SendReportView(generics.GenericAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = ReportSendSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        report = self._get_report(data["report_id"])
        if not report:
            return Response({"error": "Report not found."}, status=status.HTTP_404_NOT_FOUND)

        if not self._report_file_exists(report):
            return Response({"error": "Report file not found."}, status=status.HTTP_404_NOT_FOUND)

        try:
            pdf_bytes = self._read_pdf(report)
        except Exception:
            return Response({"error": "Failed to read report file."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        try:
            if data["send_to_guest"]:
                return self._handle_guest_send(report.user, report, data, pdf_bytes)
            else:
                if not report.user:
                    return Response({"error": "Report has no assigned user."}, status=status.HTTP_400_BAD_REQUEST)
                return self._handle_user_send(report.user, report, pdf_bytes)
        except Exception as e:
            return self._log_and_respond_failure(report.user, report, data, str(e))

    def _get_report(self, report_id):
        try:
            return Report.objects.get(id=report_id)
        except Report.DoesNotExist:
            return None

    def _report_file_exists(self, report):
        return report.pdf and default_storage.exists(report.pdf.name)

    def _read_pdf(self, report):
        with open(report.pdf.path, "rb") as f:
            return f.read()

    def _handle_guest_send(self, user, report, data, pdf_bytes):
        guest_name = data.get("guest_user_name", "Guest")
        guest_email = data["guest_user_email"]
        guest_number = data.get("guest_user_number")

        # 1. Send email to guest
        try:
            send_report_via_email(
                to_email=guest_email,
                user_name=guest_name,
                report=report,
                is_guest=True,
                attachment_bytes=pdf_bytes
            )
        except:
            return Response(
                {"error": "No remarks found for this report."},
                status=status.HTTP_404_NOT_FOUND
            )
        # 2. Log the report sending
        ReportSendLog.objects.create(
            user=user,
            report=report,
            is_failed=False,
            sent_to_guest_user=True,
            guest_user_name=guest_name,
            guest_user_email=guest_email,
            guest_user_number=guest_number
        )

        # 3. Update report status
        report.report_status = "sent"
        report.save(update_fields=["report_status"])

        # 4. Send report URL via SMS if number is provided
        if guest_number:
            report_url = f"https://yourdomain.com/reports/view/{report.id}/"
            send_report_url_via_sms(
                to=guest_number,
                report_url=report_url
            )

        return Response({"message": "Report sent to guest successfully."})

    def _handle_user_send(self, user, report, pdf_bytes):
        assigned_user = user
        try:
            send_report_via_email(
                to_email=assigned_user.email,
                user_name=assigned_user.full_name,
                report=report,
                is_guest=False,
                attachment_bytes=pdf_bytes
            )
        except:
            return Response(
                {"error": "No remarks found for this report."},
                status=status.HTTP_404_NOT_FOUND
            )

        ReportSendLog.objects.create(
            user=user,
            report=report,
            is_failed=False,
            sent_to_guest_user=False
        )
        # ✅ Update report status to "sent"
        report.report_status = "sent"
        report.save(update_fields=["report_status"])

        # notify the user about the report
        notify_screening_report_ready(report.user, report.id)

        # ✅ Notify the user about the report on sms
        if assigned_user.phone_number:
            report_url = f"https://yourdomain.com/reports/view/{report.id}/"
            send_report_url_via_sms(
                to=assigned_user.phone_number,
                report_url=report_url,
                patient_name=assigned_user.full_name,
                report_id=report.id
            )

        return Response({"message": "Report sent to user successfully."})

    def _log_and_respond_failure(self, user, report, data, error_message):
        ReportSendLog.objects.create(
            user=user,
            report=report,
            is_failed=True,
            sent_to_guest_user=data.get("send_to_guest", False),
            guest_user_name=data.get("guest_user_name"),
            guest_user_email=data.get("guest_user_email"),
            guest_user_number=data.get("guest_user_number"),
            error_message=error_message
        )
        return Response({"error": "Failed to send email."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ReportSendLogView(generics.ListAPIView):
    serializer_class = ReportSendLogSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        report_id = self.kwargs.get('id')
        return ReportSendLog.objects.filter(report__id=report_id).order_by('-created_at')


class DashboardReportSendLogSummaryView(generics.ListAPIView):
    serializer_class = DashboardReportSendSummarySerializer

    def list(self, request, *args, **kwargs):
        year = request.query_params.get("year")
        summary_data = get_report_send_summary(year=year)
        return Response(self.serializer_class(summary_data).data)

class GetReportBioMarkerDetailsAdminView(generics.RetrieveAPIView):
    permission_classes = [IsAdminUser]

    def retrieve(self, request, report_id, biomark_id, *args, **kwargs):
        # Validate the report
        report = get_object_or_404(
            Report.objects.only('id', 'lab_report_id'),
            pk=report_id,
            is_deleted=False,
        )
        lab_report_id = report.lab_report.id

        abnormal_group = (
            GroupData_AbnormalBiomarker.objects
            .select_related('biomarker_abnormal')
            .only('id', 'biomarker_abnormal__lab_report_id')
            .filter(pk=biomark_id, biomarker_abnormal__lab_report_id=lab_report_id)
            .first()
        )
        if abnormal_group:
            serializer = GroupDataAbnormalAdminSerializer(abnormal_group)
            return Response(serializer.data, status=status.HTTP_200_OK)

        # Try normal group data
        normal_group = (
            GroupData_NormalBiomarker.objects
            .select_related('biomarker_normal')
            .only('id', 'biomarker_normal__lab_report_id')
            .filter(pk=biomark_id, biomarker_normal__lab_report_id=lab_report_id)
            .first()
        )
        if normal_group:
            serializer = GroupDataNormalAdminSerializer(normal_group)
            return Response(serializer.data, status=status.HTTP_200_OK)

        # If neither found
        return Response(
            {"detail": "No matching biomarker data found for the given report."},
            status=status.HTTP_404_NOT_FOUND
        )
