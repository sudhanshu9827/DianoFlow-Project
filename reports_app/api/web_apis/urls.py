from django.urls import path
from .views import UserReportListView, UserReportRetrieveView, ReportPDFView, GetReportBioMarkerDetailsView

urlpatterns = [
    path('', UserReportListView.as_view(), name='user-report-list'),
    path('<uuid:id>/', UserReportRetrieveView.as_view(),
         name='user-report-retrieve'),
    path('<uuid:id>/generate-pdf/', ReportPDFView.as_view(), name="report-pdf"),
    path('<uuid:report_id>/biomarker/<uuid:biomark_id>/',
         GetReportBioMarkerDetailsView.as_view(), name='biomarker-details'),
]
