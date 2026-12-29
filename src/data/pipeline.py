"""Market data pipeline: source, quality checks, then aligned prices."""

from dataclasses import dataclass, field

import pandas as pd

from analytics.comparison import align_prices, to_wide_prices
from config import DEFAULT_PERIOD, TICKERS
from data.quality import QualityReport, clean_prices
from data.sample_provider import load_sample_prices
from data.yahoo_provider import ProviderError, fetch_yahoo_prices

LIVE_LABEL = "LIVE Yahoo Finance"
SAMPLE_LABEL = "OFFLINE SAMPLE (dated Yahoo snapshot)"


@dataclass
class MarketData:
    """Aligned prices with their origin, used by the terminal and the dashboard."""

    prices: pd.DataFrame
    source: str
    is_live: bool
    quality: QualityReport
    messages: list[str] = field(default_factory=list)


def load_market_data(source: str = "yahoo", period: str = DEFAULT_PERIOD) -> MarketData:
    """Load the three series from Yahoo (with a fallback) or from the offline sample."""
    if source not in ("yahoo", "sample"):
        raise ValueError(f"Unknown source: {source}")

    messages = []
    is_live = source == "yahoo"
    if is_live:
        try:
            rows = pd.concat([fetch_yahoo_prices(ticker, period) for ticker in TICKERS])
        except ProviderError as exc:
            messages.append(
                f"Yahoo Finance unavailable ({exc}). Falling back to the offline sample."
            )
            is_live = False
    if not is_live:
        rows = load_sample_prices()

    clean, quality = clean_prices(rows)
    messages.extend(quality.warnings)

    prices, dropped = align_prices(to_wide_prices(clean))
    if dropped:
        messages.append(f"{dropped} date(s) not common to the three series excluded")

    label = LIVE_LABEL if is_live else SAMPLE_LABEL
    return MarketData(prices, label, is_live, quality, messages)
