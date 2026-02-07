#!/usr/bin/env python
"""Verification script for AriA RAG installation."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

def print_header(text):
    """Print section header."""
    print(f"\n{'='*60}")
    print(f"  {text}")
    print('='*60)


def check_imports():
    """Verify all imports work."""
    print_header("Checking Imports")

    tests = [
        ("FastAPI", "from fastapi import FastAPI"),
        ("Main App", "from aria.main import app"),
        ("Settings", "from aria.core.config import settings"),
        ("RAG Pipeline", "from aria.rag.pipeline import rag_pipeline"),
        ("Vector Store", "from aria.vectorstore.chroma import VectorStoreManager"),
        ("PDF Processor", "from aria.ingestion.processors.pdf import PDFProcessor"),
        ("Chat Endpoint", "from aria.api.v1.endpoints.chat import router"),
        ("Schemas", "from aria.api.v1.schemas.chat import ChatMessage"),
    ]

    passed = 0
    failed = 0

    for name, import_stmt in tests:
        try:
            exec(import_stmt)
            print(f"✓ {name}")
            passed += 1
        except Exception as e:
            print(f"✗ {name}: {str(e)}")
            failed += 1

    print(f"\nImport Results: {passed} passed, {failed} failed")
    return failed == 0


def check_config():
    """Verify configuration."""
    print_header("Checking Configuration")

    try:
        from aria.core.config import settings

        checks = [
            ("OLLAMA_HOST", settings.OLLAMA_HOST),
            ("OLLAMA_MODEL", settings.OLLAMA_MODEL),
            ("CHUNK_SIZE", settings.CHUNK_SIZE),
            ("RETRIEVAL_K", settings.RETRIEVAL_K),
            ("CHROMA_DB_PATH", settings.CHROMA_DB_PATH),
        ]

        for name, value in checks:
            print(f"✓ {name}: {value}")

        return True
    except Exception as e:
        print(f"✗ Configuration error: {e}")
        return False


def check_directories():
    """Verify required directories exist."""
    print_header("Checking Directories")

    base_dir = Path(__file__).resolve().parents[1]

    dirs = [
        "src/aria",
        "data",
        "data/chroma_db",
        "data/uploads",
        "data/logs",
        "evaluation",
        "tests",
        "scripts",
        "docs",
        "requirements",
    ]

    passed = 0
    failed = 0

    for dir_path in dirs:
        full_path = base_dir / dir_path
        if full_path.exists():
            print(f"✓ {dir_path}")
            passed += 1
        else:
            print(f"✗ {dir_path} (missing)")
            failed += 1

    print(f"\nDirectory Results: {passed} passed, {failed} failed")
    return failed == 0


def check_files():
    """Verify key files exist."""
    print_header("Checking Key Files")

    base_dir = Path(__file__).resolve().parents[1]

    files = [
        "src/aria/main.py",
        "src/aria/core/config.py",
        "src/aria/rag/pipeline.py",
        "docker-compose.yml",
        "Dockerfile",
        "pyproject.toml",
        ".env.example",
        "Makefile",
        "README.md",
    ]

    passed = 0
    failed = 0

    for file_path in files:
        full_path = base_dir / file_path
        if full_path.exists():
            print(f"✓ {file_path}")
            passed += 1
        else:
            print(f"✗ {file_path} (missing)")
            failed += 1

    print(f"\nFile Results: {passed} passed, {failed} failed")
    return failed == 0


def main():
    """Run all verification checks."""
    print_header("AriA RAG Setup Verification")
    print("This script verifies that the restructuring was successful.\n")

    results = []

    results.append(("Directories", check_directories()))
    results.append(("Files", check_files()))
    results.append(("Imports", check_imports()))
    results.append(("Configuration", check_config()))

    print_header("Summary")

    all_passed = True
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {name}")
        if not passed:
            all_passed = False

    if all_passed:
        print("\n🎉 All checks passed! The restructuring is complete.")
        print("\nNext steps:")
        print("  1. Install dependencies: make install-dev")
        print("  2. Start server: python scripts/dev_server.py")
        print("  3. Ingest documents: python scripts/ingest_documents.py")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please review the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
