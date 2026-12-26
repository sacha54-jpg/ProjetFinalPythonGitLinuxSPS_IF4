"""Compare market prices on common trading dates"""

import pandas as pd

from config import TICKERS


def to_wide_prices(long: pd.DataFrame, value: str = "adj_close"):
    wide = long.pivot(index="date", columns="ticker", values=value)
    return wide.reindex(columns=TICKERS).sort_index()


def align_prices(wide: pd.DataFrame):
    aligned = wide.dropna()
    if aligned.empty:
        raise ValueError("No common trading dates across the three series")
    return aligned, len(wide) - len(aligned)


def daily_returns(prices: pd.DataFrame):
    return prices.pct_change(fill_method=None).iloc[1:]


def base_100(prices: pd.DataFrame):
    if prices.empty:
        raise ValueError("Prices cannot be empty")
    first_prices = prices.iloc[0]
    if (first_prices <= 0).any():
        raise ValueError("Initial prices must be positive")
    return prices / first_prices * 100


def cumulative_returns(prices: pd.DataFrame):
    return base_100(prices) - 100


def total_return(prices: pd.DataFrame):
    return cumulative_returns(prices).iloc[-1]


def relative_performance(prices: pd.DataFrame, benchmark: str):
    returns = cumulative_returns(prices)
    instruments = returns.drop(columns=benchmark)
    return instruments.sub(returns[benchmark], axis="index")
