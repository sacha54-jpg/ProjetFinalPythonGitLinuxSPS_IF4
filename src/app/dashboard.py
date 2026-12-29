"""Dash view of Airbnb and Marriott against the NASDAQ-100"""

import os

import plotly.graph_objects as go
from dash import Dash, dcc, html

from analytics.comparison import base_100, filter_period
from config import BENCHMARK, FREQUENCY, INSTRUMENT_A, INSTRUMENT_B, LABELS, TICKERS
from data.pipeline import load_market_data

COLORS = {"ABNB": "#FF5A5F", "MAR": "#1F4E9A", "NDX": "#555555"}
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


def period_prices(market, period):
    """Allow an empty frame so the chart can show a warning"""
    if market.prices.empty:
        return market.prices
    return filter_period(market.prices, period)


def header(market):
    """Describe the instruments and the common trading dates"""
    prices = period_prices(market, "1Y")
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


def build_figure(market, period, metric, selected):
    """Rebase the selected series on their first common close in the period"""
    figure = go.Figure()
    if not selected:
        return figure, "Select at least one series."
    if metric != "base100":
        raise ValueError(f"Unknown metric: {metric}")

    prices = period_prices(market, period)
    if len(prices) < 2:
        return figure, "Not enough common dates to plot this period"

    values = base_100(prices)
    for ticker in selected:
        figure.add_trace(
            go.Scatter(
                x=values.index,
                y=values[ticker],
                name=LABELS[ticker],
                mode="lines",
                line={"color": COLORS[ticker], "width": 3 if ticker == BENCHMARK else 2},
                hovertemplate=ticker + "  %{y:.2f}<extra></extra>",
            )
        )

    start, end = values.index[0], values.index[-1]
    figure.update_layout(
        title={"text": f"Base 100 · {start:%d %b %Y} – {end:%d %b %Y}", "font": {"size": 16}},
        template="plotly_white",
        hovermode="x unified",
        font={"family": "Arial", "color": "#243e59", "size": 13},
        legend={"orientation": "h", "x": 0.5, "xanchor": "center", "y": -0.15},
        margin={"l": 48, "r": 24, "t": 72, "b": 70},
        xaxis={"showgrid": False, "nticks": 8, "tickformat": "%b '%y", "hoverformat": "%d %b %Y"},
        yaxis={"gridcolor": "#e6edf3"},
    )
    figure.add_hline(y=100, line_dash="dot", line_color="#879bb1", layer="below")
    return figure, ""


def create_app(market=None, error=None):
    """Build the dashboard or show why the data could not be loaded"""
    app = Dash(__name__, title="MarketPulse")
    if market is None and error is None:
        try:
            market = load_market_data(os.getenv("MARKETPULSE_SOURCE", "yahoo"))
        except Exception as exc:
            error = str(exc) or type(exc).__name__

    if error is not None:
        app.layout = html.Main(
            [html.H1("MarketPulse"), html.P(f"Data unavailable: {error}", role="alert")],
            style=PAGE,
        )
        return app

    figure, message = build_figure(market, "1Y", "base100", list(TICKERS))
    app.layout = html.Main(
        [
            header(market),
            html.Div(message, id="warning", role="status"),
            dcc.Graph(
                id="chart",
                figure=figure,
                config={"displaylogo": False},
                style={"border": "1px solid #dce4ec", "borderRadius": "10px", "overflow": "hidden"},
            ),
            html.P(
                "All series start at 100 on the first common trading day. "
                "A value of 110 represents a 10% gain since that close.",
                style={"fontSize": "14px", "color": "#526781"},
            ),
        ],
        style=PAGE,
    )
    return app


if __name__ == "__main__":
    create_app().run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "8050")),
    )
