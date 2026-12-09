from drf_spectacular.utils import OpenApiExample, extend_schema, extend_schema_view
from rest_framework import generics, permissions, viewsets
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView as SimpleJWTTokenRefreshView

from .models import Author, Book
from .serializers import AuthorSerializer, BookSerializer, RegisterSerializer


@extend_schema(
    summary="Зарегистрировать пользователя",
    description="Создаёт учётную запись. Затем получите JWT через /api/auth/token/.",
    tags=["Авторизация"],
    examples=[OpenApiExample(
        "Регистрация",
        value={"username": "reader", "password": "StrongPassword123!"},
        request_only=True,
    )],
)
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []


@extend_schema(tags=["Авторизация"], summary="Получить access и refresh JWT")
class TokenObtainView(TokenObtainPairView):
    pass


@extend_schema(tags=["Авторизация"], summary="Обновить access JWT")
class TokenRefreshView(SimpleJWTTokenRefreshView):
    pass


@extend_schema_view(
    list=extend_schema(summary="Список авторов", tags=["Авторы"]),
    retrieve=extend_schema(summary="Получить автора", tags=["Авторы"]),
    create=extend_schema(
        summary="Добавить автора", tags=["Авторы"],
        description="Требуется access JWT в заголовке Authorization: Bearer <token>.",
        examples=[
            OpenApiExample("Новый автор", value={"name": "Абдулла Кадыри", "biography": "Узбекский писатель."}, request_only=True),
            OpenApiExample("Созданный автор", value={"id": 1, "name": "Абдулла Кадыри", "biography": "Узбекский писатель."}, response_only=True, status_codes=["201"]),
        ],
    ),
    update=extend_schema(summary="Заменить автора", tags=["Авторы"]),
    partial_update=extend_schema(summary="Изменить автора", tags=["Авторы"]),
    destroy=extend_schema(summary="Удалить автора", tags=["Авторы"]),
)
class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all().order_by("id")
    serializer_class = AuthorSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


@extend_schema_view(
    list=extend_schema(summary="Список книг", tags=["Книги"]),
    retrieve=extend_schema(summary="Получить книгу", tags=["Книги"]),
    create=extend_schema(
        summary="Добавить книгу", tags=["Книги"],
        description="Требуется access JWT в заголовке Authorization: Bearer <token>.",
        examples=[
            OpenApiExample("Новая книга", value={"title": "Минувшие дни", "author": 1, "published_year": 1925, "description": "Исторический роман."}, request_only=True),
            OpenApiExample("Созданная книга", value={"id": 1, "title": "Минувшие дни", "author": 1, "published_year": 1925, "description": "Исторический роман."}, response_only=True, status_codes=["201"]),
        ],
    ),
    update=extend_schema(summary="Заменить книгу", tags=["Книги"]),
    partial_update=extend_schema(summary="Изменить книгу", tags=["Книги"]),
    destroy=extend_schema(summary="Удалить книгу", tags=["Книги"]),
)
class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.select_related("author").all().order_by("id")
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
