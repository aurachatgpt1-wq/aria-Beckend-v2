"""PDF document loader implementation."""

import hashlib
import logging
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Iterator, cast

from aria.ingestion.loaders.base import BaseLoader, RawDocument

logger = logging.getLogger(__name__)

try:
    import fitz  # PyMuPDF
    import pymupdf4llm
except ImportError:
    logger.error("Missing libraries. Run: pip install pymupdf4llm pymupdf")
    sys.exit(1)


class PDFLoader(BaseLoader):
    """Document loader for PDF files.

    Uses PyMuPDF for text extraction with fallback strategies:
    1. Markdown extraction (best for RAG, preserves structure)
    2. Raw text extraction (fallback for problematic PDFs)

    Note: Does not handle scanned/image-only PDFs (OCR not included).
    """

    @property
    def supported_extensions(self) -> list[str]:
        """Return supported PDF extensions."""
        return [".pdf", ".PDF"]

    def load(self, file_path: str) -> RawDocument:
        """Load a PDF document.

        Args:
            file_path: Path to the PDF file.

        Returns:
            RawDocument with extracted text and metadata.

        Raises:
            FileNotFoundError: If file doesn't exist.
            ValueError: If file is not a PDF.
        """
        if not self.validate_file(file_path):
            path = Path(file_path)
            if not path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")
            raise ValueError(f"Unsupported file type: {path.suffix}")

        text, metadata = self._extract_text_and_metadata(file_path)
        clean_text = self._preprocess_text(text)

        if not clean_text:
            logger.warning(f"Empty or unreadable PDF: {file_path}")

        return RawDocument(
            content=clean_text,
            metadata=metadata,
            source=str(file_path),
        )

    def load_directory(
        self,
        dir_path: str,
        recursive: bool = True,
    ) -> Iterator[RawDocument]:
        """Load all PDFs from a directory.

        Args:
            dir_path: Path to directory to scan.
            recursive: Whether to scan subdirectories.

        Yields:
            RawDocument for each PDF found.
        """
        for file_path in self._find_files(dir_path, recursive):
            try:
                yield self.load(str(file_path))
            except Exception as e:
                logger.error(f"Error loading {file_path}: {e}")
                continue

    def _extract_text_and_metadata(self, pdf_path: str) -> tuple[str, dict]:
        """Extract text and metadata from PDF.

        Args:
            pdf_path: Path to the PDF file.

        Returns:
            Tuple of (extracted_text, metadata_dict).
        """
        doc = fitz.open(pdf_path)
        file_stats = Path(pdf_path).stat()

        # Calculate file hash for deduplication
        with open(pdf_path, "rb") as f:
            file_hash = hashlib.md5(f.read()).hexdigest()

        metadata = {
            "source": str(pdf_path),
            "filename": Path(pdf_path).name,
            "file_hash": file_hash,
            "file_id": file_hash[:12],
            "file_size_bytes": file_stats.st_size,
            "total_pages": len(doc),
            "created_date": datetime.fromtimestamp(file_stats.st_ctime).isoformat(),
            "processing_date": datetime.now().isoformat(),
            "document_type": "pdf",
        }

        # Strategy 1: Markdown extraction (best for RAG)
        text = ""
        try:
            logger.debug(f"Attempting markdown extraction for {pdf_path}")
            text = cast(str, pymupdf4llm.to_markdown(pdf_path))
        except Exception as e:
            logger.warning(f"Markdown extraction failed for {pdf_path}: {e}")

        # Strategy 2: Raw text fallback
        if not text or len(text.strip()) < 50:
            logger.debug(f"Falling back to raw text extraction for {pdf_path}")
            text = ""
            for page in doc:
                text += cast(str, page.get_text())

        doc.close()

        # Check for scanned/image PDFs
        if not text.strip():
            logger.warning(f"No text extracted from {pdf_path} - may be scanned/image PDF")

        return text, metadata

    def _preprocess_text(self, text: str) -> str:
        """Clean and preprocess extracted text.

        Args:
            text: Raw extracted text.

        Returns:
            Cleaned text.
        """
        # Remove control characters
        text = re.sub(r"[\x00-\x1F\x7F-\x9F]", "", text)
        return text.strip()
