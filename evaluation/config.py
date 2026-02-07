from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = Path(__file__).resolve().parent / "data"
RESULTS_DIR = Path(__file__).resolve().parent / "results"
DEFAULT_DATASET_PATH = DATA_DIR / "golden_dataset.json"
DEFAULT_OUTPUT_PATH = RESULTS_DIR / "langchain_eval_results.csv"
