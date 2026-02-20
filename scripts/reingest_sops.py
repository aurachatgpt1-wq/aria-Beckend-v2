"""Re-ingest SOP documents: remove old SOP chunks and add new ones.

Removes all chunks with doc_type=SOP metadata, then ingests the new
universal diagnostic guide.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import chromadb
from pathlib import Path
from aria.chunking.recursive import RecursiveChunker
from aria.embedding.ollama import OllamaEmbedder
from aria.storage.chroma import ChromaVectorStore
from aria.ingestion.loaders.base import RawDocument


def main():
    print("=" * 60)
    print("RE-INGESTION SOP - Remove old, add new")
    print("=" * 60)

    # Step 1: Remove old SOP chunks
    print("\n[1/3] Removing old SOP chunks...")
    client = chromadb.PersistentClient(path="data/chroma_db")
    col = client.get_collection("documents")
    
    before_count = col.count()
    print(f"  DB before: {before_count} chunks")
    
    # Get all chunks and find SOP ones by metadata
    all_data = col.get(include=["metadatas"])
    sop_ids = []
    for i, meta in enumerate(all_data["metadatas"]):
        if meta and meta.get("doc_type") == "SOP":
            sop_ids.append(all_data["ids"][i])
    
    if sop_ids:
        col.delete(ids=sop_ids)
        print(f"  Removed {len(sop_ids)} old SOP chunks")
    else:
        # Try by filename pattern
        for i, meta in enumerate(all_data["metadatas"]):
            if meta and ("sop_" in meta.get("filename", "") or "sop_" in meta.get("source", "")):
                sop_ids.append(all_data["ids"][i])
        if sop_ids:
            col.delete(ids=sop_ids)
            print(f"  Removed {len(sop_ids)} old SOP chunks (by filename)")
        else:
            print("  No old SOP chunks found to remove")
    
    after_remove = col.count()
    print(f"  DB after removal: {after_remove} chunks")

    # Step 2: Ingest new SOP documents
    print("\n[2/3] Ingesting new SOP documents...")
    sop_dir = Path("data/sops")
    md_files = sorted(sop_dir.glob("*.md"))
    
    chunker = RecursiveChunker(chunk_size=800, chunk_overlap=200)
    embedder = OllamaEmbedder()
    vector_store = ChromaVectorStore(embedder=embedder)

    total_new = 0
    for md_file in md_files:
        print(f"  Processing: {md_file.name}")
        content = md_file.read_text(encoding="utf-8")

        doc = RawDocument(
            content=content,
            metadata={
                "filename": md_file.name,
                "source": str(md_file),
                "doc_type": "SOP",
                "category": "diagnostic_guide",
            },
            source=str(md_file),
        )

        chunks = chunker.chunk(doc)
        if not chunks:
            continue

        texts = [chunk.content for chunk in chunks]
        embeddings = embedder.embed_batch(texts)
        ids = vector_store.add_chunks(chunks, embeddings)
        print(f"    -> {len(ids)} chunks stored")
        total_new += len(ids)

    # Step 3: Verify
    print("\n[3/3] Verification...")
    final_count = col.count()
    
    print(f"\n{'=' * 60}")
    print(f"  Before: {before_count}")
    print(f"  Old SOP removed: {len(sop_ids)}")
    print(f"  New SOP added: {total_new}")
    print(f"  Final total: {final_count}")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
