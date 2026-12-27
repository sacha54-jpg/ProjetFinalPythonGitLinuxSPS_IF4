"""Terminal summary: loads the three series and prints the comparison."""

import argparse

from analytics.summary import build_kpi_table
from config import BENCHMARK, FREQUENCY, LABELS
from data.pipeline import load_market_data


def main(argv: list[str] | None = None) -> int:
    """Run the command line and return the exit code."""
    parser = argparse.ArgumentParser(description="Airbnb and Marriott vs the NASDAQ-100")
    parser.add_argument("--source", choices=["yahoo", "sample"], default="yahoo")
    args = parser.parse_args(argv)

    market = load_market_data(args.source)
    prices = market.prices
    print(f"Source    : {market.source}")
    print(f"Period    : {prices.index.min():%Y-%m-%d} to {prices.index.max():%Y-%m-%d}")
    print(f"Frequency : {FREQUENCY}, {len(prices)} common dates")
    print(f"Series    : {', '.join(LABELS[ticker] for ticker in prices.columns)}")
    for message in market.messages:
        print(f"[info] {message}")
    print()
    print(build_kpi_table(prices, BENCHMARK).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
