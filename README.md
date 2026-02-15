# Secunda REST API

REST API приложения для справочника организаций, зданий и деятельностей.

## Стек

- FastAPI
- Pydantic
- SQLAlchemy 2.0 (async)
- Alembic
- PostgreSQL
- Docker
- uv
## Запуск через Makefile

0. Создать `.env` из `.env.example`.

1. Собрать и поднять контейнеры:

```bash
make build
make up
```

2. Заполнить БД тестовыми данными:

```bash
make create-data
```

3. Проверить логи API:

```bash
make logs
```
4. Тесты:

```bash
make test
```

Основные команды:
```bash
make help
```

## Запуск через Docker

1. Создать `.env` из `.env.example`.
2. Запустить:

```bash
docker compose up --build
```

3. API:
- Swagger: `http://localhost:8000/docs`

После старта применяются миграции.  
Сиды запускать отдельно:

```bash
docker compose exec api uv run python -m scripts.populate_db
```

## Авторизация

Все методы требуют заголовок:

```text
X-API-Key: <your_api_key>
```

## Эндпоинты

- `GET /api/v1/activities`
- `GET /api/v1/activities/{activity_id}`
- `POST /api/v1/activities`
- `GET /api/v1/buildings`
- `GET /api/v1/organizations`
- `GET /api/v1/organizations/{organization_id}`

`GET /api/v1/organizations` поддерживает фильтры:

- `building_id`
- `activity_id`
- `include_children`
- `org_name`
- `lat`, `lon`, `radius_m`
- `min_lat`, `min_lon`, `max_lat`, `max_lon`
- `limit`, `offset`
