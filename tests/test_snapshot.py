"""Tests of the versioned offline snapshot."""

from config import TICKERS
from data.quality import clean_prices
from data.sample_provider import load_sample_prices


def test_snapshot_is_clean_and_complete():
    rows = load_sample_prices()
    _, report = clean_prices(rows)

    assert set(rows["ticker"]) == set(TICKERS)
    assert rows["date"].nunique() > 200
    assert report.rows_in == report.rows_out
