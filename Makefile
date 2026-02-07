.PHONY: help install install-dev install-eval test lint format typecheck check serve serve-dev \
        docker-watch docker-up docker-down docker-build docker-logs docker-shell \
        docker-build-prod docker-up-prod docker-push docker-lint docker-scan docker-test docker-clean \
        ingest reset-db clean

.DEFAULT_GOAL := help

# =============================================================================
# HELP
# =============================================================================

help:
	$(info AriA RAG Project - Available Commands)
	$(info )
	$(info Installation:)
	$(info   make install        - Install production dependencies)
	$(info   make install-dev    - Install development dependencies)
	$(info   make install-eval   - Install evaluation dependencies)
	$(info )
	$(info Local Server:)
	$(info   make serve          - Start API server)
	$(info   make serve-dev      - Start API server with auto-reload [recommended for dev])
	$(info )
	$(info Code Quality:)
	$(info   make lint           - Run Ruff linter)
	$(info   make format         - Format code with Ruff)
	$(info   make typecheck      - Run mypy type checking)
	$(info   make test           - Run tests with pytest)
	$(info   make check          - Run all quality checks [lint + typecheck + test])
	$(info )
	$(info Docker - Development:)
	$(info   make docker-watch   - Start Docker with auto-reload [recommended for dev])
	$(info   make docker-up      - Start Docker services in development mode)
	$(info   make docker-down    - Stop Docker services)
	$(info   make docker-build   - Build Docker images for development)
	$(info   make docker-logs    - View Docker container logs)
	$(info   make docker-shell   - Open shell in running container)
	$(info )
	$(info Docker - Production:)
	$(info   make docker-build-prod  - Build production Docker image)
	$(info   make docker-up-prod     - Start Docker services in production mode)
	$(info   make docker-push        - Push image to registry [requires REGISTRY env var])
	$(info )
	$(info Docker - CI/CD:)
	$(info   make docker-lint    - Lint Dockerfile with Hadolint)
	$(info   make docker-scan    - Scan image for vulnerabilities with Trivy)
	$(info   make docker-test    - Run tests in Docker container)
	$(info   make docker-clean   - Remove containers, volumes, and prune images)
	$(info )
	$(info Data Management:)
	$(info   make ingest         - Run document ingestion)
	$(info   make reset-db       - Clear vector database)
	$(info )
	$(info Cleanup:)
	$(info   make clean          - Clean up cache and build files)
	@:

# =============================================================================
# INSTALLATION
# =============================================================================

install:
	pip install -e .

install-dev:
	pip install -e ".[dev,test]"

install-eval:
	pip install -e ".[eval]"

# =============================================================================
# LOCAL SERVER
# =============================================================================

serve:
	python -m aria serve

serve-dev:
	python -m aria serve --reload

# =============================================================================
# CODE QUALITY
# =============================================================================

lint:
	ruff check src/ tests/ evaluation/

format:
	ruff format src/ tests/ evaluation/
	ruff check --fix src/ tests/ evaluation/

typecheck:
	mypy src/

test:
	pytest tests/ -v

check: lint typecheck test

# =============================================================================
# DOCKER - Development
# =============================================================================

docker-watch:
	docker compose -f docker-compose.yml -f docker-compose.dev.yml watch

docker-up:
	docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d

docker-down:
	docker compose down --remove-orphans

docker-build:
	DOCKER_BUILDKIT=1 docker compose -f docker-compose.yml -f docker-compose.dev.yml build

docker-logs:
	docker compose logs -f aria-backend

docker-shell:
	docker compose exec aria-backend /bin/bash

# =============================================================================
# DOCKER - Production
# =============================================================================

docker-build-prod:
	DOCKER_BUILDKIT=1 docker build \
		--target production \
		--tag aria-backend:$(or $(IMAGE_TAG),latest) \
		--cache-from aria-backend:latest \
		.

docker-up-prod:
	docker compose -f docker-compose.yml up -d

docker-push:
	docker push $(REGISTRY)/aria-backend:$(or $(IMAGE_TAG),latest)

# =============================================================================
# DOCKER - CI/CD
# =============================================================================

docker-lint:
	docker run --rm -i hadolint/hadolint < Dockerfile

docker-scan:
	docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
		aquasec/trivy image aria-backend:$(or $(IMAGE_TAG),latest)

docker-test:
	docker compose -f docker-compose.yml -f docker-compose.dev.yml run --rm aria-backend pytest tests/ -v

# =============================================================================
# DOCKER - Cleanup
# =============================================================================

docker-clean:
	docker compose down --remove-orphans --volumes
	docker image prune -f
	docker builder prune -f

# =============================================================================
# DATA MANAGEMENT
# =============================================================================

ingest:
	python -m aria ingest

reset-db:
	python -m aria reset-db

# =============================================================================
# CLEANUP
# =============================================================================

clean:
	python -c "import shutil; import pathlib; \
		[shutil.rmtree(p, ignore_errors=True) for p in pathlib.Path('.').rglob('__pycache__')]; \
		[shutil.rmtree(p, ignore_errors=True) for p in pathlib.Path('.').rglob('.pytest_cache')]; \
		[shutil.rmtree(p, ignore_errors=True) for p in pathlib.Path('.').rglob('.ruff_cache')]; \
		[shutil.rmtree(p, ignore_errors=True) for p in pathlib.Path('.').rglob('.mypy_cache')]; \
		[p.unlink() for p in pathlib.Path('.').rglob('*.pyc') if p.is_file()]; \
		[p.unlink() for p in pathlib.Path('.').rglob('*.pyo') if p.is_file()]; \
		[shutil.rmtree(p, ignore_errors=True) for p in ['build', 'dist', 'htmlcov', '.coverage'] if pathlib.Path(p).exists()]; \
		[shutil.rmtree(p, ignore_errors=True) for p in pathlib.Path('.').glob('*.egg-info')]"
