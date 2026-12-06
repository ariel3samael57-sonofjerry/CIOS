#!/bin/sh
# Job #2702: paper krakenbot VWAP deviation indicator unit tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_vwap_deviation.py >/dev/null
echo "krakenbot vwap deviation: ok"
