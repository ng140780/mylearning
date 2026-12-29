from unittest.mock import patch

from django.db import OperationalError
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from config.settings import has_wildcard_hostname


class SecurityHostnameTests(SimpleTestCase):
    def test_wildcard_hosts_and_origins_are_rejected(self):
        for value in (".example.com", "*.example.com", "https://*.example.com"):
            with self.subTest(value=value):
                self.assertTrue(has_wildcard_hostname(value))

        for value in ("example.com", "https://app.example.com"):
            with self.subTest(value=value):
                self.assertFalse(has_wildcard_hostname(value))


class HealthEndpointTests(TestCase):
    def test_health_endpoint_returns_success_response(self):
        response = self.client.get(reverse('health'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                'status': 'ok',
                'service': 'mylearning-backend',
            },
        )

    def test_readiness_endpoint_checks_database_connection(self):
        response = self.client.get(reverse("health-ready"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["database"], "ok")

    @patch("health.views.connection.cursor", side_effect=OperationalError("offline"))
    def test_readiness_endpoint_reports_database_unavailable(self, _cursor):
        response = self.client.get(reverse("health-ready"))

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["database"], "unavailable")
