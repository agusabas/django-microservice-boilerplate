from django.apps import AppConfig


class ExampleConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.example"
    verbose_name = "Example"

    def ready(self):
        import apps.example.signals  # noqa: F401
