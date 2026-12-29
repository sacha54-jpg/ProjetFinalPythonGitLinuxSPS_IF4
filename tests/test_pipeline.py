"""Tests of the data pipeline, without any network call."""

import pandas as pd
import pytest

from data import pipeline
from data.yahoo_provider import ProviderError


def test_live_prices_are_cleaned_and_aligned(monkeypatch, misaligned_long):
    def fake_fetch(ticker, period):
        return misaligned_long[misaligned_long["ticker"] == ticker]

    monkeypatch.setattr(pipeline, "fetch_yahoo_prices", fake_fetch)

    market = pipeline.load_market_data("yahoo")

    assert market.is_live
    assert market.source == "LIVE Yahoo Finance"
    assert market.prices.index.tolist() == [pd.Timestamp("2026-01-06"), pd.Timestamp("2026-01-08")]
    assert any("2 date(s)" in message for message in market.messages)


def test_yahoo_failure_falls_back_to_the_sample(monkeypatch):
    def failing_fetch(ticker, period):
        raise ProviderError("no network")

    monkeypatch.setattr(pipeline, "fetch_yahoo_prices", failing_fetch)

    market = pipeline.load_market_data("yahoo")

    assert not market.is_live
    assert "SAMPLE" in market.source
    assert any("unavailable" in message for message in market.messages)
    assert list(market.prices.columns) == ["ABNB", "MAR", "NDX"]


def test_sample_source_is_never_live():
    market = pipeline.load_market_data("sample")

    assert not market.is_live
    assert "SAMPLE" in market.source


def test_unknown_source_raises():
    with pytest.raises(ValueError):
        pipeline.load_market_data("bloomberg")


def test_one_failing_ticker_uses_the_sample_for_all_three(monkeypatch, misaligned_long):
    def fetch_without_mar(ticker, period):
        if ticker == "MAR":
            raise ProviderError("no data for MAR")
        return misaligned_long[misaligned_long["ticker"] == ticker]

    monkeypatch.setattr(pipeline, "fetch_yahoo_prices", fetch_without_mar)

    market = pipeline.load_market_data("yahoo")

    sample = pipeline.load_market_data("sample")
    assert not market.is_live
    pd.testing.assert_frame_equal(market.prices, sample.prices)
