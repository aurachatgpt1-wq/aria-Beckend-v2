"""Restore original 431 chunks from both PDF manuals.

Step 1: Ingest maintenance_manual.pdf (HMI operator manual) → ~353 chunks
Step 2: Ingest maintenance_manual_rev01.pdf (maintenance manual) → ~78 chunks
Total: ~431 chunks
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from aria.ingestion.pipeline import IngestionPipeline
from aria.ingestion.loaders.pdf import PDFLoader
from aria.chunking.recursive import RecursiveChunker
from aria.embedding.ollama import OllamaEmbedder
from aria.storage.chroma import ChromaVectorStore


def main():
    print("=" * 60)
    print("RIPRISTINO DATABASE - 431 CHUNKS ORIGINALI")
    print("=" * 60)
    
    # Initialize components  
    loader = PDFLoader()
    chunker = RecursiveChunker(chunk_size=500, chunk_overlap=200)
    embedder = OllamaEmbedder()
    vector_store = ChromaVectorStore(embedder=embedder)
    
    pipeline = IngestionPipeline(
        loader=loader,
        chunker=chunker,
        embedder=embedder,
        vector_store=vector_store,
    )
    
    # Step 1: HMI Operator Manual
    pdf1 = "data/maintenance_manual.pdf"
    print(f"\n[1/2] Ingesting {pdf1}...")
    if os.path.exists(pdf1):
        stats1 = pipeline.ingest_file(pdf1)
        print(f"  → {stats1.chunks_stored} chunks stored")
    else:
        print(f"  ✗ File not found: {pdf1}")
        return
    
    # Step 2: Maintenance Manual Rev01
    pdf2 = "data/maintenance_manual_rev01.pdf"
    print(f"\n[2/2] Ingesting {pdf2}...")
    if os.path.exists(pdf2):
        stats2 = pipeline.ingest_file(pdf2)
        print(f"  → {stats2.chunks_stored} chunks stored")
    else:
        print(f"  ✗ File not found: {pdf2}")
    
    # Verify total
    import chromadb
    client = chromadb.PersistentClient(path="data/chroma_db")
    col = client.get_collection("documents")
    total = col.count()
    
    print(f"\n{'=' * 60}")
    print(f"TOTALE CHUNKS NEL DB: {total}")
    print(f"{'=' * 60}")
    
    if total >= 400:
        print("✓ Database ripristinato correttamente!")
    else:
        print(f"⚠ Numero di chunk inferiore al previsto (atteso ~431)")


if __name__ == "__main__":
    main()
