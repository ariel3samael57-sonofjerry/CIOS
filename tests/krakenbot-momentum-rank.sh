#!/bin/sh
# Jobs #6091/#5894: paper cross-sectional momentum ranking tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_momentum_rank.py >/dev/null
echo "krakenbot momentum rank: ok"
