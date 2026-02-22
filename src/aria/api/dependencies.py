"""FastAPI dependencies for dependency injection.

This module provides dependency functions and type aliases for FastAPI's
dependency injection system. Components are managed via the lifespan
context and accessed through these dependency functions.

Usage in endpoints:
    @router.post("/endpoint")
    async def endpoint(
        settings: SettingsDep,
        pipeline: RAGPipelineDep,
        embedder: EmbedderDep,
    ):
        ...
"""

from typing import Annotated

from fastapi import Depends

from aria.chunking.base import BaseChunker
from aria.core.config import Settings, settings
from aria.embedding.base import BaseEmbedder
from aria.rag.pipeline import RAGPipeline
from aria.storage.base import BaseVectorStore


def get_settings() -> Settings:
    """Get application settings."""
    return settings


def get_embedder() -> BaseEmbedder:
    """Get embedder instance from app state.

    Returns:
        Configured embedder for text vectorization.

    Raises:
        RuntimeError: If embedder not initialized (app not started).
    """
    from aria.api.lifespan import app_state

    if app_state.embedder is None:
        # Fallback for testing without lifespan
        from aria.embedding import OllamaEmbedder

        return OllamaEmbedder()
    return app_state.embedder


def get_chunker() -> BaseChunker:
    """Get chunker instance from app state.

    Returns:
        Configured chunker for text splitting.

    Raises:
        RuntimeError: If chunker not initialized (app not started).
    """
    from aria.api.lifespan import app_state

    if app_state.chunker is None:
        # Fallback for testing without lifespan
        from aria.chunking import RecursiveChunker

        return RecursiveChunker()
    return app_state.chunker


def get_vector_store() -> BaseVectorStore:
    """Get vector store instance from app state.

    Returns:
        Configured vector store for document storage/retrieval.

    Raises:
        RuntimeError: If vector store not initialized (app not started).
    """
    from aria.api.lifespan import app_state

    if app_state.vector_store is None:
        # Fallback for testing without lifespan
        from aria.storage import ChromaVectorStore

        return ChromaVectorStore()
    return app_state.vector_store


def get_rag_pipeline() -> RAGPipeline:
    """Get RAG pipeline instance from app state.

    Returns:
        Configured RAG pipeline for query processing.

    Raises:
        RuntimeError: If pipeline not initialized (app not started).
    """
    from aria.api.lifespan import app_state

    if app_state.rag_pipeline is None:
        raise RuntimeError(
            "RAG pipeline not initialized. "
            "Ensure the application lifespan has started."
        )
    return app_state.rag_pipeline


# Annotated type aliases for cleaner endpoint signatures
SettingsDep = Annotated[Settings, Depends(get_settings)]
EmbedderDep = Annotated[BaseEmbedder, Depends(get_embedder)]
ChunkerDep = Annotated[BaseChunker, Depends(get_chunker)]
VectorStoreDep = Annotated[BaseVectorStore, Depends(get_vector_store)]
RAGPipelineDep = Annotated[RAGPipeline, Depends(get_rag_pipeline)]
