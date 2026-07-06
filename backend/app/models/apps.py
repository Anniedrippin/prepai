from django.apps import AppConfig


class ModelsConfig(AppConfig):
    name = "app.models"
    label = "django_models"

    def ready(self):
        import app.models.django_models  # noqa