import argparse
import asyncio
import logging
from pathlib import Path

from aria.core.config import Settings
from evaluation.config import DEFAULT_DATASET_PATH, DEFAULT_OUTPUT_PATH
from evaluation.io import load_dataset
from evaluation.runner import run_evaluation

logger = logging.getLogger("RAG_EVAL_LANGCHAIN")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run RAG evaluation")
    parser.add_argument(
        "--dataset",
        default=str(DEFAULT_DATASET_PATH),
        help="Path to golden_dataset.json",
    )
    parser.add_argument(
        "--output",
        default=str(DEFAULT_OUTPUT_PATH),
        help="Path to output CSV",
    )
    return parser


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler()],
    )

    args = build_parser().parse_args()
    dataset_path = Path(args.dataset)
    if not dataset_path.exists():
        logger.error(f"Dataset not found at {dataset_path}")
        return

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    data = load_dataset(str(dataset_path))
    if not data:
        logger.error("No dataset loaded; aborting evaluation.")
        return

    settings = Settings()
    asyncio.run(run_evaluation(data, settings, str(output_path)))


if __name__ == "__main__":
    main()
