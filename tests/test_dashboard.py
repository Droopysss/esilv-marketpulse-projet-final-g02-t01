"""Offline tests for the dashboard, with small hand-checked prices."""

import pandas as pd
import pytest

from src.app import dashboard
from src.config import BENCHMARK, END_DATE, INSTRUMENT_NAMES, START_DATE, TICKERS


@pytest.fixture
def prices():
    # 2026-01-03 and 2026-01-04 are a weekend.
    dates = pd.to_datetime(["2026-01-01", "2026-01-02", "2026-01-05", "2026-01-06"])
    return pd.DataFrame(
        {
            "MSFT": [100.0, 200.0, 210.0, 220.0],
            "NVDA": [50.0, 40.0, 38.0, 36.0],
            "^IXIC": [1000.0, 1000.0, 1010.0, 1050.0],
        },
        index=dates,
    )


@pytest.fixture(autouse=True)
def clear_cache():
    dashboard.get_prices.cache_clear()
    yield
    dashboard.get_prices.cache_clear()


@pytest.fixture
def offline_data(monkeypatch, prices):
    monkeypatch.setattr(dashboard, "load_prices", lambda start, end: prices)


def fail_download(start, end):
    raise RuntimeError("Yahoo Finance returned an empty dataset.")


def test_select_period_includes_both_dates(prices):
    selected = dashboard.select_period(prices, "2026-01-02", "2026-01-05")

    assert list(selected.index) == list(prices.index[1:3])


@pytest.mark.parametrize(
    ("start", "end", "message"),
    [
        (None, "2026-01-06", "select a start date"),
        ("2026-01-01", None, "select a start date"),
        ("2026-01-06", "2026-01-01", "must be before"),
        ("2026-01-03", "2026-01-04", "No trading day"),
        ("2026-01-05", "2026-01-05", "at least two trading days"),
    ],
)
def test_invalid_period_shows_message(offline_data, start, end, message):
    result = dashboard.update_dashboard(start, end)

    assert result.role == "alert"
    assert message in result.children


def read_cards(section):
    """Return the value displayed for each instrument."""
    return {card.children[0].children: card.children[1].children for card in section}


def test_full_period_indicators(offline_data):
    results = dashboard.update_dashboard("2026-01-01", "2026-01-06")

    # Cumulative performance: 220/100, 36/50 and 1050/1000.
    assert read_cards(results[2].children) == {
        "Microsoft (MSFT)": "+120.00%",
        "NVIDIA (NVDA)": "-28.00%",
        "NASDAQ Composite (^IXIC)": "+5.00%",
    }
    # Differences with the benchmark, in points.
    assert read_cards(results[4].children) == {
        "Microsoft (MSFT)": "+115.00 pts",
        "NVIDIA (NVDA)": "-33.00 pts",
    }


def test_sub_period_uses_a_new_reference(offline_data):
    results = dashboard.update_dashboard("2026-01-02", "2026-01-06")
    text = str(results)

    # Reference is now 2026-01-02: 220/200, 36/40 and 1050/1000.
    assert "+10.00%" in text
    assert "-10.00%" in text
    assert "+5.00 pts" in text
    assert "-15.00 pts" in text
    assert all(trace.y[0] == 100 for trace in results[-1].figure.data)


def test_results_show_period_frequency_and_units(offline_data):
    text = str(dashboard.update_dashboard("2026-01-03", "2026-01-06"))

    # Saturday is selected, so the first trading day used is Monday.
    assert "2026-01-05 to 2026-01-06" in text
    assert "daily" in text
    assert "USD" in text
    assert "percentage points" in text


def test_figure_has_one_named_curve_per_instrument(prices):
    figure = dashboard.create_figure(prices)

    assert [trace.name for trace in figure.data] == [
        f"{INSTRUMENT_NAMES[ticker]} ({ticker})" for ticker in TICKERS
    ]


def test_download_error_shows_message_then_recovers(monkeypatch, prices):
    monkeypatch.setattr(dashboard, "load_prices", fail_download)
    result = dashboard.update_dashboard("2026-01-01", "2026-01-06")
    assert result.role == "alert"
    assert "Market data is unavailable" in result.children

    monkeypatch.setattr(dashboard, "load_prices", lambda start, end: prices)
    assert "+120.00%" in str(dashboard.update_dashboard("2026-01-01", "2026-01-06"))


def test_missing_price_shows_message(monkeypatch, prices):
    prices.loc["2026-01-05", "NVDA"] = None
    monkeypatch.setattr(dashboard, "load_prices", lambda start, end: prices)

    result = dashboard.update_dashboard("2026-01-01", "2026-01-06")

    assert result.role == "alert"
    assert "missing" in result.children


def test_prices_are_downloaded_once(monkeypatch, prices):
    calls = []

    def fake_load(start, end):
        calls.append((start, end))
        return prices

    monkeypatch.setattr(dashboard, "load_prices", fake_load)
    dashboard.update_dashboard("2026-01-01", "2026-01-06")
    dashboard.update_dashboard("2026-01-02", "2026-01-06")

    assert calls == [(START_DATE, END_DATE)]


def test_app_starts_without_downloading(monkeypatch):
    monkeypatch.setattr(dashboard, "load_prices", fail_download)

    client = dashboard.create_app().server.test_client()

    assert client.get("/").status_code == 200
    layout = client.get("/_dash-layout").get_data(as_text=True)
    assert "MarketPulse" in layout
    assert INSTRUMENT_NAMES[BENCHMARK] in layout
