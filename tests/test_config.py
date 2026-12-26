"""Tests of the project universe defined in src/config.py."""

from config import TICKERS, YAHOO_SYMBOLS


def test_universe_has_three_distinct_tickers():
    assert TICKERS == ("ABNB", "MAR", "NDX")
    assert len(set(TICKERS)) == 3


def test_aapl_is_excluded():
    assert "AAPL" not in TICKERS


def test_every_ticker_has_a_yahoo_symbol():
    assert set(YAHOO_SYMBOLS) == set(TICKERS)
    assert YAHOO_SYMBOLS["NDX"] == "^NDX"
