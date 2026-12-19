
# Module interfaces

## 1. Shared configuration

All modules use the parameters defined in src/config.py.

The configuration includes the three tickers, instrument names, observation period, frequency and currency.

## 2. Data module

Developer: Alban Murat

File: src/data/market_data.py

Main function:

    load_prices(start_date, end_date)

The function takes two dates as strings in YYYY-MM-DD format.

Both dates are inclusive. The download function must account for the exclusive end date used by Yahoo Finance.

The function returns a pandas DataFrame containing the three price series.

Expected format:

- DatetimeIndex sorted in ascending order.
- Columns in the same order as TICKERS in src/config.py.
- Numeric and positive prices.
- Common trading dates.
- No missing values.
- No duplicate dates.

Use closing prices without dividend adjustments. Explicitly document the Yahoo Finance download settings and stock split treatment.

Raise a clear exception if valid data cannot be retrieved.

## 3. Analytics module

Developer: Josephine Sauve

File: src/analytics/metrics.py

The module receives the aligned price DataFrame from the data module.

Expected functions:

    calculate_returns(prices)
    calculate_cumulative_performance(prices)
    calculate_base100(prices)
    calculate_relative_performance(prices)

Each function returns a pandas DataFrame.

Returns and cumulative performance are expressed as decimal values. For example, 0.05 represents 5%.

The first daily return is undefined.

Base 100 starts at 100 for all three series.

Relative performance contains two columns, one for each instrument. Values are expressed in percentage points relative to the benchmark.

The analytics module must not download market data.

## 4. Dashboard module

Developer: Paul Courty

File: src/app/dashboard.py

The dashboard uses load_prices from the data module and the calculation functions from the analytics module.

The dashboard must:

- Display the three base 100 curves.
- Display cumulative performance indicators.
- Display relative performance against the benchmark.
- Provide an interactive date range selector.
- Recalculate performance from the first common date in the selected period.
- Display clear messages when data is unavailable.

Decimal returns must be converted to percentages for display.

Relative performance is already expressed in percentage points.

The dashboard must not duplicate financial calculation functions.

Planned launch command:

    python -m src.app.dashboard

## 5. Testing

Each developer writes tests for their own module.

Test files:

- tests/test_config.py
- tests/test_market_data.py
- tests/test_metrics.py
- tests/test_dashboard.py

Tests must use local deterministic data.

No test should require a connection to Yahoo Finance.

## 6. Shared rules

- Use Python 3.12.
- Use the common configuration file.
- Keep data, analytics and dashboard logic separate.
- Avoid modifying another developer's files without discussion.
- Run pytest and Ruff before opening a Pull Request.
- Discuss interface changes before implementing them.
