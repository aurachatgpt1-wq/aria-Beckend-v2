"""Embedding models for vector generation."""

from aria.embedding.base import BaseEmbedder
from aria.embedding.ollama import OllamaEmbedder

__all__ = ["BaseEmbedder", "OllamaEmbedder"]
