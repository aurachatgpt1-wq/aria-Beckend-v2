"""
Smart ingestion script for MAINTENANCE MANUAL - BKR-G-L 4000x32

This script performs intelligent ingestion:
1. Extracts PDF to markdown (preserving structure)
2. Pre-processes sections with metadata enrichment
3. Uses optimized chunk sizes for maintenance content
4. Adds section-type metadata for better retrieval
"""

import sys
import os
import re
import logging

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def classify_section(text: str) -> str:
    """Classify a chunk into a section type for better retrieval."""
    text_lower = text.lower()
    
    # Alarm-related content
    if re.search(r'\bF\d{3,}\b', text) or 'alarm' in text_lower or 'allarme' in text_lower:
        return 'alarm'
    
    # Maintenance procedures
    if any(w in text_lower for w in ['maintenance', 'manutenzione', 'lubrication', 'lubrificazione',
                                      'inspection', 'ispezione', 'cleaning', 'pulizia']):
        return 'maintenance'
    
    # Spare parts / components
    if any(w in text_lower for w in ['spare', 'ricambio', 'part number', 'codice', 'component',
                                      'componente', 'motor', 'motore', 'bearing', 'cuscinetto']):
        return 'component'
    
    # Electrical / wiring
    if any(w in text_lower for w in ['electrical', 'elettrico', 'wiring', 'cablaggio', 'circuit',
                                      'circuito', 'inverter', 'plc', 'sensor', 'sensore']):
        return 'electrical'
    
    # Safety
    if any(w in text_lower for w in ['safety', 'sicurezza', 'emergency', 'emergenza', 'lockout',
                                      'loto', 'danger', 'pericolo', 'warning', 'avvertenza']):
        return 'safety'
    
    # Recipes / operation
    if any(w in text_lower for w in ['recipe', 'ricetta', 'temperature', 'temperatura',
                                      'speed', 'velocità', 'parameter', 'parametro']):
        return 'operation'
    
    # Troubleshooting
    if any(w in text_lower for w in ['troubleshoot', 'diagnos', 'problem', 'fault', 'guasto',
                                      'cause', 'remedy', 'solution', 'soluzione']):
        return 'troubleshooting'
    
    return 'general'


def extract_component_codes(text: str) -> list:
    """Extract component/motor codes from text."""
    codes = []
    # Motor codes like 102M2, 816M2, etc.
    codes.extend(re.findall(r'\b\d{2,4}[A-Z]{1,3}\d{0,2}\b', text))
    # Alarm codes like F3046
    codes.extend(re.findall(r'\bF\d{3,}\b', text, re.IGNORECASE))
    # ERGO codes
    codes.extend(re.findall(r'\bERGO[\s-]?\d+\b', text, re.IGNORECASE))
    return list(set(codes))


def main():
    pdf_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'maintenance_manual_rev01.pdf')
    
    if not os.path.exists(pdf_path):
        logger.error(f"PDF not found: {pdf_path}")
        sys.exit(1)
    
    logger.info(f"=== INGESTION: MAINTENANCE MANUAL Rev.01 ===")
    logger.info(f"PDF: {pdf_path}")
    
    # Step 1: Extract PDF to markdown
    logger.info("Step 1: Extracting PDF to markdown...")
    try:
        import pymupdf4llm
        import fitz
        
        md_text = pymupdf4llm.to_markdown(pdf_path)
        logger.info(f"Extracted {len(md_text)} characters from PDF")
        
        # Also get page count
        doc = fitz.open(pdf_path)
        total_pages = len(doc)
        doc.close()
        logger.info(f"PDF has {total_pages} pages")
        
    except Exception as e:
        logger.error(f"PDF extraction failed: {e}")
        sys.exit(1)
    
    # Step 2: Pre-process - clean and enhance the text
    logger.info("Step 2: Pre-processing text...")
    
    # Remove excessive whitespace but preserve structure
    md_text = re.sub(r'\n{4,}', '\n\n\n', md_text)
    # Remove page headers/footers (common patterns)
    md_text = re.sub(r'MAINTENANCE MANUAL.*?Work nr.*?\d{4}-\d+\s*\n', '', md_text)
    md_text = re.sub(r'Page \d+ of \d+', '', md_text)
    md_text = re.sub(r'\d+/\d+\s*\n', '', md_text)
    
    logger.info(f"Cleaned text: {len(md_text)} characters")
    
    # Step 3: Chunk with optimal settings
    logger.info("Step 3: Chunking with optimized settings...")
    
    from aria.chunking.recursive import RecursiveChunker
    from aria.ingestion.loaders.base import RawDocument
    
    # Use slightly larger chunks for maintenance manual (more context per chunk)
    chunker = RecursiveChunker(
        chunk_size=600,      # Larger than default 500 for more context
        chunk_overlap=250,   # More overlap to avoid losing context at boundaries
        separators=[
            "\n\n\n",        # Major section breaks
            "\n\n",          # Paragraph breaks
            "\n",            # Line breaks
            ". ",            # Sentence breaks
            " ",             # Word breaks
        ]
    )
    
    # Create document with rich metadata
    import hashlib
    with open(pdf_path, 'rb') as f:
        file_hash = hashlib.md5(f.read()).hexdigest()
    
    raw_doc = RawDocument(
        content=md_text,
        metadata={
            'source': pdf_path,
            'filename': 'MAINTENANCE_MANUAL_BKR-G-L_4000x32_Rev01.pdf',
            'file_hash': file_hash,
            'file_id': file_hash[:12],
            'total_pages': total_pages,
            'document_type': 'maintenance_manual',
            'machine': 'BKR-G-L 4000x32',
            'work_number': '2023-108',
        },
        source=pdf_path,
    )
    
    chunks = chunker.chunk(raw_doc)
    logger.info(f"Created {len(chunks)} chunks")
    
    # Step 4: Enrich each chunk with section metadata
    logger.info("Step 4: Enriching chunks with metadata...")
    for chunk in chunks:
        section_type = classify_section(chunk.content)
        component_codes = extract_component_codes(chunk.content)
        
        chunk.metadata['section_type'] = section_type
        chunk.metadata['document_type'] = 'maintenance_manual'
        chunk.metadata['machine'] = 'BKR-G-L 4000x32'
        if component_codes:
            chunk.metadata['component_codes'] = ','.join(component_codes[:10])  # Limit to 10
    
    # Log distribution
    section_counts = {}
    for chunk in chunks:
        st = chunk.metadata.get('section_type', 'unknown')
        section_counts[st] = section_counts.get(st, 0) + 1
    
    logger.info("Chunk distribution by section type:")
    for st, count in sorted(section_counts.items(), key=lambda x: -x[1]):
        logger.info(f"  {st}: {count} chunks")
    
    # Step 5: Embed and store
    logger.info("Step 5: Embedding chunks (this may take a few minutes)...")
    
    from aria.embedding.ollama import OllamaEmbedder
    from aria.storage.chroma import ChromaVectorStore
    
    embedder = OllamaEmbedder()
    vector_store = ChromaVectorStore(embedder=embedder)
    
    # Check current count
    initial_count = vector_store.count()
    logger.info(f"Current chunks in database: {initial_count}")
    
    # Embed in batches
    batch_size = 20
    total_stored = 0
    texts = [chunk.content for chunk in chunks]
    
    for i in range(0, len(texts), batch_size):
        batch_end = min(i + batch_size, len(texts))
        batch_texts = texts[i:batch_end]
        batch_chunks = chunks[i:batch_end]
        
        logger.info(f"  Embedding batch {i//batch_size + 1}/{(len(texts)-1)//batch_size + 1} "
                    f"({len(batch_texts)} chunks)...")
        
        embeddings = embedder.embed_batch(batch_texts)
        ids = vector_store.add_chunks(batch_chunks, embeddings)
        total_stored += len(ids)
    
    # Final count
    final_count = vector_store.count()
    
    logger.info(f"\n{'='*60}")
    logger.info(f"=== INGESTION COMPLETE ===")
    logger.info(f"PDF: MAINTENANCE MANUAL Rev.01")
    logger.info(f"Pages: {total_pages}")
    logger.info(f"Chunks created: {len(chunks)}")
    logger.info(f"Chunks stored: {total_stored}")
    logger.info(f"Database: {initial_count} -> {final_count} chunks")
    logger.info(f"{'='*60}")


if __name__ == '__main__':
    main()
