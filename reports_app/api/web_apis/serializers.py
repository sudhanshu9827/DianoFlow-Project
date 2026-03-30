from rest_framework import serializers
from reports_app.models import (Report, BioMarkPatient, BioMarkLabReportDetails, GroupData_AbnormalBiomarker,
                                GroupData_NormalBiomarker, AbnormalBiomarker, NormalBiomarker,
                                OtherBiomarker)

from core.models import TestCatalog


class TestCatalogSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestCatalog
        felds = ('scale_type')

class BioMarkLabReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = BioMarkLabReportDetails
        fields = ('patient_name', 'external_id', 'lab_ref_id', 'lab_number', 'date_of_test', 'date_of_result', 'has_pdf',
                  'lab_state', 'doctor_note', 'report_valid')


class ReportWebSerializer(serializers.ModelSerializer):
    lab_report = BioMarkLabReportSerializer()

    class Meta:
        model = Report
        fields = ['id', 'first_name', 'last_name', 'report_status',
                  'comments', 'generated_date', 'reviewed_date', 'lab_report', 'pdf']


# ==========================================================================================

class GroupDataAbnormalWebSerializer(serializers.ModelSerializer):
    biomarker_scale = serializers.SerializerMethodField()
    class Meta:
        model = GroupData_AbnormalBiomarker
        fields = ['id','biomarker_abnormal', 'name',
                  'unit', 'code', 'type_name', 'full_name', 'observation_value', 'reference_range', 'boundaries', 'biomarker_scale']
        
    def get_biomarker_scale(self, obj):
        biomarke_code = obj.code
        if biomarke_code:
            try:
                test_catalog = TestCatalog.objects.filter(code=biomarke_code).first()
                return test_catalog.scale_type
            except TestCatalog.DoesNotExist:
                return None



class GroupDataNormalWebSerializer(serializers.ModelSerializer):
    biomarker_scale = serializers.SerializerMethodField()
    class Meta:
        model = GroupData_NormalBiomarker
        fields = ['id','biomarker_normal', 'name',
                  'unit', 'code', 'type_name', 'full_name', 'observation_value', 'reference_range', 'boundaries', 'biomarker_scale']
        
    def get_biomarker_scale(self, obj):
        biomarke_code = obj.code
        if biomarke_code:
            try:
                test_catalog = TestCatalog.objects.filter(code=biomarke_code).first()
                return test_catalog.scale_type
            except TestCatalog.DoesNotExist:
                return None


class AbnormalBiomarkerWebSerializer(serializers.ModelSerializer):
    group_data = GroupDataAbnormalWebSerializer(many=True)

    class Meta:
        model = AbnormalBiomarker
        fields = ('lab_report', 'group_name', 'group_data')


class NormalBiomarkerWebSerializer(serializers.ModelSerializer):
    group_data = GroupDataNormalWebSerializer(many=True)

    class Meta:
        model = NormalBiomarker
        fields = ('lab_report', 'group_name', 'group_data')


class OtherBiomarkerWebSerializer(serializers.ModelSerializer):
    class Meta:
        model = OtherBiomarker
        fields = ('lab_report', 'name', 'code',
                  'patient_lab_panel_id', 'reference_range')


class PatientInfoWebSerializer(serializers.ModelSerializer):
    class Meta:
        model = BioMarkPatient
        fields = ('id', 'patient_id', 'first_name',
                  'last_name', 'ic_number', 'full_name', 'gender', 'date_of_birth')


class LabReportWebSerializer(serializers.ModelSerializer):
    patient = PatientInfoWebSerializer()
    abnormal_biomarkers = AbnormalBiomarkerWebSerializer(many=True)
    normal_biomarkers = NormalBiomarkerWebSerializer(many=True)
    other_biomarkers = OtherBiomarkerWebSerializer(many=True)

    class Meta:
        model = BioMarkLabReportDetails
        fields = ('id', 'patient', 'lab_number', 'lab_report_type', 'patient_lab_report_id',
                  'report_valid', 'external_id', 'lab_ref_id', 'date_of_test', 'date_of_result', 'abnormal_biomarkers',
                  'normal_biomarkers', 'other_biomarkers', )


class ReportDetailsWebSerializer(serializers.ModelSerializer):
    lab_report = LabReportWebSerializer()

    class Meta:
        model = Report
        fields = ('id', 'pdf', 'user', 'lab_report')


class ReportPDFSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = ['id', 'pdf']
