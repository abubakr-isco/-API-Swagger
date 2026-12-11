import os
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase


class DocumentationFlowTests(APITestCase):
    def test_swagger_schema_and_jwt_protected_request(self):
        schema = self.client.get(reverse("schema"), HTTP_ACCEPT="application/json")
        self.assertEqual(schema.status_code, status.HTTP_200_OK)
        self.assertEqual(schema.data["info"]["title"], "Библиотека API")
        self.assertIn("/api/books/", schema.data["paths"])
        self.assertIn("/api/authors/", schema.data["paths"])
        self.assertEqual(self.client.get(reverse("swagger-ui")).status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get(reverse("redoc")).status_code, status.HTTP_200_OK)

        registration = self.client.post(
            reverse("register"),
            {"username": "reader", "password": "StrongPassword123!"},
        )
        self.assertEqual(registration.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", registration.data)

        anonymous = self.client.post("/api/authors/", {"name": "Абдулла Кадыри"})
        self.assertEqual(anonymous.status_code, status.HTTP_401_UNAUTHORIZED)

        token = self.client.post(
            reverse("token_obtain_pair"),
            {"username": "reader", "password": "StrongPassword123!"},
        )
        self.assertEqual(token.status_code, status.HTTP_200_OK)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token.data['access']}")

        author = self.client.post(
            "/api/authors/",
            {"name": "Абдулла Кадыри", "biography": "Узбекский писатель."},
        )
        self.assertEqual(author.status_code, status.HTTP_201_CREATED)
        book = self.client.post(
            "/api/books/",
            {"title": "Минувшие дни", "author": author.data["id"], "published_year": 1925},
        )
        self.assertEqual(book.status_code, status.HTTP_201_CREATED)
        self.assertEqual(book.data["title"], "Минувшие дни")


class HealthAndCorsTests(APITestCase):
    def test_health_endpoint(self):
        response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"status": "ok", "database": "ok"})

    @override_settings(CORS_ALLOWED_ORIGINS=["http://localhost:3000"])
    def test_cors_allows_configured_origin_only(self):
        allowed = self.client.get(
            reverse("health"),
            HTTP_ORIGIN="http://localhost:3000",
        )
        self.assertEqual(allowed["Access-Control-Allow-Origin"], "http://localhost:3000")

        denied = self.client.get(
            reverse("health"),
            HTTP_ORIGIN="https://evil.example",
        )
        self.assertNotIn("Access-Control-Allow-Origin", denied)


class EnsureSuperuserCommandTests(APITestCase):
    @patch.dict(
        os.environ,
        {
            "DJANGO_SUPERUSER_USERNAME": "admin",
            "DJANGO_SUPERUSER_EMAIL": "admin@example.com",
            "DJANGO_SUPERUSER_PASSWORD": "StrongPassword123!",
        },
        clear=False,
    )
    def test_command_creates_superuser_idempotently(self):
        call_command("ensure_superuser", verbosity=0)
        call_command("ensure_superuser", verbosity=0)

        user = get_user_model().objects.get(username="admin")
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertEqual(user.email, "admin@example.com")
        self.assertTrue(user.check_password("StrongPassword123!"))
