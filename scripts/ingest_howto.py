"""Ingest the new HOW-TO procedural document into ChromaDB."""
import sys
sys.path.insert(0, "src")

import chromadb
from aria.embedding.ollama import OllamaEmbedder
from aria.chunking.recursive import RecursiveChunker

# Load the new document
with open("data/sops/manuale_operativo_verifiche.md", "r", encoding="utf-8") as f:
    content = f.read()

print(f"Document length: {len(content)} chars")

# Chunk it
chunker = RecursiveChunker(chunk_size=600, chunk_overlap=200)
from aria.chunking.base import Chunk
# Split manually with section awareness
sections = content.split("\n## ")
chunks = []
for i, section in enumerate(sections):
    if i > 0:
        section = "## " + section
    # Further split long sections
    sub_sections = section.split("\n### ")
    for j, sub in enumerate(sub_sections):
        if j > 0:
            sub = "### " + sub
        if len(sub.strip()) < 50:
            continue
        # If still too long, split into ~600 char chunks with overlap
        if len(sub) > 700:
            words = sub.split()
            current = []
            current_len = 0
            for word in words:
                current.append(word)
                current_len += len(word) + 1
                if current_len > 550:
                    chunk_text = " ".join(current)
                    chunks.append(chunk_text)
                    # Keep last 30% as overlap
                    overlap_start = int(len(current) * 0.7)
                    current = current[overlap_start:]
                    current_len = sum(len(w) + 1 for w in current)
            if current:
                chunk_text = " ".join(current)
                if len(chunk_text.strip()) > 50:
                    chunks.append(chunk_text)
        else:
            chunks.append(sub.strip())

print(f"Created {len(chunks)} chunks")
for i, c in enumerate(chunks):
    print(f"  Chunk {i}: {len(c)} chars - {c[:80]}...")

# Embed and add to ChromaDB
embedder = OllamaEmbedder()
client = chromadb.PersistentClient(path="data/chroma_db")
col = client.get_collection("documents")

before = col.count()
print(f"\nBefore: {before} documents")

# Remove old HOW-TO chunks if any
try:
    existing = col.get(where={"doc_type": "HOWTO"})
    if existing["ids"]:
        col.delete(ids=existing["ids"])
        print(f"Removed {len(existing['ids'])} old HOW-TO chunks")
except:
    pass

ids = []
embeddings = []
documents = []
metadatas = []

for i, chunk in enumerate(chunks):
    chunk_id = f"howto_{i}"
    ids.append(chunk_id)
    documents.append(chunk)
    metadatas.append({
        "source": "manuale_operativo_verifiche.md",
        "doc_type": "HOWTO",
        "chunk_index": i,
    })
    embedding = embedder.embed_text(chunk)
    embeddings.append(embedding)
    print(f"  Embedded chunk {i}/{len(chunks)}")

col.add(ids=ids, documents=documents, embeddings=embeddings, metadatas=metadatas)

after = col.count()
print(f"\nAfter: {after} documents")
print(f"Added: {after - before + (len(existing['ids']) if existing and existing['ids'] else 0)} HOW-TO chunks")
print("Done!")
