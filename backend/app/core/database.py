import django
from django.conf import settings as django_settings
from app.core.config import settings


def setup_django():
    if django_settings.configured:
        return

    django_settings.configure(
        INSTALLED_APPS=[
            "django.contrib.contenttypes",
            "django.contrib.auth",
            "app.models.apps.ModelsConfig",  # ← full config class path
        ],
        DATABASES={
            "default": {
                "ENGINE": "django.db.backends.postgresql",
                "NAME": settings.DB_NAME,
                "USER": settings.DB_USER,
                "PASSWORD": settings.DB_PASSWORD,
                "HOST": settings.DB_HOST,
                "PORT": settings.DB_PORT,
            }
        },
        DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
        USE_TZ=True,
    )
    django.setup()