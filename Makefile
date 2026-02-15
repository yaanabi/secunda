COMPOSE_FILE ?= docker-compose.yml
TEST_DATABASE_URL ?= postgresql+asyncpg://postgres:postgres@db:5432/secunda

help:
	@echo "Targets:"
	@echo "  up         	- docker compose up -d --remove-orphans"
	@echo "  build      	- docker compose build"
	@echo "  full-build 	- docker compose build --no-cache"
	@echo "  down       	- docker compose down"
	@echo "  logs       	- docker compose logs -f"
	@echo "  migrate    	- run alembic upgrade head in app container"
	@echo "  ps         	- show running services"
	@echo "  ruff-format	- ruff format-check"
	@echo "  create-data    - fill db with test data"
	@echo "  test       	- run pytest in app container"
	@echo "Vars:"
	@echo "  COMPOSE_FILE - docker compose file (default: docker compose.yml)"
	@echo "  TEST_DATABASE_URL - database url for tests inside api container"

up:
	docker compose -f $(COMPOSE_FILE) up -d --remove-orphans

build:
	docker compose -f $(COMPOSE_FILE) build

full-build:
	docker compose -f $(COMPOSE_FILE) build --no-cache

down:
	docker compose -f $(COMPOSE_FILE) down

logs:
ifdef name
	docker compose -f $(COMPOSE_FILE) logs --tail=100 -f $(name)
else
	docker compose -f $(COMPOSE_FILE) logs --tail=100 -f api
endif

migrate:
	docker compose -f $(COMPOSE_FILE) exec api alembic upgrade head

ps:
	docker compose -f $(COMPOSE_FILE) ps

ruff-format:
	docker compose -f $(COMPOSE_FILE) run --rm api bash -c 'pip install ruff && ruff check --fix --unsafe-fixes && ruff format'

create-data:
	docker compose -f $(COMPOSE_FILE) exec -w /app -e PYTHONPATH=/app api uv run python -m scripts.populate_db

test:
	docker compose -f $(COMPOSE_FILE) exec -w /app -e PYTHONPATH=/app -e TEST_DATABASE_URL=$(TEST_DATABASE_URL) api uv run python -m pytest
