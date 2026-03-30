from django.template import Template, Context
from django.conf import settings
from core.models import SmtpCred
from django.core.mail import EmailMessage
from django.core.mail.backends.smtp import EmailBackend
from utils.sms_service import send_otp_via_sms
from django.template.loader import render_to_string
from django.templatetags.static import static
import logging
from core.models import Content
import os
logger = logging.getLogger(__name__)


def get_smtp_credentials():
    smtp_config = SmtpCred.objects.first()

    return {
        "host": smtp_config.host if smtp_config else settings.EMAIL_HOST,
        "port": smtp_config.port if smtp_config else settings.EMAIL_PORT,
        "username": smtp_config.username if smtp_config else settings.EMAIL_HOST_USER,
        "password": smtp_config.password if smtp_config else settings.EMAIL_HOST_PASSWORD,
        "from_email": smtp_config.from_email if smtp_config else settings.DEFAULT_FROM_EMAIL,
        "encryption": smtp_config.encryption_type if smtp_config else getattr(settings, "EMAIL_ENCRYPTION", None),
    }


def send_mail_default(subject_template, body_template, subject_context, body_context, to_emails):
    credentials = get_smtp_credentials()
    default_from_email = credentials.get("from_email")

    subject = render_to_string(
        subject_template, subject_context).replace("\n", "")
    body = render_to_string(body_template, body_context)

    encryption = credentials.get("encryption")
    use_tls = encryption == SmtpCred.TLS
    use_ssl = encryption == SmtpCred.SSL

    try:
        mail_obj = EmailBackend(
            host=credentials.get("host"),
            port=credentials.get("port"),
            password=credentials.get("password"),
            username=credentials.get("username"),
            use_tls=use_tls,
            use_ssl=use_ssl,
            timeout=60,
        )
        email = EmailMessage(subject, body, default_from_email, to_emails)
        email.content_subtype = "html"
        mail_obj.send_messages([email])
        mail_obj.close()
    except Exception as e:
        logger.error(f"Error sending email: {e}")
        raise


def send_otp_via_email(email, otp):
    subject_template = "emails/otp_email_subject.txt"
    body_template = "emails/otp_email_body.html"
    subject_context = {"otp": otp}
    body_context = {"email": email, "otp": otp}

    send_mail_default(subject_template, body_template,
                      subject_context, body_context, [email])


def send_otp(user, otp_code, method, receive_otp_on_whatsapp):
    if method == "email":
        send_otp_via_email(user.email, otp_code)

    elif method == "phone":
        body = f"Your PROTOCOL verification code is {otp_code}. Don't share this code with anyone; our employees will never ask for it."
        send_otp_via_sms(user.phone_number, body,receive_otp_on_whatsapp,otp_code)


def send_mail_with_attachment(subject_template, body_template, subject_context, body_context, to_emails, attachment, attachment_name):
    credentials = get_smtp_credentials()

    subject = render_to_string(subject_template, subject_context).strip()
    body = render_to_string(body_template, body_context)

    encryption = credentials.get("encryption")
    use_tls = encryption == SmtpCred.TLS
    use_ssl = encryption == SmtpCred.SSL

    try:
        email_backend = EmailBackend(
            host=credentials.get("host"),
            port=credentials.get("port"),
            username=credentials.get("username"),
            password=credentials.get("password"),
            use_tls=use_tls,
            use_ssl=use_ssl,
            timeout=60
        )
        email = EmailMessage(
            subject, body, credentials.get("from_email"), to_emails)
        email.content_subtype = "html"
        email.attach(attachment_name, attachment, 'application/pdf')
        email_backend.send_messages([email])
        email_backend.close()
    except Exception as e:
        logger.error(f"Email sending failed: {e}")
        raise


def send_report_via_email(to_email, user_name, report, is_guest, attachment_bytes):

    subject_template = "emails/send_report_subject.txt"
    body_template = "emails/send_report_body.html"
    domain = settings.BACKEND_URL
    logo_url = f"{domain}/static/images/logo.png"

    email_meta = Content.objects.first()
    if email_meta:
        raw_message_body = email_meta.email_content or ""
    else:
        raw_message_body = ""

    # ✅ Render message_body with user_name
    message_template = Template(raw_message_body)
    rendered_message_body = message_template.render(Context({
        "user_name": user_name
    }))

    # ✅ Check if remarks exist
    # Process suggestions with full image URLs
    suggestions = []
    for suggestion in report.remarks.suggestions.all():
        suggestion_dict = {
            "suggestion_name": suggestion.suggestion_name,
            "suggestion_description": suggestion.suggestion_description,
            "suggestion_type_display": suggestion.get_suggestion_type_display(),
            "suggestion_image_url": f"{domain}{suggestion.suggestion_image.url}" if suggestion.suggestion_image else None
        }
        suggestions.append(suggestion_dict)

    subject_context = {"user_name": user_name, }
    body_context = {
        "user_name": user_name,
        "email_meta": rendered_message_body,
        "report": report,
        "is_guest": is_guest,
        "logo_url": logo_url,
        "suggestions": suggestions
    }

    attachment_name = os.path.basename(report.pdf.name)
    send_mail_with_attachment(
        subject_template=subject_template,
        body_template=body_template,
        subject_context=subject_context,
        body_context=body_context,
        to_emails=[to_email],
        attachment=attachment_bytes,
        attachment_name=attachment_name
    )
