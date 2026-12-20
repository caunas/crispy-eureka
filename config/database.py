import os
from collections.abc import Mapping
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured


def get_database_config(environ: Mapping[str, str] | None = None) -> dict:
    """Context
    Select the database backend from the available environment configuration.

    Input
    environ is an optional mapping of environment variable names to string values.

    Output
    A Django DATABASES configuration dictionary is returned.
    """
    environment = os.environ if environ is None else environ
    postgres_host = environment.get("POSTGRES_HOST", "").strip()

    if not postgres_host:
        return {
            "default": {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": Path(__file__).resolve().parent.parent / "db.sqlite3",
            }
        }

    required_settings = ("POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD")
    missing_settings = [
        setting
        for setting in required_settings
        if not environment.get(setting, "").strip()
    ]
    if missing_settings:
        raise ImproperlyConfigured(
            "PostgreSQL is selected by POSTGRES_HOST, but these settings are missing or empty: "
            + ", ".join(missing_settings)
        )

    return {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": environment["POSTGRES_DB"],
            "USER": environment["POSTGRES_USER"],
            "PASSWORD": environment["POSTGRES_PASSWORD"],
            "HOST": postgres_host,
            "PORT": environment.get("POSTGRES_PORT", "5432"),
            "CONN_MAX_AGE": 60,
        }
    }
