"""Tests of the risk indicators and the KPI table, with values computed by hand."""

import pandas as pd
import pytest

from analytics.risk import (
    annualized_volatility,
    correlation_to_benchmark,
    max_drawdown,
    sharpe_ratio,
)
from analytics.summary import build_kpi_table
from config import BENCHMARK


def test_max_drawdown(wide_prices):
    result = max_drawdown(wide_prices)
    # ABNB falls from 110 to 99 (-10 %), NDX never falls.
    assert result["ABNB"] == pytest.approx(-10)
    assert result["NDX"] == 0


def test_annualized_volatility():
    prices = pd.DataFrame({"ABNB": [100.0, 110.0, 99.0]})
    # Returns +10 % and -10 %: std = sqrt(0.02), times sqrt(252) = sqrt(5.04) = 224.50 %.
    assert annualized_volatility(prices)["ABNB"] == pytest.approx(224.50, abs=0.01)


def test_constant_growth_has_zero_volatility():
    prices = pd.DataFrame({"ABNB": [100.0, 110.0, 121.0, 133.1]})
    assert annualized_volatility(prices)["ABNB"] == pytest.approx(0, abs=1e-9)


def test_correlation_to_benchmark():
    # Returns: NDX +10 %, -10 %; ABNB +20 %, -20 % (same moves); MAR -10 %, +10 % (opposite).
    prices = pd.DataFrame(
        {"ABNB": [100.0, 120.0, 96.0], "MAR": [100.0, 90.0, 99.0], "NDX": [100.0, 110.0, 99.0]}
    )
    result = correlation_to_benchmark(prices, BENCHMARK)
    assert result.to_dict() == pytest.approx({"ABNB": 1, "MAR": -1, "NDX": 1})


def test_sharpe_ratio():
    prices = pd.DataFrame({"ABNB": [100.0, 110.0, 132.0]})
    # Returns +10 % and +20 %: mean = 0.15, std = sqrt(0.005).
    # (0.15 * 252) / sqrt(0.005 * 252) = 37.8 / 1.1225 = 33.675
    assert sharpe_ratio(prices)["ABNB"] == pytest.approx(33.675, abs=0.001)


def test_sharpe_ratio_subtracts_the_risk_free_rate():
    prices = pd.DataFrame({"ABNB": [100.0, 110.0, 132.0]})
    # A risk-free rate equal to the annual return (0.15 * 252) leaves no excess return.
    assert sharpe_ratio(prices, risk_free_rate=37.8)["ABNB"] == pytest.approx(0, abs=1e-9)


def test_sharpe_ratio_is_undefined_without_volatility():
    prices = pd.DataFrame({"ABNB": [100.0, 110.0, 121.0, 133.1]})
    assert pd.isna(sharpe_ratio(prices)["ABNB"])


def test_kpi_table(wide_prices):
    table = build_kpi_table(wide_prices, BENCHMARK)
    assert table.index.name == "Ticker"
    assert table.index.tolist() == ["ABNB", "MAR", "NDX"]
    assert table.columns.tolist() == [
        "Return (%)",
        "Gap vs index (pts)",
        "Annualised volatility (%)",
        "Max drawdown (%)",
        "Correlation vs index",
        "Sharpe (rf = 0)",
    ]
    assert table["Return (%)"].tolist() == [21, 20, 5]
    assert table["Gap vs index (pts)"].tolist() == [16, 15, 0]
    assert table.loc["NDX", "Correlation vs index"] == 1


def test_kpi_table_needs_two_dates(wide_prices):
    with pytest.raises(ValueError):
        build_kpi_table(wide_prices.iloc[:1], BENCHMARK)
