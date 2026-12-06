#!/bin/sh
# Job #2568: paper VaR metric tests (offline, synthetic data).
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_paper_var.py >/dev/null
echo "kbot paper var: ok"
