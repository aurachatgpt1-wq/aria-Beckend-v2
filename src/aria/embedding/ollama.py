"""Ollama embedding model implementation with retry and timeout."""

import asyncio
import logging
import time

from langchain_ollama import OllamaEmbeddings

from aria.core.config import settings
from aria.embedding.base import BaseEmbedder

logger = logging.getLogger(__name__)

# Known embedding dimensions for common models
EMBEDDING_DIMENSIONS: dict[str, int] = {
    "nomic-embed-text": 768,
    "mxbai-embed-large": 1024,
    "bge-m3": 1024,
    "all-minilm": 384,
    "snowflake-arctic-embed": 1024,
}

# Retry configuration
MAX_RETRIES = 3
RETRY_BACKOFF_BASE = 1.0  # seconds
REQUEST_TIMEOUT = 30.0    # seconds


def _retry_sync(fn, *args, label: str = "embed"):
    """Retry a sync embedding call with exponential backoff."""
    last_exc = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return fn(*args)
        except Exception as exc:
            last_exc = exc
            if attempt < MAX_RETRIES:
                wait = RETRY_BACKOFF_BASE * (2 ** (attempt - 1))
                logger.warning(f"{label} attempt {attempt}/{MAX_RETRIES} failed: {exc}. Retrying in {wait:.1f}s...")
                time.sleep(wait)
            else:
                logger.error(f"{label} failed after {MAX_RETRIES} attempts: {exc}")
    raise last_exc  # type: ignore[misc]


async def _retry_async(fn, *args, label: str = "embed"):
    """Retry an async embedding call with exponential backoff."""
    last_exc = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return await asyncio.wait_for(fn(*args), timeout=REQUEST_TIMEOUT)
        except asyncio.TimeoutError:
            last_exc = TimeoutError(f"{label} timed out after {REQUEST_TIMEOUT}s")
            if attempt < MAX_RETRIES:
                wait = RETRY_BACKOFF_BASE * (2 ** (attempt - 1))
                logger.warning(f"{label} attempt {attempt}/{MAX_RETRIES} timed out. Retrying in {wait:.1f}s...")
                await asyncio.sleep(wait)
            else:
                logger.error(f"{label} timed out after {MAX_RETRIES} attempts")
        except Exception as exc:
            last_exc = exc
            if attempt < MAX_RETRIES:
                wait = RETRY_BACKOFF_BASE * (2 ** (attempt - 1))
                logger.warning(f"{label} attempt {attempt}/{MAX_RETRIES} failed: {exc}. Retrying in {wait:.1f}s...")
                await asyncio.sleep(wait)
            else:
                logger.error(f"{label} failed after {MAX_RETRIES} attempts: {exc}")
    raise last_exc  # type: ignore[misc]


class OllamaEmbedder(BaseEmbedder):
    """Embedding model using Ollama's local/cloud service.

    This embedder wraps LangChain's OllamaEmbeddings for compatibility
    with the existing infrastructure while providing a clean interface.
    """

    def __init__(
        self,
        model: str | None = None,
        base_url: str | None = None,
        dimensions: int | None = None,
    ):
        """Initialize the Ollama embedder.

        Args:
            model: Ollama embedding model name. Defaults to settings.OLLAMA_EMBEDDING_MODEL.
            base_url: Ollama server URL. Defaults to settings.OLLAMA_HOST.
            dimensions: Override embedding dimensions. Auto-detected if not provided.
        """
        self._model = model or settings.OLLAMA_EMBEDDING_MODEL
        self._base_url = base_url or settings.OLLAMA_HOST
        self._dimensions = dimensions or EMBEDDING_DIMENSIONS.get(self._model, 768)

        self._embeddings = OllamaEmbeddings(
            model=self._model,
            base_url=self._base_url,
        )

        logger.info(
            f"Initialized OllamaEmbedder: model={self._model}, dimensions={self._dimensions}"
        )

    @property
    def model_name(self) -> str:
        """Return the embedding model name."""
        return self._model

    @property
    def dimensions(self) -> int:
        """Return the embedding vector dimensions."""
        return self._dimensions

    @property
    def langchain_embeddings(self) -> OllamaEmbeddings:
        """Return the underlying LangChain embeddings object.

        Useful for direct integration with LangChain vector stores.
        """
        return self._embeddings

    def embed_text(self, text: str) -> list[float]:
        """Generate embedding for a single text with retry.

        Args:
            text: The text to embed.

        Returns:
            List of floats representing the embedding vector.
        """
        return _retry_sync(self._embeddings.embed_query, text, label="embed_text")

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts with retry.

        Args:
            texts: List of texts to embed.

        Returns:
            List of embedding vectors.
        """
        if not texts:
            return []
        return _retry_sync(self._embeddings.embed_documents, texts, label="embed_batch")

    async def aembed_text(self, text: str) -> list[float]:
        """Async generate embedding for a single text with retry/timeout.

        Args:
            text: The text to embed.

        Returns:
            List of floats representing the embedding vector.
        """
        return await _retry_async(self._embeddings.aembed_query, text, label="aembed_text")

    async def aembed_batch(self, texts: list[str]) -> list[list[float]]:
        """Async generate embeddings for multiple texts with retry/timeout.

        Args:
            texts: List of texts to embed.

        Returns:
            List of embedding vectors.
        """
        if not texts:
            return []
        return await _retry_async(self._embeddings.aembed_documents, texts, label="aembed_batch")
