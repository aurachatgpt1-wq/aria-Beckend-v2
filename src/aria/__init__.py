"""AriA RAG - Industrial Plant Maintenance RAG System.

A Retrieval-Augmented Generation system for plant maintenance documentation
with OpenAI-compatible API, dual-mode operation, and MMR-based retrieval.

Modules:
    api: FastAPI application and endpoints
    chunking: Text splitting strategies
    embedding: Vector embedding models
    ingestion: Document loading and processing pipeline
    rag: RAG pipeline for query processing
    storage: Vector database backends

Quick start:
    from aria.ingestion import create_default_pipeline

    pipeline = create_default_pipeline()
    stats = pipeline.ingest_file("document.pdf")
"""

__version__ = "2.0.0"
