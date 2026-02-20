"""Pytest configuration and shared fixtures."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from aria.main import app


@pytest.fixture
def test_client():
    """Create test client for FastAPI app."""
    return TestClient(app)


@pytest.fixture
def sample_pdf_path():
    """Path to sample PDF for testing."""
    return Path(__file__).parent / "fixtures" / "sample.pdf"


@pytest.fixture
def sample_text():
    """Sample text for testing chunking."""
    return """
    This is a sample maintenance document.

    Equipment: Turbine Generator Model TG-500

    Maintenance Procedure:
    1. Check oil levels
    2. Inspect bearings
    3. Test vibration sensors

    Safety Notes:
    - Always wear protective equipment
    - Follow lockout/tagout procedures
    """


@pytest.fixture
def mock_vector_store(mocker):
    """Mock vector store for testing."""
    mock_store = mocker.Mock()
    mock_store.add_documents.return_value = None
    mock_store.similarity_search.return_value = []
    return mock_store


@pytest.fixture
def mock_ollama_response():
    """Mock Ollama API response."""
    return {
        "model": "qwen3-vl:235b-cloud",
        "response": "This is a test response about turbine maintenance.",
    }
