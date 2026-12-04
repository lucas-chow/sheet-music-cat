# Every command runs in the container (DEV-TOOL-01). `make help` lists them.
COMPOSE ?= docker compose -f docker/compose.yaml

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
check: ## ruff lint + format check + compile (backend), then the validation suite
	$(COMPOSE) build api
	$(COMPOSE) run --rm api sh -c "ruff check . && ruff format --check . && python -m compileall -q app"
	$(MAKE) frontend-check
	$(MAKE) test
	$(MAKE) e2e

.PHONY: test
test: ## The backend test suite
	$(COMPOSE) build api
	$(COMPOSE) run --rm api pytest -q

.PHONY: frontend-check
frontend-check: ## oxlint + tsc (frontend)
	$(COMPOSE) build web-tools
	$(COMPOSE) run --rm web-tools sh -c "pnpm lint && pnpm typecheck"

.PHONY: frontend-test
frontend-test: ## The frontend test suite
	$(COMPOSE) build web-tools
	$(COMPOSE) run --rm web-tools pnpm test

.PHONY: e2e
e2e: ## The end-to-end suite, on a stack of its own
	$(COMPOSE) build e2e api-e2e web-e2e
	$(COMPOSE) --profile tools up -d api-e2e web-e2e
	$(COMPOSE) --profile tools run --rm e2e

.PHONY: migrate
migrate: ## Apply pending migrations
	$(COMPOSE) build api
	$(COMPOSE) run --rm api alembic upgrade head

.PHONY: omr-models
omr-models: ## Fetch the staff engine's model weights into models/
	$(COMPOSE) build api
	$(COMPOSE) run --rm api python -m app.omr_staff.weights --download

.PHONY: revision
revision: ## New migration: make revision m="describe change"
	$(COMPOSE) build api
	$(COMPOSE) run --rm -e PYTHONPATH=/workspace/backend -v $(CURDIR):/workspace -w /workspace api \
		sh -c 'alembic revision --autogenerate --rev-id $$(date +%Y%m%d)_$$(printf "%04d" $$(ls backend/migrations/versions/*.py | wc -l | tr -d " ")) -m "$(m)"'

.PHONY: export-contracts
export-contracts: ## Regenerate contracts/backend/openapi.json and the frontend types
	$(COMPOSE) run --rm -e PYTHONPATH=/workspace/backend -v $(CURDIR):/workspace -w /workspace api python tools/export_openapi.py
	node tools/gen_schema.mjs

.PHONY: lock-python
lock-python: ## Refresh the Python lock file
	uv lock

.PHONY: lock-frontend
lock-frontend: ## Refresh the frontend lock file
	pnpm --dir frontend install --lockfile-only

.PHONY: shell
shell: ## A shell in the backend container
	$(COMPOSE) run --rm api bash
