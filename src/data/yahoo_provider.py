"""Yahoo Finance provider: downloads prices and converts them to canonical rows."""

import pandas as pd

from config import DEFAULT_PERIOD, YAHOO_SYMBOLS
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

    missing = [name for name in YAHOO_COLUMNS.values() if name not in frame.columns]
    if missing == ["adj_close"]:
        frame["adj_close"] = frame["close"]
    elif missing:
        raise ProviderError(f"Missing Yahoo columns for {ticker}: {', '.join(missing)}")

    frame["date"] = pd.to_datetime(frame.index).tz_localize(None).normalize()
    frame["ticker"] = ticker
    frame["volume"] = frame["volume"].fillna(0).astype("int64")

    frame = frame[CANONICAL_COLUMNS].sort_values("date").reset_index(drop=True)
    frame.columns.name = None
    return frame


def fetch_yahoo_prices(ticker: str, period: str = DEFAULT_PERIOD) -> pd.DataFrame:
    """Download daily prices for a canonical ticker (ABNB, MAR or NDX)."""
    import yfinance as yf  # imported here so that the other modules do not depend on it

    symbol = YAHOO_SYMBOLS[ticker]
    try:
        raw = yf.download(symbol, period=period, interval="1d", auto_adjust=False, progress=False)
    except Exception as exc:
        raise ProviderError(f"Yahoo download failed for {ticker}: {exc}") from exc
    return normalize_yahoo_frame(raw, ticker)
