"""Shared test data: small deterministic price series, no network access."""

from __future__ import annotations

import pandas as pd
import pytest

DATES = ["2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08"]
PRICES = {
    "ABNB": [100.0, 110.0, 99.0, 121.0],
    "MAR": [50.0, 50.0, 55.0, 60.0],
    "NDX": [200.0, 202.0, 204.0, 210.0],
}


def make_long(rows: list[tuple[str, str, float]]) -> pd.DataFrame:
    """Build canonical rows from (date, ticker, price) tuples.

    The same price fills open, high, low, close and adj_close.
    """
    return pd.DataFrame(
        {
            "date": pd.to_datetime([date for date, _, _ in rows]),
            "ticker": [ticker for _, ticker, _ in rows],
            "open": [price for _, _, price in rows],
            "high": [price for _, _, price in rows],
            "low": [price for _, _, price in rows],
            "close": [price for _, _, price in rows],
            "adj_close": [price for _, _, price in rows],
            "volume": [1_000] * len(rows),
        }
    )


@pytest.fixture
def wide_prices() -> pd.DataFrame:
    """Aligned prices: 4 dates, one column per ticker."""
    return pd.DataFrame(PRICES, index=pd.DatetimeIndex(DATES, name="date"))


@pytest.fixture
def misaligned_long() -> pd.DataFrame:
    """Canonical rows where MAR misses 2026-01-05 and NDX misses 2026-01-07."""
    missing = {("2026-01-05", "MAR"), ("2026-01-07", "NDX")}
    rows = [
        (date, ticker, price)
        for ticker, prices in PRICES.items()
        for date, price in zip(DATES, prices, strict=True)
        if (date, ticker) not in missing
    ]
    return make_long(rows)
