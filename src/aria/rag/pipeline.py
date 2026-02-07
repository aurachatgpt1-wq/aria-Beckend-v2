"""RAG pipeline for query processing and response generation."""

import json
import logging
import re
import time
from typing import TYPE_CHECKING

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from aria.core.config import settings
from aria.rag.prompts import RAG_SYSTEM_TEMPLATE

if TYPE_CHECKING:
    from aria.embedding.base import BaseEmbedder
    from aria.storage.base import BaseVectorStore

logger = logging.getLogger(__name__)


def _expand_query(query: str) -> str:
    """Expand technical codes into semantic queries for better retrieval.
    
    Recognizes alarm codes (e.g., F3046) and expands them into full queries
    with relevant technical context.
    
    Args:
        query: The original user query.
        
    Returns:
        Expanded query with better semantic content for retrieval.
    """
    # Pattern to detect alarm codes: F followed by digits (e.g., F3046, F2131)
    alarm_pattern = r'\b(F\d{4,}(?:-\d+)?)\b'
    
    # Check if query contains an alarm code
    alarm_matches = re.findall(alarm_pattern, query, re.IGNORECASE)
    
    if alarm_matches:
        alarm_code = alarm_matches[0]
        
        # If query is just the alarm code or very short, expand with technical context
        if len(query.strip()) <= len(alarm_code) + 5:
            # Add relevant technical keywords based on common patterns
            expanded = (
                f"Alarm {alarm_code} Desenfornador torque safety limit motor "
                f"cause remedy. What does this alarm mean? How to fix it?"
            )
            logger.info(f"Expanded query: '{query}' → '{expanded}'")
            return expanded
        # If query contains alarm code but is longer, add semantic context
        elif "torque" not in query.lower() and "desenfornador" not in query.lower():
            expanded = f"{query} torque safety Desenfornador alarm motor"
            logger.info(f"Enhanced query: '{query}' → '{expanded}'")
            return expanded
    
    # If no alarm code, return original query
    return query


class RAGPipeline:
    """RAG pipeline for retrieval-augmented generation.

    Handles:
    - Query embedding and retrieval from vector store
    - Context formatting for LLM
    - Streaming response generation in OpenAI format
    """

    def __init__(
        self,
        vector_store: "BaseVectorStore | None" = None,
        embedder: "BaseEmbedder | None" = None,
    ):
        """Initialize the RAG pipeline.

        Args:
            vector_store: Vector store for document retrieval.
            embedder: Embedder for query vectorization.

        If not provided, defaults are created from settings.
        """
        # LLM configuration
        self.llm = ChatOllama(
            model=settings.OLLAMA_MODEL,
            base_url=settings.OLLAMA_HOST,
            temperature=settings.TEMPERATURE,
            client_kwargs=(
                {
                    "headers": {
                        "Authorization": f"Bearer {settings.OLLAMA_CLOUD_API_KEY.get_secret_value()}"
                    }
                }
                if settings.OLLAMA_CLOUD_API_KEY.get_secret_value()
                else {}
            ),
        )

        self.prompt = ChatPromptTemplate.from_template(RAG_SYSTEM_TEMPLATE)

        # Storage and embedding - lazy initialization if not provided
        self._vector_store = vector_store
        self._embedder = embedder

        logger.info(f"Initialized RAGPipeline with model: {settings.OLLAMA_MODEL}")

    @property
    def vector_store(self) -> "BaseVectorStore":
        """Get vector store, creating default if needed."""
        if self._vector_store is None:
            from aria.storage import ChromaVectorStore

            self._vector_store = ChromaVectorStore(embedder=self.embedder)
            logger.info("Created default ChromaVectorStore")
        return self._vector_store

    @property
    def embedder(self) -> "BaseEmbedder":
        """Get embedder, creating default if needed."""
        if self._embedder is None:
            from aria.embedding import OllamaEmbedder

            self._embedder = OllamaEmbedder()
            logger.info("Created default OllamaEmbedder")
        return self._embedder

    def _format_history(self, messages: list, max_messages: int = 8) -> str:
        """Format message history for the prompt, preserving structure.

        Args:
            messages: List of ChatMessage objects.
            max_messages: Maximum number of messages to include (prevents context overflow).

        Returns:
            Formatted history string with preserved structure.
        """
        # Take only recent messages to avoid token overflow
        recent_messages = messages[-max_messages:-1]  # Exclude last (current question)
        
        if not recent_messages:
            return "No previous conversation history."
        
        history_lines = []
        for msg in recent_messages:
            role = "User" if msg.role == "user" else "Assistant"
            # Preserve line breaks for readability
            content = msg.content.strip()
            
            # Limit length to prevent excessive context
            if len(content) > 500:
                content = content[:500] + "...[truncated]"
            
            history_lines.append(f"{role}: {content}")
        
        return "\n\n".join(history_lines)

    async def aretrieve(self, query: str, k: int | None = None) -> list:
        """Retrieve relevant documents for a query.

        Args:
            query: The search query.
            k: Number of results (defaults to settings.RETRIEVAL_K).

        Returns:
            List of SearchResult objects.
        """
        k = k or settings.RETRIEVAL_K

        # Expand technical codes into semantic queries for better retrieval
        expanded_query = _expand_query(query)

        # Get query embedding
        query_embedding = await self.embedder.aembed_text(expanded_query)

        # Search with MMR for diversity
        results = self.vector_store.search_mmr(
            query_embedding=query_embedding,
            k=k,
            fetch_k=settings.RETRIEVAL_FETCH_K,
            lambda_mult=settings.RETRIEVAL_LAMBDA_MULT,
        )

        return results

    def retrieve(self, query: str, k: int | None = None) -> list:
        """Retrieve relevant documents for a query (sync).

        Args:
            query: The search query.
            k: Number of results (defaults to settings.RETRIEVAL_K).

        Returns:
            List of SearchResult objects.
        """
        k = k or settings.RETRIEVAL_K

        # Expand technical codes into semantic queries for better retrieval
        expanded_query = _expand_query(query)

        # Get query embedding
        query_embedding = self.embedder.embed_text(expanded_query)

        # Search with MMR for diversity
        results = self.vector_store.search_mmr(
            query_embedding=query_embedding,
            k=k,
            fetch_k=settings.RETRIEVAL_FETCH_K,
            lambda_mult=settings.RETRIEVAL_LAMBDA_MULT,
        )

        return results

    async def astream_openai_format(self, messages: list, model_name: str):
        """Stream response in OpenAI-compatible format.

        Handles retrieval, context formatting, and streaming generation.

        Args:
            messages: List of ChatMessage objects (from API schemas).
            model_name: Name of the model for response metadata.

        Yields:
            SSE-formatted chunks in OpenAI format.
        """
        chunk_id = f"chatcmpl-{str(time.time())}"
        created = int(time.time())

        # 1. Extract question and history
        last_message = messages[-1].content
        history_str = self._format_history(messages)

        # 2. Retrieval (MMR via vector store) - adaptive k based on history length
        num_history = len([m for m in messages[:-1]])  # Count history messages
        adaptive_k = min(10, 5 + (num_history // 2))  # Increase k for longer conversations
        results = await self.aretrieve(last_message, k=adaptive_k)

        # 3. Format Context with confidence scores and source attribution
        if results:
            context_str = "\n\n---\n\n".join([
                f"[Source: {r.metadata.get('filename', 'Unknown')} | Relevance: {r.score:.1%}]\n{r.content}"
                for r in results
            ])
            retrieval_confidence = results[0].score if results else 0.0
            
            # Add confidence warning to prompt if relevance is low
            if retrieval_confidence < 0.5:
                context_str = "⚠️ LOW CONFIDENCE: Documents retrieved have low relevance to the query.\n\n" + context_str
            elif retrieval_confidence < 0.6:
                context_str = "⚠️ MODERATE CONFIDENCE: If the answer is not clearly in the documentation below, say so.\n\n" + context_str
        else:
            context_str = "[No relevant documentation found for this query. You MUST respond: 'I don't have this information in the available documentation.']"
            retrieval_confidence = 0.0

        # 4. Create dynamic chain
        chain = self.prompt | self.llm | StrOutputParser()

        # 5. Execute streaming
        async for chunk in chain.astream(
            {"context": context_str, "question": last_message, "history": history_str}
        ):
            data = {
                "id": chunk_id,
                "object": "chat.completion.chunk",
                "created": created,
                "model": model_name,
                "choices": [{"index": 0, "delta": {"content": chunk}, "finish_reason": None}],
            }
            yield f"data: {json.dumps(data)}\n\n"

        # 6. Add sources at the end
        if results:
            sources_text = "\n\nSources:\n" + "\n".join(
                [f"- {r.metadata.get('filename', 'unknown')}" for r in results]
            )
            data = {
                "id": chunk_id,
                "object": "chat.completion.chunk",
                "created": created,
                "model": model_name,
                "choices": [
                    {"index": 0, "delta": {"content": sources_text}, "finish_reason": None}
                ],
            }
            yield f"data: {json.dumps(data)}\n\n"

        yield "data: [DONE]\n\n"

