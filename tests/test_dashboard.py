"""Dashboard tests using only the local sample"""

from dataclasses import replace

import pytest

from app.dashboard import build_figure, create_app, source_banner
from config import LABELS, TICKERS
from data.pipeline import load_market_data


@pytest.fixture
def market():
    return load_market_data(source="sample")


def test_dashboard_has_layout(market):
    app = create_app(market=market)
    assert app.layout is not None
    assert "OFFLINE SAMPLE" in str(app.layout)


def test_control_defaults(market):
    layout = create_app(market=market).layout
    assert layout["period"].value == "1Y"
    assert layout["metric"].value == "base100"
    assert layout["series"].value == list(TICKERS)


def test_banner_shows_fallback_message(market):
    fallback = replace(market, messages=["Yahoo unavailable"])
    banner = source_banner(fallback)
    assert market.source in str(banner)
    assert "Yahoo unavailable" in str(banner)


def test_base100_figure(market):
    figure, message = build_figure(market, "1Y", "base100", list(TICKERS))
    assert message == ""
    assert len(figure.data) == 3
    assert [trace.name for trace in figure.data] == [LABELS[t] for t in TICKERS]
    assert all(trace.y[0] == pytest.approx(100) for trace in figure.data)


def test_selection_and_period(market):
    figure, _ = build_figure(market, "1M", "base100", ["MAR"])
    assert len(figure.data) == 1
    assert len(figure.data[0].x) < len(market.prices)
    assert figure.data[0].y[0] == pytest.approx(100)


def test_cumulative_return_in_percent(market, wide_prices):
    market = replace(market, prices=wide_prices)
    figure, message = build_figure(market, "1Y", "cumulative", ["ABNB"])
    assert message == ""
    assert list(figure.data[0].y) == pytest.approx([0, 10, -1, 21])


def test_relative_gap_excludes_the_index(market, wide_prices):
    market = replace(market, prices=wide_prices)
    figure, message = build_figure(market, "1Y", "relative", list(TICKERS))
    assert message == ""
    assert [trace.name for trace in figure.data] == [LABELS["ABNB"], LABELS["MAR"]]
    assert [trace.y[-1] for trace in figure.data] == pytest.approx([16, 15])
    assert figure.layout.shapes[0].y0 == 0


def test_relative_gap_uses_hidden_index(market, wide_prices):
    market = replace(market, prices=wide_prices)
    figure, _ = build_figure(market, "1Y", "relative", ["MAR"])
    assert len(figure.data) == 1
    assert figure.data[0].y[-1] == pytest.approx(15)


def test_relative_gap_requires_a_stock(market):
    figure, message = build_figure(market, "1Y", "relative", ["NDX"])
    assert not figure.data
    assert "ABNB or MAR" in message


def test_empty_selection(market):
    figure, message = build_figure(market, "1Y", "base100", [])
    assert not figure.data
    assert message == "Select at least one series."


@pytest.mark.parametrize("count", [0, 1])
def test_short_period(market, count):
    short = replace(market, prices=market.prices.iloc[:count])
    figure, message = build_figure(short, "1Y", "base100", list(TICKERS))
    assert not figure.data
    assert "Not enough" in message


def test_error_page():
    app = create_app(error="Missing sample")
    assert "Data unavailable: Missing sample" in str(app.layout)


def test_load_error_is_visible(monkeypatch):
    def fail(source):
        raise ValueError("No common dates")

    monkeypatch.setattr("app.dashboard.load_market_data", fail)
    app = create_app()
    assert "Data unavailable: No common dates" in str(app.layout)
