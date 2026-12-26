"""Compare market prices on common trading dates"""

import pandas as pd

from config import TICKERS


def to_wide_prices(long: pd.DataFrame, value: str = "adj_close"):
    wide = long.pivot(index="date", columns="ticker", values=value)
    return wide.reindex(columns=TICKERS).sort_index()


def align_prices(wide: pd.DataFrame):
    aligned = wide.dropna()
    if aligned.empty:
        raise ValueError("No common trading dates across the three series")
    return aligned, len(wide) - len(aligned)
