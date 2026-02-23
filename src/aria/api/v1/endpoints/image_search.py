"""Image search for inline technical drawings in chat responses.

Searches the image index (generated from PDF manual pages) for
page renders relevant to the user's query. Handles Italian queries
against English index topics using a translation mapping.
"""

import json
import logging
import re
from pathlib import Path

logger = logging.getLogger(__name__)

# Italian → English keyword mappings for technical terms
_IT_EN_MAP: dict[str, list[str]] = {
    'pompa': ['pump', 'hydraulic'],
    'idraulica': ['hydraulic', 'hydraulic unit'],
    'idraulico': ['hydraulic', 'hydraulic unit'],
    'sensore': ['sensor', 'pressure'],
    'pressione': ['pressure'],
    'bruciatore': ['burner', 'combustion'],
    'catena': ['chain', 'chain lubrication'],
    'nastro': ['belt', 'conveyor'],
    'trasportatore': ['conveyor'],
    'convogliatore': ['conveyor'],
    'forno': ['oven'],
    'motore': ['motor', 'drive'],
    'cuscinetto': ['bearing'],
    'albero': ['shaft'],
    'ingranaggio': ['gear'],
    'lubrificazione': ['lubrication'],
    'vapore': ['steam'],
    'valvola': ['valve', 'damper'],
    'serranda': ['damper'],
    'porta': ['door', 'inspection'],
    'ispezione': ['inspection', 'door'],
    'ventilatore': ['fan', 'turbulence'],
    'ventola': ['fan', 'turbulence'],
    'turbolenza': ['turbulence'],
    'camera': ['chamber', 'combustion'],
    'combustione': ['combustion', 'chamber', 'burner'],
    'pietra': ['stone', 'stone plate'],
    'piastra': ['plate', 'stone plate'],
    'spazzola': ['brush'],
    'tenda': ['curtain'],
    'pannello': ['panel', 'relief'],
    'sicurezza': ['safety', 'protection', 'risk'],
    'protezione': ['protection'],
    'rischio': ['risk'],
    'elettrico': ['electrical', 'voltage'],
    'elettrica': ['electrical', 'voltage'],
    'ricambi': ['spare', 'spare parts'],
    'ricambio': ['spare', 'spare parts'],
    'manutenzione': ['maintenance'],
    'alimentazione': ['infeed'],
    'ingresso': ['infeed'],
    'uscita': ['outfeed'],
    'scarico': ['outfeed'],
    'gruppo': ['group', 'unit'],
    'traino': ['drive'],
    'rinvio': ['idler', 'deflection'],
    'folle': ['idler'],
    'deviazione': ['deflection'],
}

# Common Italian stop words to skip during search
_STOP_WORDS = frozenset({
    'il', 'lo', 'la', 'le', 'gli', 'un', 'una', 'di', 'del', 'della',
    'che', 'non', 'con', 'per', 'ho', 'ha', 'sono', 'è', 'come', 'dove',
    'qual', 'cosa', 'mi', 'si', 'ci', 'se', 'ma', 'anche', 'più', 'molto',
    'sul', 'sui', 'sulla', 'sulle', 'nel', 'nella', 'nei', 'nelle', 'al',
    'alla', 'alle', 'dal', 'dalla', 'dei', 'degli', 'delle', 'problema',
    'problemi', 'errore', 'allarme', 'the', 'a', 'an', 'is', 'in', 'on',
    'and', 'or', 'of', 'to', 'for', 'from', 'this', 'that', 'with',
    'trova', 'trovare', 'vedere', 'mostrare', 'quale', 'quali',
})


def _get_images_dir() -> Path:
    """Get the images directory path."""
    project_root = Path(__file__).resolve().parent.parent.parent.parent.parent
    images_dir = project_root / "data" / "images"
    if not images_dir.exists():
        images_dir = Path.cwd() / "data" / "images"
    return images_dir


def _load_image_index() -> list:
    """Load the image index from disk."""
    index_file = _get_images_dir() / "index.json"
    if not index_file.exists():
        return []
    try:
        with open(index_file, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def search_images_for_query(query: str, max_results: int = 2) -> list[dict]:
    """Search image index for page renders relevant to the user's query.

    Images are full-page PDF renders with all annotations included.
    Handles Italian queries against English index topics using translation mapping.

    Args:
        query: The user's query text.
        max_results: Maximum number of image results to return.

    Returns:
        List of dicts: [{url, topic, page, filename}, ...]
    """
    index = _load_image_index()
    if not index:
        return []

    q_lower = query.lower()
    query_words = [w for w in re.findall(r'\b\w+\b', q_lower)
                   if len(w) >= 3 and w not in _STOP_WORDS]

    if not query_words:
        return []

    # Expand query words with English translations
    search_terms = set(query_words)
    for word in query_words:
        if word in _IT_EN_MAP:
            search_terms.update(_IT_EN_MAP[word])

    logger.info(f"Image search: query_words={query_words}, expanded_terms={search_terms}")

    scored_results = []

    for entry in index:
        topic_lower = entry.get("topic", "").lower()
        section = entry.get("section", "").lower()

        score = 0
        matched_terms = 0

        for term in search_terms:
            if term in topic_lower:
                score += 10
                matched_terms += 1
            if term in section:
                score += 3
                matched_terms += 1

        if matched_terms >= 2:
            score += 5 * matched_terms

        if score > 0 and entry.get("images"):
            scored_results.append({
                "score": score,
                "topic": entry["topic"],
                "page": entry["page"],
                "section": entry["section"],
                "images": entry["images"],
            })

    scored_results.sort(key=lambda x: x["score"], reverse=True)

    result_images = []
    for entry in scored_results:
        for img_file in entry["images"]:
            if len(result_images) >= max_results:
                break
            result_images.append({
                "url": f"/v1/images/file/{img_file}",
                "filename": img_file,
                "topic": entry["topic"],
                "page": entry["page"],
            })
        if len(result_images) >= max_results:
            break

    logger.info(f"Image search: found {len(result_images)} images for query '{query[:50]}'")
    return result_images


def build_image_block(images: list[dict]) -> str:
    """Build a special image block to append to the LLM response.

    Format: [IMG:url|topic|page] markers the frontend will parse and render.
    """
    if not images:
        return ""

    block = "\n\n**Disegni tecnici dal manuale:**\n"
    for img in images:
        block += f'[IMG:{img["url"]}|{img["topic"]}|{img["page"]}]\n'
    return block
