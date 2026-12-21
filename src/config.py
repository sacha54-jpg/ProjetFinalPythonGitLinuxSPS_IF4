"""MarketPulse central configuration: universe, period and data source.

Provider symbols (Yahoo) live here and in ``src/data`` only:
analytics only sees the canonical tickers (NDX, ABNB, MAR).
"""

from __future__ import annotations

# Benchmark index and the two instruments
BENCHMARK = "NDX"
INSTRUMENT_A = "ABNB"
INSTRUMENT_B = "MAR"
TICKERS: tuple[str, ...] = (INSTRUMENT_A, INSTRUMENT_B, BENCHMARK)

# Canonical ticker -> Yahoo Finance symbol
YAHOO_SYMBOLS: dict[str, str] = {
    "ABNB": "ABNB",
    "MAR": "MAR",
    "NDX": "^NDX",
}

# Labels shown in the terminal and the dashboard
LABELS: dict[str, str] = {
    "ABNB": "Airbnb (ABNB)",
    "MAR": "Marriott International (MAR)",
    "NDX": "NASDAQ-100 (^NDX)",
}

# Target period: rolling one year, daily frequency (US trading days)
DEFAULT_PERIOD = "1y"
FREQUENCY = "daily (Nasdaq trading days)"
TRADING_DAYS_PER_YEAR = 252

# Annual risk-free rate used for the Sharpe ratio (documented assumption)
RISK_FREE_RATE = 0.0

# Versioned offline sample (dated Yahoo snapshot, never shown as LIVE data)
SAMPLE_PATH = "data/sample/marketpulse_snapshot.csv"
