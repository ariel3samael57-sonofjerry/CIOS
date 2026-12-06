#!/bin/sh
# Job #2582: ADX regime filter extension tests (offline, synthetic OHLC).
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_regime_adx.py >/dev/null
echo "kbot regime adx: ok"
