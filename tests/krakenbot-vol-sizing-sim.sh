#!/bin/sh
# Jobs #6037/#5490: paper volatility-adjusted position sizing simulator tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_vol_sizing_sim.py >/dev/null
echo "krakenbot vol sizing sim: ok"
