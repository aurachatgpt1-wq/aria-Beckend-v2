# AriA RAG System Documentation

Welcome to the AriA RAG (Retrieval-Augmented Generation) system documentation.

## Overview

AriA is a RAG-based question-answering system designed for industrial plant maintenance documentation. It uses advanced document processing, vector similarity search, and large language models to provide accurate, context-aware responses to maintenance queries.

## Documentation Index

- [Architecture](architecture.md) - System design and component overview
- [API Reference](api.md) - FastAPI endpoint documentation
- [Development Guide](development.md) - Setup and contributing guidelines
- [Dependency Injection Guide](dependency-injection.md) - Service injection patterns and guidelines
- [Deployment Guide](deployment.md) - Docker and production deployment
- [Prompt Engineering](prompts.md) - RAG prompt optimization strategies

## Quick Start

### Installation

```bash
# Clone repository
git clone <repository-url>
cd aria-backend

# Install dependencies
make install-dev

# Copy environment template
cp .env.example .env

# Edit .env with your configuration
# Start development server
python scripts/dev_server.py
```

### Using Docker

```bash
# Build and start services
make docker-build
make docker-up

# View logs
docker-compose logs -f
```

### Ingesting Documents

```bash
# Ingest all PDFs from upload directory
python scripts/ingest_documents.py

# Ingest specific file
python scripts/ingest_documents.py --file path/to/document.pdf

# Ingest from custom directory
python scripts/ingest_documents.py --input-dir /path/to/pdfs/
```

## Key Features

- **OpenAI-Compatible API**: Drop-in replacement for OpenAI chat completions
- **Streaming Support**: Real-time response streaming via Server-Sent Events
- **Advanced Retrieval**: MMR (Maximum Marginal Relevance) for diverse results
- **PDF Processing**: Markdown extraction with fallback to raw text
- **Persistent Storage**: ChromaDB vector database with automatic persistence
- **Evaluation Framework**: LLM-as-a-judge evaluation with GPT-4o

## Project Structure

```
aria-backend/
├── src/aria/          # Main application code
├── evaluation/        # Evaluation framework
├── tests/             # Test suite
├── scripts/           # Admin utilities
├── docs/              # Documentation
├── data/              # Runtime data
└── requirements/      # Dependencies
```

## Support

For issues and questions, please open an issue on the GitHub repository.
