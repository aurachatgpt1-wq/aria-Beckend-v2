"""RAG pipeline for retrieval-augmented generation."""

from aria.rag.pipeline import RAGPipeline
from aria.rag.prompts import RAG_SYSTEM_TEMPLATE

__all__ = ["RAGPipeline", "RAG_SYSTEM_TEMPLATE"]
