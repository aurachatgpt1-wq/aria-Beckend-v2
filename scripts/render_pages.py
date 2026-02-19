"""
Re-extract PDF pages as full-page renders (not embedded images).

This captures ALL content including:
- Technical diagrams
- Numbered annotations (1, 2, 3, 7, 7a, 10a, etc.)
- Callout lines and arrows
- Text labels

Uses PyMuPDF page.get_pixmap() to rasterize complete pages at high DPI.
"""

import fitz
import json
import os
import shutil
from pathlib import Path

PDF_PATH = "./data/maintenance_manual_rev01.pdf"
OUTPUT_DIR = Path("./data/images")
DPI = 200  # High resolution for readable annotations
MIN_IMAGE_SIZE = 100  # Skip pages with only tiny images


def has_meaningful_images(page, doc):
    """Check if page has meaningful technical images (not just small icons)."""
    images = page.get_images(full=True)
    for img in images:
        xref = img[0]
        try:
            base = doc.extract_image(xref)
            w, h = base['width'], base['height']
            # Skip header/footer logos (exact size match)
            if w == 747 and h == 149:
                continue
            # Must be a reasonably sized image
            if w >= MIN_IMAGE_SIZE and h >= MIN_IMAGE_SIZE and len(base['image']) >= 3000:
                return True
        except Exception:
            continue
    return False


def get_page_topic(page):
    """Extract the main topic/title from page text."""
    text = page.get_text().strip()
    lines = text.split('\n')
    for line in lines:
        line = line.strip()
        if len(line) > 5 and 'MAINTENANCE MANUAL' not in line and 'Work nr' not in line and 'Page' not in line:
            return line[:100]
    return ""


def classify_section(text):
    """Classify page into a section category."""
    text_lower = text.lower()
    if 'spare part' in text_lower:
        return 'spare_parts'
    elif 'hydraulic' in text_lower:
        return 'maintenance'
    elif 'conveyor' in text_lower or 'belt' in text_lower:
        return 'maintenance'
    elif 'burner' in text_lower or 'combustion' in text_lower:
        return 'maintenance'
    elif 'lubrication' in text_lower or 'chain' in text_lower:
        return 'maintenance'
    elif 'danger' in text_lower or 'safety' in text_lower or 'risk' in text_lower:
        return 'safety'
    elif 'diagram' in text_lower or 'schema' in text_lower:
        return 'maintenance'
    return 'maintenance'


def main():
    doc = fitz.open(PDF_PATH)
    print(f"PDF: {len(doc)} pages")
    
    # Clear old images
    if OUTPUT_DIR.exists():
        # Remove old extracted images but keep directory
        for f in OUTPUT_DIR.iterdir():
            if f.is_file():
                f.unlink()
        print("Cleared old images")
    else:
        OUTPUT_DIR.mkdir(parents=True)
    
    index = []
    rendered_count = 0
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        
        # Only render pages that have meaningful images
        if not has_meaningful_images(page, doc):
            continue
        
        text = page.get_text().strip()
        topic = get_page_topic(page)
        section = classify_section(text)
        
        # Render full page at high DPI
        zoom = DPI / 72  # PDF default is 72 DPI
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        
        # Save as PNG for quality (annotations need sharp text)
        filename = f"page{page_num + 1:02d}_full_{pix.width}x{pix.height}.png"
        filepath = OUTPUT_DIR / filename
        pix.save(str(filepath))
        
        size_kb = filepath.stat().st_size / 1024
        rendered_count += 1
        
        print(f"  P{page_num + 1:02d} [{section}] {topic[:55]} -> {filename} ({size_kb:.0f}KB)")
        
        index.append({
            "page": page_num + 1,
            "topic": topic,
            "section": section,
            "images": [filename],
            "image_count": 1,
        })
    
    # Save index
    index_path = OUTPUT_DIR / "index.json"
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)
    
    print(f"\nDone! Rendered {rendered_count} pages as full-page images")
    print(f"Index: {index_path}")
    
    doc.close()


if __name__ == "__main__":
    main()
