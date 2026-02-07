"""Recursive character text splitter chunking strategy."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from langchain_text_splitters import RecursiveCharacterTextSplitter

from aria.chunking.base import BaseChunker, Chunk
from aria.core.config import settings

if TYPE_CHECKING:
    from aria.ingestion.loaders.base import RawDocument

logger = logging.getLogger(__name__)


class RecursiveChunker(BaseChunker):
    """Chunker using LangChain's RecursiveCharacterTextSplitter.

    This chunker recursively splits text using a hierarchy of separators,
    trying to keep semantically related text together.

    Separators (in order of preference):
    1. Double newlines (paragraphs)
    2. Single newlines
    3. Spaces
    4. Empty string (character-level)
    """

    def __init__(
        self,
        chunk_size: int | None = None,
        chunk_overlap: int | None = None,
        separators: list[str] | None = None,
    ):
        """Initialize the recursive chunker.

        Args:
            chunk_size: Target chunk size in characters. Defaults to settings.CHUNK_SIZE.
            chunk_overlap: Overlap between chunks. Defaults to settings.CHUNK_OVERLAP.
            separators: Custom separator hierarchy. Defaults to paragraph/line/space/char.
        """
        self._chunk_size = chunk_size or settings.CHUNK_SIZE
        self._chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP
        self._separators = separators or ["\n\n", "\n", " ", ""]

        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=self._chunk_size,
            chunk_overlap=self._chunk_overlap,
            length_function=len,
            separators=self._separators,
            add_start_index=True,
        )

        logger.debug(
            f"Initialized RecursiveChunker: size={self._chunk_size}, overlap={self._chunk_overlap}"
        )

    @property
    def chunk_size(self) -> int:
        """Return the target chunk size in characters."""
        return self._chunk_size

    @property
    def chunk_overlap(self) -> int:
        """Return the overlap between consecutive chunks in characters."""
        return self._chunk_overlap

    def chunk(self, document: "RawDocument") -> list[Chunk]:
        """Split a RawDocument into chunks.

        Args:
            document: The raw document to chunk.

        Returns:
            List of Chunk objects with document metadata preserved.
        """
        return self.chunk_text(document.content, document.metadata)

    def chunk_text(self, text: str, base_metadata: dict | None = None) -> list[Chunk]:
        """Split raw text into chunks.

        Args:
            text: The text content to chunk.
            base_metadata: Optional metadata to attach to all chunks.

        Returns:
            List of Chunk objects.
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for chunking")
            return []

        base_metadata = base_metadata or {}

        # Use LangChain splitter to get text chunks with start indices
        lc_docs = self._splitter.create_documents(
            texts=[text],
            metadatas=[base_metadata],
        )

        chunks = []
        total = len(lc_docs)

        for i, doc in enumerate(lc_docs):
            chunk_metadata = doc.metadata.copy()
            chunk_metadata.update(
                {
                    "chunk_id": i,
                    "chunk_total": total,
                    "chunk_size": len(doc.page_content),
                    "chunk_index": f"{i}/{total}",
                }
            )

            chunks.append(
                Chunk(
                    content=doc.page_content,
                    metadata=chunk_metadata,
                    chunk_id=i,
                    total_chunks=total,
                    start_index=doc.metadata.get("start_index"),
                )
            )

        logger.debug(f"Created {len(chunks)} chunks from text of length {len(text)}")
        return chunks
