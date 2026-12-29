"""Dash view of Airbnb and Marriott against the NASDAQ-100"""

import os
from math import isfinite

import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

from analytics.comparison import base_100, cumulative_returns, filter_period, relative_performance
from analytics.summary import build_kpi_table
from config import (
    BENCHMARK,
    FREQUENCY,
    INSTRUMENT_A,
    INSTRUMENT_B,
    LABELS,
    TICKERS,
    TRADING_DAYS_PER_YEAR,
)
from data.pipeline import load_market_data

COLORS = {"ABNB": "#FF5A5F", "MAR": "#1F4E9A", "NDX": "#555555"}
METRICS = {
    "base100": "Base 100",
    "cumulative": "Cumulative return (%)",
    "relative": "Gap vs NASDAQ-100 (pts)",
}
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
    """Keep the source and frequency visible for every period."""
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
                    "paddingBottom": "12px",
                },
            ),
            html.H1(
                f"{LABELS[INSTRUMENT_A]} and {LABELS[INSTRUMENT_B]} vs {LABELS[BENCHMARK]}",
                style={"fontSize": "clamp(21px, 2.2vw, 28px)", "margin": "16px 0 4px"},
            ),
            html.P(
                f"Adjusted stock prices in USD · NASDAQ-100 in points · {FREQUENCY}",
                style={"margin": "0 0 16px", "color": "#526781"},
            ),
        ]
    )


def controls():
    """Start with all three series in base 100 over one year."""
    period = dcc.RadioItems(
        id="period", options=["1M", "3M", "6M", "YTD", "1Y"], value="1Y", inline=True
    )
    metric = dcc.Dropdown(
        id="metric",
        options=[{"label": label, "value": key} for key, label in METRICS.items()],
        value="base100",
        clearable=False,
        searchable=False,
    )
    series = dcc.Checklist(id="series", options=list(TICKERS), value=list(TICKERS), inline=True)
    return html.Div(
        [
            html.Fieldset(
                [html.Legend(label, style={"fontWeight": "bold", "marginBottom": "8px"}), control],
                style={"border": "none", "margin": 0, "padding": 0, "minWidth": 0},
            )
            for label, control in [("Period", period), ("Metric", metric), ("Series", series)]
        ],
        style={
            "display": "grid",
            "gridTemplateColumns": "repeat(auto-fit, minmax(min(100%, 290px), 1fr))",
            "gap": "20px",
            "marginBottom": "16px",
            "fontSize": "15px",
        },
    )


def empty_chart(message):
    """Leave space for the warning without showing unrelated axis values."""
    figure = go.Figure()
    figure.update_layout(
        template="plotly_white",
        height=110,
        margin={"l": 0, "r": 0, "t": 0, "b": 0},
        xaxis_visible=False,
        yaxis_visible=False,
    )
    return figure, message


def build_figure(market, period, metric, selected):
    """Calculate the metric on common dates before choosing which lines to show."""
    if metric not in METRICS:
        raise ValueError(f"Unknown metric: {metric}")

    if metric == "relative":
        selected = [ticker for ticker in (selected or []) if ticker != BENCHMARK]
        if not selected:
            return empty_chart("Select at least one stock (ABNB or MAR) to compare with the index.")
    elif not selected:
        return empty_chart("Select at least one series.")

    prices = period_prices(market, period)
    if len(prices) < 2:
        if len(market.prices) >= 2:
            return empty_chart(f"Not enough common dates for {period}. Try a longer period.")
        return empty_chart("Not enough data. The chart needs at least two common trading dates.")

    if metric == "base100":
        values = base_100(prices)
    elif metric == "cumulative":
        values = cumulative_returns(prices)
    else:
        values = relative_performance(prices, BENCHMARK)

    figure = go.Figure()
    unit = {"base100": "", "cumulative": "%", "relative": " pts"}[metric]
    for ticker in selected:
        figure.add_trace(
            go.Scatter(
                x=values.index,
                y=values[ticker],
                name=LABELS[ticker],
                mode="lines",
                line={"color": COLORS[ticker], "width": 3 if ticker == BENCHMARK else 2},
                hovertemplate=ticker + "  %{y:.2f}" + unit + "<extra></extra>",
            )
        )

    start, end = values.index[0], values.index[-1]
    dates = f"{start:%d %b %Y} – {end:%d %b %Y} · {len(prices)} common dates"
    figure.update_layout(
        title={
            "text": f"<b>{METRICS[metric]}</b><br><span style='font-size:13px'>{dates}</span>",
            "font": {"size": 16},
        },
        template="plotly_white",
        hovermode="x unified",
        height=400,
        showlegend=True,
        font={"family": "Arial", "color": "#243e59", "size": 13},
        legend={"orientation": "h", "x": 0.5, "xanchor": "center", "y": -0.15},
        margin={"l": 56, "r": 26, "t": 86, "b": 70},
        xaxis={
            "showgrid": False,
            "nticks": 8,
            "tickformat": "%d %b" if (end - start).days <= 93 else "%b '%y",
            "hoverformat": "%d %b %Y",
        },
        yaxis={"gridcolor": "#e6edf3", "ticksuffix": unit, "automargin": True, "zeroline": False},
    )
    baseline = 100 if metric == "base100" else 0
    figure.add_hline(y=baseline, line_dash="dot", line_color="#879bb1", layer="below")
    return figure, ""


def kpi_records(market, period):
    """Keep both stocks and the benchmark, even when a line is hidden."""
    prices = period_prices(market, period)
    if len(prices) < 2:
        return []

    table = build_kpi_table(prices, BENCHMARK)
    return table.rename(index=LABELS).reset_index().to_dict("records")


def kpi_table(records):
    """Display the same indicators and units as the terminal summary."""
    if not records:
        return html.P(
            "KPIs unavailable: not enough dates in this period.",
            role="status",
            style={"color": "#914400", "margin": "12px"},
        )

    columns = [column for column in records[0] if column != "Ticker"]
    colors = {LABELS[ticker]: COLORS[ticker] for ticker in TICKERS}
    cell = {"padding": "9px 12px", "textAlign": "right"}
    first = {**cell, "textAlign": "left", "position": "sticky", "left": 0}
    header = html.Tr(
        [
            html.Th("Series", scope="col", style={**first, "background": "#f0f5fa"}),
            *[html.Th(column, scope="col", style=cell) for column in columns],
        ],
        style={"background": "#f0f5fa", "color": "#38516d", "fontSize": "13px"},
    )
    rows = []
    for record in records:
        label = record["Ticker"]
        dot = html.Span("●", style={"color": colors[label], "marginRight": "8px"})
        cells = [html.Th([dot, label], scope="row", style={**first, "background": "white"})]
        for column in columns:
            value = record[column]
            text = f"{value:.2f}" if value is not None and isfinite(value) else "—"
            cells.append(html.Td(text, style=cell))
        rows.append(html.Tr(cells, style={"borderTop": "1px solid #dce4ec"}))

    return html.Table(
        [html.Thead(header), html.Tbody(rows)],
        style={
            "borderCollapse": "collapse",
            "width": "100%",
            "fontSize": "14px",
            "fontVariantNumeric": "tabular-nums",
        },
    )


def calculation_notes():
    """Explain how to read the chart and the risk indicators."""
    return html.Footer(
        [
            html.H2(
                "Calculation assumptions",
                style={"fontSize": "15px", "color": "#142b47", "margin": "0 0 4px"},
            ),
            html.Div(
                "Simple returns use adjusted closing prices on common trading dates. "
                "The gap is the stock's cumulative return minus the index return, "
                "in percentage points."
            ),
            html.Div(
                "The first common close sets the base at 100. YTD starts at the first common "
                "close of the year and excludes that day's return."
            ),
            html.Div(
                f"The {LABELS[BENCHMARK]} is a price index that excludes dividends. "
                "Marriott's adjusted prices include dividends, which can slightly increase its gap."
            ),
            html.Div(
                f"Volatility and Sharpe use {TRADING_DAYS_PER_YEAR} trading days per year. "
                "Sharpe assumes a 0% risk-free rate. A dash means the value is undefined."
            ),
            html.Div(
                "Over short periods, a few daily returns can have a large effect on "
                "annualised volatility and the Sharpe ratio."
            ),
        ],
        style={"marginTop": "16px", "fontSize": "13px", "color": "#526781"},
    )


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

    app.layout = html.Main(
        [
            header(market),
            controls(),
            html.Div(
                [
                    dcc.Graph(id="chart", config={"displaylogo": False}),
                    html.Div(
                        id="warning",
                        role="status",
                        style={
                            "position": "absolute",
                            "inset": 0,
                            "display": "grid",
                            "placeItems": "center",
                            "pointerEvents": "none",
                            "color": "#914400",
                            "textAlign": "center",
                        },
                    ),
                ],
                style={
                    "position": "relative",
                    "border": "1px solid #dce4ec",
                    "borderRadius": "10px",
                    "overflow": "hidden",
                },
            ),
            html.H2("Performance and risk", style={"fontSize": "18px", "margin": "16px 0 8px"}),
            html.Div(
                id="kpi",
                style={"overflowX": "auto", "border": "1px solid #dce4ec", "borderRadius": "10px"},
            ),
            calculation_notes(),
        ],
        style=PAGE,
    )

    @app.callback(
        Output("chart", "figure"),
        Output("warning", "children"),
        Output("kpi", "children"),
        Input("period", "value"),
        Input("metric", "value"),
        Input("series", "value"),
    )
    def update_dashboard(period, metric, selected):
        figure, message = build_figure(market, period, metric, selected)
        return figure, message, kpi_table(kpi_records(market, period))

    return app


if __name__ == "__main__":
    create_app().run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "8050")),
    )
