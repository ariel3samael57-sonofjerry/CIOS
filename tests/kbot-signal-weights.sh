#!/bin/sh
# Job #2012: paper krakenbot signal weight tweak tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_signal_weights.py >/dev/null
echo "kbot signal weights: ok"
