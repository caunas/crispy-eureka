from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

from config.database import get_database_config


class DatabaseConfigurationTests(SimpleTestCase):
    def test_uses_sqlite_when_postgres_host_is_not_configured(self):
        """Context
        This verifies the local database fallback.

        Input
        The configuration has no PostgreSQL host.

        Output
        The SQLite database configuration is returned.
        """
        database = get_database_config({})

        self.assertEqual(
            database["default"]["ENGINE"], "django.db.backends.sqlite3"
        )

    def test_uses_postgresql_when_host_and_credentials_are_configured(self):
        """Context
        This verifies PostgreSQL selection from environment settings.

        Input
        The configuration includes a PostgreSQL host and required credentials.

        Output
        The PostgreSQL database configuration is returned.
        """
        database = get_database_config(
            {
                "POSTGRES_HOST": "db",
                "POSTGRES_DB": "app",
                "POSTGRES_USER": "app-user",
                "POSTGRES_PASSWORD": "secret",
            }
        )

        self.assertEqual(
            database["default"]["ENGINE"], "django.db.backends.postgresql"
        )
        self.assertEqual(database["default"]["HOST"], "db")
        self.assertEqual(database["default"]["PORT"], "5432")

    def test_requires_database_name_when_postgres_host_is_configured(self):
        """Context
        This verifies incomplete PostgreSQL configuration is rejected.

        Input
        The PostgreSQL host and credentials are supplied without a database name.

        Output
        An ImproperlyConfigured exception identifies the missing setting.
        """
        with self.assertRaisesMessage(ImproperlyConfigured, "POSTGRES_DB"):
            get_database_config(
                {
                    "POSTGRES_HOST": "db",
                    "POSTGRES_USER": "app-user",
                    "POSTGRES_PASSWORD": "secret",
                }
            )

    def test_requires_user_and_password_when_postgres_host_is_configured(self):
        """Context
        This verifies PostgreSQL credentials are required when selected.

        Input
        The PostgreSQL host and database are supplied without credentials.

        Output
        An ImproperlyConfigured exception identifies missing credentials.
        """
        with self.assertRaisesMessage(
            ImproperlyConfigured, "POSTGRES_USER, POSTGRES_PASSWORD"
        ):
            get_database_config({"POSTGRES_HOST": "db", "POSTGRES_DB": "app"})
