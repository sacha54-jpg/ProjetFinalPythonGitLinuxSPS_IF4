"""Dash view of Airbnb and Marriott against the NASDAQ-100."""

import os

from dash import Dash, html

from analytics.comparison import filter_period
from config import BENCHMARK, FREQUENCY, INSTRUMENT_A, INSTRUMENT_B, LABELS
from data.pipeline import load_market_data

PAGE = {
    "maxWidth": "1120px",
    "margin": "0 auto",
    "padding": "24px 3%",
    "fontFamily": "Arial, sans-serif",
    "color": "#142b47",
    "lineHeight": "1.5",
}


def source_banner(market):
    """Show the actual data source, including any fallback warnings"""
    text, background = ("#106244", "#e4f6ed") if market.is_live else ("#914400", "#fff1dc")
    return html.Div(
        [html.Strong(market.source), *[html.Div(msg) for msg in market.messages]],
        style={
            "color": text,
            "backgroundColor": background,
            "padding": "8px 14px",
            "borderRadius": "6px",
            "fontSize": "14px",
        },
    )


def header(market):
    """Describe the instruments and the common trading dates"""
    prices = market.prices
    if not prices.empty:
        prices = filter_period(prices, "1Y")
    return html.Header(
        [
            html.Div(
                [html.Strong("MarketPulse", style={"fontSize": "23px"}), source_banner(market)],
                style={
                    "display": "flex",
                    "alignItems": "center",
                    "justifyContent": "space-between",
                    "flexWrap": "wrap",
                    "gap": "12px",
                    "borderBottom": "1px solid #dce4ec",
                    "paddingBottom": "18px",
                },
            ),
            html.H1(
                f"{LABELS[INSTRUMENT_A]} and {LABELS[INSTRUMENT_B]} vs {LABELS[BENCHMARK]}",
                style={"fontSize": "clamp(21px, 2.2vw, 28px)", "margin": "24px 0 4px"},
            ),
            html.P(
                f"1 year · {len(prices)} common dates · {FREQUENCY} · adjusted close prices in USD",
                style={"margin": "0 0 24px", "color": "#526781"},
            ),
        ]
    )


def create_app(market=None):
    """Build the page from supplied data or the configured source"""
    app = Dash(__name__, title="MarketPulse")
    if market is None:
        market = load_market_data(os.getenv("MARKETPULSE_SOURCE", "yahoo"))
    app.layout = html.Main([header(market)], style=PAGE)
    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=int(os.getenv("PORT", "8050")))
