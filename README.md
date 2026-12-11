# Библиотека API — Django REST Framework

[![Live API](https://img.shields.io/badge/Live%20API-Swagger-46E3B7?logo=render&logoColor=white)](https://library-api-abmx.onrender.com/api/docs/)
[![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)](https://www.djangoproject.com/)

Учебный Django REST API с авторами, книгами, JWT-аутентификацией и автоматической
документацией OpenAPI. Проект подготовлен к production-деплою на Render:
PostgreSQL, Gunicorn, WhiteNoise, CORS и переменные окружения.

- **Живой проект:** <https://library-api-abmx.onrender.com/api/docs/>
- **GitHub:** <https://github.com/abubakr-isco/-API-Swagger>
- **Админка:** <https://library-api-abmx.onrender.com/admin/>
- **Проверка здоровья:** <https://library-api-abmx.onrender.com/api/health/>

> Бесплатный web-сервис Render засыпает после простоя. Первый запрос может занять
> 30–60 секунд — это нормально.

## Возможности

- CRUD для авторов и книг (`/api/authors/`, `/api/books/`).
- Регистрация, JWT access/refresh токены (`/api/auth/`).
- Swagger UI (`/api/docs/`), ReDoc (`/api/redoc/`) и OpenAPI schema (`/api/schema/`).
- PostgreSQL в production и SQLite локально.
- Статика через WhiteNoise (`collectstatic` при сборке).
- CORS только для явно разрешённых доменов фронтенда.
- Автоматическое создание суперпользователя из переменных окружения.
- Health-check `/api/health/` с проверкой соединения с базой.
- Логи запросов Gunicorn в Render Logs.

## Локальный запуск

Требуется Python 3.12+ (рекомендуется 3.13).

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# при необходимости отредактируйте .env

python manage.py migrate
python manage.py ensure_superuser
python manage.py runserver
```

Откройте:

- Swagger UI — <http://127.0.0.1:8000/api/docs/>
- ReDoc — <http://127.0.0.1:8000/api/redoc/>
- Админка — <http://127.0.0.1:8000/admin/>
- Health-check — <http://127.0.0.1:8000/api/health/>

`config/settings.py` автоматически загружает `.env` через `python-dotenv`.
Файл `.env` добавлен в `.gitignore`; в репозитории хранится только `.env.example`.

## Переменные окружения

| Переменная | Обязательна | Описание |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | Да (production) | Секретный ключ Django. На Render генерируется автоматически. |
| `DJANGO_DEBUG` | Да | `False` на сервере, `True` локально. |
| `DJANGO_ALLOWED_HOSTS` | Да (production) | Список хостов через запятую. Render-домен добавляется автоматически. |
| `DATABASE_URL` | Да (production) | Строка подключения PostgreSQL. На Render передаётся из базы. |
| `CORS_ALLOWED_ORIGINS` | Для фронтенда | Разрешённые Origin через запятую. В проекте настроены `https://abubakr-isco.github.io` и `http://localhost:3000`. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Для админки с другого домена | Доверенные Origin для CSRF. |
| `DJANGO_SUPERUSER_USERNAME` | Для создания админа | Логин суперпользователя. |
| `DJANGO_SUPERUSER_EMAIL` | Нет | Email суперпользователя. |
| `DJANGO_SUPERUSER_PASSWORD` | Для создания админа | Пароль суперпользователя. |

Секреты хранятся только в переменных окружения Render. В Git они не попадают.

## CORS

По умолчанию cross-origin запросы запрещены. В проекте разрешены домен
GitHub Pages `https://abubakr-isco.github.io` и локальный фронтенд
`http://localhost:3000`:

```text
CORS_ALLOWED_ORIGINS=https://abubakr-isco.github.io,http://localhost:3000
```

Несколько доменов указываются через запятую. `CORS_ALLOW_ALL_ORIGINS` выключен,
поэтому API принимает cross-origin запросы только с перечисленных доменов.

Проверка:

```bash
# Должен вернуться Access-Control-Allow-Origin
curl -i -H "Origin: https://abubakr-isco.github.io" \
  https://library-api-abmx.onrender.com/api/health/

# Заголовка Access-Control-Allow-Origin быть не должно
curl -i -H "Origin: https://evil.example" \
  https://library-api-abmx.onrender.com/api/health/
```

## API

| Метод | URL | Доступ |
| --- | --- | --- |
| `POST` | `/api/auth/register/` | Все |
| `POST` | `/api/auth/token/` | Все |
| `POST` | `/api/auth/token/refresh/` | Все |
| `GET` | `/api/authors/`, `/api/books/` | Все |
| `POST`, `PUT`, `PATCH`, `DELETE` | `/api/authors/`, `/api/books/` | JWT |
| `GET` | `/api/health/` | Все |

Пример защищённого запроса:

```bash
curl -X POST https://library-api-abmx.onrender.com/api/auth/register/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"reader","password":"StrongPassword123!"}'

TOKEN=$(curl -s -X POST https://library-api-abmx.onrender.com/api/auth/token/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"reader","password":"StrongPassword123!"}' \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["access"])')

curl -X POST https://library-api-abmx.onrender.com/api/authors/ \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"name":"Абдулла Кадыри","biography":"Узбекский писатель."}'
```

## Деплой на Render

### Вариант 1 — Blueprint (рекомендуется)

1. Запушьте проект в GitHub.
2. В Render откройте **New → Blueprint** и выберите репозиторий.
3. Render прочитает `render.yaml` и создаст:
   - PostgreSQL `library-db`;
   - web-сервис `library-api`;
   - переменные `DATABASE_URL`, `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`.
4. В **Environment** сервиса добавьте:
   - `CORS_ALLOWED_ORIGINS` — домен фронтенда;
   - `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL`, `DJANGO_SUPERUSER_PASSWORD`.
5. Нажмите **Manual Deploy → Deploy latest commit** (если деплой не стартовал сам).

`build.sh` при сборке:

```bash
python -m pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py ensure_superuser
```

### Вариант 2 — вручную

- **Environment:** Python 3.13
- **Build Command:** `./build.sh`
- **Start Command:** `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --timeout 120 --access-logfile - --error-logfile -`
- **Health Check Path:** `/api/health/`
- **Environment Variables:** см. таблицу выше.

### После деплоя

1. Откройте `/api/docs/` — Swagger должен загрузиться.
2. Откройте `/admin/` и войдите под суперпользователем.
3. Проверьте `/api/health/` — `{"status":"ok","database":"ok"}`.
4. Откройте **Logs** в Render: Gunicorn пишет access-логи, поэтому там видны
   запросы к API.
5. Сделайте `git push` — Render пересоберёт сервис автоматически.

## Логи Render

Gunicorn запускается с `--access-logfile -`, поэтому в **Render → Logs** видны
все запросы к API. Реальный экспорт логов после деплоя:

![Render logs](docs/render-logs.png)

Текстовая версия: [docs/render-logs.txt](docs/render-logs.txt).

## Структура проекта

```text
.
├── build.sh                 # сборка на Render
├── render.yaml              # Blueprint: web + PostgreSQL
├── config/
│   ├── settings.py          # env, PostgreSQL, CORS, WhiteNoise, логи
│   ├── urls.py              # маршруты API и Swagger
│   └── views.py             # /api/health/
├── library/
│   ├── models.py            # Author, Book
│   ├── serializers.py
│   ├── views.py
│   ├── admin.py
│   ├── tests.py
│   └── management/commands/ensure_superuser.py
├── .env.example
├── requirements.txt
└── manage.py
```

## Проверки перед деплоем

```bash
python manage.py check --deploy
python manage.py test
python manage.py spectacular --file schema.yml --validate
```

## Лицензия

Учебный проект. Используйте свободно для обучения.
