"""Financial performance metrics for MarketPulse.

All functions take the aligned price DataFrame returned by
src.data.market_data.load_prices and return a new DataFrame.
The input DataFrame is never modified.

Units:
- calculate_returns: decimal values (0.05 means 5%).
- calculate_cumulative_performance: decimal values (0.05 means 5%).
- calculate_base100: normalized level, every series starts at 100.
- calculate_relative_performance: percentage points versus the benchmark.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import BENCHMARK, TICKERS


def _validate_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Check the price DataFrame and return the columns in TICKERS order.

    Raises TypeError or ValueError with a clear message when a calculation
    cannot be done. Invalid prices are never replaced or filled.
    """
    if not isinstance(prices, pd.DataFrame):
        raise TypeError("prices must be a pandas DataFrame.")

    if prices.empty:
        raise ValueError("prices is empty: at least one date is required.")

    missing = [ticker for ticker in TICKERS if ticker not in prices.columns]
    if missing:
        raise ValueError(f"Missing price columns: {', '.join(missing)}.")

    if not isinstance(prices.index, pd.DatetimeIndex):
        raise TypeError("prices must have a DatetimeIndex.")

    if prices.index.has_duplicates:
        raise ValueError("prices contains duplicate dates.")

    if not prices.index.is_monotonic_increasing:
        raise ValueError("prices dates must be sorted in ascending order.")

    data = prices.loc[:, list(TICKERS)]

    for ticker in TICKERS:
        if not pd.api.types.is_numeric_dtype(data[ticker]):
            raise TypeError(f"Prices for {ticker} must be numeric.")

    values = data.to_numpy(dtype="float64")
    if not np.isfinite(values).all():
        raise ValueError("prices contains missing or infinite values.")

    if not (values > 0).all():
        raise ValueError("prices must be strictly positive.")

    return data


def calculate_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Daily simple returns: Price(t) / Price(t-1) - 1.

    Results are decimal values. The first row is NaN because there is no
    previous price. Missing values are not filled.
    """
    data = _validate_prices(prices)
    return data / data.shift(1) - 1


def calculate_cumulative_performance(prices: pd.DataFrame) -> pd.DataFrame:
    """Cumulative performance since the first date: Price(t) / Price(0) - 1.

    Results are decimal values and the first row is 0. The first date of the
    DataFrame is the reference, so a sub-period gives a new reference.
    """
    data = _validate_prices(prices)
    return data / data.iloc[0] - 1


def calculate_base100(prices: pd.DataFrame) -> pd.DataFrame:
    """Prices rebased to 100 on the first date: 100 * Price(t) / Price(0).

    Every series starts at 100, so instruments with different price levels
    can be compared on the same chart.
    """
    data = _validate_prices(prices)
    return 100 * data / data.iloc[0]


def calculate_relative_performance(prices: pd.DataFrame) -> pd.DataFrame:
    """Cumulative performance of each stock minus the benchmark's.

    Formula: 100 * (stock cumulative return - benchmark cumulative return).
    Results are in percentage points (11.0 means +11 points). The returned
    DataFrame has one column per instrument, without the benchmark.
    """
    cumulative = calculate_cumulative_performance(prices)
    instruments = [ticker for ticker in TICKERS if ticker != BENCHMARK]
    difference = cumulative[instruments].sub(cumulative[BENCHMARK], axis=0)
    return 100 * difference
