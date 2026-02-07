# Dependency Injection Guide

This guide documents AriA's dependency injection (DI) architecture and provides guidelines for adding new injectable services.

## Overview

AriA uses a **hybrid dependency injection pattern** that combines:

1. **FastAPI's `Depends()`** with `Annotated` type aliases for clean endpoint signatures
2. **Lifespan context manager** for application-scoped singleton initialization
3. **Module-level fallbacks** for testing scenarios where lifespan isn't used

This approach provides:
- **Type safety**: Full IDE support and type checking
- **Testability**: Easy mocking via `dependency_overrides`
- **Flexibility**: Works with or without the lifespan context
- **Clean code**: Minimal boilerplate in endpoint functions

## Architecture

```mermaid
flowchart TB
    subgraph Startup["Application Startup"]
        Lifespan["<b>lifespan() context manager</b><br/>- Initialize VectorStoreManager<br/>- Initialize RAGPipeline<br/>- Store in AppState dataclass"]
    end

    subgraph State["AppState (Global)"]
        VS[vector_store]
        RP[rag_pipeline]
    end

    subgraph Deps["Dependency Functions"]
        GS["get_settings() → Settings"]
        GRP["get_rag_pipeline() → RAGPipeline"]
        GVS["get_vector_store() → VectorStoreManager"]
    end

    subgraph Aliases["Type Aliases"]
        SD["SettingsDep = Annotated[Settings, Depends(...)]"]
        RPD["RAGPipelineDep = Annotated[RAGPipeline, Depends(...)]"]
        VSD["VectorStoreDep = Annotated[VectorStoreManager, Depends(...)]"]
    end

    subgraph Endpoints["API Endpoints"]
        EP["chat_completions(settings: SettingsDep, pipeline: RAGPipelineDep)"]
    end

    Lifespan --> State
    State --> Deps
    Deps --> Aliases
    Aliases --> Endpoints

    style Startup fill:#e1f5fe
    style State fill:#fff3e0
    style Deps fill:#f3e5f5
    style Aliases fill:#e8f5e9
    style Endpoints fill:#fce4ec
```

## Key Files

| File | Purpose |
|------|---------|
| `src/aria/api/lifespan.py` | `AppState` dataclass and `lifespan()` context manager |
| `src/aria/api/dependencies.py` | Dependency functions and type aliases |
| `src/aria/core/config.py` | `Settings` class and `settings` singleton |
| `src/aria/vectorstore/chroma.py` | `VectorStoreManager` class |
| `src/aria/rag/pipeline.py` | `RAGPipeline` class |

## Current Services

| Type Alias | Class | Scope | Description |
|------------|-------|-------|-------------|
| `SettingsDep` | `Settings` | Singleton | Application configuration from environment |
| `RAGPipelineDep` | `RAGPipeline` | Singleton | RAG orchestration (retrieval + generation) |
| `VectorStoreDep` | `VectorStoreManager` | Singleton | ChromaDB vector store wrapper |

## Usage in Endpoints

Use the type aliases directly in endpoint function signatures:

```python
from aria.api.dependencies import RAGPipelineDep, SettingsDep

@router.post("/chat/completions")
async def chat_completions(
    request: ChatCompletionRequest,
    settings: SettingsDep,      # Injected by FastAPI
    pipeline: RAGPipelineDep,   # Injected by FastAPI
):
    model = settings.OLLAMA_MODEL
    response = await pipeline.generate(request.messages)
    return response
```

FastAPI automatically:
1. Calls the dependency function (`get_settings()`, `get_rag_pipeline()`)
2. Injects the returned instance into the parameter
3. Provides full type information to your IDE

## The Hybrid Fallback Pattern

Dependency functions check `AppState` first, then fall back to module-level globals:

```python
def get_rag_pipeline() -> RAGPipeline:
    from aria.api.lifespan import app_state

    if app_state.rag_pipeline is not None:
        return app_state.rag_pipeline
    # Fallback for testing scenarios where lifespan isn't used
    return rag_pipeline  # Module-level global
```

**Why this pattern?**

- **Production**: Lifespan initializes services with proper startup/shutdown handling
- **Testing**: `TestClient` may not trigger lifespan; globals provide fallback
- **Flexibility**: Services work regardless of how the app is instantiated

## Testing Patterns

### Using TestClient with Fallback

When using `TestClient` without lifespan, the module-level globals are used:

```python
from fastapi.testclient import TestClient
from aria.main import app

def test_chat_endpoint():
    with TestClient(app) as client:
        response = client.post("/v1/chat/completions", json={...})
        assert response.status_code == 200
```

### Mocking with dependency_overrides

Override dependencies for isolated unit tests:

```python
from unittest.mock import Mock
from aria.main import app
from aria.api.dependencies import get_rag_pipeline

def test_with_mock_pipeline():
    mock_pipeline = Mock()
    mock_pipeline.generate.return_value = "mocked response"

    app.dependency_overrides[get_rag_pipeline] = lambda: mock_pipeline

    try:
        with TestClient(app) as client:
            response = client.post("/v1/chat/completions", json={...})
            assert response.status_code == 200
    finally:
        app.dependency_overrides.clear()
```

### Using pytest Fixtures

Create reusable fixtures in `conftest.py`:

```python
import pytest
from unittest.mock import Mock
from aria.main import app
from aria.api.dependencies import get_rag_pipeline

@pytest.fixture
def mock_pipeline():
    return Mock(spec=RAGPipeline)

@pytest.fixture
def client_with_mock_pipeline(mock_pipeline):
    app.dependency_overrides[get_rag_pipeline] = lambda: mock_pipeline
    yield TestClient(app)
    app.dependency_overrides.clear()
```

## Adding a New Service

Follow this checklist when adding a new injectable service:

### Step 1: Create the Service Class

Create your service in the appropriate module:

```python
# src/aria/services/metrics.py
from dataclasses import dataclass
from typing import Dict

@dataclass
class MetricsService:
    """Service for collecting application metrics."""

    _counters: Dict[str, int] = None

    def __post_init__(self):
        self._counters = {}

    def increment(self, metric: str) -> None:
        self._counters[metric] = self._counters.get(metric, 0) + 1

    def get_all(self) -> Dict[str, int]:
        return self._counters.copy()
```

### Step 2: Add Module-Level Singleton (Optional)

For testing fallback support:

```python
# src/aria/services/metrics.py (continued)

# Module-level singleton for testing fallback
_metrics_service: MetricsService | None = None

def get_metrics_service_global() -> MetricsService:
    global _metrics_service
    if _metrics_service is None:
        _metrics_service = MetricsService()
    return _metrics_service
```

### Step 3: Update AppState

Add the service to the `AppState` dataclass:

```python
# src/aria/api/lifespan.py
from aria.services.metrics import MetricsService

@dataclass
class AppState:
    vector_store: Optional[VectorStoreManager] = None
    rag_pipeline: Optional[RAGPipeline] = None
    metrics: Optional[MetricsService] = None  # Add new field
```

### Step 4: Update Lifespan Context Manager

Initialize and cleanup in the lifespan:

```python
# src/aria/api/lifespan.py
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # ... existing startup code ...

    # Initialize metrics service
    logger.info("Initializing metrics service...")
    app_state.metrics = MetricsService()
    logger.info("Metrics service initialized")

    yield

    # ... existing shutdown code ...

    # Cleanup metrics
    if app_state.metrics is not None:
        logger.info("Cleaning up metrics service...")
        app_state.metrics = None
```

### Step 5: Add Dependency Function

Create the dependency function with hybrid fallback:

```python
# src/aria/api/dependencies.py
from aria.services.metrics import MetricsService, get_metrics_service_global

def get_metrics() -> MetricsService:
    """Get metrics service instance.

    Uses lifespan-managed instance when available, falls back to global for testing.
    """
    from aria.api.lifespan import app_state

    if app_state.metrics is not None:
        return app_state.metrics
    return get_metrics_service_global()
```

### Step 6: Create Type Alias

Add the `Annotated` type alias:

```python
# src/aria/api/dependencies.py
MetricsDep = Annotated[MetricsService, Depends(get_metrics)]
```

### Step 7: Export from Module

Ensure the type alias is importable:

```python
# src/aria/api/dependencies.py
__all__ = [
    "SettingsDep",
    "RAGPipelineDep",
    "VectorStoreDep",
    "MetricsDep",  # Add new export
]
```

### Step 8: Add Tests

Write tests for both the service and DI integration:

```python
# tests/unit/test_metrics_service.py
from aria.services.metrics import MetricsService

def test_increment():
    service = MetricsService()
    service.increment("requests")
    service.increment("requests")
    assert service.get_all()["requests"] == 2

# tests/integration/test_metrics_di.py
from fastapi.testclient import TestClient
from aria.main import app
from aria.api.dependencies import get_metrics

def test_metrics_injection():
    # Verify dependency injection works
    with TestClient(app) as client:
        # Make requests that use metrics
        response = client.get("/health")
        assert response.status_code == 200
```

## Complete Example: MetricsService

Here's the complete implementation for reference:

<details>
<summary>Click to expand full example</summary>

**src/aria/services/metrics.py**
```python
from dataclasses import dataclass, field
from typing import Dict

@dataclass
class MetricsService:
    """Service for collecting application metrics."""

    _counters: Dict[str, int] = field(default_factory=dict)

    def increment(self, metric: str, amount: int = 1) -> None:
        self._counters[metric] = self._counters.get(metric, 0) + amount

    def get(self, metric: str) -> int:
        return self._counters.get(metric, 0)

    def get_all(self) -> Dict[str, int]:
        return self._counters.copy()

    def reset(self) -> None:
        self._counters.clear()

_metrics_service: MetricsService | None = None

def get_metrics_service_global() -> MetricsService:
    global _metrics_service
    if _metrics_service is None:
        _metrics_service = MetricsService()
    return _metrics_service
```

**src/aria/api/lifespan.py** (additions)
```python
from aria.services.metrics import MetricsService

@dataclass
class AppState:
    vector_store: Optional[VectorStoreManager] = None
    rag_pipeline: Optional[RAGPipeline] = None
    metrics: Optional[MetricsService] = None

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # ... startup ...
    app_state.metrics = MetricsService()
    yield
    # ... shutdown ...
    app_state.metrics = None
```

**src/aria/api/dependencies.py** (additions)
```python
from aria.services.metrics import MetricsService, get_metrics_service_global

def get_metrics() -> MetricsService:
    from aria.api.lifespan import app_state
    if app_state.metrics is not None:
        return app_state.metrics
    return get_metrics_service_global()

MetricsDep = Annotated[MetricsService, Depends(get_metrics)]
```

**Usage in endpoint**
```python
from aria.api.dependencies import MetricsDep

@router.post("/chat/completions")
async def chat_completions(
    request: ChatCompletionRequest,
    metrics: MetricsDep,
):
    metrics.increment("chat_requests")
    # ... rest of handler
```

</details>

## Troubleshooting

### "NoneType has no attribute X" in dependency

**Cause**: `AppState` field is `None` and no fallback exists.

**Solution**: Ensure either:
1. Lifespan initializes the service, OR
2. A module-level fallback exists in the dependency function

### Dependency not being injected

**Cause**: Missing `Depends()` wrapper or incorrect import.

**Solution**: Verify the type alias uses `Annotated[T, Depends(getter)]`:
```python
# Correct
MyServiceDep = Annotated[MyService, Depends(get_my_service)]

# Incorrect - won't inject
MyServiceDep = MyService
```

### Tests failing with "Service not initialized"

**Cause**: TestClient not triggering lifespan, and no global fallback.

**Solution**: Either:
1. Add a module-level fallback in the dependency function
2. Use `dependency_overrides` to provide a mock
3. Use TestClient with `lifespan="on"` (requires async support)

### Circular import errors

**Cause**: Dependency function importing from lifespan at module level.

**Solution**: Import inside the function:
```python
def get_my_service() -> MyService:
    from aria.api.lifespan import app_state  # Import here, not at top
    if app_state.my_service is not None:
        return app_state.my_service
    return fallback
```

## Best Practices

1. **Use type aliases**: Always create `Annotated` type aliases for cleaner signatures
2. **Singleton by default**: Most services should be application-scoped singletons
3. **Lazy initialization**: Use the hybrid fallback pattern for flexibility
4. **Test both paths**: Verify services work with and without lifespan
5. **Clear cleanup**: Set `AppState` fields to `None` in shutdown to release resources
6. **Document dependencies**: Add docstrings explaining what each dependency provides

## Further Reading

- [FastAPI Dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/)
- [FastAPI Lifespan Events](https://fastapi.tiangolo.com/advanced/events/)
- [Annotated Type Hints (PEP 593)](https://peps.python.org/pep-0593/)
