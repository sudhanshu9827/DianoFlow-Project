from rest_framework.generics import ListAPIView, RetrieveAPIView, GenericAPIView
from rest_framework.permissions import IsAuthenticated
from reports_app.models import Report
from .serializers import ReportWebSerializer, ReportDetailsWebSerializer, ReportPDFSerializer
from rest_framework.exceptions import PermissionDenied
from utils.reports import generate_report_pdf
from rest_framework.response import Response
from rest_framework import status
from django.utils.translation import gettext_lazy as _
from django.shortcuts import get_object_or_404
from reports_app.models import GroupData_AbnormalBiomarker, GroupData_NormalBiomarker
from .serializers import GroupDataAbnormalWebSerializer, GroupDataNormalWebSerializer


class UserReportListView(ListAPIView):
    serializer_class = ReportWebSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Report.objects.filter(user=self.request.user, report_status="sent")


class UserReportRetrieveView(RetrieveAPIView):
    serializer_class = ReportDetailsWebSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'id'

    def get_queryset(self):
        return Report.objects.select_related('lab_report').all()

    def get_object(self):
        report = super().get_object()

        if not report.user or report.user != self.request.user:
            raise PermissionDenied(
                "You do not have permission to access this report.")

        if report.report_status != "sent":
            raise PermissionDenied("This report is not available yet.")

        return report


class ReportPDFView(RetrieveAPIView):
    queryset = Report.objects.all()
    serializer_class = ReportPDFSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'id'

    def retrieve(self, request, *args, **kwargs):
        report = self.get_object()

        # Generate the PDF if it doesn't exist yet
        if not report.pdf:
            generate_report_pdf(report)

        # Get the full URL for the PDF
        pdf_url = request.build_absolute_uri(report.pdf.url)

        return Response({
            "report_id": report.id,
            "pdf_url": pdf_url
        }, status=status.HTTP_200_OK)


class GetReportBioMarkerDetailsView(RetrieveAPIView):
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, report_id, biomark_id, *args, **kwargs):
        # Validate the report
        report = get_object_or_404(
            Report,
            pk=report_id,
            user=request.user,
            report_status="sent",
            is_deleted=False
        )
        lab_report_id = report.lab_report_id

        # Try abnormal group data
        abnormal_group = (
            GroupData_AbnormalBiomarker.objects
            .select_related('biomarker_abnormal')
            .filter(pk=biomark_id, biomarker_abnormal__lab_report_id=lab_report_id)
            .first()
        )
        if abnormal_group:
            serializer = GroupDataAbnormalWebSerializer(abnormal_group)
            return Response(serializer.data, status=status.HTTP_200_OK)

        # Try normal group data
        normal_group = (
            GroupData_NormalBiomarker.objects
            .select_related('biomarker_normal')
            .filter(pk=biomark_id, biomarker_normal__lab_report_id=lab_report_id)
            .first()
        )
        if normal_group:
            serializer = GroupDataNormalWebSerializer(normal_group)
            return Response(serializer.data, status=status.HTTP_200_OK)

        # If neither found
        return Response(
            {"detail": "No matching biomarker data found for the given report."},
            status=status.HTTP_404_NOT_FOUND
        )
