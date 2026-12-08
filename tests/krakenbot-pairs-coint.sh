#!/bin/sh
# Jobs #4773/#5239/#5880: paper pairs trading with cointegration screen tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_pairs_coint.py >/dev/null
echo "krakenbot pairs coint: ok"
