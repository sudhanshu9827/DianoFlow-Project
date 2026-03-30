# filters.py

import django_filters
from reports_app.models import Report
from django.db.models import Q


class ReportFilter(django_filters.FilterSet):
    report_status = django_filters.CharFilter(
        field_name='report_status', lookup_expr='iexact')
    start_date = django_filters.DateFilter(
        method='filter_by_status_date_range', label='Start date')
    end_date = django_filters.DateFilter(
        method='filter_by_status_date_range', label='End date')

    class Meta:
        model = Report
        fields = ['report_status']

    def filter_by_status_date_range(self, queryset, name, value):
        status = self.data.get("report_status")
        start = self.data.get("start_date")
        end = self.data.get("end_date")

        if not status:
            return queryset

        if status == "pending":
            date_field = "generated_date"
        elif status == "reviewed":
            date_field = "reviewed_date"
        elif status == "sent":
            date_field = "sent_report_date"
        else:
            return queryset

        if start and end:
            filter_kwargs = {
                f"{date_field}__date__range": [start, end]
            }
            return queryset.filter(**filter_kwargs)
        return queryset
