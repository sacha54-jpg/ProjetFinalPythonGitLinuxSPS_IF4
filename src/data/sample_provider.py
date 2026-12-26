"""Offline sample: dated Yahoo snapshot, never presented as LIVE data."""

from pathlib import Path

import pandas as pd

from config import SAMPLE_PATH
from data.schema import CANONICAL_COLUMNS

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_sample_prices(path: str | Path | None = None) -> pd.DataFrame:
    """Read canonical rows from a CSV file (the versioned snapshot by default)."""
    source = PROJECT_ROOT / SAMPLE_PATH if path is None else Path(path)
    frame = pd.read_csv(source)

    missing_columns = [column for column in CANONICAL_COLUMNS if column not in frame.columns]
    if missing_columns:
        raise ValueError(f"Missing columns in {source.name}: {', '.join(missing_columns)}")

    frame["date"] = pd.to_datetime(frame["date"])
    return frame[CANONICAL_COLUMNS]
