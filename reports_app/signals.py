from django.db.models.signals import post_save
from django.dispatch import receiver
from reports_app.models import ReportRemarks
from utils.notifications import notify_doctor_note_added


@receiver(post_save, sender=ReportRemarks)
def trigger_doctor_note_notification(sender, instance, created, **kwargs):
    if not instance.comments:
        return  

    # Only trigger on update, not creation
    if created:
        return

    report = instance.report
    if not report or not report.user:
        return

    if report.report_status == "sent":
        notify_doctor_note_added(report.user, report.id)
