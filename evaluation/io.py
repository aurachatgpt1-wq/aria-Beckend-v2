import json
import logging
from typing import Any, Dict, List

logger = logging.getLogger("RAG_EVAL_LANGCHAIN")


def load_dataset(path: str) -> List[Dict[str, Any]]:
    """Load the golden dataset from JSON."""
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
            logger.info(f"Loaded {len(data)} test cases from {path}")
            return data
    except Exception as exc:
        logger.error(f"Failed to load dataset from {path}: {exc}")
        return []
