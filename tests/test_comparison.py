import pandas as pd
import pytest

from analytics.comparison import (
    align_prices,
    base_100,
    cumulative_returns,
    daily_returns,
    filter_period,
    relative_performance,
    to_wide_prices,
    total_return,
)
from config import BENCHMARK, TICKERS


def test_align_prices_keeps_common_dates(misaligned_long):
    wide = to_wide_prices(misaligned_long)
    aligned, dropped = align_prices(wide)
    assert tuple(aligned.columns) == TICKERS
    assert aligned.index.tolist() == [
        pd.Timestamp("2026-01-06"),
        pd.Timestamp("2026-01-08"),
    ]
    assert dropped == 2
    assert not aligned.isna().any().any()


def test_align_prices_no_common_date(misaligned_long):
    wide = to_wide_prices(misaligned_long)
    incomplete = wide.loc[["2026-01-05", "2026-01-07"]]
    with pytest.raises(ValueError):
        align_prices(incomplete)


def test_align_prices_empty():
    with pytest.raises(ValueError):
        align_prices(pd.DataFrame(columns=TICKERS))


def test_daily_returns(wide_prices):
    returns = daily_returns(wide_prices)
    assert returns.index.equals(wide_prices.index[1:])
    assert returns["ABNB"].tolist() == pytest.approx([0.10, -0.10, 121 / 99 - 1])


def test_base_100(wide_prices):
    result = base_100(wide_prices)
    assert (result.iloc[0] == 100).all()
    assert result.iloc[-1].to_dict() == pytest.approx({"ABNB": 121, "MAR": 120, "NDX": 105})


def test_base_100_empty():
    with pytest.raises(ValueError):
        base_100(pd.DataFrame(columns=TICKERS))


@pytest.mark.parametrize("initial_price", [0.0, -1.0])
def test_base_100_nonpositive(initial_price):
    prices = pd.DataFrame(
        [[100.0, initial_price, 200.0]],
        columns=TICKERS,
    )
    with pytest.raises(ValueError):
        base_100(prices)


def test_cumulative_returns(wide_prices):
    daily = daily_returns(wide_prices)
    expected = ((1 + daily).cumprod() - 1) * 100
    result = cumulative_returns(wide_prices)
    assert (result.iloc[0] == 0).all()
    pd.testing.assert_frame_equal(result.iloc[1:], expected)


def test_total_return(wide_prices):
    result = total_return(wide_prices)
    assert result.to_dict() == pytest.approx({"ABNB": 21, "MAR": 20, "NDX": 5})


def test_relative_performance(wide_prices):
    result = relative_performance(wide_prices, BENCHMARK)
    assert list(result.columns) == ["ABNB", "MAR"]
    assert (result.iloc[0] == 0).all()
    assert result.iloc[-1].to_dict() == pytest.approx({"ABNB": 16, "MAR": 15})


def test_relative_underperformance():
    prices = pd.DataFrame(
        [[100.0, 50.0, 200.0], [105.0, 45.0, 220.0]],
        index=pd.to_datetime(["2026-01-02", "2026-01-05"]),
        columns=TICKERS,
    )
    result = relative_performance(prices, BENCHMARK)
    assert result.iloc[-1].to_dict() == pytest.approx({"ABNB": -5, "MAR": -20})


@pytest.fixture
def period_prices():
    dates = pd.bdate_range("2023-05-01", "2024-05-31")
    dates = dates.drop(pd.Timestamp("2024-01-01"))
    return pd.DataFrame(50.0, index=dates, columns=TICKERS)


@pytest.mark.parametrize(
    ("period", "first_date"),
    [
        ("1M", "2024-04-30"),
        ("3M", "2024-02-29"),
        ("6M", "2023-11-30"),
        ("YTD", "2024-01-02"),
        ("1Y", "2023-05-31"),
    ],
)
def test_filter_period(period_prices, period, first_date):
    result = filter_period(period_prices, period)
    expected = period_prices.loc[first_date:]
    pd.testing.assert_frame_equal(result, expected)


def test_filter_period_unknown(period_prices):
    with pytest.raises(ValueError):
        filter_period(period_prices, "2M")


def test_filter_period_empty():
    with pytest.raises(ValueError):
        filter_period(pd.DataFrame(columns=TICKERS), "1M")
