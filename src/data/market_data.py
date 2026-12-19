"""Market data retrieval and normalization for MarketPulse."""

from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd
import yfinance as yf

from src.config import (
    BENCHMARK,
    CURRENCY,
    INSTRUMENT_A,
    INSTRUMENT_B,
    INTERVAL,
    TICKERS,
)

EXPECTED_COLUMNS: tuple[str, ...] = (INSTRUMENT_A, INSTRUMENT_B, BENCHMARK)


def _parse_iso_date(value: str, label: str) -> date:
    """Validate and parse a YYYY-MM-DD date string."""
    if not isinstance(value, str):
        raise TypeError(f"{label} must be a YYYY-MM-DD string.")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(
            f"{label} must be in YYYY-MM-DD format, got {value!r}."
        ) from exc
    if parsed.strftime("%Y-%m-%d") != value:
        raise ValueError(f"{label} must be in YYYY-MM-DD format, got {value!r}.")
    return parsed


def _normalize_index(index: pd.Index) -> pd.DatetimeIndex:
    """Convert an index to a timezone-naive, normalized DatetimeIndex."""
    dt_index = pd.to_datetime(index, errors="raise")
    if isinstance(dt_index, pd.DatetimeIndex) and dt_index.tz is not None:
        dt_index = dt_index.tz_convert("UTC").tz_localize(None)
    return pd.DatetimeIndex(dt_index).normalize()


def _extract_close_frame(raw: pd.DataFrame, tickers: tuple[str, ...]) -> pd.DataFrame:
    """Extract unadjusted Close prices aligned to the requested ticker order."""
    if raw is None or not isinstance(raw, pd.DataFrame) or raw.empty:
        raise RuntimeError("Yahoo Finance returned an empty dataset.")

    data = raw.copy()
    data.index = _normalize_index(data.index)

    if isinstance(data.columns, pd.MultiIndex):
        level_0 = set(data.columns.get_level_values(0))
        level_1 = set(data.columns.get_level_values(1))
        if "Close" in level_0:
            close_df = data["Close"]
        elif "Close" in level_1:
            close_df = data.xs("Close", axis=1, level=1)
        else:
            raise RuntimeError("Missing 'Close' field in Yahoo Finance response.")
    else:
        if "Close" not in data.columns:
            raise RuntimeError("Missing 'Close' field in Yahoo Finance response.")
        if len(tickers) != 1:
            raise RuntimeError(
                "Expected multi-ticker Close columns, received single-series DataFrame."
            )
        close_df = data[["Close"]].rename(columns={"Close": tickers[0]})

    if isinstance(close_df, pd.Series):
        close_df = close_df.to_frame(name=tickers[0])

    missing_tickers = [ticker for ticker in tickers if ticker not in close_df.columns]
    if missing_tickers:
        raise RuntimeError(
            f"Missing price series for tickers: {', '.join(missing_tickers)}."
        )

    aligned = close_df.loc[:, list(tickers)].copy()
    for ticker in tickers:
        aligned[ticker] = pd.to_numeric(aligned[ticker], errors="coerce")

    return aligned


def normalize_prices(
    raw: pd.DataFrame,
    start_date: str,
    end_date: str,
    tickers: tuple[str, ...] = TICKERS,
) -> pd.DataFrame:
    """Validate, clean, and align closing price series on common trading dates."""
    start_parsed = _parse_iso_date(start_date, "start_date")
    end_parsed = _parse_iso_date(end_date, "end_date")
    if start_parsed > end_parsed:
        raise ValueError(
            f"start_date ({start_date}) must be on or before end_date ({end_date})."
        )

    prices = _extract_close_frame(raw, tickers)
    prices = prices.sort_index()
    prices = prices[~prices.index.duplicated(keep="last")]

    start_ts = pd.Timestamp(start_parsed)
    end_ts = pd.Timestamp(end_parsed)
    prices = prices.loc[(prices.index >= start_ts) & (prices.index <= end_ts)]

    if prices.empty:
        raise RuntimeError(
            f"No market data available between {start_date} and {end_date}."
        )

    prices = prices.dropna(axis=0, how="any")
    if prices.empty:
        raise RuntimeError("No common trading dates with complete prices.")

    numeric_prices = prices.astype("float64")
    values = numeric_prices.to_numpy()
    if not bool(np.isfinite(values).all() and (values > 0.0).all()):
        raise RuntimeError("Retrieved prices must be strictly positive and finite.")

    numeric_prices.index.name = "Date"
    return numeric_prices


def load_prices(start_date: str, end_date: str) -> pd.DataFrame:
    """Download and normalize daily unadjusted Close prices from Yahoo Finance.

    Settings & corporate action treatment:
    - Source: Yahoo Finance via ``yfinance.download``.
    - Field: unadjusted ``Close`` prices (``auto_adjust=False``), excluding
      dividend adjustments so total-return adjustments are not mixed into price
      series. Stock splits are reflected natively in Yahoo Finance historical
      ``Close`` series.
    - Interval: ``config.INTERVAL`` (daily, ``1d``).
    - Currency: ``config.CURRENCY`` (``USD`` for configured series).
    - End date: Yahoo Finance treats ``end`` as exclusive, so ``end_date`` is
      incremented by one calendar day before downloading.
    """
    start_parsed = _parse_iso_date(start_date, "start_date")
    end_parsed = _parse_iso_date(end_date, "end_date")
    if start_parsed > end_parsed:
        raise ValueError(
            f"start_date ({start_date}) must be on or before end_date ({end_date})."
        )

    exclusive_end = (end_parsed + timedelta(days=1)).isoformat()
    tickers_list = list(TICKERS)

    try:
        raw = yf.download(
            tickers=tickers_list,
            start=start_parsed.isoformat(),
            end=exclusive_end,
            interval=INTERVAL,
            auto_adjust=False,
            progress=False,
            threads=False,
        )
    except Exception as exc:
        raise RuntimeError(
            f"Failed to download {CURRENCY} market data from Yahoo Finance: {exc}"
        ) from exc

    return normalize_prices(
        raw, start_date=start_date, end_date=end_date, tickers=TICKERS
    )
