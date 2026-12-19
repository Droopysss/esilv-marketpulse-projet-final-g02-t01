
# MarketPulse - Project Scope

## 1. Team and project information

- School: ESILV
- Program: A4 Financial Engineering
- Module: Python, Git and Linux
- Group: IF2 - Team 01 (G02-T01)
- Team coordinator: Alexis Jacques
- Initial scope date: December 19, 2026
- Submission deadline: December 30, 2026
- Validation status: pending instructor confirmation

Repository:
https://github.com/Droopysss/esilv-marketpulse-projet-final-g02-t01

### Team members

| Member | GitHub | Responsibility |
|---|---|---|
| Alexis Jacques | Droopysss | Project foundations, GitHub and CI |
| Alban Murat | alban-murat | Data acquisition and normalization |
| Josephine Sauve | josephineSov | Financial analytics and tests |
| Paul Courty | PAULCO6 | Dash dashboard and final integration |

## 2. Financial objective

The objective is to compare the performance of Microsoft and NVIDIA with the NASDAQ Composite over the same period.

The application should help users understand how each stock performs compared with its reference index.

The target audience is students and users looking for a simple financial market comparison tool.

## 3. Financial instruments

| Instrument | Ticker | Market | Currency |
|---|---|---|---|
| Microsoft | MSFT | NASDAQ | USD |
| NVIDIA | NVDA | NASDAQ | USD |
| NASDAQ Composite | ^IXIC | NASDAQ index | USD |

Microsoft and NVIDIA are listed on NASDAQ and operate in the technology sector. The NASDAQ Composite provides a relevant common benchmark.

The proposed data source is Yahoo Finance through the yfinance Python library.

Data availability must be checked during implementation.

## 4. Data specification

- Start date: December 19, 2025
- End date: December 18, 2026
- Target history: one year
- Frequency: daily
- Currency: USD
- Price field: Close

The three series must use the same observation period.

The comparison focuses on price performance rather than total returns, so dividends are not included. Price adjustments and stock splits must be checked and documented.

Non-trading days will not be added artificially.

Missing observations will be identified before aligning the three series on common dates.

Missing prices will not be replaced with invented values.

The data module must return a pandas DataFrame with:

- A chronological DatetimeIndex.
- Three columns named MSFT, NVDA and ^IXIC.
- Numeric prices.
- No missing values after alignment.
- No duplicate dates.

Empty datasets and download errors must be handled.

## 5. Financial analytics

The application will calculate:

- Daily returns.
- Cumulative performance.
- Normalized prices in base 100.
- Performance differences between each stock and the benchmark.

### Daily return

r(t) = P(t) / P(t-1) - 1

### Cumulative performance

Performance(t) = P(t) / P(0) - 1

### Base 100

Base100(t) = 100 * P(t) / P(0)

### Relative performance

Relative performance = Stock performance - Benchmark performance

Performance differences will be expressed in percentage points.

The calculations must use common dates for all three series.

The first daily return is undefined because no previous observation is available.

## 6. Dashboard specification

The application will use Dash and Plotly.

The dashboard will contain:

- The project title.
- The names and tickers of the three instruments.
- A chart comparing the three base 100 series.
- Cumulative performance indicators.
- Performance differences against the benchmark.
- An interactive date range selector.
- The selected period, frequency and units.
- Clear error messages when data is missing or unavailable.

When the selected period changes, base 100 and cumulative performance will be recalculated from the first common date in that period.

Optional indicators such as volatility, drawdown and Sharpe ratio are outside the initial scope.

## 7. Project architecture

The project will be developed in a new GitHub repository.

The planned structure is:

    README.md
    requirements.txt
    .gitignore
    docs/
        PROJECT_SCOPE.md
    src/
        data/
        analytics/
        app/
    tests/
    scripts/
    .github/
        workflows/

The data module retrieves and prepares market prices.

The analytics module calculates financial indicators from the prepared data.

The application module displays the results using Dash.

The modules must remain separate so that they can be developed and tested independently.

Detailed module interfaces will be defined during the foundations milestone.

## 8. Backlog and responsibilities

| Issue | Task | Developer | Reviewer |
|---|---|---|---|
| #1 | Project scope and backlog | Alexis | Paul |
| #2 | Project foundations and CI | Alexis | Paul |
| #3 | Market data | Alban | Alexis |
| #4 | Financial analytics | Josephine | Alban |
| #5 | Dash dashboard | Paul | Josephine |
| #6 | Final integration | Paul | Josephine |

Detailed acceptance criteria and dependencies are available in the GitHub Issues.

All team members participate in the final verification.

## 9. GitHub workflow

Each feature must follow this workflow:

1. Create or identify the corresponding Issue.
2. Identify the developer and reviewer.
3. Update the main branch.
4. Create a dedicated feature branch.
5. Implement and test the changes.
6. Commit and push the changes.
7. Open a Pull Request linked to the Issue.
8. Complete a code review by another team member.
9. Merge after approval and successful required checks.

No feature will be developed directly on main.

Each contribution must correspond to real project work.

## 10. Development environment

The team will use GitHub Codespaces with a Linux terminal and VS Code.

Target Python version: 3.12.

The main dependencies are expected to include:

- pandas
- yfinance
- dash
- plotly
- pytest
- ruff

The final dependency versions will be defined during implementation.

## 11. Installation and execution

The planned installation commands are:

    python3.12 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

The final application launch command will be documented in the README once the Dash application is implemented.

The project must be reproducible from a clean clone.

## 12. Testing and continuous integration

Automated tests will use pytest.

Code quality and formatting will be checked with Ruff.

Planned verification commands:

    pytest -q
    ruff check .
    ruff format --check .

GitHub Actions will run the checks in a clean Linux environment.

Tests must use deterministic local data and must not require access to Yahoo Finance.

The final project version will be identified at delivery. The release and tagging workflow will follow the final course requirements.

## 13. Risks and limitations

- Yahoo Finance availability and download errors.
- Missing market observations.
- Differences in price adjustment conventions.
- Dependency compatibility.
- Integration issues between modules.
- Delays in team contributions or reviews.

Local test fixtures will be used to verify the code independently of the external data source.

Test data must not be presented as live financial data.

## 14. Project exclusions

The initial project does not include:

- Cloud deployment.
- Docker containers.
- Bloomberg integration.
- Automated trading.
- Machine learning.
- Complex portfolio optimization.
- Additional financial indicators outside the initial scope.

The priority is a simple, functional and reproducible application.

## 15. Final delivery

The final repository must contain:

- Working Python and Dash application.
- Project specification.
- Complete README.
- Dependencies and execution instructions.
- Automated tests.
- GitHub Actions workflow.
- Issues, branches, Pull Requests and reviews.
- Links to individual contributions.
- An identifiable final version.

Instructor access and final submission instructions must be confirmed before December 30, 2026.
