"""Build image index from extracted PDF images."""
import fitz
import json
import os

doc = fitz.open('./data/maintenance_manual_rev01.pdf')
index = []

for page_num in range(len(doc)):
    page = doc[page_num]
    text = page.get_text().strip()
    images = page.get_images(full=True)
    
    meaningful = []
    for img in images:
        xref = img[0]
        base = doc.extract_image(xref)
        w, h = base['width'], base['height']
        if w == 747 and h == 149:
            continue
        if w < 100 and h < 100:
            continue
        if len(base['image']) < 3000:
            continue
        meaningful.append({'width': w, 'height': h, 'ext': base['ext']})
    
    if not meaningful:
        continue
    
    lines = text.split('\n')
    topic = ''
    for line in lines:
        line = line.strip()
        if len(line) > 10 and 'MAINTENANCE MANUAL' not in line and 'Work nr' not in line:
            topic = line[:100]
            break
    
    section = 'general'
    text_lower = text.lower()
    if 'spare part' in text_lower or 'code' in text_lower:
        section = 'spare_parts'
    elif 'maintenance' in text_lower or 'lubrication' in text_lower:
        section = 'maintenance'
    elif 'hydraulic' in text_lower or 'diagram' in text_lower:
        section = 'diagram'
    elif 'danger' in text_lower or 'safety' in text_lower or 'risk' in text_lower:
        section = 'safety'
    elif 'burner' in text_lower or 'blower' in text_lower or 'conveyor' in text_lower:
        section = 'component'
    
    img_files = [f for f in os.listdir('./data/images') if f.startswith(f'page{page_num+1:02d}_')]
    
    index.append({
        'page': page_num + 1,
        'topic': topic,
        'section': section,
        'images': img_files,
        'image_count': len(meaningful)
    })

with open('./data/images/index.json', 'w', encoding='utf-8') as f:
    json.dump(index, f, indent=2, ensure_ascii=False)

print(f"Index created: {len(index)} pages with images")
for entry in index[:15]:
    p = entry['page']
    s = entry['section']
    t = entry['topic'][:60]
    c = entry['image_count']
    print(f"  P{p} [{s}] {t} ({c} imgs)")

doc.close()
