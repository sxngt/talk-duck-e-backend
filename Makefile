.PHONY: install sync dev run test clean lint format type-check init help

help:
	@echo "🚀 이래가꼬 Backend - UV Makefile Commands:"
	@echo ""
	@echo "📦 Setup & Installation:"
	@echo "  make install     - Install all dependencies (UV)"
	@echo "  make sync        - Sync dependencies with lock file"
	@echo "  make dev         - Install dev dependencies"
	@echo ""
	@echo "🏃 Development:"
	@echo "  make run         - Run development server"
	@echo "  make init        - Initialize vector store"
	@echo ""
	@echo "🧪 Testing & Quality:"
	@echo "  make test        - Run all tests with coverage"
	@echo "  make lint        - Run ruff linter"
	@echo "  make format      - Format code with black & ruff"
	@echo "  make type-check  - Run mypy type checking"
	@echo "  make quality     - Run all quality checks"
	@echo ""
	@echo "🧹 Cleanup:"
	@echo "  make clean       - Clean cache and temporary files"
	@echo "  make clean-all   - Clean everything including .venv"

# ============================================================================
# Setup & Installation
# ============================================================================

install:
	@echo "📦 Installing dependencies with UV..."
	uv sync

sync:
	@echo "🔄 Syncing dependencies..."
	uv sync

dev:
	@echo "🛠️  Installing dev dependencies..."
	uv sync --all-extras

lock:
	@echo "🔒 Updating lock file..."
	uv lock

# ============================================================================
# Development
# ============================================================================

run:
	@echo "🚀 Starting development server..."
	uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

run-prod:
	@echo "🚀 Starting production server..."
	uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

init:
	@echo "🔄 Initializing vector store..."
	@sleep 2
	curl -X POST http://localhost:8000/api/v1/initialize \
		-H "Content-Type: application/json" \
		-d '{"force_rebuild": true}'

# ============================================================================
# Testing & Quality
# ============================================================================

test:
	@echo "🧪 Running tests with coverage..."
	uv run pytest tests/ -v --cov=app --cov-report=term-missing

test-fast:
	@echo "⚡ Running tests (no coverage)..."
	uv run pytest tests/ -v

lint:
	@echo "🔍 Running ruff linter..."
	uv run ruff check app/ tests/

lint-fix:
	@echo "🔧 Running ruff linter with auto-fix..."
	uv run ruff check --fix app/ tests/

format:
	@echo "✨ Formatting code..."
	uv run ruff format app/ tests/
	uv run black app/ tests/

type-check:
	@echo "🔎 Running mypy type checking..."
	uv run mypy app/

quality: lint type-check test
	@echo "✅ All quality checks passed!"

# ============================================================================
# Cleanup
# ============================================================================

clean:
	@echo "🧹 Cleaning cache and temporary files..."
	rm -rf __pycache__ app/__pycache__ app/*/__pycache__
	rm -rf .pytest_cache .coverage htmlcov .mypy_cache .ruff_cache
	rm -rf logs/*.log
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.pyd" -delete

clean-all: clean
	@echo "🗑️  Removing virtual environment..."
	rm -rf .venv

clean-vector:
	@echo "🗑️  Cleaning vector store..."
	rm -rf data/vector_store/*

# ============================================================================
# UV Specific Commands
# ============================================================================

uv-update:
	@echo "⬆️  Updating UV..."
	brew upgrade uv || curl -LsSf https://astral.sh/uv/install.sh | sh

uv-version:
	@echo "📌 UV Version:"
	uv --version

python-version:
	@echo "🐍 Python Version:"
	uv run python --version

# ============================================================================
# Development Utilities
# ============================================================================

shell:
	@echo "🐚 Starting Python shell..."
	uv run ipython

repl:
	@echo "🐚 Starting Python REPL..."
	uv run python

tree:
	@echo "📁 Project structure:"
	tree -L 3 -I '__pycache__|*.pyc|.venv|vector_store' --dirsfirst

info:
	@echo "ℹ️  Project Info:"
	@echo "  Project: eraegaggo-backend"
	@echo "  Version: 1.0.0"
	@echo "  Python: $$(uv run python --version)"
	@echo "  UV: $$(uv --version)"
	@echo ""
	@echo "📦 Dependencies:"
	@uv pip list | head -20

# ============================================================================
# Docker (if needed in future)
# ============================================================================

docker-build:
	docker build -t eraegaggo-backend:latest .

docker-run:
	docker run -p 8000:8000 --env-file .env eraegaggo-backend:latest
