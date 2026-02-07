"""Factory functions for creating RAG components.

This module provides convenient factory functions for creating
properly configured instances of chunkers, embedders, loaders,
and vector stores based on application settings.

Example:
    from aria.factory import (
        create_chunker,
        create_embedder,
        create_loader,
        create_vector_store,
        create_ingestion_pipeline,
    )

    # Create individual components
    chunker = create_chunker()
    embedder = create_embedder()
    loader = create_loader("pdf")
    store = create_vector_store(embedder=embedder)

    # Or create a complete pipeline
    pipeline = create_ingestion_pipeline()
"""

from typing import Literal

from aria.chunking import RecursiveChunker
from aria.chunking.base import BaseChunker
from aria.embedding import OllamaEmbedder
from aria.embedding.base import BaseEmbedder
from aria.ingestion.loaders import PDFLoader
from aria.ingestion.loaders.base import BaseLoader
from aria.ingestion.pipeline import IngestionPipeline
from aria.storage import ChromaVectorStore
from aria.storage.base import BaseVectorStore


def create_chunker(
    strategy: Literal["recursive"] = "recursive",
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
) -> BaseChunker:
    """Create a chunker with the specified strategy.

    Args:
        strategy: Chunking strategy ("recursive" for now).
        chunk_size: Target chunk size. Defaults to settings.CHUNK_SIZE.
        chunk_overlap: Chunk overlap. Defaults to settings.CHUNK_OVERLAP.

    Returns:
        Configured chunker instance.

    Raises:
        ValueError: If strategy is not supported.
    """
    if strategy == "recursive":
        return RecursiveChunker(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
    raise ValueError(f"Unknown chunking strategy: {strategy}")


def create_embedder(
    provider: Literal["ollama"] = "ollama",
    model: str | None = None,
) -> BaseEmbedder:
    """Create an embedder with the specified provider.

    Args:
        provider: Embedding provider ("ollama" for now).
        model: Model name. Defaults to settings.OLLAMA_EMBEDDING_MODEL.

    Returns:
        Configured embedder instance.

    Raises:
        ValueError: If provider is not supported.
    """
    if provider == "ollama":
        return OllamaEmbedder(model=model)
    raise ValueError(f"Unknown embedding provider: {provider}")


def create_loader(
    file_type: Literal["pdf"] = "pdf",
) -> BaseLoader:
    """Create a document loader for the specified file type.

    Args:
        file_type: Type of files to load ("pdf" for now).

    Returns:
        Configured loader instance.

    Raises:
        ValueError: If file type is not supported.
    """
    if file_type == "pdf":
        return PDFLoader()
    raise ValueError(f"Unknown file type: {file_type}")


def create_vector_store(
    backend: Literal["chroma"] = "chroma",
    embedder: BaseEmbedder | None = None,
    collection_name: str | None = None,
) -> BaseVectorStore:
    """Create a vector store with the specified backend.

    Args:
        backend: Storage backend ("chroma" for now).
        embedder: Optional embedder for LangChain integration.
        collection_name: Collection name. Defaults to settings.CHROMA_COLLECTION_NAME.

    Returns:
        Configured vector store instance.

    Raises:
        ValueError: If backend is not supported.
    """
    if backend == "chroma":
        return ChromaVectorStore(
            collection_name=collection_name,
            embedder=embedder,
        )
    raise ValueError(f"Unknown storage backend: {backend}")


def create_ingestion_pipeline(
    loader_type: Literal["pdf"] = "pdf",
    chunker_strategy: Literal["recursive"] = "recursive",
    embedder_provider: Literal["ollama"] = "ollama",
    storage_backend: Literal["chroma"] = "chroma",
) -> IngestionPipeline:
    """Create a complete ingestion pipeline with all components.

    Args:
        loader_type: Document loader type.
        chunker_strategy: Chunking strategy.
        embedder_provider: Embedding provider.
        storage_backend: Vector store backend.

    Returns:
        Configured IngestionPipeline ready for use.
    """
    loader = create_loader(loader_type)
    chunker = create_chunker(chunker_strategy)
    embedder = create_embedder(embedder_provider)
    vector_store = create_vector_store(storage_backend, embedder=embedder)

    return IngestionPipeline(
        loader=loader,
        chunker=chunker,
        embedder=embedder,
        vector_store=vector_store,
    )
