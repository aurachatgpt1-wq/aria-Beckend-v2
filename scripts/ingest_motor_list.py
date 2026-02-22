"""Ingest the motor list document into ChromaDB.

Adds the structured motor list (lista_motori_componenti_bkr.md) to the 
knowledge base with larger chunks (1000/300) for dense technical content.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import hashlib
import chromadb
from pathlib import Path
from aria.chunking.recursive import RecursiveChunker
from aria.embedding.ollama import OllamaEmbedder
from aria.storage.chroma import ChromaVectorStore
from aria.ingestion.loaders.base import RawDocument


def main():
    print("=" * 60)
    print("INGEST MOTOR LIST - BKR-G-L 4000x32")
    print("=" * 60)

    md_file = Path("data/sops/lista_motori_componenti_bkr.md")
    if not md_file.exists():
        print(f"ERROR: {md_file} not found!")
        sys.exit(1)

    # Step 1: Remove old motor list chunks if any
    print("\n[1/4] Checking for old motor list chunks...")
    client = chromadb.PersistentClient(path="data/chroma_db")
    col = client.get_collection("documents")

    before_count = col.count()
    print(f"  DB before: {before_count} chunks")

    all_data = col.get(include=["metadatas"])
    old_ids = []
    for i, meta in enumerate(all_data["metadatas"]):
        if meta and "lista_motori" in meta.get("filename", ""):
            old_ids.append(all_data["ids"][i])

    if old_ids:
        col.delete(ids=old_ids)
        print(f"  Removed {len(old_ids)} old motor list chunks")
    else:
        print("  No old motor list chunks found")

    # Step 2: Read and chunk the document
    print("\n[2/4] Chunking motor list document...")
    content = md_file.read_text(encoding="utf-8")
    file_hash = hashlib.md5(content.encode()).hexdigest()[:8]
    print(f"  File: {md_file.name} ({len(content)} chars, hash: {file_hash})")

    # Larger chunks for dense technical content
    chunker = RecursiveChunker(chunk_size=1000, chunk_overlap=300)

    doc = RawDocument(
        content=content,
        metadata={
            "filename": md_file.name,
            "source": str(md_file),
            "doc_type": "SOP",
            "category": "motor_list",
            "machine": "BKR-G-L 4000x32",
            "job_order": "2023-108",
        },
        source=str(md_file),
    )

    chunks = chunker.chunk(doc)
    print(f"  Generated {len(chunks)} chunks")

    # Step 3: Embed and store
    print("\n[3/4] Embedding and storing...")
    embedder = OllamaEmbedder()
    vector_store = ChromaVectorStore(embedder=embedder)

    texts = [chunk.content for chunk in chunks]
    embeddings = embedder.embed_batch(texts)

    # Generate unique IDs based on file hash
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = f"motor_list_{file_hash}_{i:03d}"

    ids = vector_store.add_chunks(chunks, embeddings)
    print(f"  Stored {len(ids)} chunks")

    # Step 4: Verify
    print("\n[4/4] Verification...")
    final_count = col.count()

    print(f"\n{'=' * 60}")
    print(f"  Before: {before_count}")
    print(f"  Old removed: {len(old_ids)}")
    print(f"  New added: {len(ids)}")
    print(f"  Final total: {final_count}")
    print(f"{'=' * 60}")

    # Quick search test
    print("\n[TEST] Searching for '816M2'...")
    results = vector_store.search("816M2 strappo scarico motore", k=2)
    for i, r in enumerate(results):
        preview = r.content[:150].replace("\n", " ")
        print(f"  Result {i+1}: {preview}...")
    
    print("\n[TEST] Searching for 'bruciatore zona'...")
    results = vector_store.search("bruciatore zona 1 riello", k=2)
    for i, r in enumerate(results):
        preview = r.content[:150].replace("\n", " ")
        print(f"  Result {i+1}: {preview}...")

    print("\nDone!")


if __name__ == "__main__":
    main()
