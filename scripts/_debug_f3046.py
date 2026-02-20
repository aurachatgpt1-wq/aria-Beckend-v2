"""Debug: check if F3046 is in ChromaDB and test retrieval."""
import chromadb
import sys
sys.path.insert(0, '.')

client = chromadb.PersistentClient(path='data/chroma_db')
col = client.get_collection('documents')
print(f"Total chunks in DB: {col.count()}")

# 1. Search for F3046 with $contains
print("\n--- Keyword search for F3046 ---")
try:
    r = col.get(where_document={"$contains": "F3046"}, include=["documents", "metadatas"])
    print(f"F3046 chunks found: {len(r['ids'])}")
    for i in range(min(3, len(r['ids']))):
        meta = r['metadatas'][i]
        doc = r['documents'][i][:200]
        print(f"  [{i}] alarm_code={meta.get('alarm_code','N/A')}, type={meta.get('section_type','N/A')}")
        print(f"       {doc}")
except Exception as e:
    print(f"Error: {e}")

# 2. Search for F3046 in metadata
print("\n--- Metadata search for alarm_code=F3046 ---")
try:
    r2 = col.get(where={"alarm_code": "F3046"}, include=["documents", "metadatas"])
    print(f"Chunks with alarm_code=F3046: {len(r2['ids'])}")
    for i in range(min(3, len(r2['ids']))):
        meta = r2['metadatas'][i]
        doc = r2['documents'][i][:200]
        print(f"  [{i}] {meta}")
        print(f"       {doc}")
except Exception as e:
    print(f"Error: {e}")

# 3. Check what alarm codes exist around F30xx range
print("\n--- All alarm codes in F30xx range ---")
r3 = col.get(include=["metadatas"], limit=617)
alarm_codes = set()
for m in r3['metadatas']:
    ac = m.get('alarm_code', '')
    if ac and ac.startswith('F30'):
        alarm_codes.add(ac)
print(f"F30xx alarm codes: {sorted(alarm_codes)}")

# 4. Test the actual RAG pipeline retrieval
print("\n--- Testing RAG pipeline retrieve ---")
import asyncio
from aria.storage.chroma import ChromaVectorStore
from aria.embedding.ollama import OllamaEmbedder

embedder = OllamaEmbedder()
vs = ChromaVectorStore(embedder=embedder)
print(f"VS count: {vs.count()}")

keyword_results = vs.search_by_keyword("F3046", k=5)
print(f"search_by_keyword('F3046'): {len(keyword_results)} results")
for r in keyword_results[:3]:
    print(f"  score={r.score}, alarm_code={r.metadata.get('alarm_code','N/A')}")
    print(f"  content: {r.content[:150]}")

# 5. Test semantic search too
print("\n--- Semantic search ---")
emb = embedder.embed_text("Ho un allarme F3046")
semantic = vs.search(emb, k=3)
print(f"Semantic results: {len(semantic)}")
for r in semantic[:3]:
    print(f"  score={r.score:.4f}, alarm_code={r.metadata.get('alarm_code','N/A')}")
    print(f"  content: {r.content[:150]}")
