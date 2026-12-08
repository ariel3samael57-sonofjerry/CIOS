#!/bin/sh
# Jobs #4668/#5713: paper walk-forward embargo harness tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_walkforward_embargo.py >/dev/null
echo "krakenbot walkforward embargo: ok"
