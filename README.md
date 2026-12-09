# Библиотека API — Swagger

Учебный Django REST API с авторами, книгами, JWT и автоматически создаваемой документацией OpenAPI.

## Запуск

Требуется Python 3.12 или новее и доступ к PyPI для установки пакетов.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Откройте [Swagger UI](http://127.0.0.1:8000/api/docs/), [ReDoc](http://127.0.0.1:8000/api/redoc/) или [OpenAPI schema](http://127.0.0.1:8000/api/schema/).

## Проверка защищённого запроса в Swagger

1. Выполните `POST /api/auth/register/` с `username` и надёжным `password`.
2. Выполните `POST /api/auth/token/` с теми же данными.
3. Нажмите **Authorize** и вставьте значение `access` (без слова `Bearer`; Swagger добавит его сам).
4. Выполните `POST /api/authors/`, затем `POST /api/books/` с ID созданного автора. Без токена эти запросы возвращают `401`.

Для командной строки:

```bash
curl -X POST http://127.0.0.1:8000/api/auth/register/ -H 'Content-Type: application/json' -d '{"username":"reader","password":"StrongPassword123!"}'
curl -X POST http://127.0.0.1:8000/api/auth/token/ -H 'Content-Type: application/json' -d '{"username":"reader","password":"StrongPassword123!"}'
curl -X POST http://127.0.0.1:8000/api/authors/ -H 'Content-Type: application/json' -H 'Authorization: Bearer YOUR_ACCESS_TOKEN' -d '{"name":"Абдулла Кадыри","biography":"Узбекский писатель."}'
```

## Экспорт схемы

```bash
python manage.py spectacular --file schema.yml --validate
```

`schema.yml` можно добавить в репозиторий после успешного запуска. Для публикации укажите `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0` и `DJANGO_ALLOWED_HOSTS` через переменные окружения.
