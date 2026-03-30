import logging
from twilio.rest import Client
from django.conf import settings
from twilio.base.exceptions import TwilioRestException
from core.models import SmsCred
import re
import json

logger = logging.getLogger(__name__)

def clean_number(number):
    # Remove hidden Unicode characters and strip whitespace
    return re.sub(r'[\u202A\u202C\u200E]', '', number).strip()


def get_sms_credentials():
    sms_config = SmsCred.objects.first()

    return {
        "TWILIO_ACCOUNT_SID": sms_config.twilio_account_sid if sms_config else settings.TWILIO_ACCOUNT_SID,
        "TWILIO_AUTH_TOKEN": sms_config.twilio_auth_token if sms_config else settings.TWILIO_AUTH_TOKEN,
        "TWILIO_PHONE_NUMBER": sms_config.twilio_phone_number if sms_config else settings.TWILIO_PHONE_NUMBER
    }


def send_otp_via_sms(to, body, receive_otp_on_whatsapp,otp_code):
    credentials = get_sms_credentials()
    client = Client(credentials["TWILIO_ACCOUNT_SID"],
                    credentials["TWILIO_AUTH_TOKEN"])
    from_number = credentials["TWILIO_PHONE_NUMBER"]

    results = {}

    try:
        message = client.messages.create(
            body=body,
            from_=from_number,
            to=to
        )
        logger.info(f"SMS sent to {to}. SID: {message.sid}")
        results["sms"] = {"success": True, "sid": message.sid}
    except TwilioRestException as e:
        logger.error(f"Failed to send SMS to {to}: {str(e)}")
        results["sms"] = {"success": False, "error": str(e)}

    if receive_otp_on_whatsapp:
        try:
            clean_from = clean_number(from_number)
            clean_to = clean_number(to)

            whatsapp_message = client.messages.create(
                from_='whatsapp:' + clean_from,
                to='whatsapp:' + clean_to,
                content_sid='HXc0166a8199d7fe9fdf8d39c3011f363f',
                content_variables=json.dumps({"1": otp_code})
            )

            logger.info(f"WhatsApp message sent to {clean_to}. SID: {whatsapp_message.sid}")
            results["whatsapp"] = {"success": True, "sid": whatsapp_message.sid}
        except TwilioRestException as e:
            logger.error(f"Failed to send WhatsApp message to {to}: {str(e)}")
            results["whatsapp"] = {"success": False, "error": str(e)}

    return results

def send_report_url_via_sms(to, report_url, patient_name=None,report_id=None):
    """
    Send a patient's lab report URL via SMS using Twilio.
    """

    credentials = get_sms_credentials()
    client = Client(credentials["TWILIO_ACCOUNT_SID"],
                    credentials["TWILIO_AUTH_TOKEN"])
    from_number = credentials["TWILIO_PHONE_NUMBER"]

    results = {}

    # Construct SMS body
    if patient_name:
        body = f"Hello {patient_name}, your lab report :{report_id} is ready. View it here: {report_url}"
    else:
        body = f"Your lab report is available. View it here: {report_url}"
    try:
        message = client.messages.create(
            body=body,
            from_=from_number,
            to=to
        )
        logger.info(f"Report URL SMS sent to {to}. SID: {message.sid}")
        results["sms"] = {"success": True, "sid": message.sid}
    except TwilioRestException as e:
        logger.error(f"Failed to send report URL SMS to {to}: {str(e)}")
        results["sms"] = {"success": False, "error": str(e)}

    return results
