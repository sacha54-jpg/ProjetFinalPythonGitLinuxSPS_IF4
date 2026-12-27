"""Tests of the Yahoo provider, without any network call."""

import pandas as pd
import pytest
import yfinance as yf

from data.schema import CANONICAL_COLUMNS
from data.yahoo_provider import ProviderError, fetch_yahoo_prices, normalize_yahoo_frame


def make_yahoo_frame() -> pd.DataFrame:
    """Two days of index prices, with the two column levels returned by yfinance."""
    fields = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]
    return pd.DataFrame(
        [[202.0, 206.0, 201.0, 205.0, 204.0, 2000], [200.0, 203.0, 199.0, 202.0, 201.0, 1000]],
        index=pd.DatetimeIndex(["2026-01-06", "2026-01-05"], name="Date"),
        columns=pd.MultiIndex.from_product([fields, ["^NDX"]], names=["Price", "Ticker"]),
    )


def test_normalize_returns_sorted_canonical_rows():
    rows = normalize_yahoo_frame(make_yahoo_frame(), "NDX")

    assert list(rows.columns) == CANONICAL_COLUMNS
    assert rows["ticker"].tolist() == ["NDX", "NDX"]
    assert rows["date"].tolist() == [pd.Timestamp("2026-01-05"), pd.Timestamp("2026-01-06")]
    assert rows["adj_close"].tolist() == [201.0, 204.0]


def test_normalize_removes_the_timezone():
    raw = make_yahoo_frame().tz_localize("America/New_York")

    rows = normalize_yahoo_frame(raw, "NDX")

    assert rows["date"].tolist() == [pd.Timestamp("2026-01-05"), pd.Timestamp("2026-01-06")]


def test_missing_adj_close_falls_back_to_close():
    raw = make_yahoo_frame().drop(columns="Adj Close", level=0)

    rows = normalize_yahoo_frame(raw, "NDX")

    assert rows["adj_close"].tolist() == rows["close"].tolist()


def test_empty_response_raises_provider_error():
    with pytest.raises(ProviderError):
        normalize_yahoo_frame(pd.DataFrame(), "NDX")


def test_download_failure_raises_provider_error(monkeypatch):
    def failing_download(*args, **kwargs):
        raise ConnectionError("no network")

    monkeypatch.setattr(yf, "download", failing_download)

    with pytest.raises(ProviderError):
        fetch_yahoo_prices("NDX")


def test_missing_price_column_raises_provider_error():
    raw = make_yahoo_frame().drop(columns="Open", level=0)

    with pytest.raises(ProviderError):
        normalize_yahoo_frame(raw, "NDX")
