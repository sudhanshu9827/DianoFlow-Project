import requests
from django.utils.timezone import now, timedelta
from django.http import JsonResponse
from core.models import ScrapperLogs, BioMarkCred, BioMarkToken, TestCatalogCategory, TestCatalog,TestThreshold
from reports_app.models import (BioMarkPatient, BioMarkLabReportDetails, AbnormalBiomarker,
                                OtherBiomarker, NormalBiomarker, GroupData_AbnormalBiomarker,
                                GroupData_NormalBiomarker, Report)
from django.db import transaction
from users.models import User


def get_api_headers():
    latest_token = BioMarkToken.objects.order_by('-created_at').first()

    if latest_token and latest_token.expires_at > now():
        return {
            "x-biomark-token": latest_token.access_token,
            "x-biomark-group": "quest-doctor"
        }

    return refresh_api_token()


def refresh_api_token():
    url = "https://api.biomarking.com/api/v2/doctors/login"
    biomark_cred = BioMarkCred.objects.first()

    payload = {
        "session": {
            "username": biomark_cred.username,
            "password": biomark_cred.password,
            "use_whatsapp": biomark_cred.use_whatsapp,
            "trusted_browser_token": biomark_cred.trusted_browser_token
        }
    }

    headers = {"Content-Type": "application/json",
               "x-biomark-group": "quest-doctor"}

    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()

        if data.get("error"):
            raise ValueError(
                f"API Error: {data.get('message', 'Unknown error')}")

        if data["data"].get("required_otp"):
            raise ValueError("Otp send to your number")

        access_token = data["data"].get("access_token")
        refresh_token = data["data"].get("refresh_token")

        expires_in = data["data"].get("expires_in", 86400)

        if not access_token or not refresh_token:
            raise ValueError("Invalid response from API: Missing tokens")

        expires_at = now() + timedelta(seconds=expires_in)

        token_instance = BioMarkToken.objects.order_by('-created_at').first()

        if token_instance:
            BioMarkToken.objects.update_or_create(
                id=token_instance.id,
                defaults={
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                    "expires_at": expires_at,
                }
            )
        else:
            BioMarkToken.objects.create(
                access_token=access_token,
                refresh_token=refresh_token,
                expires_at=expires_at,
            )

        return {
            "x-biomark-token": access_token,
            "x-biomark-group": "quest-doctor"
        }

    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to connect to the API: {str(e)}")
    except Exception as e:
        raise Exception(f"Something went wrong: {str(e)}")


def create_biomark_log(is_success, failed_reason, logs, new_reports_count=0):
    return ScrapperLogs.objects.create(is_success=is_success, failed_reason=failed_reason, logs=logs, number_of_reports=new_reports_count)


def generate_report(patient_id, labreport_id):
    url = f"https://api.biomarking.com/v2/doctor/patient/{patient_id}/result/{labreport_id}/report/generate_pdf"
    headers = get_api_headers()

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        return data.get("data", {}).get("pdf_data")
    except requests.RequestException:
        return None


def generate_detail_report(patient_id, labreport_id):
    url = f"https://api.biomarking.com/v2/doctor/patient/{patient_id}/result/{labreport_id}"
    headers = get_api_headers()

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        return data.get("data", {})
    except requests.RequestException:
        return None


def get_or_create_test_catalog_category(code, name=None):
    """
    Fetches the TestCatalogCategory instance by code. If it doesn't exist, creates a new one.
    """
    category, created = TestCatalogCategory.objects.get_or_create(
        code=code,
        defaults={"name": name or "Default Name"}
    )
    return category


def check_or_create_test_catalog(category, full_name, code, unit, scale_type, boundaries):
    """
                Fetches the TestCatalog instance by code. If it doesn't exist, creates a new one.
                """
    test_catalog, created = TestCatalog.objects.get_or_create(
        code=code,
        defaults={
            "category": category,
            "name": full_name,
            "unit": unit,
            "sample_size": "",
            "comments": "",
            "scale_type": scale_type
        }
    )

    if boundaries:
        assign_threshold_to_test_catalog(test_catalog, scale_type, boundaries)


def assign_threshold_to_test_catalog(test_catalog, scale_category, boundaries):
    for key, value in boundaries.items():
        lower = value[0]
        upper = value[1]

        if key =="low":
            scale_category = "Low"
        elif key == "normal":
            scale_category = "Typical"
        elif key == "high":
            scale_category = "High"
        else:
            continue

        TestThreshold.objects.create(
            test_catalog=test_catalog,
            scale_category=scale_category,
            lower=lower,
            upper=upper
        )


def report_assign_to_user(patient, lab_report):
    try:
        user_instance = User.objects.get(ic_number=patient.ic_number)
    except User.DoesNotExist:
        user_instance = None

    report, _ = Report.objects.update_or_create(
        lab_report=lab_report,
        defaults={
            "user": user_instance,
            "first_name": patient.first_name,
            "last_name": patient.last_name,
        }
    )

    return report


def process_report_data(patient_data, report_data, lab_report):
    abnormal_biomarkers = report_data.get("abnormal_biomarkers", [])

    # Now iterate over the list and process each biomarker
    for abnormal in abnormal_biomarkers:
        # Now, abnormal is a dictionary representing one biomarker

        # Get the group_category and group_name from the dictionary
        # and use them to fetch or create the TestCatalogCategory instance
        group_category = abnormal.get("code", None)
        group_name = abnormal.get("group_name", None)
        test_category = get_or_create_test_catalog_category(
            group_category, group_name)

        abnormal_biomarker, _ = AbnormalBiomarker.objects.update_or_create(
            lab_report=lab_report,
            code=abnormal.get("code"),
            defaults={
                "group_name": abnormal.get("group_name"),
                "group_report": abnormal.get("group_report"),
                "group_comments": abnormal.get("group_comments"),
                "panel_name": abnormal.get("panel_name"),
                "priority": abnormal.get("priority"),
                "code": abnormal.get("code"),
                "tiebreaker": abnormal.get("tiebreaker"),
            }
        )

        # Iterate over group data inside each biomarker
        for group in abnormal.get("group_data", []):

            if group.get("boundaries"):
                scale_type = "LOW_TYPICAL_HIGH"
            else:
                if group.get("observation_value") in ["Negative" , "Positive"]:
                    scale_type = "NEGATIVE_POSITIVE"
                elif group.get("observation_value") in ['A' , 'B', 'AB', 'O']:
                    scale_type = "BLOOD_TYPE"
                else:
                    scale_type = "LOW_TYPICAL_HIGH"

            check_test_catalog = check_or_create_test_catalog(
                test_category,
                group.get("full_name"),
                group.get("code"),
                group.get("unit"),
                scale_type=scale_type,
                boundaries=group.get("boundaries", {})
            )

            GroupData_AbnormalBiomarker.objects.update_or_create(
                biomarker_abnormal=abnormal_biomarker,
                group_id=group.get("group_id"),
                code=group.get("code"),
                defaults={
                    "header_name": group.get("header_name"),
                    "biomarker_id": group.get("biomarker_id"),
                    "name": group.get("name"),
                    "observation_value": group.get("observation_value"),
                    "unit": group.get("unit"),
                    "reference_range": group.get("reference_range"),
                    "code": group.get("code"),
                    "type_name": group.get("type_name"),
                    "patient_lab_panel_id": group.get("patient_lab_panel_id"),
                    "full_name": group.get("full_name"),
                    "boundaries": group.get("boundaries", {}),
                }
            )

    # normal = report_data.get("normal_biomarkers", [])[0] if report_data.get("normal_biomarkers") else None
    normal_biomarkers = report_data.get("normal_biomarkers", [])

    for normal in normal_biomarkers:

        group_category = normal.get("code", None)
        group_name = normal.get("group_name", None)
        test_category = get_or_create_test_catalog_category(
            group_category, group_name)

        normal_biomarker, temp = NormalBiomarker.objects.update_or_create(
            lab_report=lab_report,
            code=normal.get("code"),
            defaults={
                "group_name": normal.get("group_name"),
                "group_report": normal.get("group_report"),
                "group_comments": normal.get("group_comments"),
                "panel_name": normal.get("panel_name"),
                "priority": normal.get("priority"),
                "code": normal.get("code"),
                "tiebreaker": normal.get("tiebreaker"),
            }
        )

        # Loop through the group_data list inside this biomarker
        for group in normal.get("group_data", []):

            if group.get("boundaries"):
                scale_type = "LOW_TYPICAL_HIGH"
            else:
                if group.get("observation_value") in ["Negative" , "Positive"]:
                    scale_type = "NEGATIVE_POSITIVE"
                elif group.get("observation_value") in ['A' , 'B', 'AB', 'O']:
                    scale_type = "BLOOD_TYPE"
                else:
                    scale_type = "LOW_TYPICAL_HIGH"

            check_test_catalog = check_or_create_test_catalog(
                test_category,
                group.get("full_name"),
                group.get("code"),
                group.get("unit"),
                scale_type=scale_type,
                boundaries=group.get("boundaries", {})
            )

            GroupData_NormalBiomarker.objects.update_or_create(
                biomarker_normal=normal_biomarker,
                group_id=group.get("group_id"),
                code=group.get("code"),
                defaults={
                    "header_name": group.get("header_name"),
                    "biomarker_id": group.get("biomarker_id"),
                    "name": group.get("name"),
                    "observation_value": group.get("observation_value"),
                    "unit": group.get("unit"),
                    "reference_range": group.get("reference_range"),
                    "code": group.get("code"),
                    "type_name": group.get("type_name"),
                    "patient_lab_panel_id": group.get("patient_lab_panel_id"),
                    "full_name": group.get("full_name"),
                    "boundaries": group.get("boundaries", {}),
                }
            )

    for other in report_data.get("other_biomarkers", []):
        OtherBiomarker.objects.update_or_create(
            lab_report=lab_report,
            code=other.get("code"),
            patient_lab_panel_id=other.get("patient_lab_panel_id"),
            defaults={
                "name": other.get("name")
            }
        )


def fetch_and_store_patients():
    url = "https://api.biomarking.com/api/v2/doctor/patients/results"
    headers = get_api_headers()
    payload = {"page": 1, "sort_by": "", "headers": {}}

    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as e:
        create_biomark_log(False, str(e), str(e))
        return JsonResponse({"error": f"Failed to fetch data: {str(e)}"}, status=500)

    new_report_count = 0

    try:
        with transaction.atomic():
            for patient_data in data.get("patients", []):
                lab_data = patient_data.get("lab", {})
                if not lab_data or not lab_data.get("has_pdf"):
                    continue

                patient = BioMarkPatient.objects.filter(
                    patient_id=patient_data["id"]).first()

                # Create new patient if not exists
                if not patient:
                    patient = BioMarkPatient.objects.create(
                        patient_id=patient_data["id"],
                        first_name=patient_data.get("first_name"),
                        last_name=patient_data.get("last_name"),
                        ic_number=patient_data.get("ic_number"),
                        full_name=patient_data.get("full_name"),
                        gender=patient_data.get("gender"),
                        date_of_birth=patient_data.get("date_of_birth"),
                        biomark_response=patient_data
                    )

                report_data = generate_detail_report(
                    patient_data["id"], lab_data["id"])
                report_id = report_data.get("id")

                # Check if lab report already exists
                if BioMarkLabReportDetails.objects.filter(external_id=report_id).exists():
                    continue

                new_report_count +=1

                # Create new lab report
                lab_report = BioMarkLabReportDetails.objects.create(
                    external_id=report_id,
                    patient=patient,
                    **{field: report_data.get(field) for field in [
                        "user_id", "lab_ref_id", "created_at", "updated_at", "date_of_test", "date_of_result",
                        "email", "status", "name", "auto_release", "migrated", "provider_id", "has_pdf",
                        "mode", "s3_artifact", "data_source_id", "order_placer", "verified",
                        "orm_identification_number", "patient_name", "provider_unique_code", "pdf_file_name",
                        "doctor_note", "ext_ref", "lab_state", "doctor_code", "is_covid", "user_dependent_id",
                        "result_read", "specimen_received_time", "validated_by", "sent_to_patient",
                        "has_secondary_pdf", "lab_number", "pdf_url", "secondary_pdf_url",
                        "lab_report_type", "patient_lab_report_id", "report_valid", "pdf_data"
                    ]},
                    BioMarkRawData=report_data
                )

                process_report_data(patient_data, report_data, lab_report)
                report_assign_to_user(patient, lab_report)

    except Exception as e:
        create_biomark_log(False, str(e), str(e))
        return JsonResponse({"error": str(e)}, status=500)

    create_biomark_log(
        True, "", "Function executed successfully. Data fetched and stored",new_report_count)
    return JsonResponse({"message": "Data successfully stored."})
