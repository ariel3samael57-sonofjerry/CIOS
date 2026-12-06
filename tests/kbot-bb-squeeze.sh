#!/bin/sh
# Job #2576: Bollinger Band squeeze detector tests (offline, synthetic OHLC).
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_bb_squeeze.py >/dev/null
echo "kbot bb squeeze: ok"
