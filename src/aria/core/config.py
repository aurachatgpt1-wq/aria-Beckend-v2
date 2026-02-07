import os
from pathlib import Path
from typing import Self

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# BASE_DIR points to project root (src/aria/core/ is 3 levels down)
BASE_DIR = Path(__file__).resolve().parents[3]
ENV_FILE = BASE_DIR / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- Ollama Settings ---
    OLLAMA_HOST: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "gpt-oss:120b-cloud"
    OLLAMA_EMBEDDING_MODEL: str = "mxbai-embed-large:latest"
    # If using Ollama Cloud or custom auth - use SecretStr to prevent logging
    OLLAMA_CLOUD_API_KEY: SecretStr = SecretStr("")

    # Optional OpenAI key for evaluation judge - use SecretStr to prevent logging
    OPENAI_API_KEY: SecretStr | None = None

    # --- API Settings ---
    API_TITLE: str = "AriA RAG API"
    API_VERSION: str = "0.0.1"
    LOG_LEVEL: str = "INFO"

    # --- Vector Store & Storage Settings ---
    CHROMA_DB_PATH: str = "data/chroma_db"
    CHROMA_COLLECTION_NAME: str = "documents"
    UPLOAD_DIR: str = "data/uploads"

    # --- RAG & Retrieval Settings ---
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 200

    # MMR (Maximum Marginal Relevance) Parameters
    RETRIEVAL_K: int = 5  # Base number of documents (can be increased adaptively)
    RETRIEVAL_FETCH_K: int = 30  # Increased initial fetch for better relevance
    RETRIEVAL_LAMBDA_MULT: float = 0.8  # High relevance focus (0.8 = prioritize relevance over diversity)

    # LLM Parameters for RAG (low temperature = less hallucination, more factual)
    TEMPERATURE: float = 0.1  # Very low temperature for factual accuracy (RAG mode)

    @model_validator(mode="after")
    def normalize_paths(self) -> Self:
        """Normalize relative paths to be absolute based on BASE_DIR."""
        if not os.path.isabs(self.CHROMA_DB_PATH):
            object.__setattr__(self, "CHROMA_DB_PATH", str(BASE_DIR / self.CHROMA_DB_PATH))
        if not os.path.isabs(self.UPLOAD_DIR):
            object.__setattr__(self, "UPLOAD_DIR", str(BASE_DIR / self.UPLOAD_DIR))
        return self


settings = Settings()

# Ensure directories exist
os.makedirs(settings.CHROMA_DB_PATH, exist_ok=True)
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
