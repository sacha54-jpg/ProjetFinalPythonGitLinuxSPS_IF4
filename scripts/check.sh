#!/usr/bin/env bash
# Run the same checks as the CI: lint, formatting, tests.
set -euo pipefail

# Move to the repository root, wherever the script is called from.
cd "$(dirname "${BASH_SOURCE[0]}")/.."

echo "==> ruff check"
ruff check .

echo "==> ruff format --check"
ruff format --check .

echo "==> pytest"
pytest -q

echo "All checks passed."
