#!/bin/sh
# Job #5373: forex session-based volatility study tests (paper only).
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider tests/test_forex_session_volatility.py >/dev/null
echo "forex session volatility: ok"
