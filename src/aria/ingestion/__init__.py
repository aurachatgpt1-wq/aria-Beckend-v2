"""Document ingestion module.

This module provides the ingestion pipeline for processing documents
into vector embeddings stored in the vector database.

Key components:
- Loaders: Extract text from various file formats (PDF, etc.)
- Pipeline: Orchestrates the Load -> Chunk -> Embed -> Store flow

For chunking, embedding, and storage, see their respective modules:
- aria.chunking
- aria.embedding
- aria.storage
"""

from aria.ingestion.loaders import BaseLoader, PDFLoader, RawDocument
from aria.ingestion.pipeline import IngestionPipeline, IngestionStats, create_default_pipeline

__all__ = [
    # Loaders
    "BaseLoader",
    "RawDocument",
    "PDFLoader",
    # Pipeline
    "IngestionPipeline",
    "IngestionStats",
    "create_default_pipeline",
]
