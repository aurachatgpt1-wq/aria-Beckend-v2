"""Re-ingest ALL SOP documents including new HMI Navigation Guide.

Removes ALL old SOP chunks and re-ingests every .md file in data/sops/.
Uses larger chunk size for the HMI guide (rich structured content).
"""

import sys
import os
import hashlib
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import chromadb
from pathlib import Path
from aria.chunking.recursive import RecursiveChunker
from aria.embedding.ollama import OllamaEmbedder
from aria.storage.chroma import ChromaVectorStore
from aria.ingestion.loaders.base import RawDocument


def main():
    print("=" * 60)
    print("RE-INGESTION SOP + HMI GUIDE")
    print("=" * 60)

    # Step 1: Remove old SOP chunks
    print("\n[1/3] Removing old SOP chunks...")
    client = chromadb.PersistentClient(path="data/chroma_db")
    col = client.get_collection("documents")

    before_count = col.count()
    print(f"  DB before: {before_count} chunks")

    all_data = col.get(include=["metadatas"])
    sop_ids = []
    for i, meta in enumerate(all_data["metadatas"]):
        if meta and meta.get("doc_type") == "SOP":
            sop_ids.append(all_data["ids"][i])

    if sop_ids:
        # Delete in batches (ChromaDB limit)
        batch = 500
        for j in range(0, len(sop_ids), batch):
            col.delete(ids=sop_ids[j:j+batch])
        print(f"  Removed {len(sop_ids)} old SOP chunks")
    else:
        # Fallback: try by filename pattern
        for i, meta in enumerate(all_data["metadatas"]):
            if meta and ("sop_" in meta.get("filename", "") or
                         "sop_" in meta.get("source", "") or
                         "guida_" in meta.get("filename", "") or
                         "manuale_operativo" in meta.get("filename", "")):
                sop_ids.append(all_data["ids"][i])
        if sop_ids:
            for j in range(0, len(sop_ids), batch):
                col.delete(ids=sop_ids[j:j+batch])
            print(f"  Removed {len(sop_ids)} old SOP chunks (by filename)")
        else:
            print("  No old SOP chunks found")

    after_remove = col.count()
    print(f"  DB after removal: {after_remove} chunks")

    # Step 2: Ingest all SOP documents
    print("\n[2/3] Ingesting SOP documents...")
    sop_dir = Path("data/sops")
    md_files = sorted(sop_dir.glob("*.md"))
    print(f"  Found {len(md_files)} SOP files:")
    for f in md_files:
        print(f"    - {f.name} ({f.stat().st_size:,} bytes)")

    # Use larger chunks for HMI guide (dense structured content)
    chunker_standard = RecursiveChunker(chunk_size=800, chunk_overlap=200)
    chunker_hmi = RecursiveChunker(
        chunk_size=1000,
        chunk_overlap=300,
        separators=[
            "\n---\n",    # Major sections
            "\n## ",      # H2 headers
            "\n### ",     # H3 headers
            "\n\n",       # Paragraphs
            "\n",         # Lines
            ". ",         # Sentences
            " ",          # Words
        ]
    )

    embedder = OllamaEmbedder()
    vector_store = ChromaVectorStore(embedder=embedder)

    total_new = 0
    for md_file in md_files:
        print(f"\n  Processing: {md_file.name}")
        content = md_file.read_text(encoding="utf-8")

        # Use larger chunker for the HMI guide
        is_hmi = "hmi" in md_file.name.lower() or "pannello" in md_file.name.lower()
        chunker = chunker_hmi if is_hmi else chunker_standard

        # Determine category
        if is_hmi:
            category = "hmi_navigation_guide"
        elif "diagnostica" in md_file.name.lower() or "allarme" in md_file.name.lower():
            category = "diagnostic_guide"
        elif "operativo" in md_file.name.lower() or "verifiche" in md_file.name.lower():
            category = "operative_manual"
        else:
            category = "sop"

        # Compute file hash for unique chunk IDs
        file_hash = hashlib.md5(content.encode("utf-8")).hexdigest()

        doc = RawDocument(
            content=content,
            metadata={
                "filename": md_file.name,
                "source": str(md_file),
                "doc_type": "SOP",
                "category": category,
                "machine": "BKR-G-L 4000x32",
                "file_hash": file_hash,
                "file_id": file_hash[:12],
            },
            source=str(md_file),
        )

        chunks = chunker.chunk(doc)
        if not chunks:
            print(f"    -> 0 chunks (empty)")
            continue

        # Embed in batches
        texts = [chunk.content for chunk in chunks]
        batch_size = 20
        all_ids = []

        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i+batch_size]
            batch_chunks = chunks[i:i+batch_size]
            batch_num = i // batch_size + 1
            total_batches = (len(texts) - 1) // batch_size + 1
            print(f"    Embedding batch {batch_num}/{total_batches} ({len(batch_texts)} chunks)...")

            embeddings = embedder.embed_batch(batch_texts)
            ids = vector_store.add_chunks(batch_chunks, embeddings)
            all_ids.extend(ids)

        print(f"    -> {len(all_ids)} chunks stored (chunker: {'HMI 1000/300' if is_hmi else 'standard 800/200'})")
        total_new += len(all_ids)

    # Step 3: Verify
    print("\n[3/3] Verification...")
    final_count = col.count()

    # Show breakdown
    all_final = col.get(include=["metadatas"])
    source_counts = {}
    for meta in all_final["metadatas"]:
        if meta:
            src = meta.get("filename", meta.get("source", "unknown"))
            source_counts[src] = source_counts.get(src, 0) + 1

    print(f"\n{'=' * 60}")
    print(f"  Before: {before_count}")
    print(f"  Old SOP removed: {len(sop_ids)}")
    print(f"  New SOP added: {total_new}")
    print(f"  Final total: {final_count}")
    print(f"\n  Sources breakdown:")
    for src, cnt in sorted(source_counts.items(), key=lambda x: -x[1]):
        print(f"    {src}: {cnt} chunks")
    print(f"{'=' * 60}")


if __name__ == '__main__':
    main()
