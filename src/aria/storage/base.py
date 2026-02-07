"""Base vector store abstract class and data models."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from aria.chunking.base import Chunk
    from aria.embedding.base import BaseEmbedder


@dataclass
class SearchResult:
    """A single search result from vector store.

    Attributes:
        content: The text content of the result.
        metadata: Associated metadata from the original chunk.
        score: Similarity/relevance score (higher is better, normalized 0-1 when possible).
        id: Unique identifier in the vector store.
    """

    content: str
    metadata: dict = field(default_factory=dict)
    score: float = 0.0
    id: str = ""

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "content": self.content,
            "metadata": self.metadata,
            "score": self.score,
            "id": self.id,
        }


class BaseVectorStore(ABC):
    """Abstract base class for vector storage backends.

    Vector stores are responsible for storing document chunks with their
    embeddings and providing semantic search capabilities.
    """

    @property
    @abstractmethod
    def collection_name(self) -> str:
        """Return the collection/index name."""
        ...

    @abstractmethod
    def add_chunks(
        self,
        chunks: list["Chunk"],
        embeddings: list[list[float]],
    ) -> list[str]:
        """Add chunks with pre-computed embeddings.

        Args:
            chunks: List of Chunk objects to store.
            embeddings: Corresponding embedding vectors.

        Returns:
            List of assigned IDs.
        """
        ...

    @abstractmethod
    def add_chunks_with_embedder(
        self,
        chunks: list["Chunk"],
        embedder: "BaseEmbedder",
    ) -> list[str]:
        """Add chunks, computing embeddings internally.

        Args:
            chunks: List of Chunk objects to store.
            embedder: Embedder to use for generating vectors.

        Returns:
            List of assigned IDs.
        """
        ...

    @abstractmethod
    def search(
        self,
        query_embedding: list[float],
        k: int = 5,
        filters: dict | None = None,
    ) -> list[SearchResult]:
        """Search by embedding vector (cosine similarity).

        Args:
            query_embedding: Query vector.
            k: Number of results to return.
            filters: Optional metadata filters.

        Returns:
            List of SearchResult objects sorted by relevance.
        """
        ...

    @abstractmethod
    def search_mmr(
        self,
        query_embedding: list[float],
        k: int = 5,
        fetch_k: int = 20,
        lambda_mult: float = 0.7,
        filters: dict | None = None,
    ) -> list[SearchResult]:
        """Search using Maximal Marginal Relevance for diversity.

        MMR balances relevance and diversity in results.

        Args:
            query_embedding: Query vector.
            k: Number of final results to return.
            fetch_k: Number of candidates to fetch before MMR filtering.
            lambda_mult: Diversity parameter (0=max diversity, 1=max relevance).
            filters: Optional metadata filters.

        Returns:
            List of SearchResult objects with diverse results.
        """
        ...

    @abstractmethod
    def search_with_embedder(
        self,
        query: str,
        embedder: "BaseEmbedder",
        k: int = 5,
        filters: dict | None = None,
    ) -> list[SearchResult]:
        """Search by text query, computing embedding internally.

        Args:
            query: Text query to search for.
            embedder: Embedder to use for query vector.
            k: Number of results to return.
            filters: Optional metadata filters.

        Returns:
            List of SearchResult objects.
        """
        ...

    @abstractmethod
    def delete(self, ids: list[str]) -> int:
        """Delete documents by IDs.

        Args:
            ids: List of document IDs to delete.

        Returns:
            Number of documents deleted.
        """
        ...

    @abstractmethod
    def clear(self) -> None:
        """Clear all documents from the collection."""
        ...

    @abstractmethod
    def count(self) -> int:
        """Return the number of documents in the collection."""
        ...
