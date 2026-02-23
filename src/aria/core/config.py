import os
from pathlib import Path
from typing import Self

from pydantic import SecretStr, field_validator, model_validator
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
    OLLAMA_MODEL: str = "qwen3-vl:235b-cloud"
    OLLAMA_EMBEDDING_MODEL: str = "bge-m3:latest"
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
    RETRIEVAL_K: int = 5  # Lean context for faster generation
    RETRIEVAL_FETCH_K: int = 30  # Initial candidates for MMR
    RETRIEVAL_LAMBDA_MULT: float = 0.9  # Very high relevance focus

    # LLM Parameters for RAG (0 = fully deterministic, no hallucination)
    TEMPERATURE: float = 0.0  # Zero temperature for fully deterministic, factual RAG responses

    # ── Validators ──

    @field_validator("OLLAMA_HOST")
    @classmethod
    def _validate_ollama_host(cls, v: str) -> str:
        if not v.startswith(("http://", "https://")):
            raise ValueError(f"OLLAMA_HOST must be an HTTP(S) URL, got: {v!r}")
        return v.rstrip("/")

    @field_validator("TEMPERATURE")
    @classmethod
    def _validate_temperature(cls, v: float) -> float:
        if not 0.0 <= v <= 2.0:
            raise ValueError(f"TEMPERATURE must be between 0.0 and 2.0, got: {v}")
        return v

    @field_validator("LOG_LEVEL")
    @classmethod
    def _validate_log_level(cls, v: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        v_upper = v.upper()
        if v_upper not in allowed:
            raise ValueError(f"LOG_LEVEL must be one of {allowed}, got: {v!r}")
        return v_upper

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
