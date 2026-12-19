#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

if [ ! -f .venv/bin/activate ]; then
    echo "Run scripts/setup.sh first."
    exit 1
fi

source .venv/bin/activate

python -c "import sys; sys.exit(sys.version_info[:2] != (3, 12))"

echo "Checking code quality..."
python -m ruff check .

echo "Checking code formatting..."
python -m ruff format --check .

echo "Running tests..."
python -m pytest -q

echo "All checks passed."