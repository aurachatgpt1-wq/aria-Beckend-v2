"""RAG pipeline for query processing and response generation."""

import asyncio
import json
import logging
import re
import time
from typing import TYPE_CHECKING

from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from aria.core.config import settings
from aria.rag.prompts import RAG_SYSTEM_TEMPLATE

if TYPE_CHECKING:
    from aria.embedding.base import BaseEmbedder
    from aria.storage.base import BaseVectorStore

logger = logging.getLogger(__name__)


def _expand_query(query: str) -> str:
    """Keep the original query - no expansion for alarm codes.
    
    Each alarm code is unique and needs exact matching.
    Expansion was causing wrong retrievals (e.g., F3046 torque alarm 
    getting confused with F2003 e-stop alarm).
    
    Args:
        query: The original user query.
        
    Returns:
        The original query unchanged.
    """
    # NO expansion - let semantic search find the exact alarm code
    return query


def _extract_alarm_code(query: str) -> str | None:
    """Extract alarm code from query if present.
    
    Args:
        query: User query.
        
    Returns:
        Alarm code (e.g., 'F3046') or None if not found.
    """
    # Pattern to detect alarm codes: F followed by digits
    alarm_pattern = r'\b(F\d{3,})\b'
    match = re.search(alarm_pattern, query, re.IGNORECASE)
    if match:
        return match.group(1).upper()
    return None


def _get_alarm_zone(alarm_code: str) -> str | None:
    """Get the machine zone from the alarm code range.
    
    Alarm code ranges:
    - F0xx: General / Emergency / Safety
    - F10xx: Enfornador (loader)
    - F11xx: Enfornador belts/communication
    - F20xx: Forno (oven) - safety/e-stop/communication
    - F21xx: Forno - burners/temperature
    - F22xx-F29xx: Forno - chains/lubrication/sensors
    - F30xx: Desenfornador (unloader)
    - F31xx: Desenfornador communication
    - F50xx: General motors
    """
    if not alarm_code:
        return None
    
    # Extract numeric part
    num_match = re.search(r'F(\d+)', alarm_code, re.IGNORECASE)
    if not num_match:
        return None
    
    num = int(num_match.group(1))
    
    if num < 100:
        return "general safety emergency"
    elif num < 1100:
        return "enfornador"
    elif num < 1200:
        return "enfornador belts communication"
    elif num < 2100:
        return "forno oven safety"
    elif num < 2200:
        return "forno oven burner temperature"
    elif num < 3000:
        return "forno oven chains lubrication sensors"
    elif num < 3100:
        return "desenfornador unloader"
    elif num < 3200:
        return "desenfornador communication"
    elif num >= 5000:
        return "general motors"
    return None


def _get_alarm_type_query(query: str, alarm_code: str | None) -> str | None:
    """Generate a contextual query based on alarm type keywords.
    
    This helps retrieve HOW-TO procedural documents for the type of alarm.
    """
    query_lower = query.lower()
    
    # Map keywords/patterns to procedural search queries
    type_queries = {
        "torque": "come controllare motore coppia ostruzione meccanica inverter",
        "torqu": "come controllare motore coppia ostruzione meccanica inverter",
        "coppia": "come controllare motore coppia ostruzione meccanica inverter",
        "overload": "come controllare motore coppia ostruzione meccanica inverter",
        "sovraccarico": "come controllare motore coppia ostruzione meccanica inverter",
        "temperatur": "come controllare temperatura termocoppia bruciatore sovratemperatura",
        "sobretemperatura": "come controllare temperatura termocoppia bruciatore sovratemperatura",
        "queimador": "come controllare bruciatore accensione gas fiamma ventilatore",
        "burner": "come controllare bruciatore accensione gas fiamma ventilatore",
        "bruciatore": "come controllare bruciatore accensione gas fiamma ventilatore",
        "comunicação": "come controllare comunicazione PROFINET inverter cablaggio ethernet",
        "communication": "come controllare comunicazione PROFINET inverter cablaggio ethernet",
        "comunicazione": "come controllare comunicazione PROFINET inverter cablaggio ethernet",
        "profinet": "come controllare comunicazione PROFINET inverter cablaggio ethernet",
        "io-link": "come controllare comunicazione PROFINET inverter cablaggio ethernet",
        "e-stop": "come controllare pulsante emergenza e-stop rilascio contatto",
        "emergência": "come controllare pulsante emergenza e-stop rilascio contatto",
        "emergenza": "come controllare pulsante emergenza e-stop rilascio contatto",
        "paragem": "come controllare pulsante emergenza e-stop rilascio contatto",
        "porta": "come controllare porta interblocco sensore sicurezza",
        "door": "come controllare porta interblocco sensore sicurezza",
        "posição": "come controllare posizione timeout sensore finecorsa encoder",
        "position": "come controllare posizione timeout sensore finecorsa encoder",
        "timeout": "come controllare posizione timeout sensore finecorsa encoder",
        "tempo limite": "come controllare posizione timeout sensore finecorsa encoder",
        "corrente": "come controllare catena tensione lubrificazione pressione",
        "cadeia": "come controllare catena tensione lubrificazione pressione",
        "catena": "come controllare catena tensione lubrificazione pressione",
        "chain": "come controllare catena tensione lubrificazione pressione",
        "disjuntor": "come controllare interruttore disjuntor scattato sovracorrente cortocircuito",
        "circuit breaker": "come controllare interruttore disjuntor scattato sovracorrente cortocircuito",
        "interruttore": "come controllare interruttore disjuntor scattato sovracorrente cortocircuito",
        "limit switch": "come controllare posizione finecorsa sensore limite",
        "limit": "come controllare posizione finecorsa sensore limite",
        "limite": "come controllare posizione finecorsa sensore limite",
    }
    
    for keyword, type_query in type_queries.items():
        if keyword in query_lower:
            return type_query
    
    # If alarm code but no keyword match, try based on alarm range
    if alarm_code:
        num_match = re.search(r'F(\d+)', alarm_code, re.IGNORECASE)
        if num_match:
            num = int(num_match.group(1))
            # F*046, F*047, F*048, etc. (torque alarms typically end in 46-54)
            last_digits = num % 100
            if 44 <= last_digits <= 54:
                return "come controllare motore coppia ostruzione meccanica inverter"
            elif last_digits in (1, 2, 3, 4, 5, 6):
                return "come controllare pulsante emergenza e-stop rilascio contatto sicurezza"
            elif 11 <= last_digits <= 16:
                return "come controllare pulsante emergenza e-stop porta sensore sicurezza"
            elif 21 <= last_digits <= 31:
                return "come controllare comunicazione PROFINET inverter cablaggio ethernet"
    
    return None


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
        self._current_model = settings.OLLAMA_MODEL
        self._init_llm(self._current_model)

        self.prompt = ChatPromptTemplate.from_template(RAG_SYSTEM_TEMPLATE)

        # Storage and embedding - lazy initialization if not provided
        self._vector_store = vector_store
        self._embedder = embedder

        logger.info(f"Initialized RAGPipeline with model: {self._current_model}")

    def _init_llm(self, model_name: str):
        """Initialize or re-initialize the LLM with the given model name.
        
        Args:
            model_name: Ollama model identifier (e.g. 'qwen3-vl:235b-cloud').
        """
        llm_kwargs = {
            "model": model_name,
            "base_url": settings.OLLAMA_HOST,
            "temperature": settings.TEMPERATURE,
        }
        
        # Add cloud auth if configured
        if settings.OLLAMA_CLOUD_API_KEY.get_secret_value():
            llm_kwargs["client_kwargs"] = {
                "headers": {
                    "Authorization": f"Bearer {settings.OLLAMA_CLOUD_API_KEY.get_secret_value()}"
                }
            }
        
        # Qwen3: enable thinking mode, limit output length
        if "qwen3" in model_name.lower():
            llm_kwargs["extra_body"] = {"options": {"num_predict": 4096}}
            llm_kwargs["reasoning"] = True
        
        self.llm = ChatOllama(**llm_kwargs)
        self._current_model = model_name

    def switch_model(self, model_name: str) -> str:
        """Hot-swap the LLM model at runtime without restarting.
        
        Args:
            model_name: New Ollama model identifier.
            
        Returns:
            The previous model name.
        """
        old_model = self._current_model
        if model_name == old_model:
            logger.info(f"Model already set to {model_name}, no change needed")
            return old_model
        
        logger.info(f"Hot-swapping model: {old_model} → {model_name}")
        self._init_llm(model_name)
        logger.info(f"Model switched successfully: {model_name}")
        return old_model

    @property
    def current_model(self) -> str:
        """Return the currently active model name."""
        return self._current_model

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

    def _format_history(self, messages: list, max_messages: int = 30) -> str:
        """Format message history for the prompt, preserving structure.

        Args:
            messages: List of ChatMessage objects.
            max_messages: Maximum number of messages to include (increased for better context).

        Returns:
            Formatted history string with preserved structure.
        """
        # Take recent messages (exclude last which is the current question)
        recent_messages = messages[-max_messages:-1]
        
        if not recent_messages:
            return "No previous conversation history."
        
        history_lines = []
        for msg in recent_messages:
            role = "User" if msg.role == "user" else "Assistant"
            content = msg.content.strip()
            
            # Strip <think>...</think> blocks from assistant messages
            # so the model only sees the actual response, not internal reasoning
            if role == "Assistant" and "<think>" in content:
                import re
                content = re.sub(r'<think>.*?</think>\s*', '', content, flags=re.DOTALL).strip()
            
            # Truncate very long messages but keep enough for context
            if len(content) > 1500:
                content = content[:1500] + "...[truncated]"
            
            history_lines.append(f"{role}: {content}")
        
        return "\n\n".join(history_lines)

    def _detect_conversation_language(self, messages: list) -> str:
        """Detect the language from the first substantive user message.
        
        Scans user messages from oldest to newest, skipping very short ones
        (like 'a', 'ok', 'si') to find the original language the user started with.
        
        Args:
            messages: List of ChatMessage objects.
            
        Returns:
            Detected language name (e.g., 'English', 'Italian', 'Portuguese').
        """
        # Common short replies that don't indicate language
        SHORT_REPLIES = {
            'a', 'b', 'c', 'd', 'ok', 'si', 'no', 'yes', 'done', 'fatto',
            'avanti', 'continua', 'prosegui', 'next', 'sim', 'nao', 'não',
        }
        
        # Language detection keywords
        LANG_SIGNALS = {
            'English': [
                'i have', 'fault', 'alarm', 'error', 'problem', 'issue', 'check',
                'the', 'is', 'are', 'was', 'what', 'how', 'why', 'when', 'where',
                'can', 'could', 'should', 'would', 'please', 'help', 'need',
            ],
            'Italian': [
                'ho un', 'allarme', 'errore', 'problema', 'come', 'cosa', 'perché',
                'quando', 'dove', 'posso', 'puoi', 'vorrei', 'devo', 'sono',
                'abbiamo', 'della', 'nella', 'questa', 'questo', 'anche',
            ],
            'Portuguese': [
                'tenho', 'falha', 'alarme', 'erro', 'problema', 'como', 'porque',
                'quando', 'onde', 'posso', 'preciso', 'estou', 'temos', 'esta',
                'nesta', 'desta', 'também', 'qual',
            ],
        }
        
        # Find first substantive user message
        for msg in messages:
            if msg.role != 'user':
                continue
            text = msg.content.strip().lower()
            if text in SHORT_REPLIES or len(text) <= 3:
                continue
            
            # Score each language
            scores = {}
            for lang, keywords in LANG_SIGNALS.items():
                scores[lang] = sum(1 for kw in keywords if kw in text)
            
            best_lang = max(scores, key=scores.get)
            if scores[best_lang] > 0:
                logger.info(f"Detected conversation language: {best_lang} (from: '{text[:50]}')")
                return best_lang
        
        # Default to Italian if no clear signal
        return 'Italian'

    async def aretrieve(self, query: str, k: int | None = None) -> list:
        """Retrieve relevant documents using multi-query strategy.
        
        Uses three-layer retrieval for maximum context:
        1. KEYWORD: Exact alarm code match (highest priority)
        2. CONTEXTUAL: Zone/type-specific procedural knowledge  
        3. SEMANTIC: General semantic search for remaining context

        Args:
            query: The search query.
            k: Number of results (defaults to settings.RETRIEVAL_K).

        Returns:
            List of SearchResult objects.
        """
        k = k or settings.RETRIEVAL_K
        # Lean budget: enough context without overwhelming the LLM
        total_budget = min(k + 2, 8)
        results = []
        seen_ids = set()
        
        # 1. KEYWORD: Exact alarm code match (priority 1)
        alarm_code = _extract_alarm_code(query)
        if alarm_code:
            logger.info(f"Detected alarm code: {alarm_code} - multi-query retrieval")
            # Retry keyword search up to 2 times on failure
            keyword_results = []
            for _attempt in range(2):
                keyword_results = self.vector_store.search_by_keyword(alarm_code, k=k)
                if keyword_results:
                    break
                logger.warning(f"Keyword search attempt {_attempt+1} returned 0 results for {alarm_code}, retrying...")
            for r in keyword_results:
                if r.id not in seen_ids:
                    results.append(r)
                    seen_ids.add(r.id)
            
            # 2. PARALLEL embeddings: contextual + zone + semantic at once
            type_query = _get_alarm_type_query(query, alarm_code)
            zone = _get_alarm_zone(alarm_code)
            
            embed_tasks = []
            embed_labels = []
            
            # Always embed the user query (needed for semantic)
            embed_tasks.append(self.embedder.aembed_text(query))
            embed_labels.append('semantic')
            
            if type_query:
                embed_tasks.append(self.embedder.aembed_text(type_query))
                embed_labels.append('type')
            
            if zone:
                embed_tasks.append(self.embedder.aembed_text(f"{zone} procedure diagnostica"))
                embed_labels.append('zone')
            
            # Run all embeddings in parallel
            embeddings = await asyncio.gather(*embed_tasks, return_exceptions=True)
            embed_map = {}
            for label, emb in zip(embed_labels, embeddings):
                if not isinstance(emb, Exception):
                    embed_map[label] = emb
                else:
                    logger.warning(f"{label} embedding failed: {emb}")
            
            # Use contextual results
            if 'type' in embed_map and len(results) < total_budget:
                type_results = self.vector_store.search_mmr(
                    query_embedding=embed_map['type'],
                    k=4,
                    fetch_k=30,
                    lambda_mult=0.85,
                )
                added = 0
                for r in type_results:
                    if r.id not in seen_ids and len(results) < total_budget:
                        results.append(r)
                        seen_ids.add(r.id)
                        added += 1
                logger.info(f"Contextual search added {added} results")
            
            # Use zone results
            if 'zone' in embed_map and len(results) < total_budget:
                zone_results = self.vector_store.search_mmr(
                    query_embedding=embed_map['zone'],
                    k=3,
                    fetch_k=20,
                    lambda_mult=0.8,
                )
                for r in zone_results:
                    if r.id not in seen_ids and len(results) < total_budget:
                        results.append(r)
                        seen_ids.add(r.id)
            
            # Use semantic results
            if 'semantic' in embed_map and len(results) < total_budget:
                remaining = total_budget - len(results)
                semantic_results = self.vector_store.search_mmr(
                    query_embedding=embed_map['semantic'],
                    k=remaining + 5,
                    fetch_k=settings.RETRIEVAL_FETCH_K,
                    lambda_mult=settings.RETRIEVAL_LAMBDA_MULT,
                )
                for r in semantic_results:
                    if r.id not in seen_ids and len(results) < total_budget:
                        results.append(r)
                        seen_ids.add(r.id)
        else:
            # No alarm code — just semantic search
            try:
                query_embedding = await self.embedder.aembed_text(query)
                semantic_results = self.vector_store.search_mmr(
                    query_embedding=query_embedding,
                    k=total_budget + 5,
                    fetch_k=settings.RETRIEVAL_FETCH_K,
                    lambda_mult=settings.RETRIEVAL_LAMBDA_MULT,
                )
                for r in semantic_results:
                    if r.id not in seen_ids and len(results) < total_budget:
                        results.append(r)
                        seen_ids.add(r.id)
            except Exception as e:
                logger.warning(f"Semantic search failed: {e}")

        logger.info(f"Total retrieval: {len(results)} documents for query '{query[:60]}'")
        return results

    def retrieve(self, query: str, k: int | None = None) -> list:
        """Retrieve relevant documents using multi-query strategy (sync).
        
        Uses three-layer retrieval for maximum context.

        Args:
            query: The search query.
            k: Number of results (defaults to settings.RETRIEVAL_K).

        Returns:
            List of SearchResult objects.
        """
        k = k or settings.RETRIEVAL_K
        total_budget = min(k + 4, 12)
        results = []
        seen_ids = set()
        
        # 1. KEYWORD: Exact alarm code match
        alarm_code = _extract_alarm_code(query)
        if alarm_code:
            logger.info(f"Detected alarm code: {alarm_code} - multi-query retrieval (sync)")
            keyword_results = []
            for _attempt in range(2):
                keyword_results = self.vector_store.search_by_keyword(alarm_code, k=k)
                if keyword_results:
                    break
                logger.warning(f"Keyword search attempt {_attempt+1} returned 0 results for {alarm_code}, retrying...")
            for r in keyword_results:
                if r.id not in seen_ids:
                    results.append(r)
                    seen_ids.add(r.id)
            
            # 2. CONTEXTUAL: Type-specific procedural knowledge
            type_query = _get_alarm_type_query(query, alarm_code)
            if type_query and len(results) < total_budget:
                type_embedding = self.embedder.embed_text(type_query)
                type_results = self.vector_store.search_mmr(
                    query_embedding=type_embedding,
                    k=4,
                    fetch_k=30,
                    lambda_mult=0.85,
                )
                for r in type_results:
                    if r.id not in seen_ids and len(results) < total_budget:
                        results.append(r)
                        seen_ids.add(r.id)
            
            # 3. ZONE: Zone-specific info
            zone = _get_alarm_zone(alarm_code)
            if zone and len(results) < total_budget:
                zone_embedding = self.embedder.embed_text(f"{zone} procedure diagnostica")
                zone_results = self.vector_store.search_mmr(
                    query_embedding=zone_embedding,
                    k=3,
                    fetch_k=20,
                    lambda_mult=0.8,
                )
                for r in zone_results:
                    if r.id not in seen_ids and len(results) < total_budget:
                        results.append(r)
                        seen_ids.add(r.id)
        
        # 4. SEMANTIC: Fill remaining budget
        if len(results) < total_budget:
            remaining = total_budget - len(results)
            query_embedding = self.embedder.embed_text(query)
            semantic_results = self.vector_store.search_mmr(
                query_embedding=query_embedding,
                k=remaining + 5,
                fetch_k=settings.RETRIEVAL_FETCH_K,
                lambda_mult=settings.RETRIEVAL_LAMBDA_MULT,
            )
            
            for r in semantic_results:
                if r.id not in seen_ids and len(results) < total_budget:
                    results.append(r)
                    seen_ids.add(r.id)

        logger.info(f"Total retrieval: {len(results)} documents for query '{query[:60]}'")
        return results

    async def astream_openai_format(self, messages: list, model_name: str, *, session_id: str = "default", conversation_state: str = ""):
        """Stream response in OpenAI-compatible format.

        Handles retrieval, context formatting, alarm classification,
        HMI map injection, and streaming generation.

        Args:
            messages: List of ChatMessage objects (from API schemas).
            model_name: Name of the model for response metadata.
            session_id: Session ID for state tracking.
            conversation_state: Pre-formatted conversation state string.

        Yields:
            SSE-formatted chunks in OpenAI format.
        """
        chunk_id = f"chatcmpl-{str(time.time())}"
        created = int(time.time())

        # 1. Extract question and history
        last_message = messages[-1].content
        history_str = self._format_history(messages)
        
        # Detect language from the FIRST user message in the conversation
        # This ensures language persists even when user replies with short answers like "a", "ok"
        detected_language = self._detect_conversation_language(messages)

        # 2. Retrieval (MMR via vector store) - lean context
        results = await self.aretrieve(last_message)

        # 3. Format Context with confidence scores and source attribution
        if results:
            # Check if we have exact alarm code matches
            alarm_code = _extract_alarm_code(last_message)
            has_exact_match = any(
                r.metadata.get('alarm_code') == alarm_code or
                (alarm_code and alarm_code in r.content)
                for r in results
            ) if alarm_code else False
            
            context_parts = []
            if has_exact_match:
                context_parts.append(
                    f"EXACT MATCH FOUND: Alarm code {alarm_code} was found in the documentation below. "
                    f"You MUST use this information to answer. DO NOT say you don't have it."
                )
            
            for r in results:
                context_parts.append(
                    f"[Source: {r.metadata.get('filename', 'Unknown')} | "
                    f"Type: {r.metadata.get('section_type', 'general')} | "
                    f"Relevance: {r.score:.1%}]\n{r.content}"
                )
            context_str = "\n\n---\n\n".join(context_parts)
        else:
            context_str = "[No relevant documentation found for this query. You MUST respond: 'I don't have this information in the available documentation.']"
            retrieval_confidence = 0.0

        # 4. Create chain (no StrOutputParser — we need reasoning_content from chunks)
        chain = self.prompt | self.llm

        # 5. Default conversation state if not provided
        if not conversation_state:
            conversation_state = "STATE: New conversation. No alarm identified yet."

        # 6. Execute streaming with thinking support
        in_thinking = False
        async for chunk in chain.astream(
            {
                "context": context_str,
                "question": last_message,
                "history": history_str,
                "language": detected_language,
                "conversation_state": conversation_state,
            }
        ):
            # Extract reasoning_content (thinking) and content separately
            reasoning = ""
            content = ""
            if hasattr(chunk, 'additional_kwargs'):
                reasoning = chunk.additional_kwargs.get('reasoning_content', '')
            if hasattr(chunk, 'content'):
                content = chunk.content if isinstance(chunk.content, str) else str(chunk.content)

            if reasoning:
                # Send thinking tokens wrapped in <think> tags for the frontend
                if not in_thinking:
                    in_thinking = True
                    reasoning = "<think>" + reasoning
                data = {
                    "id": chunk_id,
                    "object": "chat.completion.chunk",
                    "created": created,
                    "model": model_name,
                    "choices": [{"index": 0, "delta": {"content": reasoning}, "finish_reason": None}],
                }
                yield f"data: {json.dumps(data)}\n\n"
            
            if content:
                # Close thinking block if we were in it
                if in_thinking:
                    in_thinking = False
                    close_data = {
                        "id": chunk_id,
                        "object": "chat.completion.chunk",
                        "created": created,
                        "model": model_name,
                        "choices": [{"index": 0, "delta": {"content": "</think>"}, "finish_reason": None}],
                    }
                    yield f"data: {json.dumps(close_data)}\n\n"
                
                data = {
                    "id": chunk_id,
                    "object": "chat.completion.chunk",
                    "created": created,
                    "model": model_name,
                    "choices": [{"index": 0, "delta": {"content": content}, "finish_reason": None}],
                }
                yield f"data: {json.dumps(data)}\n\n"

        # Sources removed - user requested no document citations

        yield "data: [DONE]\n\n"

