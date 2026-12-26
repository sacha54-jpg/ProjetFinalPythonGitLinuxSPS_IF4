"""KPI table shared by the terminal summary and the dashboard."""

import pandas as pd

from analytics.comparison import total_return
from analytics.risk import (
    annualized_volatility,
    correlation_to_benchmark,
    max_drawdown,
    sharpe_ratio,
)


def build_kpi_table(prices: pd.DataFrame, benchmark: str) -> pd.DataFrame:
    """Build one row of indicators per series, rounded to 2 decimals."""
    if len(prices) < 2:
        raise ValueError("At least 2 dates are needed to compute the KPIs")

    returns = total_return(prices)
    table = pd.DataFrame(
        {
            "Return (%)": returns,
            "Gap vs index (pts)": returns - returns[benchmark],
            "Annualised volatility (%)": annualized_volatility(prices),
            "Max drawdown (%)": max_drawdown(prices),
            "Correlation vs index": correlation_to_benchmark(prices, benchmark),
            "Sharpe (rf = 0)": sharpe_ratio(prices, risk_free_rate=0.0),
        }
    )
    table.index.name = "Ticker"
    return table.round(2)
