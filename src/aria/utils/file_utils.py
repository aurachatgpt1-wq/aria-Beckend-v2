"""File utility functions."""

import hashlib
from pathlib import Path
from typing import Optional


def calculate_file_hash(file_path: str, algorithm: str = "md5") -> str:
    """
    Calculate hash of a file.

    Args:
        file_path: Path to file
        algorithm: Hash algorithm (md5, sha256, etc.)

    Returns:
        Hexadecimal hash string
    """
    hash_func = getattr(hashlib, algorithm)()

    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_func.update(chunk)

    return hash_func.hexdigest()


def get_file_extension(file_path: str) -> str:
    """
    Get file extension in lowercase.

    Args:
        file_path: Path to file

    Returns:
        File extension including dot (e.g., '.pdf')
    """
    return Path(file_path).suffix.lower()


def ensure_directory(directory: str) -> Path:
    """
    Ensure directory exists, create if it doesn't.

    Args:
        directory: Directory path

    Returns:
        Path object
    """
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_file_size(file_path: str) -> int:
    """
    Get file size in bytes.

    Args:
        file_path: Path to file

    Returns:
        File size in bytes
    """
    return Path(file_path).stat().st_size


def is_valid_file(file_path: str, allowed_extensions: Optional[list] = None) -> bool:
    """
    Check if file exists and has allowed extension.

    Args:
        file_path: Path to file
        allowed_extensions: List of allowed extensions (e.g., ['.pdf', '.txt'])

    Returns:
        True if valid, False otherwise
    """
    path = Path(file_path)

    if not path.exists() or not path.is_file():
        return False

    if allowed_extensions:
        return path.suffix.lower() in allowed_extensions

    return True
