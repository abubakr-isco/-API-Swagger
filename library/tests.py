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
