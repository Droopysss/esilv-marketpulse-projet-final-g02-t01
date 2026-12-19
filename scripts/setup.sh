#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

if ! command -v python3.12 >/dev/null 2>&1; then
    echo "Python 3.12 is required."
    exit 1
fi

if [ ! -f .venv/bin/activate ]; then
    if ! python3.12 -m venv .venv; then
        echo "Virtual environment creation failed."
        echo "On Ubuntu, check that python3.12-venv is installed."
        exit 1
    fi
fi

source .venv/bin/activate

python -c "import sys; sys.exit(sys.version_info[:2] != (3, 12))"

python -m pip install -r requirements.txt
python -m pip check

echo "Setup completed successfully."
echo "Run: source .venv/bin/activate"