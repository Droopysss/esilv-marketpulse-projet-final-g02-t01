"""Offline unit tests for src.analytics.metrics."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.analytics.metrics import (
    calculate_base100,
    calculate_cumulative_performance,
    calculate_relative_performance,
    calculate_returns,
)
from src.config import BENCHMARK, TICKERS

ALL_METRICS = [
    calculate_returns,
    calculate_cumulative_performance,
    calculate_base100,
    calculate_relative_performance,
]


@pytest.fixture
def prices() -> pd.DataFrame:
    """Small fictional price table with values that are easy to check by hand."""
    index = pd.DatetimeIndex(
        pd.to_datetime(["2025-12-19", "2025-12-22", "2025-12-23"]), name="Date"
    )
    return pd.DataFrame(
        {
            "MSFT": [100.0, 110.0, 121.0],
            "NVDA": [200.0, 180.0, 198.0],
            "^IXIC": [1000.0, 1050.0, 1100.0],
        },
        index=index,
    )


def test_returns_are_daily_decimal_changes(prices: pd.DataFrame) -> None:
    returns = calculate_returns(prices)

    assert returns.iloc[0].isna().all()
    assert returns.loc["2025-12-22", "MSFT"] == pytest.approx(0.10)
    assert returns.loc["2025-12-22", "NVDA"] == pytest.approx(-0.10)
    assert returns.loc["2025-12-23", "NVDA"] == pytest.approx(0.10)
    assert returns.loc["2025-12-23", "^IXIC"] == pytest.approx(50 / 1050)


def test_cumulative_performance_compounds_returns(prices: pd.DataFrame) -> None:
    cumulative = calculate_cumulative_performance(prices)

    assert (cumulative.iloc[0] == 0).all()
    # +10% then +10% gives +21%, not +20%.
    assert cumulative.loc["2025-12-23", "MSFT"] == pytest.approx(0.21)
    # -10% then +10% gives -1%, not 0%.
    assert cumulative.loc["2025-12-23", "NVDA"] == pytest.approx(-0.01)
    assert cumulative.loc["2025-12-23", "^IXIC"] == pytest.approx(0.10)


def test_base100_starts_at_100(prices: pd.DataFrame) -> None:
    base100 = calculate_base100(prices)

    assert (base100.iloc[0] == 100).all()
    assert base100.loc["2025-12-23", "MSFT"] == pytest.approx(121.0)
    assert base100.loc["2025-12-23", "NVDA"] == pytest.approx(99.0)
    assert base100.loc["2025-12-23", "^IXIC"] == pytest.approx(110.0)


def test_base100_matches_cumulative_performance(prices: pd.DataFrame) -> None:
    expected = 100 * (1 + calculate_cumulative_performance(prices))

    pd.testing.assert_frame_equal(calculate_base100(prices), expected)


def test_relative_performance_is_in_percentage_points(prices: pd.DataFrame) -> None:
    relative = calculate_relative_performance(prices)

    assert list(relative.columns) == [t for t in TICKERS if t != BENCHMARK]
    assert (relative.iloc[0] == 0).all()
    # MSFT +21% versus benchmark +10% gives +11 points.
    assert relative.loc["2025-12-23", "MSFT"] == pytest.approx(11.0)
    assert relative.loc["2025-12-23", "NVDA"] == pytest.approx(-11.0)
    assert relative.loc["2025-12-22", "NVDA"] == pytest.approx(-15.0)


@pytest.mark.parametrize("metric", ALL_METRICS)
def test_metrics_keep_dates_and_do_not_modify_input(
    prices: pd.DataFrame, metric
) -> None:
    original = prices.copy()

    result = metric(prices)

    pd.testing.assert_index_equal(result.index, prices.index)
    pd.testing.assert_frame_equal(prices, original)


def test_columns_follow_tickers_order(prices: pd.DataFrame) -> None:
    shuffled = prices[["^IXIC", "NVDA", "MSFT"]]

    assert list(calculate_returns(shuffled).columns) == list(TICKERS)
    assert list(calculate_base100(shuffled).columns) == list(TICKERS)


def test_sub_period_uses_its_first_date_as_reference(prices: pd.DataFrame) -> None:
    sub_period = prices.iloc[1:]

    base100 = calculate_base100(sub_period)
    relative = calculate_relative_performance(sub_period)

    assert (base100.iloc[0] == 100).all()
    assert base100.loc["2025-12-23", "NVDA"] == pytest.approx(110.0)
    assert (relative.iloc[0] == 0).all()


def test_single_date_gives_neutral_values(prices: pd.DataFrame) -> None:
    single = prices.iloc[:1]

    assert (calculate_base100(single).iloc[0] == 100).all()
    assert (calculate_relative_performance(single).iloc[0] == 0).all()


def _empty(prices: pd.DataFrame) -> pd.DataFrame:
    return prices.iloc[0:0]


def _missing_benchmark(prices: pd.DataFrame) -> pd.DataFrame:
    return prices.drop(columns=[BENCHMARK])


def _zero_price(prices: pd.DataFrame) -> pd.DataFrame:
    bad = prices.copy()
    bad.iloc[1, 0] = 0.0
    return bad


def _negative_price(prices: pd.DataFrame) -> pd.DataFrame:
    bad = prices.copy()
    bad.iloc[1, 0] = -5.0
    return bad


def _missing_value(prices: pd.DataFrame) -> pd.DataFrame:
    bad = prices.copy()
    bad.iloc[1, 1] = np.nan
    return bad


def _infinite_value(prices: pd.DataFrame) -> pd.DataFrame:
    bad = prices.copy()
    bad.iloc[1, 1] = np.inf
    return bad


def _duplicate_dates(prices: pd.DataFrame) -> pd.DataFrame:
    return pd.concat([prices, prices.iloc[[-1]]])


def _unsorted_dates(prices: pd.DataFrame) -> pd.DataFrame:
    return prices.iloc[::-1]


@pytest.mark.parametrize(
    "make_bad_prices",
    [
        _empty,
        _missing_benchmark,
        _zero_price,
        _negative_price,
        _missing_value,
        _infinite_value,
        _duplicate_dates,
        _unsorted_dates,
    ],
)
@pytest.mark.parametrize("metric", ALL_METRICS)
def test_invalid_prices_raise_value_error(
    prices: pd.DataFrame, make_bad_prices, metric
) -> None:
    with pytest.raises(ValueError):
        metric(make_bad_prices(prices))


def test_non_dataframe_input_raises_type_error() -> None:
    with pytest.raises(TypeError, match="DataFrame"):
        calculate_returns([100.0, 110.0])


def test_non_date_index_raises_type_error(prices: pd.DataFrame) -> None:
    with pytest.raises(TypeError, match="DatetimeIndex"):
        calculate_returns(prices.reset_index(drop=True))


def test_non_numeric_prices_raise_type_error(prices: pd.DataFrame) -> None:
    bad = prices.astype({"MSFT": str})

    with pytest.raises(TypeError, match="numeric"):
        calculate_returns(bad)
