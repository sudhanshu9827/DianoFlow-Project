from django.db import models
from django.utils.translation import gettext_lazy as _
from common.model import BaseModel
from django.contrib.auth import get_user_model
from core.models import Suggestion
from django.utils import timezone
User = get_user_model()

REPORT_STATUS = [
    ('pending', 'Pending'),
    ('reviewed', 'Reviewed'),
    ('sent', 'Sent')
]


class Report(BaseModel):
    user = models.ForeignKey(
        User, on_delete=models.SET_NULL, related_name='reports', null=True, blank=True)
    lab_report = models.ForeignKey(
        "BioMarkLabReportDetails", on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_reports'
    )
    first_name = models.CharField(max_length=255, null=True, blank=True)
    last_name = models.CharField(max_length=255, null=True, blank=True)
    report_status = models.CharField(
        max_length=255, choices=REPORT_STATUS, default='pending')
    comments = models.TextField(null=True, blank=True)
    generated_date = models.DateTimeField(auto_now_add=True)
    reviewed_date = models.DateTimeField(null=True, blank=True)
    sent_report_date = models.DateTimeField(null=True, blank=True)
    pdf = models.FileField(upload_to="reports_pdf", null=True, blank=True)

    class Meta:
        verbose_name = _("Report")
        verbose_name_plural = _("Reports")

    def __str__(self):
        return str(f"{self.first_name} {self.last_name}")

    def save(self, *args, **kwargs):
        now = timezone.now()

        if self.pk:
            try:
                previous = Report.objects.get(pk=self.pk)

                # Set reviewed_date if status changed to 'reviewed'
                if previous.report_status != 'reviewed' and self.report_status == 'reviewed':
                    self.reviewed_date = now

                # Set sent_report_date if status changed to 'sent'
                if previous.report_status != 'sent' and self.report_status == 'sent':
                    self.sent_report_date = now

            except Report.DoesNotExist:
                # This may happen during first-time creation or race conditions
                pass

        else:
            # New instance: set sent_report_date if status is 'sent'
            if self.report_status == 'sent' and not self.sent_report_date:
                self.sent_report_date = now

            # New instance: set reviewed_date if status is 'reviewed'
            if self.report_status == 'reviewed' and not self.reviewed_date:
                self.reviewed_date = now

        super().save(*args, **kwargs)


class ReportRemarks(BaseModel):
    report = models.OneToOneField(
        Report, on_delete=models.CASCADE, related_name="remarks")
    email_context = models.TextField(null=True, blank=True)
    comments = models.TextField(null=True, blank=True)
    suggestions = models.ManyToManyField(Suggestion, blank=True)

    class Meta:
        verbose_name = _("Report Remarks")
        verbose_name_plural = _("Report Remarks")

    def __str__(self):
        return f"Remarks for Report ID: {str(self.report.id)}"


class BioMarkPatient(BaseModel):
    patient_id = models.BigIntegerField(unique=True)
    first_name = models.CharField(max_length=255, null=True, blank=True)
    last_name = models.CharField(max_length=255, null=True, blank=True)
    ic_number = models.CharField(max_length=255)
    full_name = models.CharField(max_length=255)
    gender = models.CharField(max_length=10)
    date_of_birth = models.DateField()
    biomark_response = models.JSONField(null=True, blank=True)

    class Meta:
        verbose_name = _("BioMark Patient")
        verbose_name_plural = _("BioMark Patients")

    def __str__(self):
        return str(f"{self.first_name} {self.last_name} ")


class ReportSendLog(BaseModel):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="report_user")
    report = models.ForeignKey(
        Report, on_delete=models.CASCADE, related_name='email_logs')
    is_failed = models.BooleanField(default=False)
    sent_to_guest_user = models.BooleanField(default=False)
    guest_user_name = models.CharField(
        max_length=150, null=True, blank=True)
    guest_user_email = models.EmailField(null=True, blank=True)
    guest_user_number = models.CharField(
        max_length=150, null=True, blank=True)
    error_message = models.TextField(blank=True, null=True)

    def __str__(self):
        return str(f"{self.user.first_name} {self.report.id}")


class BioMarkLabReportDetails(BaseModel):
    patient = models.ForeignKey(
        BioMarkPatient, on_delete=models.CASCADE, null=True, blank=True)
    external_id = models.BigIntegerField(unique=True)
    user_id = models.IntegerField(null=True, blank=True)
    lab_ref_id = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)
    date_of_test = models.DateTimeField(null=True, blank=True)
    date_of_result = models.DateTimeField(null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    status = models.BooleanField(default=False)
    name = models.CharField(max_length=255, null=True, blank=True)
    auto_release = models.BooleanField(default=False)
    migrated = models.BooleanField(default=True)
    provider_id = models.IntegerField(null=True, blank=True)
    has_pdf = models.BooleanField(default=False)
    mode = models.IntegerField(null=True, blank=True)
    s3_artifact = models.URLField(max_length=500, null=True, blank=True)
    data_source_id = models.CharField(max_length=255, null=True, blank=True)
    order_placer = models.CharField(max_length=255, null=True, blank=True)
    verified = models.BooleanField(default=False)
    orm_identification_number = models.CharField(
        max_length=255, null=True, blank=True)
    patient_name = models.CharField(max_length=255, null=True, blank=True)
    provider_unique_code = models.CharField(
        max_length=255, null=True, blank=True)
    pdf_file_name = models.CharField(max_length=255, null=True, blank=True)
    doctor_note = models.TextField(null=True, blank=True)
    ext_ref = models.CharField(max_length=255, null=True, blank=True)
    lab_state = models.CharField(max_length=255, null=True, blank=True)
    doctor_code = models.CharField(max_length=255, null=True, blank=True)
    is_covid = models.BooleanField(default=False)
    user_dependent_id = models.IntegerField(null=True, blank=True)
    result_read = models.BooleanField(default=False)
    specimen_received_time = models.DateTimeField(null=True, blank=True)
    validated_by = models.CharField(max_length=255, null=True, blank=True)
    sent_to_patient = models.BooleanField(null=True, blank=True)
    has_secondary_pdf = models.BooleanField(null=True, blank=True)
    lab_number = models.CharField(max_length=255, null=True, blank=True)
    pdf_url = models.URLField(max_length=500, null=True, blank=True)
    secondary_pdf_url = models.URLField(max_length=500, null=True, blank=True)
    lab_report_type = models.CharField(max_length=255, null=True, blank=True)
    patient_lab_report_id = models.IntegerField(null=True, blank=True)
    report_valid = models.BooleanField(default=True)
    pdf_data = models.TextField(null=True, blank=True)
    BioMarkRawData = models.JSONField(null=True, blank=True)

    class Meta:
        verbose_name = _("BioMark LabReport Details")
        verbose_name_plural = _("BioMark LabReport Details")

    def __str__(self):
        return f' {str(self.external_id)} - {str(self.patient_name)}'


class AbnormalBiomarker(BaseModel):
    lab_report = models.ForeignKey(
        BioMarkLabReportDetails, related_name='abnormal_biomarkers', on_delete=models.CASCADE)
    group_name = models.CharField(max_length=255)
    group_report = models.TextField()
    group_comments = models.TextField()
    panel_name = models.CharField(max_length=255, null=True, blank=True)
    priority = models.IntegerField(null=True, blank=True)
    code = models.CharField(max_length=255, null=True, blank=True)
    tiebreaker = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        verbose_name = _("BioMark lab report abnormal biomarker")
        verbose_name_plural = _("BioMark lab report abnormal biomarker")

    def __str__(self):
        return f"{self.lab_report.patient_name} : {self.lab_report.external_id} - {self.lab_report.user_id}"


class OtherBiomarker(BaseModel):
    lab_report = models.ForeignKey(
        BioMarkLabReportDetails, related_name='other_biomarkers', on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=255)
    patient_lab_panel_id = models.IntegerField(null=True, blank=True)
    reference_range = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        verbose_name = _("BioMark lab report Other Biomarker")
        verbose_name_plural = _("BioMark lab report Other Biomarkers")

    def __str__(self):
        return f"{self.lab_report.patient_name} : {self.lab_report.external_id} - {self.lab_report.user_id}"


class NormalBiomarker(BaseModel):
    lab_report = models.ForeignKey(
        BioMarkLabReportDetails, related_name='normal_biomarkers', on_delete=models.CASCADE)
    group_name = models.CharField(max_length=255)
    group_report = models.TextField()
    group_comments = models.TextField()
    panel_name = models.CharField(max_length=255, null=True, blank=True)
    priority = models.IntegerField(null=True, blank=True)
    code = models.CharField(max_length=255, null=True, blank=True)
    tiebreaker = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        verbose_name = _("BioMark lab report Normal biomarker")
        verbose_name_plural = _("BioMark lab report Normal biomarkers")

    def __str__(self):
        return f"{self.lab_report.patient_name} : {self.lab_report.external_id} - {self.lab_report.user_id}"


class GroupData_AbnormalBiomarker(BaseModel):
    biomarker_abnormal = models.ForeignKey(
        'AbnormalBiomarker', related_name='group_data', on_delete=models.CASCADE)
    group_id = models.IntegerField()
    header_name = models.CharField(max_length=255)
    biomarker_id = models.IntegerField()
    name = models.CharField(max_length=255)
    observation_value = models.CharField(max_length=255)
    unit = models.CharField(max_length=50, null=True, blank=True)
    reference_range = models.CharField(max_length=255)
    code = models.CharField(max_length=255)
    type_name = models.CharField(max_length=50)
    patient_lab_panel_id = models.IntegerField(null=True, blank=True)
    full_name = models.CharField(max_length=255)
    boundaries = models.JSONField(null=True, blank=True)

    class Meta:
        verbose_name = _("Group Data Abnormal Biomarker")
        verbose_name_plural = _("Group Data Abnormal Biomarkers")

    def __str__(self):
        return f"GroupData: {self.name} - {self.group_id}"


class GroupData_NormalBiomarker(BaseModel):
    biomarker_normal = models.ForeignKey(
        'NormalBiomarker', related_name='group_data', on_delete=models.CASCADE)
    group_id = models.IntegerField()
    header_name = models.CharField(max_length=255)
    biomarker_id = models.IntegerField()
    name = models.CharField(max_length=255)
    observation_value = models.CharField(max_length=255)
    unit = models.CharField(max_length=50, null=True, blank=True)
    reference_range = models.CharField(max_length=255, null=True, blank=True)
    code = models.CharField(max_length=255)
    type_name = models.CharField(max_length=50)
    patient_lab_panel_id = models.IntegerField(null=True, blank=True)
    full_name = models.CharField(max_length=255)
    boundaries = models.JSONField(null=True, blank=True)

    class Meta:
        verbose_name = _("Group Data Normal Biomarker")
        verbose_name_plural = _("Group Data Normal Biomarkers")

    def __str__(self):
        return f"GroupData: {self.name} - {self.group_id}"


class ResponseStatus(BaseModel):
    error = models.BooleanField(default=False)
    message = models.CharField(max_length=255, blank=True, null=True)
    info = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Error: {self.error}, Message: {self.message}"
