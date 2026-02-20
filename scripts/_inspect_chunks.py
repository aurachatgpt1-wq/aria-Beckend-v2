"""Temporary script to inspect chunk quality."""
import sys
sys.path.insert(0, "src")

import chromadb
from aria.core.config import settings

client = chromadb.PersistentClient(path=settings.CHROMA_DB_PATH)
col = client.get_collection("documents")

print(f"Total chunks in DB: {col.count()}")

# Check F3046 chunks
results = col.get(where_document={"$contains": "F3046"}, include=["documents", "metadatas"])
print(f"\nChunks containing F3046: {len(results['documents'])}")
for i, (doc, meta) in enumerate(zip(results["documents"], results["metadatas"])):
    section = meta.get("section_type", "?")
    doc_type = meta.get("document_type", "?")
    print(f"\n{'='*60}")
    print(f"CHUNK {i+1} | type={section} | doc_type={doc_type} | size={len(doc)}")
    print(f"{'='*60}")
    print(doc[:600])
    print("..." if len(doc) > 600 else "")

# Check overall chunk size distribution
print(f"\n\n{'='*60}")
print("CHUNK SIZE DISTRIBUTION")
print(f"{'='*60}")
all_results = col.get(include=["documents", "metadatas"])
sizes = [len(d) for d in all_results["documents"]]
types = [m.get("section_type", "unknown") for m in all_results["metadatas"]]
doc_types = [m.get("document_type", "unknown") for m in all_results["metadatas"]]

print(f"Total chunks: {len(sizes)}")
print(f"Min size: {min(sizes)}")
print(f"Max size: {max(sizes)}")
print(f"Avg size: {sum(sizes)/len(sizes):.0f}")
print(f"Median size: {sorted(sizes)[len(sizes)//2]}")

# Size buckets
buckets = {"<100": 0, "100-300": 0, "300-500": 0, "500-700": 0, "700-1000": 0, ">1000": 0}
for s in sizes:
    if s < 100: buckets["<100"] += 1
    elif s < 300: buckets["100-300"] += 1
    elif s < 500: buckets["300-500"] += 1
    elif s < 700: buckets["500-700"] += 1
    elif s < 1000: buckets["700-1000"] += 1
    else: buckets[">1000"] += 1

print("\nSize distribution:")
for bucket, count in buckets.items():
    print(f"  {bucket}: {count} chunks")

print("\nBy section type:")
from collections import Counter
for t, c in Counter(types).most_common():
    print(f"  {t}: {c}")

print("\nBy document type:")
for t, c in Counter(doc_types).most_common():
    print(f"  {t}: {c}")

# Show some tiny chunks
print(f"\n\n{'='*60}")
print("SMALLEST CHUNKS (potential garbage)")
print(f"{'='*60}")
indexed = list(zip(sizes, all_results["documents"], all_results["metadatas"]))
indexed.sort(key=lambda x: x[0])
for size, doc, meta in indexed[:5]:
    print(f"\n  [{size} chars] {meta.get('section_type', '?')}: {repr(doc[:150])}")
