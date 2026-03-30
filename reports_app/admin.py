from django.contrib import admin
from reports_app.models import (Report, BioMarkPatient, ReportSendLog, ReportRemarks, BioMarkLabReportDetails,
                                AbnormalBiomarker, NormalBiomarker, OtherBiomarker, GroupData_AbnormalBiomarker,
                                GroupData_NormalBiomarker, )

admin.site.register(ReportSendLog)
admin.site.register(ReportRemarks)


class BioMarkLabReportInline(admin.TabularInline):
    model = BioMarkLabReportDetails
    extra = 1


@admin.register(BioMarkPatient)
class BioMarkPatientAdmin(admin.ModelAdmin):
    list_display = ('patient_id', 'full_name', 'ic_number',
                    'gender', 'date_of_birth', 'created_at')
    search_fields = ('full_name', 'ic_number')
    list_filter = ('gender', 'created_at')
    ordering = ("-created_at",)
    inlines = [BioMarkLabReportInline]


class ReportAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "user",
                    "report_status", "generated_date", "reviewed_date", "is_deleted")
    list_filter = ("report_status", "generated_date", "reviewed_date", "is_deleted")
    search_fields = ("first_name", "last_name", "user__email", "comments")
    ordering = ("-generated_date",)


admin.site.register(Report, ReportAdmin)


@admin.register(BioMarkLabReportDetails)
class BioMarkLabReportDetailsAdmin(admin.ModelAdmin):
    list_display = (
        "external_id",
        "patient_name",
        "user_id",
        "lab_ref_id",
        "date_of_test",
        "is_deleted",
        "report_valid",
    )
    search_fields = ("lab_ref_id", "patient_name",
                     "external_id", "provider_unique_code")
    list_filter = ("is_deleted",)
    ordering = ("-date_of_test",)


@admin.register(AbnormalBiomarker)
class AbnormalBiomarkerAdmin(admin.ModelAdmin):
    list_display = (
        "lab_report",
        "group_name",
        "panel_name",
        "priority",
        "code",
        "tiebreaker",
    )
    search_fields = ("group_name", "code", "lab_report__patient_name")
    list_filter = ("priority",)


@admin.register(OtherBiomarker)
class OtherBiomarkerAdmin(admin.ModelAdmin):
    list_display = (
        "lab_report",
        "name",
        "code",
        "patient_lab_panel_id",
        "reference_range",
    )
    search_fields = ("name", "code", "lab_report__patient_name")


@admin.register(NormalBiomarker)
class NormalBiomarkerAdmin(admin.ModelAdmin):
    list_display = (
        "lab_report",
        "group_name",
        "panel_name",
        "priority",
        "code",
        "tiebreaker",
    )
    search_fields = ("group_name", "code", "lab_report__patient_name")
    list_filter = ("priority",)


@admin.register(GroupData_AbnormalBiomarker)
class GroupDataAbnormalBiomarkerAdmin(admin.ModelAdmin):
    list_display = (
        "biomarker_abnormal",
        "group_id",
        "name",
        "observation_value",
        "unit",
        "reference_range",
        "code",
        "type_name",
    )
    search_fields = (
        "name", "code", "biomarker_abnormal__lab_report__patient_name")
    list_filter = ("type_name",)


@admin.register(GroupData_NormalBiomarker)
class GroupDataNormalBiomarkerAdmin(admin.ModelAdmin):
    list_display = (
        "biomarker_normal",
        "group_id",
        "name",
        "observation_value",
        "unit",
        "reference_range",
        "code",
        "type_name",
    )
    search_fields = (
        "name", "code", "biomarker_normal__lab_report__patient_name")
    list_filter = ("type_name",)
