"""Text utility functions."""

import re
from typing import List


def clean_text(text: str) -> str:
    """
    Clean text by removing control characters and extra whitespace.

    Args:
        text: Input text

    Returns:
        Cleaned text
    """
    # Remove control characters
    text = re.sub(r"[\x00-\x1F\x7F-\x9F]", "", text)

    # Remove extra whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to maximum length.

    Args:
        text: Input text
        max_length: Maximum length
        suffix: Suffix to append if truncated

    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text

    return text[: max_length - len(suffix)] + suffix


def extract_keywords(text: str, min_length: int = 3) -> List[str]:
    """
    Extract potential keywords from text.

    Args:
        text: Input text
        min_length: Minimum keyword length

    Returns:
        List of keywords
    """
    # Simple keyword extraction (lowercase, alphanumeric only)
    words = re.findall(r"\b\w+\b", text.lower())

    # Filter by length and remove common stop words
    stop_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for"}
    keywords = [w for w in words if len(w) >= min_length and w not in stop_words]

    return list(set(keywords))


def count_tokens(text: str) -> int:
    """
    Estimate token count (rough approximation).

    Args:
        text: Input text

    Returns:
        Estimated token count
    """
    # Rough estimate: 1 token ≈ 4 characters
    return len(text) // 4


def normalize_whitespace(text: str) -> str:
    """
    Normalize whitespace in text.

    Args:
        text: Input text

    Returns:
        Text with normalized whitespace
    """
    # Replace multiple spaces with single space
    text = re.sub(r" +", " ", text)

    # Replace multiple newlines with double newline
    text = re.sub(r"\n\n+", "\n\n", text)

    return text.strip()
