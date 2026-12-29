"""Interactive Dash dashboard for MarketPulse.

Launch from the repository root with: python -m src.app.dashboard

Prices come from src.data and every financial calculation from src.analytics.
This module only selects the period, formats the results and displays them.
"""

from __future__ import annotations

from functools import lru_cache

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

from src.analytics.metrics import (
    calculate_base100,
    calculate_cumulative_performance,
    calculate_relative_performance,
)
from src.config import (
    BENCHMARK,
    CURRENCY,
    END_DATE,
    INSTRUMENT_NAMES,
    START_DATE,
    TICKERS,
)
from src.data.market_data import load_prices

COLORS = dict(zip(TICKERS, ("#2a78d6", "#008300", "#6b6a65"), strict=True))

PAGE_STYLE = {
    "fontFamily": "Arial, sans-serif",
    "maxWidth": "1100px",
    "margin": "0 auto",
    "padding": "24px",
    "color": "#1f1f1f",
}
CARDS_STYLE = {"display": "flex", "flexWrap": "wrap", "gap": "16px"}
CARD_STYLE = {
    "flex": "1 1 200px",
    "border": "1px solid #d9d9d9",
    "borderRadius": "8px",
    "padding": "16px",
}
MESSAGE_STYLE = {"color": "#b00020", "fontWeight": "bold", "margin": "16px 0"}


@lru_cache(maxsize=1)
def get_prices() -> pd.DataFrame:
    """Download the full period once and keep it in memory.

    Exceptions are not cached, so a failed download is tried again on the next
    update.
    """
    return load_prices(START_DATE, END_DATE)


def select_period(
    prices: pd.DataFrame, start_date: str | None, end_date: str | None
) -> pd.DataFrame:
    """Return the prices between two dates, both included.

    Raises ValueError if the period cannot be used to measure a performance.
    """
    if not start_date or not end_date:
        raise ValueError("Please select a start date and an end date.")

    start, end = pd.Timestamp(start_date), pd.Timestamp(end_date)
    if start > end:
        raise ValueError("The start date must be before the end date.")

    selected = prices.loc[(prices.index >= start) & (prices.index <= end)]
    if selected.empty:
        raise ValueError("No trading day in the selected period.")
    if len(selected) < 2:
        raise ValueError("Please select a period with at least two trading days.")
    return selected


def get_label(ticker: str) -> str:
    """Return the instrument name followed by its ticker."""
    return f"{INSTRUMENT_NAMES[ticker]} ({ticker})"


def create_figure(base100: pd.DataFrame) -> go.Figure:
    """Draw one base 100 curve per instrument."""
    figure = go.Figure()
    for ticker in TICKERS:
        figure.add_trace(
            go.Scatter(
                x=base100.index,
                y=base100[ticker],
                mode="lines",
                name=get_label(ticker),
                line={
                    "color": COLORS[ticker],
                    "width": 2,
                    "dash": "dash" if ticker == BENCHMARK else "solid",
                },
                hovertemplate="%{y:.2f}",
            )
        )
    figure.update_layout(
        title="Price performance (base 100)",
        yaxis_title="Base 100",
        hovermode="x unified",
        template="plotly_white",
        legend={"orientation": "h", "y": -0.15},
        margin={"l": 60, "r": 20, "t": 60, "b": 40},
    )
    return figure


def create_card(ticker: str, value: str) -> html.Div:
    """Display one indicator with its instrument name."""
    return html.Div(
        [
            html.Div(get_label(ticker)),
            html.Div(value, style={"fontSize": "28px", "fontWeight": "bold"}),
        ],
        style={**CARD_STYLE, "borderTop": f"4px solid {COLORS[ticker]}"},
    )


def create_results(prices: pd.DataFrame) -> list:
    """Build the period summary, the indicators and the chart."""
    # The metrics use the first row as reference, so prices must already be
    # limited to the selected period.
    cumulative = calculate_cumulative_performance(prices).iloc[-1]
    relative = calculate_relative_performance(prices).iloc[-1]
    first_day, last_day = prices.index[0], prices.index[-1]

    return [
        html.P(
            f"Trading days used: {first_day:%Y-%m-%d} to {last_day:%Y-%m-%d} "
            f"({len(prices)} observations). Frequency: daily. "
            f"Prices: close in {CURRENCY}, split-adjusted, dividends excluded."
        ),
        html.H2("Cumulative performance (%)"),
        html.Div(
            # Decimal values: the % format multiplies them by 100.
            [create_card(ticker, f"{cumulative[ticker]:+.2%}") for ticker in TICKERS],
            style=CARDS_STYLE,
        ),
        html.H2(
            f"Difference with the {INSTRUMENT_NAMES[BENCHMARK]} (percentage points)"
        ),
        html.Div(
            # Already in percentage points: no conversion.
            [
                create_card(ticker, f"{relative[ticker]:+.2f} pts")
                for ticker in relative.index
            ],
            style=CARDS_STYLE,
        ),
        dcc.Graph(figure=create_figure(calculate_base100(prices))),
    ]


def create_message(text: str) -> html.Div:
    """Display an error message instead of the results."""
    return html.Div(text, role="alert", style=MESSAGE_STYLE)


def update_dashboard(start_date: str | None, end_date: str | None):
    """Return the results for the selected period, or a clear message."""
    try:
        prices = get_prices()
    except (RuntimeError, TypeError, ValueError) as error:
        return create_message(
            f"Market data is unavailable: {error} Reload the page to try again."
        )

    try:
        return create_results(select_period(prices, start_date, end_date))
    except (TypeError, ValueError) as error:
        return create_message(str(error))


def create_app() -> Dash:
    """Create the Dash application. No data is downloaded at this stage."""
    app = Dash(__name__, title="MarketPulse")
    app.layout = html.Div(
        [
            html.H1("MarketPulse"),
            html.P(
                f"{get_label(TICKERS[0])} and {get_label(TICKERS[1])} "
                f"compared with the {get_label(BENCHMARK)}"
            ),
            html.Label("Period", htmlFor="period", style={"marginRight": "12px"}),
            dcc.DatePickerRange(
                id="period",
                min_date_allowed=START_DATE,
                max_date_allowed=END_DATE,
                start_date=START_DATE,
                end_date=END_DATE,
                display_format="YYYY-MM-DD",
            ),
            dcc.Loading(html.Div(id="results")),
        ],
        style=PAGE_STYLE,
    )
    app.callback(
        Output("results", "children"),
        Input("period", "start_date"),
        Input("period", "end_date"),
    )(update_dashboard)
    return app


if __name__ == "__main__":
    create_app().run()
