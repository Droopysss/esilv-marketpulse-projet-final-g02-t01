from datetime import date

from src.config import (
    BENCHMARK,
    CURRENCY,
    END_DATE,
    INSTRUMENT_NAMES,
    INTERVAL,
    START_DATE,
    TICKERS,
)


def test_tickers():
    assert len(TICKERS) == 3
    assert len(set(TICKERS)) == 3
    assert BENCHMARK in TICKERS


def test_instrument_names():
    assert set(INSTRUMENT_NAMES) == set(TICKERS)


def test_date_range():
    start = date.fromisoformat(START_DATE)
    end = date.fromisoformat(END_DATE)

    assert start < end
    assert 360 <= (end - start).days <= 370


def test_market_settings():
    assert INTERVAL == "1d"
    assert CURRENCY == "USD"
