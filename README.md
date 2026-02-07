# AriA

**Industrial Plant Maintenance RAG System with Stateful Conversation Management**

![Version](https://img.shields.io/badge/version-0.0.3-blue)
![Python](https://img.shields.io/badge/python-3.12+-green)
![License](https://img.shields.io/badge/license-Proprietary-red)

AriA is a production-ready Retrieval-Augmented Generation (RAG) system designed for industrial plant and bakery oven maintenance documentation. It provides an OpenAI-compatible REST API with stateful conversation management, enabling intelligent multi-turn assistance for maintenance technicians.

**Key Features:**
- 🤖 **Stateful Conversations**: Multi-turn procedure delivery with phase-by-phase guidance
- 📚 **RAG with ChromaDB**: Vector-based semantic search for accurate document retrieval
- 🚀 **FastAPI + OpenAI Compatible**: Ready for integration with standard LLM clients
- 🌐 **Web Interface**: Modern HTML5 chat UI with real-time messaging
- 🔧 **Senior Technician Guidance**: Implements expert-level troubleshooting workflows
- 🎯 **Zero Hallucination**: Grounded responses based on documented procedures

Built with FastAPI, LangChain, ChromaDB, Ollama (gpt-oss:120b-cloud), and modern frontend technologies.

---

## 📑 Table of Contents

- [Quick Start](#-quick-start)
- [Features](#-features)
- [Architecture](#-architecture)
- [Documentation](#-documentation)
- [API Usage](#-api-usage)
- [Development](#-development)
- [Deployment](#-deployment)
- [Project Structure](#-project-structure)
- [Configuration](#️-configuration)
- [Contributing](#-contributing)
- [Support](#-support)

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+**
- **Docker** and **Docker Compose**
- **Ollama** running locally (for LLM inference)

### Installation


1. **Configure environment**
  
    1.1. **Configure & activate python .venv**
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    ```

    1.2. **Install python project's dependencies**
    ```bash
    make install-dev
    make install-eval
    ```

    1.3. **Configure environment variables**
    ```bash
    cp .env.example .env
    # Edit .env to set:
    # - OLLAMA_HOST (default: http://localhost:11434)
    # - OLLAMA_MODEL (default: gpt-oss:120b-cloud)
    # - OLLAMA_EMBEDDING_MODEL (default: mxbai-embed-large)
    ```

2. **Start the services**  
    This will pull, build and start your docker containers.

    **Note:** watch mode will watch for file changes and auto/hot reload your changes in the container no manual restart needed.

      ```bash
      make docker-watch
      ```

3. **Ingest documents** (optional, for custom PDFs)
   ```bash
   make ingest
   ```

4. **Query the system**
   ```bash
   curl -X POST http://localhost:8000/v1/chat/completions \
     -H "Content-Type: application/json" \
     -d '{
       "messages": [{"role": "user", "content": "What is preventive maintenance?"}],
       "stream": false
     }'
   ```

**Expected Output:**
```json
{
  "id": "chatcmpl-...",
  "object": "chat.completion",
  "created": 1234567890,
  "model": "gpt-oss:120b-cloud",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Preventive maintenance is a proactive maintenance strategy..."
      },
      "finish_reason": "stop"
    }
  ]
}
```

For detailed setup instructions, see [Getting Started Guide](docs/index.md).

---

## ✨ Features

- **OpenAI-Compatible API** - Drop-in replacement for OpenAI's `/v1/chat/completions` endpoint
- **Streaming & Non-Streaming Support** - Real-time token streaming via Server-Sent Events (SSE)
- **Advanced Retrieval** - MMR (Maximal Marginal Relevance) for diverse, relevant context
- **PDF Processing** - Automatic ingestion and chunking of technical documents with PyMuPDF
- **Persistent Vector Store** - ChromaDB with disk-based persistence for document embeddings
- **Ollama Integration** - Flexible LLM backend supporting open-source models
- **Multi-Turn Conversations** - Contextual chat history support
- **Evaluation Framework** - LLM-as-a-judge metrics for RAG quality assessment
- **Production-Ready** - Docker Compose deployment, logging, error handling

---

## 📐 Architecture

```mermaid
flowchart TD
    subgraph Client["Client Application"]
        C["curl, Python, JavaScript, etc."]
    end

    subgraph API["FastAPI Application Layer"]
        E1["/v1/chat/completions"]
        E2["/v1/models"]
        E3["/health"]
    end

    subgraph RAG["RAG Pipeline"]
        R1["Query"] --> R2["Retrieval"] --> R3["Context Formatting"] --> R4["Generation"]
    end

    subgraph Backend["Backend Services"]
        DB[("ChromaDB<br/>Vector Store<br/>(Embeddings)")]
        LLM["Ollama LLM<br/>Generation<br/>(Inference)"]
    end

    Client --> API
    API --> RAG
    RAG --> DB
    RAG --> LLM
```

**Data Flow:**
1. User submits query via OpenAI-compatible API
2. Query is embedded and used to retrieve top-K relevant documents from ChromaDB
3. Retrieved documents are formatted as context and injected into the system prompt
4. Ollama generates a response using the augmented context
5. Response is returned via JSON (non-streaming) or SSE (streaming)

For detailed architecture, see [Architecture Documentation](docs/architecture.md).

---

## 📚 Documentation

Comprehensive documentation is available in the `/docs` directory:

| Document | Description |
|----------|-------------|
| [Getting Started](docs/index.md) | Installation, configuration, and first steps |
| [Architecture](docs/architecture.md) | System design, components, and data flow |
| [API Reference](docs/api.md) | Complete API endpoints and usage examples |
| [Deployment Guide](docs/deployment.md) | Docker, production, and cloud deployment |
| [Development Guide](docs/development.md) | Contributing, testing, and code quality |
| [Prompt Engineering](docs/prompts.md) | System prompts and RAG strategies |

---

## 🔌 API Usage

AriA implements the OpenAI Chat Completions API specification. Use any OpenAI-compatible client.

### Non-Streaming Example (cURL)

```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "What is routine inspection?"}],
    "stream": false
  }'
```

### Python Example (httpx)

```python
import httpx

client = httpx.Client()

response = client.post(
    "http://localhost:8000/v1/chat/completions",
    json={
        "messages": [
            {"role": "user", "content": "Explain turbine maintenance procedures"}
        ],
        "stream": False
    }
)

print(response.json()["choices"][0]["message"]["content"])
```

### Streaming Example (Python SSE)

```python
import httpx

with httpx.stream(
    "POST",
    "http://localhost:8000/v1/chat/completions",
    json={
        "messages": [{"role": "user", "content": "What safety procedures should I follow?"}],
        "stream": True
    }
) as response:
    for line in response.iter_lines():
        if line.startswith("data: "):
            chunk = line[6:]  # Remove "data: " prefix
            if chunk != "[DONE]":
                print(chunk)
```

For complete API documentation, see [API Reference](docs/api.md).

---

## 🔧 Development

### Local Setup

1. **Install development dependencies**
   ```bash
   make install-dev
   ```

2. **Run with hot reload**
   ```bash
   make docker-watch
   ```
   This starts the application with file watching enabled—code changes trigger automatic reloads.

### Key Commands

```bash
# Development
make install-dev    # Install with dev dependencies
make docker-watch   # Run with hot reload (recommended for dev)

# Testing & Quality
make test           # Run pytest suite
make lint           # Ruff linting + Black formatting check
make format         # Auto-format code with Black and Ruff

# Data Management
make ingest         # Ingest PDF documents into vector database

# Docker Operations
make docker-up      # Start services (background)
make docker-down    # Stop services
make docker-build   # Rebuild Docker images

# Utilities
make clean          # Remove cache and build artifacts
make help           # Show all available commands
```

### Code Quality Standards

- **Linting**: Ruff (replaces flake8, isort)
- **Formatting**: Black (line length: 100)
- **Type Checking**: MyPy (configured in `pyproject.toml`)
- **Testing**: Pytest with asyncio support
- **Coverage**: Target 80%+ with `pytest-cov`

For contributing guidelines, see [Development Guide](docs/development.md).

---

## 🐳 Deployment

### Docker Compose (Recommended)

Production-ready deployment with persistent volumes:

```bash
# Start services
docker compose up -d

# View logs
docker compose logs -f

# Stop services
docker compose down
```

### Production Considerations

- **Web Server**: Gunicorn with multiple Uvicorn workers
- **Reverse Proxy**: Nginx or Traefik for SSL termination
- **Monitoring**: Prometheus metrics + Grafana dashboards
- **Persistence**: Volume mounts for ChromaDB and logs

### Cloud Deployment

AriA supports deployment on:
- **AWS**: ECS, Fargate, or EC2 with Docker
- **GCP**: Cloud Run, Compute Engine, or GKE
- **Azure**: Container Instances or AKS
- **Kubernetes**: Helm charts available (see `docs/deployment.md`)

For detailed deployment guides, see [Deployment Documentation](docs/deployment.md).

---

## 📁 Project Structure

```
aria-backend/
├── src/aria/              # Main application package
│   ├── api/               # FastAPI application
│   │   └── v1/            # API version 1 routes
│   ├── rag/               # RAG pipeline components
│   │   ├── pipeline.py    # Main orchestration
│   │   ├── retriever.py   # Vector search
│   │   ├── generator.py   # LLM interaction
│   │   └── prompts.py     # System prompts
│   ├── vectorstore/       # ChromaDB integration
│   ├── ingestion/         # Document processing
│   └── core/              # Configuration & utilities
├── data/                  # Data directories
│   ├── chroma_db/         # Vector database (persistent)
│   ├── uploads/           # PDF upload directory
│   └── logs/              # Application logs
├── docs/                  # Documentation
├── evaluation/            # RAG evaluation framework
├── tests/                 # Test suite
│   ├── unit/              # Unit tests
│   └── integration/       # Integration tests
├── scripts/               # Utility scripts
├── requirements/          # Dependency specifications
├── docker-compose.yml     # Docker orchestration
├── Dockerfile             # Container definition
├── Makefile               # Development commands
└── pyproject.toml         # Project metadata
```

---

## ⚙️ Configuration

Key environment variables (see `.env.example` for complete list):

| Variable | Description | Default |
|----------|-------------|---------|
| `OLLAMA_HOST` | Ollama API endpoint | `http://localhost:11434` |
| `OLLAMA_MODEL` | LLM model for generation | `gpt-oss:20b-cloud` |
| `OLLAMA_EMBEDDING_MODEL` | Embedding model for retrieval | `mxbai-embed-large` |
| `CHROMA_DB_PATH` | Vector database storage path | `./data/chroma_db` |
| `CHROMA_COLLECTION_NAME` | ChromaDB collection name | `documents` |
| `CHUNK_SIZE` | Document chunk size (characters) | `500` |
| `CHUNK_OVERLAP` | Overlap between chunks | `200` |
| `RETRIEVAL_K` | Number of documents to retrieve | `5` |
| `RETRIEVAL_FETCH_K` | Initial candidates for MMR | `20` |
| `RETRIEVAL_LAMBDA_MULT` | MMR diversity parameter (0-1) | `0.7` |
| `TEMPERATURE` | LLM generation temperature | `0.4` |

**Configuration Tips:**
- Use `OLLAMA_HOST=http://host.docker.internal:11434` when running in Docker
- Increase `RETRIEVAL_K` for more comprehensive context (trades off latency)
- Adjust `CHUNK_SIZE` based on document structure (smaller for Q&A, larger for narratives)
- Set `TEMPERATURE=0.0` for deterministic responses

---

## 🤝 Contributing

We welcome contributions! Here's how to get started:

1. **Fork the repository** and create a feature branch
2. **Make your changes** following our code quality standards
3. **Run tests and linting**:
   ```bash
   make test
   make lint
   ```
4. **Submit a pull request** with a clear description of changes

### Code Quality Checklist

- ✅ All tests pass (`make test`)
- ✅ Code is formatted (`make format`)
- ✅ No linting errors (`make lint`)
- ✅ Type hints added for public APIs
- ✅ Documentation updated (if applicable)

For detailed contributing guidelines, see [Development Guide](docs/development.md).

---

### Key Dependencies

- **[FastAPI](https://fastapi.tiangolo.com/)** - Modern web framework
- **[LangChain](https://langchain.com/)** - LLM orchestration
- **[ChromaDB](https://www.trychroma.com/)** - Vector database
- **[Ollama](https://ollama.ai/)** - Open-source LLM runtime
- **[PyMuPDF](https://pymupdf.readthedocs.io/)** - PDF processing

---

## 💬 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/aria-backend/issues)
- **Documentation**: [docs/](docs/)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/aria-backend/discussions)

For bug reports, please include:
- AriA version (`0.0.1`)
- Python version
- Operating system
- Steps to reproduce

---

**Built with ❤️ by the AriA Team**
