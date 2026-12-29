"""Dashboard tests using only the local sample"""

from dataclasses import replace

import pandas as pd
import pytest
from dash import html

from app.dashboard import build_figure, create_app, kpi_records, kpi_table, source_banner
from config import LABELS, TICKERS
from data.pipeline import load_market_data


@pytest.fixture
def market():
    return load_market_data(source="sample")


def test_dashboard_has_layout(market):
    app = create_app(market=market)
    assert app.layout is not None
    assert "OFFLINE SAMPLE" in str(app.layout)


def test_short_period_warning_below_kpis(market):
    layout = create_app(market=market).layout
    footer = next(child for child in layout.children if isinstance(child, html.Footer))
    assert layout.children.index(footer) > layout.children.index(layout["kpi"])
    assert "Over short periods" in str(footer)
    assert "annualised volatility and the Sharpe ratio" in str(footer)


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


@pytest.mark.parametrize("selected", [["NDX"], []])
def test_relative_gap_requires_a_stock(market, selected):
    figure, message = build_figure(market, "1Y", "relative", selected)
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


def test_first_trading_day_of_the_year(market, wide_prices):
    wide_prices.index = pd.to_datetime(["2025-12-29", "2025-12-30", "2025-12-31", "2026-01-02"])
    market = replace(market, prices=wide_prices)
    figure, message = build_figure(market, "YTD", "base100", list(TICKERS))
    assert not figure.data
    assert "longer period" in message
    assert kpi_records(market, "YTD") == []
    assert len(kpi_records(market, "1M")) == 3


def test_ytd_starts_at_first_common_close(market, wide_prices):
    wide_prices.index = pd.to_datetime(["2025-12-31", "2026-01-02", "2026-01-05", "2026-01-06"])
    market = replace(market, prices=wide_prices)
    figure, _ = build_figure(market, "YTD", "cumulative", ["ABNB"])
    # The first close in January is 110. The move from 100 in December is excluded.
    assert list(figure.data[0].y) == pytest.approx([0, -10, 10])
    assert kpi_records(market, "YTD")[0]["Return (%)"] == pytest.approx(10)


def test_kpi_records_include_all_three_series(market):
    records = kpi_records(market, "3M")
    assert [row["Ticker"] for row in records] == [LABELS[t] for t in TICKERS]
    assert records[-1]["Gap vs index (pts)"] == 0


def test_kpi_returns_follow_the_selected_period(market, wide_prices):
    wide_prices.index = pd.to_datetime(["2025-09-10", "2026-01-05", "2026-01-06", "2026-01-07"])
    market = replace(market, prices=wide_prices)
    # ABNB starts at 100 over a year and at 110 over three months. Both end at 121.
    assert kpi_records(market, "1Y")[0]["Return (%)"] == pytest.approx(21)
    assert kpi_records(market, "3M")[0]["Return (%)"] == pytest.approx(10)


def test_kpi_table_matches_chart_gaps(market):
    records = kpi_records(market, "3M")
    figure, _ = build_figure(market, "3M", "relative", list(TICKERS))
    gaps = {row["Ticker"]: row["Gap vs index (pts)"] for row in records}
    for trace in figure.data:
        assert gaps[trace.name] == pytest.approx(trace.y[-1], abs=0.005)


@pytest.mark.parametrize("count", [0, 1])
def test_short_period_has_no_kpis(market, count):
    short = replace(market, prices=market.prices.iloc[:count])
    assert kpi_records(short, "1Y") == []


def test_empty_kpi_table_shows_message():
    assert "unavailable" in kpi_table([]).children


def test_undefined_kpis_are_displayed_as_dashes(market, wide_prices):
    short = replace(market, prices=wide_prices.iloc[:2])
    table = kpi_table(kpi_records(short, "1Y"))
    assert isinstance(table, html.Table)
    assert "—" in str(table)
    assert "nan" not in str(table).lower()


def test_error_page():
    app = create_app(error="Missing sample")
    assert "Data unavailable: Missing sample" in str(app.layout)


def test_load_error_is_visible(monkeypatch):
    def fail(source):
        raise ValueError("No common dates")

    monkeypatch.setattr("app.dashboard.load_market_data", fail)
    app = create_app()
    assert "Data unavailable: No common dates" in str(app.layout)
