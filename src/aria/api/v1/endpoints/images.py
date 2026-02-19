"""Image serving endpoints for technical diagrams from maintenance manual."""

import json
import logging
import os
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse

logger = logging.getLogger(__name__)
router = APIRouter(tags=["images"])

# Path to extracted images - resolve from project root
# The server runs from the project root, so use relative path
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
IMAGES_DIR = _PROJECT_ROOT / "data" / "images"
INDEX_FILE = IMAGES_DIR / "index.json"

# Fallback: if __file__ based path doesn't work, try CWD
if not IMAGES_DIR.exists():
    IMAGES_DIR = Path.cwd() / "data" / "images"
    INDEX_FILE = IMAGES_DIR / "index.json"


def _load_index() -> list:
    """Load the image index."""
    if not INDEX_FILE.exists():
        return []
    with open(INDEX_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


@router.get("/images/search")
async def search_images(
    q: str = Query(..., description="Search query (component name, section, page topic)"),
    limit: int = Query(10, description="Max results"),
):
    """Search for technical images by topic, component, or section.
    
    Examples:
    - /v1/images/search?q=conveyor
    - /v1/images/search?q=burner
    - /v1/images/search?q=spare parts
    - /v1/images/search?q=hydraulic
    - /v1/images/search?q=lubrication
    """
    index = _load_index()
    if not index:
        return JSONResponse(content={"results": [], "message": "No image index found"})
    
    q_lower = q.lower()
    results = []
    
    for entry in index:
        topic_lower = entry.get("topic", "").lower()
        section = entry.get("section", "")
        
        # Score relevance
        score = 0
        if q_lower in topic_lower:
            score += 10
        for word in q_lower.split():
            if word in topic_lower:
                score += 5
            if word in section:
                score += 3
        
        if score > 0:
            # Build image URLs
            image_urls = []
            for img_file in entry.get("images", []):
                image_urls.append({
                    "filename": img_file,
                    "url": f"/v1/images/file/{img_file}",
                })
            
            results.append({
                "page": entry["page"],
                "topic": entry["topic"],
                "section": entry["section"],
                "score": score,
                "images": image_urls,
            })
    
    # Sort by score descending
    results.sort(key=lambda x: x["score"], reverse=True)
    results = results[:limit]
    
    return JSONResponse(content={
        "query": q,
        "total_results": len(results),
        "results": results,
    })


@router.get("/images/file/{filename}")
async def get_image(filename: str):
    """Serve a specific image file."""
    # Security: prevent path traversal
    if ".." in filename or "/" in filename or "\\" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")
    
    file_path = IMAGES_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"Image not found: {filename}")
    
    # Determine media type
    ext = file_path.suffix.lower()
    media_types = {
        ".png": "image/png",
        ".jpeg": "image/jpeg",
        ".jpg": "image/jpeg",
    }
    media_type = media_types.get(ext, "application/octet-stream")
    
    return FileResponse(file_path, media_type=media_type)


@router.get("/images/pages")
async def list_pages_with_images():
    """List all pages that have technical images."""
    index = _load_index()
    
    sections = {}
    for entry in index:
        section = entry.get("section", "general")
        if section not in sections:
            sections[section] = []
        sections[section].append({
            "page": entry["page"],
            "topic": entry["topic"],
            "image_count": entry["image_count"],
        })
    
    return JSONResponse(content={
        "total_pages_with_images": len(index),
        "sections": sections,
    })


@router.get("/images/page/{page_num}")
async def get_page_images(page_num: int):
    """Get all images from a specific page."""
    index = _load_index()
    
    for entry in index:
        if entry["page"] == page_num:
            image_urls = []
            for img_file in entry.get("images", []):
                file_path = IMAGES_DIR / img_file
                if file_path.exists():
                    size_kb = file_path.stat().st_size / 1024
                    image_urls.append({
                        "filename": img_file,
                        "url": f"/v1/images/file/{img_file}",
                        "size_kb": round(size_kb, 1),
                    })
            
            return JSONResponse(content={
                "page": page_num,
                "topic": entry["topic"],
                "section": entry["section"],
                "images": image_urls,
            })
    
    raise HTTPException(status_code=404, detail=f"No images found for page {page_num}")
