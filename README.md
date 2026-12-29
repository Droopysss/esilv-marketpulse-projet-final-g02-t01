
# MarketPulse - Final Project

ESILV A4 Financial Engineering

Python, Git and Linux

## Overview

MarketPulse is a Python application that compares Microsoft and NVIDIA with the NASDAQ Composite using financial market data and an interactive Dash dashboard.

## Team

- Alexis Jacques
- Alban Murat
- Josephine Sauve
- Paul Courty

Group: IF2 - Team 01 (G02-T01)

## Project specification

See [PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md) for the project objectives, technical requirements and team responsibilities.

## Project status

The application is complete: market data retrieval, financial analytics and the Dash dashboard are implemented and integrated.

The final version is identified by the `v1.0.0` tag.

The selected financial instruments have been validated by the instructor.


## Project structure

- `src/config.py`: shared project configuration.
- `src/data/`: market data retrieval and processing.
- `src/analytics/`: financial calculations.
- `src/app/`: interactive Dash dashboard.
- `tests/`: automated tests.
- `scripts/`: setup and quality checks.
- `docs/`: project specification and module interfaces.
- `.github/workflows/`: continuous integration.

## Requirements

- Python 3.12
- Linux or GitHub Codespaces

## Installation

From the repository root, run:

```bash
./scripts/setup.sh
source .venv/bin/activate
```

If virtual environment creation fails on Ubuntu because
ensurepip is unavailable, install the missing package:

```bash
sudo apt update
sudo apt install -y python3.12-venv
```

Then run the setup script again.

Check the Python version:

```bash
python --version
```

## Tests and code quality

Run all checks:

```bash
./scripts/check.sh
```

Individual commands:

```bash
python -m ruff check .
python -m ruff format --check .
python -m pytest -q
```

Tests use deterministic local data and do not require
access to Yahoo Finance.

## Continuous integration

GitHub Actions is configured to run code quality checks,
formatting checks and automated tests on all pushes
and on pull requests targeting main.

## Module interfaces

The shared module interfaces are documented in
[INTERFACES.md](docs/INTERFACES.md).

## Application launch

From the repository root, with the virtual environment activated:

```bash
python -m src.app.dashboard
```

Then open http://127.0.0.1:8050 in a browser. In GitHub Codespaces,
open the forwarded port 8050 from the Ports tab.

An internet connection is required to download prices from Yahoo Finance.
Prices are downloaded once, when the page is first opened. If the download
fails, the dashboard displays a message: reload the page to try again.

The selected period must contain at least two trading days.
Performance is recalculated from the first trading day of that period.

## Known limitations

- The application depends on Yahoo Finance. If the service is unavailable, no price is displayed.
- The observation period is fixed in `src/config.py` (2025-12-19 to 2026-12-18). The date selector only works inside this period.
- Prices are adjusted for stock splits but not for dividends: the results show price performance, not total return.
- Only dates available for the three series are kept. Missing prices are not filled.
- Prices stay in memory while the application is running. Restart it to download them again.
- Daily returns are calculated by the analytics module but are not displayed in the dashboard.
- The application runs locally with the Dash development server and is not deployed.

## Contributions

| Issue | Work | Developer | Pull request | Reviewer |
| --- | --- | --- | --- | --- |
| [#1](https://github.com/Droopysss/esilv-marketpulse-projet-final-g02-t01/issues/1) | Project scope and backlog | Alexis Jacques | [#7](https://github.com/Droopysss/esilv-marketpulse-projet-final-g02-t01/pull/7) | Paul Courty |
| [#2](https://github.com/Droopysss/esilv-marketpulse-projet-final-g02-t01/issues/2) | Project foundations and CI | Alexis Jacques | [#8](https://github.com/Droopysss/esilv-marketpulse-projet-final-g02-t01/pull/8) | Paul Courty |
| [#3](https://github.com/Droopysss/esilv-marketpulse-projet-final-g02-t01/issues/3) | Market data | Alban Murat | [#9](https://github.com/Droopysss/esilv-marketpulse-projet-final-g02-t01/pull/9) | Alexis Jacques |
| [#4](https://github.com/Droopysss/esilv-marketpulse-projet-final-g02-t01/issues/4) | Financial analytics | Josephine Sauve | [#10](https://github.com/Droopysss/esilv-marketpulse-projet-final-g02-t01/pull/10) | Alban Murat |
| [#5](https://github.com/Droopysss/esilv-marketpulse-projet-final-g02-t01/issues/5) | Dash dashboard | Paul Courty | [#11](https://github.com/Droopysss/esilv-marketpulse-projet-final-g02-t01/pull/11) | Josephine Sauve |
| [#6](https://github.com/Droopysss/esilv-marketpulse-projet-final-g02-t01/issues/6) | Final integration | Paul Courty | Linked in the issue | Josephine Sauve |

Each pull request contains the corresponding commits and review.

## Contribution workflow

1. Select an assigned GitHub issue.
2. Update the main branch.
3. Create a dedicated feature branch.
4. Implement and test the assigned functionality.
5. Commit and push the changes.
6. Open a pull request linked to the issue.
7. Request a review from another team member.
8. Merge after approval and successful CI checks.
