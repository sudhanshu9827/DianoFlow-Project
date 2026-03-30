from users.models import UserNotification
import logging
logger = logging.getLogger(__name__)


def create_user_notification(user, message, notification_type, report_id=None):
    try:
        return UserNotification.objects.create(
            user=user,
            message=message,
            notification_type=notification_type,
            report_id=report_id
        )
    except Exception as e:
        logger.error(f"Failed to create user notification: {e}", exc_info=True)
        return None


def notify_screening_report_ready(user, report_id):
    """
    Triggers notification when a new screening report is ready.
    """
    message = "🧪 Your latest screening report is ready"
    try:
        return create_user_notification(
            user=user,
            message=message,
            notification_type=UserNotification.SCREENING_REPORT,
            report_id=report_id
        )
    except Exception as e:
        logger.error(
            f"Error notifying screening report ready: {e}", exc_info=True)
        return None


def notify_doctor_note_added(user, report_id):
    """
    Triggers notification when a doctor note is added to a report.
    """
    message = "📄 Doctor’s note added to your report"
    try:
        return create_user_notification(
            user=user,
            message=message,
            notification_type=UserNotification.DOCTOR_NOTE,
            report_id=report_id
        )
    except Exception as e:
        logger.error(f"Error notifying doctor note added: {e}", exc_info=True)
        return None
