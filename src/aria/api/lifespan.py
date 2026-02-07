"""Lifespan management for FastAPI application.

Handles startup and shutdown of application resources including:
- Logging configuration
- Embedder initialization
- Vector store initialization
- RAG pipeline initialization
"""

import logging
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import AsyncGenerator

from fastapi import FastAPI

from aria.chunking import RecursiveChunker
from aria.chunking.base import BaseChunker
from aria.core.config import settings
from aria.core.logging import setup_logging
from aria.embedding import OllamaEmbedder
from aria.embedding.base import BaseEmbedder
from aria.rag.pipeline import RAGPipeline
from aria.storage import ChromaVectorStore
from aria.storage.base import BaseVectorStore

logger = logging.getLogger(__name__)


@dataclass
class AppState:
    """Application state container for managed instances.

    All components are initialized during application startup and
    cleaned up during shutdown. Dependencies can access these via
    the dependency injection functions in dependencies.py.
    """

    # Core components
    embedder: BaseEmbedder | None = None
    chunker: BaseChunker | None = None
    vector_store: BaseVectorStore | None = None

    # RAG pipeline (depends on embedder and vector_store)
    rag_pipeline: RAGPipeline | None = None


# Global app state accessible by dependencies
app_state = AppState()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Lifespan context manager for FastAPI application.

    Handles:
    - Logging setup on startup
    - Component initialization (embedder, chunker, vector store)
    - RAG pipeline initialization
    - Resource cleanup on shutdown
    """
    # Startup
    setup_logging(log_level=settings.LOG_LEVEL)
    logger.info("Starting AriA RAG API...")

    try:
        # Initialize embedder first (used by vector store and RAG pipeline)
        logger.info("Initializing embedder...")
        app_state.embedder = OllamaEmbedder()
        logger.info(
            f"Embedder initialized: {app_state.embedder.model_name} "
            f"({app_state.embedder.dimensions} dimensions)"
        )

        # Initialize chunker (used for ingestion)
        logger.info("Initializing chunker...")
        app_state.chunker = RecursiveChunker()
        logger.info(
            f"Chunker initialized: size={app_state.chunker.chunk_size}, "
            f"overlap={app_state.chunker.chunk_overlap}"
        )

        # Initialize vector store with embedder
        logger.info("Initializing vector store...")
        app_state.vector_store = ChromaVectorStore(embedder=app_state.embedder)
        logger.info(
            f"Vector store initialized: {app_state.vector_store.collection_name} "
            f"({app_state.vector_store.count()} documents)"
        )

        # Initialize RAG pipeline with components
        logger.info("Initializing RAG pipeline...")
        app_state.rag_pipeline = RAGPipeline(
            vector_store=app_state.vector_store,
            embedder=app_state.embedder,
        )
        logger.info("RAG pipeline initialized")

        logger.info(f"AriA RAG API started - {settings.API_TITLE} v{settings.API_VERSION}")
        yield

    except Exception as e:
        logger.error(f"Failed to initialize application: {e}")
        raise

    finally:
        # Shutdown
        logger.info("Shutting down AriA RAG API...")

        # Clear references (no explicit cleanup needed for current implementations)
        app_state.rag_pipeline = None
        app_state.vector_store = None
        app_state.chunker = None
        app_state.embedder = None

        logger.info("AriA RAG API shutdown complete")
