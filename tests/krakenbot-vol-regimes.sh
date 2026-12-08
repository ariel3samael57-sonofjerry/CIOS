#!/bin/sh
# Job #4659: paper krakenbot volatility regime clustering tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_vol_regimes.py >/dev/null
echo "krakenbot vol regimes: ok"
