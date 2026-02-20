"""Ingest SOP markdown documents into ChromaDB.

Reads all .md files from data/sops/, chunks them, embeds and stores.
These documents provide the AI with troubleshooting methodology and
alarm-specific procedures.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from pathlib import Path
from aria.chunking.recursive import RecursiveChunker
from aria.embedding.ollama import OllamaEmbedder
from aria.storage.chroma import ChromaVectorStore
from aria.ingestion.loaders.base import RawDocument


def main():
    sop_dir = Path("data/sops")
    if not sop_dir.exists():
        print("ERROR: data/sops/ directory not found")
        return

    md_files = sorted(sop_dir.glob("*.md"))
    if not md_files:
        print("ERROR: No .md files found in data/sops/")
        return

    print("=" * 60)
    print(f"INGESTION SOP - {len(md_files)} documents")
    print("=" * 60)

    # Initialize components
    chunker = RecursiveChunker(chunk_size=800, chunk_overlap=200)
    embedder = OllamaEmbedder()
    vector_store = ChromaVectorStore(embedder=embedder)

    total_chunks = 0

    for md_file in md_files:
        print(f"\n  Processing: {md_file.name}")
        content = md_file.read_text(encoding="utf-8")

        # Create RawDocument
        doc = RawDocument(
            content=content,
            metadata={
                "filename": md_file.name,
                "source": str(md_file),
                "doc_type": "SOP",
                "category": "troubleshooting_methodology",
            },
            source=str(md_file),
        )

        # Chunk
        chunks = chunker.chunk(doc)
        print(f"    Chunks: {len(chunks)}")

        if not chunks:
            print(f"    SKIP: no chunks created")
            continue

        # Embed
        texts = [chunk.content for chunk in chunks]
        embeddings = embedder.embed_batch(texts)

        # Store
        ids = vector_store.add_chunks(chunks, embeddings)
        print(f"    Stored: {len(ids)} chunks")
        total_chunks += len(ids)

    # Verify total
    import chromadb
    client = chromadb.PersistentClient(path="data/chroma_db")
    col = client.get_collection("documents")
    db_total = col.count()

    print(f"\n{'=' * 60}")
    print(f"SOP CHUNKS ADDED: {total_chunks}")
    print(f"TOTAL CHUNKS IN DB: {db_total}")
    print(f"{'=' * 60}")
    print("Done!")


if __name__ == "__main__":
    main()
