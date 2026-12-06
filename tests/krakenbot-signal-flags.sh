#!/bin/sh
# Job #2008: drop low-precision flags in krakenbot signal filter (paper only).
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider tests/test_krakenbot_signal_filter_flags.py >/dev/null
echo "krakenbot signal flags: ok"
