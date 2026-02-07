"""Base chunker abstract class and data models."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from aria.ingestion.loaders.base import RawDocument


@dataclass
class Chunk:
    """A single chunk of text with metadata.

    Attributes:
        content: The text content of the chunk.
        metadata: Metadata inherited from source document plus chunk-specific info.
        chunk_id: Zero-based index of this chunk within the document.
        total_chunks: Total number of chunks from the source document.
        start_index: Character offset in original document (if available).
    """

    content: str
    metadata: dict = field(default_factory=dict)
    chunk_id: int = 0
    total_chunks: int = 1
    start_index: int | None = None

    @property
    def size(self) -> int:
        """Return chunk size in characters."""
        return len(self.content)

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "content": self.content,
            "metadata": self.metadata,
            "chunk_id": self.chunk_id,
            "total_chunks": self.total_chunks,
            "start_index": self.start_index,
            "size": self.size,
        }


class BaseChunker(ABC):
    """Abstract base class for text chunking strategies.

    Chunkers are responsible for splitting raw documents into smaller,
    semantically meaningful chunks suitable for embedding and retrieval.
    """

    @property
    @abstractmethod
    def chunk_size(self) -> int:
        """Return the target chunk size in characters."""
        ...

    @property
    @abstractmethod
    def chunk_overlap(self) -> int:
        """Return the overlap between consecutive chunks in characters."""
        ...

    @abstractmethod
    def chunk(self, document: "RawDocument") -> list[Chunk]:
        """Split a document into chunks.

        Args:
            document: The raw document to chunk.

        Returns:
            List of Chunk objects with metadata preserved from source.
        """
        ...

    @abstractmethod
    def chunk_text(self, text: str, base_metadata: dict | None = None) -> list[Chunk]:
        """Split raw text into chunks.

        Args:
            text: The text content to chunk.
            base_metadata: Optional metadata to attach to all chunks.

        Returns:
            List of Chunk objects.
        """
        ...
