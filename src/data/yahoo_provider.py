"""Yahoo Finance provider: downloads prices and converts them to canonical rows."""

import pandas as pd

from data.schema import CANONICAL_COLUMNS

YAHOO_COLUMNS = {
    "Open": "open",
    "High": "high",
    "Low": "low",
    "Close": "close",
    "Adj Close": "adj_close",
    "Volume": "volume",
}


class ProviderError(RuntimeError):
    """Raised when the data source returns nothing usable."""


def normalize_yahoo_frame(raw: pd.DataFrame, ticker: str) -> pd.DataFrame:
    """Convert a yfinance DataFrame to canonical rows for one ticker."""
    if raw is None or raw.empty:
        raise ProviderError(f"No Yahoo data for {ticker}")

    frame = raw.copy()
    # Recent yfinance versions return two column levels (Price, Ticker): keep the first one.
    if isinstance(frame.columns, pd.MultiIndex):
        frame.columns = frame.columns.get_level_values(0)
    frame = frame.rename(columns=YAHOO_COLUMNS)

    if "adj_close" not in frame.columns:
        frame["adj_close"] = frame["close"]

    frame["date"] = pd.to_datetime(frame.index).tz_localize(None).normalize()
    frame["ticker"] = ticker
    frame["volume"] = frame["volume"].fillna(0).astype("int64")

    frame = frame[CANONICAL_COLUMNS].sort_values("date").reset_index(drop=True)
    frame.columns.name = None
    return frame
