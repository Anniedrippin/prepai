#!/usr/bin/env python
"""Django management script for GetYourHike."""
import os
import sys

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "app.core.django_settings")

    # Bootstrap settings for standalone Django
    import django
    from django.conf import settings as django_settings

    if not django_settings.configured:
        from app.core.database import setup_django
        setup_django()

    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)