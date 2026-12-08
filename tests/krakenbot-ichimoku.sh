#!/bin/sh
# Job #5842: paper evolve Ichimoku cloud tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_ichimoku.py >/dev/null
echo "krakenbot ichimoku: ok"
