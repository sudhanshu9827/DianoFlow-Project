from django.urls import path
from reports_app.api.admin_apis.views import (ReportListView, ReportRetrieveView, AssignReportView, FetchReportsAPIView,
                                              ReportRemarksCreateAPIView, ReportRemarksDetailAPIView, UpdateReportStatusAPIView,
                                              SendReportView, ReportSendLogView, DashboardReportSendLogSummaryView,GetReportBioMarkerDetailsAdminView)

urlpatterns = [
    path('', ReportListView.as_view(), name='report-list-create'),
    path("<uuid:id>/", ReportRetrieveView.as_view(), name="report-detail"),
    path("<uuid:id>/status", UpdateReportStatusAPIView.as_view(),
         name="report-update-status"),
    path('<uuid:id>/assign/',
         AssignReportView.as_view(), name='report-assign'),
    path("fetch-reports/", FetchReportsAPIView.as_view(),
         name="fetch-reports"),
    path('remarks/', ReportRemarksCreateAPIView.as_view(), name='remarks-create'),
    path('remarks/<uuid:report_id>/', ReportRemarksDetailAPIView.as_view(),
         name='remarks-detail'),
    path('send-report/', SendReportView.as_view(), name='send-report-email'),
    path('<uuid:id>/logs',
         ReportSendLogView.as_view(), name='report-send-log'),
    path('report-send-summary/', DashboardReportSendLogSummaryView.as_view(),
         name='report-send-summary'),
     path('<uuid:report_id>/biomarker/<uuid:biomark_id>/',
         GetReportBioMarkerDetailsAdminView.as_view(), name='biomarker-details'),

]
