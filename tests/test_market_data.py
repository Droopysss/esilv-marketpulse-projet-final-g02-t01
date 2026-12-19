"""Offline unit tests for src.data.market_data."""

from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest

from src.config import TICKERS
from src.data import market_data


def _make_multiindex_close(
    dates: list[str],
    series_map: dict[str, list[float]],
    *,
    tz: str | None = None,
) -> pd.DataFrame:
    """Build a yfinance-like MultiIndex DataFrame containing Close and Adj Close."""
    idx = pd.DatetimeIndex(pd.to_datetime(dates))
    if tz is not None:
        idx = idx.tz_localize("UTC").tz_convert(tz)

    arrays: list[tuple[str, str]] = []
    columns_data: dict[tuple[str, str], list[float]] = {}
    for ticker in TICKERS:
        arrays.append(("Close", ticker))
        columns_data[("Close", ticker)] = series_map[ticker]
        arrays.append(("Adj Close", ticker))
        columns_data[("Adj Close", ticker)] = [v * 0.9 for v in series_map[ticker]]

    columns = pd.MultiIndex.from_tuples(arrays, names=["Price", "Ticker"])
    return pd.DataFrame(columns_data, index=idx, columns=columns)


def test_normalize_prices_aligns_order_and_drops_missing_dates() -> None:
    raw = _make_multiindex_close(
        dates=["2026-01-06", "2026-01-05", "2026-01-07"],
        series_map={
            "MSFT": [410.0, 405.0, 412.0],
            "NVDA": [135.0, 130.0, np.nan],
            "^IXIC": [19500.0, 19300.0, 19600.0],
        },
        tz="America/New_York",
    )

    df = market_data.normalize_prices(raw, "2026-01-05", "2026-01-07")

    assert list(df.columns) == list(TICKERS)
    assert df.index.tz is None
    assert df.index.is_monotonic_increasing
    assert list(df.index.strftime("%Y-%m-%d")) == ["2026-01-05", "2026-01-06"]
    assert np.issubdtype(df["MSFT"].dtype, np.floating)
    assert df.loc["2026-01-05", "NVDA"] == pytest.approx(130.0)


def test_normalize_prices_deduplicates_dates_and_respects_bounds() -> None:
    raw = _make_multiindex_close(
        dates=["2026-01-04", "2026-01-05", "2026-01-05", "2026-01-06"],
        series_map={
            "MSFT": [400.0, 405.0, 408.0, 410.0],
            "NVDA": [125.0, 130.0, 132.0, 135.0],
            "^IXIC": [19000.0, 19300.0, 19400.0, 19500.0],
        },
    )

    df = market_data.normalize_prices(raw, "2026-01-05", "2026-01-05")

    assert len(df) == 1
    assert df.iloc[0]["MSFT"] == pytest.approx(408.0)


@pytest.mark.parametrize(
    "bad_values",
    [
        {"MSFT": [0.0], "NVDA": [130.0], "^IXIC": [19300.0]},
        {"MSFT": [-10.0], "NVDA": [130.0], "^IXIC": [19300.0]},
        {"MSFT": [np.inf], "NVDA": [130.0], "^IXIC": [19300.0]},
    ],
)
def test_normalize_prices_rejects_non_positive_or_non_finite(
    bad_values: dict[str, list[float]],
) -> None:
    raw = _make_multiindex_close(dates=["2026-01-05"], series_map=bad_values)

    with pytest.raises(RuntimeError, match="strictly positive and finite"):
        market_data.normalize_prices(raw, "2026-01-05", "2026-01-05")


def test_load_prices_uses_exclusive_end_date_and_unadjusted_close(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict[str, object] = {}

    def fake_download(**kwargs: object) -> pd.DataFrame:
        captured.update(kwargs)
        return _make_multiindex_close(
            dates=["2026-01-05", "2026-01-06"],
            series_map={
                "MSFT": [405.0, 410.0],
                "NVDA": [130.0, 135.0],
                "^IXIC": [19300.0, 19500.0],
            },
        )

    monkeypatch.setattr(market_data.yf, "download", fake_download)

    df = market_data.load_prices("2026-01-05", "2026-01-06")

    expected_end = (date(2026, 1, 6) + timedelta(days=1)).isoformat()
    assert captured["start"] == "2026-01-05"
    assert captured["end"] == expected_end
    assert captured["auto_adjust"] is False
    assert captured["interval"] == "1d"
    assert list(df.columns) == list(TICKERS)


def test_load_prices_raises_on_download_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def failing_download(**kwargs: object) -> pd.DataFrame:
        raise ConnectionError("network down")

    monkeypatch.setattr(market_data.yf, "download", failing_download)

    with pytest.raises(RuntimeError, match="Failed to download"):
        market_data.load_prices("2026-01-05", "2026-01-06")


@pytest.mark.parametrize(
    ("start_date", "end_date", "expected_error"),
    [
        ("2026/01/05", "2026-01-06", ValueError),
        ("2026-01-10", "2026-01-05", ValueError),
        (20260105, "2026-01-06", TypeError),  # type: ignore[arg-type]
    ],
)
def test_load_prices_validates_dates(
    start_date: object,
    end_date: object,
    expected_error: type[Exception],
) -> None:
    with pytest.raises(expected_error):
        market_data.load_prices(start_date, end_date)  # type: ignore[arg-type]
