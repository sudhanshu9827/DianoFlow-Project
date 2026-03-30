from rest_framework import generics, status
from rest_framework.permissions import IsAdminUser
from rest_framework import filters
from rest_framework.response import Response
from reports_app.models import Report
from common.pagination import CustomPagination
from .filters import TestCatalogFilter, SuggestionFilter
from django_filters.rest_framework import DjangoFilterBackend
from core.models import (TestCatalog, TestCatalogCategory,
                         Content, ScrapperLogs, SmtpCred, SmsCred, Suggestion)
from core.api.admin_apis.serializers import (TestCatalogSerializer, TestCatalogCategorySerializer,
                                             ContentSerializer, ScrapperLogsSerializer,
                                             SmtpCredSerializer, SmsCredSerializer, AdminDashboardSerializer, SuggestionSerializer)

from django.contrib.auth import get_user_model
User = get_user_model()


# class TestCatalogListCreateView(generics.ListCreateAPIView):
#     queryset = TestCatalog.objects.all().order_by("-created_at")
#     serializer_class = TestCatalogSerializer
#     permission_classes = [IsAdminUser]
#     pagination_class = CustomPagination
#     filter_backends = [DjangoFilterBackend, filters.SearchFilter]
#     filterset_class = TestCatalogFilter
#     search_fields = ["name", "code"]

    # def create(self, request, *args, **kwargs):
    #     serializer = self.get_serializer(data=request.data)
    #     serializer.is_valid(raise_exception=True)
    #     serializer.save()
    #     return Response(
    #         {"message": "Catalog added successfully", "catalog": serializer.data},
    #         status=status.HTTP_201_CREATED,
    #     )


class TestCatalogRetrieveUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    queryset = TestCatalog.objects.all()
    serializer_class = TestCatalogSerializer
    permission_classes = [IsAdminUser]
    lookup_field = "id"

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(
            instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"message": "Catalog updated successfully", "catalog": serializer.data},
            status=status.HTTP_200_OK,
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.delete()
        return Response(
            {"message": "Catalog deleted successfully"},
            status=status.HTTP_200_OK,
        )


class TestCatalogCategoryListCreateView(generics.ListCreateAPIView):
    queryset = TestCatalogCategory.objects.all().order_by("-created_at")
    serializer_class = TestCatalogCategorySerializer
    permission_classes = [IsAdminUser]
    pagination_class = CustomPagination
    filter_backends = [filters.SearchFilter]
    search_fields = ["name"]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"message": "Catalog Category added successfully",
                "category": serializer.data},
            status=status.HTTP_201_CREATED,
        )


class TestCatalogCategoryRetrieveUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TestCatalogCategorySerializer
    queryset = TestCatalogCategory.objects.all()
    permission_classes = [IsAdminUser]
    lookup_field = "id"


class SuggestionListCreateView(generics.ListCreateAPIView):
    queryset = Suggestion.objects.all()
    serializer_class = SuggestionSerializer
    permission_classes = [IsAdminUser]
    pagination_class = CustomPagination
    filter_backends = [filters.SearchFilter]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = SuggestionFilter
    search_fields = ["suggestion_name", "test_catalog_category__name"]


class SuggestionRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Suggestion.objects.all()
    serializer_class = SuggestionSerializer
    permission_classes = [IsAdminUser]
    lookup_field = 'id'


class ContentView(generics.RetrieveUpdateAPIView):
    serializer_class = ContentSerializer
    permission_classes = [IsAdminUser]

    def get_object(self):
        obj = Content.objects.first()
        if obj is None:
            obj = Content.objects.create()
        return obj

    def post(self, request, *args, **kwargs):
        content_instance = self.get_object()
        serializer = self.get_serializer(
            content_instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)


class ScrapperLogsListView(generics.ListAPIView):
    serializer_class = ScrapperLogsSerializer
    permission_classes = [IsAdminUser]
    queryset = ScrapperLogs.objects.filter(is_deleted=False).order_by(
        "-created_at")

    filter_backends = [filters.SearchFilter]
    search_fields = ["failed_reason", "logs"]


class SmtpCredView(generics.GenericAPIView):
    serializer_class = SmtpCredSerializer
    permission_classes = [IsAdminUser]

    def get_object(self):
        return SmtpCred.objects.first()

    def get(self, request, *args, **kwargs):
        smtp_instance = self.get_object()
        if not smtp_instance:
            return Response({"detail": "SMTP credentials not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = self.get_serializer(smtp_instance)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        smtp_instance = self.get_object()

        if smtp_instance:
            serializer = self.get_serializer(
                smtp_instance, data=request.data, partial=True)
        else:
            serializer = self.get_serializer(data=request.data)

        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)


class SmsCredView(generics.GenericAPIView):
    serializer_class = SmsCredSerializer
    permission_classes = [IsAdminUser]

    def get_object(self):
        return SmsCred.objects.first()

    def get(self, request, *args, **kwargs):
        sms_instance = self.get_object()
        if not sms_instance:
            return Response({"detail": "SMS credentials not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = self.get_serializer(sms_instance)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        sms_instance = self.get_object()

        if sms_instance:
            serializer = self.get_serializer(
                sms_instance, data=request.data, partial=True)
        else:
            serializer = self.get_serializer(data=request.data)

        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)


class AdminDashboardView(generics.GenericAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = AdminDashboardSerializer

    def get(self, request, *args, **kwargs):
        """Fetch and return admin dashboard statistics."""
        pending_report = Report.objects.filter(
            report_status="pending", is_deleted=False).count()
        reviewed = Report.objects.filter(
            report_status="reviewed", is_deleted=False).count()
        sent_to_patient = Report.objects.filter(
            report_status="sent", is_deleted=False).count()
        total_users = User.objects.filter(
            role="patient", is_deleted=False).count()

        last_scrap_log = ScrapperLogs.objects.filter(
            is_success=True).order_by("-created_at").first()
        last_data_scrap = last_scrap_log.created_at if last_scrap_log else None

        data = {
            "pending_report": pending_report,
            "reviewed": reviewed,
            "sent_to_patient": sent_to_patient,
            "total_users": total_users,
            "last_data_scrap": last_data_scrap,
        }

        serializer = self.get_serializer(data)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
class TestCatalogListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdminUser]
    queryset = TestCatalog.objects.all().order_by("-created_at")
    serializer_class = TestCatalogSerializer
    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = TestCatalogFilter
    search_fields = ["name", "code"]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"message": "Catalog added successfully", "catalog": serializer.data},
            status=status.HTTP_201_CREATED,
        )
    
