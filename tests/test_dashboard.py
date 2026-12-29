"""Dashboard tests using only the local sample"""

from dataclasses import replace

import pytest

from app.dashboard import create_app, source_banner
from data.pipeline import load_market_data


@pytest.fixture
def market():
    return load_market_data(source="sample")


def test_dashboard_has_layout(market):
    app = create_app(market=market)
    assert app.layout is not None
    assert "OFFLINE SAMPLE" in str(app.layout)


def test_banner_shows_fallback_message(market):
    fallback = replace(market, messages=["Yahoo unavailable"])
    banner = source_banner(fallback)
    assert market.source in str(banner)
    assert "Yahoo unavailable" in str(banner)
