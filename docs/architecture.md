# System Architecture

## Overview

AriA RAG is built on a modular architecture with clear separation of concerns.

## High-Level Architecture

```mermaid
flowchart TB
    Client["Client<br/>(API calls)"]

    subgraph FastAPI["FastAPI Application"]
        subgraph APIv1["API v1 Endpoints"]
            Chat["/v1/chat/completions"]
            Models["/v1/models"]
            Health["/health"]
        end
    end

    RAG["RAG Pipeline"]

    VectorStore["Vector Store<br/>(ChromaDB)"]
    LLM["Ollama<br/>LLM"]

    Client --> FastAPI
    APIv1 --> RAG
    RAG --> VectorStore
    RAG --> LLM

    style Client fill:#e3f2fd
    style FastAPI fill:#f5f5f5
    style RAG fill:#fff8e1
    style VectorStore fill:#e8f5e9
    style LLM fill:#fce4ec
```

## Core Components

### 1. API Layer (`src/aria/api/`)

**Purpose**: Handle HTTP requests and responses

**Components**:
- `v1/endpoints/chat.py`: Chat completions (streaming + non-streaming)
- `v1/endpoints/health.py`: Health checks
- `v1/schemas/`: Pydantic models for request/response validation
- `dependencies.py`: Dependency injection functions and type aliases
- `lifespan.py`: Application startup/shutdown and singleton management

#### Dependency Injection Architecture

The API layer uses a three-tier dependency injection pattern:

```mermaid
flowchart TB
    subgraph Lifespan["Lifespan Context Manager"]
        L1["Initializes singletons at startup"]
        L2["Stores instances in AppState dataclass"]
        L3["Cleans up resources at shutdown"]
    end

    subgraph DepFuncs["Dependency Functions"]
        D1["get_settings() → Settings"]
        D2["get_rag_pipeline() → RAGPipeline"]
        D3["get_vector_store() → VectorStoreManager"]
        D4["(Check AppState first, fall back to module globals)"]
    end

    subgraph TypeAliases["Type Aliases (Annotated)"]
        T1["SettingsDep = Annotated[Settings, Depends(...)]"]
        T2["RAGPipelineDep = Annotated[RAGPipeline, Depends(...)]"]
        T3["VectorStoreDep = Annotated[VectorStoreManager, ...]"]
    end

    subgraph Endpoints["API Endpoints"]
        E1["Use type aliases in function signatures"]
        E2["FastAPI auto-injects dependencies"]
    end

    Lifespan --> DepFuncs
    DepFuncs --> TypeAliases
    TypeAliases --> Endpoints

    style Lifespan fill:#e1f5fe
    style DepFuncs fill:#f3e5f5
    style TypeAliases fill:#e8f5e9
    style Endpoints fill:#fff3e0
```

**Key Design Decisions**:
- **Hybrid fallback**: Supports both lifespan-managed and test scenarios
- **Type aliases**: Clean endpoint signatures with full IDE support
- **Singleton scope**: Services initialized once, shared across requests

For complete documentation, see [Dependency Injection Guide](dependency-injection.md)

### 2. RAG Pipeline (`src/aria/rag/`)

**Purpose**: Orchestrate retrieval and generation

**Flow**:
1. Extract user question from message history
2. Query vector store for relevant documents (MMR)
3. Format context with retrieved chunks
4. Generate response using LLM
5. Stream response in OpenAI-compatible format

**Components**:
- `pipeline.py`: Main RAG orchestration
- `prompts.py`: System prompts and templates

### 3. Vector Store (`src/aria/vectorstore/`)

**Purpose**: Manage document embeddings and similarity search

**Features**:
- ChromaDB integration
- Ollama embeddings (mxbai-embed-large)
- MMR (Maximum Marginal Relevance) search
- Persistent storage

**Components**:
- `chroma.py`: ChromaDB wrapper with MMR support

### 4. Document Ingestion (`src/aria/ingestion/`)

**Purpose**: Process and chunk documents for vector storage

**Process**:
1. Load PDF using PyMuPDF
2. Extract text (Markdown preferred, fallback to raw)
3. Chunk text with overlap
4. Generate embeddings
5. Store in vector database

**Components**:
- `processors/pdf.py`: PDF processing
- `processors/base.py`: Abstract processor interface
- `chunkers.py`: Text splitting strategies

### 5. Core (`src/aria/core/`)

**Purpose**: Configuration and shared utilities

**Components**:
- `config.py`: Pydantic settings management
- `logging.py`: Logging configuration
- `exceptions.py`: Custom exception classes

## Data Flow

### Document Ingestion Flow

```mermaid
flowchart LR
    PDF["PDF File"] --> Processor["PDFProcessor"]
    Processor --> Extract["Text Extraction"]
    Extract --> Chunk["Chunking"]
    Chunk --> Embed["Embeddings"]
    Embed --> DB["ChromaDB"]

    style PDF fill:#ffecb3
    style DB fill:#c8e6c9
```

### Query Flow

```mermaid
flowchart TB
    Question["User Question"] --> API["API"]
    API --> RAG["RAG Pipeline"]
    RAG --> Retrieve["Retrieve (MMR)"]
    Retrieve --> Format["Format Context"]
    Format --> Generate["Generate (LLM)"]
    Generate --> Stream["Stream Response"]

    style Question fill:#e3f2fd
    style Stream fill:#c8e6c9
```

## Technology Stack

- **Web Framework**: FastAPI
- **Vector Database**: ChromaDB
- **LLM Integration**: LangChain + Ollama
- **Document Processing**: PyMuPDF, pymupdf4llm
- **Embeddings**: Ollama (mxbai-embed-large)
- **Deployment**: Docker + Docker Compose

## Configuration

Settings are managed through `.env` file and Pydantic BaseSettings.

Key configurations:
- `OLLAMA_HOST`: Ollama API endpoint
- `OLLAMA_MODEL`: Generation model
- `OLLAMA_EMBEDDING_MODEL`: Embedding model
- `CHUNK_SIZE`: Text chunk size (default: 500)
- `RETRIEVAL_K`: Number of documents to retrieve (default: 5)

## Scalability Considerations

- **Vector DB**: ChromaDB can scale to millions of documents
- **Caching**: No caching currently; can add Redis for embeddings cache
- **Load Balancing**: FastAPI is ASGI-compatible (Uvicorn workers)
- **Distributed**: Can deploy multiple instances behind load balancer

## Security

- CORS middleware configured (currently allows all origins)
- No authentication currently implemented
- API keys for Ollama Cloud configurable
- Sensitive data should not be in vector store

## Monitoring & Observability

- Structured logging (Python logging module)
- Health check endpoints
- Docker health checks (can be added)
- Metrics: Can integrate Prometheus/Grafana (future)
