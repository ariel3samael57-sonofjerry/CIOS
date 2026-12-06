#!/bin/sh
# Job #2536: paper krakenbot ET-hour + low-ATR gate tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_signal_filter_gate.py >/dev/null
echo "kbot signal gate: ok"
