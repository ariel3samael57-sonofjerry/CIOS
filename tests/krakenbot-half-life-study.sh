#!/bin/sh
# Job #6128: paper mean-reversion half-life study tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_half_life_study.py >/dev/null
echo "krakenbot half-life study: ok"
