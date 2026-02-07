# Development Guide

## Setup

### Prerequisites

- Python 3.11+
- Docker & Docker Compose (optional)
- Ollama running locally or accessible endpoint

### Local Development Setup

1. **Clone repository**:
```bash
git clone <repository-url>
cd aria-backend
```

2. **Create virtual environment**:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**:
```bash
make install-dev
```

4. **Configure environment**:
```bash
cp .env.example .env
# Edit .env with your settings
```

5. **Start development server**:
```bash
python scripts/dev_server.py
```

## Project Structure

```
aria-backend/
├── src/aria/              # Application code
│   ├── main.py           # FastAPI app entry point
│   ├── core/             # Configuration, logging
│   ├── api/              # API endpoints and schemas
│   ├── rag/              # RAG pipeline
│   ├── vectorstore/      # Vector DB integration
│   └── ingestion/        # Document processing
├── evaluation/           # Evaluation framework
├── tests/                # Test suite
├── scripts/              # Utility scripts
├── docs/                 # Documentation
└── requirements/         # Dependencies
```

## Development Workflow

### Making Changes

1. Create feature branch:
```bash
git checkout -b feature/my-feature
```

2. Make changes to code

3. Run tests:
```bash
make test
```

4. Format code:
```bash
make format
```

5. Check code quality:
```bash
make lint
```

6. Commit changes:
```bash
git add .
git commit -m "feat: add new feature"
```

### Code Style

- **Formatter**: Black (line length: 100)
- **Linter**: Ruff
- **Type Checker**: MyPy (optional)

Run formatting:
```bash
make format
```

Run linting:
```bash
make lint
```

### Adding New Endpoints

1. Create endpoint file in `src/aria/api/v1/endpoints/`:
```python
from fastapi import APIRouter

from aria.api.dependencies import SettingsDep, RAGPipelineDep

router = APIRouter()

@router.get("/my-endpoint")
async def my_endpoint(settings: SettingsDep):
    """Use type aliases to inject dependencies."""
    return {"model": settings.OLLAMA_MODEL}

@router.post("/my-endpoint")
async def my_endpoint_post(
    request: MyRequest,
    settings: SettingsDep,
    pipeline: RAGPipelineDep,
):
    """Multiple dependencies are automatically injected."""
    result = await pipeline.generate(request.messages)
    return {"result": result}
```

2. Create schemas in `src/aria/api/v1/schemas/`:
```python
from pydantic import BaseModel

class MyRequest(BaseModel):
    field: str
```

3. Register router in `src/aria/main.py`:
```python
from aria.api.v1.endpoints.my_endpoint import router as my_router

app.include_router(my_router, tags=["my-tag"])
```

See [Dependency Injection Guide](dependency-injection.md) for adding new injectable services.

### Adding Document Processors

1. Create processor in `src/aria/ingestion/processors/`:
```python
from aria.ingestion.processors.base import BaseProcessor

class MyProcessor(BaseProcessor):
    def extract_text(self, file_path: str):
        # Implementation
        pass

    def preprocess_text(self, text: str):
        # Implementation
        pass

    def process(self, file_path: str):
        # Implementation
        pass
```

2. Register in `__init__.py`:
```python
from .my_processor import MyProcessor

__all__ = ["PDFProcessor", "MyProcessor"]
```

## Testing

### Running Tests

```bash
# All tests
make test

# Specific test file
pytest tests/unit/test_chunkers.py -v

# With coverage
pytest --cov=aria --cov-report=html
```

### Writing Tests

1. Unit tests go in `tests/unit/`
2. Integration tests go in `tests/integration/`
3. Use fixtures from `tests/conftest.py`

Example unit test:
```python
def test_my_function():
    result = my_function("input")
    assert result == "expected"
```

Example integration test:
```python
def test_api_endpoint(test_client):
    response = test_client.get("/my-endpoint")
    assert response.status_code == 200
```

### Testing with Dependency Injection

Mock dependencies using FastAPI's `dependency_overrides`:

```python
from unittest.mock import Mock
from fastapi.testclient import TestClient

from aria.main import app
from aria.api.dependencies import get_rag_pipeline

def test_with_mock_pipeline():
    """Override dependencies for isolated testing."""
    mock_pipeline = Mock()
    mock_pipeline.generate.return_value = "mocked response"

    app.dependency_overrides[get_rag_pipeline] = lambda: mock_pipeline

    try:
        with TestClient(app) as client:
            response = client.post("/v1/chat/completions", json={...})
            assert response.status_code == 200
            mock_pipeline.generate.assert_called_once()
    finally:
        app.dependency_overrides.clear()
```

Create reusable fixtures:
```python
# tests/conftest.py
import pytest
from unittest.mock import Mock

@pytest.fixture
def mock_pipeline():
    """Provides a mock RAGPipeline for testing."""
    pipeline = Mock()
    pipeline.generate.return_value = "test response"
    return pipeline

@pytest.fixture
def client_with_mock(mock_pipeline):
    """TestClient with mocked RAGPipeline."""
    from aria.main import app
    from aria.api.dependencies import get_rag_pipeline

    app.dependency_overrides[get_rag_pipeline] = lambda: mock_pipeline
    yield TestClient(app)
    app.dependency_overrides.clear()
```

See [Dependency Injection Guide](dependency-injection.md) for complete testing patterns.

## Database Management

### Reset Vector Store

```bash
python scripts/reset_vectorstore.py --yes
```

### Ingest Documents

```bash
# From default upload directory
python scripts/ingest_documents.py

# From specific directory
python scripts/ingest_documents.py --input-dir /path/to/pdfs

# Single file
python scripts/ingest_documents.py --file document.pdf
```

## Docker Development

### Build and Run

```bash
# Build images
make docker-build

# Start services
make docker-up

# View logs
docker-compose logs -f

# Stop services
make docker-down
```

### Debugging Docker

```bash
# Enter running container
docker exec -it aria_backend bash

# Check logs
docker-compose logs aria-backend

# Rebuild without cache
docker-compose build --no-cache
```

## Environment Variables

Key variables (see `.env.example`):

- `OLLAMA_HOST`: Ollama endpoint
- `OLLAMA_MODEL`: Generation model
- `OLLAMA_EMBEDDING_MODEL`: Embedding model
- `CHUNK_SIZE`: Text chunk size
- `RETRIEVAL_K`: Documents to retrieve

## Troubleshooting

### Import Errors

Ensure `PYTHONPATH` includes `src/`:
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"
```

### Ollama Connection Issues

Check Ollama is running:
```bash
curl http://localhost:11434/api/tags
```

### ChromaDB Issues

Reset database:
```bash
rm -rf data/chroma_db/*
python scripts/ingest_documents.py
```

## Contributing

1. Fork repository
2. Create feature branch
3. Make changes with tests
4. Ensure all tests pass
5. Submit pull request

### Commit Message Format

```
type(scope): description

[optional body]

[optional footer]
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`
