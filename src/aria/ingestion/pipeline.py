"""Ingestion pipeline orchestrator."""

import logging
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from aria.chunking.base import BaseChunker
    from aria.embedding.base import BaseEmbedder
    from aria.ingestion.loaders.base import BaseLoader
    from aria.storage.base import BaseVectorStore

logger = logging.getLogger(__name__)


@dataclass
class IngestionStats:
    """Statistics from an ingestion run.

    Attributes:
        files_processed: Number of files successfully processed.
        files_failed: Number of files that failed to process.
        chunks_created: Total number of chunks created.
        chunks_stored: Total number of chunks stored in vector DB.
        errors: List of error details for failed files.
    """

    files_processed: int = 0
    files_failed: int = 0
    chunks_created: int = 0
    chunks_stored: int = 0
    errors: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "files_processed": self.files_processed,
            "files_failed": self.files_failed,
            "chunks_created": self.chunks_created,
            "chunks_stored": self.chunks_stored,
            "errors": self.errors,
            "success_rate": (
                self.files_processed / (self.files_processed + self.files_failed)
                if (self.files_processed + self.files_failed) > 0
                else 0.0
            ),
        }


class IngestionPipeline:
    """Orchestrates the document ingestion flow.

    The pipeline follows these stages:
    1. Load: Extract text and metadata from files
    2. Chunk: Split documents into smaller pieces
    3. Embed: Generate vector embeddings
    4. Store: Save to vector database

    Example:
        ```python
        from aria.ingestion.pipeline import IngestionPipeline
        from aria.ingestion.loaders import PDFLoader
        from aria.chunking import RecursiveChunker
        from aria.embedding import OllamaEmbedder
        from aria.storage import ChromaVectorStore

        pipeline = IngestionPipeline(
            loader=PDFLoader(),
            chunker=RecursiveChunker(),
            embedder=OllamaEmbedder(),
            vector_store=ChromaVectorStore(),
        )

        # Ingest a single file
        stats = pipeline.ingest_file("document.pdf")

        # Ingest a directory
        stats = pipeline.ingest_directory("./documents/")
        ```
    """

    def __init__(
        self,
        loader: "BaseLoader",
        chunker: "BaseChunker",
        embedder: "BaseEmbedder",
        vector_store: "BaseVectorStore",
    ):
        """Initialize the ingestion pipeline.

        Args:
            loader: Document loader for extracting text.
            chunker: Text chunker for splitting documents.
            embedder: Embedding model for vector generation.
            vector_store: Vector database for storage.
        """
        self.loader = loader
        self.chunker = chunker
        self.embedder = embedder
        self.vector_store = vector_store

        logger.info(
            f"Initialized IngestionPipeline: "
            f"loader={type(loader).__name__}, "
            f"chunker={type(chunker).__name__}, "
            f"embedder={embedder.model_name}, "
            f"store={type(vector_store).__name__}"
        )

    def ingest_file(self, file_path: str) -> IngestionStats:
        """Ingest a single file through the pipeline.

        Args:
            file_path: Path to the file to ingest.

        Returns:
            IngestionStats with processing results.
        """
        stats = IngestionStats()

        try:
            # 1. Load
            logger.info(f"Loading: {file_path}")
            document = self.loader.load(file_path)

            if document.is_empty:
                logger.warning(f"Empty document: {file_path}")
                stats.files_failed += 1
                stats.errors.append(
                    {
                        "source": file_path,
                        "error": "Empty or unreadable document",
                    }
                )
                return stats

            # 2. Chunk
            logger.info(f"Chunking: {file_path}")
            chunks = self.chunker.chunk(document)
            stats.chunks_created = len(chunks)

            if not chunks:
                logger.warning(f"No chunks created from: {file_path}")
                stats.files_failed += 1
                stats.errors.append(
                    {
                        "source": file_path,
                        "error": "No chunks created",
                    }
                )
                return stats

            # 3. Embed
            logger.info(f"Embedding {len(chunks)} chunks from: {file_path}")
            texts = [chunk.content for chunk in chunks]
            embeddings = self.embedder.embed_batch(texts)

            # 4. Store
            logger.info(f"Storing {len(chunks)} chunks from: {file_path}")
            ids = self.vector_store.add_chunks(chunks, embeddings)
            stats.chunks_stored = len(ids)

            stats.files_processed += 1
            logger.info(
                f"Successfully ingested {file_path}: "
                f"{stats.chunks_created} chunks created, {stats.chunks_stored} stored"
            )

        except Exception as e:
            logger.error(f"Error ingesting {file_path}: {e}")
            stats.files_failed += 1
            stats.errors.append(
                {
                    "source": file_path,
                    "error": str(e),
                }
            )

        return stats

    async def aingest_file(self, file_path: str) -> IngestionStats:
        """Async ingest a single file through the pipeline.

        Args:
            file_path: Path to the file to ingest.

        Returns:
            IngestionStats with processing results.
        """
        stats = IngestionStats()

        try:
            # 1. Load (sync - file I/O)
            logger.info(f"Loading: {file_path}")
            document = self.loader.load(file_path)

            if document.is_empty:
                logger.warning(f"Empty document: {file_path}")
                stats.files_failed += 1
                stats.errors.append(
                    {
                        "source": file_path,
                        "error": "Empty or unreadable document",
                    }
                )
                return stats

            # 2. Chunk (sync - CPU bound)
            logger.info(f"Chunking: {file_path}")
            chunks = self.chunker.chunk(document)
            stats.chunks_created = len(chunks)

            if not chunks:
                logger.warning(f"No chunks created from: {file_path}")
                stats.files_failed += 1
                stats.errors.append(
                    {
                        "source": file_path,
                        "error": "No chunks created",
                    }
                )
                return stats

            # 3. Embed (async - network I/O)
            logger.info(f"Embedding {len(chunks)} chunks from: {file_path}")
            texts = [chunk.content for chunk in chunks]
            embeddings = await self.embedder.aembed_batch(texts)

            # 4. Store (sync - but fast)
            logger.info(f"Storing {len(chunks)} chunks from: {file_path}")
            ids = self.vector_store.add_chunks(chunks, embeddings)
            stats.chunks_stored = len(ids)

            stats.files_processed += 1
            logger.info(
                f"Successfully ingested {file_path}: "
                f"{stats.chunks_created} chunks created, {stats.chunks_stored} stored"
            )

        except Exception as e:
            logger.error(f"Error ingesting {file_path}: {e}")
            stats.files_failed += 1
            stats.errors.append(
                {
                    "source": file_path,
                    "error": str(e),
                }
            )

        return stats

    def ingest_directory(
        self,
        dir_path: str,
        recursive: bool = True,
    ) -> IngestionStats:
        """Ingest all supported files from a directory.

        Args:
            dir_path: Path to the directory to ingest.
            recursive: Whether to scan subdirectories.

        Returns:
            Aggregated IngestionStats for all files.
        """
        total_stats = IngestionStats()

        logger.info(f"Starting directory ingestion: {dir_path} (recursive={recursive})")

        for document in self.loader.load_directory(dir_path, recursive):
            try:
                # Already loaded, just chunk/embed/store
                if document.is_empty:
                    logger.warning(f"Empty document: {document.source}")
                    total_stats.files_failed += 1
                    total_stats.errors.append(
                        {
                            "source": document.source,
                            "error": "Empty or unreadable document",
                        }
                    )
                    continue

                # Chunk
                chunks = self.chunker.chunk(document)
                total_stats.chunks_created += len(chunks)

                if not chunks:
                    logger.warning(f"No chunks from: {document.source}")
                    total_stats.files_failed += 1
                    total_stats.errors.append(
                        {
                            "source": document.source,
                            "error": "No chunks created",
                        }
                    )
                    continue

                # Embed
                texts = [chunk.content for chunk in chunks]
                embeddings = self.embedder.embed_batch(texts)

                # Store
                ids = self.vector_store.add_chunks(chunks, embeddings)
                total_stats.chunks_stored += len(ids)
                total_stats.files_processed += 1

                logger.info(f"Ingested {document.source}: {len(chunks)} chunks")

            except Exception as e:
                logger.error(f"Error processing {document.source}: {e}")
                total_stats.files_failed += 1
                total_stats.errors.append(
                    {
                        "source": document.source,
                        "error": str(e),
                    }
                )

        logger.info(
            f"Directory ingestion complete: "
            f"{total_stats.files_processed} files, "
            f"{total_stats.chunks_stored} chunks stored, "
            f"{total_stats.files_failed} failures"
        )

        return total_stats


def create_default_pipeline() -> IngestionPipeline:
    """Create a pipeline with default components from settings.

    Returns:
        Configured IngestionPipeline ready for use.
    """
    from aria.chunking import RecursiveChunker
    from aria.embedding import OllamaEmbedder
    from aria.ingestion.loaders import PDFLoader
    from aria.storage import ChromaVectorStore

    embedder = OllamaEmbedder()

    return IngestionPipeline(
        loader=PDFLoader(),
        chunker=RecursiveChunker(),
        embedder=embedder,
        vector_store=ChromaVectorStore(embedder=embedder),
    )
