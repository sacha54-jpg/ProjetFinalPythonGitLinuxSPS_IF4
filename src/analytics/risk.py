"""Risk indicators computed from aligned daily prices (one column per ticker)."""

import math

import pandas as pd

from analytics.comparison import daily_returns
from config import RISK_FREE_RATE, TRADING_DAYS_PER_YEAR

# Below this level a volatility is only floating-point noise.
ZERO_VOLATILITY = 1e-12


def annualized_volatility(prices: pd.DataFrame) -> pd.Series:
    """Standard deviation of daily returns, annualised, in %."""
    return daily_returns(prices).std() * math.sqrt(TRADING_DAYS_PER_YEAR) * 100


def max_drawdown(prices: pd.DataFrame) -> pd.Series:
    """Largest fall from a previous peak, in % (0 when prices never fall)."""
    return (prices / prices.cummax() - 1).min() * 100


def correlation_to_benchmark(prices: pd.DataFrame, benchmark: str) -> pd.Series:
    """Correlation of the daily returns of each series with the benchmark."""
    return daily_returns(prices).corr()[benchmark]


def sharpe_ratio(prices: pd.DataFrame, risk_free_rate: float = RISK_FREE_RATE) -> pd.Series:
    """Annualised excess return divided by annualised volatility.

    The ratio is undefined (NaN) when the volatility is zero.
    """
    returns = daily_returns(prices)
    annual_return = returns.mean() * TRADING_DAYS_PER_YEAR
    annual_volatility = returns.std() * math.sqrt(TRADING_DAYS_PER_YEAR)
    annual_volatility = annual_volatility.where(annual_volatility > ZERO_VOLATILITY)
    return (annual_return - risk_free_rate) / annual_volatility
