"""ChromaDB vector store implementation."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, cast

import chromadb
from chromadb.api.types import Embeddings, Metadatas
from langchain_chroma import Chroma

from aria.core.config import settings
from aria.storage.base import BaseVectorStore, SearchResult

if TYPE_CHECKING:
    from aria.chunking.base import Chunk
    from aria.embedding.base import BaseEmbedder

logger = logging.getLogger(__name__)


class ChromaVectorStore(BaseVectorStore):
    """Vector store using ChromaDB backend.

    ChromaDB is an open-source embedding database that provides
    persistent storage and efficient similarity search.
    """

    def __init__(
        self,
        collection_name: str | None = None,
        persist_directory: str | None = None,
        embedder: "BaseEmbedder | None" = None,
    ):
        """Initialize ChromaDB vector store.

        Args:
            collection_name: Name of the collection. Defaults to settings.CHROMA_COLLECTION_NAME.
            persist_directory: Directory for persistent storage. Defaults to settings.CHROMA_DB_PATH.
            embedder: Optional embedder for convenience methods (search_with_embedder, etc.).
        """
        self._collection_name = collection_name or settings.CHROMA_COLLECTION_NAME
        self._persist_directory = persist_directory or settings.CHROMA_DB_PATH
        self._embedder = embedder

        # Initialize Chroma with persistent storage
        # Use ChromaDB without embedding function since we manage embeddings ourselves
        self._store = Chroma(
            collection_name=self._collection_name,
            persist_directory=self._persist_directory,
        )

        # Also keep a reference to the ChromaDB client for advanced operations
        self._client = chromadb.PersistentClient(path=self._persist_directory)
        self._chromadb_collection = self._client.get_collection(name=self._collection_name)

        logger.info(
            f"Initialized ChromaVectorStore: collection={self._collection_name}, "
            f"persist_dir={self._persist_directory}"
        )

    @property
    def collection_name(self) -> str:
        """Return the collection name."""
        return self._collection_name

    @property
    def langchain_store(self) -> Chroma:
        """Return the underlying LangChain Chroma store.

        Useful for direct LangChain integration and retriever creation.
        """
        return self._store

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
        if not chunks:
            return []

        # Generate unique IDs based on file hash and chunk ID
        ids = [f"{chunk.metadata.get('file_hash', 'unknown')}_{chunk.chunk_id}" for chunk in chunks]

        texts = [chunk.content for chunk in chunks]
        metadatas = [chunk.metadata for chunk in chunks]

        self._store._collection.add(
            ids=ids,
            embeddings=cast(Embeddings, embeddings),
            documents=texts,
            metadatas=cast(Metadatas, metadatas),
        )

        logger.info(f"Added {len(chunks)} chunks to ChromaDB")
        return ids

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
        if not chunks:
            return []

        texts = [chunk.content for chunk in chunks]
        embeddings = embedder.embed_batch(texts)

        return self.add_chunks(chunks, embeddings)

    def _convert_to_search_results(self, docs_with_scores: list[tuple]) -> list[SearchResult]:
        """Convert LangChain results to SearchResult objects."""
        results = []
        for doc, score in docs_with_scores:
            results.append(
                SearchResult(
                    content=doc.page_content,
                    metadata=doc.metadata,
                    score=float(score),
                    id=doc.metadata.get("id", ""),
                )
            )
        return results

    def search(
        self,
        query_embedding: list[float],
        k: int = 5,
        filters: dict | None = None,
    ) -> list[SearchResult]:
        """Search by embedding vector.

        Args:
            query_embedding: Query vector.
            k: Number of results to return.
            filters: Optional metadata filters.

        Returns:
            List of SearchResult objects sorted by relevance.
        """
        results = self._store._collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            where=filters,
            include=["documents", "metadatas", "distances"],
        )

        search_results = []
        if results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                # ChromaDB returns distances, convert to similarity score
                distance = results["distances"][0][i] if results["distances"] else 0
                score = 1.0 / (1.0 + distance)  # Convert distance to similarity

                search_results.append(
                    SearchResult(
                        content=doc,
                        metadata=dict(results["metadatas"][0][i]) if results["metadatas"] else {},
                        score=score,
                        id=results["ids"][0][i] if results["ids"] else "",
                    )
                )

        return search_results

    def search_by_keyword(
        self,
        keyword: str,
        k: int = 5,
    ) -> list[SearchResult]:
        """Search by exact keyword match in document content.
        
        Uses ChromaDB's where_document filter to find documents containing
        the exact keyword. Essential for alarm codes like F3046.

        Args:
            keyword: The exact string to search for.
            k: Number of results to return.

        Returns:
            List of SearchResult objects containing the keyword.
        """
        try:
            results = self._chromadb_collection.get(
                where_document={"$contains": keyword},
                include=["documents", "metadatas"],
            )
            
            search_results = []
            if results["documents"]:
                for i, doc in enumerate(results["documents"][:k]):
                    search_results.append(
                        SearchResult(
                            content=doc,
                            metadata=dict(results["metadatas"][i]) if results["metadatas"] else {},
                            score=1.0,  # Exact match = highest score
                            id=results["ids"][i] if results["ids"] else "",
                        )
                    )
            
            logger.info(f"Keyword search for '{keyword}' found {len(search_results)} results")
            return search_results
            
        except Exception as e:
            logger.warning(f"Keyword search failed for '{keyword}': {e}")
            return []

    def search_mmr(
        self,
        query_embedding: list[float],
        k: int = 5,
        fetch_k: int = 20,
        lambda_mult: float = 0.7,
        filters: dict | None = None,
    ) -> list[SearchResult]:
        """Search using Maximal Marginal Relevance.

        Fetches ``fetch_k`` candidates then iteratively selects ``k`` results
        that balance relevance to the query with diversity among each other.

        Args:
            query_embedding: Query vector.
            k: Number of final results to return.
            fetch_k: Number of candidates to fetch before MMR filtering.
            lambda_mult: Diversity parameter (0=max diversity, 1=max relevance).
            filters: Optional metadata filters.

        Returns:
            List of SearchResult objects with diverse results.
        """
        try:
            results = self._chromadb_collection.query(
                query_embeddings=[query_embedding],
                n_results=fetch_k,
                where=filters,
                include=["documents", "metadatas", "distances", "embeddings"],
            )

            if not results["documents"] or not results["documents"][0]:
                return []

            docs = results["documents"][0]
            metas = results["metadatas"][0] if results["metadatas"] else [{}] * len(docs)
            dists = results["distances"][0] if results["distances"] else [0.0] * len(docs)
            ids = results["ids"][0] if results["ids"] else [""] * len(docs)
            embeddings = results["embeddings"][0] if results.get("embeddings") else None

            # If embeddings unavailable, fall back to simple top-k
            if embeddings is None:
                search_results = []
                for i, doc in enumerate(docs):
                    score = 1.0 / (1.0 + dists[i])
                    search_results.append(
                        SearchResult(
                            content=doc,
                            metadata=dict(metas[i]) if metas else {},
                            score=score,
                            id=ids[i],
                        )
                    )
                return sorted(search_results, key=lambda x: x.score, reverse=True)[:k]

            # --- Real MMR selection ---
            import numpy as np

            query_vec = np.array(query_embedding)
            candidate_vecs = np.array(embeddings)

            # Cosine similarity of each candidate with the query
            q_norm = np.linalg.norm(query_vec)
            c_norms = np.linalg.norm(candidate_vecs, axis=1)
            # Avoid division by zero
            c_norms[c_norms == 0] = 1e-10
            query_sims = (candidate_vecs @ query_vec) / (c_norms * q_norm) if q_norm else np.zeros(len(docs))

            selected_indices: list[int] = []
            remaining = list(range(len(docs)))

            for _ in range(min(k, len(docs))):
                best_idx = -1
                best_score = -float("inf")

                for idx in remaining:
                    relevance = float(query_sims[idx])

                    # Max similarity to already-selected docs
                    if selected_indices:
                        sel_vecs = candidate_vecs[selected_indices]
                        sel_norms = np.linalg.norm(sel_vecs, axis=1)
                        sel_norms[sel_norms == 0] = 1e-10
                        sim_to_selected = (sel_vecs @ candidate_vecs[idx]) / (sel_norms * c_norms[idx])
                        max_sim_selected = float(np.max(sim_to_selected))
                    else:
                        max_sim_selected = 0.0

                    mmr_score = lambda_mult * relevance - (1 - lambda_mult) * max_sim_selected

                    if mmr_score > best_score:
                        best_score = mmr_score
                        best_idx = idx

                if best_idx == -1:
                    break
                selected_indices.append(best_idx)
                remaining.remove(best_idx)

            # Build results from selected indices
            search_results = []
            for idx in selected_indices:
                score = 1.0 / (1.0 + dists[idx])
                search_results.append(
                    SearchResult(
                        content=docs[idx],
                        metadata=dict(metas[idx]) if metas else {},
                        score=score,
                        id=ids[idx],
                    )
                )

            return search_results

        except Exception as e:
            logger.error(f"Error in MMR search: {e}")
            return []

    def search_with_embedder(
        self,
        query: str,
        embedder: "BaseEmbedder",
        k: int = 5,
        filters: dict | None = None,
    ) -> list[SearchResult]:
        """Search by text query.

        Args:
            query: Text query to search for.
            embedder: Embedder to use for query vector.
            k: Number of results to return.
            filters: Optional metadata filters.

        Returns:
            List of SearchResult objects.
        """
        query_embedding = embedder.embed_text(query)
        return self.search(query_embedding, k, filters)

    @property
    def embedder(self) -> "BaseEmbedder | None":
        """Return the configured embedder, if any."""
        return self._embedder

    def delete(self, ids: list[str]) -> int:
        """Delete documents by IDs.

        Args:
            ids: List of document IDs to delete.

        Returns:
            Number of documents deleted.
        """
        if not ids:
            return 0

        self._store._collection.delete(ids=ids)
        logger.info(f"Deleted {len(ids)} documents from ChromaDB")
        return len(ids)

    def clear(self) -> None:
        """Clear all documents from the collection."""
        self._store.delete_collection()
        logger.info(f"Cleared collection: {self._collection_name}")

    def count(self) -> int:
        """Return the number of documents in the collection."""
        return self._store._collection.count()
