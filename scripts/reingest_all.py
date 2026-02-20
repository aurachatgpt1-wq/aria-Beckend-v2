"""
Complete re-ingestion script for ALL documents with improved chunking.

Improvements over original:
1. Ingests Operator_manual.pdf (alarm codes, HMI, procedures)
2. Section-aware chunking: keeps alarm blocks intact
3. Adds section headers as context prefix to each chunk
4. Filters out garbage chunks (tiny table fragments)
5. Enriches SOP chunks with proper metadata
6. Larger chunks (1000 chars) with more overlap (300) for better context
"""

import sys
import os
import re
import hashlib
import logging

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from pathlib import Path
from aria.chunking.recursive import RecursiveChunker
from aria.chunking.base import Chunk
from aria.embedding.ollama import OllamaEmbedder
from aria.storage.chroma import ChromaVectorStore
from aria.ingestion.loaders.base import RawDocument


# ─── CONFIG ──────────────────────────────────────────────────────────────────

MIN_CHUNK_SIZE = 80       # Discard chunks smaller than this (garbage filter)
CHUNK_SIZE = 800          # Good balance of context vs embedding window
CHUNK_OVERLAP = 200       # Overlap to avoid losing context at boundaries
BATCH_SIZE = 10           # Smaller batches to avoid exceeding embedding context

DATA_DIR = Path(os.path.dirname(__file__)) / '..' / 'data'


# ─── HELPERS ─────────────────────────────────────────────────────────────────

def classify_section(text: str) -> str:
    """Classify a chunk into a section type for better retrieval."""
    text_lower = text.lower()
    
    if re.search(r'\bF\d{3,}\b', text) or 'alarm' in text_lower or 'allarme' in text_lower:
        return 'alarm'
    if any(w in text_lower for w in ['maintenance', 'manutenzione', 'lubrication', 'lubrificazione',
                                      'inspection', 'ispezione', 'cleaning', 'pulizia']):
        return 'maintenance'
    if any(w in text_lower for w in ['spare', 'ricambio', 'part number', 'codice', 'component',
                                      'componente', 'motor', 'motore', 'bearing', 'cuscinetto']):
        return 'component'
    if any(w in text_lower for w in ['electrical', 'elettrico', 'wiring', 'cablaggio', 'circuit',
                                      'circuito', 'inverter', 'plc', 'sensor', 'sensore']):
        return 'electrical'
    if any(w in text_lower for w in ['safety', 'sicurezza', 'emergency', 'emergenza', 'lockout',
                                      'loto', 'danger', 'pericolo', 'warning', 'avvertenza']):
        return 'safety'
    if any(w in text_lower for w in ['recipe', 'ricetta', 'temperature', 'temperatura',
                                      'speed', 'velocità', 'parameter', 'parametro']):
        return 'operation'
    if any(w in text_lower for w in ['troubleshoot', 'diagnos', 'problem', 'fault', 'guasto',
                                      'cause', 'remedy', 'solution', 'soluzione']):
        return 'troubleshooting'
    if any(w in text_lower for w in ['hmi', 'screen', 'page', 'button', 'display', 'menu',
                                      'popup', 'pop-up', 'schermata', 'pulsante']):
        return 'hmi_operation'
    if any(w in text_lower for w in ['access request', 'door', 'porta', 'loto', 'lockout']):
        return 'access_safety'
    return 'general'


def extract_component_codes(text: str) -> list:
    """Extract component/motor codes from text."""
    codes = []
    codes.extend(re.findall(r'\b\d{2,4}[A-Z]{1,3}\d{0,2}\b', text))
    codes.extend(re.findall(r'\bF\d{3,}\b', text, re.IGNORECASE))
    codes.extend(re.findall(r'\bERGO[\s-]?\d+\b', text, re.IGNORECASE))
    return list(set(codes))


def extract_alarm_blocks(text: str) -> list[dict]:
    """Extract individual alarm blocks from operator manual text.
    
    Each alarm block contains: code, description, cause, reaction, remedy.
    These should be kept as single chunks, not split across boundaries.
    """
    # Pattern: F followed by digits, then alarm description
    alarm_pattern = r'(F\d{3,}[-–]\S+.*?)(?=F\d{3,}[-–]|\Z)'
    
    blocks = []
    for match in re.finditer(alarm_pattern, text, re.DOTALL):
        block_text = match.group(1).strip()
        if len(block_text) > MIN_CHUNK_SIZE:
            # Extract alarm code
            code_match = re.search(r'(F\d{3,})', block_text)
            code = code_match.group(1) if code_match else 'unknown'
            blocks.append({
                'code': code,
                'text': block_text,
                'type': 'alarm_block',
            })
    
    return blocks


def clean_pdf_text(text: str) -> str:
    """Clean extracted PDF text."""
    # Remove page headers
    text = re.sub(r'\d+/\d+\s*\n\s*HMI OPERATOR MANUAL.*?2023-108\s*\n?', '\n', text)
    text = re.sub(r'MAINTENANCE MANUAL.*?Work nr.*?\d{4}-\d+\s*\n', '\n', text)
    text = re.sub(r'Page \d+ of \d+', '', text)
    # Remove excessive whitespace but preserve structure
    text = re.sub(r'\n{4,}', '\n\n\n', text)
    text = re.sub(r' {3,}', ' ', text)
    return text.strip()


def chunk_with_section_context(text: str, base_metadata: dict, doc_type: str) -> list[Chunk]:
    """Smart chunking that preserves section context.
    
    For alarm sections: keeps each alarm as a single chunk.
    For other sections: uses recursive chunking with section header prefix.
    """
    chunks = []
    
    # 1. Extract alarm blocks first (keep them intact)
    alarm_blocks = extract_alarm_blocks(text)
    alarm_text_positions = set()
    
    for block in alarm_blocks:
        # Find position in text to exclude from regular chunking
        pos = text.find(block['text'][:50])
        if pos >= 0:
            alarm_text_positions.add((pos, pos + len(block['text'])))
        
        metadata = {
            **base_metadata,
            'section_type': 'alarm',
            'document_type': doc_type,
            'alarm_code': block['code'],
        }
        component_codes = extract_component_codes(block['text'])
        if component_codes:
            metadata['component_codes'] = ','.join(component_codes[:10])
        
        # If alarm block is very large, split it but keep context
        if len(block['text']) > CHUNK_SIZE * 1.5:
            chunker = RecursiveChunker(
                chunk_size=CHUNK_SIZE,
                chunk_overlap=CHUNK_OVERLAP,
                separators=["\n\n", "\n", ". ", " "]
            )
            sub_chunks = chunker.chunk_text(block['text'], metadata)
            # Add alarm code prefix to each sub-chunk for context
            for sc in sub_chunks:
                if not sc.content.startswith(f'{block["code"]}'):
                    sc.content = f'[Alarm {block["code"]}] {sc.content}'
                chunks.append(sc)
        else:
            chunks.append(Chunk(
                content=block['text'],
                metadata=metadata,
                chunk_id=len(chunks),
            ))
    
    # 2. Chunk remaining (non-alarm) text
    # Remove alarm blocks from text to avoid duplication
    remaining_text = text
    for block in sorted(alarm_blocks, key=lambda b: text.find(b['text'][:50]), reverse=True):
        pos = remaining_text.find(block['text'][:50])
        if pos >= 0:
            remaining_text = remaining_text[:pos] + remaining_text[pos + len(block['text']):]
    
    remaining_text = remaining_text.strip()
    
    if len(remaining_text) > MIN_CHUNK_SIZE:
        chunker = RecursiveChunker(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            separators=["\n\n\n", "\n\n", "\n", ". ", " "]
        )
        
        # Try to detect sections and add headers as context
        sections = re.split(r'\n(?=\d+(?:\.\d+)*\s+[A-Z])', remaining_text)
        
        for section in sections:
            section = section.strip()
            if len(section) < MIN_CHUNK_SIZE:
                continue
            
            # Extract section header if present
            header_match = re.match(r'^(\d+(?:\.\d+)*\s+[A-Z][A-Z\s]+)', section)
            section_header = header_match.group(1).strip() if header_match else ''
            
            section_meta = {
                **base_metadata,
                'document_type': doc_type,
            }
            
            sub_chunks = chunker.chunk_text(section, section_meta)
            
            for sc in sub_chunks:
                sc.metadata['section_type'] = classify_section(sc.content)
                sc.metadata['document_type'] = doc_type
                if section_header:
                    sc.metadata['section_header'] = section_header
                
                component_codes = extract_component_codes(sc.content)
                if component_codes:
                    sc.metadata['component_codes'] = ','.join(component_codes[:10])
                
                # Filter garbage chunks
                if len(sc.content.strip()) >= MIN_CHUNK_SIZE:
                    chunks.append(sc)
    
    return chunks


def chunk_sop_document(filepath: Path) -> list[Chunk]:
    """Chunk SOP markdown documents with section-aware splitting.
    
    SOPs have clear ## and ### headers that should be preserved.
    """
    content = filepath.read_text(encoding='utf-8')
    file_hash = hashlib.md5(content.encode()).hexdigest()
    
    base_metadata = {
        'filename': filepath.name,
        'source': str(filepath),
        'file_hash': file_hash,
        'file_id': file_hash[:12],
        'document_type': 'SOP',
        'doc_type': 'SOP',
        'category': 'troubleshooting_methodology',
        'machine': 'BKR-G-L 4000x32',
    }
    
    chunks = []
    
    # Split by ## headers (major sections)
    sections = re.split(r'\n(?=## )', content)
    
    chunker = RecursiveChunker(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " "]
    )
    
    for section in sections:
        section = section.strip()
        if len(section) < MIN_CHUNK_SIZE:
            continue
        
        # Extract section header
        header_match = re.match(r'^(##?\s+.+)', section)
        section_header = header_match.group(1).strip() if header_match else ''
        
        # For ### sub-sections, try to keep them as whole chunks
        sub_sections = re.split(r'\n(?=### )', section)
        
        for sub in sub_sections:
            sub = sub.strip()
            if len(sub) < MIN_CHUNK_SIZE:
                continue
            
            sub_header_match = re.match(r'^(###\s+.+)', sub)
            sub_header = sub_header_match.group(1).strip() if sub_header_match else section_header
            
            if len(sub) <= CHUNK_SIZE * 1.3:
                # Keep as single chunk
                meta = {
                    **base_metadata,
                    'section_type': classify_section(sub),
                    'section_header': sub_header,
                }
                component_codes = extract_component_codes(sub)
                if component_codes:
                    meta['component_codes'] = ','.join(component_codes[:10])
                
                chunks.append(Chunk(
                    content=sub,
                    metadata=meta,
                    chunk_id=len(chunks),
                ))
            else:
                # Split large sub-sections
                sub_chunks = chunker.chunk_text(sub, base_metadata)
                for sc in sub_chunks:
                    sc.metadata['section_type'] = classify_section(sc.content)
                    sc.metadata['section_header'] = sub_header
                    sc.metadata['document_type'] = 'SOP'
                    sc.metadata['doc_type'] = 'SOP'
                    
                    component_codes = extract_component_codes(sc.content)
                    if component_codes:
                        sc.metadata['component_codes'] = ','.join(component_codes[:10])
                    
                    # Add header prefix if not already present 
                    if sub_header and not sc.content.startswith(sub_header):
                        sc.content = f'[{sub_header}]\n{sc.content}'
                    
                    if len(sc.content.strip()) >= MIN_CHUNK_SIZE:
                        chunks.append(sc)
    
    return chunks


def embed_and_store(chunks: list[Chunk], embedder: OllamaEmbedder, vector_store: ChromaVectorStore,
                    label: str) -> int:
    """Embed and store chunks in batches."""
    if not chunks:
        return 0
    
    texts = [chunk.content for chunk in chunks]
    total_stored = 0
    
    for i in range(0, len(texts), BATCH_SIZE):
        batch_end = min(i + BATCH_SIZE, len(texts))
        batch_texts = texts[i:batch_end]
        batch_chunks = chunks[i:batch_end]
        
        batch_num = i // BATCH_SIZE + 1
        total_batches = (len(texts) - 1) // BATCH_SIZE + 1
        logger.info(f"  [{label}] Embedding batch {batch_num}/{total_batches} ({len(batch_texts)} chunks)...")
        
        try:
            embeddings = embedder.embed_batch(batch_texts)
            ids = vector_store.add_chunks(batch_chunks, embeddings)
            total_stored += len(ids)
        except Exception as e:
            logger.warning(f"  [{label}] Batch {batch_num} failed: {e}")
            # Try one-by-one for failed batch
            for j, (text, chunk) in enumerate(zip(batch_texts, batch_chunks)):
                try:
                    emb = embedder.embed_batch([text])
                    ids = vector_store.add_chunks([chunk], emb)
                    total_stored += len(ids)
                except Exception as e2:
                    logger.warning(f"  [{label}] Chunk {chunk.chunk_id} skipped ({len(text)} chars): {e2}")
    
    return total_stored


def main():
    logger.info("=" * 70)
    logger.info("COMPLETE RE-INGESTION WITH IMPROVED CHUNKING")
    logger.info("=" * 70)
    
    # Initialize components
    embedder = OllamaEmbedder()
    vector_store = ChromaVectorStore(embedder=embedder)
    
    # ─── STEP 0: CLEAR DATABASE ─────────────────────────────────────────
    initial_count = vector_store.count()
    logger.info(f"\nStep 0: Clearing database ({initial_count} existing chunks)...")
    
    import chromadb
    from aria.core.config import settings
    client = chromadb.PersistentClient(path=settings.CHROMA_DB_PATH)
    try:
        client.delete_collection("documents")
        logger.info("  Collection deleted.")
    except Exception:
        logger.info("  Collection didn't exist.")
    
    # Re-create collection and vector store
    client.create_collection("documents")
    vector_store = ChromaVectorStore(embedder=embedder)
    
    all_chunks = []
    
    # ─── STEP 1: OPERATOR MANUAL (most important - alarm codes!) ─────────
    operator_pdf = DATA_DIR / 'Operator_manual.pdf'
    if operator_pdf.exists():
        logger.info(f"\nStep 1: Operator Manual (HMI + Alarms)")
        logger.info(f"  File: {operator_pdf}")
        
        import fitz
        doc = fitz.open(str(operator_pdf))
        total_pages = len(doc)
        
        # Extract text page by page with page numbers
        full_text = ''
        for i in range(total_pages):
            page_text = doc[i].get_text()
            if page_text.strip():
                full_text += f'\n{page_text}'
        
        doc.close()
        
        full_text = clean_pdf_text(full_text)
        logger.info(f"  Extracted {len(full_text)} chars from {total_pages} pages")
        
        with open(str(operator_pdf), 'rb') as f:
            file_hash = hashlib.md5(f.read()).hexdigest()
        
        base_metadata = {
            'filename': 'Operator_manual.pdf',
            'source': str(operator_pdf),
            'file_hash': file_hash,
            'file_id': file_hash[:12],
            'machine': 'BKR-G-L 4000x32',
        }
        
        chunks = chunk_with_section_context(full_text, base_metadata, 'operator_manual')
        logger.info(f"  Created {len(chunks)} chunks")
        
        # Distribution
        from collections import Counter
        types = Counter(c.metadata.get('section_type', 'unknown') for c in chunks)
        logger.info(f"  Distribution: {dict(types)}")
        
        alarm_chunks = [c for c in chunks if c.metadata.get('section_type') == 'alarm']
        logger.info(f"  Alarm chunks: {len(alarm_chunks)}")
        
        all_chunks.extend(chunks)
    else:
        logger.warning(f"  Operator_manual.pdf NOT FOUND at {operator_pdf}")
    
    # ─── STEP 2: MAINTENANCE MANUAL Rev01 ────────────────────────────────
    maint_pdf = DATA_DIR / 'maintenance_manual_rev01.pdf'
    if maint_pdf.exists():
        logger.info(f"\nStep 2: Maintenance Manual Rev01")
        logger.info(f"  File: {maint_pdf}")
        
        import fitz
        
        # Use fitz directly — pymupdf4llm loses ~68% of text from this PDF
        doc = fitz.open(str(maint_pdf))
        total_pages = len(doc)
        md_text = ''
        for i in range(total_pages):
            page_text = doc[i].get_text()
            if page_text.strip():
                md_text += f'\n{page_text}'
        doc.close()
        
        md_text = clean_pdf_text(md_text)
        logger.info(f"  Extracted {len(md_text)} chars from {total_pages} pages")
        
        with open(str(maint_pdf), 'rb') as f:
            file_hash = hashlib.md5(f.read()).hexdigest()
        
        base_metadata = {
            'filename': 'MAINTENANCE_MANUAL_BKR-G-L_4000x32_Rev01.pdf',
            'source': str(maint_pdf),
            'file_hash': file_hash,
            'file_id': file_hash[:12],
            'total_pages': total_pages,
            'machine': 'BKR-G-L 4000x32',
        }
        
        chunks = chunk_with_section_context(md_text, base_metadata, 'maintenance_manual')
        logger.info(f"  Created {len(chunks)} chunks")
        
        types = Counter(c.metadata.get('section_type', 'unknown') for c in chunks)
        logger.info(f"  Distribution: {dict(types)}")
        
        all_chunks.extend(chunks)
    else:
        logger.warning(f"  maintenance_manual_rev01.pdf NOT FOUND")
    
    # ─── STEP 3: SKIP maintenance_manual.md (duplicate of Operator_manual.pdf) ─────
    logger.info(f"\nStep 3: Skipping maintenance_manual.md (duplicate of Operator_manual.pdf)")
    
    # ─── STEP 4: SOP DOCUMENTS ───────────────────────────────────────────
    sop_dir = DATA_DIR / 'sops'
    if sop_dir.exists():
        md_files = sorted(sop_dir.glob('*.md'))
        logger.info(f"\nStep 4: SOP Documents ({len(md_files)} files)")
        
        for md_file in md_files:
            logger.info(f"  Processing: {md_file.name}")
            chunks = chunk_sop_document(md_file)
            logger.info(f"    Created {len(chunks)} chunks")
            
            types = Counter(c.metadata.get('section_type', 'unknown') for c in chunks)
            logger.info(f"    Distribution: {dict(types)}")
            
            all_chunks.extend(chunks)
    
    # ─── STEP 5: EMBED AND STORE ALL ─────────────────────────────────────
    logger.info(f"\n{'='*70}")
    logger.info(f"Step 5: Embedding and storing {len(all_chunks)} total chunks")
    logger.info(f"{'='*70}")
    
    # Re-number chunk IDs and filter empty/problematic chunks
    filtered_chunks = []
    MAX_EMBED_LENGTH = 900  # Max chars for mxbai-embed-large (512 token context)
    
    for chunk in all_chunks:
        content = chunk.content.strip()
        # Skip empty, too short, or pure-whitespace chunks
        if len(content) < MIN_CHUNK_SIZE:
            continue
        # Skip chunks that are only table markup
        if content.count('|') > len(content) * 0.3:
            continue
        
        # Split chunks that exceed embedding model context length
        if len(content) > MAX_EMBED_LENGTH:
            # Split into sub-chunks
            sub_chunker = RecursiveChunker(
                chunk_size=CHUNK_SIZE,
                chunk_overlap=CHUNK_OVERLAP,
                separators=["\n\n", "\n", ". ", " "]
            )
            sub_chunks = sub_chunker.chunk_text(content, chunk.metadata.copy())
            for sc in sub_chunks:
                sc.content = sc.content.strip()
                if len(sc.content) >= MIN_CHUNK_SIZE:
                    sc.chunk_id = len(filtered_chunks)
                    filtered_chunks.append(sc)
        else:
            chunk.content = content
            chunk.chunk_id = len(filtered_chunks)
            chunk.total_chunks = len(all_chunks)
            filtered_chunks.append(chunk)
    
    logger.info(f"  Filtered: {len(all_chunks)} -> {len(filtered_chunks)} chunks (removed/split problematic ones)")
    all_chunks = filtered_chunks
    
    total_stored = embed_and_store(all_chunks, embedder, vector_store, "ALL")
    
    # ─── SUMMARY ─────────────────────────────────────────────────────────
    final_count = vector_store.count()
    
    logger.info(f"\n{'='*70}")
    logger.info(f"INGESTION COMPLETE")
    logger.info(f"{'='*70}")
    logger.info(f"Total chunks created: {len(all_chunks)}")
    logger.info(f"Total chunks stored: {total_stored}")
    logger.info(f"Database count: {final_count}")
    
    # Final distribution
    from collections import Counter
    all_types = Counter(c.metadata.get('section_type', 'unknown') for c in all_chunks)
    all_docs = Counter(c.metadata.get('document_type', 'unknown') for c in all_chunks)
    
    logger.info(f"\nBy document type:")
    for dt, count in all_docs.most_common():
        logger.info(f"  {dt}: {count}")
    
    logger.info(f"\nBy section type:")
    for st, count in all_types.most_common():
        logger.info(f"  {st}: {count}")
    
    # Check specific alarm codes
    alarm_codes_found = set()
    for chunk in all_chunks:
        codes = re.findall(r'\bF\d{3,}\b', chunk.content)
        alarm_codes_found.update(codes)
    
    logger.info(f"\nAlarm codes indexed: {len(alarm_codes_found)}")
    logger.info(f"Sample: {sorted(list(alarm_codes_found))[:20]}")
    
    logger.info(f"\n{'='*70}")


if __name__ == '__main__':
    main()
