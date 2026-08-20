from django.apps import AppConfig


class V1Config(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'v1'

    def ready(self):
        super().ready()
        from v1.tasks.dynamic_scheduler import start_scheduler

        if not hasattr(start_scheduler, '_called'):
            start_scheduler._called = True
            start_scheduler()
