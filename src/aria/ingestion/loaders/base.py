"""Base loader abstract class and data models."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator


@dataclass
class RawDocument:
    """A raw document before chunking.

    Attributes:
        content: The full text content extracted from the document.
        metadata: Document-level metadata (source, filename, page count, etc.).
        source: Original file path or URI.
    """

    content: str
    metadata: dict = field(default_factory=dict)
    source: str = ""

    @property
    def is_empty(self) -> bool:
        """Check if document has no content."""
        return not self.content or not self.content.strip()

    @property
    def char_count(self) -> int:
        """Return character count of content."""
        return len(self.content)

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "content": self.content,
            "metadata": self.metadata,
            "source": self.source,
            "char_count": self.char_count,
        }


class BaseLoader(ABC):
    """Abstract base class for document loaders.

    Loaders are responsible for extracting text and metadata from
    various file formats (PDF, DOCX, MD, etc.).
    """

    @property
    @abstractmethod
    def supported_extensions(self) -> list[str]:
        """Return list of supported file extensions (e.g., ['.pdf', '.PDF'])."""
        ...

    @abstractmethod
    def load(self, file_path: str) -> RawDocument:
        """Load a single document from file.

        Args:
            file_path: Path to the file to load.

        Returns:
            RawDocument with extracted text and metadata.

        Raises:
            FileNotFoundError: If file doesn't exist.
            ValueError: If file type is not supported.
        """
        ...

    @abstractmethod
    def load_directory(
        self,
        dir_path: str,
        recursive: bool = True,
    ) -> Iterator[RawDocument]:
        """Load all supported documents from a directory.

        Args:
            dir_path: Path to directory to scan.
            recursive: Whether to scan subdirectories.

        Yields:
            RawDocument for each supported file found.
        """
        ...

    def validate_file(self, file_path: str) -> bool:
        """Validate file exists and has supported extension.

        Args:
            file_path: Path to validate.

        Returns:
            True if valid, False otherwise.
        """
        path = Path(file_path)
        return path.exists() and path.suffix.lower() in [
            ext.lower() for ext in self.supported_extensions
        ]

    def _find_files(
        self,
        dir_path: str,
        recursive: bool = True,
    ) -> Iterator[Path]:
        """Find all supported files in directory.

        Args:
            dir_path: Directory to search.
            recursive: Whether to search subdirectories.

        Yields:
            Path objects for each supported file.
        """
        dir_path_obj = Path(dir_path)
        if not dir_path_obj.is_dir():
            raise NotADirectoryError(f"Not a directory: {dir_path}")

        extensions = {ext.lower() for ext in self.supported_extensions}
        pattern = "**/*" if recursive else "*"

        for path in dir_path_obj.glob(pattern):
            if path.is_file() and path.suffix.lower() in extensions:
                yield path
