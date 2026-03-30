from django.apps import AppConfig


class ReportsAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'reports_app'

    def ready(self):
        import reports_app.signals
