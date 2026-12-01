# Every command runs in the container (DEV-TOOL-01). `make help` lists them.
COMPOSE ?= docker compose

.DEFAULT_GOAL := help

.PHONY: help
help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

.PHONY: dev
dev: ## Start the stack: API on 127.0.0.1:8000, web on 127.0.0.1:5173
	$(COMPOSE) up --build

.PHONY: down
down: ## Stop the stack, keep the data volume
	$(COMPOSE) down

.PHONY: clean
clean: ## Stop the stack and remove the volumes
	$(COMPOSE) down -v

.PHONY: logs
logs: ## Follow the stack logs
	$(COMPOSE) logs -f

.PHONY: check
check: ## ruff lint + format check + compile (backend)
	$(COMPOSE) run --rm api sh -c "ruff check . && ruff format --check . && python -m compileall -q app"

.PHONY: test
test: ## The backend test suite
	$(COMPOSE) run --rm api pytest -q

.PHONY: frontend-check
frontend-check: ## oxlint + tsc -b (frontend)
	$(COMPOSE) run --rm web sh -c "pnpm lint && pnpm typecheck"

.PHONY: frontend-test
frontend-test: ## The frontend test suite
	$(COMPOSE) run --rm web pnpm test

.PHONY: migrate
migrate: ## Apply pending migrations
	$(COMPOSE) run --rm api alembic upgrade head

.PHONY: revision
revision: ## New migration: make revision m="describe change"
	$(COMPOSE) run --rm api alembic revision --autogenerate -m "$(m)"

.PHONY: export-contracts
export-contracts: ## Regenerate contracts/backend/openapi.json and the frontend types
	$(COMPOSE) run --rm api python tools/export_openapi.py
	$(COMPOSE) run --rm web pnpm gen:schema

.PHONY: lock-python
lock-python: ## Refresh the Python lock file
	$(COMPOSE) run --rm api uv lock

.PHONY: shell
shell: ## A shell in the backend container
	$(COMPOSE) run --rm api bash
