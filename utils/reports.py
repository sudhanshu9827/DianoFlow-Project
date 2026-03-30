# utils/reports.py
from io import BytesIO
from django.template.loader import render_to_string
from django.core.files.base import ContentFile
from xhtml2pdf import pisa
from reports_app.models import Report, ReportSendLog
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
from collections import OrderedDict
from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.utils.timezone import now
from django.utils.translation import gettext_lazy as _


def generate_report_pdf(report: Report) -> Report:
    lab_report = report.lab_report
    patient = lab_report.patient

    # Fetch the related data explicitly using .all()
    normal_biomarkers = lab_report.normal_biomarkers.prefetch_related(
        "group_data").all()
    abnormal_biomarkers = lab_report.abnormal_biomarkers.prefetch_related(
        "group_data").all()
    other_biomarkers = lab_report.other_biomarkers.all()

    # Create the context dictionary with iterables
    context = {
        "report": report,
        "patient": patient,
        "normal_biomarkers": normal_biomarkers,
        "abnormal_biomarkers": abnormal_biomarkers,
        "other_biomarkers": other_biomarkers,
    }

    # Render HTML string using Django template
    html_string = render_to_string("report/report_template.html", context)

    # Generate PDF
    result = BytesIO()
    pisa_status = pisa.CreatePDF(html_string, dest=result)

    # Check if PDF creation was successful
    if pisa_status.err:
        raise Exception("PDF generation failed")

    # Save the generated PDF to the report
    report.pdf.save(f"report_{report.id}.pdf", ContentFile(result.getvalue()))
    report.save()

    return report


def get_report_send_summary(year=None):
    today = now().date()
    base_qs = ReportSendLog.objects.filter(is_failed=False)

    # Total reports sent
    total_reports_sent = base_qs.count()

    monthly_data_map = OrderedDict()

    if year:
        # Full year: Jan to Dec
        from_date = date(int(year), 1, 1)
        to_date = date(int(year), 12, 31)
        for m in range(1, 13):
            month_str = f"{year}-{m:02d}"
            monthly_data_map[month_str] = 0
    else:
        # Last 12 months including current
        from_date = today.replace(day=1) - relativedelta(months=11)
        to_date = today
        for i in range(12):
            dt = from_date + relativedelta(months=i)
            month_str = dt.strftime("%Y-%m")
            monthly_data_map[month_str] = 0

    monthly_qs = (
        base_qs
        .filter(created_at__date__range=(from_date, to_date))
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )

    for item in monthly_qs:
        month_str = item["month"].strftime("%Y-%m")
        if month_str in monthly_data_map:
            monthly_data_map[month_str] = item["count"]

    monthly_data = [{"month": k, "count": v}
                    for k, v in monthly_data_map.items()]

    return {
        "total_reports_sent": total_reports_sent,
        "monthly_data": monthly_data,
    }
