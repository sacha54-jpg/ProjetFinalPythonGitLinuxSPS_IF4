"""Regenerate the dated offline sample from Yahoo Finance (needs a network connection).

Usage: python scripts/fetch_snapshot.py
"""

import sys
from datetime import date
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from config import SAMPLE_PATH, TICKERS
from data.quality import clean_prices
from data.sample_provider import PROJECT_ROOT
from data.yahoo_provider import ProviderError, fetch_yahoo_prices


def main() -> int:
    """Download the three series, clean them, then write the CSV and its date."""
    try:
        raw = pd.concat([fetch_yahoo_prices(ticker) for ticker in TICKERS], ignore_index=True)
    except ProviderError as exc:
        print(f"Snapshot not updated: {exc}", file=sys.stderr)
        return 1

    prices, report = clean_prices(raw)
    target = PROJECT_ROOT / SAMPLE_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    prices.to_csv(target, index=False, float_format="%.4f", date_format="%Y-%m-%d")

    first, last = prices["date"].min().date(), prices["date"].max().date()
    (target.parent / "README.md").write_text(
        "# Offline sample\n\n"
        "This is a dated snapshot, not LIVE data.\n\n"
        "- Source: Yahoo Finance (`yfinance`)\n"
        f"- Downloaded on: {date.today()}\n"
        f"- Period: {first} to {last}, daily\n"
        f"- Tickers: {', '.join(TICKERS)}\n"
        "- Regenerate: `python scripts/fetch_snapshot.py`\n",
        encoding="utf-8",
    )

    print(f"{report.rows_out} rows written to {SAMPLE_PATH} ({first} to {last})")
    for warning in report.warnings:
        print(f"Warning: {warning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
