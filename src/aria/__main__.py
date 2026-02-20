"""CLI entry point for AriA RAG system.

Usage:
    python -m aria serve [--host HOST] [--port PORT] [--reload]
    python -m aria ingest --input-dir DIR | --file FILE
    python -m aria reset-db [--yes]
    python -m aria stats
"""

import argparse
import logging
import sys

import uvicorn

logger = logging.getLogger(__name__)


def serve(host: str = "0.0.0.0", port: int = 8000, reload: bool = False):
    """Start the FastAPI server.

    Args:
        host: Host to bind to.
        port: Port to bind to.
        reload: Enable auto-reload for development.
    """
    uvicorn.run(
        "aria.main:app",
        host=host,
        port=port,
        reload=reload,
        reload_dirs=["src/aria"] if reload else None,
        log_level="info",
    )


def ingest(input_dir: str | None = None, file_path: str | None = None):
    """Run document ingestion using the new pipeline.

    Args:
        input_dir: Directory containing documents to ingest.
        file_path: Single file to ingest.
    """
    from aria.core.logging import setup_logging
    from aria.factory import create_ingestion_pipeline

    setup_logging()

    pipeline = create_ingestion_pipeline()

    if file_path:
        print(f"Ingesting file: {file_path}")
        stats = pipeline.ingest_file(file_path)

        if stats.files_processed > 0:
            print(f"✓ Ingested: {file_path}")
            print(f"  Chunks created: {stats.chunks_created}")
            print(f"  Chunks stored: {stats.chunks_stored}")
        else:
            print(f"✗ Failed to ingest: {file_path}")
            for error in stats.errors:
                print(f"  Error: {error['error']}")
            sys.exit(1)

    elif input_dir:
        print(f"Ingesting directory: {input_dir}")
        stats = pipeline.ingest_directory(input_dir)

        print("\nIngestion complete:")
        print(f"  Files processed: {stats.files_processed}")
        print(f"  Files failed: {stats.files_failed}")
        print(f"  Chunks created: {stats.chunks_created}")
        print(f"  Chunks stored: {stats.chunks_stored}")

        if stats.errors:
            print(f"\nErrors ({len(stats.errors)}):")
            for error in stats.errors:
                print(f"  - {error['source']}: {error['error']}")

        if stats.files_failed > 0:
            sys.exit(1)

    else:
        print("Error: Specify --input-dir or --file")
        sys.exit(1)


def reset_db(confirm: bool = False):
    """Reset vector database.

    Args:
        confirm: Skip confirmation prompt if True.
    """
    from aria.storage import ChromaVectorStore

    if not confirm:
        response = input("WARNING: Delete all documents? (yes/no): ")
        if response.lower() != "yes":
            print("Cancelled.")
            return

    vector_store = ChromaVectorStore()
    count = vector_store.count()
    vector_store.clear()
    print(f"✓ Vector store cleared ({count} documents removed).")


def stats():
    """Show vector store statistics."""
    from aria.core.config import settings
    from aria.storage import ChromaVectorStore

    vector_store = ChromaVectorStore()

    print("Vector Store Statistics:")
    print(f"  Collection: {vector_store.collection_name}")
    print(f"  Documents: {vector_store.count()}")
    print(f"  Persist directory: {settings.CHROMA_DB_PATH}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="AriA RAG System CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m aria serve --reload           Start dev server with auto-reload
  python -m aria ingest -d ./data/raw     Ingest all PDFs from directory
  python -m aria ingest -f doc.pdf        Ingest single file
  python -m aria stats                    Show vector store statistics
  python -m aria reset-db --yes           Clear all documents
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Serve command
    serve_parser = subparsers.add_parser("serve", help="Start API server")
    serve_parser.add_argument("--host", default="0.0.0.0", help="Host to bind")
    serve_parser.add_argument("--port", type=int, default=8000, help="Port to bind")
    serve_parser.add_argument("--reload", action="store_true", help="Enable auto-reload")

    # Ingest command
    ingest_parser = subparsers.add_parser("ingest", help="Ingest documents")
    ingest_parser.add_argument("--input-dir", "-d", help="Directory with documents")
    ingest_parser.add_argument("--file", "-f", help="Single file to ingest")

    # Reset command
    reset_parser = subparsers.add_parser("reset-db", help="Reset vector database")
    reset_parser.add_argument("--yes", "-y", action="store_true", help="Skip confirmation")

    # Stats command
    subparsers.add_parser("stats", help="Show vector store statistics")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command == "serve":
        serve(host=args.host, port=args.port, reload=args.reload)
    elif args.command == "ingest":
        ingest(input_dir=args.input_dir, file_path=args.file)
    elif args.command == "reset-db":
        reset_db(confirm=args.yes)
    elif args.command == "stats":
        stats()


if __name__ == "__main__":
    main()
