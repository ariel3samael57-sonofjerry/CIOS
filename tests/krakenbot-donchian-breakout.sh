#!/bin/sh
# Jobs #5363/#5413/#4940: paper Donchian breakout detector tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_donchian_breakout.py >/dev/null
echo "krakenbot donchian breakout: ok"
