"""Analyze what alarm/procedure knowledge exists in ChromaDB."""
import re
import chromadb

client = chromadb.PersistentClient(path="data/chroma_db")
col = client.get_collection("documents")

# Get ALL documents
all_docs = col.get(include=["documents", "metadatas"])
total = len(all_docs["ids"])
print(f"Total chunks: {total}")

# Find all alarm codes mentioned
alarm_pattern = r'\bF\d{3,5}\b'
alarm_map = {}  # alarm_code -> list of chunk snippets
procedure_chunks = []
component_chunks = []

for i, doc in enumerate(all_docs["documents"]):
    codes = set(re.findall(alarm_pattern, doc, re.IGNORECASE))
    for code in codes:
        code = code.upper()
        if code not in alarm_map:
            alarm_map[code] = []
        alarm_map[code].append({
            "chunk_id": all_docs["ids"][i],
            "snippet": doc[:150],
            "length": len(doc),
            "metadata": all_docs["metadatas"][i] if all_docs["metadatas"] else {}
        })
    
    # Check for procedural content
    proc_keywords = ["step", "procedur", "instruc", "how to", "manual command", 
                     "access request", "loto", "reset", "check", "verify",
                     "verifica", "controllo", "procedura", "passo"]
    if any(kw in doc.lower() for kw in proc_keywords):
        procedure_chunks.append(i)
    
    # Check for component codes
    comp_pattern = r'\b\d{3}[A-Z]\d+\b'
    if re.search(comp_pattern, doc):
        component_chunks.append(i)

print(f"\n{'='*60}")
print(f"ALARM CODES FOUND: {len(alarm_map)}")
print(f"{'='*60}")

# Sort by code
for code in sorted(alarm_map.keys()):
    chunks = alarm_map[code]
    print(f"\n{code}: {len(chunks)} chunk(s)")
    for c in chunks[:2]:  # Show first 2
        print(f"  -> {c['snippet'][:100]}...")

print(f"\n{'='*60}")
print(f"PROCEDURAL CHUNKS: {len(procedure_chunks)}/{total}")
print(f"COMPONENT CHUNKS: {len(component_chunks)}/{total}")
print(f"{'='*60}")

# Analyze content depth - how much detail per alarm?
print(f"\n{'='*60}")
print("ALARM COVERAGE DEPTH")
print(f"{'='*60}")
well_covered = []  # >500 chars of content
poorly_covered = []  # <200 chars
for code, chunks in sorted(alarm_map.items()):
    total_chars = sum(c["length"] for c in chunks)
    if total_chars > 500:
        well_covered.append((code, total_chars, len(chunks)))
    else:
        poorly_covered.append((code, total_chars, len(chunks)))

print(f"\nWell covered ({len(well_covered)} alarms, >500 chars):")
for code, chars, n in well_covered[:20]:
    print(f"  {code}: {chars} chars across {n} chunks")

print(f"\nPoorly covered ({len(poorly_covered)} alarms, <500 chars):")
for code, chars, n in poorly_covered[:20]:
    print(f"  {code}: {chars} chars across {n} chunks")

# Show a sample alarm chunk in full to understand data quality
print(f"\n{'='*60}")
print("SAMPLE: Full content of first F3046 chunk (if exists)")
print(f"{'='*60}")
if "F3046" in alarm_map:
    chunk_id = alarm_map["F3046"][0]["chunk_id"]
    idx = all_docs["ids"].index(chunk_id)
    print(all_docs["documents"][idx])
else:
    # Show first alarm we find
    first_code = sorted(alarm_map.keys())[0] if alarm_map else None
    if first_code:
        chunk_id = alarm_map[first_code][0]["chunk_id"]
        idx = all_docs["ids"].index(chunk_id)
        print(f"No F3046 found, showing {first_code}:")
        print(all_docs["documents"][idx])

# Check SOP/diagnostic guide chunks
print(f"\n{'='*60}")
print("SOP/DIAGNOSTIC GUIDE CHUNKS")  
print(f"{'='*60}")
for i, meta in enumerate(all_docs["metadatas"]):
    if meta and meta.get("doc_type") == "SOP":
        print(f"\nSOP chunk: {all_docs['ids'][i]}")
        print(f"  {all_docs['documents'][i][:200]}...")
