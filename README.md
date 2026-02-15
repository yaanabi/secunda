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

## Запуск через Docker

1. Создать `.env` из `.env.example`.
2. Запустить:

```bash
docker compose up --build
```

3. API:
- `http://localhost:8000/api/v1`
- Swagger: `http://localhost:8000/docs`
- Redoc: `http://localhost:8000/redoc`

После старта применяются миграции.  
Сиды запускать отдельно:

```bash
docker compose exec api uv run python -m scripts.seed
```

## Локальный запуск через uv

1. Установить `uv`.
2. Создать `.env` из `.env.example`.
3. Установить зависимости:

```bash
uv sync
```

4. Применить миграции:

```bash
uv run alembic upgrade head
```

5. Заполнить БД:

```bash
uv run python -m scripts.seed
```

6. Запустить API:

```bash
uv run uvicorn app.main:app --reload
```

## Авторизация

Все методы требуют заголовок:

```text
X-API-Key: <your_api_key>
```

## Эндпоинты

- `GET /api/v1/buildings`
- `GET /api/v1/organizations/{organization_id}`
- `GET /api/v1/organizations/by-building/{building_id}`
- `GET /api/v1/organizations/by-activity/{activity_id}?include_children=true|false`
- `GET /api/v1/organizations/search/by-name?q=...`
- `GET /api/v1/organizations/search/nearby?lat=...&lon=...&radius_m=...`
- `GET /api/v1/organizations/search/in-area?min_lat=...&min_lon=...&max_lat=...&max_lon=...`

## Тесты

Тестам нужен PostgreSQL в `TEST_DATABASE_URL`.

```bash
uv run pytest
```
