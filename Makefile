.PHONY: help build up down logs seed test lint format migrate

PYTHON := python
BACKEND_DIR := backend
FRONTEND_DIR := frontend

help:  ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ── Docker ────────────────────────────────────────────────────────────────────
build:  ## Build all Docker images
	docker-compose build

up:  ## Start all services
	docker-compose up -d

down:  ## Stop all services
	docker-compose down

logs:  ## Tail logs for all services
	docker-compose logs -f

restart:  ## Restart all services
	docker-compose restart

# ── Database ──────────────────────────────────────────────────────────────────
migrate:  ## Run Alembic migrations
	docker-compose exec backend alembic upgrade head

migrate-create:  ## Create a new migration (MSG=<message>)
	docker-compose exec backend alembic revision --autogenerate -m "$(MSG)"

migrate-down:  ## Rollback one migration
	docker-compose exec backend alembic downgrade -1

# ── Seeding ───────────────────────────────────────────────────────────────────
seed:  ## Seed skills taxonomy and sample jobs
	docker-compose exec backend $(PYTHON) scripts/seed_skills.py
	docker-compose exec backend $(PYTHON) scripts/seed_jobs.py

embeddings:  ## Generate embeddings for seeded data
	docker-compose exec backend $(PYTHON) scripts/generate_embeddings.py

# ── Testing ───────────────────────────────────────────────────────────────────
test:  ## Run all tests
	docker-compose exec backend pytest tests/ -v --tb=short

test-unit:  ## Run unit tests only
	docker-compose exec backend pytest tests/unit/ -v

test-integration:  ## Run integration tests only
	docker-compose exec backend pytest tests/integration/ -v

test-load:  ## Run load tests
	docker-compose exec backend $(PYTHON) tests/load/test_concurrent_processing.py

coverage:  ## Run tests with coverage report
	docker-compose exec backend pytest tests/ --cov=app --cov-report=html --cov-report=term

# ── Linting / Formatting ──────────────────────────────────────────────────────
lint:  ## Lint Python code
	cd $(BACKEND_DIR) && ruff check app/ tests/

format:  ## Format Python code
	cd $(BACKEND_DIR) && ruff format app/ tests/ && black app/ tests/

typecheck:  ## Run mypy type checks
	cd $(BACKEND_DIR) && mypy app/

# ── Evaluation ────────────────────────────────────────────────────────────────
eval-parse:  ## Run parsing evaluation
	$(PYTHON) evaluation/parsing/evaluate_parsing.py

eval-match:  ## Run matching evaluation
	$(PYTHON) evaluation/matching/evaluate_matching.py

eval-norm:  ## Run normalisation evaluation
	$(PYTHON) evaluation/normalization/evaluate_normalization.py

benchmark:  ## Run latency benchmark
	$(PYTHON) evaluation/latency/benchmark.py

# ── Frontend ──────────────────────────────────────────────────────────────────
frontend-install:  ## Install frontend dependencies
	cd $(FRONTEND_DIR) && npm install

frontend-dev:  ## Start frontend dev server
	cd $(FRONTEND_DIR) && npm run dev

frontend-build:  ## Build frontend for production
	cd $(FRONTEND_DIR) && npm run build
