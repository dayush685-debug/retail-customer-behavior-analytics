"""Project paths and access to the cleaned dataset."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "customershoppingbehavior.csv"
CLEAN_PATH = ROOT / "data" / "processed" / "customer_behavior_cleaned.csv"
REPORTS = ROOT / "reports"


def load_clean() -> pd.DataFrame:
    """Read the pipeline's output."""
    if not CLEAN_PATH.exists():
        raise FileNotFoundError(f"{CLEAN_PATH} is missing. Run src/run_pipeline.py first.")
    return pd.read_csv(CLEAN_PATH)
