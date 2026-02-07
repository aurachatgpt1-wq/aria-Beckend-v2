"""Custom exception classes."""

from typing import Any, Optional


class AriaBaseError(Exception):
    """Base exception for all AriA-specific errors."""

    def __init__(self, message: str, details: Optional[Any] = None):
        self.message = message
        self.details = details
        super().__init__(self.message)


class DocumentProcessingError(AriaBaseError):
    """Raised when document processing fails."""

    pass


class VectorStoreError(AriaBaseError):
    """Raised when vector store operations fail."""

    pass


class RetrievalError(AriaBaseError):
    """Raised when document retrieval fails."""

    pass


class GenerationError(AriaBaseError):
    """Raised when LLM generation fails."""

    pass


class ConfigurationError(AriaBaseError):
    """Raised when configuration is invalid."""

    pass


class OllamaConnectionError(AriaBaseError):
    """Raised when unable to connect to Ollama."""

    pass
