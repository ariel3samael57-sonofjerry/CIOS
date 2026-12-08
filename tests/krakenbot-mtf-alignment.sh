#!/bin/sh
# Jobs #3590/#3653: paper evolve multi-timeframe alignment filter tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_mtf_alignment.py >/dev/null
echo "krakenbot mtf alignment: ok"
